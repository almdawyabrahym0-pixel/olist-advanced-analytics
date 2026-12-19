{{ config(materialized='table') }}

SELECT
    oi.order_id,
    oi.order_item_id,
    oi.product_id,
    oi.seller_id,

    o.customer_id,
    o.order_status,
    o.order_purchase_timestamp,

    p.product_category_name,
    p.product_category_english,

    s.seller_city,
    s.seller_state,

    oi.shipping_limit_date,

    oi.price,
    oi.freight_value,

    oi.price + oi.freight_value AS item_total_value,

    DATE_TRUNC(
        'month',
        o.order_purchase_timestamp
    ) AS purchase_month,

    CAST(
        o.order_purchase_timestamp AS DATE
    ) AS purchase_date

FROM {{ ref('stg_order_items') }} oi

LEFT JOIN {{ ref('stg_orders') }} o
    ON oi.order_id = o.order_id

LEFT JOIN {{ ref('dim_products') }} p
    ON oi.product_id = p.product_id

LEFT JOIN {{ ref('dim_sellers') }} s
    ON oi.seller_id = s.seller_id