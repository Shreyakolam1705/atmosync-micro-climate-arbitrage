# Superset Setup Guide

## What this is
Apache Superset is the dashboard tool of AtmoSync. It runs in Docker and reads data from Snowflake with a read-only role.

## 1. Start Superset
1. Open Docker Desktop and start the superset group (container: atmosync-superset).
2. Or run in the terminal: docker compose -f superset/docker-compose.yml up -d
3. Open http://localhost:8088 in Chrome and log in.

## 2. Connect to Snowflake
- Database type: Snowflake
- Account: ULBTUSL-ZM38551
- User: ATMOSYNC_BI_USER
- Role: ATMOSYNC_BI_READONLY
- Warehouse: ATMOSYNC_WH
- Database: ATMOSYNC, Schema: RAW
- The password is not stored in GitHub. It is entered only in the Superset connection form.
- Proof: docs/superset-snowflake-proof.png

## 3. User access roles
Superset has 5 roles: Admin, Alpha, Gamma, Public, sql_lab.
- Admin: full control (setup)
- Alpha: create and edit charts and dashboards
- Gamma: view dashboards only
- Public: anonymous access
- sql_lab: use SQL Lab
Snowflake access is separate and read-only, so there are two layers of access control.
- Proof: docs/superset-roles.png

## 4. Dashboards
- Container overview: temperature, humidity, vibration, raw events count, container locations map, Container filter.
  - Proof: docs/superset-container-overview.png, docs/superset-dashboard-with-map.png
- Arbitrage dashboard: containers with arbitrage opportunity, at-risk table, spoilage risk by container count, average price uplift, Recommended Reroute Destinations table, filters (Container, Spoilage risk, Commodity).
  - Proof: docs/reroute-table-proof.png
- Both dashboards are Published.

## 5. Troubleshooting
- If a chart shows "Timeout error", wait 2 minutes and reload.
- If it still fails, run SELECT COUNT(*) FROM ATMOSYNC.RAW.STG_IOT_READINGS in SQL Lab, then reload the dashboard.
- Do not delete or rebuild the atmosync-superset container.