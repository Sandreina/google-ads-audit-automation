"""
Asana Task Creator
Creates main tasks and subtasks with proper assignments and due dates
"""

import requests
from datetime import datetime, timedelta
from typing import Dict, List, Any


class AsanaClient:
    """Client to create Asana tasks"""

    def __init__(self, api_token: str, account_id: str):
        """
        Initialize Asana client

        Args:
            api_token: Personal Access Token for Asana API
            account_id: Asana account/workspace ID
        """
        self.api_token = api_token
        self.account_id = account_id
        self.base_url = "https://app.asana.com/api/1.0"
        self.headers = {
            "Authorization": f"Bearer {api_token}",
            "Content-Type": "application/json"
        }

    def create_audit_task(self, account_config: Dict, audit_findings: Dict) -> str:
        """
        Create main audit task with subtasks

        Args:
            account_config: Account configuration (owner, collaborators, project)
            audit_findings: Complete audit results

        Returns:
            Task GID of created main task
        """
        # Determine priority and due date
        priority, due_date = self._calculate_priority_and_due_date(audit_findings)

        # Create main task
        main_task_data = {
            "data": {
                "projects": [account_config["asana_project_id"]],
                "name": f"Weekly Audit - {account_config['name']} - {datetime.now().strftime('%Y-%m-%d')}",
                "notes": self._generate_executive_summary(audit_findings),
                "due_on": due_date,
                "assignee": self._get_user_gid_by_email(account_config["owner"])
            }
        }

        response = requests.post(
            f"{self.base_url}/tasks",
            headers=self.headers,
            json=main_task_data
        )

        if response.status_code != 201:
            raise Exception(f"Failed to create main task: {response.text}")

        main_task_gid = response.json()["data"]["gid"]

        # Add followers
        self._add_followers(main_task_gid, account_config.get("collaborators", []))

        # Create subtasks for each issue category
        self._create_subtasks(main_task_gid, audit_findings)

        return main_task_gid

    def _calculate_priority_and_due_date(self, findings: Dict) -> tuple:
        """Calculate priority level and due date"""
        high_count = len(findings.get("high_priority", []))
        medium_count = len(findings.get("medium_priority", []))

        if high_count > 0:
            priority = "high"
            due_date = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        elif medium_count > 0:
            priority = "medium"
            due_date = (datetime.now() + timedelta(days=2)).strftime("%Y-%m-%d")
        else:
            priority = "low"
            due_date = (datetime.now() + timedelta(days=3)).strftime("%Y-%m-%d")

        return priority, due_date

    def _generate_executive_summary(self, findings: Dict) -> str:
        """Generate executive summary for main task"""
        metrics = findings.get("account_metrics", {})
        high_count = len(findings.get("high_priority", []))
        medium_count = len(findings.get("medium_priority", []))
        low_count = len(findings.get("low_priority", []))

        # Calculate wasted spend
        wasted_spend = sum(
            issue.get("spend", 0)
            for issue in findings.get("high_priority", [])
            if issue.get("type") in ["wasted_spend", "zero_conversion_keywords"]
        )

        # Get top issue
        top_issue = ""
        if high_count > 0:
            first_high = findings["high_priority"][0]
            top_issue = f"{first_high.get('type', 'Unknown').replace('_', ' ').title()}: {first_high.get('recommendation', 'Review immediately')}"

        # Get top opportunity
        top_opportunity = ""
        opportunities = findings.get("opportunities", [])
        if opportunities:
            top_opp = opportunities[0]
            top_opportunity = top_opp.get("opportunity", "Scale winning keywords")

        summary = f"""## Executive Summary

**Account Health:** {findings.get('health', '⚠️ Needs Attention')}

**Period:** {findings['period']['start']} - {findings['period']['end']} (Last 30 days)

**Key Metrics:**
- Total Spend: ${metrics.get('total_spend', 0):,.2f}
- Conversions: {metrics.get('total_conversions', 0):.0f}
- Average CPA: ${metrics.get('avg_cpa', 0):.2f}
- Average CPC: ${metrics.get('avg_cpc', 0):.2f}

**Issues Found:**
- 🔴 High Priority: {high_count} issues
- 🟡 Medium Priority: {medium_count} issues
- 🟢 Low Priority: {low_count} issues

**Estimated Wasted Spend:** ${wasted_spend:,.2f}

**Top Issue:** {top_issue if top_issue else 'None'}

**Top Opportunity:** {top_opportunity if top_opportunity else 'None'}

---

See subtasks below for detailed findings and recommended actions.
"""

        return summary

    def _create_subtasks(self, parent_task_gid: str, findings: Dict):
        """Create subtasks for each issue category"""
        # Group issues by type
        all_issues = (
            findings.get("high_priority", []) +
            findings.get("medium_priority", []) +
            findings.get("low_priority", [])
        )

        issues_by_type = {}
        for issue in all_issues:
            issue_type = issue.get("type", "unknown")
            if issue_type not in issues_by_type:
                issues_by_type[issue_type] = []
            issues_by_type[issue_type].append(issue)

        # Create subtask for each type
        for issue_type, issues in issues_by_type.items():
            self._create_issue_subtask(parent_task_gid, issue_type, issues)

        # Create opportunities subtask if any
        opportunities = findings.get("opportunities", [])
        if opportunities:
            self._create_opportunities_subtask(parent_task_gid, opportunities)

        # Create strategic observations subtask if any
        observations = findings.get("strategic_observations", [])
        if observations:
            self._create_observations_subtask(parent_task_gid, observations)

    def _create_issue_subtask(self, parent_gid: str, issue_type: str, issues: List[Dict]):
        """Create subtask for specific issue type"""
        issue_title = issue_type.replace("_", " ").title()
        issue_count = len(issues)

        # Determine priority
        priority_map = {
            "zero_conversion_keywords": "High",
            "high_cpa_campaigns": "High",
            "wasted_spend": "High",
            "budget_capped_campaigns": "High",
            "bidding_issues": "High",
            "cpc_anomaly": "High",
            "conversion_drops": "High",
            "high_cpc_keywords": "Medium",
            "irrelevant_search_terms": "Medium",
            "low_ctr": "Medium",
            "ad_copy_issues": "Medium",
            "targeting_issues": "Medium",
            "budget_issues": "Medium",
            "low_quality_score": "Low",
            "missing_negative_keywords": "Low"
        }

        priority = priority_map.get(issue_type, "Medium")

        # Calculate potential impact
        total_spend = sum(issue.get("spend", 0) for issue in issues)

        # Format findings table
        findings_table = self._format_findings_table(issue_type, issues)

        # Generate recommendations
        recommendations = self._generate_recommendations(issue_type, issues)

        # Context/insight
        context = self._generate_context(issue_type)

        description = f"""## {issue_title}

**Priority:** {priority}
**Potential Impact:** ${total_spend:,.2f}

### Findings

{findings_table}

### Recommended Actions

{recommendations}

### Context

{context}
"""

        subtask_data = {
            "data": {
                "parent": parent_gid,
                "name": f"{issue_title} ({issue_count} found)",
                "notes": description
            }
        }

        response = requests.post(
            f"{self.base_url}/tasks",
            headers=self.headers,
            json=subtask_data
        )

        if response.status_code != 201:
            print(f"Warning: Failed to create subtask for {issue_type}: {response.text}")

    def _format_findings_table(self, issue_type: str, issues: List[Dict]) -> str:
        """Format issues as markdown table"""
        if not issues:
            return "No items found."

        # Different formats based on issue type
        if issue_type in ["zero_conversion_keywords", "high_cpc_keywords"]:
            table = "| Keyword | Campaign | Spend | Clicks | CPC |\n"
            table += "|---------|----------|-------|--------|-----|\n"
            for issue in issues[:10]:  # Limit to top 10
                table += f"| {issue.get('item', 'N/A')} | {issue.get('campaign', 'N/A')} | ${issue.get('spend', 0):.2f} | {issue.get('clicks', 0)} | ${issue.get('cpc', 0):.2f} |\n"

        elif issue_type == "high_cpa_campaigns":
            table = "| Campaign | CPA | Account Avg | Spend | Conversions |\n"
            table += "|----------|-----|-------------|-------|-------------|\n"
            for issue in issues[:10]:
                table += f"| {issue.get('item', 'N/A')} | ${issue.get('cpa', 0):.2f} | ${issue.get('account_avg_cpa', 0):.2f} | ${issue.get('spend', 0):.2f} | {issue.get('conversions', 0):.1f} |\n"

        elif issue_type == "irrelevant_search_terms":
            table = "| Search Term | Campaign | Spend | Clicks | CTR | Conversions |\n"
            table += "|-------------|----------|-------|--------|-----|-------------|\n"
            for issue in issues[:10]:
                table += f"| {issue.get('item', 'N/A')} | {issue.get('campaign', 'N/A')} | ${issue.get('spend', 0):.2f} | {issue.get('clicks', 0)} | {issue.get('ctr', 0)*100:.2f}% | {issue.get('conversions', 0)} |\n"

        else:
            # Generic format
            table = "| Item | Details |\n"
            table += "|------|----------|\n"
            for issue in issues[:10]:
                table += f"| {issue.get('item', 'N/A')} | {issue.get('recommendation', 'Review required')} |\n"

        if len(issues) > 10:
            table += f"\n*Showing top 10 of {len(issues)} total issues*"

        return table

    def _generate_recommendations(self, issue_type: str, issues: List[Dict]) -> str:
        """Generate specific recommendations"""
        recommendations = []

        # Get first 3-5 most impactful issues
        sorted_issues = sorted(issues, key=lambda x: x.get("spend", 0), reverse=True)[:5]

        for i, issue in enumerate(sorted_issues, 1):
            rec = issue.get("recommendation", "Review this item")
            recommendations.append(f"{i}. {rec}")

        return "\n".join(recommendations)

    def _generate_context(self, issue_type: str) -> str:
        """Provide senior PPC manager context"""
        context_map = {
            "zero_conversion_keywords": "Keywords spending without converting indicate poor targeting, low intent, or landing page issues. Review search terms to identify if queries are relevant. Consider testing different match types or landing pages before permanent removal.",

            "high_cpa_campaigns": "High CPA campaigns drain budget efficiency. Before pausing, check if these campaigns serve a strategic purpose (brand awareness, new market testing). Consider bid adjustments, audience refinements, or creative testing.",

            "high_cpc_keywords": "High CPC keywords may still be valuable if they convert well. Evaluate based on CPA and ROAS, not just CPC. Consider improving Quality Score through better ad relevance and landing page experience.",

            "irrelevant_search_terms": "Search terms reveal how Google interprets your keywords. Regular negative keyword additions prevent wasted spend and improve campaign focus. Look for patterns to identify broader themes to exclude.",

            "wasted_spend": "Wasted spend directly impacts ROI. These are quick wins for budget optimization. Pause immediately and redirect budget to better performers.",

            "low_ctr": "Low CTR signals poor ad-to-search relevance. This hurts Quality Score and increases costs. Test new ad copy, ensure keyword-ad-landing page alignment, or consider pausing if consistently underperforming.",

            "cpc_anomaly": "Sudden CPC spikes may indicate increased competition, auction dynamics changes, or Quality Score drops. Monitor for sustained increases and investigate causes before making major bid changes.",

            "targeting_issues": "Low impression volume limits campaign potential. Review if targeting is too narrow, bids too low, or budget insufficient. Consider expanding match types or audience targeting.",

            "missing_negative_keywords": "These search terms have proven to not convert. Adding them as negatives improves campaign efficiency and Quality Score by reducing irrelevant traffic."
        }

        return context_map.get(issue_type, "Review these items and take appropriate action based on account goals and strategy.")

    def _create_opportunities_subtask(self, parent_gid: str, opportunities: List[Dict]):
        """Create subtask for opportunities"""
        description = "## Growth Opportunities\n\n"
        description += "The following items are performing significantly better than account average and should be considered for scaling:\n\n"

        for opp in opportunities:
            description += f"- **{opp.get('item', 'Unknown')}** ({opp.get('campaign', 'Unknown')}): {opp.get('opportunity', 'Scale opportunity')}\n"

        subtask_data = {
            "data": {
                "parent": parent_gid,
                "name": f"Growth Opportunities ({len(opportunities)} found)",
                "notes": description
            }
        }

        requests.post(
            f"{self.base_url}/tasks",
            headers=self.headers,
            json=subtask_data
        )

    def _create_observations_subtask(self, parent_gid: str, observations: List[str]):
        """Create subtask for strategic observations"""
        description = "## Strategic Observations\n\n"
        description += "High-level insights about account structure and strategy:\n\n"

        for obs in observations:
            description += f"- {obs}\n"

        subtask_data = {
            "data": {
                "parent": parent_gid,
                "name": "Strategic Observations",
                "notes": description
            }
        }

        requests.post(
            f"{self.base_url}/tasks",
            headers=self.headers,
            json=subtask_data
        )

    def _get_user_gid_by_email(self, email: str) -> str:
        """Get Asana user GID by email"""
        # In production, would query Asana API to find user by email
        # For now, returning email as placeholder
        # The actual implementation would look like:
        # response = requests.get(f"{self.base_url}/users?workspace={self.account_id}", headers=self.headers)
        # Find user with matching email and return their gid
        return email

    def _add_followers(self, task_gid: str, followers: List[str]):
        """Add followers to a task"""
        for follower_email in followers:
            follower_gid = self._get_user_gid_by_email(follower_email)
            data = {"data": {"followers": [follower_gid]}}

            requests.post(
                f"{self.base_url}/tasks/{task_gid}/addFollowers",
                headers=self.headers,
                json=data
            )
