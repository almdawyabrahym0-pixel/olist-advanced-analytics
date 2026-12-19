{{ config(materialized='table') }}

SELECT
    customer_segment,

    COUNT(*) AS total_customers,

    SUM(total_orders) AS total_orders,

    SUM(delivered_orders) AS delivered_orders,

    ROUND(SUM(total_spent), 2) AS total_customer_spending,

    ROUND(AVG(total_spent), 2) AS average_customer_spending,

    ROUND(AVG(average_order_value), 2) AS average_order_value,

    ROUND(AVG(total_orders), 2) AS average_orders_per_customer

FROM {{ ref('dim_customers') }}

GROUP BY customer_segment