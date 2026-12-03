\# AtmoSync – Scenario Guide



\## 1. Project Overview



AtmoSync is a Micro-Climate Arbitrage Analytics project.



It monitors simulated IoT sensor readings from avocado shipping containers. It uses temperature, humidity, vibration and location data to identify possible spoilage risks and potential opportunities to sell products in another market before their value decreases.



\## 2. Normal Sensor Scenario



\*\*Purpose:\*\* Generate regular sensor readings for all 10 containers.



\- Container IDs: CNT-001 to CNT-010

\- Commodity: Avocado

\- Reading interval: Every second

\- Temperature: Normally maintained within the simulator's configured range.

\- Humidity: Generated within the configured range of 70–95%.

\- Vibration: Simulated sensor value.

\- Location: Latitude and longitude.



\*\*Expected result:\*\* The Python simulator generates readings and sends them to the Kafka topic `container-telemetry`.



\## 3. Temperature Drift Scenario



\*\*Purpose:\*\* Demonstrate a gradual increase in container temperature.



\- Container: CNT-002

\- Temperature increase: 0.15°C per reading.

\- Maximum temperature: 12°C due to the simulator's normal temperature limit.



\*\*Expected result:\*\* The temperature gradually increases and eventually reaches the configured maximum. This demonstrates how the system can monitor a developing temperature risk.



\## 4. Temperature Spike and Recovery Scenario



\*\*Purpose:\*\* Demonstrate a sudden temperature increase followed by recovery.



\- Container: CNT-005

\- Spike increase: 7°C.

\- Spike duration: One configured batch of 10 readings.

\- Recovery: Temperature gradually decreases during the following recovery batches.



\*\*Expected result:\*\* The simulator demonstrates a sudden temperature spike and a controlled recovery pattern.



\## 5. Commodity Pricing Scenario



\*\*Purpose:\*\* Generate sample pricing information for avocado.



The pricing generator creates:

\- Origin market price.

\- Secondary market price.

\- Secondary market name.

\- Distance to the secondary market.

\- Currency and price unit.



The generated prices are mock/demo values, not live market prices.



\*\*Expected result:\*\* Pricing data is exported as JSONL and loaded into Snowflake for analysis.



\## 6. Spoilage Risk Scenarios



\*\*Purpose:\*\* Demonstrate three different spoilage-risk categories.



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



\*\*Risk logic:\*\*



\- HIGH: Temperature exceeds the configured threshold or monitored age is close to the shelf-life limit.

\- MEDIUM: Monitored age approaches the shelf-life limit.

\- LOW: Neither high-risk nor medium-risk conditions are met.



The demo uses a configurable shelf life of 14 days and a temperature threshold of 8°C for avocado. These are project demonstration assumptions, not scientifically validated food-safety limits.



\## 7. Potential Arbitrage Scenario



\*\*Purpose:\*\* Identify a possible opportunity to sell goods in a secondary market.



The model checks:

\- Spoilage risk.

\- Origin market price.

\- Secondary market price.

\- Distance to the secondary market.



If the risk is HIGH or MEDIUM, the secondary market price is higher than the origin price, and distance is available, the model marks the result as `POTENTIAL\_ARBITRAGE`.



Otherwise, it marks it as `NO\_OPPORTUNITY`.



This is an analytical indicator, not a confirmed profitable trading recommendation.



\## 8. Project Data Pipeline



Python IoT Simulator → Apache Kafka → Snowflake → dbt → Apache Superset



| Component | Purpose |

|---|---|

| Python | Generates simulated sensor and pricing data |

| Kafka | Streams sensor readings |

| Snowflake | Stores raw and processed data |

| dbt | Cleans, transforms and tests data |

| Superset | Displays analytics through dashboards |



\## 9. Final Demo Checklist



\- \[ ] Start Kafka using Docker.

\- \[ ] Run the Python simulator.

\- \[ ] Verify messages in Kafka.

\- \[ ] Run the Kafka-to-Snowflake loader.

\- \[ ] Verify data in Snowflake.

\- \[ ] Run dbt models and tests.

\- \[ ] Check latest container status.

\- \[ ] Check HIGH, MEDIUM and LOW demo scenarios.

\- \[ ] Open the Superset dashboard.

\- \[ ] Explain the data pipeline and business purpose.



\## 10. Important Note



AtmoSync currently uses simulated sensor data, mock commodity prices and configurable demo shelf-life assumptions. Its risk and arbitrage outputs demonstrate an analytics workflow and should not be treated as certified spoilage predictions or guaranteed market opportunities.



## Reliability Testing

The AtmoSync pipeline was tested to verify Kafka availability, message ingestion, and duplicate handling.

### 1. Kafka Restart Persistence Test
- Restarted the Kafka container.
- Verified that the `container-telemetry` topic was still available.
- Confirmed that the topic had 3 partitions.
- Result: PASS.

### 2. Kafka Producer Test
- Started the Python Kafka producer.
- Verified that sensor readings from all 10 avocado containers were sent to Kafka.
- Result: PASS.

### 3. Snowflake Loader Test
- Started `kafka_to_snowflake.py`.
- Verified that Kafka messages were consumed and inserted into Snowflake.
- Result: PASS.

### 4. Kafka Metadata Tracking
The loader stores Kafka topic, partition, and offset information with each newly tracked message.

Snowflake verification results:

| Metric | Verified Count |
|---|---:|
| Total records | 21,312 |
| Tracked messages | 1,030 |
| Tracked offsets | 1,030 |

### 5. Duplicate Metadata Check
- Grouped tracked records by Kafka topic, partition, and offset.
- Checked for repeated Kafka message identifiers.
- The query returned no duplicate groups.
- Result: PASS.

### Conclusion
The reliability tests confirmed that Kafka remained accessible after restart, the producer sent messages successfully, and the Snowflake loader stored messages with Kafka metadata.

**Note:** The duplicate check verifies uniqueness of tracked Kafka offsets. It does not establish complete exactly-once delivery or remove duplicates from historical records.


### 6. Loader Restart and Fresh Message Recovery Test

- Stopped the Kafka producer and Snowflake loader.
- Restarted the Snowflake loader.
- Verified that the loader reconnected to Kafka.
- Checked the Kafka consumer group offsets.
- Confirmed that all three partitions had zero consumer lag.
- Started the producer again and generated fresh sensor messages.
- Verified that new messages were inserted into Snowflake.

Final verification:

| Metric | Result |
|---|---:|
| Total Snowflake records | 21,912 |
| Tracked Kafka messages | 1,630 |
| Tracked Kafka offsets | 1,630 |
| Duplicate tracked offsets | 0 |
| Consumer lag | 0 |

**Result:** PASS.

Note: This test confirms successful loader restart, continued ingestion, and uniqueness of tracked Kafka offsets. It does not prove exactly-once delivery or crash-window recovery without data loss.
