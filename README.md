# Kestrel524 R3 · spar-free prototype

**[Open the interactive 3D viewer](https://merlinhof.github.io/kestrel524/)** · [Download the standalone HTML](docs/index.html) for offline inspection. The live preview publishes from `main:/docs`. After changing the model, regenerate the viewer with `python source/pack.py` and commit the updated HTML with the geometry. Use
**Explode** to see three gold toothpick gauges per wing. The files are a
geometrically checked prototype, not a flight release.

## What to print

| Main piece | Supplied build orientation (X × Y × Z, mm) |
| --- | ---: |
| 01_center | 169.62 × 174.00 × 30.10 |
| left_panel | 39.64 × 153.41 × 175.00 |
| right_panel | 39.64 × 153.41 × 175.00 |

Import the individual files from **3MF/** or **STL/** (not both). The 3MFs
contain geometry, not slicer settings. Small parts are separate; the
**Assembly_reference.3mf** is for inspection only. The three main pieces
fit the A1 Mini's nominal 180 × 180 × 180 mm volume. Confirm the brim,
purge line and support footprints in Bambu Studio: the center only has
3 mm per side along its widest bed dimension, and the wings only have
5 mm of Z headroom. Don't scale parts to get around a slicer warning.

Print **fit/left_root_fit.stl** first to check socket fit and perimeter paths.
The wing remains upright on its root face. Inspect the rounded tip and the
first layers around the dowel sockets. For this structural prototype, don't
drop to single-bead webs or zero infill by default. Keep the paired web
paths and the previous 2.5% aligned rectilinear wing-infill profile as a
slicing starting point, not a strength rating. Inspect the socket walls
and material linking them to the skin; a visually good short coupon
does not exercise the whole joint.

## Root joint

No carbon tube and no old tube channel. Each root has **three
structural toothpicks** in a triangular pattern, plus a bonded mating
face. Do not rely on the toothpicks alone with a dry seam. The sockets
are nominally 2.50 mm on the round portion, 16 mm deep into each half.
The golden references are straight 2 × 30 mm gauges, not printed parts
or size guarantees for actual toothpicks. Measure the actual wood,
check for taper and splits, and dry-fit both sides before gluing. A
pick that only contacts at the tip or bottoms out before the faces
close is a poor fit.

The digital checks cover clearances, not bending strength. The likely
weak points are wood splitting, the socket perimeter peeling away from
the skin, and a root-face bond opening under bending or torsion. Use
a spare full joint made with the same material, toolpaths, adhesive,
and cure to check bending and torsion; don't infer load capacity from
how a coupon feels in your hand. No physical load test, slicing, printing,
or flight testing was done for this revision.

The teal elevons mount with a flexible upper hinge. The gold control horns
bond to the moving surfaces only. Confirm attachment and clearance with the
actual hardware; the preview slider checks geometry, not usable travel.
Mount and retain the battery independently of the hatch.

## Why this airfoil

The printed main section keeps the 12.5% thickness law and 0.9% aft
reflex. The rounded tip, sweep and washout are carried over from R2.
The planar wing area is 5.626 dm² and span 524 mm.

**evidence/section-screen.csv** compares 16 reflex/thickness combinations
at representative section Reynolds numbers of 60k, 80k and 100k;
three lift coefficients (0.30, 0.45, 0.60) and two transition assumptions
(Ncrit 3 and 7) for 288 operating points. This is a NeuralFoil prediction
with a representative 100 mm chord, not a textured printed surface or a
complete-wing simulation. The retained section averaged section CD
0.01888. The lowest modeled drag in this grid was 0.01800 (10.5% thickness
law, 0.6% reflex), about 0.00088 lower. This is section drag, not total
aircraft drag. The thinner section would reduce socket and bending depth;
it was not adopted for the toothpick joint on the basis of that small
modelled gain. The wing's inviscid induced-drag estimate is separately
logged in **evidence/aero.txt**; it cannot measure profile drag or stall.

This is a defensible compromise, **not a proven optimum**. The printed
surface, trim and actual cruise weight need measurements before making
that claim. Wind-tunnel context: [UIUC Low-Speed Airfoil Tests](https://m-selig.ae.illinois.edu/uiuc_lsat.html).

## Handoff and regeneration

Keep this folder together. The preview has no CDN or network dependency.

1. With Python 3.12, install **requirements.txt**, preferably in a fresh venv.
2. Run `python source/build.py` from the package root. **build.py** owns the
   parametric geometry, joint locations and exports; **aero.py** defines the
   airfoil/wing and inviscid model. The six gauge cylinders exist only in the
   intermediate preview scene.
3. Run `python source/root_test.py` for the fit coupon.
4. Run `python source/pack.py` for individual 3MFs, the inspection assembly,
   and self-contained HTML in `docs/index.html`. **source/template** is the editable HTML shell.
5. For optional analysis, install **requirements-analysis.txt**. Run
   `python source/verify.py` for geometric checks and
   `python source/screen_airfoil.py` to recreate the section comparison.
   Run `python source/wing_study.py` for the inviscid wing comparison.

This repository contains the original parametric source, geometry exports, and inspection assets as individual files. Intermediate GLBs are
regenerated by step 2 rather than stored twice in the archive.
