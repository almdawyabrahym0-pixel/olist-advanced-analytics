{{ config(materialized='view') }}

SELECT
    order_id,
    COUNT(*) AS review_count,
    AVG(review_score) AS average_review_score,
    MIN(review_score) AS minimum_review_score,
    MAX(review_score) AS maximum_review_score,
    MIN(review_creation_date) AS first_review_date,
    MAX(review_answer_timestamp) AS last_review_answer_date

FROM {{ ref('stg_order_reviews') }}

GROUP BY order_id