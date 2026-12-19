SELECT
    oi.order_id

FROM {{ ref('fct_order_items') }} oi

LEFT JOIN {{ ref('fct_orders') }} o
    ON oi.order_id = o.order_id

WHERE o.order_id IS NULL