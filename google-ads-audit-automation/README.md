# Google Ads Weekly Audit & Asana Task Automation

Automated weekly audit system for Google Ads accounts that identifies performance issues, spots opportunities, and creates structured tasks in Asana.

## Features

- **15 Comprehensive Audit Checks** covering:
  - High Priority: Zero conversion keywords, high CPA campaigns, wasted spend, budget caps, bidding issues, CPC anomalies, conversion drops
  - Medium Priority: High CPC keywords, irrelevant search terms, low CTR, ad copy issues, targeting issues, budget issues
  - Low Priority: Low quality scores, missing negative keywords

- **Senior PPC Manager Logic**:
  - Strategic observations (account structure, brand vs non-brand analysis)
  - Opportunity identification (high-performing keywords to scale)
  - Contextual recommendations with actionable next steps

- **Asana Integration**:
  - Main task per account with executive summary
  - Subtasks for each issue category
  - Proper assignment to account owners
  - Followers added automatically
  - Priority-based due dates (1/2/3 days)

- **Automated Scheduling**: Runs every Monday at 9 AM EST via cron

---

## Setup Instructions

### 1. Install Dependencies

```bash
cd google-ads-audit-automation

# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate

# Install required packages
pip install -r requirements.txt
```

### 2. Configure Asana API Token

1. Get your Asana Personal Access Token:
   - Go to: https://app.asana.com/0/developer-console
   - Click **"Create new token"**
   - Name it: "Google Ads Audit Automation"
   - Copy the token

2. Add token to config file:
   ```bash
   nano config/accounts.yaml
   ```

3. Replace `REPLACE_WITH_YOUR_ASANA_API_TOKEN` with your actual token:
   ```yaml
   asana:
     account_id: "9552327312082"
     api_token: "YOUR_ACTUAL_TOKEN_HERE"
   ```

### 3. Verify Account Configuration

The file `config/accounts.yaml` contains all account mappings:
- Google Ads account IDs
- Owner emails (for Asana assignment)
- Collaborator emails (for Asana followers)
- Asana project IDs

Double-check that all information is correct.

### 4. Test the Automation

Run manually to test:

```bash
./run-audit.sh
```

This will:
- Fetch data from all 11 Google Ads accounts
- Run comprehensive audits
- Create Asana tasks (if token is configured)
- Save results to `logs/` directory

Check the logs:
```bash
tail -f logs/audit_YYYYMMDD.log
```

### 5. Set Up Cron Job (Weekly Automation)

To run automatically every Monday at 9 AM EST:

```bash
# Open crontab editor
crontab -e

# Add this line (adjust path to your actual location):
0 9 * * 1 /Users/sonianunez/Documents/Claude\ Code/google-ads-audit-automation/run-audit.sh >> /Users/sonianunez/Documents/Claude\ Code/google-ads-audit-automation/logs/cron.log 2>&1
```

**Note**: The cron job runs at 9 AM in your **server's timezone**. If your server is not in EST, adjust accordingly:

```bash
# For EST (if server is in different timezone)
0 14 * * 1  # 2 PM UTC = 9 AM EST (during standard time)
0 13 * * 1  # 1 PM UTC = 9 AM EDT (during daylight saving)
```

To verify cron is set up:
```bash
crontab -l
```

---

## Project Structure

```
google-ads-audit-automation/
├── config/
│   └── accounts.yaml          # Account mapping and Asana config
├── src/
│   ├── main.py                # Main orchestration script
│   ├── google_ads_client.py   # Google Ads data fetcher (via MCP)
│   ├── audit_engine.py        # 15 audit checks + PPC logic
│   └── asana_client.py        # Asana task creator
├── logs/                      # Audit logs and JSON outputs
├── run-audit.sh              # Shell wrapper script
├── requirements.txt          # Python dependencies
└── README.md                 # This file
```

---

## How It Works

### 1. Data Collection
- Connects to Google Ads via MCP tools (Single Grain Gateway)
- Pulls last 30 days of data for:
  - Campaign performance
  - Keyword performance
  - Search terms reports
  - Account-level metrics

### 2. Audit Analysis
- Calculates account averages (CPC, CPA, CTR)
- Runs 15 audit checks with thresholds
- Identifies high/medium/low priority issues
- Finds scaling opportunities
- Provides strategic observations

### 3. Asana Task Creation
- **Main Task**: "Weekly Audit - [Account Name] - [Date]"
  - Executive summary with health status
  - Key metrics (spend, conversions, CPA, CPC)
  - Issue counts by priority
  - Top issue and opportunity
  - Due date based on priority

