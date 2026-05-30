-- Silver layer: Cleaned and validated sales data
-- Applies business rules, deduplication, and type standardisation

{{
  config(
    materialized='table',
    alias='sales'
  )
}}

WITH source AS (
    SELECT * FROM {{ source('bronze', 'raw_sales') }}
),

deduplicated AS (
    SELECT *,
           ROW_NUMBER() OVER (PARTITION BY sale_id ORDER BY ingested_at DESC) AS rn
    FROM source
),

cleaned AS (
    SELECT
        sale_id,
        product_id,
        customer_id,
        -- Standardise amount — handle nulls and negatives
        CASE
            WHEN amount IS NULL OR amount < 0 THEN 0
            ELSE ROUND(amount, 2)
        END                             AS amount,
        -- Standardise date
        TRUNC(TO_DATE(sale_date, 'YYYY-MM-DD')) AS sale_date,
        -- Standardise region
        UPPER(TRIM(region))             AS region,
        NVL(UPPER(TRIM(status)), 'UNKNOWN') AS status,
        ingested_at
    FROM deduplicated
    WHERE rn = 1
      AND sale_id IS NOT NULL
      AND product_id IS NOT NULL
      AND customer_id IS NOT NULL
      AND sale_date IS NOT NULL
)

SELECT * FROM cleaned
