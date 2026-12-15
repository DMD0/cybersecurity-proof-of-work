"""Simple tests for log_timeline.py. Run: python3 -m unittest -v"""

import unittest
from pathlib import Path

from log_timeline import build_timeline, find_suspicious, parse_log

BASE = Path(__file__).parent


class TestLogTimeline(unittest.TestCase):
    def load(self, name):
        text = (BASE / "sample_logs" / name).read_text()
        return build_timeline(parse_log(text))

    def test_timeline_is_sorted_by_time(self):
        timeline = self.load("incident.log")
        times = [event["time"] for event in timeline]
        self.assertEqual(times, sorted(times))
        self.assertEqual(timeline[0]["event"], "LOGIN_FAILED")

    def test_password_guessing_is_flagged(self):
        findings = find_suspicious(self.load("incident.log"))
        titles = [finding["finding"] for finding in findings]
        self.assertTrue(any("password guessing" in title for title in titles))

    def test_success_after_failures_is_flagged(self):
        findings = find_suspicious(self.load("incident.log"))
        titles = [finding["finding"] for finding in findings]
        self.assertTrue(any("after" in title and "failed" in title
                            for title in titles))

    def test_sensitive_actions_are_flagged(self):
        findings = find_suspicious(self.load("incident.log"))
        titles = [finding["finding"] for finding in findings]
        self.assertTrue(any("PERMISSION_CHANGED" in title for title in titles))
        self.assertTrue(any("FILE_DELETED" in title for title in titles))

    def test_clean_log_has_no_findings(self):
        findings = find_suspicious(self.load("clean.log"))
        self.assertEqual(findings, [])

    def test_every_finding_has_evidence(self):
        findings = find_suspicious(self.load("incident.log"))
        for finding in findings:
            self.assertTrue(finding["evidence_lines"])


if __name__ == "__main__":
    unittest.main()