- **Subtasks**: One per issue category found
  - Findings table with metrics
  - Specific recommendations
  - Senior PPC manager context

### 4. Assignment & Notifications
- Main task assigned to account owner
- Collaborators added as followers
- Asana sends email notifications automatically

---

## Output Examples

### Asana Main Task

```
Weekly Audit - Helium10 - 2025-01-22

## Executive Summary

Account Health: ⚠️ Needs Attention

Period: 2024-12-23 - 2025-01-22 (Last 30 days)

Key Metrics:
- Total Spend: $45,230
- Conversions: 892
- Average CPA: $50.70
- Average CPC: $3.42

Issues Found:
- 🔴 High Priority: 2 issues
- 🟡 Medium Priority: 4 issues
- 🟢 Low Priority: 1 issue

Estimated Wasted Spend: $1,230

Top Issue: 3 keywords have spent $100+ with zero conversions

Top Opportunity: "amazon fba software" keyword converting at 2x account average - scale
```

### Asana Subtask Example

```
Zero Conversion Keywords (3 found)

## Zero Conversion Keywords

Priority: High
Potential Impact: $847.00

### Findings

| Keyword | Campaign | Spend | Clicks | CPC |
|---------|----------|-------|--------|-----|
| inventory management tool | NB - Software | $412.00 | 89 | $4.63 |
| product research amazon | NB - Research | $287.00 | 52 | $5.52 |
| fba calculator free | NB - Tools | $148.00 | 41 | $3.61 |

### Recommended Actions

1. Pause immediately: "inventory management tool" - highest spend, likely too broad
2. Review search terms: Check what queries triggered "product research amazon"
3. Test landing page: "fba calculator free" has decent CTR but no conversions

### Context

Keywords spending without converting indicate poor targeting, low intent, or landing page issues...
```

---

## Troubleshooting

### Asana tasks not being created?

1. Check if API token is configured:
   ```bash
   grep "api_token" config/accounts.yaml
   ```

2. Verify token is valid:
   ```bash
   curl -H "Authorization: Bearer YOUR_TOKEN" https://app.asana.com/api/1.0/users/me
   ```

3. Check logs for errors:
   ```bash
   tail -50 logs/audit_YYYYMMDD.log
   ```

### Google Ads data not fetching?

- Ensure you're running in Claude Code environment (MCP tools available)
- Verify account IDs are correct in `config/accounts.yaml`
- Check MCP gateway is running and authenticated

### Cron job not running?

1. Check cron is active:
   ```bash
   crontab -l
   ```

2. Check cron logs:
   ```bash
   tail -f logs/cron.log
   ```

3. Verify script has execute permissions:
   ```bash
   ls -l run-audit.sh
   ```

---

## Manual Testing

### Test with one account

Edit `src/main.py` temporarily to process only one account:

```python
# Around line 83, change:
for account_config in config['accounts']:

# To:
for account_config in config['accounts'][:1]:  # Only first account
```

### Test without Asana

The script will run audits and save JSON outputs to `logs/` even without Asana token configured. You can review findings locally before enabling Asana integration.

### View audit results

```bash
# Latest audit log
tail -f logs/audit_$(date +%Y%m%d).log

# Latest JSON outputs
ls -lt logs/*.json | head -5
cat logs/Account_Name_YYYYMMDD.json | jq .
```

---

## Audit Thresholds

All thresholds are configurable in `src/audit_engine.py`:

```python
self.THRESHOLDS = {
    "high_cpc_percent": 0.50,      # 50% above average
    "zero_conv_spend": 100,        # $100+ spend
    "low_quality_score": 3,
    "high_cpa_percent": 0.50,      # 50% above average
    "wasted_spend_high": 100,      # Flag as high if >$100
    "wasted_spend_threshold": 50,  # $50+ spend with 0 clicks
    "budget_cap_percent": 0.95,    # 95% of budget
    "low_ctr": 0.01,              # 1%
    "neg_keyword_spend": 25,       # $25+ spend
    "learning_period_days": 14,
    "cpc_anomaly_zscore": 2.5,
    "irrelevant_st_spend": 50      # $50+ for search terms
}
```

Adjust these based on your agency's standards.

---

## Support

For issues or questions:
1. Check logs: `logs/audit_YYYYMMDD.log`
2. Review JSON outputs: `logs/*.json`
3. Test manually: `./run-audit.sh`

---

## License

Internal use only - Single Grain
