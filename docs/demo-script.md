# AtmoSync Final Demo Script

## Before the demo
- Start Docker Desktop and the superset group (atmosync-superset).
- Open http://localhost:8088 and open both dashboards once, so the Snowflake warehouse is awake.
- Check that Prakash's pipeline is running (simulator, Kafka, Snowflake loader).
- Open Slack channel #atmosync-alerts in the browser.
- Do not show .env files or the Slack webhook page.

## Demo steps (about 8 to 10 minutes)
1. Problem (1 min): standard supply chain analytics miss micro-climate changes inside a container, so goods spoil before they reach the market.
2. Architecture (1 min): Python simulator -> Kafka -> Snowflake -> dbt -> Superset and Slack.
3. Live pipeline (2 min, Prakash): simulator sends readings, Kafka streams them, rows arrive in Snowflake, dbt build and tests pass.
4. Container overview dashboard (1 min): temperature, humidity, vibration, raw events count, locations map, Container filter.
5. Arbitrage dashboard (2 min): containers with arbitrage opportunity, at-risk table, spoilage risk chart, price uplift, Recommended Reroute Destinations table.Price uplift % = (secondary market price - origin price) / origin price x 100, both in INR per kg (confirmed by Prakash).
6. Slack alert (1 min): run alerts/send_alerts.py and show the message in #atmosync-alerts.
7. Result (1 min): the trader sees which container is at risk and where to reroute it (Pune, about 297.77 km).

## Questions to be ready for
- Why Kafka? It handles high-speed event streams without lag (100,000 records, 5,392 per second, lag 0).
- Why dbt? It keeps the SQL models tested and version controlled (31/31 tests).
- Why a read-only role for Superset? Least privilege: the BI tool can read data but not change it.
- How are repeat alerts stopped? A local memory file remembers which containers were already alerted.
- How are secrets protected? They are in a local .env file that is not in GitHub.
- What is the limit? The Arbitrage dashboard reads the demo model demo_spoilage_scenarios (4 containers at risk: 2 HIGH and 2 MEDIUM, 6 LOW). The live pipeline data mostly shows 0 days of shelf life, so the demo model is used to show the arbitrage logic.