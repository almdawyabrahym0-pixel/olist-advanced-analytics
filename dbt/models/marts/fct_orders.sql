{{ config(materialized='table') }}

SELECT
    order_id,
    customer_id,
    customer_unique_id,
    customer_city,
    customer_state,

    order_status,
    order_purchase_timestamp,
    order_approved_at,
    order_delivered_carrier_date,
    order_delivered_customer_date,
    order_estimated_delivery_date,

    DATE_TRUNC('month', order_purchase_timestamp) AS purchase_month,
    CAST(order_purchase_timestamp AS DATE) AS purchase_date,

    total_items,
    unique_products,
    unique_sellers,

    items_gross_value,
    total_freight_value,
    items_total_value,
    average_item_price,

    payment_count,
    total_payment_value,
    max_installments,
    payment_type_count,

    review_count,
    average_review_score,

    actual_delivery_days,
    estimated_delivery_days,
    delivery_performance,
    is_late_delivery

FROM {{ ref('int_orders_enriched') }}