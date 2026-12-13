
import os
import json
import time
import uuid
import logging

import snowflake.connector
from dotenv import load_dotenv

# Load project-root environment variables
load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(message)s")

BATCH_SIZES = [50, 100, 200]
TOTAL_RECORDS = 3000

def generate_records():
    """Generate synthetic telemetry records for benchmarking."""
    records = []

    for i in range(TOTAL_RECORDS):
        payload = {
            "container_id": f"BENCH-{i % 10 + 1:03d}",
            "commodity": "avocado",
            "temperature": round(5 + (i % 40) * 0.1, 2),
            "humidity": round(75 + (i % 20) * 0.5, 2),
            "benchmark_id": str(uuid.uuid4()),
        }

        records.append(payload)

    return records


def main():
    required = [
        "SNOWFLAKE_ACCOUNT",
        "SNOWFLAKE_USER",
        "SNOWFLAKE_PASSWORD",
        "SNOWFLAKE_ROLE",
        "SNOWFLAKE_WAREHOUSE",
        "SNOWFLAKE_DATABASE",
        "SNOWFLAKE_SCHEMA",
    ]

    missing = [key for key in required if not os.getenv(key)]

    if missing:
        raise EnvironmentError(
            "Missing environment variables: " + ", ".join(missing)
        )

    connection = None
    cursor = None
    table_name = "ATMO_BATCH_BENCHMARK_" + uuid.uuid4().hex[:10].upper()

    results = []

    try:
        print("Connecting to Snowflake...")

        connection = snowflake.connector.connect(
            account=os.getenv("SNOWFLAKE_ACCOUNT"),
            user=os.getenv("SNOWFLAKE_USER"),
            password=os.getenv("SNOWFLAKE_PASSWORD"),
            role=os.getenv("SNOWFLAKE_ROLE"),
            warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
            database=os.getenv("SNOWFLAKE_DATABASE"),
            schema=os.getenv("SNOWFLAKE_SCHEMA"),
            session_parameters={"TIMEZONE": "UTC"},
        )

        cursor = connection.cursor()

        # Create isolated temporary benchmark table
        cursor.execute(f"""
            CREATE TEMPORARY TABLE {table_name} (
                RAW_PAYLOAD VARIANT,
                BENCHMARK_ID VARCHAR
            )
        """)

        records = generate_records()

        print(f"Generated {len(records)} synthetic records.")
        print("Starting benchmark...\n")

        for batch_size in BATCH_SIZES:
            cursor.execute(f"TRUNCATE TABLE {table_name}")

            start_time = time.perf_counter()

            for start in range(0, TOTAL_RECORDS, batch_size):
                batch = records[start:start + batch_size]

                values = ", ".join(["(%s, %s)"] * len(batch))

                params = tuple(
                    value
                    for record in batch
                    for value in (
                        json.dumps(record),
                        record["benchmark_id"],
                    )
                )

                query = f"""
                    MERGE INTO {table_name} AS target
                    USING (
                        SELECT
                            PARSE_JSON(column1) AS RAW_PAYLOAD,
                            column2 AS BENCHMARK_ID
                        FROM VALUES {values}
                    ) AS source
                    ON target.BENCHMARK_ID = source.BENCHMARK_ID
                    WHEN NOT MATCHED THEN
                        INSERT (RAW_PAYLOAD, BENCHMARK_ID)
                        VALUES (source.RAW_PAYLOAD, source.BENCHMARK_ID)
                """

                cursor.execute(query, params)

            connection.commit()

            elapsed = time.perf_counter() - start_time
            throughput = TOTAL_RECORDS / elapsed

            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            inserted = cursor.fetchone()[0]

            results.append({
                "batch_size": batch_size,
                "records": inserted,
                "seconds": elapsed,
                "records_per_second": throughput,
            })

            print(f"Batch size: {batch_size}")
            print(f"Records inserted: {inserted}")
            print(f"Execution time: {elapsed:.3f} seconds")
            print(f"Throughput: {throughput:.2f} records/second\n")

        print("=" * 55)
        print("BATCH SIZE PERFORMANCE COMPARISON")
        print("=" * 55)

        print(
            f"{'Batch':<12}{'Records':<12}"
            f"{'Time (s)':<14}{'Records/sec':<15}"
        )

        for result in results:
            print(
                f"{result['batch_size']:<12}"
                f"{result['records']:<12}"
                f"{result['seconds']:<14.3f}"
                f"{result['records_per_second']:<15.2f}"
            )

        best = max(results, key=lambda item: item["records_per_second"])

        print("\nFastest measured batch size:", best["batch_size"])

    finally:
        if cursor is not None:
            try:
                cursor.execute(f"DROP TABLE IF EXISTS {table_name}")
                connection.commit()
                print("\nTemporary benchmark table cleaned up.")
            except Exception as cleanup_error:
                print("Temporary table cleanup warning:", cleanup_error)

            cursor.close()

        if connection is not None:
            connection.close()


if __name__ == "__main__":
    main()
