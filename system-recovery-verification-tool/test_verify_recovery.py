"""Simple tests for verify_recovery.py. Run: python3 -m unittest -v"""

import copy
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from verify_recovery import verify

BASE = Path(__file__).parent


class TestRecoveryVerification(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads((BASE / "manifest.json").read_text())
        self.temp_dir = tempfile.mkdtemp()
        self.root = Path(self.temp_dir) / "sample_system"
        shutil.copytree(BASE / "sample_system", self.root)

    def tearDown(self):
        shutil.rmtree(self.temp_dir)

    def test_good_recovery_passes(self):
        results = verify(self.root, self.manifest)
        self.assertTrue(all(result["passed"] for result in results))

    def test_changed_file_fails_hash_check(self):
        data_file = self.root / "data" / "records.txt"
        data_file.write_text(data_file.read_text() + "1004,active\n")
        results = verify(self.root, self.manifest)
        hash_result = [r for r in results
                       if r["check"] == "Hash matches: data/records.txt"][0]
        self.assertFalse(hash_result["passed"])

    def test_missing_file_fails(self):
        (self.root / "config" / "app.conf").unlink()
        results = verify(self.root, self.manifest)
        self.assertFalse(all(result["passed"] for result in results))

    def test_wrong_config_value_fails(self):
        manifest = copy.deepcopy(self.manifest)
        manifest["config_values"]["debug"] = "true"
        results = verify(self.root, manifest)
        debug_result = [r for r in results
                        if r["check"] == "Config value: debug"][0]
        self.assertFalse(debug_result["passed"])


if __name__ == "__main__":
    unittest.main()
