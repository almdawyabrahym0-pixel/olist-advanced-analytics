{{ config(materialized='table') }}

SELECT
    seller_id,
    seller_city,
    seller_state,

    total_orders,
    total_order_items,

    ROUND(total_sales, 2) AS total_sales,

    ROUND(total_freight_value, 2) AS total_freight_value,

    ROUND(average_item_price, 2) AS average_item_price,

    first_shipping_limit,
    last_shipping_limit,

    CASE
        WHEN total_sales >= 10000 THEN 'High Performer'
        WHEN total_sales >= 3000 THEN 'Medium Performer'
        ELSE 'Low Performer'
    END AS seller_performance_segment

FROM {{ ref('dim_sellers') }}