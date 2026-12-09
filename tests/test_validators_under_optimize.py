#!/usr/bin/env python3
"""Validators must not depend on assert statements.

``python -O`` strips ``assert``: a validator made only of asserts would exit 0
without validating. These tests mutate one fixture case and run the validator
under ``-O``; each must still fail.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DUPLICATE = "validate_duplicate_key_rejection_v1.py"
MULTIVALUE = "validate_multivalue_canonicalization_v1.py"


class OptimizedModeTest(unittest.TestCase):
    def _copy(self) -> Path:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        shutil.copytree(ROOT / "tests", tmp / "tests", ignore=shutil.ignore_patterns("test_*"))
        shutil.copytree(ROOT / "fixtures", tmp / "fixtures")
        return tmp

    def _run(self, root: Path, name: str, *flags: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, *flags, str(root / "tests" / name)],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        )

    def test_unmodified_corpus_passes_under_optimize(self):
        root = self._copy()
        self.assertEqual(self._run(root, DUPLICATE, "-O").returncode, 0)
        self.assertEqual(self._run(root, MULTIVALUE, "-O").returncode, 0)

    def test_bad_manifest_schema_still_fails_under_optimize(self):
        for name, path, schema in (
            (DUPLICATE, "duplicate_key_rejection_v1", "duplicate-key-rejection/v1"),
            (MULTIVALUE, "multivalue_canonicalization_v1", "multivalue-canonicalization/v1"),
        ):
            with self.subTest(validator=name):
                root = self._copy()
                manifest = root / "fixtures" / path / "manifest.json"
                data = json.loads(manifest.read_text(encoding="utf-8"))
                data["schema"] = "not-" + schema
                manifest.write_text(json.dumps(data), encoding="utf-8")
                proc = self._run(root, name, "-O")
                self.assertNotEqual(proc.returncode, 0, proc.stdout)
                self.assertIn("AssertionError", proc.stdout)

    def test_lost_duplicate_still_fails_under_optimize(self):
        root = self._copy()
        (root / "fixtures" / "duplicate_key_rejection_v1" / "cases" / "direct_duplicate.json").write_text(
            '{"role": "user"}', encoding="utf-8"
        )
        proc = self._run(root, DUPLICATE, "-O")
        self.assertNotEqual(proc.returncode, 0, proc.stdout)
        self.assertIn("AssertionError", proc.stdout)

    def test_equal_order_digests_still_fail_under_optimize(self):
        root = self._copy()
        case = root / "fixtures" / "multivalue_canonicalization_v1" / "cases" / "order_is_semantic.json"
        data = json.loads(case.read_text(encoding="utf-8"))
        data["input_b"] = data["input_a"]
        case.write_text(json.dumps(data), encoding="utf-8")
        proc = self._run(root, MULTIVALUE, "-O")
        self.assertNotEqual(proc.returncode, 0, proc.stdout)
        self.assertIn("AssertionError", proc.stdout)


if __name__ == "__main__":
    unittest.main()
