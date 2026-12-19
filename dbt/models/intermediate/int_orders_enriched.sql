{{ config(materialized='view') }}

SELECT
    o.order_id,
    o.customer_id,

    c.customer_unique_id,
    c.customer_city,
    c.customer_state,

    o.order_status,
    o.order_purchase_timestamp,
    o.order_approved_at,
    o.order_delivered_carrier_date,
    o.order_delivered_customer_date,
    o.order_estimated_delivery_date,

    oi.total_items,
    oi.unique_products,
    oi.unique_sellers,
    oi.items_gross_value,
    oi.total_freight_value,
    oi.items_total_value,
    oi.average_item_price,

    p.payment_count,
    p.total_payment_value,
    p.max_installments,
    p.payment_type_count,

    r.review_count,
    r.average_review_score,
    r.minimum_review_score,
    r.maximum_review_score,

    DATE_DIFF(
        'day',
        o.order_purchase_timestamp,
        o.order_delivered_customer_date
    ) AS actual_delivery_days,

    DATE_DIFF(
        'day',
        o.order_purchase_timestamp,
        o.order_estimated_delivery_date
    ) AS estimated_delivery_days,

    CASE
        WHEN o.order_delivered_customer_date IS NULL THEN NULL
        WHEN o.order_delivered_customer_date <= o.order_estimated_delivery_date
            THEN 'On Time'
        ELSE 'Late'
    END AS delivery_performance,

    CASE
        WHEN o.order_delivered_customer_date IS NULL THEN NULL
        WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date
            THEN TRUE
        ELSE FALSE
    END AS is_late_delivery

FROM {{ ref('stg_orders') }} o

LEFT JOIN {{ ref('stg_customers') }} c
    ON o.customer_id = c.customer_id

LEFT JOIN {{ ref('int_order_items_agg') }} oi
    ON o.order_id = oi.order_id

LEFT JOIN {{ ref('int_order_payments_agg') }} p
    ON o.order_id = p.order_id

LEFT JOIN {{ ref('int_order_reviews_agg') }} r
    ON o.order_id = r.order_id

    