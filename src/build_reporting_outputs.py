"""Build processed and BI-ready reporting datasets."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from quality_checks import detect_claim_anomalies, validate_providers


ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
EXPORT_DIR = ROOT / "data" / "exports"
REPORT_DIR = ROOT / "reports"


def read_inputs() -> dict[str, pd.DataFrame]:
    return {
        "providers": pd.read_csv(RAW_DIR / "providers.csv", parse_dates=["effective_date", "termination_date", "last_roster_update"]),
        "credentialing": pd.read_csv(
            RAW_DIR / "credentialing.csv",
            parse_dates=["application_received_date", "committee_decision_date"],
        ),
        "claims": pd.read_csv(RAW_DIR / "claims.csv", parse_dates=["claim_received_date"]),
        "operations": pd.read_csv(RAW_DIR / "operations_workqueue.csv", parse_dates=["received_date", "closed_date"]),
    }


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    inputs = read_inputs()
    providers_scored, quality_summary = validate_providers(inputs["providers"])
    claims = inputs["claims"]
    credentialing = inputs["credentialing"]
    operations = inputs["operations"]

    provider_claims = claims.merge(
        providers_scored[
            ["provider_id", "npi", "tin", "organization_name", "specialty", "state", "network_status", "provider_quality_score"]
        ],
        on="provider_id",
        how="left",
    )

    monthly_summary = (
        provider_claims.groupby(["service_month", "state", "specialty", "network_status"], as_index=False)
        .agg(
            claim_count=("claim_id", "count"),
            paid_claims=("claim_status", lambda s: int((s == "Paid").sum())),
            denied_claims=("claim_status", lambda s: int((s == "Denied").sum())),
            billed_amount=("billed_amount", "sum"),
            allowed_amount=("allowed_amount", "sum"),
            paid_amount=("paid_amount", "sum"),
            denied_amount=("denied_amount", "sum"),
            avg_processing_days=("processing_days", "mean"),
        )
        .round(2)
    )
    monthly_summary["denial_rate"] = (monthly_summary["denied_claims"] / monthly_summary["claim_count"]).round(4)
    monthly_summary["paid_to_allowed_ratio"] = (monthly_summary["paid_amount"] / monthly_summary["allowed_amount"]).round(4)

    operations_summary = (
        operations.assign(report_month=operations["received_date"].dt.to_period("M").astype(str))
        .groupby(["report_month", "owner_team", "work_type", "priority"], as_index=False)
        .agg(
            work_items=("work_item_id", "count"),
            open_items=("closed_date", lambda s: int(s.isna().sum())),
            avg_turnaround_days=("turnaround_days", "mean"),
            sla_met_rate=("sla_met_flag", "mean"),
        )
        .round(4)
    )

    credentialing_summary = (
        credentialing.merge(providers_scored[["provider_id", "state", "specialty", "network_status"]], on="provider_id", how="left")
        .groupby(["state", "specialty", "credentialing_status"], as_index=False)
        .agg(
            provider_count=("provider_id", "nunique"),
            avg_cycle_days=("credentialing_cycle_days", "mean"),
            psv_completion_rate=("primary_source_verified_flag", "mean"),
            license_completion_rate=("license_verified_flag", "mean"),
        )
        .round(4)
    )

    anomalies = detect_claim_anomalies(claims)
    executive_kpis = pd.DataFrame(
        {
            "metric": [
                "Provider records",
                "Average provider quality score",
                "Duplicate provider identity records",
                "Claims denial rate",
                "Operations SLA met rate",
                "Credentialing approval rate",
            ],
            "value": [
                len(providers_scored),
                round(providers_scored["provider_quality_score"].mean(), 2),
                int(providers_scored["duplicate_npi_tin_flag"].sum()),
                round((claims["claim_status"].eq("Denied").mean()), 4),
                round(operations["sla_met_flag"].mean(), 4),
                round(credentialing["credentialing_status"].eq("Approved").mean(), 4),
            ],
        }
    )

    providers_scored.to_csv(PROCESSED_DIR / "provider_quality_scored.csv", index=False)
    quality_summary.to_csv(PROCESSED_DIR / "quality_rule_summary.csv", index=False)
    anomalies.to_csv(PROCESSED_DIR / "claim_denial_anomalies.csv", index=False)
    monthly_summary.to_csv(EXPORT_DIR / "powerbi_monthly_claims_summary.csv", index=False)
    operations_summary.to_csv(EXPORT_DIR / "powerbi_operations_sla_summary.csv", index=False)
    credentialing_summary.to_csv(EXPORT_DIR / "powerbi_credentialing_summary.csv", index=False)
    providers_scored.to_csv(EXPORT_DIR / "powerbi_provider_quality_detail.csv", index=False)
    executive_kpis.to_csv(EXPORT_DIR / "executive_kpi_scorecard.csv", index=False)

    report_text = "\n".join(
        [
            "# Executive Quality Summary",
            "",
            *[f"- {row.metric}: {row.value}" for row in executive_kpis.itertuples()],
            "",
            "Generated from synthetic healthcare operations data for portfolio demonstration only.",
        ]
    )
    (REPORT_DIR / "executive_quality_summary.md").write_text(report_text, encoding="utf-8")


if __name__ == "__main__":
    main()
