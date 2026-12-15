# Software Update Compliance Tool

A small Python tool that checks whether every user system has the required software update. Devices that are updated stay on the network. Devices that still have time get a clear notification with their deadline. Devices that missed the deadline, or whose version is unknown, are isolated from the network until the update is installed and verified.

This is the same idea used by real endpoint compliance and network access control systems, reduced to clear, reproducible rules with evidence for every decision.

## The problem

One outdated laptop can put the whole network at risk, because missing security updates leave known holes open. But cutting users off without warning is disruptive. Teams need a fair middle path: notify first, give a deadline, then isolate only the devices that still have not updated.

## The three groups

1. **COMPLIANT** - the required version is installed. No action needed.
2. **UPDATE_REQUIRED** - the update is missing but the deadline has not passed. The user gets a message with the required version, the deadline, and the days left.
3. **ISOLATE** - the deadline passed, or the version is unknown so compliance cannot be proven. The device is removed from the network until the update is installed and verified.

Isolation is not a punishment. It protects the network while the device is fixed, and the device rejoins once the update is verified.

## How to run it

No extra packages are needed. Python 3 is enough.

```bash
python3 patch_compliance.py --inventory sample_inventory.csv --policy policy.json --as-of 2026-12-15
```

The `--as-of` date is fixed in the example so anyone who runs it gets the same result. To also save the report as JSON:

```bash
python3 patch_compliance.py --inventory sample_inventory.csv --policy policy.json --as-of 2026-12-15 --output report.json
```

## How to run the tests

```bash
python3 -m unittest -v
```

The tests cover version comparison, a compliant device, notification before the deadline, isolation after the deadline, and isolation when the version is unknown.

## Files

- `patch_compliance.py` - the tool, with comments that explain each step
- `policy.json` - the required software version for each platform
- `sample_inventory.csv` - six sample devices in different states
- `test_patch_compliance.py` - tests for the three decision groups
- `sample_report.txt` - example output
- `report.json` - the same report in JSON form

## Skills shown

Python scripting, policy based decision rules, version comparison, deadline and grace period handling, user notification drafting, network isolation decisions, and evidence based reporting.
