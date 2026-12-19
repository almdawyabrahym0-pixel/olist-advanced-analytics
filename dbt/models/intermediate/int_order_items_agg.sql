{{ config(materialized='view') }}

SELECT
    order_id,
    COUNT(*) AS total_items,
    COUNT(DISTINCT product_id) AS unique_products,
    COUNT(DISTINCT seller_id) AS unique_sellers,
    SUM(price) AS items_gross_value,
    SUM(freight_value) AS total_freight_value,
    SUM(price + freight_value) AS items_total_value,
    AVG(price) AS average_item_price

FROM {{ ref('stg_order_items') }}

GROUP BY order_id