SELECT
    r.order_id

FROM {{ ref('fct_reviews') }} r

LEFT JOIN {{ ref('fct_orders') }} o
    ON r.order_id = o.order_id

WHERE o.order_id IS NULL