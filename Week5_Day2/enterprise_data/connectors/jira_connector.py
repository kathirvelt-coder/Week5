
import os
import requests
from dotenv import load_dotenv
from requests.auth import HTTPBasicAuth

load_dotenv()

JIRA_BASE_URL = os.getenv("JIRA_BASE_URL")
JIRA_EMAIL = os.getenv("JIRA_EMAIL")
JIRA_API_TOKEN = os.getenv("JIRA_API_TOKEN")


def get_jira_issues(limit=10):
    """Fetch up to 10 Jira issues using bounded JQL."""

    if not all([JIRA_BASE_URL, JIRA_EMAIL, JIRA_API_TOKEN]):
        raise ValueError("Jira credentials are missing from .env")

    if not isinstance(limit, int) or isinstance(limit, bool):
        raise TypeError("limit must be an integer")

    if not 1 <= limit <= 10:
        raise ValueError("limit must be between 1 and 10")

    url = f"{JIRA_BASE_URL.rstrip('/')}/rest/api/3/search/jql"

    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json"
    }

    payload = {
        "jql": "created >= -365d ORDER BY created DESC",
        "maxResults": limit,
        "fields": ["summary", "status", "issuetype", "created"]
    }

    response = requests.post(
        url,
        json=payload,
        headers=headers,
        auth=HTTPBasicAuth(JIRA_EMAIL, JIRA_API_TOKEN),
        timeout=30
    )

    if response.status_code != 200:
        print("Jira error details:", response.text)

    response.raise_for_status()

    data = response.json()
    issues = data.get("issues", [])

    print(f"Total issues fetched: {len(issues)}")

    for issue in issues:
        fields = issue.get("fields", {})
        status = fields.get("status") or {}

        print(
            f"{issue.get('key')} | "
            f"{fields.get('summary')} | "
            f"{status.get('name')}"
        )

    return issues


if __name__ == "__main__":
    get_jira_issues(10)
