# Kestrel 528 · R7

**A three-piece, hand-launched electric flying wing for the A1 mini.** The design goal is economical level flight with a nose camera, a removable 2S battery and enough control authority for a practical return and landing. R7 is a digital prototype. It has passed geometry checks. No physical print, load test, propulsion test or flight has been completed.

[Interactive aircraft](https://merlinhof.github.io/kestrel524/) · [Offline viewer](docs/index.html) · [Print files](3MF/) · [Fit samples](fit/) · [Test results](evidence/)

[![Full-span diagonal lattice, including the shallow ribs beneath the battery](docs/grid.png)](https://merlinhof.github.io/kestrel524/)

Select **Cutaway** to follow a single diagonal across a seam, then **Hardware** to see how the equipment fits. **Motor** and **Explode** reveal the keyed carrier and the red retaining pin. [Installed equipment view](docs/cutaway.png) · [Carrier detail](docs/mount.png)

Print one of each of the twelve individual files in [3MF](3MF/) or [STL](STL/). [Assembly_reference.3mf](Assembly_reference.3mf) preserves their flight positions. The hardware shapes in the viewer are clearance gauges.

## Design brief and limits

| Requirement | R7 solution | What still needs proof |
|---|---|---|
| Three equal lengths, flat print faces | 528 mm span split at ±88 mm, each part 176 mm tall | Bed exclusions, slicer paths, adhesion and support removal |
| Low mass with a continuous load path | One ±45° diamond grid, 14 mm axial pitch and six reinforced sockets | Layer adhesion, bending, torsion and fatigue |
| Useful equipment space | Contoured opening, closed belly, four internal strap anchors and separate servo covers | Actual connectors, cable bends, cooling and retention |
| Efficient cruise | 5.98 dm² projected area, 50 km/h study point at 368 g | Surface drag, trimmed speed, climb reserve and watts in flight |
| Three hours on two 21700 cells | Requires at most 9.6 W average on 28.8 usable Wh | Planning case needs 11.85 W. Three hours remains a stretch goal |
| Stable handling | Estimated 5.2% static margin, washout and raised tips | Stall progression, dynamic stability, launch and wind response |

### Shape before seams

Coordinates are in millimeters. X runs aft from the design nose, Y toward the left wing and Z upward. [The generator](source/build.py) lofts a full skin from Y = −264 to +264 in one operation. It intersects that skin with a single lattice, then forms the equipment pockets, hatch, controls and cable openings. Only the final manufacturing step adds six socket collars and bores and cuts the full body at Y = ±88. The 87 mm aerodynamic transition is independent of the seam. The pre-cut and summed post-cut volumes agree within 0.0001 mm³ before mesh simplification.

The two web families follow X ± Y = 3.23 + 14k for integer k. Normal web thickness is 0.42 mm. A diamond has a projected clear diagonal of 14 − √2 × 0.42 = **13.406 mm**. The [mesh audit](evidence/clearances.txt) checks all 2,719 closed cells of the generating pattern and measures the maximum XY vertex separation of each of 488 enclosed air pockets in the exported assembly. The largest is **13.408 mm**. The same pattern continues into the elevons, shallow hatch ribs, servo covers and equipment floor. There are no independent long spars or dedicated servo conduits.

The 15 mm criterion here measures projected spans seen from above. Service openings, the removable lid gap, wire windows, open seam cells and curved surface arc lengths are outside the enclosed-cell measurement. Neither the pitch nor the mesh audit guarantees the slicer will preserve a one-bead web. Inspect the paths before printing.

The rounded bay follows a buffered envelope around the components. Its 7,649 mm² footprint leaves room for the pack at the front and narrows around the ESC aft. Its maximum dimensions are about 101 × 92 mm. R6 had a rectangular 7,642 mm² opening. R7 redistributes that space and closes all four former belly slots. A projection of the material below the bay floor covers the full opening. The grip and shallow balance marks remain external.

The section uses a NACA four-digit thickness polynomial with a finite trailing edge and a custom reflex line of 0.009 × chord × u⁵, where u is fractional chord. The thickness coefficient blends from 12.5% to 11.5%. The central body is deepened for the pack. The flat belly and motor fairing locally depart from the airfoil. The ordinary outer leading edge sweeps 24.2° and the quarter chord about 22.3°. Chord decreases from 157 mm on center to about 95 mm at Y = 220 before the rounded tip. The 2.5° dihedral and 14 mm quadratic tip rise together lift the reference line about 22 mm from seam to tip. Nominal washout is 2.2° at the outer design station. The elevons occupy the aft 23% over 125 mm each, with clearance bevels.

Compared with R5, projected area increases 3.0% and aspect ratio falls from 4.80 to 4.66. At equal lift coefficient the fine lattice predicts about 3% **more** induced drag coefficient. The gain is lower loading at equal mass and more room for structure and equipment. An efficiency improvement over a built R5 remains unproven.

The [lattice study](evidence/aero.txt) gives 118.73 mm mean aerodynamic chord and a neutral point near X = 90.64. At CL 0.52 the fine grid predicts 9.05° incidence to the flow and about 0.35° elevon down. Coarser grids change even the trim sign. Use these numbers to size travel, never as a guaranteed transmitter setting. The solver omits separation, propwash, flexibility and real hinge gaps. [Section sensitivity data](evidence/section-screen.csv) cover idealized 100 mm sections only. At the study speed the mean-chord Reynolds number is about 108,000. A printed leading edge can behave differently.

## Parts and installation

Dimensions below follow X × Y × Z in the assembled aircraft unless specified. The mass column is a **budget**. Weigh each delivered part, including its leads. The listed reference classes do not certify a particular retail assembly.

| Qty | Item | Interface and retention | Budget |
|---:|---|---|---:|
| 1 set | Twelve printed pieces | PLA reference at 1.24 g/cm³, modeled volume | 155.85 g |
| 1 | Professionally assembled 2S1P Li-ion pack | Two transverse 21700 cells, insulated pack ≤46 × 75 × 23 mm, leads routed separately. Two thin 10 mm straps and thin anti-slip pad | 150 g |
| 1 | Brushless pusher and propeller | 2S-compatible 1404-class candidate, Ø20 × 17.8 mm motor gauge, four M2 holes on a **9 × 9 mm square**. Propeller clearance gauge Ø127 mm | 17 g |
| 1 | ESC with regulated BEC | 2S, ≤18 × 30 × 9 mm, insulated floor mounting, adequately rated for measured peak current and simultaneous servo load | 8 g |
| 2 | Thin servos | Each body ≤19 × 16 × 8 mm on its side. Bond to a removable shrink sleeve in the pocket and add a retaining tape bridge | 10 g |
| 1 | Nose camera | 14 × 14 × 14 mm body, Ø11.6 mm lens gauge, Ø13.2 mm aperture. Use a fitted foam stop and retaining tape | 5 g |
| 1 | Receiver with elevon mixing or compatible radio | ≤15 × 26 × 8 mm. Secure on foam tape behind the pack, restrain aerials clear of controls | 4 g |
| 1 set | Joining and control hardware | Six straight Ø2 × 30 mm wood pins, one Ø2 mm motor retaining pin with end restraints, two adjustable Ø1 mm pushrods, articulated ends, servo arms, M2 fasteners, hinge tape, straps, adhesive, connectors and leads | 18 g |

**Reference dimensions.** The [Molicel M50A sheet](https://www.molicel.com/wp-content/uploads/INR21700M50A_1.4_Product-Data-Sheet-of-INR-21700-M50A-80097.pdf) gives 18 Wh typical per cell. Insulation, tabs, leads and protection must fit too. The [Blue Bird BMS-101DMG](https://www.blue-bird-model.com/products_detail/65.htm) lists a body of 18.6 × 7.6 × 15.7 mm and 4.8–6.0 V operation. Measure mounting ears, spline, arm and lead exit before ordering a pair. Use a suitable regulator. The bare 2S voltage exceeds this servo's rating. A video transmitter, flight controller or GPS needs a separate space, power and balance review.

### Dry fit in this order

1. **Nose and floor.** Slide the camera in from the open bay first. The lens faces the Ø13.2 mm nose aperture. Check vignetting and route its lead clear of the battery. Thread thin 10 mm straps through the internal bridges at X = 16.6 and 67.5, Y = ±14.5. The clear window tested is 10 × 1.55 mm. Use a thin insulating anti-slip pad and foam stops to distribute load across the shallow floor ribs. The pack occupies X = 19–65, Y = ±37.5 and Z = −11 to +12. Space between the camera and pack is tight. The hatch has four bearing areas and carries no battery retention load.
2. **Servos.** The two bodies now sit inside the center at Y = ±66, 53 mm inboard of R6. The rounded pockets span 21.8 mm each way with a floor at Z = −2.62. Place the spline outward. Thread the plug through 9.5 × 4.85 mm aligned windows in the diagonal ribs. The 8 × 4 mm gauge clears. No servo wire crosses a glued wing joint. Secure the lead against chafing and tape the curved covers flush around the arm slots. The covers reduce exposed pocket area. Drag savings have not been measured. Secure the receiver and ESC behind the battery.
3. **Joints.** Each socket has a nominal 2.44 mm bore, 16 mm depth per side and a 5.1 mm outside collar extending 18 mm into each side. The collars intersect successive diagonal walls. X/Z stations are (76, −1.6), (115, +2.35) and (128, −1.25). Dry-fit straight untapered wood. Reject loose, split or bottomed pins. Use compatible structural adhesive on collars, dowels, exposed web edges and both skin perimeters. Fixture the incidence and dihedral through cure.
4. **Controls.** Tape the upper hinge. Bond each horn to its elevon at Y = ±99, filling the bedding gap. Start with a 13 mm servo arm, 9 mm horn lever and 51.15 mm pin-center distance. The rods run diagonally. Use articulated ends to accommodate the changing side angle. The model requires approximately ±14° servo rotation for ±25° elevon movement. Check real joint articulation, backlash and slot clearance. These are geometric limits, not recommended flight rates. For nose-up both trailing edges rise. For right roll the right edge rises and the left drops.
5. **Motor carrier.** Fit the motor to the plate before docking. Four access scallops along the tongue admit the M2 screws. Check actual head diameter, driver clearance and winding depth. Turn the motor's radial wire exit toward +Y and guide the leads forward over the trailing edge through the curved relief into the ESC bay. The gauge models a 3.9 mm bundle inside a 5.2 mm relief. Protect the entry against chafing and keep all wires clear of the rotating bell. The rectangular 10 × 8 mm tongue slides forward into a 10.5 × 8.5 mm socket. The flats resist torque. Align the vertical Ø2.36 mm bores at X = 150 and insert a Ø2 mm pin. Mechanically secure both ends with appropriate hardware. The red gauge represents the shank only. Verify retention, wear, pullout and twisting on a spare socket.
6. **Propulsion and balance.** The propeller disk begins at X = 182. Confirm the real swept volume under flex. Select pitch, KV and current limits from a matched 2S test curve. Verify thrust, current, temperatures and loaded voltage on a restrained stand. Half the reference weight corresponds to about 1.8 N static thrust. No drive combination has demonstrated that here. Bond the grip at X = 42–80 and tape the hatch edges. Balance at X = 84.5 and Y = ±26. The other dimples indicate the centerline. The reference mass model gives 367.85 g and X = 84.54. Recheck with the actual installation.

![Exploded motor carrier, keyed tongue, retaining pin and wire route](docs/mount.png)

The exploded view separates the carrier from the stationary lead gauge. Return to the assembled view to check the wire exit.

## A1 mini printing

The [nominal build volume](https://cdn1.bambulab.com/documentation/quick-start-f507128172bdf/Quick%20start%20guide%20-%20A1%20mini-EN.pdf) is 180 × 180 × 180 mm. Import one file at a time at 100%, preserving its supplied orientation. All three primary parts stand on a seam face. The center prints from negative to positive Y.

| Part | Build X × Y × Z, mm | PLA volume estimate each |
|---|---:|---:|
| Center | 32.56 × 169.65 × 176 | 64.05 g |
| Panel | 30.65 × 158.47 × 176 | 32.84 g |
| Elevon | 13.49 × 61.90 × 125 | 6.90 g |
| Hatch | 4.91 × 100.40 × 90.98 | 5.56 g |
| Servo cover | 7.14 × 21.20 × 21.20 | 0.28 g |
| Motor carrier | 22.8 × 22.8 × 18 | 2.95 g |
| Grip | 38 × 12 × 12.72 | 2.93 g |
| Horn | 11.88 × 14.60 × 2 | 0.16 g |

Start with the paired [center](fit/center_root_fit.stl) and [panel](fit/left_root_fit.stl) joint samples, [servo sample](fit/servo_fit.stl) and [motor socket](fit/motor_socket_fit.stl). Check bead continuity, socket diameter, plug passage and a cured destructive joint test before a full print. The two 19 mm joint samples reproduce the actual seam. They cannot establish full-wing strength.

- A 0.4 mm nozzle, variable-width walls and 0.20 mm layers are a starting experiment. Inspect each layer for the nominal 0.52 mm vertical skin allowance, 0.42 mm diagonal webs, socket walls and trailing edges. Vertical thickness is not constant normal thickness. Leave the modeled cavities hollow. Check solid fill in the hard points, especially the horns and motor plate.
- The center has only 5.17 mm bed margin per end before a brim. Check actual purge and exclusion areas. Use a modest brim where space allows, slow tall layers and check wobble. Avoid automatic support trapped inside sealed cells.
- The curved hatch return, strap bridges, motor wire entry, servo openings and rising tips need particular attention. Use accessible removable supports where needed. The hatch has only about 4.8 mm² initial contact in its supplied orientation and needs a brim or another adhesion strategy. The previous rectangular-bay breakaway fixture is incompatible and has been retired. No Bambu Studio slicing or physical print has been completed.
- The model includes sealed hollow cells. Preserve the negative inner surfaces when importing. Do not separate the enclosed voids into positive parts. Verify a layer preview against the cutaway. Layer bonds cross the spanwise bending load. Prove a complete bonded spare under distributed load and torsion. The model estimates about 0.073 N·m per seam from aerodynamic lift at 1 g. This is no strength rating. Include maneuver, gust, launch and landing loads in a test plan.

## Flight and energy budget

The reference wing loading is **61.5 g/dm²**. This is a fast small wing. A comfortable hand launch with the full pack remains uncertain. Even assuming a maximum lift coefficient of 1.0, estimated stall speed is about 35 km/h. At 0.8 it is about 40 km/h. Neither maximum lift coefficient has been measured. Establish glide behavior and control authority with a lighter, correctly balanced test configuration first. Keep the propeller removed during setup. Verify failsafe, motor inhibit, radio range and control directions before any powered trial.

For level flight the model uses lift = weight, drag coefficient = CD₀ + CL²/(π e AR), and battery power = drag × airspeed / overall drive efficiency + auxiliary load. At CL 0.52, sea-level density and 36 Wh nominal with 20% held back, the following are **sensitivity cases**, without launch, climb or changes in wind.

| Surface and drive assumption | CD₀ | e | Drive efficiency | Aux | Total | Cruise |
|---|---:|---:|---:|---:|---:|---:|
| Clean, optimistic | .023 | .85 | 61% | 1.5 W | 8.50 W | 203 min |
| Planning | .031 | .78 | 53% | 2 W | 11.85 W | 146 min |
| Rough, lower efficiency | .045 | .70 | 42% | 3 W | 19.23 W | 90 min |

For two hours the complete average electrical load must stay below 14.4 W. For three hours the ceiling is 9.6 W. The planning case needs 44.4 Wh rated for three hours even before adding battery mass. Record watts at trimmed cruise and integrate measured Wh over a complete flight. A lighter filament shifts the balance forward. A modeled 0.95 g/cm³ print would need the pack centered near X = 49.31, which conflicts with the current strap and receiver layout. Redesign retention before attempting that substitution.

## Reproduce the checks

Use Python 3.12 from the repository root. The build recreates all twelve part meshes and both joint samples. The packing step checks the 3MF ZIP/XML and reconstructed volumes. The assembly and viewer are derived from the same model.

```sh
python -m pip install -r requirements.txt
python source/build.py
python source/fixtures.py
python source/verify.py
python source/pack.py
python source/wing_study.py
```

[Mesh checks](evidence/mesh-checks.txt) · [Fixtures](evidence/fixtures.txt) · [Clearances](evidence/clearances.txt) · [Aerodynamics and balance](evidence/aero.txt) · [Viewer test](evidence/preview-check.txt)

The clearance script checks 35 static solids, pack and servo insertion, a continuous annulus around six bores and 101 linkage positions per side. The static overlap threshold is 0.00001 mm³. Nominal gauges omit manufacturing tolerances, solder joints, moving wire loops, actual retaining clips and detailed clevis shapes. The viewer shows the rod and servo arm at neutral only.

For the optional browser check, install Playwright and its Chromium browser, then run `python source/test_preview.py`. Set `CHROMIUM_EXECUTABLE` for a local browser. To regenerate the independent section sweep install `requirements-analysis.txt` and run `python source/screen_airfoil.py`.
