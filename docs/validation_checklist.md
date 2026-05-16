# Validation Checklist

- [ ] Confirm raw files exist in `data/raw/`.
- [ ] Confirm processed files are generated in `data/processed/`.
- [ ] Confirm BI exports are generated in `data/exports/`.
- [ ] Review invalid NPI count for expected seeded defects.
- [ ] Review invalid TIN count for expected seeded defects.
- [ ] Review duplicate NPI/TIN population.
- [ ] Confirm no patient names, member IDs, DOBs, SSNs, or PHI-like fields are present.
- [ ] Reconcile monthly claim counts between raw claims and monthly summary.
- [ ] Validate denied claims and denied amount calculations.
- [ ] Validate SLA target mapping by priority.
- [ ] Validate credentialing cycle day logic for closed and open cases.
- [ ] Run `pytest` and confirm validation tests pass.
