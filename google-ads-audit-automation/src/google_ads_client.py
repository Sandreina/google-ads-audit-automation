"""
Google Ads Data Collection Module
Fetches campaign, keyword, search terms, and ad performance data via MCP
"""

import json
import subprocess
from datetime import datetime, timedelta
from typing import Dict, List, Any


class GoogleAdsClient:
    """Client to fetch Google Ads data via MCP tools"""

    def __init__(self):
        self.start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
        self.end_date = datetime.now().strftime("%Y-%m-%d")

    def fetch_account_data(self, account_id: str) -> Dict[str, Any]:
        """
        Fetch all data for a single Google Ads account

        Args:
            account_id: Google Ads account ID (e.g., "342-892-0141")

        Returns:
            Dictionary with campaign, keyword, search terms, and account metrics
        """
        print(f"Fetching data for account {account_id}...")

        # Remove dashes from account ID for API calls
        clean_account_id = account_id.replace("-", "")

        data = {
            "account_id": account_id,
            "period": {
                "start": self.start_date,
                "end": self.end_date
            },
            "campaigns": self._fetch_campaign_performance(clean_account_id),
            "keywords": self._fetch_keyword_performance(clean_account_id),
            "search_terms": self._fetch_search_terms(clean_account_id),
            "account_metrics": self._fetch_account_performance(clean_account_id)
        }

        return data

    def _fetch_campaign_performance(self, customer_id: str) -> List[Dict]:
        """Fetch campaign performance data"""
        # Note: In production, this would call the MCP tool
        # For now, returning structure that will be filled by MCP calls
        return {
            "mcp_tool": "mcp__singlegrain-gateway__googleads_campaign_performance",
            "params": {
                "customerId": customer_id,
                "startDate": self.start_date,
                "endDate": self.end_date
            }
        }

    def _fetch_keyword_performance(self, customer_id: str) -> List[Dict]:
        """Fetch keyword performance data"""
        return {
            "mcp_tool": "mcp__singlegrain-gateway__googleads_keyword_performance",
            "params": {
                "customerId": customer_id,
                "startDate": self.start_date,
                "endDate": self.end_date,
                "limit": 1000
            }
        }

    def _fetch_search_terms(self, customer_id: str) -> List[Dict]:
        """Fetch search terms report"""
        return {
            "mcp_tool": "mcp__singlegrain-gateway__googleads_search_terms",
            "params": {
                "customerId": customer_id,
                "startDate": self.start_date,
                "endDate": self.end_date,
                "limit": 1000
            }
        }

    def _fetch_account_performance(self, customer_id: str) -> Dict:
        """Fetch account-level metrics"""
        return {
            "mcp_tool": "mcp__singlegrain-gateway__googleads_account_performance",
            "params": {
                "customerId": customer_id,
                "startDate": self.start_date,
                "endDate": self.end_date
            }
        }
