#!/usr/bin/env python3
"""Poll GitHub PR metadata and persist candidate/task-creation state."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path


WORKSPACE = Path(__file__).resolve().parent
CONFIG_PATH = WORKSPACE / "poller-config.json"
STATE_PATH = WORKSPACE / "state.json"
POLLER_STATE_PATH = WORKSPACE / "poller-state.json"
CANDIDATES_PATH = WORKSPACE / "poller-candidates.json"
ELIGIBLE_REVIEW_STATES = {"APPROVED", "CHANGES_REQUESTED", "COMMENTED"}


def read_json(path: Path, default):
    if not path.exists():
        return default
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def write_json_atomically(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as file:
        json.dump(value, file, indent=2, ensure_ascii=False)
        file.write("\n")
        temporary_path = Path(file.name)
    os.replace(temporary_path, path)


def parse_time(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def load_config() -> dict:
    config = read_json(CONFIG_PATH, {})
    if not isinstance(config, dict):
        raise ValueError("poller-config.json must be a JSON object")
    repositories = config.get("repositories")
    if not isinstance(repositories, list) or not repositories:
        raise ValueError("repositories must be a non-empty list")
    if any(not isinstance(repo, str) or not re.fullmatch(r"[^/\s]+/[^/\s]+", repo) for repo in repositories):
        raise ValueError("each repository must be an OWNER/REPOSITORY string")
    if len(set(repositories)) != len(repositories):
        raise ValueError("repositories must not contain duplicates")
    operator = config.get("operatorLogin")
    if not isinstance(operator, str) or not operator.strip() or "CHANGE_ME" in operator:
        raise ValueError("operatorLogin must be the confirmed GitHub login")
    baseline = config.get("baselineTimestamp")
    if not isinstance(baseline, str) or "CHANGE_ME" in baseline:
        raise ValueError("baselineTimestamp must be a confirmed UTC timestamp")
    parsed_baseline = parse_time(baseline)
    if parsed_baseline.tzinfo is None:
        raise ValueError("baselineTimestamp must include a timezone")
    return {"repositories": repositories, "operatorLogin": operator,
            "baselineTimestamp": baseline}


def gh_json(*arguments: str):
    result = subprocess.run(["gh", *arguments], check=True, text=True, capture_output=True)
    return json.loads(result.stdout)


def api_json(path: str):
    return gh_json("api", path, "--paginate", "--slurp")


def pull_request_list(repository: str) -> list[dict]:
    fields = "number,title,url,createdAt,author,headRefOid,isDraft,mergeStateStatus"
    return gh_json("pr", "list", "--repo", repository, "--state", "open", "--limit", "100", "--json", fields)


def pull_request_details(repository: str, number: int) -> dict:
    return gh_json(
        "api", f"repos/{repository}/pulls/{number}",
        "--jq", "{state: .state, merged: .merged, mergeable: .mergeable, mergeable_state: .mergeable_state, head: .head.sha, author: .user.login, created_at: .created_at}",
    )


def pull_request_reviews(repository: str, number: int) -> list[dict]:
    return api_json(f"repos/{repository}/pulls/{number}/reviews?per_page=100")


def issue_comments(repository: str, number: int) -> list[dict]:
    return api_json(f"repos/{repository}/issues/{number}/comments?per_page=100")


def pull_request_commits(repository: str, number: int) -> list[dict]:
    return api_json(f"repos/{repository}/pulls/{number}/commits?per_page=100")


def flatten_pages(result) -> list[dict]:
    if isinstance(result, list) and result and isinstance(result[0], list):
        return [item for page in result for item in page]
    return result if isinstance(result, list) else []


def is_bot(login: str | None, user_type: str | None = None) -> bool:
    return user_type == "Bot" or not login or login.endswith("[bot]") or "/" in login


def qualifying_reviewers(reviews: list[dict], author: str, operator: str) -> list[str]:
    reviewers = set()
    for review in reviews:
        user = review.get("user") or {}
        login = user.get("login")
        if (
            review.get("state") in ELIGIBLE_REVIEW_STATES
            and login != author
            and login != operator
            and not is_bot(login, user.get("type"))
        ):
            reviewers.add(login)
    return sorted(reviewers)


def latest_operator_action(reviews: list[dict], comments: list[dict], operator: str) -> dict | None:
    actions = []
    for review in reviews:
        user = review.get("user") or {}
        if user.get("login") == operator and review.get("state") in {"CHANGES_REQUESTED", "COMMENTED"}:
            timestamp = review.get("submitted_at")
            if timestamp:
                actions.append({"kind": "review", "state": review["state"], "at": timestamp,
                                "sha": review.get("commit_id"), "id": review.get("id")})
    for comment in comments:
        user = comment.get("user") or {}
        if user.get("login") == operator and comment.get("created_at"):
            actions.append({"kind": "comment", "state": "COMMENTED", "at": comment["created_at"],
                            "sha": comment.get("commit_id"), "id": comment.get("id")})
    return max(actions, key=lambda action: parse_time(action["at"])) if actions else None


def head_is_after_action(action: dict, commits: list[dict], head: str) -> bool:
    commit_shas = [commit.get("sha") for commit in commits]
    if not commit_shas or commit_shas[-1] != head:
        return False
    if action.get("sha"):
        try:
            return commit_shas.index(head) > commit_shas.index(action["sha"])
        except ValueError:
            return False
    action_time = parse_time(action["at"])
    return any(
        parse_time((commit.get("commit", {}).get("committer") or {}).get("date", "1970-01-01T00:00:00Z")) > action_time
        for commit in commits
    )


def index_history(monitor_state: dict) -> tuple[dict, set[str], set[str]]:
    records = {"\0".join((item.get("repository", ""), str(item.get("number", "")))): item
               for item in monitor_state.get("processed_prs", [])}
    baseline_ids = {"\0".join((item.get("repository", ""), str(item.get("number", ""))))
                    for item in monitor_state.get("baseline_prs", [])}
    task_heads = set()
    for key, item in records.items():
        if item.get("todoTaskIds") or item.get("review_root") or item.get("review_subtask"):
            for field in ("observedHead", "headRefOid", "head", "reviewedHead"):
                if item.get(field):
                    task_heads.add(f"{key}\0{item[field]}")
    return records, baseline_ids, task_heads


def make_candidate(pr: dict, repository: str, head: str, kind: str,
                   reviewers: list[str], operator: str, action=None) -> dict:
    url = pr["url"]
    key = f"{repository}#{pr['number']}@{head}"
    context = ""
    if action:
        context = (f"\nLatest operator baseline: {action['kind']} {action['state']} at {action['at']}"
                   f" (commit {action.get('sha') or 'not attached'}).\nCurrent head: {head}.")
    rules_sentence = "First read the configured review rules in the monitor workspace and follow them."
    root_description = (f"Review pull request: {pr.get('title', '')}\n{url}\nRepository: {repository}\n"
                        f"{rules_sentence}\nReview only; do not modify code or push commits.{context}")
    child_description = (f"/manul review PR {url}\nRepository: {repository}\n{rules_sentence}\n"
                         f"Review only; do not modify code or push commits.\nCurrent head: {head}.\n"
                         f"Qualifying reviewer logins: {', '.join(reviewers) if reviewers else 'none'}.{context}")
    return {"key": key, "kind": kind, "repository": repository, "number": pr["number"],
            "title": pr.get("title"), "url": url,
            "author": (pr.get("author") or {}).get("login") or pr.get("author"),
            "head": head, "reviewerLogins": reviewers, "baseline": action,
            "rootDescription": root_description, "childDescription": child_description}


def run_poll(config: dict, now: datetime) -> dict:
    monitor_state = read_json(STATE_PATH, {})
    poller_state = read_json(POLLER_STATE_PATH, {"schema_version": 1, "first_seen": {}, "intents": {}, "created_heads": []})
    records, baseline_ids, task_heads = index_history(monitor_state)
    baseline_time = parse_time(monitor_state.get("baseline_timestamp", config["baselineTimestamp"]))
    first_seen = poller_state.setdefault("first_seen", {})
    known_intents = poller_state.setdefault("intents", {})
    created_heads = set(poller_state.setdefault("created_heads", []))
    candidates, deferred = [], []
    observed = 0

    for repository in config["repositories"]:
        for pr in pull_request_list(repository):
            observed += 1
            number = pr["number"]
            key_id = f"{repository}\0{number}"
            existing = records.get(key_id)
            first_seen.setdefault(key_id, (existing.get("firstSeenAt") if existing else None)
                              or now.isoformat().replace("+00:00", "Z"))
            age_origin = max(parse_time(pr["createdAt"]), parse_time(first_seen[key_id]))
            if now - age_origin < timedelta(minutes=30) or pr.get("isDraft"):
                continue
            is_new = parse_time(pr["createdAt"]) > baseline_time and key_id not in baseline_ids and existing is None
            if not is_new and existing is None:
                continue
            author = (pr.get("author") or {}).get("login") or ""
            if author == config["operatorLogin"]:
                continue

            details = pull_request_details(repository, number)
            head = details.get("head") or pr.get("headRefOid")
            if details.get("state") != "open" or details.get("merged") or details.get("author") == config["operatorLogin"]:
                continue
            if details.get("mergeable_state") == "dirty" or details.get("mergeable") is False or pr.get("mergeStateStatus") == "DIRTY":
                deferred.append({"repository": repository, "number": number, "reason": "conflicts with target branch; retry later"})
                continue
            if details.get("mergeable") is None or details.get("mergeable_state") == "unknown":
                deferred.append({"repository": repository, "number": number, "reason": "GitHub mergeability unknown; retry later"})
                continue

            reviews = flatten_pages(pull_request_reviews(repository, number))
            reviewers = qualifying_reviewers(reviews, details.get("author") or author, config["operatorLogin"])
            if len(reviewers) >= 2:
                continue
            head_key = f"{key_id}\0{head}"
            if head_key in created_heads or head_key in task_heads:
                continue
            if head_key in known_intents:
                deferred.append({"repository": repository, "number": number, "head": head,
                                 "reason": "task creation intent exists; reconcile Todo tree before retry"})
                continue
            if is_new:
                candidates.append(make_candidate(pr, repository, head, "first_review", reviewers,
                                                 config["operatorLogin"]))
                continue

            comments = flatten_pages(issue_comments(repository, number))
            action = latest_operator_action(reviews, comments, config["operatorLogin"])
            if not action:
                continue
            commits = flatten_pages(pull_request_commits(repository, number))
            if head_is_after_action(action, commits, head):
                candidates.append(make_candidate(pr, repository, head, "rereview", reviewers,
                                                 config["operatorLogin"], action))

    result = {"generatedAt": now.isoformat().replace("+00:00", "Z"),
              "repositories": list(config["repositories"]), "openPullRequestsObserved": observed,
              "candidates": candidates, "deferred": deferred,
              "taskCreation": "monitor agent creates and verifies Todo root/child tasks via Todo MCP"}
    write_json_atomically(CANDIDATES_PATH, result)
    poller_state["last_run_at"] = now.isoformat().replace("+00:00", "Z")
    poller_state["created_heads"] = sorted(created_heads)
    write_json_atomically(POLLER_STATE_PATH, poller_state)
    return result


def update_intent(key: str, root_id: int | None = None, child_id: int | None = None) -> None:
    poller_state = read_json(POLLER_STATE_PATH, {"schema_version": 1, "first_seen": {}, "intents": {}, "created_heads": []})
    candidate_result = read_json(CANDIDATES_PATH, {"candidates": []})
    candidate = next((item for item in candidate_result["candidates"] if item["key"] == key), None)
    existing_intent = poller_state.setdefault("intents", {}).get(key)
    if candidate is None and existing_intent:
        candidate = existing_intent.get("candidate")
    if candidate is None:
        raise ValueError(f"No current candidate with key: {key}")
    intents = poller_state["intents"]
    created_heads = set(poller_state.setdefault("created_heads", []))
    if root_id is None or child_id is None:
        if key in intents:
            raise ValueError("An intent already exists; reconcile it before retrying")
        intents[key] = {"intentAt": utc_now().isoformat().replace("+00:00", "Z"),
                        "head": candidate["head"], "candidate": candidate}
    else:
        if key not in intents:
            raise ValueError("Cannot mark created without a persisted intent")
        if intents[key].get("rootTaskId") or intents[key].get("childTaskId"):
            raise ValueError("Intent already has task IDs; reconcile before retrying")
        intents[key].update({"rootTaskId": root_id, "childTaskId": child_id,
                             "verifiedAt": utc_now().isoformat().replace("+00:00", "Z")})
        intent_candidate = intents[key].get("candidate", candidate)
        created_heads.add(f"{intent_candidate['repository']}\0{intent_candidate['number']}\0{intent_candidate['head']}")
    poller_state["created_heads"] = sorted(created_heads)
    write_json_atomically(POLLER_STATE_PATH, poller_state)


def self_test() -> None:
    reviews = [
        {"state": "APPROVED", "user": {"login": "reviewer"}},
        {"state": "COMMENTED", "user": {"login": "operator"}},
        {"state": "APPROVED", "user": {"login": "dependabot[bot]", "type": "Bot"}},
        {"state": "PENDING", "user": {"login": "pending"}},
    ]
    assert qualifying_reviewers(reviews, "author", "operator") == ["reviewer"]
    commits = [{"sha": "base", "commit": {"committer": {"date": "2026-12-14T10:00:00Z"}}},
               {"sha": "head", "commit": {"committer": {"date": "2026-12-14T12:00:00Z"}}}]
    assert head_is_after_action({"sha": "base", "at": "2026-12-14T10:00:00Z"}, commits, "head")
    assert not head_is_after_action({"sha": "head", "at": "2026-12-14T10:00:00Z"}, commits, "head")
    assert head_is_after_action({"sha": None, "at": "2026-12-14T11:00:00Z"}, commits, "head")
    assert not head_is_after_action({"sha": None, "at": "2026-12-14T13:00:00Z"}, commits, "head")
    pr = {"number": 7, "url": "https://github.com/example/repo/pull/7", "title": "Example PR", "author": {"login": "author"}}
    candidate = make_candidate(pr, "example/repo", "head", "rereview", ["reviewer"], "operator",
                               {"kind": "review", "state": "CHANGES_REQUESTED", "at": "2026-12-14T10:00:00Z", "sha": "base"})
    assert candidate["childDescription"].startswith("/manul")
    for description in (candidate["rootDescription"], candidate["childDescription"]):
        assert pr["url"] in description and "Repository: example/repo" in description
    assert "MANUL_MONITOR_CONTEXT" not in candidate["rootDescription"]
    assert "MANUL_MONITOR_CONTEXT" not in candidate["childDescription"]
    assert len(flatten_pages([[{"id": 1}], [{"id": 2}]])) == 2
    print("self-test passed")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command")
    commands.add_parser("poll", help="query open PR metadata and write eligible candidate JSON")
    commands.add_parser("validate-config", help="validate local poller configuration without network or writes")
    intent = commands.add_parser("intent", help="persist intent before creating a Todo tree")
    intent.add_argument("key")
    complete = commands.add_parser("complete", help="record verified Todo IDs after read-back")
    complete.add_argument("key")
    complete.add_argument("--root-id", type=int, required=True)
    complete.add_argument("--child-id", type=int, required=True)
    commands.add_parser("self-test", help="run offline eligibility checks")
    args = parser.parse_args()
    if args.command == "self-test":
        self_test()
    elif args.command == "validate-config":
        config = load_config()
        print(f"Valid poller config: {len(config['repositories'])} repositories")
    elif args.command == "poll":
        config = load_config()
        result = run_poll(config, utc_now())
        print(json.dumps({key: result[key] for key in
                          ("generatedAt", "openPullRequestsObserved", "candidates", "deferred")}))
    elif args.command == "intent":
        update_intent(args.key)
    elif args.command == "complete":
        update_intent(args.key, args.root_id, args.child_id)
    else:
        parser.print_help()


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.CalledProcessError, json.JSONDecodeError, KeyError, ValueError) as error:
        print(f"poller failed: {error}", file=sys.stderr)
        sys.exit(1)
