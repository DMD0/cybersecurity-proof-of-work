# System Recovery Verification Tool

A small Python tool that verifies whether a recovered system is complete, consistent, and ready to use. It does not trust a claim that recovery worked. It checks evidence and reports a clear PASS or FAIL for every check.

This project was built as proof of work for system recovery and verification tasks: reproducible checks, objective acceptance criteria, and evidence for every conclusion.

## The problem

After a system is restored from backup, someone may say, "Recovery is complete." That claim needs proof. Files may be missing, a file may have changed, a config value may be wrong, or the service may never have started.

## What this tool checks

1. **Required files exist.** The config, data, and log files must be present.
2. **File hashes match known good values.** A SHA-256 hash is a fingerprint of a file. If the file changes, the fingerprint changes, and the check fails.
3. **Config values are correct.** For example, `debug` must be `false` in production and the service must use the expected port.
4. **Log evidence is present.** The log must show `RECOVERY_COMPLETE`, `SERVICE_STARTED`, and a passed health check. It must not show `FATAL` or `RECOVERY_FAILED`.

Every result includes the evidence behind it. The tool exits with code 0 only when every check passes, so it can be used as an automated acceptance check.

## How to run it

No extra packages are needed. Python 3 is enough.

```bash
python3 verify_recovery.py --root sample_system --manifest manifest.json
```

To also save the report as JSON:

```bash
python3 verify_recovery.py --root sample_system --manifest manifest.json --output report.json
```

## How to run the tests

```bash
python3 -m unittest -v
```

The tests cover four cases: a good recovery passes, a changed file fails the hash check, a missing file fails, and a wrong config value fails.

## Try breaking it

Change one line in `sample_system/data/records.txt`, then run the tool again. The hash check for that file will fail. That is the point: the tool catches incomplete or changed recovery instead of accepting it on trust.

## Files

- `verify_recovery.py` - the verification tool, with comments that explain each step
- `manifest.json` - the expected files, hashes, config values, and log evidence
- `sample_system/` - a small sample recovered system (config, data, and log)
- `test_verify_recovery.py` - tests for the pass and fail cases
- `sample_report.txt` - example output from a passing run
- `report.json` - the same report in JSON form

## Skills shown

Python scripting, SHA-256 file integrity checking, log analysis, config verification, reproducible automated checks, objective pass and fail criteria, and evidence based reporting.
