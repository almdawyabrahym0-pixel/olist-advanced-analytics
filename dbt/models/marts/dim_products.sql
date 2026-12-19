{{ config(materialized='table') }}

SELECT
    p.product_id,
    p.product_category_name,

    COALESCE(
        t.product_category_name_english,
        'Unknown'
    ) AS product_category_english,

    p.product_name_length,
    p.product_description_length,
    p.product_photos_qty,

    p.product_weight_g,
    p.product_length_cm,
    p.product_height_cm,
    p.product_width_cm,

    (
        COALESCE(p.product_length_cm, 0) *
        COALESCE(p.product_height_cm, 0) *
        COALESCE(p.product_width_cm, 0)
    ) AS product_volume_cm3

FROM {{ ref('stg_products') }} p

LEFT JOIN {{ ref('stg_product_category_translation') }} t
    ON p.product_category_name = t.product_category_name