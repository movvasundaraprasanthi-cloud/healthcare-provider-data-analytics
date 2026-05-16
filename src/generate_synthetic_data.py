"""Generate synthetic provider, claims, credentialing, and operations data.

The generated data is fictional and intentionally excludes patient names,
addresses, dates of birth, SSNs, member IDs, and other PHI.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"


def main() -> None:
    rng = np.random.default_rng(42)
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    n_providers = 420
    provider_ids = [f"PRV{100000 + i}" for i in range(n_providers)]
    states = np.array(["TX", "OK", "LA", "NM", "AR"])
    specialties = np.array(
        [
            "Primary Care",
            "Cardiology",
            "Orthopedics",
            "Behavioral Health",
            "Dermatology",
            "Radiology",
            "Emergency Medicine",
            "Endocrinology",
        ]
    )
    orgs = np.array(["NorthStar Health", "Lakeside Medical", "CareFirst Group", "Summit Clinic", "Unity Network"])
    network_status = np.array(["In Network", "Out of Network", "Pending Credentialing", "Terminated"])

    providers = pd.DataFrame(
        {
            "provider_id": provider_ids,
            "npi": [str(rng.integers(1000000000, 1999999999)) for _ in provider_ids],
            "tin": [str(rng.integers(700000000, 899999999)) for _ in provider_ids],
            "provider_name": [f"Provider Group {i:03d}" for i in range(1, n_providers + 1)],
            "organization_name": rng.choice(orgs, n_providers, p=[0.25, 0.2, 0.22, 0.18, 0.15]),
            "specialty": rng.choice(specialties, n_providers),
            "state": rng.choice(states, n_providers, p=[0.48, 0.16, 0.14, 0.12, 0.10]),
            "network_status": rng.choice(network_status, n_providers, p=[0.72, 0.11, 0.12, 0.05]),
            "effective_date": pd.to_datetime("2023-01-01")
            + pd.to_timedelta(rng.integers(0, 780, n_providers), unit="D"),
            "termination_date": pd.NaT,
            "last_roster_update": pd.to_datetime("2025-12-31")
            + pd.to_timedelta(rng.integers(0, 105, n_providers), unit="D"),
            "phone": [f"555-{rng.integers(200, 999)}-{rng.integers(1000, 9999)}" for _ in provider_ids],
            "address_line_1": [f"{rng.integers(100, 9999)} Market Center Dr" for _ in provider_ids],
            "city": rng.choice(["Dallas", "Austin", "Houston", "Tulsa", "Little Rock", "Baton Rouge", "Santa Fe"], n_providers),
            "zip_code": [str(rng.integers(70000, 89999)) for _ in provider_ids],
        }
    )
    terminated_mask = providers["network_status"].eq("Terminated")
    providers.loc[terminated_mask, "termination_date"] = providers.loc[terminated_mask, "effective_date"] + pd.to_timedelta(
        rng.integers(120, 720, terminated_mask.sum()), unit="D"
    )

    # Seed realistic data defects for validation work.
    providers.loc[rng.choice(providers.index, 18, replace=False), "npi"] = None
    providers.loc[rng.choice(providers.index, 12, replace=False), "tin"] = "000000000"
    duplicate_rows = providers.sample(14, random_state=7).copy()
    duplicate_rows["provider_id"] = [f"DUP{i:03d}" for i in range(len(duplicate_rows))]
    providers = pd.concat([providers, duplicate_rows], ignore_index=True)

    credentialing = pd.DataFrame(
        {
            "credentialing_case_id": [f"CRD{200000 + i}" for i in range(len(providers))],
            "provider_id": providers["provider_id"],
            "application_received_date": pd.to_datetime("2024-01-01")
            + pd.to_timedelta(rng.integers(0, 700, len(providers)), unit="D"),
            "credentialing_status": rng.choice(["Approved", "Pending", "Denied", "Committee Review"], len(providers), p=[0.68, 0.17, 0.05, 0.10]),
            "primary_source_verified_flag": rng.choice([True, False], len(providers), p=[0.89, 0.11]),
            "license_verified_flag": rng.choice([True, False], len(providers), p=[0.92, 0.08]),
            "committee_decision_date": pd.NaT,
        }
    )
    approved_or_denied = credentialing["credentialing_status"].isin(["Approved", "Denied"])
    credentialing.loc[approved_or_denied, "committee_decision_date"] = credentialing.loc[
        approved_or_denied, "application_received_date"
    ] + pd.to_timedelta(rng.integers(8, 95, approved_or_denied.sum()), unit="D")
    credentialing["credentialing_cycle_days"] = (
        credentialing["committee_decision_date"].fillna(pd.Timestamp("2026-04-30"))
        - credentialing["application_received_date"]
    ).dt.days

    months = pd.period_range("2025-01", "2026-04", freq="M").astype(str)
    n_claims = 9600
    claim_provider_ids = rng.choice(providers["provider_id"], n_claims)
    service_month = rng.choice(months, n_claims)
    claim_status = rng.choice(["Paid", "Denied", "Pended", "Adjusted"], n_claims, p=[0.72, 0.14, 0.09, 0.05])
    allowed = rng.gamma(shape=2.2, scale=420, size=n_claims).round(2)
    denied_amount = np.where(claim_status == "Denied", allowed * rng.uniform(0.45, 1.0, n_claims), 0).round(2)
    claims = pd.DataFrame(
        {
            "claim_id": [f"CLM{500000 + i}" for i in range(n_claims)],
            "provider_id": claim_provider_ids,
            "service_month": service_month,
            "claim_received_date": pd.to_datetime(service_month + "-01") + pd.to_timedelta(rng.integers(0, 27, n_claims), unit="D"),
            "claim_status": claim_status,
            "claim_type": rng.choice(["Professional", "Facility", "Pharmacy", "Behavioral"], n_claims, p=[0.58, 0.22, 0.11, 0.09]),
            "billed_amount": (allowed * rng.uniform(1.08, 1.9, n_claims)).round(2),
            "allowed_amount": allowed,
            "paid_amount": np.where(claim_status == "Paid", allowed * rng.uniform(0.72, 0.98, n_claims), 0).round(2),
            "denied_amount": denied_amount,
            "denial_reason": np.where(
                claim_status == "Denied",
                rng.choice(
                    ["Invalid NPI/TIN", "Credentialing Not Complete", "Duplicate Claim", "Authorization Missing", "Timely Filing"],
                    n_claims,
                ),
                "",
            ),
            "processing_days": rng.normal(9, 4, n_claims).clip(1, 42).round(0).astype(int),
        }
    )
    # Higher denial pressure for a known operational issue.
    risky = providers.query("network_status == 'Pending Credentialing'")["provider_id"].sample(35, random_state=3)
    risk_claims = claims["provider_id"].isin(risky) & rng.choice([True, False], n_claims, p=[0.32, 0.68])
    claims.loc[risk_claims, "claim_status"] = "Denied"
    claims.loc[risk_claims, "denial_reason"] = "Credentialing Not Complete"
    claims.loc[risk_claims, "denied_amount"] = claims.loc[risk_claims, "allowed_amount"] * 0.85
    claims.loc[risk_claims, "paid_amount"] = 0

    operations = pd.DataFrame(
        {
            "work_item_id": [f"OPS{900000 + i}" for i in range(2600)],
            "provider_id": rng.choice(providers["provider_id"], 2600),
            "work_type": rng.choice(["Roster Update", "Credentialing Review", "Claim Rework", "Directory Validation"], 2600, p=[0.30, 0.25, 0.25, 0.20]),
            "received_date": pd.to_datetime("2025-01-01") + pd.to_timedelta(rng.integers(0, 485, 2600), unit="D"),
            "closed_date": pd.NaT,
            "priority": rng.choice(["Standard", "High", "Regulatory"], 2600, p=[0.72, 0.22, 0.06]),
            "owner_team": rng.choice(["Provider Data", "Credentialing", "Claims Ops", "Network Ops"], 2600),
        }
    )
    closed_mask = rng.choice([True, False], len(operations), p=[0.86, 0.14])
    operations.loc[closed_mask, "closed_date"] = operations.loc[closed_mask, "received_date"] + pd.to_timedelta(
        rng.integers(1, 35, closed_mask.sum()), unit="D"
    )
    operations["sla_target_days"] = operations["priority"].map({"Standard": 10, "High": 5, "Regulatory": 3})
    operations["turnaround_days"] = (
        operations["closed_date"].fillna(pd.Timestamp("2026-04-30")) - operations["received_date"]
    ).dt.days
    operations["sla_met_flag"] = operations["turnaround_days"] <= operations["sla_target_days"]

    providers.to_csv(RAW_DIR / "providers.csv", index=False)
    credentialing.to_csv(RAW_DIR / "credentialing.csv", index=False)
    claims.to_csv(RAW_DIR / "claims.csv", index=False)
    operations.to_csv(RAW_DIR / "operations_workqueue.csv", index=False)


if __name__ == "__main__":
    main()
