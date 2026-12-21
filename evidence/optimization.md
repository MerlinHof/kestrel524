# Kestrel R10: section and wing comparison

**Question.** Does a different section or wing shape show a robust benefit at the same
528 mm span, current inboard envelope, modeled equipment and wing loading?

**Baseline and constraints.** The aerodynamic analysis uses the joined exterior.
No seam, socket, pin, print split or cap appears in the flow model. The inherited
fixed center CG and modeled masses are comparison conditions, not measurements.
Every candidate keeps the same span and projected chord distribution; roll and yaw
derivatives are sign checks in the linear lattice, not gust or handling predictions.
The 3-D search moves the outer stations' effective quarter-chord sweep by −4°, 0°,
or +4° from R10, tests 1°, 2.5°, or 4° dihedral, 0, 14, or 21 mm added tip rise, and
0.8°, 2.2°, or 3.6° washout using the generator's as-defined station reference.
It holds the current central bay geometry and blends alternative mean lines into
the outer panel. CAD and structural feasibility of alternatives is **not** assumed.

## Result: retain R10 as the production geometry

The run sampled **2,784 polar points** and **1,377 3-D configurations**. Of 310
eligible coarse configurations, the shortlist (including baseline and controls)
sent 50 designs to 32×8 and 13 to the final resolution series. The tabulated
medium and fine datasets include some overlapping rows at 32×8 by design.

| Candidate | Sweep shift | Dihedral | Tip rise | Washout | Smooth / early W | Static margin | Final trim change |
|---|---:|---:|---:|---:|---:|---:|---:|
| R10 baseline | 0° | 2.5° | 14 mm | 2.2° | 7.99 / 12.46 | 5.34% | −0.20° |
| NACA 0012-derived outer section | 0° | 2.5° | 21 mm | 2.2° | 7.86 / 12.42 | 5.15% | −0.11° |
| Lower-reflex Kestrel | 0° | 2.5° | 21 mm | 2.2° | 7.91 / 12.39 | 5.12% | −0.16° |
| Eppler 184-derived outer section | 0° | 1° | 21 mm | 3.6° | 7.94 / 12.25 | 5.53% | −0.73° |
| MH 62-derived outer section | −4° | 1° | 21 mm | 3.6° | 7.77 / 12.22 | 2.23% | −0.57° |

The NACA 0012-derived design was the best converged alternative by average
estimated watts, **0.79%** better than R10. The lower-reflex Kestrel used slightly
less power in early transition, at the cost of a small smooth-case increase
relative to the symmetric candidate. Eppler 184 is interesting but did not meet
the trim-convergence criterion. The numerically cheapest MH 62 variant failed
both the common-CG margin and trim-convergence criteria. No candidate earned a
geometry change. The shortlist favors the existing sweep and often 21 mm tip rise,
but doesn't justify increasing tip rise from 14 mm to 21 mm in isolation. In
particular, added tip rise and dihedral can trade off in a linear model without
establishing which feels better in turbulence.

