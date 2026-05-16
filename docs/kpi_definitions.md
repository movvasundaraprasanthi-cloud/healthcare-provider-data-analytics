# KPI Definitions

| KPI | Definition | Business Use |
|---|---|---|
| Provider Data Quality Score | 100-point score reduced by invalid NPI, invalid TIN, duplicate identity, stale roster, and status conflict defects | Prioritize provider data remediation |
| Invalid NPI Count | Provider rows where NPI is missing or not 10 digits | Prevent claim routing and directory issues |
| Invalid TIN Count | Provider rows where TIN is missing, not 9 digits, or placeholder zeros | Reduce billing identity defects |
| Duplicate NPI/TIN Count | Provider rows sharing the same NPI and TIN combination | Identify provider identity survivorship issues |
| Stale Roster Count | Provider rows not updated within 90 days of reporting cutoff | Track directory accuracy risk |
| Claims Denial Rate | Denied claims divided by total claims | Monitor avoidable claim friction |
| Denied Amount | Sum of denied claim dollars | Estimate financial impact |
| Paid-to-Allowed Ratio | Paid amount divided by allowed amount | Monitor payment realization |
| Average Processing Days | Mean claim processing turnaround days | Track claim operations efficiency |
| Credentialing Approval Rate | Approved credentialing cases divided by total cases | Monitor network onboarding throughput |
| Credentialing Cycle Days | Days from application received to decision or cutoff | Track credentialing timeliness |
| PSV Completion Rate | Primary source verified cases divided by total cases | Monitor compliance readiness |
| SLA Met Rate | Work items completed within SLA target divided by total work items | Track operations performance |
| Open Backlog | Count of work items without closed date | Monitor unresolved operational workload |
