{{ config(materialized='view') }}

SELECT
    TRIM(CAST(order_id AS VARCHAR)) AS order_id,
    TRY_CAST(order_item_id AS INTEGER) AS order_item_id,
    TRIM(CAST(product_id AS VARCHAR)) AS product_id,
    TRIM(CAST(seller_id AS VARCHAR)) AS seller_id,
    TRY_CAST(shipping_limit_date AS TIMESTAMP) AS shipping_limit_date,
    TRY_CAST(price AS DECIMAL(12,2)) AS price,
    TRY_CAST(freight_value AS DECIMAL(12,2)) AS freight_value

FROM {{ source('olist', 'order_items') }}
WHERE order_id IS NOT NULL
  AND product_id IS NOT NULL
  AND seller_id IS NOT NULL