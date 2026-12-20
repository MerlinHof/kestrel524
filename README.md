# Kestrel568 R4 · extended-span prototype

**[Open the interactive 3D viewer](https://merlinhof.github.io/kestrel524/)** · [Download the standalone HTML](docs/index.html) for offline inspection. The live preview publishes from `main:/docs`. After changing the model, regenerate the viewer with `python source/pack.py` and commit the updated HTML with the geometry. Use
**Explode** to see three gold toothpick gauges per wing. The files are a
geometrically checked prototype, not a flight release.

## What to print

| Main piece | Supplied build orientation (X × Y × Z, mm) |
| --- | ---: |
| 01_center | 169.90 × 176.00 × 30.10 |
| left_panel | 116.84 × 159.31 × 169.93 |
| right_panel | 116.84 × 159.31 × 169.93 |

Import the individual files from **3MF/** or **STL/** (not both). The 3MFs
contain geometry, not slicer settings. Small parts are separate; the
**Assembly_reference.3mf** is for inspection only. The three main pieces
fit the A1 Mini's nominal 180 × 180 × 180 mm volume. Confirm the brim,
purge line and support footprints in Bambu Studio: the center only has
2 mm per side along its widest bed dimension, and the wings only have
10 mm of Z headroom. Don't scale parts to get around a slicer warning.

Print **fit/left_root_fit.stl** first to check socket fit and perimeter paths.
R4 wing exports are tilted 41° in the plate-X/build-Z plane. The fit coupon is upright and only checks local geometry. The actual wing requires suitable supports and an adhesion strategy; mesh envelope alone does not establish slicer fit. Inspect the rounded tip and the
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

R4 is not a scale-up: the bay, pockets, and motor rail geometry are retained. The center is 176 mm wide (+2 mm); each panel is 196 mm long in span (+21 mm). The swept and tapered outboard shape was re-lofted, with a shallower 17 mm tip rise and separate longer elevons. The seam lies at ±88 mm; the elevon begins at ±93 mm to allow one uninterrupted tape hinge and avoid cutting through the center. The bonded outline remains continuous.

| Quantity | R3 | R4 |
| --- | ---: | ---: |
| Span | 524 mm | 568 mm |
| Projected area | 5.626 dm² | 6.140 dm² |
| Aspect ratio | 4.88 | 5.25 |
| Induced drag coefficient at CL 0.45 | 0.01301 | 0.01214 |
| Modeled speed at CL 0.45, 240 g, sea level | 44.4 km/h | 42.5 km/h |
| Modeled seam bending moment per unit aircraft lift at CL 0.45 | 19.86 mm | 23.65 mm |

At equal mass and lift coefficient, the new seam sees **about 19% more bending moment**. The unchanged toothpick-and-bond joint has no demonstrated margin for that load. Do not treat this geometry as flight-qualified.

The root retains the 12.5% thickness law around the sockets, blending into an 11.5% outer section with 0.9% aft reflex.

**evidence/section-screen.csv** compares 16 reflex/thickness combinations
at representative section Reynolds numbers of 50k, 65k, 80k and 100k;
three lift coefficients (0.30, 0.45, 0.60) and two transition assumptions
(Ncrit 3 and 7) for 384 operating points. This is a NeuralFoil prediction
with a representative 100 mm chord, not a textured printed surface or a
complete-wing simulation. The 11.5% / 0.9% outer section averaged CD
0.01930 versus 0.01971 for 12.5% / 0.9%. The thinner setting was adopted
outboard only to preserve the geometry near the sockets.