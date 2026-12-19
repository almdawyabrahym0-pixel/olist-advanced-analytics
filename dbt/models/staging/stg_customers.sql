{{ config(materialized='view') }}

SELECT
    TRIM(CAST(customer_id AS VARCHAR)) AS customer_id,
    TRIM(CAST(customer_unique_id AS VARCHAR)) AS customer_unique_id,
    CAST(customer_zip_code_prefix AS VARCHAR) AS zip_code_prefix,
    LOWER(TRIM(customer_city)) AS customer_city,
    UPPER(TRIM(customer_state)) AS customer_state

FROM {{ source('olist', 'customers') }}

WHERE customer_id IS NOT NULL