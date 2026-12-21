"""Measured mass-and-balance ledger; positive X is aft of the design nose."""
import argparse
import csv
from math import isfinite
from pathlib import Path
from design import TARGET_CG_MM


def summarize(rows, target):
    if not isfinite(target):
        raise ValueError("Target station must be finite")
    if len({name for name, *_ in rows}) != len(rows):
        raise ValueError("Each component needs a unique name")
    if not rows or any(not isfinite(m) or not isfinite(x) or m <= 0
                       for _, m, x in rows):
        raise ValueError("Every component needs a positive mass and a finite station")
    mass = sum(m for _, m, _ in rows)
    moment = sum(m * x for _, m, x in rows)
    battery = next(((m, x) for name, m, x in rows if name == "battery"), None)
    if battery is None:
        raise ValueError("A row named battery is required")
    pack_mass, pack_x = battery
    return mass, moment / mass, pack_x + (target * mass - moment) / pack_mass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("--target-mm", type=float, default=TARGET_CG_MM)
    parser.add_argument("--battery-range-mm", type=float, nargs=2,
                        metavar=("FORWARD", "AFT"),
                        help="Measure the range with all installed hardware and restraints")
    a = parser.parse_args()
    with a.ledger.open(newline="") as f:
        rows = [(r["component"].strip(), float(r["mass_g"]), float(r["x_mm"]))
                for r in csv.DictReader(f)]
    mass, cg, required = summarize(rows, a.target_mm)
    print(f"Total {mass:.2f} g; CG X={cg:.2f} mm")
    print(f"Battery center required for target X={a.target_mm:.2f} mm: {required:.2f} mm")
    if a.battery_range_mm:
        lo, hi = a.battery_range_mm
        if not (isfinite(lo) and isfinite(hi) and lo <= hi):
            parser.error("Battery range must be finite and ordered from forward to aft")
        if not lo <= required <= hi:
            print("Outside measured installation range. Revisit the layout before proceeding.")
            return 2
        print("Inside the entered range; this is a balance calculation, not a flight check.")
    else:
        print("Battery travel not checked; enter the measured range to verify fit.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
