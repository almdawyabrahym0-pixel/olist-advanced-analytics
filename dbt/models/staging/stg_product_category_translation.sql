{{ config(materialized='view') }}

SELECT
    TRIM(product_category_name) AS product_category_name,
    TRIM(product_category_name_english) AS product_category_name_english

FROM {{ source('olist', 'product_category_name_translation') }}
WHERE product_category_name IS NOT NULL