#!/usr/bin/env python3
"""Validate a Manul monitor JSON definition without changing runtime state."""

import json
import re
import sys
from pathlib import Path


def main() -> int:
    if len(sys.argv) != 2:
        print(f"Usage: {Path(sys.argv[0]).name} CONFIG.json", file=sys.stderr)
        return 2

    try:
        config = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        print(f"Invalid or unreadable JSON: {error}", file=sys.stderr)
        return 1

    allowed = {"id", "name", "enabled", "schedule", "prompt", "agent", "timeoutSeconds"}
    unknown = set(config) - allowed
    if unknown:
        print(f"Unsupported fields: {', '.join(sorted(unknown))}", file=sys.stderr)
        return 1

    required = ("id", "name", "schedule", "prompt")
    missing = [key for key in required if key not in config]
    if missing:
        print(f"Missing fields: {', '.join(missing)}", file=sys.stderr)
        return 1

    monitor_id = config["id"]
    if "CHANGE_ME" in json.dumps(config):
        print("Replace every CHANGE_ME placeholder before install/update", file=sys.stderr)
        return 1
    if not isinstance(monitor_id, str) or not re.fullmatch(r"[a-z0-9-]{1,63}", monitor_id):
        print("id must contain 1-63 lowercase letters, digits, or hyphens", file=sys.stderr)
        return 1
    if not isinstance(config["name"], str) or not config["name"].strip():
        print("name must be a non-empty string", file=sys.stderr)
        return 1
    if not isinstance(config["prompt"], str) or not config["prompt"].strip():
        print("prompt must be a non-empty string", file=sys.stderr)
        return 1

    schedule = config["schedule"]
    if not isinstance(schedule, dict) or set(schedule) != {"intervalSeconds"}:
        print("schedule must contain only intervalSeconds", file=sys.stderr)
        return 1
    interval = schedule["intervalSeconds"]
    if not isinstance(interval, int) or isinstance(interval, bool) or not 60 <= interval <= 86400:
        print("schedule.intervalSeconds must be an integer from 60 to 86400", file=sys.stderr)
        return 1

    timeout = config.get("timeoutSeconds", 3600)
    if not isinstance(timeout, int) or isinstance(timeout, bool) or not 60 <= timeout <= 43200:
        print("timeoutSeconds must be an integer from 60 to 43200", file=sys.stderr)
        return 1
    if "enabled" in config and not isinstance(config["enabled"], bool):
        print("enabled must be a boolean", file=sys.stderr)
        return 1
    if "agent" in config and (not isinstance(config["agent"], str) or not config["agent"].strip()):
        print("agent, when supplied, must be a non-empty configured role name", file=sys.stderr)
        return 1

    print(f"Valid monitor definition: {monitor_id}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
