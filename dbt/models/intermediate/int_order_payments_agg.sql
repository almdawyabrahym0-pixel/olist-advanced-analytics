{{ config(materialized='view') }}

SELECT
    order_id,
    COUNT(*) AS payment_count,
    SUM(payment_value) AS total_payment_value,
    MAX(payment_installments) AS max_installments,
    COUNT(DISTINCT payment_type) AS payment_type_count

FROM {{ ref('stg_order_payments') }}

GROUP BY order_id