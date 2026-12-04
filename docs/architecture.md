# AtmoSync – System Architecture

## 1. Project Overview

AtmoSync (Micro-Climate Arbitrage Analytics) is a data analytics project designed to monitor environmental conditions inside commodity shipping containers and identify potential spoilage risks and secondary-market opportunities.

The project simulates telemetry from 10 avocado containers. Environmental readings are streamed through Apache Kafka, stored in Snowflake, transformed using dbt, and prepared for analytics and visualization.

The main objective is to identify containers experiencing potentially unsafe storage conditions and estimate whether redirecting them to a secondary market could provide a better selling opportunity.

## 2. System Data Flow

The end-to-end data pipeline follows this flow:

**Python IoT Simulator → Apache Kafka → Kafka-to-Snowflake Loader → Snowflake → dbt → Analytics and Visualization**

The producer, Kafka broker, and Snowflake loader can run as Docker Compose services. dbt runs separately using the local dbt environment and scheduled build script.

## 3. System Components

### 3.1 Python IoT Simulator

The simulator generates environmental telemetry for 10 containers (CNT-001 to CNT-010).

All containers currently transport avocado.

Telemetry fields include:

- Container ID
- Commodity
- Timestamp (UTC)
- Temperature
- Humidity
- Vibration
- Latitude
- Longitude

The simulator also supports controlled scenarios:

- Normal readings
- Temperature drift
- Temperature spike and recovery

These scenarios help demonstrate how changing environmental conditions affect spoilage-risk calculations.

### 3.2 Apache Kafka

Apache Kafka acts as the messaging layer between the simulator and the Snowflake ingestion service.

**Topic:** `container-telemetry`

The producer publishes telemetry messages to this topic. Kafka uses three partitions to distribute messages.

The Docker configuration uses separate listeners:

- Internal listener: `atmosync-kafka:29092` for communication between Docker services.
- External listener: `localhost:9092` for access from the host machine.

This separation allows the producer and loader containers to communicate with Kafka using the correct internal address.

### 3.3 Kafka-to-Snowflake Loader

The Python loader consumes telemetry messages from Kafka and writes them into Snowflake.

Responsibilities:

- Connect to the Kafka broker.
- Subscribe to `container-telemetry`.
- Consume telemetry messages in batches.
- Insert or merge records into Snowflake.
- Track Kafka topic, partition, and offset metadata.
- Commit offsets after successful processing.

The loader uses environment variables for connection configuration and processes records using a configured batch size of 100.

### 3.4 Snowflake

Snowflake is the cloud data warehouse used to store raw telemetry, commodity pricing, and transformed analytical data.

Main objects:

- Database: `ATMOSYNC`
- Warehouse: `ATMOSYNC_WH`
- Schema: `RAW`
- Raw telemetry table: `RAW_EVENTS`
- Commodity pricing table: `RAW_COMMODITY_PRICES`

`RAW_EVENTS` stores the original telemetry JSON in a VARIANT column along with its ingestion timestamp.

`RAW_COMMODITY_PRICES` stores commodity pricing information, including origin price, secondary-market price, and distance to the secondary market.

The project uses separate ingestion and read-only analytics roles.

### 3.5 dbt Transformations

dbt Core with the Snowflake adapter transforms raw data into analytical models.

The main models include:

- `stg_iot_readings`: Extracts and cleans telemetry fields and filters invalid records.
- `stg_commodity_prices`: Extracts commodity pricing information.
- `int_iot_pricing`: Joins cleaned telemetry with commodity pricing data.
- `spoilage_arbitrage`: Calculates monitored age, spoilage risk, and potential arbitrage opportunities.
- `latest_container_status`: Provides the latest status for each monitored container.
- `demo_spoilage_scenarios`: Provides controlled demonstration scenarios.

The project also uses a `shelf_life.csv` seed containing demonstration shelf-life and temperature-threshold assumptions.

### 3.6 Spoilage-Risk Analytics

The analytics layer evaluates environmental conditions and monitored age to classify container risk.

The current demonstration logic uses:

- HIGH risk when temperature exceeds the configured threshold or monitored age approaches the shelf-life limit.
- MEDIUM risk when monitored age reaches the configured medium-risk window.
- LOW risk when neither condition is met.

For the avocado demonstration, the configured shelf life is 14 days and the temperature threshold is 8°C.

