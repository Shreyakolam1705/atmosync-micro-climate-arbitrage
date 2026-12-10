# Arbitrage Test Plan

## Purpose
Check that the spoilage arbitrage view and the Superset dashboards give correct results.

## Test cases

| # | What is tested | How | Expected result | Result |
|---|----------------|-----|-----------------|--------|
| 1 | dbt tests on spoilage_arbitrage | Run dbt test | All tests pass | Pass (15 passed in Week 3) |
| 2 | Arbitrage status filter | In Superset, filter ARBITRAGE_STATUS = POTENTIAL_ARBITRAGE | Only rows with a reroute option | Pass |
| 3 | Reroute table has no empty market | Filter SECONDARY_MARKET_NAME is not null | Every row shows a market name | Pass |
| 4 | One row per container | Group by container in the reroute table | 10 rows for 10 containers | Pass |
| 5 | Dashboard loads | Open Arbitrage dashboard | All 5 charts load, no Timeout error | Pass |
| 6 | Dashboard filters | Use Container, Spoilage risk and Commodity filters | Charts update | Pass |
| 7 | Slack alert | Run alerts/send_alerts.py | One message per at-risk container | Pass (10 sent) |
| 8 | No repeat alerts | Run send_alerts.py a second time | 0 messages sent | Pass |
| 9 | Both dashboards published | Check the Published label | Published on both | Pass |

## Known limits
- The view has one row per reading, so the reroute table groups by container.
- Remaining shelf life is 0 for most containers until a scenario with a higher value is added.
- One reading has a NULL container_id (see data-quality-notes.md).

## Proof
- docs/reroute-table-proof.png
- docs/slack-alert-proof.png