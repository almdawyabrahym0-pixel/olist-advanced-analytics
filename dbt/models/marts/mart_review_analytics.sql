{{ config(materialized='table') }}

SELECT
    DATE_TRUNC(
        'month',
        order_purchase_timestamp
    ) AS purchase_month,

    COUNT(*) AS total_reviews,

    ROUND(
        AVG(review_score),
        2
    ) AS average_review_score,

    COUNT(
        CASE WHEN review_score = 5 THEN 1 END
    ) AS five_star_reviews,

    COUNT(
        CASE WHEN review_score = 4 THEN 1 END
    ) AS four_star_reviews,

    COUNT(
        CASE WHEN review_score = 3 THEN 1 END
    ) AS three_star_reviews,

    COUNT(
        CASE WHEN review_score <= 2 THEN 1 END
    ) AS negative_reviews,

    ROUND(
        100.0 * COUNT(
            CASE WHEN review_score >= 4 THEN 1 END
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS positive_review_rate_pct,

    ROUND(
        100.0 * COUNT(
            CASE WHEN review_score <= 2 THEN 1 END
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS negative_review_rate_pct

FROM {{ ref('fct_reviews') }}

WHERE review_score BETWEEN 1 AND 5
  AND order_purchase_timestamp IS NOT NULL

GROUP BY 1