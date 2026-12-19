{{ config(materialized='table') }}

SELECT
    r.review_id,
    r.order_id,

    o.customer_id,
    o.order_status,
    o.order_purchase_timestamp,

    r.review_score,
    r.review_comment_title,
    r.review_comment_message,

    r.review_creation_date,
    r.review_answer_timestamp,

    CASE
        WHEN r.review_score >= 4 THEN 'Positive'
        WHEN r.review_score = 3 THEN 'Neutral'
        WHEN r.review_score <= 2 THEN 'Negative'
        ELSE 'Unknown'
    END AS review_sentiment,

    DATE_TRUNC(
        'month',
        o.order_purchase_timestamp
    ) AS purchase_month,

    CAST(
        o.order_purchase_timestamp AS DATE
    ) AS purchase_date

FROM {{ ref('stg_order_reviews') }} r

LEFT JOIN {{ ref('stg_orders') }} o
    ON r.order_id = o.order_id