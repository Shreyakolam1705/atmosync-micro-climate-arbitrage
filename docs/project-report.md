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


## 4. Data Description
- Source: a Python IoT simulator (mock data, no real sensors).
- Kafka topic: container-telemetry.
- Containers: 10 avocado containers (CNT-001 to CNT-010).
- Sensor fields: container ID, timestamp, temperature, humidity, vibration, latitude and longitude.
- Raw table: ATMOSYNC.RAW.RAW_EVENTS (about 55.7k events shown on the dashboard).
- Cleaned view: stg_iot_readings (20,280 rows).
- Commodity pricing data: origin price, secondary market price, secondary market name (Pune), distance in km, currency and price unit.
- Shelf-life table: shelf life in days and temperature threshold for each commodity.
- Data quality: 1 row has a NULL container_id. It is documented in docs/data-quality-notes.md.
- Schema details: docs/data-schema.md

## 5. Implementation by Week

### Week 1: Ingestion and BI foundations
- Repository, team channel, GitHub Issues, milestones, PR template and architecture document.
- Python simulator, Kafka topic, Kafka-to-Snowflake consumer, Snowflake RAW table and roles.
- Apache Superset deployed in Docker and connected to Snowflake with a read-only role.
- Integration test (simulator -> Kafka -> Snowflake) and Week 1 report.

### Week 2: ELT pipeline and initial dashboards
- dbt staging models and commodity pricing data.
- Kafka load test: 100,000 records, 5,392 records per second, lag 0.
- Container overview dashboard: temperature, humidity, vibration, raw events count, locations map and Container filter.
- Data quality note, Work Distribution document, Week 2 test plan and Mid Review (completed 30 Nov).

### Week 3: Spoilage arbitrage analytics
- Scenarios: temperature drift (CNT-002) and spike and recovery (CNT-005).
- Shelf-life table and the spoilage_arbitrage dbt view (remaining shelf life, spoilage risk, distance, price uplift, arbitrage status).
- 15 dbt tests passed.
- Arbitrage dashboard: containers with arbitrage opportunity (10), at-risk table, spoilage risk by container count, average price uplift, Recommended Reroute Destinations table, and filters.
- Arbitrage test plan and Week 3 report.

### Week 4: Automation, alerts and final polish
- Slack alert script (alerts/send_alerts.py): one message per at-risk container, no repeat alerts.
- Both dashboards published.
- Superset setup guide and updated architecture document.
- Pipeline automation and reliability work by Prakash (Docker pipeline, scheduled dbt run, batch-size benchmark).
- Full end-to-end demo, final report, presentation and submission.

## 6. Key Results and Insights
- The pipeline moves sensor data from the simulator to Snowflake through Kafka without lag (100,000 records, 5,392 records per second).
- The spoilage_arbitrage view marks containers as HIGH, MEDIUM or LOW spoilage risk from temperature, shelf life and time in transit.
- 4 containers (CNT-001 to CNT-004) show a potential arbitrage opportunity: 2 HIGH and 2 MEDIUM.
- The recommended reroute destination for avocados is the secondary market in Pune, about 297.77 km away.
- Two scenarios show the effect of temperature: a steady drift (CNT-002) and a spike with recovery (CNT-005).
- The Recommended Reroute Destinations table shows one row per container, so a trader sees the risk, the destination, the distance and the price uplift in one place.
- Slack alerts tell the trader about each at-risk container once, without repeating the message.
- The Arbitrage dashboard now reads the dbt demo model ATMOSYNC.RAW.DEMO_SPOILAGE_SCENARIOS. It shows 2 HIGH, 2 MEDIUM and 6 LOW containers, all with positive remaining shelf life. Price uplift is calculated in Superset as (secondary price - origin price) / origin price x 100 and shows 42.4 percent. The Container overview dashboard stays on live sensor data.
## 7. Dashboards and Screenshots
- Container overview dashboard (temperature, humidity, vibration, raw events, locations map): docs/superset-container-overview.png and docs/superset-dashboard-with-map.png
- Arbitrage dashboard: docs/superset-arbitrage-final.png. Recommended Reroute Destinations  table: docs/reroute-table-final.png
- Superset roles: docs/superset-roles.png
- Superset to Snowflake connection: docs/superset-snowflake-proof.png
- Slack alert in #atmosync-alerts: docs/slack-alert-proof.png
- Both dashboards are Published. Setup steps: docs/superset-setup-guide.md

## 8. Testing and Validation
- Kafka load test: docs/load-test-results.md (lag 0 on 3 partitions).
- dbt tests: 15 passed in Week 3.
- Data quality check: 1 NULL container_id row found and documented (docs/data-quality-notes.md).
- Week 2 test plan: docs/week-2-test-plan.md
- Arbitrage test plan: docs/arbitrage-test-plan.md (9 test cases, including Slack alerts and no repeat alerts).
- Dashboard checks: all charts load and the filters update the charts.

## 9. Challenges and Solutions
- Team change: Aditya said on 17 Nov that he would not continue, and Amarnath left the project. The mentor advised the team to continue with the responsive members. Prakash took over the Snowflake and dbt work, and the Team Lead took over Apache Superset and the Slack alerts. The Work Distribution document (docs/work-distribution.md) records the new split.
- Superset and Snowflake driver: the Snowflake driver was added inside the running Docker container, so the container must not be deleted or rebuilt.
- Timeout errors: dashboard charts sometimes time out when the Snowflake warehouse is asleep. Fix: wait 2 minutes, reload, or run a small query in SQL Lab to wake the warehouse.
- Repeated rows: the spoilage_arbitrage view has one row per reading, so tables repeated containers. Fix: group by container in Superset and filter out rows without a market.
- Data quality: 1 row has a NULL container_id. It is documented and does not affect the arbitrage results.
- Secrets: the repository is public, so passwords, the Slack webhook and .env are kept out of GitHub.

## 10. Conclusion and Future Work
Conclusion: AtmoSync shows a full data pipeline from a Python simulator to Kafka, Snowflake, dbt, Superset and Slack. It finds containers at risk of spoilage and recommends rerouting them to a closer market, so a trader can act before the goods lose value.

Future work:
- Use real IoT sensor data instead of simulated data.
- Add more commodities and more secondary markets.
- Add more scenarios so all spoilage risk levels (HIGH, MEDIUM, LOW) show clearly.
- Add a one-row-per-container view in dbt for faster dashboards.
- Add a full route chart from origin to destination.

## 11. References and Links
- GitHub repository: https://github.com/Shreyakolam1705/atmosync-micro-climate-arbitrage
- Architecture: docs/architecture.md
- Data schema: docs/data-schema.md
- Weekly reports: docs/weekly-reports/
- Daily reports: docs/daily-reports/
- Superset setup guide: docs/superset-setup-guide.md
- Test plans: docs/week-2-test-plan.md, docs/arbitrage-test-plan.md