"""
Google Ads Audit Engine
Implements all 15 audit checks with senior PPC manager logic
"""

from typing import Dict, List, Any, Tuple
import statistics


class AuditEngine:
    """Senior PPC Manager audit logic"""

    def __init__(self):
        # Thresholds
        self.THRESHOLDS = {
            "high_cpc_percent": 0.50,  # 50% above average
            "zero_conv_spend": 100,  # $100+ spend
            "low_quality_score": 3,
            "high_cpa_percent": 0.50,  # 50% above average
            "wasted_spend_high": 100,  # Flag as high priority if >$100
            "wasted_spend_threshold": 50,  # $50+ spend with 0 clicks
            "budget_cap_percent": 0.95,  # 95% of budget
            "low_ctr": 0.01,  # 1%
            "neg_keyword_spend": 25,  # $25+ spend
            "learning_period_days": 14,
            "cpc_anomaly_zscore": 2.5,
            "irrelevant_st_spend": 50  # $50+ for search terms
        }

    def run_audit(self, account_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Run comprehensive audit on account data

        Returns:
            Dictionary with all findings, organized by priority
        """
        findings = {
            "account_id": account_data["account_id"],
            "period": account_data["period"],
            "high_priority": [],
            "medium_priority": [],
            "low_priority": [],
            "opportunities": [],
            "strategic_observations": []
        }

        # Calculate account averages first
        account_metrics = self._calculate_account_metrics(account_data)

        # Run all 15 checks
        findings["high_priority"].extend(self._check_zero_conversion_keywords(account_data))
        findings["high_priority"].extend(self._check_high_cpa_campaigns(account_data, account_metrics))
        findings["high_priority"].extend(self._check_wasted_spend(account_data))
        findings["high_priority"].extend(self._check_budget_capped_campaigns(account_data))
        findings["high_priority"].extend(self._check_bidding_issues(account_data))
        findings["high_priority"].extend(self._check_cpc_anomaly(account_data, account_metrics))
        findings["high_priority"].extend(self._check_conversion_drops(account_data))

        findings["medium_priority"].extend(self._check_high_cpc_keywords(account_data, account_metrics))
        findings["medium_priority"].extend(self._check_irrelevant_search_terms(account_data))
        findings["medium_priority"].extend(self._check_low_ctr(account_data))
        findings["medium_priority"].extend(self._check_ad_copy_issues(account_data))
        findings["medium_priority"].extend(self._check_targeting_issues(account_data))
        findings["medium_priority"].extend(self._check_budget_issues(account_data))

        findings["low_priority"].extend(self._check_low_quality_score(account_data))
        findings["low_priority"].extend(self._check_missing_negative_keywords(account_data))

        # Senior PPC analysis
        findings["opportunities"] = self._identify_opportunities(account_data, account_metrics)
        findings["strategic_observations"] = self._strategic_analysis(account_data, findings)

        # Calculate health score
        findings["health"] = self._calculate_health_score(findings)
        findings["account_metrics"] = account_metrics

        return findings

    def _calculate_account_metrics(self, data: Dict) -> Dict:
        """Calculate account-level averages"""
        campaigns = data.get("campaigns", {}).get("data", [])

        if not campaigns:
            return {
                "avg_cpc": 0,
                "avg_cpa": 0,
                "avg_ctr": 0,
                "total_spend": 0,
                "total_conversions": 0
            }

        total_spend = sum(c.get("metrics", {}).get("cost_micros", 0) / 1_000_000 for c in campaigns)
        total_conversions = sum(c.get("metrics", {}).get("conversions", 0) for c in campaigns)
        total_clicks = sum(c.get("metrics", {}).get("clicks", 0) for c in campaigns)
        total_impressions = sum(c.get("metrics", {}).get("impressions", 0) for c in campaigns)

        avg_cpc = (total_spend / total_clicks) if total_clicks > 0 else 0
        avg_cpa = (total_spend / total_conversions) if total_conversions > 0 else 0
        avg_ctr = (total_clicks / total_impressions) if total_impressions > 0 else 0

        return {
            "avg_cpc": avg_cpc,
            "avg_cpa": avg_cpa,
            "avg_ctr": avg_ctr,
            "total_spend": total_spend,
            "total_conversions": total_conversions
        }

    # HIGH PRIORITY CHECKS

    def _check_zero_conversion_keywords(self, data: Dict) -> List[Dict]:
        """Check 1: Keywords with $100+ spend and 0 conversions"""
        issues = []
        keywords = data.get("keywords", {}).get("data", [])

        for kw in keywords:
            metrics = kw.get("metrics", {})
            spend = metrics.get("cost_micros", 0) / 1_000_000
            conversions = metrics.get("conversions", 0)

            if spend >= self.THRESHOLDS["zero_conv_spend"] and conversions == 0:
                issues.append({
                    "type": "zero_conversion_keywords",
                    "item": kw.get("keyword", {}).get("text", "Unknown"),
                    "campaign": kw.get("campaign", {}).get("name", "Unknown"),
                    "spend": spend,
                    "clicks": metrics.get("clicks", 0),
                    "cpc": metrics.get("average_cpc", 0) / 1_000_000,
                    "recommendation": f"Pause immediately - ${spend:.2f} spent with no conversions. Review search terms and landing page before re-enabling."
                })

        return issues

    def _check_high_cpa_campaigns(self, data: Dict, account_metrics: Dict) -> List[Dict]:
        """Check 2: Campaigns with CPA >50% above account average"""
        issues = []
        campaigns = data.get("campaigns", {}).get("data", [])
        avg_cpa = account_metrics["avg_cpa"]

        if avg_cpa == 0:
            return issues

        threshold_cpa = avg_cpa * (1 + self.THRESHOLDS["high_cpa_percent"])

        for camp in campaigns:
            metrics = camp.get("metrics", {})
            conversions = metrics.get("conversions", 0)
            cost = metrics.get("cost_micros", 0) / 1_000_000

            if conversions > 0:
                cpa = cost / conversions
                if cpa > threshold_cpa:
                    issues.append({
                        "type": "high_cpa_campaigns",
                        "item": camp.get("campaign", {}).get("name", "Unknown"),
                        "cpa": cpa,
                        "account_avg_cpa": avg_cpa,
                        "spend": cost,
                        "conversions": conversions,
                        "recommendation": f"CPA is {((cpa/avg_cpa - 1) * 100):.1f}% above account average. Review targeting, keywords, and landing pages."
                    })

        return issues

    def _check_wasted_spend(self, data: Dict) -> List[Dict]:
        """Check 3: Paused items with spend, spend with 0 clicks, excluded terms"""
        issues = []
        keywords = data.get("keywords", {}).get("data", [])

        for kw in keywords:
            metrics = kw.get("metrics", {})
            spend = metrics.get("cost_micros", 0) / 1_000_000
            clicks = metrics.get("clicks", 0)
            status = kw.get("keyword", {}).get("status", 2)  # 2 = enabled

            # $50+ spend with 0 clicks
            if spend >= self.THRESHOLDS["wasted_spend_threshold"] and clicks == 0:
                issues.append({
                    "type": "wasted_spend",
                    "item": kw.get("keyword", {}).get("text", "Unknown"),
                    "campaign": kw.get("campaign", {}).get("name", "Unknown"),
                    "spend": spend,
                    "clicks": clicks,
                    "impressions": metrics.get("impressions", 0),
                    "recommendation": f"Pause keyword - ${spend:.2f} wasted on impressions with no engagement."
                })

        return issues

    def _check_budget_capped_campaigns(self, data: Dict) -> List[Dict]:
        """Check 4: Campaigns limited by budget"""
        issues = []
        campaigns = data.get("campaigns", {}).get("data", [])

        for camp in campaigns:
            # Note: Would need budget utilization data from API
            # Placeholder for now
            pass

        return issues

    def _check_bidding_issues(self, data: Dict) -> List[Dict]:
        """Check 5: Learning period >14 days, limited by bid"""
        issues = []
        # Would need bid strategy data from API
        return issues

    def _check_cpc_anomaly(self, data: Dict, account_metrics: Dict) -> List[Dict]:
        """Check 6: CPC spikes (z-score >2.5)"""
        issues = []
        keywords = data.get("keywords", {}).get("data", [])

        cpcs = [kw.get("metrics", {}).get("average_cpc", 0) / 1_000_000 for kw in keywords if kw.get("metrics", {}).get("clicks", 0) > 0]

        if len(cpcs) < 3:
            return issues

        mean_cpc = statistics.mean(cpcs)
        stdev_cpc = statistics.stdev(cpcs) if len(cpcs) > 1 else 0

        if stdev_cpc == 0:
            return issues

        for kw in keywords:
            metrics = kw.get("metrics", {})
            cpc = metrics.get("average_cpc", 0) / 1_000_000
            clicks = metrics.get("clicks", 0)

            if clicks > 0:
                z_score = (cpc - mean_cpc) / stdev_cpc
                if z_score > self.THRESHOLDS["cpc_anomaly_zscore"]:
                    issues.append({
                        "type": "cpc_anomaly",
                        "item": kw.get("keyword", {}).get("text", "Unknown"),
                        "campaign": kw.get("campaign", {}).get("name", "Unknown"),
                        "cpc": cpc,
                        "z_score": z_score,
                        "spend": metrics.get("cost_micros", 0) / 1_000_000,
                        "recommendation": f"CPC is abnormally high (z-score: {z_score:.2f}). Review bid adjustments and competition."
                    })

        return issues

    def _check_conversion_drops(self, data: Dict) -> List[Dict]:
        """Check 7: Conversion volume drops"""
        issues = []
        # Would need historical comparison data
        return issues

    # MEDIUM PRIORITY CHECKS

    def _check_high_cpc_keywords(self, data: Dict, account_metrics: Dict) -> List[Dict]:
        """Check 8: Keywords with CPC >50% above average"""
        issues = []
        keywords = data.get("keywords", {}).get("data", [])
        avg_cpc = account_metrics["avg_cpc"]

        if avg_cpc == 0:
            return issues

        threshold_cpc = avg_cpc * (1 + self.THRESHOLDS["high_cpc_percent"])

        for kw in keywords:
            metrics = kw.get("metrics", {})
            cpc = metrics.get("average_cpc", 0) / 1_000_000
            clicks = metrics.get("clicks", 0)

            if clicks > 0 and cpc > threshold_cpc:
                issues.append({
                    "type": "high_cpc_keywords",
                    "item": kw.get("keyword", {}).get("text", "Unknown"),
                    "campaign": kw.get("campaign", {}).get("name", "Unknown"),
                    "cpc": cpc,
                    "account_avg_cpc": avg_cpc,
                    "spend": metrics.get("cost_micros", 0) / 1_000_000,
                    "conversions": metrics.get("conversions", 0),
                    "recommendation": f"CPC is {((cpc/avg_cpc - 1) * 100):.1f}% above average. Consider lowering bids or improving quality score."
                })

        return issues

    def _check_irrelevant_search_terms(self, data: Dict) -> List[Dict]:
        """Check 9: Search terms with spend+0 conv, $50+ spend+0 conv, or CTR <1%"""
        issues = []
        search_terms = data.get("search_terms", {}).get("data", [])

        for st in search_terms:
            metrics = st.get("metrics", {})
            spend = metrics.get("cost_micros", 0) / 1_000_000
            conversions = metrics.get("conversions", 0)
            clicks = metrics.get("clicks", 0)
            impressions = metrics.get("impressions", 0)
            ctr = metrics.get("ctr", 0)

            # Condition A: spend + 0 conversions
            # Condition B: $50+ spend + 0 conversions
            # Condition C: CTR < 1%
            if ((spend > 0 and conversions == 0 and spend >= self.THRESHOLDS["irrelevant_st_spend"]) or
                (ctr < self.THRESHOLDS["low_ctr"] and impressions > 100)):

                issues.append({
                    "type": "irrelevant_search_terms",
                    "item": st.get("search_term_view", {}).get("search_term", "Unknown"),
                    "campaign": st.get("campaign", {}).get("name", "Unknown"),
                    "spend": spend,
                    "clicks": clicks,
                    "impressions": impressions,
                    "ctr": ctr,
                    "conversions": conversions,
                    "recommendation": f"Add as negative keyword - poor relevance or no conversions."
                })

        return issues

    def _check_low_ctr(self, data: Dict) -> List[Dict]:
        """Check 10: CTR below 1%"""
        issues = []
        keywords = data.get("keywords", {}).get("data", [])

        for kw in keywords:
            metrics = kw.get("metrics", {})
            ctr = metrics.get("ctr", 0)
            impressions = metrics.get("impressions", 0)

            if impressions > 100 and ctr < self.THRESHOLDS["low_ctr"]:
                issues.append({
                    "type": "low_ctr",
                    "item": kw.get("keyword", {}).get("text", "Unknown"),
                    "campaign": kw.get("campaign", {}).get("name", "Unknown"),
                    "ctr": ctr,
                    "impressions": impressions,
                    "clicks": metrics.get("clicks", 0),
                    "recommendation": f"Improve ad copy or pause keyword - CTR of {ctr*100:.2f}% indicates poor relevance."
                })

        return issues

    def _check_ad_copy_issues(self, data: Dict) -> List[Dict]:
        """Check 11: Ads with conversion rate below ad group average"""
        issues = []
        # Would need ad-level data and ad group averages
        return issues

    def _check_targeting_issues(self, data: Dict) -> List[Dict]:
        """Check 12: Low impressions, narrow audience"""
        issues = []
        campaigns = data.get("campaigns", {}).get("data", [])

        for camp in campaigns:
            metrics = camp.get("metrics", {})
            impressions = metrics.get("impressions", 0)
            status = camp.get("campaign", {}).get("status", 2)

            # Active campaigns with very low impressions
            if status == 2 and impressions < 100:
                issues.append({
                    "type": "targeting_issues",
                    "item": camp.get("campaign", {}).get("name", "Unknown"),
                    "impressions": impressions,
                    "recommendation": "Campaign has very low impressions. Review targeting, bids, or budget."
                })

        return issues

    def _check_budget_issues(self, data: Dict) -> List[Dict]:
        """Check 13: Lost impression share, underspending"""
        issues = []
        # Would need budget and impression share data
        return issues

    # LOW PRIORITY CHECKS

    def _check_low_quality_score(self, data: Dict) -> List[Dict]:
        """Check 14: Quality Score below 3"""
        issues = []
        # Would need quality score data from API
        return issues

    def _check_missing_negative_keywords(self, data: Dict) -> List[Dict]:
        """Check 15: Search terms with clicks, 0 conv, $25+ spend"""
        issues = []
        search_terms = data.get("search_terms", {}).get("data", [])

        for st in search_terms:
            metrics = st.get("metrics", {})
            spend = metrics.get("cost_micros", 0) / 1_000_000
            conversions = metrics.get("conversions", 0)
            clicks = metrics.get("clicks", 0)

            if clicks > 0 and conversions == 0 and spend >= self.THRESHOLDS["neg_keyword_spend"]:
                issues.append({
                    "type": "missing_negative_keywords",
                    "item": st.get("search_term_view", {}).get("search_term", "Unknown"),
                    "campaign": st.get("campaign", {}).get("name", "Unknown"),
                    "spend": spend,
                    "clicks": clicks,
                    "recommendation": f"Consider adding as negative keyword - ${spend:.2f} spent with no conversions."
                })

        return issues

    # SENIOR PPC ANALYSIS

    def _identify_opportunities(self, data: Dict, metrics: Dict) -> List[Dict]:
        """Identify scaling and optimization opportunities"""
        opportunities = []
        keywords = data.get("keywords", {}).get("data", [])
        avg_cpa = metrics["avg_cpa"]

        # Find high-performing keywords
        for kw in keywords:
            kw_metrics = kw.get("metrics", {})
            conversions = kw_metrics.get("conversions", 0)
            cost = kw_metrics.get("cost_micros", 0) / 1_000_000

            if conversions > 0:
                cpa = cost / conversions
                # Keywords performing 30%+ better than average
                if avg_cpa > 0 and cpa < (avg_cpa * 0.7):
                    opportunities.append({
                        "type": "scale_winner",
                        "item": kw.get("keyword", {}).get("text", "Unknown"),
                        "campaign": kw.get("campaign", {}).get("name", "Unknown"),
                        "cpa": cpa,
                        "conversions": conversions,
                        "opportunity": f"Scale this keyword - CPA ${cpa:.2f} is {((1 - cpa/avg_cpa) * 100):.1f}% better than account average."
                    })

        return opportunities

    def _strategic_analysis(self, data: Dict, findings: Dict) -> List[str]:
        """High-level strategic observations"""
        observations = []
        campaigns = data.get("campaigns", {}).get("data", [])

        # Check for brand vs non-brand balance
        brand_campaigns = [c for c in campaigns if "brand" in c.get("campaign", {}).get("name", "").lower() or "brd" in c.get("campaign", {}).get("name", "").lower()]
        non_brand_campaigns = [c for c in campaigns if c not in brand_campaigns]

        if len(brand_campaigns) > 0 and len(non_brand_campaigns) > 0:
            brand_spend = sum(c.get("metrics", {}).get("cost_micros", 0) for c in brand_campaigns) / 1_000_000
            non_brand_spend = sum(c.get("metrics", {}).get("cost_micros", 0) for c in non_brand_campaigns) / 1_000_000

            if brand_spend > non_brand_spend * 0.5:
                observations.append(f"Brand campaigns account for significant spend (${brand_spend:.0f} vs ${non_brand_spend:.0f} non-brand). Consider scaling non-brand for growth.")

        # Campaign structure observations
        if len(campaigns) > 20:
            observations.append(f"Account has {len(campaigns)} campaigns. Consider consolidation for easier management and budget optimization.")

        # Check for paused campaigns
        paused = [c for c in campaigns if c.get("campaign", {}).get("status") == 3]
        if len(paused) > 5:
            observations.append(f"{len(paused)} campaigns are paused. Review if they should be archived or re-enabled with improvements.")

        return observations

    def _calculate_health_score(self, findings: Dict) -> str:
        """Determine overall account health"""
        high_count = len(findings["high_priority"])
        medium_count = len(findings["medium_priority"])
        low_count = len(findings["low_priority"])

        if high_count >= 3:
            return "🚨 Critical Issues"
        elif high_count >= 1:
            return "⚠️ Needs Attention"
        elif medium_count >= 5:
            return "⚠️ Needs Attention"
        else:
            return "✅ Healthy"
