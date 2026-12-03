
import os
import json
import snowflake.connector
from dotenv import load_dotenv

load_dotenv()

conn = None
cursor = None

# Sample telemetry record
sample_reading = {
    "container_id": "CNT-001",
    "commodity": "avocado",
    "timestamp": "2026-11-19T10:30:00Z",
    "temperature": 7.2,
    "humidity": 82.5,
    "vibration": 0.15,
    "lat": 19.0760,
    "lon": 72.8777
}

try:
    conn = snowflake.connector.connect(
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        user=os.getenv("SNOWFLAKE_USER"),
        password=os.getenv("SNOWFLAKE_PASSWORD"),
        role=os.getenv("SNOWFLAKE_ROLE"),
        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
        database=os.getenv("SNOWFLAKE_DATABASE"),
        schema=os.getenv("SNOWFLAKE_SCHEMA"),
    )

    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO RAW_EVENTS (RAW_PAYLOAD) SELECT PARSE_JSON(%s)",
        (json.dumps(sample_reading),)
    )

    conn.commit()

    print("Sample telemetry successfully inserted into Snowflake!")
    print(f"Container: {sample_reading['container_id']}")

except Exception as e:
    print("Snowflake insert failed.")
    print(f"Error: {e}")

finally:
    if cursor:
        cursor.close()
    if conn:
        conn.close()
