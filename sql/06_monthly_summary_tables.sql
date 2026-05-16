-- Materialized monthly summary tables for BI tools.

CREATE TABLE IF NOT EXISTS monthly_claims_summary AS
SELECT
    service_month,
    p.state,
    p.specialty,
    p.network_status,
    COUNT(*) AS claim_count,
    SUM(CASE WHEN c.claim_status = 'Paid' THEN 1 ELSE 0 END) AS paid_claims,
    SUM(CASE WHEN c.claim_status = 'Denied' THEN 1 ELSE 0 END) AS denied_claims,
    SUM(c.billed_amount) AS billed_amount,
    SUM(c.allowed_amount) AS allowed_amount,
    SUM(c.paid_amount) AS paid_amount,
    SUM(c.denied_amount) AS denied_amount,
    AVG(c.processing_days) AS avg_processing_days,
    CURRENT_DATE AS table_refresh_date
FROM claims c
LEFT JOIN vw_provider_clean p
    ON c.provider_id = p.provider_id
GROUP BY service_month, p.state, p.specialty, p.network_status;

CREATE TABLE IF NOT EXISTS provider_quality_monthly AS
WITH validation AS (
    SELECT
        provider_id,
        state,
        specialty,
        network_status,
        CASE WHEN npi IS NULL OR LENGTH(npi) <> 10 THEN 1 ELSE 0 END AS invalid_npi_flag,
        CASE WHEN tin IS NULL OR LENGTH(tin) <> 9 OR tin = '000000000' THEN 1 ELSE 0 END AS invalid_tin_flag,
        CASE WHEN last_roster_update < DATE '2026-01-31' THEN 1 ELSE 0 END AS stale_roster_flag
    FROM vw_provider_clean
)
SELECT
    DATE_TRUNC('month', CURRENT_DATE)::DATE AS report_month,
    state,
    specialty,
    network_status,
    COUNT(*) AS provider_records,
    SUM(invalid_npi_flag) AS invalid_npi_records,
    SUM(invalid_tin_flag) AS invalid_tin_records,
    SUM(stale_roster_flag) AS stale_roster_records,
    ROUND(1 - (SUM(invalid_npi_flag + invalid_tin_flag + stale_roster_flag) * 1.0 / NULLIF(COUNT(*) * 3, 0)), 4) AS provider_quality_rate
FROM validation
GROUP BY state, specialty, network_status;
