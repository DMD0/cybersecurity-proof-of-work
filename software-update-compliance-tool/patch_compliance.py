#!/usr/bin/env python3
"""
Software Update Compliance Tool

Purpose:
Every user system must run the required software update by a deadline.
Outdated systems are a risk to the whole network, so this tool sorts
each device into one of three clear groups:

1. COMPLIANT       - the required update is installed. No action needed.
2. UPDATE_REQUIRED - the update is missing but the deadline has not
                     passed. Notify the user and give them the days left.
3. ISOLATE         - the update is missing and the deadline has passed,
                     or the version is unknown. Remove the device from
                     the network until the update is installed and verified.

Isolation is not a punishment. It protects the network while the device
is fixed, and the device rejoins once the update is verified.

Every decision shows its evidence: current version, required version,
deadline, and days left or overdue.

Run it with:
    python3 patch_compliance.py --inventory sample_inventory.csv \
        --policy policy.json --as-of 2026-12-15
"""

import argparse
import csv
import json
import sys
from datetime import date
from pathlib import Path


def parse_version(text):
    """Turn '2026.12.1' into (2026, 12, 1) so versions can be compared.

    Returns None when the version is missing or cannot be read. Unknown
    is treated as unsafe, because compliance cannot be proven.
    """
    text = (text or "").strip()
    if not text or text.lower() == "unknown":
        return None
    try:
        return tuple(int(part) for part in text.split("."))
    except ValueError:
        return None


def version_is_current(current_text, required_text):
    current = parse_version(current_text)
    required = parse_version(required_text)
    if current is None or required is None:
        return None
    return current >= required


def decide(device, policy, as_of):
    """Decide one device's group, with evidence and a user message."""
    platform = device["platform"]
    required = policy["required_versions"].get(platform, "")
    current = device.get("software_version", "")
    deadline = date.fromisoformat(device["update_deadline"])
    days_left = (deadline - as_of).days

    base = {
        "device_id": device["device_id"],
        "user": device["user"],
        "platform": platform,
        "current_version": current or "unknown",
        "required_version": required or "not in policy",
        "deadline": device["update_deadline"],
    }

    is_current = version_is_current(current, required)

    if is_current:
        return {**base,
                "status": "COMPLIANT",
                "evidence": f"Version {current} meets required {required}.",
                "message": "No action needed. Your system is up to date."}

    if is_current is None:
        return {**base,
                "status": "ISOLATE",
                "evidence": "Software version is unknown, so compliance "
                            "cannot be proven.",
                "message": (
                    f"Hi {device['user']}, we cannot verify the software "
                    f"version on {device['device_id']}, so it will be "
                    "isolated from the network until the required update "
                    f"({required}) is installed and verified.")}

    if days_left >= 0:
        return {**base,
                "status": "UPDATE_REQUIRED",
                "evidence": f"Version {current} is below required "
                            f"{required}. Deadline is in {days_left} day(s).",
                "message": (
                    f"Hi {device['user']}, please update "
                    f"{device['device_id']} from version {current} to "
                    f"{required} by {device['update_deadline']}. "
                    f"You have {days_left} day(s) left. After the "
                    "deadline, the device will be isolated from the "
                    "network until it is updated.")}

    return {**base,
            "status": "ISOLATE",
            "evidence": f"Version {current} is below required {required} "
                        f"and the deadline passed {-days_left} day(s) ago.",
            "message": (
                f"Hi {device['user']}, {device['device_id']} missed the "
                f"update deadline ({device['update_deadline']}) and will "
                "be isolated from the network. Please install version "
                f"{required}. The device will rejoin once the update is "
                "verified.")}


def evaluate(devices, policy, as_of):
    return [decide(device, policy, as_of) for device in devices]


def format_report(results, as_of):
    lines = []
    lines.append(f"SOFTWARE UPDATE COMPLIANCE REPORT (as of {as_of})")
    lines.append("=" * 55)

    for status in ("COMPLIANT", "UPDATE_REQUIRED", "ISOLATE"):
        group = [r for r in results if r["status"] == status]
        lines.append("")
        lines.append(f"{status} ({len(group)} device(s))")
        lines.append("-" * 55)
        if not group:
            lines.append("  None.")
        for result in group:
            lines.append(f"  {result['device_id']}  user={result['user']}  "
                         f"{result['platform']}  "
                         f"version {result['current_version']} "
                         f"(required {result['required_version']})")
            lines.append(f"    Evidence: {result['evidence']}")
            lines.append(f"    Message: {result['message']}")

    counts = {status: sum(1 for r in results if r["status"] == status)
              for status in ("COMPLIANT", "UPDATE_REQUIRED", "ISOLATE")}
    lines.append("")
    lines.append("=" * 55)
    lines.append(f"Summary: {counts['COMPLIANT']} compliant, "
                 f"{counts['UPDATE_REQUIRED']} update required, "
                 f"{counts['ISOLATE']} isolate.")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Check software update compliance and decide "
                    "which devices to notify or isolate.")
    parser.add_argument("--inventory", default="sample_inventory.csv",
                        help="CSV file listing devices and versions.")
    parser.add_argument("--policy", default="policy.json",
                        help="JSON file with required versions.")
    parser.add_argument("--as-of", default="2026-12-15",
                        help="Date to evaluate on, as YYYY-MM-DD. "
                             "A fixed date keeps results reproducible.")
    parser.add_argument("--output", default="",
                        help="Optional path to save the report as JSON.")
    args = parser.parse_args()

    as_of = date.fromisoformat(args.as_of)
    policy = json.loads(Path(args.policy).read_text(encoding="utf-8"))
    with open(args.inventory, newline="", encoding="utf-8") as file:
        devices = list(csv.DictReader(file))

    results = evaluate(devices, policy, as_of)
    print(format_report(results, as_of))

    if args.output:
        Path(args.output).write_text(
            json.dumps({"as_of": str(as_of), "results": results}, indent=2),
            encoding="utf-8",
        )
        print(f"\nReport saved to {args.output}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
