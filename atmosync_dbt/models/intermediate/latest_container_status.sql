
WITH ranked_readings AS (

    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY container_id
            ORDER BY reading_timestamp DESC
        ) AS reading_rank

    FROM {{ ref('spoilage_arbitrage') }}

)

SELECT
    container_id,
    commodity,
    reading_timestamp,
    temperature,
    humidity,
    latitude,
    longitude,
    shelf_life_days,
    temperature_threshold_c,
    monitored_age_days,
    estimated_remaining_shelf_life_days,
    spoilage_risk,
    origin_price,
    secondary_market_price,
    secondary_market_name,
    market_price_uplift_pct,
    distance_to_market_km,
    currency,
    price_unit,
    arbitrage_status

FROM ranked_readings
WHERE reading_rank = 1
