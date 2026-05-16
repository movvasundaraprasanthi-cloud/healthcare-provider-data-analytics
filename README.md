# Healthcare Provider Data Analytics

Industry-style portfolio project for provider data quality, claims reporting, credentialing operations, and operational KPI analytics.

This repository is designed for roles such as Data Analyst, Business Analyst, Healthcare Data Analyst, BI Analyst, Operations Analyst, and Provider Data Management Analyst.

## Project Overview

Healthcare payer and provider network teams depend on accurate provider data to process claims correctly, maintain directory compliance, reduce avoidable denials, and manage operational service levels. Incomplete NPIs, invalid TINs, stale rosters, duplicate provider identities, and credentialing delays can create claim denials, manual rework, compliance exposure, and poor provider/member experience.

This project simulates a realistic analytics delivery for a healthcare operations team. It creates synthetic data, validates provider records, analyzes claims denial trends, measures credentialing throughput, tracks SLA performance, and exports BI-ready datasets for Power BI or Tableau.

All datasets are synthetic. No real patient data, member data, provider data, PHI, or PII is used.

## Business Problem

Provider data quality issues often appear upstream but create measurable downstream operational impact:

- Claims deny because provider identifiers or credentialing status are incomplete.
- Provider directory records become stale and create compliance risk.
- Duplicate provider identities make claims attribution and remediation ownership unclear.
- Workqueue backlogs delay roster updates, credentialing reviews, and claim rework.
- Leadership needs monthly KPI reporting that connects data quality, claims outcomes, and operational performance.

## Objectives

- Generate realistic synthetic healthcare provider, claims, credentialing, and operations data.
- Build SQL logic for data cleaning, duplicate detection, provider validation, joins, CTEs, window functions, trend analysis, SLA reporting, and monthly summary tables.
- Build Python pandas workflows for data validation, anomaly detection, quality scoring, and export-ready datasets.
- Produce Power BI/Tableau-ready CSV outputs.
- Document business rules, KPI definitions, assumptions, validation checks, and stakeholder insights.
- Present the project in a recruiter-friendly, GitHub-ready format.

## Architecture

```text
Synthetic source extracts
        |
        v
data/raw/
        |
        v
Python validation and reporting pipeline
src/generate_synthetic_data.py
src/quality_checks.py
src/build_reporting_outputs.py
        |
        v
data/processed/              data/exports/
quality-scored datasets      BI-ready CSV extracts
        |
        v
SQL analytics layer + dashboard specification + documentation
sql/                         dashboards/        docs/
```

## Repository Structure

```text
data/
  raw/                  Synthetic source extracts
  processed/            Validated and scored analytical datasets
  exports/              Power BI/Tableau-ready CSV outputs
sql/                    SQL scripts for cleaning, validation, joins, KPIs, trends
notebooks/              Analyst workflow notebook outline
dashboards/             Dashboard specification and screenshot placeholders
reports/                Executive summary output
docs/                   Data dictionary, assumptions, KPIs, BRD, tests, checklist
src/                    Python generation, validation, and reporting pipeline
tests/                  Unit tests for quality rules
```

## Tools Used

- SQL for data modeling, joins, CTEs, window functions, validation logic, claims trend analysis, and KPI summary tables
- Python for synthetic data generation and automated reporting workflows
- pandas and NumPy for data quality checks, anomaly detection, transformations, and export datasets
- pytest for validation rule tests
- Power BI/Tableau-ready CSV outputs for dashboard development
- Markdown documentation for business requirements and analytics governance

## Dataset Summary

| Dataset | Description | Rows |
|---|---:|---:|
| `data/raw/providers.csv` | Synthetic provider roster with identifiers, specialty, state, status, and roster dates | 434 |
| `data/raw/claims.csv` | Synthetic claim-level financial and operational records | 9,600 |
| `data/raw/credentialing.csv` | Synthetic credentialing cases, verification flags, and cycle time | 434 |
| `data/raw/operations_workqueue.csv` | Synthetic provider operations work items with SLA targets | 2,600 |

## SQL Methodology

The SQL layer is written to resemble an analytics warehouse workflow:

