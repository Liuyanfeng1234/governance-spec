#!/usr/bin/env python3
"""Contract for the local validator runner."""
from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "tests" / "run_all.py"


class RunAllTest(unittest.TestCase):
    def test_timeout_is_a_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "validate_slow.py").write_text(
                "import time\ntime.sleep(5)\n", encoding="utf-8"
            )
            proc = subprocess.run(
                [sys.executable, str(RUNNER), "--dir", tmp, "--timeout", "0.3"],
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
            )
            self.assertEqual(proc.returncode, 1, proc.stdout)
            self.assertIn("TIMEOUT validate_slow.py", proc.stdout)

    def test_no_validators_is_exit_two(self):
        with tempfile.TemporaryDirectory() as tmp:
            proc = subprocess.run(
                [sys.executable, str(RUNNER), "--dir", tmp],
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
            )
            self.assertEqual(proc.returncode, 2, proc.stdout)


if __name__ == "__main__":
    unittest.main()
