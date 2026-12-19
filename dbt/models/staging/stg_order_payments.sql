{{ config(materialized='view') }}

SELECT
    TRIM(CAST(order_id AS VARCHAR)) AS order_id,
    TRY_CAST(payment_sequential AS INTEGER) AS payment_sequential,
    LOWER(TRIM(payment_type)) AS payment_type,
    TRY_CAST(payment_installments AS INTEGER) AS payment_installments,
    TRY_CAST(payment_value AS DECIMAL(12,2)) AS payment_value

FROM {{ source('olist', 'order_payments') }}
WHERE order_id IS NOT NULL