# AtmoSync – Scenario Guide

## 1. Project Overview

AtmoSync is a Micro-Climate Arbitrage Analytics project.

It monitors simulated IoT sensor readings from avocado shipping containers. It uses temperature, humidity, vibration, and location data to identify possible spoilage risks and potential opportunities to sell products in another market before their value decreases.

The project uses Python, Apache Kafka, Snowflake, dbt, and Apache Superset.

## 2. Normal Sensor Scenario

**Purpose:** Generate regular sensor readings for all 10 containers.

- Container IDs: CNT-001 to CNT-010
- Commodity: Avocado
- Reading interval: Every second
- Temperature: Generated within the simulator's configured range of 4–12°C.
- Humidity: Generated within the configured range of 70–95%.
- Vibration: Simulated sensor value.
- Location: Latitude and longitude.

**Expected result:** The Python simulator generates readings and sends them to the Kafka topic `container-telemetry`.

## 3. Temperature Drift Scenario

**Purpose:** Demonstrate a gradual increase in container temperature.

- Container: CNT-002
- Temperature increase: 0.15°C per reading.
- Maximum temperature: 12°C due to the simulator's normal temperature limit.

**Expected result:** The temperature gradually increases and eventually reaches the configured maximum. This demonstrates how the system can monitor a developing temperature risk.

## 4. Temperature Spike and Recovery Scenario

**Purpose:** Demonstrate a sudden temperature increase followed by recovery.

- Container: CNT-005
- Spike increase: 7°C.
- Spike duration: One configured batch of 10 readings.
- Recovery: Temperature gradually decreases during the following recovery batches.

**Expected result:** The simulator demonstrates a sudden temperature spike and a controlled recovery pattern.

## 5. Commodity Pricing Scenario

**Purpose:** Generate sample pricing information for avocado.

The pricing generator creates:

- Origin market price.
- Secondary market price.
- Secondary market name.
- Distance to the secondary market.
- Currency and price unit.

The generated prices are mock/demo values, not live market prices.

**Expected result:** Pricing data is exported as JSONL and loaded into Snowflake for analysis.

## 6. Spoilage Risk Scenarios

**Purpose:** Demonstrate three different spoilage-risk categories.

The demo scenario model uses controlled input values:

| Container | Scenario | Risk | Remaining days |
|---|---|---|---:|
| CNT-001 | High temperature | HIGH | 11 |
| CNT-002 | High temperature | HIGH | 9 |
| CNT-003 | Medium age | MEDIUM | 4 |
| CNT-004 | Medium age | MEDIUM | 3 |
| CNT-005 | Low risk | LOW | 12 |
| CNT-006 | Low risk | LOW | 10 |
| CNT-007 | Low risk | LOW | 8 |
| CNT-008 | Low risk | LOW | 11 |
| CNT-009 | Low risk | LOW | 9 |
| CNT-010 | Low risk | LOW | 7 |

**Risk logic:**

- HIGH: Temperature exceeds the configured threshold or monitored age reaches the high-risk window.
- MEDIUM: Monitored age reaches the medium-risk window.
- LOW: Neither high-risk nor medium-risk conditions are met.

The demo uses a configurable shelf life of 14 days and a temperature threshold of 8°C for avocado.

Monitored age is calculated from the first observed sensor reading, not the actual harvest or packing date.

These are project demonstration assumptions, not scientifically validated food-safety limits.

## 7. Potential Arbitrage Scenario

**Purpose:** Identify a possible opportunity to sell goods in a secondary market.

The model checks:

- Spoilage risk.
- Origin market price.
- Secondary market price.
- Distance to the secondary market.

If the risk is HIGH or MEDIUM, the secondary market price is higher than the origin price, and distance is available, the model marks the result as `POTENTIAL_ARBITRAGE`.

Otherwise, it marks it as `NO_OPPORTUNITY`.

This is an analytical indicator, not a confirmed profitable trading recommendation.

## 8. Project Data Pipeline

