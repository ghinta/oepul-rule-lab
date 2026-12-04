import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


PACKAGE = Path(__file__).resolve().parents[1] / "adaptations" / "opus-2026"


class ReviewedReplayTests(unittest.TestCase):
    def assert_rejected(self, change, reason):
        with tempfile.TemporaryDirectory() as directory:
            fixtures = Path(directory)
            suite = json.loads((PACKAGE / "tests" / "o6_10.json").read_text())
            if change is not None:
                change(suite["cases"])
                (fixtures / "o6_10.json").write_text(json.dumps(suite))
            report = fixtures / "result.json"
            command = [sys.executable, str(PACKAGE / "tools" / "replay.py"),
                       "--opa", str(fixtures / "unused-opa"), "--fixtures", directory,
                       "--output", str(report)]
            if change is not None:
                command.extend(["--measure", "o6_10"])
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(reason, result.stderr)
            self.assertFalse(report.exists())

    def test_missing_measures(self):
        self.assert_rejected(None, "Fixture inventory differs")

    def test_empty_suite(self):
        self.assert_rejected(list.clear, "Case inventory differs")

    def test_missing_case(self):
        self.assert_rejected(list.pop, "Case inventory differs")

    def test_duplicate_case(self):
        def duplicate(cases):
            cases[-1] = cases[0]
        self.assert_rejected(duplicate, "Case inventory differs")

    def test_empty_expectations(self):
        self.assert_rejected(lambda cases: cases[0]["expectations"].clear(), "Missing expectations")
