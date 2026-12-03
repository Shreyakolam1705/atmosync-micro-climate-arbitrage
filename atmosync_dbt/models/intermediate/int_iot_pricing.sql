
WITH iot_readings AS (

    SELECT *
    FROM {{ ref('stg_iot_readings') }}

),

commodity_prices AS (

    SELECT *
    FROM {{ ref('stg_commodity_prices') }}

),

joined_data AS (

    SELECT
        i.container_id,
        i.commodity,
        i.reading_timestamp,
        i.temperature,
        i.humidity,
        i.vibration,
        i.latitude,
        i.longitude,

        p.price_timestamp,
        p.origin_price,
        p.secondary_market_price,
        p.secondary_market_name,
        p.distance_to_market_km,
        p.currency,
        p.price_unit,

        i.transformed_at AS iot_transformed_at,
        p.transformed_at AS pricing_transformed_at

    FROM iot_readings i

    LEFT JOIN commodity_prices p
        ON i.commodity = p.commodity
        AND p.price_timestamp <= i.reading_timestamp

    QUALIFY ROW_NUMBER() OVER (
        PARTITION BY i.container_id, i.reading_timestamp
        ORDER BY p.price_timestamp DESC NULLS LAST
    ) = 1

)

SELECT *
FROM joined_data
