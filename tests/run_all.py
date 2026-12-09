#!/usr/bin/env python3
"""Run every tests/validate_*.py in a directory.

Usage: python3 tests/run_all.py [--dir DIR]
Exit 0 when every validator exits 0; 1 when any fails; 2 when none is found.
This runner adds no CI; it is a local convenience over the two validators.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dir",
        default=str(Path(__file__).resolve().parent),
        help="directory containing validate_*.py (default: this tests/ dir)",
    )
    args = parser.parse_args(argv)

    scripts = sorted(Path(args.dir).glob("validate_*.py"))
    if not scripts:
        print("no validate_*.py found in %s" % args.dir)
        return 2

    failed = 0
    for script in scripts:
        print("== %s" % script.name)
        result = subprocess.run([sys.executable, str(script)])
        if result.returncode != 0:
            failed += 1

    print("%d validator(s), %d failed" % (len(scripts), failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
