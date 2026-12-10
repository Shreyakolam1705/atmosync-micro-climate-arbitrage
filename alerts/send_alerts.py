import json
import os
import sys

import requests
import snowflake.connector
from dotenv import load_dotenv

load_dotenv()

STATE_FILE = os.path.join(os.path.dirname(__file__), "alerted_containers.json")

QUERY = """
SELECT container_id, commodity, spoilage_risk,
       estimated_remaining_shelf_life_days, secondary_market_name,
       market_price_uplift_pct, reading_timestamp

FROM ATMOSYNC.RAW.SPOILAGE_ARBITRAGE
WHERE arbitrage_status = 'POTENTIAL_ARBITRAGE'
QUALIFY ROW_NUMBER() OVER (
    PARTITION BY container_id ORDER BY reading_timestamp DESC
) = 1
"""


def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE) as f:
            return set(json.load(f))
    return set()


def save_state(alerted):
    with open(STATE_FILE, "w") as f:
        json.dump(sorted(alerted), f)


def main():
    webhook = os.getenv("SLACK_WEBHOOK_URL")
    if not webhook:
        sys.exit("SLACK_WEBHOOK_URL is missing in .env")

    conn = snowflake.connector.connect(
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        user=os.getenv("SNOWFLAKE_USER"),
        password=os.getenv("SNOWFLAKE_PASSWORD"),
        role=os.getenv("SNOWFLAKE_ROLE"),
        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
        database=os.getenv("SNOWFLAKE_DATABASE"),
        schema=os.getenv("SNOWFLAKE_SCHEMA"),
    )
    try:
        cur = conn.cursor()
        cur.execute(QUERY)
        rows = cur.fetchall()
    finally:
        conn.close()

    print(f"Found {len(rows)} container(s) with arbitrage opportunity")
    alerted = load_state()
    sent = 0

    for (cid, commodity, risk, shelf, market, uplift, ts) in rows:
        if cid in alerted:
            continue
        text = (
            ":rotating_light: *AtmoSync Arbitrage Alert*\n"
            f"*Container:* {cid}\n"
            f"*Commodity:* {commodity}\n"
            f"*Spoilage risk:* {risk}\n"
            f"*Remaining shelf life (days):* {float(shelf):.1f}\n"
            f"*Recommended reroute market:* {market}\n"
            f"*Price uplift (%):* {float(uplift):.1f}\n"
            "_Simulated demo data_"
        )
        resp = requests.post(webhook, json={"text": text}, timeout=15)
        if resp.status_code == 200:
            alerted.add(cid)
            sent += 1
        else:
            print(f"Slack error for {cid}: {resp.status_code}")

    save_state(alerted)
    print(f"Sent {sent} new alert(s)")


if __name__ == "__main__":
    main()