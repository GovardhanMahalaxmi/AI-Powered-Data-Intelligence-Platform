-- Gold layer: Daily KPI summary for AI insight generation
-- Aggregates sales, orders, and customer metrics into a single KPI table

{{
  config(
    materialized='table',
    alias='kpi_daily_summary'
  )
}}

WITH daily_sales AS (
    SELECT
        TRUNC(sale_date)        AS kpi_date,
        SUM(amount)             AS total_revenue,
        COUNT(*)                AS total_transactions,
        COUNT(DISTINCT customer_id) AS unique_customers,
        AVG(amount)             AS avg_transaction_value,
        MAX(amount)             AS max_transaction_value
    FROM {{ source('silver', 'sales') }}
    WHERE sale_date >= SYSDATE - 365
    GROUP BY TRUNC(sale_date)
),

daily_orders AS (
    SELECT
        TRUNC(order_date)       AS kpi_date,
        COUNT(*)                AS total_orders,
        SUM(CASE WHEN status = 'COMPLETED' THEN 1 ELSE 0 END) AS completed_orders,
        SUM(CASE WHEN status = 'CANCELLED' THEN 1 ELSE 0 END) AS cancelled_orders,
        ROUND(
            SUM(CASE WHEN status = 'COMPLETED' THEN 1 ELSE 0 END)
            / NULLIF(COUNT(*), 0) * 100, 2
        )                       AS completion_rate_pct
    FROM {{ source('silver', 'orders') }}
    WHERE order_date >= SYSDATE - 365
    GROUP BY TRUNC(order_date)
)

SELECT
    s.kpi_date,
    s.total_revenue,
    s.total_transactions,
    s.unique_customers,
    ROUND(s.avg_transaction_value, 2)       AS avg_transaction_value,
    s.max_transaction_value,
    o.total_orders,
    o.completed_orders,
    o.cancelled_orders,
    o.completion_rate_pct,
    -- Revenue trend vs previous day
    LAG(s.total_revenue) OVER (ORDER BY s.kpi_date) AS prev_day_revenue,
    ROUND(
        (s.total_revenue - LAG(s.total_revenue) OVER (ORDER BY s.kpi_date))
        / NULLIF(LAG(s.total_revenue) OVER (ORDER BY s.kpi_date), 0) * 100, 2
    )                                               AS revenue_growth_pct,
    SYSTIMESTAMP                                    AS dbt_updated_at
FROM daily_sales s
LEFT JOIN daily_orders o ON s.kpi_date = o.kpi_date
ORDER BY s.kpi_date DESC
