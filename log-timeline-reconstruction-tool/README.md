# Log Timeline Reconstruction Tool

A small Python tool that rebuilds an incident timeline from log files and flags suspicious patterns. Every finding points back to the exact log lines that support it, so no conclusion is made without evidence.

This project was built as proof of work for evidence based security analysis: reconstructing what happened, in time order, from logs.

## The problem

After an incident, the first question is simple: what happened, and in what order? Log lines may be scattered or out of order, and the important events can hide among normal ones. Reading them by hand is slow and easy to get wrong.

## What this tool does

1. **Parses each log line** into time, event, user, and IP address.
2. **Rebuilds the timeline** by sorting events in time order.
3. **Flags suspicious patterns** using three clear rules:
   - Three or more failed logins for the same user (possible password guessing)
   - A successful login after those failures (possible account compromise)
   - Sensitive actions: permission changes and file deletions
4. **Ties every finding to evidence** by listing the exact log line numbers behind it.

## How to run it

No extra packages are needed. Python 3 is enough.

```bash
python3 log_timeline.py --log sample_logs/incident.log
```

To also save the report as JSON:

```bash
python3 log_timeline.py --log sample_logs/incident.log --output report.json
```

Try the clean log too. It produces a timeline with no findings:

```bash
python3 log_timeline.py --log sample_logs/clean.log
```

## How to run the tests

```bash
python3 -m unittest -v
```

The tests cover timeline sorting, password guessing detection, success after failures, sensitive actions, a clean log with no findings, and proof that every finding carries evidence.

## Sample incident

In `sample_logs/incident.log`, the admin account has four failed logins from one IP address, then a successful login, then a permission change and a file deletion. The tool rebuilds that story in order and flags each step with its evidence lines.

## Files

- `log_timeline.py` - the tool, with comments that explain each step
- `sample_logs/incident.log` - a sample incident with lines out of order
- `sample_logs/clean.log` - a normal log with nothing suspicious
- `test_log_timeline.py` - tests for the detection rules
- `sample_report.txt` - example output from the incident log
- `report.json` - the same report in JSON form

## Skills shown

Python scripting, log parsing and analysis, timeline reconstruction, pattern detection with clear rules, and evidence based reporting.
