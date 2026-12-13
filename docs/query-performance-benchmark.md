# AtmoSync Query Performance Benchmark

## 1. Objective

The objective of this benchmark is to measure the baseline query performance of AtmoSync analytics views and evaluate whether clustering keys or materialized views are currently necessary.

## 2. Test Environment

- Database: Snowflake
- Schema: RAW
- Source telemetry table: RAW_EVENTS
- Source pricing table: RAW_COMMODITY_PRICES
- Analytics views: SPOILAGE_ARBITRAGE and LATEST_CONTAINER_STATUS

## 3. Baseline Query Results

### Query 1: Spoilage Arbitrage

```sql
SELECT COUNT(*)
FROM ATMOSYNC.RAW.SPOILAGE_ARBITRAGE;
```

| Metric | Result |
|---|---:|
| Compilation | 677 ms |
| Queued provisioning | 76 ms |
| Execution | 221 ms |
| Total duration | 974 ms |

### Query 2: Latest Container Status

```sql
SELECT *
FROM ATMOSYNC.RAW.LATEST_CONTAINER_STATUS;
```

| Metric | Result |
|---|---:|
| Compilation | 891 ms |
| Queued provisioning | 79 ms |
| Execution | 384 ms |
| Total duration | 1.4 seconds |

These measurements represent baseline observations from Snowflake Query Profile. They are not before-and-after optimization results.

## 4. Underlying Table Statistics

| Table | Rows | Size |
|---|---:|---:|
| RAW_EVENTS | 55,682 | 836 KB |
| RAW_COMMODITY_PRICES | 2 | 2 KB |

Neither underlying table currently has a clustering key.

## 5. View Structure

The analytics pipeline uses the following dbt views:

- STG_IOT_READINGS
- STG_COMMODITY_PRICES
- INT_IOT_PRICING
- SPOILAGE_ARBITRAGE
- LATEST_CONTAINER_STATUS

SPOILAGE_ARBITRAGE and LATEST_CONTAINER_STATUS are regular Snowflake views, not materialized views.

## 6. Clustering and Materialized View Evaluation

### Clustering Keys

Clustering keys were evaluated but not implemented.

The RAW_EVENTS table currently contains 55,682 rows and occupies approximately 836 KB. At this data size, additional clustering maintenance is not justified by the available benchmark evidence.

### Materialized Views

Materialized views were evaluated but not implemented.

The current dataset is relatively small, and no measured performance bottleneck has demonstrated a need for additional materialization and maintenance costs.

## 7. Conclusion

The baseline benchmark confirms that both analytics queries execute successfully in Snowflake.

The measured total durations were 974 ms for SPOILAGE_ARBITRAGE and approximately 1.4 seconds for LATEST_CONTAINER_STATUS.

Clustering keys and materialized views were not introduced because the current dataset is small and there is insufficient evidence that these optimizations would provide meaningful benefits.

Future performance testing can be repeated as telemetry volume increases.

## 8. Limitations

- Measurements represent individual baseline query executions.
- Query timings may vary due to compilation, warehouse provisioning, and caching.
- No optimized before-and-after comparison was performed.
- No performance improvement is claimed.
- Table statistics reflect the time of measurement.