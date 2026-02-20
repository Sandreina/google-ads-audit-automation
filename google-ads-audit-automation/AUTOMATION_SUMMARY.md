# Google Ads Audit Automation - Complete Summary

## 🎯 What This Does

**Automatically audits 11 Google Ads accounts every Monday at 9 AM EST and creates Asana tasks with findings.**

---

## 📊 The Workflow

```
Monday 9 AM EST (Cron)
    ↓
📥 Fetch Google Ads Data (last 30 days)
    • Campaign performance
    • Keyword performance
    • Search terms reports
    • Account metrics
    ↓
🔍 Run 15 Audit Checks
    • Zero conversion keywords ($100+)
    • High CPA campaigns (>50% avg)
    • Wasted spend
    • Budget caps
    • CPC anomalies
    • Low CTR, high CPC, etc.
    ↓
🧠 Senior PPC Analysis
    • Strategic observations
    • Opportunity identification
    • Contextual recommendations
    ↓
📋 Create Asana Tasks
    • Main task per account
    • Subtasks per issue type
    • Assigned to owner
    • Followers added
    • Priority-based due dates
    ↓
✅ Done! Email notifications sent
```

---

## 📂 Project Structure

```
google-ads-audit-automation/
├── config/
│   └── accounts.yaml              ← Account mapping + Asana token
├── src/
│   ├── main.py                    ← Orchestration
│   ├── google_ads_client.py       ← Data fetcher
│   ├── audit_engine.py            ← 15 checks + PPC logic
│   └── asana_client.py            ← Task creator
├── logs/                          ← Audit logs + JSON outputs
├── setup.sh                       ← One-time setup
├── run-audit.sh                   ← Weekly runner
├── requirements.txt               ← Dependencies
└── README.md                      ← Full instructions
```

---

## 🚀 Quick Start

### 1. Setup (One Time)
```bash
cd google-ads-audit-automation
./setup.sh
```

### 2. Add Asana Token
```bash
nano config/accounts.yaml
# Replace: REPLACE_WITH_YOUR_ASANA_API_TOKEN
# Get token: https://app.asana.com/0/developer-console
```

### 3. Test Run
```bash
./run-audit.sh
```

### 4. Schedule Weekly (Monday 9 AM EST)
```bash
crontab -e
# Add this line:
0 9 * * 1 /Users/sonianunez/Documents/Claude\ Code/google-ads-audit-automation/run-audit.sh >> /Users/sonianunez/Documents/Claude\ Code/google-ads-audit-automation/logs/cron.log 2>&1
```

---

## 📋 Accounts Configured

| Account | Owner | Asana Project |
|---------|-------|---------------|
| Schumacher Homes | Edward Hennessy | 1206971811886881 |
| RoadGuard Interlock | Nate Spickard | 1211066345948595 |
| Low Cost Interlock | Nate Spickard | 1210056306194834 |
| MadCap | James Parr | 1210907953223649 |
| Helium10 | Edward Hennessy | 1211176305843832 |
| UpKeep | Nate Spickard | 1211151764969466 |
| Smartling | Melissa Meyers | 1211212325629848 |
| Spark Hire | Melissa Meyers | 1211223085802582 |
| Tax Lien Code | Courtney Moore | 1211722795714099 |
| Green Wave | Melissa Meyers | 1210743020038712 |
| Hyperdrive | Melissa Meyers | 1210400212968837 |

---

## 🔍 15 Audit Checks

### 🔴 High Priority (Due: 1 day)
1. **Zero Conversion Keywords** - $100+ spend, 0 conversions
2. **High CPA Campaigns** - >50% above account average
3. **Wasted Spend** - Paused items, $50+ spend with 0 clicks
4. **Budget Capped Campaigns** - Limited by budget flag or 95%+ spent
5. **Bidding Issues** - Learning >14 days, limited by bid
6. **CPC Anomaly** - Spikes (z-score >2.5)
7. **Conversion Drops** - CPA spikes, volume drops

### 🟡 Medium Priority (Due: 2 days)
8. **High CPC Keywords** - >50% above account average
9. **Irrelevant Search Terms** - Spend + 0 conv, or CTR <1%
10. **Low CTR** - Below 1%
11. **Ad Copy Issues** - Conv rate below ad group avg
12. **Targeting Issues** - Low impressions, narrow audience
13. **Budget Issues** - Lost impression share, underspending

### 🟢 Low Priority (Due: 3 days)
14. **Low Quality Score** - Below 3
15. **Missing Negative Keywords** - Clicks, 0 conv, $25+ spend

