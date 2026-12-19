{{ config(materialized='view') }}

SELECT
    TRIM(CAST(review_id AS VARCHAR)) AS review_id,
    TRIM(CAST(order_id AS VARCHAR)) AS order_id,
    TRY_CAST(review_score AS INTEGER) AS review_score,
    TRIM(review_comment_title) AS review_comment_title,
    TRIM(review_comment_message) AS review_comment_message,
    TRY_CAST(review_creation_date AS TIMESTAMP) AS review_creation_date,
    TRY_CAST(review_answer_timestamp AS TIMESTAMP) AS review_answer_timestamp

FROM {{ source('olist', 'order_reviews') }}
WHERE review_id IS NOT NULL
  AND order_id IS NOT NULL