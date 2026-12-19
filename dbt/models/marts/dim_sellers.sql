{{ config(materialized='table') }}

WITH seller_metrics AS (

    SELECT
        seller_id,

        COUNT(DISTINCT order_id) AS total_orders,
        COUNT(*) AS total_order_items,

        SUM(price) AS total_sales,
        SUM(freight_value) AS total_freight_value,

        AVG(price) AS average_item_price,

        MIN(shipping_limit_date) AS first_shipping_limit,
        MAX(shipping_limit_date) AS last_shipping_limit

    FROM {{ ref('stg_order_items') }}

    GROUP BY seller_id
)

SELECT
    s.seller_id,
    s.zip_code_prefix,
    s.seller_city,
    s.seller_state,

    COALESCE(m.total_orders, 0) AS total_orders,
    COALESCE(m.total_order_items, 0) AS total_order_items,
    COALESCE(m.total_sales, 0) AS total_sales,
    COALESCE(m.total_freight_value, 0) AS total_freight_value,
    m.average_item_price,

    m.first_shipping_limit,
    m.last_shipping_limit

FROM {{ ref('stg_sellers') }} s

LEFT JOIN seller_metrics m
    ON s.seller_id = m.seller_id