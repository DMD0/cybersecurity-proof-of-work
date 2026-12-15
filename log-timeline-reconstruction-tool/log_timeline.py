#!/usr/bin/env python3
"""
Log Timeline Reconstruction Tool

Purpose:
After a security incident, log lines may be scattered or out of order.
This tool rebuilds the story in time order and flags suspicious patterns.
Every finding points back to the exact log lines that support it, so no
conclusion is made without evidence.

It flags three simple patterns:
1. Three or more failed logins for the same user (possible password guessing).
2. A successful login after those failures (possible account compromise).
3. Sensitive actions: permission changes and file deletions.

Run it with:
    python3 log_timeline.py --log sample_logs/incident.log
"""

import argparse
import json
import re
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

# Each log line looks like:
# 2026-12-15 08:01:00 LOGIN_FAILED user=admin ip=203.0.113.10
LINE_PATTERN = re.compile(
    r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) (\S+)(?: (.*))?$"
)

SENSITIVE_EVENTS = {"PERMISSION_CHANGED", "FILE_DELETED"}
FAILED_LOGIN_LIMIT = 3


def parse_log(text):
    """Turn log text into a list of events. Bad lines are kept as evidence."""
    events = []
    for line_number, line in enumerate(text.splitlines(), start=1):
        line = line.strip()
        if not line:
            continue
        match = LINE_PATTERN.match(line)
        if not match:
            events.append({
                "line": line_number,
                "time": None,
                "event": "UNPARSED_LINE",
                "details": line,
                "raw": line,
            })
            continue

        time_text, event_name, details = match.groups()
        fields = {}
        for part in (details or "").split():
            if "=" in part:
                key, value = part.split("=", 1)
                fields[key] = value

        events.append({
            "line": line_number,
            "time": datetime.strptime(time_text, "%Y-%m-%d %H:%M:%S"),
            "event": event_name,
            "user": fields.get("user", ""),
            "ip": fields.get("ip", ""),
            "details": details or "",
            "raw": line,
        })
    return events


def build_timeline(events):
    """Sort events by time so the incident story reads in order."""
    return sorted(events, key=lambda e: (e["time"] is None, e["time"]))


def find_suspicious(timeline):
    """Apply the three simple rules and return findings with evidence."""
    findings = []

    failures_by_user = defaultdict(list)
    for event in timeline:
        if event["event"] == "LOGIN_FAILED":
            failures_by_user[event["user"]].append(event)

    for user, failures in failures_by_user.items():
        if len(failures) >= FAILED_LOGIN_LIMIT:
            findings.append({
                "finding": f"Possible password guessing against user '{user}'",
                "evidence_lines": [e["line"] for e in failures],
                "explanation": (
                    f"{len(failures)} failed logins for the same user. "
                    "Repeated failures can mean someone is guessing passwords."
                ),
            })

    for event in timeline:
        if event["event"] != "LOGIN_SUCCESS":
            continue
        earlier_failures = [
            e for e in failures_by_user.get(event["user"], [])
            if e["time"] and event["time"] and e["time"] < event["time"]
        ]
        if len(earlier_failures) >= FAILED_LOGIN_LIMIT:
            findings.append({
                "finding": (
                    f"Successful login for '{event['user']}' after "
                    f"{len(earlier_failures)} failed attempts"
                ),
                "evidence_lines": [e["line"] for e in earlier_failures]
                                  + [event["line"]],
                "explanation": (
                    "A success after many failures may mean the password "
                    "was guessed. This account should be checked first."
                ),
            })

    for event in timeline:
        if event["event"] in SENSITIVE_EVENTS:
            findings.append({
                "finding": f"Sensitive action: {event['event']}",
                "evidence_lines": [event["line"]],
                "explanation": (
                    "Permission changes and file deletions should always "
                    "be reviewed after an incident."
                ),
            })

    return findings


def format_report(timeline, findings):
    lines = []
    lines.append("INCIDENT TIMELINE (rebuilt in time order)")
    lines.append("=" * 45)
    for event in timeline:
        time_text = event["time"].strftime("%Y-%m-%d %H:%M:%S") \
            if event["time"] else "UNKNOWN TIME"
        lines.append(f"{time_text}  {event['event']:<20} {event['details']}"
                     f"  (log line {event['line']})")
    lines.append("")
    lines.append("FINDINGS (each one tied to evidence)")
    lines.append("=" * 45)
    if not findings:
        lines.append("No suspicious patterns found.")
    for number, finding in enumerate(findings, start=1):
        lines.append(f"{number}. {finding['finding']}")
        lines.append(f"   Evidence: log lines {finding['evidence_lines']}")
        lines.append(f"   Why it matters: {finding['explanation']}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Rebuild an incident timeline from a log file.")
    parser.add_argument("--log", default="sample_logs/incident.log",
                        help="Path to the log file to analyze.")
    parser.add_argument("--output", default="",
                        help="Optional path to save findings as JSON.")
    args = parser.parse_args()

    text = Path(args.log).read_text(encoding="utf-8")
    timeline = build_timeline(parse_log(text))
    findings = find_suspicious(timeline)

    print(format_report(timeline, findings))

    if args.output:
        serializable = [
            {**event,
             "time": event["time"].isoformat() if event["time"] else None}
            for event in timeline
        ]
        Path(args.output).write_text(
            json.dumps({"timeline": serializable, "findings": findings},
                       indent=2),
            encoding="utf-8",
        )
        print(f"\nReport saved to {args.output}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
