#!/usr/bin/env python3
import json
import os
import re
import sys
from urllib.parse import urlparse

import requests

STORE_FILE = "repos.json"
GITHUB_API = "https://api.github.com"


def normalize_repo_input(text: str) -> str | None:
    text = text.strip()

    if not text:
        return None

    # Accept raw owner/repo
    if re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", text):
        return text

    # Accept github.com/owner/repo or https://github.com/owner/repo
    if "github.com" in text:
        if not text.startswith("http://") and not text.startswith("https://"):
            text = "https://" + text

        parsed = urlparse(text)
        parts = [p for p in parsed.path.split("/") if p]

        if len(parts) >= 2:
            owner, repo = parts[0], parts[1]
            repo = repo.removesuffix(".git")
            return f"{owner}/{repo}"

    return None


def load_repos() -> list[str]:
    if not os.path.exists(STORE_FILE):
        return []

    try:
        with open(STORE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        repos = data.get("repos", [])
        return [r for r in repos if isinstance(r, str)]
    except Exception:
        return []


def save_repos(repos: list[str]) -> None:
    with open(STORE_FILE, "w", encoding="utf-8") as f:
        json.dump({"repos": repos}, f, indent=2)


def get_commit_count(repo_full_name: str) -> int:
    owner, repo = repo_full_name.split("/", 1)
    url = f"{GITHUB_API}/repos/{owner}/{repo}/commits"

    total = 0
    page = 1
    per_page = 100

    while True:
        resp = requests.get(
            url,
            params={"per_page": per_page, "page": page},
            headers={"Accept": "application/vnd.github+json"},
            timeout=30,
        )

        if resp.status_code == 404:
            raise RuntimeError(f"Repository not found: {repo_full_name}")
        if resp.status_code != 200:
            raise RuntimeError(
                f"GitHub API error for {repo_full_name}: {resp.status_code} {resp.text[:200]}"
            )

        commits = resp.json()
        if not isinstance(commits, list):
            raise RuntimeError(f"Unexpected response for {repo_full_name}")

        total += len(commits)

        if len(commits) < per_page:
            break

        page += 1

    return total


def prompt_add_repo(repos: list[str]) -> list[str]:
    raw = input("Enter a GitHub repo link (or owner/repo): ").strip()
    repo = normalize_repo_input(raw)

    if not repo:
        print("Could not parse that repo link.")
        return repos

    if repo in repos:
        print(f"{repo} is already saved.")
        return repos

    repos.append(repo)
    save_repos(repos)
    print(f"Saved: {repo}")
    return repos


def main() -> None:
    repos = load_repos()

    print("\nSaved repositories:")
    if repos:
        for i, repo in enumerate(repos, 1):
            print(f"  {i}. {repo}")
    else:
        print("  (none saved yet)")

    print("\nChoose an option:")
    print("  1) Count only saved repositories")
    print("  2) Add a new repository and persist it, then count all saved repositories")

    choice = input("Enter 1 or 2: ").strip()

    if choice == "2":
        repos = prompt_add_repo(repos)
    elif choice != "1":
        print("Invalid choice. Exiting.")
        sys.exit(1)

    if not repos:
        print("No repositories saved. Add one first.")
        sys.exit(0)

    print("\nCounting commits...\n")
    grand_total = 0

    for repo in repos:
        try:
            count = get_commit_count(repo)
            grand_total += count
            print(f"{repo}: {count} commits")
        except Exception as e:
            print(f"{repo}: error -> {e}")

    print("\n---------------------------")
    print(f"CUMULATIVE TOTAL COMMITS: {grand_total}")
    print("---------------------------\n")


if __name__ == "__main__":
    main()