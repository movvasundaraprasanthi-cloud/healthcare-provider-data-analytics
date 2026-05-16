-- Healthcare Provider Data Quality, Claims Reporting, and Operational KPI Analytics
-- Dialect: ANSI-friendly SQL with PostgreSQL-style data types.

CREATE TABLE providers (
    provider_id VARCHAR(20) PRIMARY KEY,
    npi VARCHAR(10),
    tin VARCHAR(9),
    provider_name VARCHAR(150),
    organization_name VARCHAR(150),
    specialty VARCHAR(75),
    state VARCHAR(2),
    network_status VARCHAR(40),
    effective_date DATE,
    termination_date DATE,
    last_roster_update DATE,
    phone VARCHAR(20),
    address_line_1 VARCHAR(150),
    city VARCHAR(80),
    zip_code VARCHAR(10)
);

CREATE TABLE credentialing (
    credentialing_case_id VARCHAR(20) PRIMARY KEY,
    provider_id VARCHAR(20),
    application_received_date DATE,
    credentialing_status VARCHAR(40),
    primary_source_verified_flag BOOLEAN,
    license_verified_flag BOOLEAN,
    committee_decision_date DATE,
    credentialing_cycle_days INTEGER
);

CREATE TABLE claims (
    claim_id VARCHAR(20) PRIMARY KEY,
    provider_id VARCHAR(20),
    service_month VARCHAR(7),
    claim_received_date DATE,
    claim_status VARCHAR(25),
    claim_type VARCHAR(40),
    billed_amount NUMERIC(12,2),
    allowed_amount NUMERIC(12,2),
    paid_amount NUMERIC(12,2),
    denied_amount NUMERIC(12,2),
    denial_reason VARCHAR(100),
    processing_days INTEGER
);

CREATE TABLE operations_workqueue (
    work_item_id VARCHAR(20) PRIMARY KEY,
    provider_id VARCHAR(20),
    work_type VARCHAR(60),
    received_date DATE,
    closed_date DATE,
    priority VARCHAR(30),
    owner_team VARCHAR(60),
    sla_target_days INTEGER,
    turnaround_days INTEGER,
    sla_met_flag BOOLEAN
);
