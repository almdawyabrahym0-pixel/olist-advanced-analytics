SELECT
    oi.product_id

FROM {{ ref('fct_order_items') }} oi

LEFT JOIN {{ ref('dim_products') }} p
    ON oi.product_id = p.product_id

WHERE p.product_id IS NULL