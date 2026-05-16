-- Monthly claims trends by provider attributes.

WITH claims_provider AS (
    SELECT
        c.claim_id,
        c.provider_id,
        c.service_month,
        c.claim_status,
        c.claim_type,
        c.billed_amount,
        c.allowed_amount,
        c.paid_amount,
        c.denied_amount,
        c.denial_reason,
        c.processing_days,
        p.state,
        p.specialty,
        p.network_status
    FROM claims c
    LEFT JOIN vw_provider_clean p
        ON c.provider_id = p.provider_id
),
monthly_claims AS (
    SELECT
        service_month,
        state,
        specialty,
        network_status,
        COUNT(*) AS claim_count,
        SUM(CASE WHEN claim_status = 'Denied' THEN 1 ELSE 0 END) AS denied_claims,
        SUM(CASE WHEN claim_status = 'Paid' THEN 1 ELSE 0 END) AS paid_claims,
        SUM(billed_amount) AS billed_amount,
        SUM(allowed_amount) AS allowed_amount,
        SUM(paid_amount) AS paid_amount,
        SUM(denied_amount) AS denied_amount,
        AVG(processing_days) AS avg_processing_days
    FROM claims_provider
    GROUP BY service_month, state, specialty, network_status
)
SELECT
    service_month,
    state,
    specialty,
    network_status,
    claim_count,
    paid_claims,
    denied_claims,
    ROUND(denied_claims * 1.0 / NULLIF(claim_count, 0), 4) AS denial_rate,
    billed_amount,
    allowed_amount,
    paid_amount,
    denied_amount,
    ROUND(paid_amount / NULLIF(allowed_amount, 0), 4) AS paid_to_allowed_ratio,
    ROUND(avg_processing_days, 2) AS avg_processing_days,
    ROUND(
        denied_claims * 1.0 / NULLIF(claim_count, 0)
        - LAG(denied_claims * 1.0 / NULLIF(claim_count, 0)) OVER (
            PARTITION BY state, specialty, network_status
            ORDER BY service_month
        ),
        4
    ) AS denial_rate_month_over_month_change
FROM monthly_claims
ORDER BY service_month, state, specialty, network_status;