**Independent check.** At Re ≈100k, the native E387 prediction underestimated
clean wind-tunnel drag by a mean absolute ΔCd of **0.00958** across five measured
cruise-range points, and by a mean absolute **0.00254** across five tripped
points (including one slight overprediction). The measured modes and exact trip locations
are specified in the [UIUC/NREL report](https://m-selig.ae.illinois.edu/pubs/SeligMcGranahan-2004-NREL-SR-500-34515-SixNRLAirfoils.pdf).
This is a sanity check on one known section, not an uncertainty interval for every
candidate and not R10 tunnel data. It does show why a sub-1% modeled power gap is
not enough evidence for a new production wing. Reproduce the comparison with
`python source/validate_polars.py --download`.

**Mass sensitivity.** For the R10 starting configuration and a 150 g / nominal
36 Wh pack, the two study cases give 216 and 139 minutes of modeled level cruise
with a 20% energy reserve. Adding 15 g at the same CG and energy brings them to
206 and 132 minutes. These are not flight-time promises, and don't supersede the
separate conservative R10 planning numbers. See the sensitivity CSV for the
larger hypothetical packs; it does not assert that they fit.

## Reproduce

From the repository root, use Python 3.12:

```sh
python -m pip install -r requirements-analysis.txt
OPENBLAS_NUM_THREADS=1 python source/optimize.py --download --out evidence
```

On Windows, set OPENBLAS_NUM_THREADS=1 in the command prompt before running Python.
The network is needed only for the first full run. Twelve externally sourced sections
are fetched from the [UIUC Airfoil Coordinate Database](https://m-selig.ae.illinois.edu/ads/coord_database.html)
with exact SHA-256 checks; their source files are not redistributed here. The other
five are generated locally. See the [UIUC flying-wing XFOIL data](https://m-selig.ae.illinois.edu/flyingWingAfs/)
for independent coverage of other sections and regimes. The smoke mode uses only
locally defined controls, so CI does not depend on UIUC availability.

- Analytic controls: R10, less/more R10 reflex, symmetric NACA 0012 and cambered NACA 2412.
- Tailless/low-moment candidates: MH 45/60/61/62, Eppler 184/186, EH 2.0/12 and S5010.
- Low-Reynolds-number comparisons: SD7003, E387, AG35 and RG15.
- Native sections serve as 2-D controls; the wing study uses comparable thickness
  and finite trailing edges, not the thin, sharp native profiles off the database.
  NACA analytic controls retain their closed theoretical trailing edges in the polar.
- [NeuralFoil](https://github.com/peterdsharpe/NeuralFoil) gives section polars over
  Re 45k–165k, using first rising lift crossings across the angle sweep. The early
  case forces transition by 15% chord on each surface and uses lower Ncrit.
  This is a roughness **sensitivity proxy**, not a calibrated model of printed PLA.
- A horseshoe-vortex lattice solves trim at a common CG. It reuses the geometry
  factorization for several aircraft CL values. The strip mean lines affect trim;
  section profile drag is integrated over the local strip loads. The section CM
  column is diagnostic: it is not also added to lattice moment, which would
  double-count camber in this model. Real viscous flap effectiveness, separation,
  propwash, deformation, hinge gaps and drag from the centerbody are not resolved.
- For each finish, the score uses the lowest supported modeled cruise power across
  aircraft CL 0.36, 0.44, 0.52 and 0.60, with stated finish-specific electrical
  efficiency, auxiliary loads and airframe drag allowance. Out-of-domain or
  low-confidence strip areas are tracked; a 91% coverage threshold prevents a
  result based mostly on extrapolation. Estimates are for comparative screening,
  not a target for real-world range or endurance.
- Screening requires 4–10% static margin, the expected small-sideslip derivative
  signs, at most 5° trim and 11° incidence in the considered cruise condition.
  The coarse pass nominates variants, not winners. The final grids compare
  42×8 and 58×12 (span panels per half and chord panels, approximately);
  allowed changes are 0.30° trim, 0.5 static-margin percentage point and 2.5% power
  score. A promotion threshold of 5% average power saving, no loss in either
  finish and convergence are deliberately stricter than picking the smallest number.
- The battery sweep couples usable energy to mass at a fixed nominal Wh/g and
  separately adds 15 g equipment. It assumes the target CG can be maintained.
  No battery fit, restraint, pack current limit or usable energy has been validated
  by that sweep; the measured balance ledger still applies.

Read the raw results in [section-comparison.csv](section-comparison.csv),
[wing-screen.csv](wing-screen.csv), [wing-refinement.csv](wing-refinement.csv),
[wing-final.csv](wing-final.csv) and [mass-power-sensitivity.csv](mass-power-sensitivity.csv).
Nothing here establishes a universal optimum, stall speed, gust tolerance or flight
readiness. Do not copy a trim prediction into a transmitter as a setting.
