# R15 · Static design checks

**Purpose.** Compare holes in the 0.42 mm diagonal webs, trace joint loads into the shell and quantify the mass penalty. This is a linear screening study. No physical load test, flight test or material characterization has been performed. The numbers below are conditional on the assumptions.

## Load path

The reference case scales the CL 0.52 spanwise lift distribution from the 42 × 8 vortex lattice to three times the weight of a 360 g aircraft. The center is fixed. The model omits inertia relief and asymmetry. The integral of outboard lift gives transverse shear. Its first moment about each cut gives bending moment.

| Station | Half-wing shear | Bending moment |
|---|---:|---:|
| Center | 5.297 N | 0.688 N·m |
| Outboard seam at 155 mm | 2.106 N | 0.130 N·m |

The center seam sees 5.3 times the bending moment of the outer seam. Carry the bending couple through the bonded upper and lower skin perimeters and the shear through the web and end faces. The dowels align the parts and supplement the bond. No individual dowel, adhesive or screw allowable is assumed.

## How the web holes were chosen

1. The CAD generator finds potential openings between crossings of the ±45° grid. It reserves continuous material at the skins, keeps the solid end ribs, excludes the narrow elevons and clips nothing out of the hardpoints. The two diagonal families are mirror images. Some candidates are partly occupied by the separate hardpoints.
2. At 52 mirrored sites, the [solver](../source/structure.py) considers a solid web and a discrete set of elliptical openings. The local surrogate is a 21.21 mm wide rectangle with the center depth of the web. It uses constant-strain triangular plane-stress elements, bonded upper and lower edges and free side edges. Tangential displacement of the top edge produces a summed reaction. Stress and displacement scale to the applied force. The code checks mesh area and force equilibrium.
3. Two idealized shear paths 50 mm apart share lift shear and an independent 60 N·mm torque of the adverse sign. Resolving the combined force onto a 45° rib gives √2 × (V/2 + 60/50) N. This is a comparative loading assumption. Real load sharing depends on the surrounding skin and web network.
4. The design budgets are 0.070 mm relative slip, 6 MPa area-weighted 99th percentile von Mises stress and a stiffness ratio of at least 0.20 + 0.20 × V/Vroot relative to an intact web. These are engineering choices for ranking. They are not material limits. Isotropic E = 2 GPa and ν = 0.35 are sensitivity inputs. The printer, layer direction, temperature and filament can change them substantially.
5. The search ranks feasible holes by removed volume. It repeats the largest passing option at 0.375 mm nominal mesh spacing after a 0.75 mm first pass, stepping down in size if required. Seven first-pass choices missed the finer stiffness screen. The final set has zero misses. The largest stiffness change was 6.53%. Maximum refined slip was 0.0633 mm, maximum stress percentile 4.35 MPa and highest individual element stress 6.22 MPa. Rail corners make single-element peaks mesh sensitive.

[430 candidate rows](r15-webs.csv) · [52 refined cases](r15-refinement.csv) · [Load output](r15-loads.txt)

The lightest option is selected from the considered shapes at each site. This is not a global minimum-mass proof. Local web stiffness ranges from roughly 23% to 50% of the solid reference. That reduction matters even though the skins dominate the global bending calculation.

## Whole-wing checks

The [beam calculation](../source/load_cases.py) slices the actual fixed center and outer panel meshes. Signed polygon integrals preserve voids. The calculation uses nominal bending stress M c/I and integrates M/(EI) with a 270 mm endpoint. It includes lift beyond that endpoint. The hatch, movable surfaces and grip provide no section stiffness. The [graded](r15-graded.csv) and [solid](r15-solid.csv) outputs use 2 mm spacing with an independent 1 mm run in the log. Perfect bonding and linear elasticity exclude joint compliance, shear deformation, buckling, delamination, impacts and fatigue.

The [torsion check](r15-torsion.csv) treats the closed forward skin from Y = 93 to 269 mm as a single ideal thin-walled cell. Under 60 N·mm constant torque it gives approximately 0.121° twist over that segment. It ignores the open equipment bay, control surfaces, seam compliance and internal multi-cell interaction. The same skin model applies to both web designs. See [MIT thin-walled closed section notes](https://ocw.mit.edu/courses/16-20-structural-mechanics-fall-2002/a58ea050460c29f7389ff55e084521ed_ho3.pdf).

## Joint details and physical validation

The blind ends overlap 0.42 mm transverse ribs. The [export checks](clearances.txt) probe a strip 4 mm from each socket center through the end into the rib and check the annular wall, pilot, stop and pin clearance. The nominal 0.86 mm tube waist allows two 0.42 mm beads. Confirm actual paths, especially where those walls meet the 2.5 mm transitions. The isolated nine sleeves weigh about 7.16 g before intersections, versus 7.24 g for the shorter R14 cylinders. The integral transverse ribs and belly supports are additional material.

For a physical comparison, use matching filament, orientation, slicer settings, pin stock and adhesive. Weigh both specimens. Fixture an unpowered spare at the center, with no live battery or propeller. Apply distributed loads incrementally through padded supports, measuring deflection, twist, cracking, joint slip and residual set after unloading. Compare the same stations against the solid control. Keep people clear of the failure path. Check motor screw seating and pullout on separate coupons. A destructive test on a spare and a flight-specific load envelope are still needed before claiming a strength margin.

## Reproduction

Run the README build first. Generate the solid control in a separate directory so it cannot overwrite the production exports.

```sh
root="$PWD"
control=$(mktemp -d)
(cd "$control" && python "$root/source/build.py" --solid-webs)
OPENBLAS_NUM_THREADS=1 python source/load_cases.py --solid "$control/layout.glb"
```

### R14 to R15 mass bridge

The four R14 fixed sections weighed 103.522 g in CAD. Filling their web openings gave 109.072 g. The corresponding R15 figures are 108.119 g and 111.505 g. Taking the difference between the two solid controls isolates the joint and support changes from the change in hole volume. The motor plate is separate.

| Modeled change | PLA mass delta |
|---|---:|
| Fixed sections before web openings, including the new end ribs and longer collars | +2.43 g |
| Material retained by the revised opening pattern | +2.16 g |
| Motor carrier | +0.86 g |
| Total from unrounded values | +5.46 g |

The 0.93 mm prototype waist with longer reinforced lands produced a 137.36 g print. Shortening the full-diameter lands to 2 mm at both ends and using a 0.86 mm waist brought the print to 136.49 g. Isolated collar volume follows the sum of the cylindrical and tapered annuli less the 28 mm deep bore. Individual features overlap, so the mass bridge uses Boolean-unioned sections. All values assume 1.24 g/cm³. Longer wood pins, adhesive uptake, slicer line widths and joints must be weighed separately.
