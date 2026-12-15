#!/usr/bin/env python3
"""
System Recovery Verification Tool

Purpose:
After a system is recovered, this tool checks whether the recovery is
complete. It does not trust a claim that the system is fixed. It checks
evidence and gives a clear PASS or FAIL for each check.

The four checks are:
1. Required files exist.
2. File hashes match the known good values in manifest.json.
   A hash is a fingerprint of a file. If the file changes, the hash changes.
3. Important config values are correct.
4. The log shows recovery finished and the service started.

Run it with:
    python3 verify_recovery.py --root sample_system --manifest manifest.json

Exit code 0 means every check passed.
Exit code 1 means at least one check failed.
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path


def sha256_file(path):
    """Return the SHA-256 hash (fingerprint) of one file."""
    digest = hashlib.sha256()
    with open(path, "rb") as file:
        for chunk in iter(lambda: file.read(8192), b""):
            digest.update(chunk)
    return digest.hexdigest()


def add_result(results, name, passed, evidence):
    results.append({"check": name, "passed": passed, "evidence": evidence})


def check_files(root, manifest, results):
    """Check that required files exist and their hashes match."""
    for relative_path, expected_hash in manifest["files"].items():
        path = root / relative_path

        if not path.is_file():
            add_result(results, f"File exists: {relative_path}", False,
                       "File is missing, so recovery is incomplete.")
            continue

        add_result(results, f"File exists: {relative_path}", True,
                   "File was found.")

        actual_hash = sha256_file(path)
        add_result(
            results,
            f"Hash matches: {relative_path}",
            actual_hash == expected_hash,
            f"Expected {expected_hash[:16]}... and found {actual_hash[:16]}...",
        )


def read_config(path):
    """Read a simple key=value config file into a dictionary."""
    values = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip()
    return values


def check_config(root, manifest, results):
    """Check that important config values match the expected values."""
    config_path = root / manifest["config_file"]
    if not config_path.is_file():
        add_result(results, "Config file can be read", False,
                   f"{manifest['config_file']} is missing.")
        return

    actual_values = read_config(config_path)
    for key, expected_value in manifest["config_values"].items():
        actual_value = actual_values.get(key, "MISSING")
        add_result(
            results,
            f"Config value: {key}",
            actual_value == expected_value,
            f"Expected {key}={expected_value} and found {key}={actual_value}.",
        )


def check_log(root, manifest, results):
    """Check that the log contains the required recovery evidence."""
    log_path = root / manifest["log_file"]
    if not log_path.is_file():
        add_result(results, "Log file can be read", False,
                   f"{manifest['log_file']} is missing.")
        return

    log_text = log_path.read_text(encoding="utf-8")

    for required_text in manifest["log_must_contain"]:
        add_result(
            results,
            f"Log contains: {required_text}",
            required_text in log_text,
            "Required evidence was found in the log."
            if required_text in log_text
            else "Required evidence was not found in the log.",
        )

    for forbidden_text in manifest["log_must_not_contain"]:
        add_result(
            results,
            f"Log does not contain: {forbidden_text}",
            forbidden_text not in log_text,
            "Forbidden error was not found in the log."
            if forbidden_text not in log_text
            else "Forbidden error was found in the log.",
        )


def verify(root, manifest):
    """Run every check and return the list of results."""
    results = []
    check_files(root, manifest, results)
    check_config(root, manifest, results)
    check_log(root, manifest, results)
    return results


def main():
    parser = argparse.ArgumentParser(description="Verify a recovered system.")
    parser.add_argument("--root", default="sample_system",
                        help="Folder that contains the recovered system.")
    parser.add_argument("--manifest", default="manifest.json",
                        help="JSON file with the expected files and values.")
    parser.add_argument("--output", default="",
                        help="Optional path to save the report as JSON.")
    args = parser.parse_args()

    root = Path(args.root)
    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))

    results = verify(root, manifest)
    passed_count = sum(1 for result in results if result["passed"])
    all_passed = passed_count == len(results)

    print("SYSTEM RECOVERY VERIFICATION REPORT")
    print("=" * 40)
    for result in results:
        status = "PASS" if result["passed"] else "FAIL"
        print(f"[{status}] {result['check']}")
        print(f"       Evidence: {result['evidence']}")
    print("=" * 40)
    print(f"Result: {passed_count}/{len(results)} checks passed.")
    print("Overall: PASS - recovery is complete and verified."
          if all_passed else
          "Overall: FAIL - recovery is incomplete or evidence is missing.")

    if args.output:
        report = {
            "overall_passed": all_passed,
            "passed_count": passed_count,
            "total_count": len(results),
            "results": results,
        }
        Path(args.output).write_text(json.dumps(report, indent=2),
                                     encoding="utf-8")
        print(f"Report saved to {args.output}")

    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
