# AtmoSync Architecture

## 1. Pipeline flow

Python IoT simulator -> Kafka (topic: container-telemetry) -> Snowflake RAW table -> dbt (staging, spoilage and arbitrage models) -> Apache Superset dashboards and Slack/email alerts

## 2. Who owns each part

| Stage | Tool | Owner | Branch |
|---|---|---|---|
| IoT simulator | Python | Prakash Naik | prakash |
| Streaming | Apache Kafka | Prakash Naik | prakash |
| Raw storage | Snowflake | Amarnath | amar |
| Transformation | dbt Core (SQL) | Amarnath | amar |
| Dashboards and alerts | Apache Superset | Aditya Kumar | Aditya |
| Integration, docs, PR merges | GitHub | Shreya Kolam (Team Lead) | shreya |

## 3. Shared schema

Kafka topic: `container-telemetry`
Containers: CNT-001 to CNT-010
Timestamps: UTC

| Field | Meaning | Unit / format |
|---|---|---|
| container_id | Container name | CNT-001 to CNT-010 |
| commodity | What is inside (Week 1: avocado only) | lowercase name |
| timestamp | Time of the reading | ISO 8601, UTC |
| temperature | Temperature inside the container | degrees Celsius |
| humidity | Humidity inside the container | percent (0 to 100) |
| vibration | Vibration reading | g-force |
| lat | Latitude of the container | decimal degrees |
| lon | Longitude of the container | decimal degrees |

Missing sensor values must be sent as null, never as 0 (not implemented yet, planned for Week 2).

## 4. Snowflake

- Database: ATMOSYNC
- Schema: RAW
- Raw table: one row per Kafka message, with the full JSON stored in a VARIANT column, plus a load timestamp.
- Two roles: a loader role (writes raw data) and a read-only BI role (used by Superset).
- Later layers (dbt staging, spoilage and arbitrage models) are added in Weeks 2 and 3.
# AtmoSync – System Architecture

## 1. Project Overview

AtmoSync (Micro-Climate Arbitrage Analytics) is a data analytics project designed to collect container-level environmental telemetry and store it for further analysis.

The system simulates environmental readings from containers transporting commodities. These readings are streamed through Apache Kafka and ingested into Snowflake for data storage and downstream analytics.

## 2. System Data Flow

The current data pipeline follows this flow:

Python IoT Simulator → Apache Kafka → Kafka-to-Snowflake Loader → Snowflake → dbt

## 3. Components

### 3.1 Python IoT Simulator

The simulator generates sample telemetry readings for 10 containers (CNT-001 to CNT-010).

The readings include:
- Container ID
- Commodity
- Timestamp
- Temperature
- Humidity
- Vibration
- Latitude
- Longitude

The current Week 1 configuration uses avocado as the commodity for all containers.

### 3.2 Apache Kafka

Apache Kafka is used as the messaging system between the simulator and the data ingestion layer.

Topic:
- container-telemetry

The Python producer publishes telemetry messages to this topic. Kafka allows the ingestion service to consume messages independently of the simulator.

### 3.3 Kafka-to-Snowflake Loader

The Python loader consumes telemetry messages from Kafka and writes the received data into Snowflake.

Responsibilities:
- Connect to Kafka
- Subscribe to the telemetry topic
- Consume messages
- Insert telemetry into Snowflake
- Commit Kafka offsets after successful processing

The loader uses environment-based configuration for connection credentials.

### 3.4 Snowflake

Snowflake is used as the cloud data warehouse for storing telemetry.

Current database objects:
- Database: ATMOSYNC
- Warehouse: ATMOSYNC_WH
- Schema: RAW
- Table: RAW_EVENTS

The RAW_EVENTS table stores the original telemetry payload in a VARIANT column and records the ingestion timestamp.

### 3.5 dbt

dbt Core with the Snowflake adapter is configured for the AtmoSync project.

Current dbt work includes:
- Project initialization
- Snowflake connection configuration
- Source definition for RAW_EVENTS
- Source freshness monitoring

The local profiles.yml contains connection credentials and must never be committed to GitHub. The repository contains profiles.yml.example as a credential-free template.

## 4. Data Storage

The RAW_EVENTS table contains:

| Column | Description |
|---|---|
| RAW_PAYLOAD | Raw telemetry JSON stored as VARIANT |
| INGESTED_AT | Timestamp indicating when the record was ingested |

The telemetry payload contains container environmental readings.

## 5. Security

- Credentials are stored locally in environment variables or local configuration.
- The .env file is excluded from Git.
- Real dbt profiles.yml files are not committed.
- ATMOSYNC_LOADER is intended for data ingestion.
- ATMOSYNC_BI_READONLY is intended for read-only analytics access.

## 6. Current Project Status

Implemented:
- Python telemetry simulator
- Kafka producer and consumer
- Kafka telemetry topic
- Snowflake database and RAW_EVENTS table
- Kafka-to-Snowflake ingestion script
- Snowflake loader and BI read-only roles
- dbt Core project setup
- dbt source configuration
- Source freshness checks

Further analytics transformations and dashboard development can be extended in subsequent project phases.

## 7. End-to-End Workflow

1. The simulator generates telemetry readings.
2. The Kafka producer sends readings to container-telemetry.
3. The Kafka-to-Snowflake loader consumes the messages.
4. The loader inserts raw telemetry into ATMOSYNC.RAW.RAW_EVENTS.
5. dbt checks source availability and freshness.
6. The stored telemetry can be used for downstream analytics and visualization.

## Update: Week 3 and Week 4 (BI and Alerts)

### Spoilage arbitrage layer
- dbt view spoilage_arbitrage (ATMOSYNC.RAW) joins sensor readings, shelf-life data and commodity prices.
- It calculates remaining shelf life, spoilage risk (HIGH, MEDIUM, LOW), distance to the secondary market, price uplift and ARBITRAGE_STATUS.
- Secondary market for avocado: Pune.

### BI layer (Apache Superset)
- Superset runs in Docker (container atmosync-superset, port 8088).
- It reads Snowflake with the read-only role ATMOSYNC_BI_READONLY.
- Dashboard 1, Container overview: temperature, humidity, vibration, raw events count, locations map, Container filter.
- Dashboard 2, Arbitrage: containers with arbitrage opportunity, at-risk table, spoilage risk by container count, average price uplift, Recommended Reroute Destinations table, filters.
- Both dashboards are Published.

### Alert layer (Slack)
- alerts/send_alerts.py reads rows with ARBITRAGE_STATUS = POTENTIAL_ARBITRAGE, takes the latest reading per container, and posts to Slack channel #atmosync-alerts through an Incoming Webhook.
- A local memory file stops repeat alerts for the same container.
- The webhook link and passwords are kept in .env, which is not in GitHub.

### Updated data flow
Python simulator -> Kafka -> Snowflake RAW -> dbt (staging, spoilage and arbitrage models) -> Superset dashboards and Slack alerts.