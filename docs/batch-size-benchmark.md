# AtmoSync Batch Size Performance Benchmark

## 1. Objective

The objective of this benchmark is to compare different batch sizes for inserting telemetry records into Snowflake and identify which batch size provides better throughput.

## 2. Test Configuration

- Database: Snowflake
- Total synthetic records per test: 3,000
- Batch sizes tested: 50, 100, 200
- Table: Temporary benchmark table
- Data: Synthetic avocado container telemetry
- Operation: Snowflake MERGE
- Production RAW_EVENTS table: Not modified

## 3. Benchmark Results

| Batch Size | Records Inserted | Execution Time (seconds) | Throughput (records/second) |
|---:|---:|---:|---:|
| 50 | 3,000 | 34.192 | 87.74 |
| 100 | 3,000 | 16.800 | 178.57 |
| 200 | 3,000 | 8.924 | 336.18 |

## 4. Result Analysis

Batch size 200 achieved the highest measured throughput of 336.18 records per second.

Compared with batch size 50, batch size 200 achieved approximately 3.83 times the throughput in this test.

Increasing the batch size reduced the number of Snowflake MERGE operations required to process the same 3,000 records.

## 5. Production Decision

The current production Kafka-to-Snowflake loader batch size remains 100.

Although batch size 200 performed best in this isolated benchmark, the test used synthetic data and did not measure the complete Kafka-to-Snowflake pipeline.

Further end-to-end testing is required before changing the production configuration.

## 6. Cleanup and Safety

- All benchmark records were synthetic.
- A temporary Snowflake table was used.
- The temporary benchmark table was successfully dropped after testing.
- The production RAW_EVENTS table and Kafka offsets were not modified by this benchmark.

## 7. Conclusion

The benchmark showed that larger batch sizes improved Snowflake insertion throughput in the isolated test.

Batch size 200 was the fastest among the tested configurations, while batch size 100 remains the current production setting pending end-to-end validation.