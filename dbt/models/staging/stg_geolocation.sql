{{ config(materialized='view') }}

SELECT
    TRY_CAST(geolocation_zip_code_prefix AS VARCHAR) AS zip_code_prefix,
    TRY_CAST(geolocation_lat AS DOUBLE) AS latitude,
    TRY_CAST(geolocation_lng AS DOUBLE) AS longitude,
    LOWER(TRIM(geolocation_city)) AS city,
    UPPER(TRIM(geolocation_state)) AS state

FROM {{ source('olist', 'geolocation') }}

WHERE geolocation_zip_code_prefix IS NOT NULL