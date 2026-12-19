{{ config(materialized='view') }}

SELECT
    TRIM(CAST(product_id AS VARCHAR)) AS product_id,
    TRY_CAST(product_category_name AS VARCHAR) AS product_category_name,
    TRY_CAST(product_name_lenght AS INTEGER) AS product_name_length,
    TRY_CAST(product_description_lenght AS INTEGER) AS product_description_length,
    TRY_CAST(product_photos_qty AS INTEGER) AS product_photos_qty,
    TRY_CAST(product_weight_g AS DECIMAL(12,2)) AS product_weight_g,
    TRY_CAST(product_length_cm AS DECIMAL(12,2)) AS product_length_cm,
    TRY_CAST(product_height_cm AS DECIMAL(12,2)) AS product_height_cm,
    TRY_CAST(product_width_cm AS DECIMAL(12,2)) AS product_width_cm

FROM {{ source('olist', 'products') }}
WHERE product_id IS NOT NULL