#!/usr/bin/env python3
"""One entry point for the existing Kestrel build and verification tools."""

import argparse
import os
from pathlib import Path
import shlex
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent

BUILD = (
    ("Generate CAD and print meshes", ("source/build.py",)),
    ("Check exported leading-edge geometry", ("source/check_nose.py",)),
    ("Check surface-normal shell thickness", ("source/check_shell.py",)),
    ("Generate fit fixtures", ("source/fixtures.py",)),
    ("Verify geometry and clearances", ("source/verify.py",)),
    ("Package 3MF and offline viewer", ("source/pack.py",)),
    ("Audit the print envelope", ("source/bed.py",)),
    ("Regenerate technical drawing", ("source/drawing.py",)),
)
ANALYSIS = (
    ("Run current wing study", ("source/wing_study.py",)),
    ("Run existing planform comparison", ("source/r13.py",)),
    ("Run existing energy study", ("source/endurance.py",)),
    ("Summarize reference balance ledger", ("source/balance.py", "evidence/reference-mass.csv")),
)
TESTS = (
    ("Run numerical regression tests", ("-m", "pytest", "-q", "source/test_aero.py",
     "source/test_balance.py", "source/test_linkage_reference.py", "source/test_optimization.py",
     "source/test_build_entry.py")),
    ("Verify offline browser preview", ("source/test_preview.py",)),
)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--analysis", action="store_true", help="also run the documented analysis scripts")
    parser.add_argument("--test", action="store_true", help="also run regression and browser tests")
    parser.add_argument("--all", action="store_true", help="include analysis and tests")
    parser.add_argument("--dry-run", action="store_true", help="list the steps without changing any files")
    args = parser.parse_args(argv)
    steps = BUILD + (ANALYSIS if args.analysis or args.all else ()) + (TESTS if args.test or args.all else ())
    env = os.environ.copy()
    env.setdefault("OPENBLAS_NUM_THREADS", "1")
    env.setdefault("OMP_NUM_THREADS", "1")
    start = time.monotonic()
    for i, (name, command) in enumerate(steps, 1):
        print(f"\n[{i}/{len(steps)}] {name}", flush=True)
        cmd = [sys.executable, *command]
        if args.dry_run:
            print(shlex.join(cmd), flush=True)
            continue
        try:
            subprocess.run(cmd, cwd=ROOT, env=env, check=True)
        except subprocess.CalledProcessError as exc:
            print(f"\nBuild stopped: {name} (exit {exc.returncode}).", file=sys.stderr, flush=True)
            return exc.returncode if exc.returncode > 0 else 1
        except KeyboardInterrupt:
            print("\nBuild interrupted.", file=sys.stderr, flush=True)
            return 130
    if not args.dry_run:
        print(f"\nCompleted {len(steps)} steps in {time.monotonic() - start:.1f}s.", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
