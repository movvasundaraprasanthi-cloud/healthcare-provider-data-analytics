-- Standardize provider roster attributes before quality scoring.

CREATE OR REPLACE VIEW vw_provider_clean AS
SELECT
    provider_id,
    NULLIF(TRIM(npi), '') AS npi,
    NULLIF(TRIM(tin), '') AS tin,
    INITCAP(TRIM(provider_name)) AS provider_name,
    INITCAP(TRIM(organization_name)) AS organization_name,
    INITCAP(TRIM(specialty)) AS specialty,
    UPPER(TRIM(state)) AS state,
    INITCAP(TRIM(network_status)) AS network_status,
    effective_date,
    termination_date,
    last_roster_update,
    REGEXP_REPLACE(phone, '[^0-9]', '', 'g') AS phone_digits,
    INITCAP(TRIM(address_line_1)) AS address_line_1,
    INITCAP(TRIM(city)) AS city,
    LEFT(TRIM(zip_code), 5) AS zip5
FROM providers;

-- Records needing manual provider data management review.
SELECT
    provider_id,
    npi,
    tin,
    provider_name,
    network_status,
    last_roster_update,
    CASE
        WHEN npi IS NULL OR LENGTH(npi) <> 10 THEN 'Invalid NPI'
        WHEN tin IS NULL OR LENGTH(tin) <> 9 OR tin = '000000000' THEN 'Invalid TIN'
        WHEN network_status = 'In Network' AND termination_date IS NOT NULL THEN 'Status/termination conflict'
        WHEN last_roster_update < DATE '2026-01-31' THEN 'Stale roster'
        ELSE 'Pass'
    END AS validation_issue
FROM vw_provider_clean
WHERE
    npi IS NULL
    OR LENGTH(npi) <> 10
    OR tin IS NULL
    OR LENGTH(tin) <> 9
    OR tin = '000000000'
    OR (network_status = 'In Network' AND termination_date IS NOT NULL)
    OR last_roster_update < DATE '2026-01-31';
