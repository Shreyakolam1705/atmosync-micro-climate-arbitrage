
import os
import json
import snowflake.connector
from dotenv import load_dotenv
from pathlib import Path


# Project paths
BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent

ENV_FILE = PROJECT_DIR / ".env"
INPUT_FILE = PROJECT_DIR / "data" / "generated" / "commodity_prices.jsonl"

# Load environment variables
load_dotenv(ENV_FILE)


def main():

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Pricing file not found: {INPUT_FILE}"
        )

    # Read generated pricing records
    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        records = [
            json.loads(line)
            for line in file
            if line.strip()
        ]

    if not records:
        raise ValueError("No pricing records found.")

    conn = None
    cursor = None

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

        for record in records:
            cursor.execute(
                """
                INSERT INTO RAW_COMMODITY_PRICES (RAW_PAYLOAD)
                SELECT PARSE_JSON(%s)
                """,
                (json.dumps(record),)
            )

            print(
                f"Inserted pricing record: "
                f"{record['commodity']} - "
                f"{record.get('secondary_market_name')}"
            )

        conn.commit()

        print("-" * 45)
        print(
            f"Successfully inserted {len(records)} "
            "pricing record(s) into Snowflake."
        )

    except Exception as error:
        if conn:
            conn.rollback()

        print("Snowflake pricing insert failed.")
        print(f"Error: {error}")
        raise

    finally:
        if cursor:
            cursor.close()

        if conn:
            conn.close()


if __name__ == "__main__":
    main()