Monitored age is calculated from the first observed sensor reading. It is not an actual harvest or packing date.

The arbitrage analysis compares origin and secondary-market prices and considers distance to the secondary market.

All pricing values and shelf-life thresholds are demonstration assumptions, not live market prices or scientific spoilage predictions.

## 4. Data Storage

### 4.1 Raw Telemetry

The `RAW_EVENTS` table contains:

| Column | Description |
|---|---|
| RAW_PAYLOAD | Raw telemetry JSON stored as VARIANT |
| INGESTED_AT | Timestamp indicating when the record was ingested |

### 4.2 Commodity Pricing

The `RAW_COMMODITY_PRICES` table stores commodity pricing information used by the analytical models.

### 4.3 Analytical Outputs

The dbt models provide cleaned telemetry, pricing joins, spoilage-risk classifications, arbitrage analysis, and latest container status.

## 5. Docker Pipeline

The Docker pipeline consists of:

1. Kafka broker
2. Python telemetry producer
3. Snowflake ingestion loader

The Kafka broker uses a networking override configuration to support internal Docker communication and external host access.

The producer and loader are configured to restart automatically unless stopped.

The existing Kafka data volume is preserved across container recreation.

The pipeline can be started using the appropriate Docker Compose configuration files.

## 6. Automation and Performance

### 6.1 Scheduled dbt Build

A Windows Task Scheduler task named `AtmoSync Daily dbt Build` runs the dbt build process daily at 9:00 AM.

The task uses the local dbt virtual environment and project configuration.

### 6.2 Batch-Size Benchmark

A synthetic Snowflake MERGE benchmark compared batch sizes of 50, 100, and 200 records.

The benchmark indicated better throughput at larger batch sizes. The production loader remains configured for 100 records per batch.

### 6.3 Query Performance

Query benchmarks were performed on the analytical outputs to observe execution performance.

Snowflake clustering and materialized views were evaluated but not implemented because the current dataset did not demonstrate a sufficient performance bottleneck.

## 7. Security

- Credentials are stored in local environment variables or configuration files.
- The `.env` file is excluded from Git.
- The real dbt `profiles.yml` file is kept outside the repository.
- `profiles.yml.example` provides a credential-free template.
- `ATMOSYNC_LOADER` is used for ingestion.
- `ATMOSYNC_BI_READONLY` is intended for read-only analytics access.

Credentials must never be committed to GitHub.

## 8. Testing and Validation

The project has undergone the following checks:

- Kafka topic creation and message production.
- Kafka consumer and Snowflake ingestion verification.
- Docker Kafka networking validation.
- Kafka restart and message-offset checks.
- Snowflake record-count and ingestion checks.
- dbt model builds and data-quality tests.
- Latest-container status uniqueness checks.
- Controlled spoilage-risk scenario validation.
- Batch-size and query-performance benchmarks.

A recent recorded dbt build completed successfully with 31 passing operations and no warnings or errors.

## 9. Current Project Status

Implemented:

- Python IoT simulator for 10 avocado containers.
- Normal, drift, and spike/recovery scenarios.
- Kafka producer and consumer.
- Three-partition Kafka telemetry topic.
- Docker-based producer, broker, and loader pipeline.
- Snowflake raw telemetry and commodity pricing tables.
- Kafka-to-Snowflake ingestion.
- dbt staging, intermediate, and analytical models.
- Shelf-life seed and spoilage-risk calculations.
- Latest-container status model.
- Controlled demonstration scenarios.
- Scheduled daily dbt build.
- Scenario guide and performance benchmark documentation.

Dashboard setup and visualization are handled separately by the project team.

## 10. End-to-End Workflow

1. The simulator generates telemetry for 10 avocado containers.
2. The Kafka producer publishes readings to `container-telemetry`.
3. Kafka distributes messages across its partitions.
4. The Snowflake loader consumes messages in batches.
5. Raw telemetry and commodity pricing are stored in Snowflake.
6. dbt cleans, joins, and transforms the stored data.
7. The analytical models calculate spoilage risk and potential arbitrage opportunities.
8. The latest-container model provides the current status of each container.
9. The resulting data can be used for reporting and dashboard visualization.

---

**Project:** AtmoSync – Micro-Climate Arbitrage Analytics
**Organization:** Infotact Solutions
**Technology Stack:** Python, Apache Kafka, Docker, Snowflake, dbt Core, SQL and Apache Superset.
