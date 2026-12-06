# Week 4 Report - AtmoSync (Weeks: 30 Nov to 6 Dec 2026)

## Team Lead and BI/Alerts (Shreya Kolam)

### Done
- Built the Recommended Reroute Destinations table on the Arbitrage dashboard.
- Published both Superset dashboards (Container overview and Arbitrage).
- Set up Slack alerts (#atmosync-alerts) for containers with an arbitrage opportunity.
- Fixed the alert format (shelf life and uplift shown with 1 decimal).
- Rotated the Slack webhook for security and retested: Found 10, Sent 10.
- Wrote the Superset setup guide, demo script, test plans and first full draft of the project report.
- Updated architecture.md with the Week 3 and 4 layers.
- Checked Superset user roles (Admin, Alpha, Gamma, Public, sql_lab).

### Challenges and solutions
- Slack returned 404 after the webhook change. Cause: an old webhook was saved in the PowerShell session and overrode .env. Fix: cleared it and retested.
- Most containers show 0 days of remaining shelf life. Solution: Prakash prepared demo scenarios (2 HIGH, 2 MEDIUM, 6 LOW). Superset will be switched to that model.

### Next
- Switch Superset to the demo scenarios model.
- End-to-end demo run, final PPT, merge to main, final submission.

## Data Engineering (Prakash Naik)
- To be added after his final update.