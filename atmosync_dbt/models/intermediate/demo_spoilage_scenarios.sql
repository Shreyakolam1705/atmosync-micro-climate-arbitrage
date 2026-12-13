
WITH scenarios AS (

    SELECT
        A::VARCHAR AS container_id,
        B::VARCHAR AS scenario_name,
        C::FLOAT AS scenario_monitored_age_days,
        D::FLOAT AS scenario_temperature_c
    FROM {{ ref('demo_container_scenarios') }}
    WHERE LOWER(A::VARCHAR) <> 'container_id'

),

shelf_life AS (

    SELECT
        commodity,
        shelf_life_days,
        temperature_threshold_c
    FROM {{ ref('shelf_life') }}

),

container_data AS (

    SELECT
        container_id,
        commodity,
        origin_price,
        secondary_market_price,
        secondary_market_name,
        distance_to_market_km,
        currency,
        price_unit
    FROM {{ ref('latest_container_status') }}

),

calculated AS (

    SELECT
        c.container_id,
        c.commodity,
        s.scenario_name,
        s.scenario_monitored_age_days,
        s.scenario_temperature_c AS temperature,
        sl.shelf_life_days,
        sl.temperature_threshold_c,

        GREATEST(
            sl.shelf_life_days - s.scenario_monitored_age_days,
            0
        ) AS estimated_remaining_shelf_life_days,

        CASE
            WHEN s.scenario_temperature_c > sl.temperature_threshold_c
                THEN 'HIGH'
            WHEN s.scenario_monitored_age_days >= sl.shelf_life_days - 2
                THEN 'HIGH'
            WHEN s.scenario_monitored_age_days >= sl.shelf_life_days - 5
                THEN 'MEDIUM'
            ELSE 'LOW'
        END AS spoilage_risk,

        c.origin_price,
        c.secondary_market_price,
        c.secondary_market_name,
        c.distance_to_market_km,
        c.currency,
        c.price_unit

    FROM scenarios s

    INNER JOIN container_data c
        ON s.container_id = c.container_id

    LEFT JOIN shelf_life sl
        ON LOWER(c.commodity) = LOWER(sl.commodity)

)

SELECT
    *,
    CASE
        WHEN spoilage_risk IN ('HIGH', 'MEDIUM')
            AND secondary_market_price > origin_price
            AND distance_to_market_km IS NOT NULL
        THEN 'POTENTIAL_ARBITRAGE'
        ELSE 'NO_OPPORTUNITY'
    END AS arbitrage_status

FROM calculated
