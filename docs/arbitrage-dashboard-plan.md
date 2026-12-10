# Arbitrage Dashboard Plan (Superset)

Source: spoilage_arbitrage (dbt model by Prakash)

## Charts planned
1. Big Number: count of containers with arbitrage_status = POTENTIAL_ARBITRAGE
2. Table: at-risk containers (container_id, commodity, spoilage_risk, estimated_remaining_shelf_life_days, distance_to_market_km, market_price_uplift_pct)
3. Bar chart: spoilage_risk count per container
4. Bar chart: market_price_uplift_pct per commodity
5. Filters: Container, Commodity, Spoilage risk

## Waiting for
- Schema name and SELECT grant on role ATMOSYNC_BI_READONLY (asked Prakash on 2 Dec)
- Market name column for the recommended reroute destination