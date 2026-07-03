# Clawvisor AI Marketing Operations Agent — PoC

This proof of concept automates part of the Marketing stage for a B2B AI security startup like Clawvisor.

## What it does
- Reads market signals from sample social/community sources.
- Detects trending topics and customer pain points.
- Scores inbound leads based on urgency, company type, size, and pain point.
- Generates a weekly marketing report.
- Generates a 7-day content calendar.
- Exports lead scoring results.

## How to run
```bash
python3 marketing_ops_agent.py
```

Outputs will be created in the `outputs/` folder.

## Files
- `data/market_signals.json`: sample market/social signals
- `data/leads.csv`: sample inbound leads
- `marketing_ops_agent.py`: main PoC script
- `outputs/weekly_marketing_report.md`: generated report
- `outputs/content_calendar.csv`: generated content plan
- `outputs/lead_scores.csv`: generated lead scores

## Notes
This PoC does not require API keys. In production, integrations can be added for LinkedIn, X/Twitter, GitHub, CRM, email, and analytics tools.
