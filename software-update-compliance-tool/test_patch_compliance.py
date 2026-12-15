"""Simple tests for patch_compliance.py. Run: python3 -m unittest -v"""

import unittest
from datetime import date

from patch_compliance import decide, parse_version, version_is_current

POLICY = {"required_versions": {"Windows": "2026.12"}}
AS_OF = date(2026, 12, 15)


def device(version, deadline):
    return {
        "device_id": "LAPTOP-TEST",
        "user": "testuser",
        "platform": "Windows",
        "software_version": version,
        "update_deadline": deadline,
    }


class TestPatchCompliance(unittest.TestCase):
    def test_version_parsing(self):
        self.assertEqual(parse_version("2026.12.1"), (2026, 12, 1))
        self.assertIsNone(parse_version("unknown"))
        self.assertIsNone(parse_version(""))

    def test_version_comparison(self):
        self.assertTrue(version_is_current("2026.12", "2026.12"))
        self.assertTrue(version_is_current("2027.1", "2026.12"))
        self.assertFalse(version_is_current("2026.11", "2026.12"))

    def test_updated_device_is_compliant(self):
        result = decide(device("2026.12", "2026-12-20"), POLICY, AS_OF)
        self.assertEqual(result["status"], "COMPLIANT")

    def test_outdated_before_deadline_gets_notified(self):
        result = decide(device("2026.11", "2026-12-20"), POLICY, AS_OF)
        self.assertEqual(result["status"], "UPDATE_REQUIRED")
        self.assertIn("5 day(s) left", result["message"])

    def test_outdated_after_deadline_is_isolated(self):
        result = decide(device("2026.11", "2026-12-10"), POLICY, AS_OF)
        self.assertEqual(result["status"], "ISOLATE")
        self.assertIn("isolated", result["message"])

    def test_unknown_version_is_isolated(self):
        result = decide(device("unknown", "2026-12-20"), POLICY, AS_OF)
        self.assertEqual(result["status"], "ISOLATE")
        self.assertIn("cannot be proven", result["evidence"])


if __name__ == "__main__":
    unittest.main()
