{{ config(materialized='table') }}

WITH customer_metrics AS (

    SELECT
        customer_unique_id,

        COUNT(DISTINCT customer_id) AS customer_id_count,
        COUNT(DISTINCT order_id) AS total_orders,

        SUM(
            CASE
                WHEN order_status = 'delivered'
                THEN COALESCE(total_payment_value, 0)
                ELSE 0
            END
        ) AS total_spent,

        AVG(
            CASE
                WHEN order_status = 'delivered'
                THEN total_payment_value
            END
        ) AS average_order_value,

        MIN(order_purchase_timestamp) AS first_purchase_date,
        MAX(order_purchase_timestamp) AS last_purchase_date,

        COUNT(
            DISTINCT CASE
                WHEN order_status = 'delivered' THEN order_id
            END
        ) AS delivered_orders

    FROM {{ ref('fct_orders') }}

    GROUP BY customer_unique_id
),

latest_customer_location AS (

    SELECT
        customer_unique_id,
        customer_city AS latest_city,
        customer_state AS latest_state

    FROM {{ ref('fct_orders') }}

    QUALIFY ROW_NUMBER() OVER (
        PARTITION BY customer_unique_id
        ORDER BY order_purchase_timestamp DESC, order_id DESC
    ) = 1
)

SELECT
    m.*,
    l.latest_city,
    l.latest_state,

    CASE
        WHEN m.total_orders = 1 THEN 'One-time Customer'
        WHEN m.total_orders BETWEEN 2 AND 3 THEN 'Repeat Customer'
        ELSE 'Loyal Customer'
    END AS customer_segment

FROM customer_metrics m

LEFT JOIN latest_customer_location l
    ON m.customer_unique_id = l.customer_unique_id