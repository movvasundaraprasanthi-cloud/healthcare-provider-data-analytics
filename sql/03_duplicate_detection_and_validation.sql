-- Duplicate detection using CTEs and window functions.

WITH normalized_provider AS (
    SELECT
        provider_id,
        npi,
        tin,
        organization_name,
        specialty,
        state,
        network_status,
        last_roster_update,
        COUNT(*) OVER (PARTITION BY npi, tin) AS npi_tin_record_count,
        ROW_NUMBER() OVER (
            PARTITION BY npi, tin
            ORDER BY last_roster_update DESC, provider_id
        ) AS survivor_rank
    FROM vw_provider_clean
    WHERE npi IS NOT NULL AND tin IS NOT NULL
),
duplicate_groups AS (
    SELECT
        npi,
        tin,
        COUNT(*) AS duplicate_records,
        STRING_AGG(provider_id, ', ' ORDER BY provider_id) AS provider_ids
    FROM normalized_provider
    GROUP BY npi, tin
    HAVING COUNT(*) > 1
)
SELECT
    np.provider_id,
    np.npi,
    np.tin,
    np.organization_name,
    np.specialty,
    np.state,
    np.network_status,
    np.npi_tin_record_count,
    CASE WHEN np.survivor_rank = 1 THEN 'Keep - most recent roster' ELSE 'Review duplicate' END AS remediation_action,
    dg.provider_ids AS duplicate_provider_id_list
FROM normalized_provider np
JOIN duplicate_groups dg
    ON np.npi = dg.npi
   AND np.tin = dg.tin
ORDER BY np.npi, np.tin, np.survivor_rank;