- `01_create_tables.sql`: source table definitions
- `02_provider_data_cleaning.sql`: provider standardization and validation issue detection
- `03_duplicate_detection_and_validation.sql`: duplicate NPI/TIN detection using CTEs and window functions
- `04_claims_trend_analysis.sql`: claims-to-provider joins and monthly denial trend reporting
- `05_sla_kpi_reporting.sql`: operations SLA and backlog reporting
- `06_monthly_summary_tables.sql`: BI-ready monthly summary tables
- `07_provider_claims_risk_model.sql`: composite provider risk scoring logic

## Python Methodology

- `src/generate_synthetic_data.py` creates synthetic provider, claims, credentialing, and workqueue data with realistic data defects.
- `src/quality_checks.py` contains reusable validation and anomaly detection logic.
- `src/build_reporting_outputs.py` creates processed datasets, executive scorecards, and BI-ready CSV outputs.
- `tests/test_quality_rules.py` verifies core provider validation behavior.

## KPIs

- Provider data quality score
- Invalid or missing NPI count
- Invalid or placeholder TIN count
- Duplicate NPI/TIN provider identity count
- Stale roster record count
- Claims denial rate
- Denied amount
- Paid-to-allowed ratio
- Average claim processing days
- Credentialing approval rate
- Credentialing cycle time
- Primary source verification completion rate
- License verification completion rate
- Operations SLA met rate
- Open work item backlog
- Average operational turnaround days

## Business Insights

1. Provider records in pending credentialing status show elevated denial activity, especially where denial reasons indicate credentialing was not complete.
2. Duplicate NPI/TIN combinations create claims attribution and provider identity survivorship risk, making them a high-priority remediation group.
3. Stale roster records are a directory accuracy risk even when claim volumes appear stable, so roster aging should be monitored as an operational KPI.
4. Claims denial trends should be reviewed by specialty, state, and network status because enterprise-level averages can hide concentrated operational issues.
5. SLA performance is most actionable when segmented by owner team, work type, and priority instead of reported only as one aggregate metric.
6. Credentialing cycle time should be interpreted alongside verification completion rates to distinguish speed from quality.
7. Composite provider risk scoring helps operations leaders prioritize records that combine data defects, credentialing risk, denial pressure, and financial exposure.

## Dashboard Screenshots

Dashboard screenshots can be added to `dashboards/screenshots/` after building the Power BI or Tableau report.

Recommended dashboard pages:

- Executive KPI Scorecard
- Provider Data Quality Monitor
- Claims Denial Trend Analysis
- Credentialing Operations Performance
- SLA and Workqueue Backlog
- Provider Risk Prioritization

## BI-Ready Outputs

Generated files in `data/exports/`:

- `executive_kpi_scorecard.csv`
- `powerbi_monthly_claims_summary.csv`
- `powerbi_operations_sla_summary.csv`
- `powerbi_credentialing_summary.csv`
- `powerbi_provider_quality_detail.csv`

## Setup Instructions

Install dependencies:

```bash
pip install -r requirements.txt
```

Generate synthetic source data:

```bash
python src/generate_synthetic_data.py
```

Build processed and BI-ready outputs:

```bash
python src/build_reporting_outputs.py
```

Run tests:

```bash
python -m pytest
```

## Validation

The project includes automated checks for:

- Invalid NPI format
- Invalid or placeholder TIN
- Duplicate provider billing identity
- Stale roster records
- Status and termination conflicts
- Monthly denial anomalies

Latest local test result:

```text
2 passed
```

## Recruiter-Friendly Summary

Built an end-to-end healthcare analytics portfolio project using SQL, Python, pandas, and BI-ready CSV outputs to evaluate provider data quality, claims denials, credentialing operations, and SLA performance. The project demonstrates realistic healthcare business logic, production-style folder organization, documented KPI definitions, automated quality checks, and stakeholder-ready business insights.

## Resume Bullet Points

- Built an end-to-end healthcare analytics project using SQL and Python to evaluate provider data quality, claims denial trends, credentialing cycle time, and operational SLA performance across synthetic payer datasets.
- Developed SQL scripts using joins, CTEs, window functions, duplicate detection, provider validation logic, claims trend analysis, and monthly KPI summary tables for BI reporting.
- Automated pandas-based quality checks, anomaly detection, provider risk scoring, and Power BI/Tableau-ready CSV exports to support operational decision-making.
- Documented business requirements, KPI definitions, data dictionary, validation checklist, test cases, and stakeholder insights to simulate a production analytics delivery package.
