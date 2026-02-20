"""
Utility to add followers to Asana tasks.
The MCP gateway doesn't support followers, so we call Asana API directly.
"""
import os
import requests
from typing import List, Optional

ASANA_BASE_URL = "https://app.asana.com/api/1.0"

def get_asana_token() -> str:
    """Get Asana access token from environment variable."""
    token = os.environ.get("ASANA_ACCESS_TOKEN")
    if not token:
        raise ValueError("ASANA_ACCESS_TOKEN environment variable not set")
    return token

def add_followers_to_task(task_gid: str, follower_gids: List[str], token: Optional[str] = None) -> dict:
    """
    Add followers to an Asana task by their GIDs.

    Args:
        task_gid: The GID of the task
        follower_gids: List of user GIDs to add as followers
        token: Asana access token (optional, will use env var if not provided)

    Returns:
        API response as dict
    """
    if token is None:
        token = get_asana_token()

    url = f"{ASANA_BASE_URL}/tasks/{task_gid}/addFollowers"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    payload = {
        "data": {
            "followers": follower_gids
        }
    }

    response = requests.post(url, json=payload, headers=headers)
    response.raise_for_status()
    return response.json()

def remove_followers_from_task(task_gid: str, follower_gids: List[str], token: Optional[str] = None) -> dict:
    """
    Remove followers from an Asana task by their GIDs.

    Args:
        task_gid: The GID of the task
        follower_gids: List of user GIDs to remove as followers
        token: Asana access token (optional, will use env var if not provided)

    Returns:
        API response as dict
    """
    if token is None:
        token = get_asana_token()

    url = f"{ASANA_BASE_URL}/tasks/{task_gid}/removeFollowers"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    payload = {
        "data": {
            "followers": follower_gids
        }
    }

    response = requests.post(url, json=payload, headers=headers)
    response.raise_for_status()
    return response.json()

# User GID mapping for SingleGrain workspace
USER_GIDS = {
    "sonia.nunez@singlegrain.com": "1210638320854291",
    "nate.spickard@singlegrain.com": "1211694676219425",
    "mary.ghazaryan@singlegrain.com": "1211719759012889",
    "kriste.paulauskaite@singlegrain.com": "1212569884181725",
    "stephano.santos@singlegrain.com": "1208197523915809",
    "james.parr@singlegrain.com": "1211163012349182",
    "edward.hennessy@singlegrain.com": "1211772886736993",
    "melissa.meyers@singlegrain.com": "1211523331650383",
    "courtney.moore@singlegrain.com": "1211648304601227",
}

def add_followers_by_email(task_gid: str, emails: List[str], token: Optional[str] = None) -> dict:
    """
    Add followers to an Asana task by their email addresses.

    Args:
        task_gid: The GID of the task
        emails: List of email addresses to add as followers
        token: Asana access token (optional, will use env var if not provided)

    Returns:
        API response as dict
    """
    gids = []
    for email in emails:
        if email in USER_GIDS:
            gids.append(USER_GIDS[email])
        else:
            print(f"Warning: Unknown email {email}, skipping")

    if not gids:
        raise ValueError("No valid user GIDs found for the provided emails")

    return add_followers_to_task(task_gid, gids, token)

def remove_followers_by_email(task_gid: str, emails: List[str], token: Optional[str] = None) -> dict:
    """
    Remove followers from an Asana task by their email addresses.

    Args:
        task_gid: The GID of the task
        emails: List of email addresses to remove as followers
        token: Asana access token (optional, will use env var if not provided)

    Returns:
        API response as dict
    """
    gids = []
    for email in emails:
        if email in USER_GIDS:
            gids.append(USER_GIDS[email])
        else:
            print(f"Warning: Unknown email {email}, skipping")

    if not gids:
        raise ValueError("No valid user GIDs found for the provided emails")

    return remove_followers_from_task(task_gid, gids, token)


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 3:
        print("Usage: python asana_followers.py <task_gid> <email1> [email2] ...")
        sys.exit(1)

    task_gid = sys.argv[1]
    emails = sys.argv[2:]

    try:
        result = add_followers_by_email(task_gid, emails)
        print(f"Successfully added followers to task {task_gid}")
        print(result)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
