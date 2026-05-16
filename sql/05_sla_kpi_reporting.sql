-- Operations SLA reporting for provider data, credentialing, and claims operations.

WITH workqueue_base AS (
    SELECT
        work_item_id,
        provider_id,
        work_type,
        DATE_TRUNC('month', received_date)::DATE AS report_month,
        owner_team,
        priority,
        sla_target_days,
        turnaround_days,
        sla_met_flag,
        CASE WHEN closed_date IS NULL THEN 1 ELSE 0 END AS open_flag
    FROM operations_workqueue
),
team_monthly AS (
    SELECT
        report_month,
        owner_team,
        work_type,
        priority,
        COUNT(*) AS work_items,
        SUM(open_flag) AS open_items,
        AVG(turnaround_days) AS avg_turnaround_days,
        SUM(CASE WHEN sla_met_flag THEN 1 ELSE 0 END) * 1.0 / COUNT(*) AS sla_met_rate
    FROM workqueue_base
    GROUP BY report_month, owner_team, work_type, priority
)
SELECT
    report_month,
    owner_team,
    work_type,
    priority,
    work_items,
    open_items,
    ROUND(avg_turnaround_days, 2) AS avg_turnaround_days,
    ROUND(sla_met_rate, 4) AS sla_met_rate,
    RANK() OVER (
        PARTITION BY report_month
        ORDER BY sla_met_rate ASC, open_items DESC
    ) AS operational_risk_rank
FROM team_monthly
ORDER BY report_month, operational_risk_rank;
