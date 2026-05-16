-- Provider-level claims and data quality risk view for prioritizing remediation.

WITH provider_quality AS (
    SELECT
        provider_id,
        npi,
        tin,
        state,
        specialty,
        network_status,
        CASE WHEN npi IS NULL OR LENGTH(npi) <> 10 THEN 1 ELSE 0 END AS invalid_npi_flag,
        CASE WHEN tin IS NULL OR LENGTH(tin) <> 9 OR tin = '000000000' THEN 1 ELSE 0 END AS invalid_tin_flag,
        CASE WHEN last_roster_update < DATE '2026-01-31' THEN 1 ELSE 0 END AS stale_roster_flag
    FROM vw_provider_clean
),
claim_rollup AS (
    SELECT
        provider_id,
        COUNT(*) AS claim_count,
        SUM(CASE WHEN claim_status = 'Denied' THEN 1 ELSE 0 END) AS denied_claims,
        SUM(allowed_amount) AS allowed_amount,
        SUM(denied_amount) AS denied_amount,
        AVG(processing_days) AS avg_processing_days
    FROM claims
    GROUP BY provider_id
),
risk_scoring AS (
    SELECT
        pq.provider_id,
        pq.state,
        pq.specialty,
        pq.network_status,
        cr.claim_count,
        cr.denied_claims,
        cr.denied_claims * 1.0 / NULLIF(cr.claim_count, 0) AS denial_rate,
        cr.denied_amount,
        cr.avg_processing_days,
        pq.invalid_npi_flag,
        pq.invalid_tin_flag,
        pq.stale_roster_flag,
        (
            COALESCE(pq.invalid_npi_flag, 0) * 30
            + COALESCE(pq.invalid_tin_flag, 0) * 25
            + COALESCE(pq.stale_roster_flag, 0) * 15
            + CASE WHEN cr.denied_claims * 1.0 / NULLIF(cr.claim_count, 0) >= 0.20 THEN 25 ELSE 0 END
            + CASE WHEN pq.network_status = 'Pending Credentialing' THEN 20 ELSE 0 END
        ) AS composite_risk_score
    FROM provider_quality pq
    LEFT JOIN claim_rollup cr
        ON pq.provider_id = cr.provider_id
)
SELECT
    *,
    NTILE(5) OVER (ORDER BY composite_risk_score DESC, denied_amount DESC NULLS LAST) AS risk_quintile
FROM risk_scoring
ORDER BY composite_risk_score DESC, denied_amount DESC NULLS LAST;
