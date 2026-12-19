{{ config(materialized='table') }}

SELECT
    purchase_month,

    COUNT(DISTINCT order_id) AS total_orders,

    COUNT(DISTINCT CASE
        WHEN order_status = 'delivered'
        THEN order_id
    END) AS delivered_orders,

    COUNT(DISTINCT CASE
        WHEN order_status = 'canceled'
        THEN order_id
    END) AS canceled_orders,

    SUM(COALESCE(total_items, 0)) AS total_items_sold,

    SUM(CASE
        WHEN order_status = 'delivered'
        THEN COALESCE(items_gross_value, 0)
        ELSE 0
    END) AS product_revenue,

    SUM(CASE
        WHEN order_status = 'delivered'
        THEN COALESCE(total_freight_value, 0)
        ELSE 0
    END) AS freight_revenue,

    SUM(CASE
        WHEN order_status = 'delivered'
        THEN COALESCE(total_payment_value, 0)
        ELSE 0
    END) AS total_customer_payments,

    ROUND(
        SUM(CASE
            WHEN order_status = 'delivered'
            THEN COALESCE(items_gross_value, 0)
            ELSE 0
        END)
        /
        NULLIF(
            COUNT(DISTINCT CASE
                WHEN order_status = 'delivered'
                THEN order_id
            END),
            0
        ),
        2
    ) AS average_order_value

FROM {{ ref('fct_orders') }}

GROUP BY purchase_month