# AtmoSync: Micro-Climate Arbitrage Analytics - Project Report

## 1. Title and Team
- Project: AtmoSync: Micro-Climate Arbitrage Analytics
- Organisation: Infotact Solutions
- Domain: Data Analytics
- Duration: 10 Nov 2026 to 10 Dec 2026
- Team Lead: Shreya Kolam (GitHub, documentation, integration, Apache Superset dashboards, Slack alerts, Kafka load test, reports)
- Prakash Naik: Python IoT simulator, Kafka, Snowflake, dbt models
- Amarnath and Aditya: assigned at the start, but did not continue (see section 9)

## 2. Problem Statement and Objective
Normal supply chain analytics use standard transit times and general weather forecasts. They do not show how small changes inside one shipping container, such as a temperature drift or a humidity spike, damage fresh goods before they reach the market.

Objective: build a pipeline that streams container sensor data, stores it in a cloud warehouse, models spoilage risk and price uplift with SQL, and shows the result on dashboards. When a container is at risk, the trader sees where to reroute it (a closer secondary market) and gets a Slack alert.

Use case: a commodities trader watches the AtmoSync dashboard. A container of avocados drifts in temperature, the spoilage risk rises, and the dashboard recommends rerouting it to a nearer market before the goods lose quality.

## 3. System Architecture
Data flow:
Python IoT simulator -> Apache Kafka -> Snowflake RAW table -> dbt (staging, spoilage and arbitrage models) -> Apache Superset dashboards and Slack alerts

- Python IoT simulator: creates temperature, humidity and vibration readings for 10 avocado containers (CNT-001 to CNT-010).
- Apache Kafka: streams the readings. The load test handled 100,000 records at 5,392 records per second with lag 0 on 3 partitions.
- Snowflake: stores the raw events and the modelled views in ATMOSYNC.RAW. A read-only role (ATMOSYNC_BI_READONLY) is used by Superset.
- dbt: cleans the raw data (stg_iot_readings), joins pricing data and shelf-life data, and builds the spoilage_arbitrage view.
- Apache Superset: runs in Docker and shows two dashboards, Container overview and Arbitrage.
- Slack alerts: a Python script posts one message per at-risk container to #atmosync-alerts.
- Security: passwords and the Slack webhook are kept in a local .env file that is not in GitHub.

Details: docs/architecture.md