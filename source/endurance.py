"""Cruise screening for the 620 mm tooling. Run from repository root."""
from itertools import product
from study_620 import write



def endurance():
    """Compare five section laws at fixed geometry and mass with two transition models."""
    from optimize import (ANALYTIC, Candidate, Section, evaluate, polar_table,
                          MASS_G, TRANSITIONS, trimmed_power, lattice, LIFT_CASES)
    from design import current_wing
    sections = [Section(name, None, True) for name in ANALYTIC]
    tables = {s.name: polar_table(s, True) for s in sections}
    base = tables["R10"]  # Historical name of the current printed section law.
    rows = [evaluate(Candidate(s), tables[s.name], base, 42, 8) for s in sections]
    write("r17-sections.csv", rows)
    wing = current_wing()
    grid = lattice(wing, 42, 8)
    rows = []
    for case, cl in product(TRANSITIONS, LIFT_CASES):
        power, coverage, trim = trimmed_power(wing, grid, cl, MASS_G, base, base, case)
        for wh in (36, 46, 46.8):
            # Hold pack mass fixed to isolate capacity. Allow 2 Wh for other phases.
            available = .8 * wh - 2
            rows.append(dict(transition=case, cl=cl, coverage=coverage,
                             alpha=trim["alpha"], trim_deg=trim["up"],
                             pack_wh=wh, watts=power, cruise_min=60*available/power,
                             three_hour_ceiling_w=available/3))
    write("r17-energy.csv", rows)


if __name__ == "__main__":
    endurance()
