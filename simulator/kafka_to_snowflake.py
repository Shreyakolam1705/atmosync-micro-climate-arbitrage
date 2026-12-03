
import os
import json
import logging

import snowflake.connector
from dotenv import load_dotenv
from kafka import KafkaConsumer

# Load environment variables from the project root .env file
load_dotenv()

# Check required environment variables
REQUIRED_ENV_VARS = [
    "SNOWFLAKE_ACCOUNT",
    "SNOWFLAKE_USER",
    "SNOWFLAKE_PASSWORD",
    "SNOWFLAKE_ROLE",
    "SNOWFLAKE_WAREHOUSE",
    "SNOWFLAKE_DATABASE",
    "SNOWFLAKE_SCHEMA",
]

missing_vars = [
    name for name in REQUIRED_ENV_VARS
    if not os.getenv(name)
]

if missing_vars:
    raise EnvironmentError(
        "Missing required environment variables: "
        + ", ".join(missing_vars)
    )

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

TOPIC = "container-telemetry"

BOOTSTRAP_SERVERS = os.getenv(
    "KAFKA_BOOTSTRAP_SERVERS",
    "localhost:9092"
)

BATCH_SIZE = 100

consumer = None
connection = None
cursor = None

try:
    # Connect to Snowflake
    logging.info("Connecting to Snowflake...")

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

    logging.info("Connected to Snowflake successfully.")

    # Connect to Kafka
    logging.info("Connecting to Kafka...")

    consumer = KafkaConsumer(
        TOPIC,
        bootstrap_servers=BOOTSTRAP_SERVERS,
        group_id="atmosync-snowflake-loader",
        enable_auto_commit=False,
        auto_offset_reset="earliest",
        value_deserializer=lambda message: json.loads(
            message.decode("utf-8")
        )
    )

    logging.info("Connected to Kafka.")
    logging.info("Listening for messages from topic: %s", TOPIC)
    logging.info("Batch size: %d", BATCH_SIZE)
    logging.info("Duplicate protection enabled.")
    logging.info("Press Ctrl+C to stop.")

    while True:

        # Read messages from Kafka
        records = consumer.poll(
            timeout_ms=1000,
            max_records=BATCH_SIZE
        )

        # Collect messages from all Kafka partitions
        messages = [
            message
            for partition_records in records.values()
            for message in partition_records
        ]

        if not messages:
            continue

        logging.info(
            "Received %d messages from Kafka.",
            len(messages)
        )

        # Prepare messages with Kafka metadata
        rows = [
            (
                json.dumps(message.value),
                message.topic,
                message.partition,
                message.offset
            )
            for message in messages
        ]

        # Create SQL placeholders
        placeholders = ", ".join(
            ["(%s, %s, %s, %s)"] * len(rows)
        )

        # Flatten rows into SQL parameters
        params = tuple(
            value
            for row in rows
            for value in row
        )

        # Insert only Kafka messages not already stored
        insert_query = f"""
            MERGE INTO RAW_EVENTS AS target
            USING (
                SELECT
                    PARSE_JSON(column1) AS RAW_PAYLOAD,
                    column2::VARCHAR AS KAFKA_TOPIC,
                    column3::NUMBER AS KAFKA_PARTITION,
                    column4::NUMBER AS KAFKA_OFFSET
                FROM VALUES {placeholders}
            ) AS source

            ON target.KAFKA_TOPIC = source.KAFKA_TOPIC
            AND target.KAFKA_PARTITION = source.KAFKA_PARTITION
            AND target.KAFKA_OFFSET = source.KAFKA_OFFSET

            WHEN NOT MATCHED THEN
                INSERT (
                    RAW_PAYLOAD,
                    KAFKA_TOPIC,
                    KAFKA_PARTITION,
                    KAFKA_OFFSET
                )
                VALUES (
                    source.RAW_PAYLOAD,
                    source.KAFKA_TOPIC,
                    source.KAFKA_PARTITION,
                    source.KAFKA_OFFSET
                )
        """

        logging.info(
            "Checking Kafka message metadata and inserting new records..."
        )

        # Execute Snowflake MERGE
        cursor.execute(insert_query, params)

        # Commit Snowflake first
        connection.commit()

        # Commit Kafka offsets after Snowflake succeeds
        consumer.commit()

        logging.info(
            "Successfully processed %d Kafka messages.",
            len(messages)
        )

except KeyboardInterrupt:
    logging.info("Loader stopped by user.")

except Exception:
    if connection:
        connection.rollback()

    logging.exception("Kafka-to-Snowflake loader failed.")

finally:
    if consumer:
        consumer.close()

    if cursor:
        cursor.close()

    if connection:
        connection.close()

    logging.info("Loader shut down.")
