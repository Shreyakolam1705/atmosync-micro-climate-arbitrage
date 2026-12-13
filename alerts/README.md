# AtmoSync Slack Alerts

Sends a Slack message for each container that has a spoilage arbitrage opportunity.

## How it works
1. Reads ATMOSYNC.RAW.SPOILAGE_ARBITRAGE in Snowflake (read-only role).
2. Keeps rows with arbitrage_status = POTENTIAL_ARBITRAGE.
3. Takes the latest reading for each container.
4. Posts one message per container to a Slack channel using an Incoming Webhook.
5. Saves alerted container IDs in alerts/alerted_containers.json (local only, git-ignored), so the same container is not alerted twice.

## Setup
1. Install packages: pip install -r alerts/requirements.txt
2. Copy .env.example to .env in the main project folder.
3. Fill the values in .env (never commit this file).
4. Run: python alerts/send_alerts.py

## Notes
- Market name and prices are simulated demo data.
- To send alerts again for testing, delete alerts/alerted_containers.json.
- Never commit .env or the Slack webhook link.