The end-to-end pipeline follows this flow:

**Python IoT Simulator → Kafka Producer → Apache Kafka → Kafka-to-Snowflake Loader → Snowflake → dbt → Analytics and Visualization**

| Component | Purpose |
|---|---|
| Python | Generates simulated sensor and pricing data |
| Kafka Producer | Publishes sensor readings |
| Apache Kafka | Streams and distributes sensor messages |
| Snowflake Loader | Consumes Kafka messages and loads them into Snowflake |
| Snowflake | Stores raw telemetry and pricing data |
| dbt | Cleans, transforms, and tests data |
| Apache Superset | Displays analytics through dashboards |

### Docker Kafka Networking

The Docker pipeline uses separate Kafka listeners:

- Internal Docker listener: `atmosync-kafka:29092`
- External host listener: `localhost:9092`

The internal listener allows the producer and Snowflake loader containers to communicate with Kafka using the Docker network.

The external listener supports access from the host machine.

The producer, Kafka broker, and Snowflake loader are configured as Docker Compose services.

## 9. Final Demo Checklist

### Pipeline Setup

- [ ] Start Kafka using the Kafka Compose configuration and networking override.
- [ ] Start the Docker producer and Snowflake loader services.
- [ ] Verify that all 10 containers generate sensor readings.
- [ ] Verify messages in Kafka.
- [ ] Check Snowflake ingestion and latest records.

### Analytics Validation

- [ ] Run the dbt build.
- [ ] Check dbt test results.
- [ ] Check the latest container status model.
- [ ] Check HIGH, MEDIUM, and LOW demo scenarios.
- [ ] Verify potential arbitrage results.

### Final Presentation

- [ ] Open the Superset dashboard with the team lead.
- [ ] Explain the data pipeline and business purpose.
- [ ] Demonstrate normal, drift, and spike/recovery scenarios.
- [ ] Explain spoilage-risk and potential-arbitrage calculations.

## 10. Important Note

AtmoSync currently uses simulated sensor data, mock commodity prices, and configurable demo shelf-life assumptions.

Its risk and arbitrage outputs demonstrate an analytics workflow and should not be treated as certified spoilage predictions, food-safety assessments, or guaranteed market opportunities.

# Reliability Testing

The AtmoSync pipeline was tested to verify Kafka availability, message ingestion, restart behavior, and duplicate handling.

## 1. Kafka Restart Persistence Test

- Restarted the Kafka container.
- Verified that the `container-telemetry` topic was still available.
- Confirmed that the topic had 3 partitions.

**Result:** PASS.

## 2. Kafka Producer Test

- Started the Python Kafka producer.
- Verified that sensor readings from all 10 avocado containers were sent to Kafka.

**Result:** PASS.

## 3. Snowflake Loader Test

- Started the Kafka-to-Snowflake loader.
- Verified that Kafka messages were consumed and inserted into Snowflake.

**Result:** PASS.

## 4. Kafka Metadata Tracking

The loader stores Kafka topic, partition, and offset information with each newly tracked message.

Historical Snowflake verification results:

| Metric | Historical test result |
|---|---:|
| Tracked messages | 1,030 |
| Tracked offsets | 1,030 |
| Duplicate tracked offsets | 0 |

These values belong to an earlier reliability-test snapshot and are not the latest total Snowflake ingestion counts.

## 5. Duplicate Metadata Check

- Grouped tracked records by Kafka topic, partition, and offset.
- Checked for repeated Kafka message identifiers.
- The query returned no duplicate groups.

**Result:** PASS.

The duplicate check verifies uniqueness of tracked Kafka offsets. It does not establish complete exactly-once delivery or remove duplicates from historical records.

## 6. Loader Restart and Fresh Message Recovery Test

- Stopped the Kafka producer and Snowflake loader.
- Restarted the Snowflake loader.
- Verified that the loader reconnected to Kafka.
- Checked the Kafka consumer group offsets.
- Confirmed that all three partitions had zero consumer lag.
- Started the producer again and generated fresh sensor messages.
- Verified that new messages were inserted into Snowflake.

