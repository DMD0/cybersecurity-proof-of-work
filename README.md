# Cybersecurity Proof of Work

Three small Python projects by Jane Ogu, Senior QA Specialist with CISA and CompTIA Security+. Each project uses clear, reproducible rules and ties every conclusion to evidence.

## Projects

### 1. System Recovery Verification Tool
Verifies whether a recovered system is complete: required files exist, SHA-256 file hashes match known good values, config values are correct, and the log proves recovery finished and the service started. Every check reports PASS or FAIL with evidence.

Folder: `system-recovery-verification-tool/`

### 2. Log Timeline Reconstruction Tool
Rebuilds an incident timeline from log lines in time order and flags suspicious patterns: repeated failed logins, a successful login after those failures, permission changes, and file deletions. Every finding lists the exact log line numbers that support it.

Folder: `log-timeline-reconstruction-tool/`

### 3. Software Update Compliance Tool
Checks every device against the required software version and sorts each one into compliant, update required with a user notification and deadline, or isolate from the network when the deadline has passed or the version is unknown.

Folder: `software-update-compliance-tool/`

## Running the projects

Each folder has its own README with run instructions. No extra packages are needed, only Python 3. Each project includes tests:

```bash
python3 -m unittest -v
```

## Skills shown

Python scripting, system verification, file integrity checking with SHA-256, log analysis and timeline reconstruction, policy based compliance decisions, reproducible automated checks, and evidence based reporting.
