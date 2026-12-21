# Kestrel528 R5 · flat-face prototype

**[Open the interactive 3D viewer](https://merlinhof.github.io/kestrel524/)** · [Standalone HTML](docs/index.html) for offline inspection. Surface → **X-ray** or **Wireframe** reveals the modeled details; Lift hatch exposes the center bay. Neither mode depicts slicer-generated infill. R4 was 568 mm and the panels fit only when tilted, not on their root faces. R5 is 528 mm and needs no tilt.

## A1 Mini geometry check

| Parts | Supplied build orientation X × Y × Z (mm) |
| --- | ---: |
| Center, flat belly down | 169.90 × 176.00 × 30.10 |
| Both wing panels, flat root down | 32.80 × 153.48 × 176.00 |
| Both elevons | 13.18 × 60.76 × 125.00 |
| Hatch | 4.12 × 80.30 × 75.30 |
| Motor mount | 22.79 × 22.80 × 5.80 |
| Rounded grip | 38.00 × 12.00 × 13.68 |
| Both horns | 12.12 × 15.10 × 2.00 |

All ten individual print files fit the nominal 180 mm cube with planar contact in their supplied orientation. The center has just 2 mm on either side along its widest bed dimension, and the wings have 4 mm of vertical clearance. Bambu Studio and a physical print were not tested. Check the brim, exclusion zones, first-layer adhesion, and supports. The assembly file is not a print layout.

The center shell has an open bay, solid load paths around the root sockets and two modeled rails joined to the bay floor. The rails are not equivalent to four independent wing spars. The wings have four modeled relief slots intended to guide the slicer’s walls. Inspect the sliced toolpaths rather than assuming either part is hollow or solid. The CAD solid volume is not a realistic print mass with sparse infill. The battery and servo envelopes still clear in the geometry checks; use the actual hardware measurements before printing. The grip preserves its mounting footprint and has a rounded profile and filleted edges.

### Balancing marks

The pair of belly dimples at 86 mm aft of the nose represents one provisional fore-aft balance station; support those two points symmetrically with the completed, battery-installed aircraft. The left/right balance target is the centerline, not another fore-aft CG. A separate forward dimple is a centerline reference, so there is no need to add a second pair of CG notches. The position is a modeled starting point, not a flight-tested setting.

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

## Geometry, stability and endurance

The shorter span is an explicit tradeoff for flat-root printing. The same swept, tapered, reflexed family is re-lofted at 528 mm, with 5.80 dm² projected area and aspect ratio 4.80. The electronics bay stays the same size, rather than assuming a larger battery will fit a smaller compartment. The wings already rise: 2.5° of basic dihedral plus a smooth 17 mm tip-rise contribution, giving about 25 mm of upward displacement from seam to tip before section twist and thickness. Compare the front view. Dihedral helps roll response to sideslip; it does not ensure pitch, yaw or gust stability. A linear vortex-lattice calculation gives a neutral point near 93 mm and a modeled static margin of about 6% MAC at the 86 mm mark. It does not predict dynamic modes, stall or gust response. Compared with R4 at equal lift and mass, the R5 calculation shows about 9% greater induced drag and 15% lower root bending moment per unit lift.

The retained family transitions from 12.5% thickness at the root to 11.5% outboard, with 0.9% aft reflex and nominal washout. The R4 section sensitivity data in **evidence/** is still useful as background, not validation of the R5 complete wing or rough 3D-printed surfaces.

At an assumed 320 g all-up, sea-level density and CL 0.55, a back-of-envelope power calculation puts cruise near 46 km/h and draws roughly 8–10 W under two assumed profile/parasitic drag cases, with illustrative 55% propulsive efficiency and 1.5 W overhead. Using 80% of pack energy, 1 h would require roughly 10–13 Wh rated and 2 h roughly 20–25 Wh. These are sensitivity estimates, not measured endurance or a battery recommendation; a heavier battery invalidates the 320 g assumption. Prove actual print mass, joint strength, CG, trim, power draw and pack fit before relying on any endurance figure. This small print and untested toothpick joint are not a credible basis to promise one to two hours or wind stability.

## Rebuild and verify

Install **requirements.txt**, then run from the project root:
```sh
python source/build.py
python source/root_test.py
python source/pack.py
```
With VTK installed, run **source/verify.py** for geometry checks. With Playwright and Chromium, run **source/test_preview.py** for the offline viewer. Neither test qualifies the aircraft for flight.