**Plus:**
- 🎯 **Opportunity Identification** - High performers to scale
- 📊 **Strategic Observations** - Account structure insights

---

## 📝 Asana Task Output

### Main Task Example
```
Title: Weekly Audit - Helium10 - 2025-01-22
Assigned: edward.hennessy@singlegrain.com
Followers: james.parr@, sonia.nunez@
Due: Tomorrow (if high priority issues)

Description:
## Executive Summary

Account Health: ⚠️ Needs Attention

Key Metrics:
- Total Spend: $45,230
- Conversions: 892
- Average CPA: $50.70

Issues Found:
- 🔴 High: 2 issues
- 🟡 Medium: 4 issues
- 🟢 Low: 1 issue

Estimated Wasted Spend: $1,230

Top Issue: 3 keywords with $100+ spend, 0 conversions
Top Opportunity: "amazon fba" keyword - scale (2x avg performance)
```

### Subtask Example
```
Title: Zero Conversion Keywords (3 found)

Description:
Priority: High
Impact: $847 wasted

Findings:
| Keyword | Campaign | Spend | Clicks |
|---------|----------|-------|--------|
| inventory tool | NB-Software | $412 | 89 |
| ...

Recommendations:
1. Pause "inventory tool" immediately
2. Review search terms for patterns
3. Test landing page alignment

Context: [Senior PPC insight on why this matters]
```

---

## 🛠️ Technical Details

### Requirements
- Python 3.8+
- Access to Google Ads via MCP (Single Grain Gateway)
- Asana Personal Access Token
- Cron (for scheduling)

### Dependencies
- `pyyaml` - Config file parsing
- `requests` - Asana API calls

### Data Sources
- Google Ads API (via MCP tools)
- Last 30 days of performance data
- Account averages calculated on-the-fly

### Outputs
- Asana tasks (one per account)
- JSON files (backup in logs/)
- Execution logs (logs/audit_YYYYMMDD.log)

---

## 📊 Success Metrics

### What Gets Tracked
- ✅ Successful audits per account
- ❌ Failed audits (with error details)
- 📈 Issue counts by priority
- 💰 Wasted spend identified
- 🎯 Opportunities found

### Log Files
```bash
# Today's audit log
logs/audit_20250122.log

# Cron execution log
logs/cron.log

# Individual account findings (JSON)
logs/Helium10_20250122.json
```

---

## 🔧 Customization

### Adjust Thresholds
Edit `src/audit_engine.py`:
```python
self.THRESHOLDS = {
    "zero_conv_spend": 100,    # Change to $50, $200, etc.
    "high_cpc_percent": 0.50,  # Change to 0.30 (30%), 0.75, etc.
    "low_ctr": 0.01,          # Change to 0.02 (2%), etc.
}
```

### Change Schedule
Edit cron:
```bash
# Current: Monday 9 AM EST
0 9 * * 1

# Change to: Every day 8 AM
0 8 * * *

# Change to: Twice a week (Mon/Thu 9 AM)
0 9 * * 1,4
```

### Add/Remove Accounts
Edit `config/accounts.yaml`

---

## 🚨 Troubleshooting

### Asana tasks not creating?
1. Check token: `grep api_token config/accounts.yaml`
2. Test token: `curl -H "Authorization: Bearer TOKEN" https://app.asana.com/api/1.0/users/me`
3. Check logs: `tail -50 logs/audit_*.log`

### Cron not running?
1. Verify: `crontab -l`
2. Check cron log: `tail logs/cron.log`
3. Test manually: `./run-audit.sh`

### Google Ads data failing?
- Must run in Claude Code (MCP environment)
- Verify account IDs in config
- Check MCP gateway is authenticated

---

## 📞 Support

**For hackathon demo:**
1. Run `./setup.sh` to install
2. Add Asana token to `config/accounts.yaml`
3. Test with `./run-audit.sh`
4. Check output in `logs/`

**For production:**
- Set up cron job
- Monitor `logs/cron.log` weekly
- Review Asana tasks created

---

## ✅ Checklist

- [ ] Run `./setup.sh`
- [ ] Get Asana API token from https://app.asana.com/0/developer-console
- [ ] Add token to `config/accounts.yaml`
- [ ] Test run: `./run-audit.sh`
- [ ] Check logs: `tail logs/audit_*.log`
- [ ] Set up cron: `crontab -e`
- [ ] Verify first Monday run
- [ ] Review Asana tasks created

---

**Built for Single Grain AI Hackathon**
**Created: January 2025**
