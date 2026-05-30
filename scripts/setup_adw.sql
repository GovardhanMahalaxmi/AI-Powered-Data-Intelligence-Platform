-- Oracle ADW Setup Script
-- Run as ADMIN user in Oracle Autonomous Data Warehouse

-- Create application user
CREATE USER data_intel IDENTIFIED BY your_secure_password;
GRANT CONNECT, RESOURCE TO data_intel;
GRANT UNLIMITED TABLESPACE TO data_intel;
GRANT SELECT ANY TABLE TO data_intel;

-- Create Bronze layer (raw ingestion)
CREATE TABLE data_intel.raw_sales (
    sale_id         NUMBER PRIMARY KEY,
    product_id      NUMBER NOT NULL,
    customer_id     NUMBER NOT NULL,
    amount          NUMBER(12, 2),
    sale_date       VARCHAR2(20),
    region          VARCHAR2(100),
    status          VARCHAR2(50),
    ingested_at     TIMESTAMP DEFAULT SYSTIMESTAMP
);

CREATE TABLE data_intel.raw_orders (
    order_id        NUMBER PRIMARY KEY,
    customer_id     NUMBER NOT NULL,
    order_date      VARCHAR2(20),
    status          VARCHAR2(50),
    total_amount    NUMBER(12, 2),
    ingested_at     TIMESTAMP DEFAULT SYSTIMESTAMP
);

-- Create KPI table for Gold layer (populated by dbt)
CREATE TABLE data_intel.kpi_daily_summary (
    kpi_date                DATE,
    total_revenue           NUMBER(15, 2),
    total_transactions      NUMBER,
    unique_customers        NUMBER,
    avg_transaction_value   NUMBER(12, 2),
    max_transaction_value   NUMBER(12, 2),
    total_orders            NUMBER,
    completed_orders        NUMBER,
    cancelled_orders        NUMBER,
    completion_rate_pct     NUMBER(5, 2),
    prev_day_revenue        NUMBER(15, 2),
    revenue_growth_pct      NUMBER(8, 2),
    dbt_updated_at          TIMESTAMP
);

-- Index for time-series queries
CREATE INDEX idx_kpi_date ON data_intel.kpi_daily_summary(kpi_date);
CREATE INDEX idx_sales_date ON data_intel.raw_sales(sale_date);
CREATE INDEX idx_orders_date ON data_intel.raw_orders(order_date);

-- Verify setup
SELECT 'Setup complete' AS status FROM dual;
SELECT table_name FROM all_tables WHERE owner = 'DATA_INTEL' ORDER BY table_name;
