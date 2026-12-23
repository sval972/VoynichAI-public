"""Regression checks for the E030 command. Never modify the distributed files."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import replicate


class ReplicationTests(unittest.TestCase):
    def test_reference_errors_exit_nonzero(self):
        root = replicate.ROOT
        rows = (root / "data/positions.csv").read_text(encoding="utf8").splitlines()
        with tempfile.TemporaryDirectory(dir=root) as tmp:
            work = Path(tmp)
            for name in ("replicate.py", "src/statistics/positional_inventory.py", "corpus/IT.jsonl"):
                path = work / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes((root / name).read_bytes())
            (work / "data").mkdir()
            for fixture, message in [
                (rows[:1], "Missing or unexpected"),
                (rows[:-1], "Missing or unexpected"),
                (rows + rows[1:2], "Duplicate reference"),
                ([line.replace("IT,m,391,", "IT,m,392,") for line in rows], "IT m expected"),
            ]:
                with self.subTest(message=message, size=len(fixture)):
                    (work / "data/positions.csv").write_text("\n".join(fixture), encoding="utf8")
                    proc = subprocess.run([sys.executable, "-B", "replicate.py"], cwd=work,
                                          capture_output=True, text=True)
                    self.assertNotEqual(proc.returncode, 0)
                    self.assertIn(message, proc.stderr)
                    self.assertNotIn("PASS", proc.stdout)

    def test_bad_samples_and_units(self):
        row = {"unit": "m"}
        for lines, units, message in [(1574, [], "locations"), (1575, [], "one unit"),
                                       (1575, [row, row], "one unit")]:
            result = {"loci": lines, "tokens": 14251, "units": units}
            with patch.object(replicate, "calculate", return_value=result):
                with self.assertRaisesRegex(ValueError, message):
                    replicate.verify()

    def test_missing_tokens(self):
        with tempfile.TemporaryDirectory(dir=replicate.ROOT) as tmp:
            path = Path(tmp) / "corpus/IT.jsonl"
            path.parent.mkdir()
            path.write_text(json.dumps(dict(source_id="IT", split="train",
                                            line_analysis_eligible=True, strict_tokens=None)))
            with patch.object(replicate, "ROOT", Path(tmp)):
                with self.assertRaisesRegex(ValueError, "strict tokens"):
                    list(replicate.readings("IT"))
