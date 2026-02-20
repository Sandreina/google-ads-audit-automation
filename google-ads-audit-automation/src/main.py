#!/usr/bin/env python3
"""
Google Ads Weekly Audit Automation
Main orchestration script that runs the full audit workflow
"""

import sys
import yaml
import json
import logging
from pathlib import Path
from datetime import datetime
from google_ads_client import GoogleAdsClient
from audit_engine import AuditEngine
from asana_client import AsanaClient


# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'../logs/audit_{datetime.now().strftime("%Y%m%d")}.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


def load_config(config_path: str) -> dict:
    """Load account configuration from YAML"""
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def run_audit_for_account(account_config: dict, google_ads_client: GoogleAdsClient, audit_engine: AuditEngine) -> dict:
    """
    Run audit for a single account

    Args:
        account_config: Account configuration dict
        google_ads_client: Google Ads API client
        audit_engine: Audit logic engine

    Returns:
        Audit findings dict
    """
    logger.info(f"Running audit for {account_config['name']} ({account_config['google_ads_id']})")

    # Step 1: Fetch Google Ads data
    try:
        account_data = google_ads_client.fetch_account_data(account_config['google_ads_id'])
        logger.info(f"  ✓ Data fetched successfully")
    except Exception as e:
        logger.error(f"  ✗ Failed to fetch data: {str(e)}")
        raise

    # Step 2: Run audit checks
    try:
        findings = audit_engine.run_audit(account_data)
        logger.info(f"  ✓ Audit completed - Health: {findings['health']}")
        logger.info(f"    - High priority issues: {len(findings['high_priority'])}")
        logger.info(f"    - Medium priority issues: {len(findings['medium_priority'])}")
        logger.info(f"    - Low priority issues: {len(findings['low_priority'])}")
        logger.info(f"    - Opportunities: {len(findings['opportunities'])}")
    except Exception as e:
        logger.error(f"  ✗ Audit failed: {str(e)}")
        raise

    return findings


def main():
    """Main execution flow"""
    logger.info("=" * 80)
    logger.info("Google Ads Weekly Audit - Starting")
    logger.info("=" * 80)

    # Load configuration
    config_path = Path(__file__).parent.parent / "config" / "accounts.yaml"
    config = load_config(config_path)

    logger.info(f"Loaded configuration for {len(config['accounts'])} accounts")

    # Initialize clients
    google_ads_client = GoogleAdsClient()
    audit_engine = AuditEngine()

    # Check if Asana token is configured
    asana_token = config['asana']['api_token']
    if asana_token == "REPLACE_WITH_YOUR_ASANA_API_TOKEN":
        logger.warning("⚠️  Asana API token not configured - tasks will not be created")
        logger.warning("   Update config/accounts.yaml with your Asana API token")
        asana_client = None
    else:
        asana_client = AsanaClient(asana_token, config['asana']['account_id'])
        logger.info("✓ Asana client initialized")

    # Track results
    successful_audits = 0
    failed_audits = 0
    audit_results = []

    # Process each account
    for account_config in config['accounts']:
        try:
            # Run audit
            findings = run_audit_for_account(account_config, google_ads_client, audit_engine)

            # Save findings to file (for debugging/backup)
            output_file = Path(__file__).parent.parent / "logs" / f"{account_config['name'].replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.json"
            with open(output_file, 'w') as f:
                json.dump(findings, f, indent=2)
            logger.info(f"  ✓ Findings saved to {output_file.name}")

            # Create Asana task if client is configured
            if asana_client:
                try:
                    task_gid = asana_client.create_audit_task(account_config, findings)
                    logger.info(f"  ✓ Asana task created: https://app.asana.com/0/{account_config['asana_project_id']}/{task_gid}")
                except Exception as e:
                    logger.error(f"  ✗ Failed to create Asana task: {str(e)}")
                    # Don't fail the whole audit if Asana creation fails
            else:
                logger.info(f"  ⊗ Skipping Asana task creation (no API token)")

            audit_results.append({
                "account": account_config['name'],
                "status": "success",
                "health": findings['health'],
                "issues": {
                    "high": len(findings['high_priority']),
                    "medium": len(findings['medium_priority']),
                    "low": len(findings['low_priority'])
                }
            })
            successful_audits += 1

        except Exception as e:
            logger.error(f"✗ Failed to process {account_config['name']}: {str(e)}")
            audit_results.append({
                "account": account_config['name'],
                "status": "failed",
                "error": str(e)
            })
            failed_audits += 1

        logger.info("")  # Blank line between accounts

    # Final summary
    logger.info("=" * 80)
    logger.info("Audit Complete - Summary")
    logger.info("=" * 80)
    logger.info(f"Total accounts: {len(config['accounts'])}")
    logger.info(f"Successful: {successful_audits}")
    logger.info(f"Failed: {failed_audits}")
    logger.info("")
    logger.info("Results by account:")
    for result in audit_results:
        if result['status'] == 'success':
            logger.info(f"  ✓ {result['account']}: {result['health']} ({result['issues']['high']}H / {result['issues']['medium']}M / {result['issues']['low']}L)")
        else:
            logger.info(f"  ✗ {result['account']}: {result['error']}")

    logger.info("=" * 80)

    # Exit with appropriate code
    sys.exit(0 if failed_audits == 0 else 1)


if __name__ == "__main__":
    main()
