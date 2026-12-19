SELECT
    p.order_id

FROM {{ ref('fct_payments') }} p

LEFT JOIN {{ ref('fct_orders') }} o
    ON p.order_id = o.order_id

WHERE o.order_id IS NULL