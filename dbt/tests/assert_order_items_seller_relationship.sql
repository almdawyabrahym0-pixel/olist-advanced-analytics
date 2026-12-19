SELECT
    oi.seller_id

FROM {{ ref('fct_order_items') }} oi

LEFT JOIN {{ ref('dim_sellers') }} s
    ON oi.seller_id = s.seller_id

WHERE s.seller_id IS NULL