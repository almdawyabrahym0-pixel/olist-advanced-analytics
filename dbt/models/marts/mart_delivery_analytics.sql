{{ config(materialized='table') }}

SELECT
    DATE_TRUNC(
        'month',
        order_purchase_timestamp
    ) AS purchase_month,

    COUNT(*) AS total_orders,

    COUNT(
        CASE
            WHEN delivery_performance = 'On Time'
            THEN 1
        END
    ) AS on_time_orders,

    COUNT(
        CASE
            WHEN delivery_performance = 'Late'
            THEN 1
        END
    ) AS late_orders,

    ROUND(
        AVG(actual_delivery_days),
        2
    ) AS average_actual_delivery_days,

    ROUND(
        AVG(estimated_delivery_days),
        2
    ) AS average_estimated_delivery_days,

    ROUND(
        100.0 * COUNT(
            CASE
                WHEN delivery_performance = 'Late'
                THEN 1
            END
        ) / NULLIF(
            COUNT(
                CASE
                    WHEN delivery_performance IS NOT NULL
                    THEN 1
                END
            ),
            0
        ),
        2
    ) AS late_delivery_rate_pct,

    ROUND(
        AVG(
            CASE
                WHEN delivery_performance = 'Late'
                THEN actual_delivery_days - estimated_delivery_days
            END
        ),
        2
    ) AS average_delay_days

FROM {{ ref('fct_orders') }}

WHERE order_delivered_customer_date IS NOT NULL

GROUP BY 1