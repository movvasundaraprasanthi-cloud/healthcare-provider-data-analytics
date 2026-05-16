import pandas as pd

from src.quality_checks import validate_providers


def test_invalid_npi_and_tin_are_flagged():
    providers = pd.DataFrame(
        {
            "provider_id": ["P1", "P2"],
            "npi": ["123", "1234567890"],
            "tin": ["000000000", "765432109"],
            "network_status": ["In Network", "In Network"],
            "termination_date": [pd.NaT, pd.NaT],
            "last_roster_update": [pd.Timestamp("2025-01-01"), pd.Timestamp("2026-03-01")],
        }
    )

    scored, summary = validate_providers(providers)

    assert scored.loc[0, "npi_valid_flag"] == False
    assert scored.loc[0, "tin_valid_flag"] == False
    assert summary["failed_records"].sum() >= 2


def test_duplicate_billing_identity_is_flagged():
    providers = pd.DataFrame(
        {
            "provider_id": ["P1", "P2"],
            "npi": ["1234567890", "1234567890"],
            "tin": ["765432109", "765432109"],
            "network_status": ["In Network", "Pending Credentialing"],
            "termination_date": [pd.NaT, pd.NaT],
            "last_roster_update": [pd.Timestamp("2026-03-01"), pd.Timestamp("2026-03-01")],
        }
    )

    scored, _ = validate_providers(providers)

    assert scored["duplicate_npi_tin_flag"].all()
