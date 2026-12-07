import json
from datetime import datetime, timedelta, timezone

import requests

# Ask user for a date
date_str = input("Enter date (YYYY-MM-DD): ").strip()

try:
    target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
except ValueError:
    print("Invalid date. Please use YYYY-MM-DD.")
    raise SystemExit(1)

with open("repos.json", "r") as f:
    repos = json.load(f)["repos"]

for repo in repos:
    response = requests.get(
        f"https://api.github.com/repos/{repo}/pulls",
        params={
            "state": "all",
            "sort": "created",
            "direction": "desc",
            "per_page": 100,
        },
    )
    response.raise_for_status()

    found = False

    for pr in response.json():
        created = datetime.fromisoformat(
            pr["created_at"].replace("Z", "+00:00")
        ).date()

        if created != target_date:
            continue

        found = True

        print("=" * 100)
        print(f"Repository : {repo}")
        print(f"PR #{pr['number']}")
        print(f"Title      : {pr['title']}")
        print(f"Link       : {pr['html_url']}")
        print("\nDescription:\n")
        print(pr["body"] or "(No description)")
        print()

    if not found:
        print(f"No PRs found for {repo} on {target_date}.")