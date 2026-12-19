{{ config(materialized='table') }}

SELECT
    payment.order_id,
    payment.payment_sequential,
    payment.payment_type,
    payment.payment_installments,
    payment.payment_value,

    orders.customer_id,
    orders.order_status,
    orders.order_purchase_timestamp,

    DATE_TRUNC(
        'month',
        orders.order_purchase_timestamp
    ) AS purchase_month,

    CAST(
        orders.order_purchase_timestamp AS DATE
    ) AS purchase_date

FROM {{ ref('stg_order_payments') }} payment

LEFT JOIN {{ ref('stg_orders') }} orders
    ON payment.order_id = orders.order_id