Historical verification from this test:

| Metric | Historical result |
|---|---:|
| Tracked Kafka messages | 1,630 |
| Tracked Kafka offsets | 1,630 |
| Duplicate tracked offsets | 0 |
| Consumer lag | 0 |

**Result:** PASS.

This test confirms successful loader restart, continued ingestion, and uniqueness of tracked Kafka offsets. It does not prove exactly-once delivery or crash-window recovery without data loss.

## 7. Latest End-to-End Snowflake Verification

The latest recorded end-to-end verification was performed on 4 December 2026.

| Metric | Latest recorded result |
|---|---:|
| Total Snowflake records | 23,663 |
| Valid readings | 23,662 |
| Records with invalid required fields | 1 |

The one invalid older record is excluded by the dbt staging model.

These figures represent Snowflake ingestion verification, not Kafka tracked-message or offset totals.


### Live Snowflake Verification Query

The following SQL query can be used during the final demo to verify the current telemetry record count and data quality.

```sql
SELECT
    COUNT(*) AS TOTAL_RECORDS,
    COUNT_IF(
        RAW_PAYLOAD:container_id IS NOT NULL
        AND RAW_PAYLOAD:commodity IS NOT NULL
        AND RAW_PAYLOAD:timestamp IS NOT NULL
        AND RAW_PAYLOAD:temperature IS NOT NULL
        AND RAW_PAYLOAD:humidity IS NOT NULL
    ) AS VALID_READINGS,
    COUNT_IF(
        RAW_PAYLOAD:container_id IS NULL
        OR RAW_PAYLOAD:commodity IS NULL
        OR RAW_PAYLOAD:timestamp IS NULL
        OR RAW_PAYLOAD:temperature IS NULL
        OR RAW_PAYLOAD:humidity IS NULL
    ) AS INVALID_READINGS
FROM ATMOSYNC.RAW.RAW_EVENTS;
```

The query provides a live snapshot of the RAW_EVENTS table. Results may change as new Kafka messages are ingested.


## 8. Final Reliability Conclusion

The reliability tests confirmed:

- Kafka remained accessible after restart.
- The producer successfully sent readings from all 10 containers.
- The Snowflake loader consumed and stored telemetry.
- Kafka metadata was tracked for processed messages.
- The historical duplicate-offset verification returned no duplicate groups.
- Consumer lag was zero during the recorded restart test.
- The Docker Kafka networking configuration was updated and the producer-to-Snowflake pipeline was verified.

The tests demonstrate successful pipeline operation under the tested conditions. They do not establish a complete exactly-once delivery guarantee.

##  Final End-to-End Verification – 7 December 2026

### 1. Live Pipeline Verification

The complete AtmoSync data ingestion pipeline was started and verified successfully.

- Python simulator successfully generated telemetry for all 10 avocado containers.
- Kafka broker was running and receiving telemetry messages.
- Kafka Snowflake loader successfully connected to Kafka and processed batches of 100 messages.
- Telemetry data was successfully inserted into Snowflake.

### 2. dbt Build Verification

The dbt build completed successfully.

- PASS: 31
- WARN: 0
- ERROR: 0
- SKIP: 0
- TOTAL: 31

### 3. Controlled Demo Scenario Verification

The `ATMOSYNC.RAW.DEMO_SPOILAGE_SCENARIOS` view was verified in Snowflake.

| Spoilage Risk | Container Count | Minimum Remaining Shelf Life |
|---|---:|---:|
| HIGH | 2 | 9 days |
| MEDIUM | 2 | 3 days |
| LOW | 6 | 7 days |

All 10 demo scenarios have positive estimated remaining shelf life.

### 4. Verification Outcome

The Python-to-Kafka-to-Snowflake ingestion pipeline and dbt transformations were successfully verified. The controlled demo dataset contains all three spoilage risk categories.

Superset dashboard verification is handled separately as part of the final team demo.