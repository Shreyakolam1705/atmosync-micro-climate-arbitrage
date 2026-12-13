# Week 3 Report - Spoilage Arbitrage (23 Nov to 29 Nov 2026)

## Goal
Calculate the spoilage arbitrage metric and build the arbitrage dashboard.

## Done
- Added temperature drift (CNT-002) and a spike and recovery case (CNT-005) to the simulator data.
- Created the shelf-life table and the spoilage_arbitrage dbt view in ATMOSYNC.RAW.
- Added secondary market name (Pune), distance and price uplift.
- 15 dbt tests passed.
- Built the Arbitrage dashboard in Superset: containers with arbitrage opportunity (10), at-risk table, spoilage risk by container count, average price uplift, and a native filter panel (Container, Spoilage risk, Commodity).
- Added the Recommended Reroute Destinations table (one row per container: market, distance, price uplift, minimum remaining shelf life).
- Closed GitHub Issue #9 with proof.

## Problems and fixes
- The view has one row per reading, so tables repeated containers. Fixed in Superset by grouping by container.
- Some readings had no market (N/A). Filtered them out of the reroute table.

## Next
- Slack alerts, automation, full end-to-end run, final report, PPT and demo.

## Proof
- docs/reroute-table-proof.png