# CLAUDE.md - Project Intelligence

## Google Ads Weekly Audit Automation

### Overview
Automated weekly Google Ads audits that create actionable Asana tasks for account managers.

### Key Learnings (January 23, 2026)

#### Asana Task Creation Rules
1. **No weekend due dates** - Never assign tasks due on Saturday or Sunday
2. **Subtasks not supported** - The Asana MCP does not support creating subtasks (parent-child relationship). All action items must be included in the main task description
3. **One task per audit** - Create a single comprehensive task, not multiple separate tasks
4. **Clean formatting** - Use clear headers, bullet points, and spacing. Avoid messy tables that don't render well in Asana

#### Audit Content Guidelines
1. **Senior PPC perspective** - Write as a 10+ year experienced PPC manager
2. **Focus on findings only** - Don't list every campaign. Only highlight:
   - Issues requiring action
   - Opportunities for improvement
   - Critical problems
3. **Structure required**:
   - Executive Summary (2-3 sentences max)
   - Key Metrics (current vs previous, changes)
   - Priority Findings (HIGH/MEDIUM/LOW)
   - Action Items (specific, actionable, with context)
   - Recommended Next Steps
4. **No noise** - Skip campaigns performing well unless there's an insight
5. **Quantify impact** - Always include dollar amounts for wasted spend, potential savings

#### Date Calculations
- Reporting window: Last 30 full days ending yesterday
- Comparison window: 30 days immediately before reporting window
- Always calculate dynamically at runtime, never hardcode

#### Account Mapping Reference
```
RoadGuard Interlock
- Google Ads ID: 963-262-0331
- Asana Project: 1211066345948595
- Assignee: nate.spickard@singlegrain.com (1211694676219425)
- Follower: sonia.nunez@singlegrain.com (1210638320854291)
```

### MCP Tools Available
- `googleads_campaign_performance` - Campaign metrics
- `googleads_keyword_performance` - Keyword-level data
- `googleads_search_terms` - Search term report
- `googleads_account_performance` - Daily account metrics
- `asana_create_task` - Create tasks (no subtask support)
- `asana_list_users` - Get user GIDs for assignee/followers
- `openai_chat` - Use for content formatting/refinement
- `anthropic_chat` - Use for content formatting/refinement

### Task Formatting Best Practices
- Use simple bullet points over complex tables
- Use clear section headers with line breaks
- Keep descriptions concise but actionable
- Include "why this matters" context for each finding
- End with clear next steps

### Known Issues
1. Keyword performance data can be very large - use jq to filter
2. Campaign status codes: 2 = Enabled, 3 = Paused
3. Cost is returned in micros (divide by 1,000,000 for dollars)

### AI-Assisted Report Formatting
- Use `anthropic_chat` or `openai_chat` to format raw audit data into professional reports
- Provide the AI with:
  - Raw data (spend, conversions, CPC, CTR)
  - Identified issues with specific numbers
  - Clear formatting requirements
- The AI will structure findings into a clean, readable format suitable for Asana

### Report Structure Template
```
# Google Ads Weekly Audit Report
**[Account Name] | [Date Range]**

## Executive Summary
[2-3 sentences summarizing key issues and overall performance]

## Key Metrics
• Total Spend: $X
• Total Conversions: X
• Average CPC: $X
• Average CTR: X%

## Priority Findings

### HIGH PRIORITY
• [Critical issue with dollar impact]

### MEDIUM PRIORITY
• [Important issue requiring attention]

### LOW PRIORITY
• [Minor issue for consideration]

## Action Items
• [Specific action with context and impact]

## Recommended Next Steps
• Week 1: [Immediate actions]
• Week 2: [Follow-up actions]
```
