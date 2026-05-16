"""Reusable provider and claims quality checks."""

from __future__ import annotations

import re
from dataclasses import dataclass

import pandas as pd


NPI_PATTERN = re.compile(r"^\d{10}$")
TIN_PATTERN = re.compile(r"^\d{9}$")


@dataclass(frozen=True)
class QualityResult:
    rule_name: str
    failed_records: int
    severity: str
    description: str


def validate_providers(providers: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    df = providers.copy()
    df["npi_valid_flag"] = df["npi"].fillna("").astype(str).str.match(NPI_PATTERN)
    df["tin_valid_flag"] = df["tin"].fillna("").astype(str).str.match(TIN_PATTERN) & df["tin"].ne("000000000")
    df["duplicate_npi_tin_flag"] = df.duplicated(["npi", "tin"], keep=False) & df["npi"].notna() & df["tin"].notna()
    df["active_with_termination_flag"] = df["network_status"].eq("In Network") & df["termination_date"].notna()
    df["stale_roster_flag"] = pd.to_datetime(df["last_roster_update"]) < pd.Timestamp("2026-01-31")
    df["provider_quality_score"] = (
        100
        - (~df["npi_valid_flag"]).astype(int) * 25
        - (~df["tin_valid_flag"]).astype(int) * 20
        - df["duplicate_npi_tin_flag"].astype(int) * 30
        - df["stale_roster_flag"].astype(int) * 15
        - df["active_with_termination_flag"].astype(int) * 10
    ).clip(lower=0)

    summary = pd.DataFrame(
        [
            QualityResult("Invalid or missing NPI", int((~df["npi_valid_flag"]).sum()), "High", "NPI must be exactly 10 digits.").__dict__,
            QualityResult("Invalid or placeholder TIN", int((~df["tin_valid_flag"]).sum()), "High", "TIN must be 9 digits and cannot be all zeros.").__dict__,
            QualityResult("Duplicate NPI/TIN combinations", int(df["duplicate_npi_tin_flag"].sum()), "Critical", "Same billing identity appears on multiple provider rows.").__dict__,
            QualityResult("Stale roster records", int(df["stale_roster_flag"].sum()), "Medium", "Roster update is older than 90 days from reporting cutoff.").__dict__,
            QualityResult("Active provider with termination date", int(df["active_with_termination_flag"].sum()), "Medium", "Active provider record has conflicting termination data.").__dict__,
        ]
    )
    return df, summary


def detect_claim_anomalies(claims: pd.DataFrame) -> pd.DataFrame:
    df = claims.copy()
    monthly = (
        df.groupby(["service_month", "provider_id"], as_index=False)
        .agg(claim_count=("claim_id", "count"), denied_amount=("denied_amount", "sum"), allowed_amount=("allowed_amount", "sum"))
    )
    monthly["denial_rate"] = monthly["denied_amount"].div(monthly["allowed_amount"]).fillna(0)
    stats = monthly.groupby("provider_id")["denial_rate"].agg(["mean", "std"]).reset_index()
    monthly = monthly.merge(stats, on="provider_id", how="left")
    monthly["denial_rate_zscore"] = (monthly["denial_rate"] - monthly["mean"]) / monthly["std"].replace(0, pd.NA)
    zscore = pd.to_numeric(monthly["denial_rate_zscore"], errors="coerce").fillna(0.0)
    monthly["anomaly_flag"] = zscore.abs() >= 2.5
    return monthly.drop(columns=["mean", "std"])
