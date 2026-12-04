# Week 2 Test Plan

## Purpose
Check that the Week 2 pipeline (Kafka, Snowflake, dbt staging) and the first Superset dashboard work correctly.

## Test cases

| # | What is tested | How | Expected result | Result |
|---|----------------|-----|-----------------|--------|
| 1 | Kafka load test | Send 100,000 records through Kafka | No lag, steady speed | Pass (5,392 records/sec, lag 0, 3 partitions) |
| 2 | Raw data in Snowflake | Count rows in raw_events | Rows arrive from Kafka | Pass |
| 3 | dbt staging model | Build stg_iot_readings | Model builds, JSON is flattened | Pass (20,280 rows) |
| 4 | Commodity pricing data | Check stg_commodity_prices | Prices load for each commodity | Pass |
| 5 | Data quality check | Look for NULL container_id | Problem is found and documented | Pass (1 NULL row, see data-quality-notes.md) |
| 6 | Superset connection | Connect with the read-only role | Tables are visible in Superset | Pass |
| 7 | Container overview dashboard | Open the dashboard | Temperature, humidity, vibration, raw events and map load | Pass |
| 8 | Container filter | Choose a container in the filter | Charts update | Pass |
| 9 | Mid Review | Present Week 1 and Week 2 work | Review completed | Pass (30 Nov) |

## Known limits
- The locations map shows container positions only, not full routes.
- The Container filter shows 11 options because of the 1 NULL container_id row.

## Proof
- docs/load-test-results.md
- docs/superset-container-overview.png
- docs/superset-dashboard-with-map.png
- docs/superset-snowflake-proof.png

## Decision: container routes
The Container overview dashboard shows container positions on a locations map (latitude and longitude from the sensor readings). The destination market (Pune) and the distance to it are shown in the Recommended Reroute Destinations table on the Arbitrage dashboard. Together these cover the origin-to-destination view, so no separate route chart is built.