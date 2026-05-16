# Data Dictionary

## providers.csv

| Field | Description |
|---|---|
| provider_id | Synthetic unique provider roster identifier |
| npi | Synthetic 10-digit National Provider Identifier-like value |
| tin | Synthetic 9-digit Tax Identification Number-like value |
| provider_name | Synthetic provider or group display name |
| organization_name | Synthetic parent organization |
| specialty | Provider specialty category |
| state | Provider service state |
| network_status | In Network, Out of Network, Pending Credentialing, or Terminated |
| effective_date | Provider network effective date |
| termination_date | Provider network termination date, when applicable |
| last_roster_update | Most recent provider roster maintenance date |
| phone | Synthetic business phone number |
| address_line_1 | Synthetic business address line |
| city | Synthetic city |
| zip_code | Synthetic zip-like value |

## credentialing.csv

| Field | Description |
|---|---|
| credentialing_case_id | Synthetic credentialing case identifier |
| provider_id | Provider roster identifier |
| application_received_date | Date the credentialing application was received |
| credentialing_status | Approved, Pending, Denied, or Committee Review |
| primary_source_verified_flag | Whether primary source verification is complete |
| license_verified_flag | Whether license verification is complete |
| committee_decision_date | Credentialing committee decision date, when applicable |
| credentialing_cycle_days | Days from receipt to decision or reporting cutoff |

## claims.csv

| Field | Description |
|---|---|
| claim_id | Synthetic claim identifier |
| provider_id | Provider associated with the claim |
| service_month | Claim service month |
| claim_received_date | Date claim was received |
| claim_status | Paid, Denied, Pended, or Adjusted |
| claim_type | Professional, Facility, Pharmacy, or Behavioral |
| billed_amount | Synthetic billed amount |
| allowed_amount | Synthetic allowed amount |
| paid_amount | Synthetic paid amount |
| denied_amount | Synthetic denied amount |
| denial_reason | Denial category when claim is denied |
| processing_days | Days required to process claim |

## operations_workqueue.csv

| Field | Description |
|---|---|
| work_item_id | Synthetic operations work item identifier |
| provider_id | Provider tied to the work item |
| work_type | Roster Update, Credentialing Review, Claim Rework, or Directory Validation |
| received_date | Work item received date |
| closed_date | Work item closed date, when complete |
| priority | Standard, High, or Regulatory |
| owner_team | Responsible operations team |
| sla_target_days | SLA target based on priority |
| turnaround_days | Days from receipt to closure or reporting cutoff |
| sla_met_flag | Whether work item met SLA target |
