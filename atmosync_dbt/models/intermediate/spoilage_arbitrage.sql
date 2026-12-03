
WITH iot_pricing AS (

    SELECT *
    FROM {{ ref('int_iot_pricing') }}

),

shelf_life AS (

    SELECT
        commodity,
        shelf_life_days,
        temperature_threshold_c
    FROM {{ ref('shelf_life') }}

),

enriched_data AS (

    SELECT
        i.*,
        s.shelf_life_days,
        s.temperature_threshold_c,

        MIN(i.reading_timestamp) OVER (
            PARTITION BY i.container_id
        ) AS first_observed_timestamp,

        DATEDIFF(
            'second',
            MIN(i.reading_timestamp) OVER (
                PARTITION BY i.container_id
            ),
            i.reading_timestamp
        ) / 86400.0 AS monitored_age_days

    FROM iot_pricing i

    LEFT JOIN shelf_life s
        ON LOWER(i.commodity) = LOWER(s.commodity)

),

calculated_metrics AS (

    SELECT
        *,

        GREATEST(
            shelf_life_days - monitored_age_days,
            0
        ) AS estimated_remaining_shelf_life_days,

        CASE
            WHEN temperature > temperature_threshold_c
                THEN 'HIGH'
            WHEN monitored_age_days >= shelf_life_days - 2
                THEN 'HIGH'
            WHEN monitored_age_days >= shelf_life_days - 5
                THEN 'MEDIUM'
            ELSE 'LOW'
        END AS spoilage_risk,

        CASE
            WHEN origin_price > 0
            THEN ROUND(
                (
                    secondary_market_price - origin_price
                ) / origin_price * 100,
                2
            )
            ELSE NULL
        END AS market_price_uplift_pct

    FROM enriched_data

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

    CASE
        WHEN spoilage_risk IN ('HIGH', 'MEDIUM')
            AND secondary_market_price > origin_price
            AND distance_to_market_km IS NOT NULL
        THEN 'POTENTIAL_ARBITRAGE'
        ELSE 'NO_OPPORTUNITY'
    END AS arbitrage_status

FROM calculated_metrics
