# Test Cases

| Test Case | Rule | Expected Result |
|---|---|---|
| Missing NPI | NPI is null or blank | Record is flagged as invalid NPI |
| Short NPI | NPI length is not 10 digits | Record is flagged as invalid NPI |
| Placeholder TIN | TIN equals `000000000` | Record is flagged as invalid TIN |
| Short TIN | TIN length is not 9 digits | Record is flagged as invalid TIN |
| Duplicate NPI/TIN | More than one provider row shares NPI and TIN | All matching rows are flagged as duplicates |
| Stale roster | Last roster update older than 90 days from cutoff | Record is flagged as stale |
| Status conflict | In-network provider has termination date | Record is flagged for status conflict |
| Claims join | Claim provider ID exists in provider table | Claim inherits provider state, specialty, and network status |
| SLA met | Turnaround days are less than or equal to target | Work item is counted as SLA met |
| Denial anomaly | Provider monthly denial rate exceeds z-score threshold | Provider-month is flagged as anomaly |
