#!/usr/bin/env python3
"""Run every tests/validate_*.py in a directory.

Usage: python3 tests/run_all.py [--dir DIR]
Exit 0 when every validator exits 0; 1 when any fails; 2 when none is found.
This runner adds no CI; it is a local convenience over the two validators.
"""
from __future__ import annotations

import argparse
import math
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
    parser.add_argument(
        "--timeout",
        type=float,
        default=120.0,
        help="seconds allowed per validator (default: 120)",
    )
    args = parser.parse_args(argv)
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error("--timeout must be a finite number greater than 0")

    scripts = sorted(p for p in Path(args.dir).glob("validate_*.py") if p.is_file())
    if not scripts:
        print("no validate_*.py found in %s" % args.dir)
        return 2

    failed = 0
    for script in scripts:
        print("== %s" % script.name)
        try:
            result = subprocess.run([sys.executable, str(script)], timeout=args.timeout)
        except subprocess.TimeoutExpired:
            print("TIMEOUT %s after %.1fs" % (script.name, args.timeout))
            failed += 1
            continue
        if result.returncode != 0:
            failed += 1

    print("%d validator(s), %d failed" % (len(scripts), failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
