# Kestrel 528 · R9

**A three-piece, hand-launched electric flying wing for the A1 mini.** The design goal is economical level flight with a nose camera, a removable 2S battery and enough control authority for a practical return and landing. R9 is a digital prototype. It has passed geometry checks. No physical print, load test, propulsion test or flight has been completed.

[Interactive aircraft](https://merlinhof.github.io/kestrel524/) · [Offline viewer](docs/index.html) · [Print files](3MF/) · [Fit samples](fit/) · [Test results](evidence/)

[![Full-span diagonal lattice, including the shallow ribs beneath the battery](docs/grid.png)](https://merlinhof.github.io/kestrel524/)

Use **Surface → Cutaway** to remove the upper portion of every printed part and hardware gauge. Each component has a local cut, with the panels and elevons following the wing rise. Choose **Lift lids** and rotate for a better view inside. **X-ray** remains available in the same menu. **Motor** and **Explode** reveal the keyed carrier and the red retaining pin. [Installed equipment view](docs/cutaway.png) · [Carrier detail](docs/mount.png)

Print one of each of the ten individual files in [3MF](3MF/) or [STL](STL/). [Assembly_reference.3mf](Assembly_reference.3mf) preserves their flight positions. The hardware shapes in the viewer are clearance gauges.

## Design brief and limits

| Requirement | R9 solution | What still needs proof |
|---|---|---|
| Three equal lengths, flat print faces | 528 mm span split at ±88 mm, each part 176 mm tall | Bed exclusions, slicer paths, adhesion and support removal |
| Low mass with a continuous load path | One ±45° diamond grid, 30 mm axial pitch and six reinforced sockets | Layer adhesion, bending, torsion and fatigue |
| Useful equipment space | Contoured opening, closed belly, screw-down hatch and servo cradles | Actual connectors, cable bends, cooling and retention |
| Efficient cruise | 5.98 dm² projected area, 48 km/h study point at 346 g | Surface drag, trimmed speed, climb reserve and watts in flight |
| Three hours on two 21700 cells | Requires at most 9.6 W average on 28.8 usable Wh | Planning case needs 11.00 W. Three hours remains a stretch goal |
| Stable handling | Estimated 5.2% static margin, washout and raised tips | Stall progression, dynamic stability, launch and wind response |

### Shape before seams

Coordinates are in millimeters. X runs aft from the design nose, Y toward the left wing and Z upward. [The generator](source/build.py) lofts a full skin from Y = −264 to +264 in one operation. It intersects that skin with a single lattice, then forms the equipment pockets, hatch, controls and cable openings. Only the final manufacturing step adds six socket collars and bores and cuts the full body at Y = ±88. The 87 mm aerodynamic transition is independent of the seam. The pre-cut and summed post-cut volumes agree within 0.0001 mm³ before mesh simplification.

Both diagonal families follow X ± Y = 3.23 + 30k for integer k. Switching from 14 to 30 mm pitch reduces ideal web length per unit area by 53.3%. The 0.42 mm webs leave **29.406 mm** clear across a diamond in plan view. The [mesh audit](evidence/clearances.txt) measures a maximum 29.407 mm across the 165 enclosed pockets. Open seams and access openings are excluded. This explicitly supersedes R7’s 15 mm target. Larger unsupported skins may need slower printing and are more susceptible to buckling. Validate with a spare panel before relying on them.

The bay follows a periodic cubic spline through the nose, battery shoulders and tapered aft end. The previous buffered polygon left visible straight runs. The new opening measures about 103 × 93 mm with an 8,018 mm² footprint. The hatch has a short flat nose edge for first-layer contact. The belly remains closed beneath the whole opening. R9 removes the four strap bridges. The battery still needs positive retention independent of the lid.

R9 adds 0.8 mm of solid material to **each side** of each print seam before drilling the pin bores. The mating area measures about 1,197 mm² per face, up from 218 mm². The same thickness closes both ends of each elevon, both fixed side cheeks and the fixed hinge edge. These are CAD solids. Zero top and bottom layers can still leave sparse toolpaths if the slicer uses sparse infill inside those solids. To keep both counts at zero, use solid infill in the modeled end walls and inspect the layer preview. No slicer test was run.

The revised printed volume represents 135.5 g of PLA. The reference battery center moves to X = 44.72 to compensate. Open **Linkage** with Hardware enabled and use the pitch and roll slider to inspect the articulated mechanism.

![Servo crank, captured ball ends, pushrod and integral horn](docs/linkage.png)

The section uses a NACA four-digit thickness polynomial with a finite trailing edge and a custom reflex line of 0.009 × chord × u⁵, where u is fractional chord. The thickness coefficient blends from 12.5% to 11.5%. The central body is deepened for the pack. The flat belly and motor fairing locally depart from the airfoil. The ordinary outer leading edge sweeps 24.2° and the quarter chord about 22.3°. Chord decreases from 157 mm on center to about 95 mm at Y = 220 before the rounded tip. The 2.5° dihedral and 14 mm quadratic tip rise together lift the reference line about 22 mm from seam to tip. Nominal washout is 2.2° at the outer design station. The elevons occupy the aft 23% over 125 mm each, with clearance bevels.

Compared with R5, projected area increases 3.0% and aspect ratio falls from 4.80 to 4.66. At equal lift coefficient the fine lattice predicts about 3% **more** induced drag coefficient. The gain is lower loading at equal mass and more room for structure and equipment. An efficiency improvement over a built R5 remains unproven.

The [lattice study](evidence/aero.txt) gives 118.73 mm mean aerodynamic chord and a neutral point near X = 90.64. At CL 0.52 the fine grid predicts 9.05° incidence to the flow and about 0.35° elevon down. Coarser grids change even the trim sign. Use these numbers to size travel, never as a guaranteed transmitter setting. The solver omits separation, propwash, flexibility and real hinge gaps. [Section sensitivity data](evidence/section-screen.csv) cover idealized 100 mm sections only. At the study speed the mean-chord Reynolds number is about 108,000. A printed leading edge can behave differently.

## Parts and installation

Dimensions below follow X × Y × Z in the assembled aircraft unless specified. The mass column is a **budget**. Weigh each delivered part, including its leads. The listed reference classes do not certify a particular retail assembly.

| Qty | Item | Interface and retention | Budget |
|---:|---|---|---:|
| 1 set | Ten printed pieces | PLA reference at 1.24 g/cm³, modeled volume | 135.50 g |
| 1 | Professionally assembled 2S1P Li-ion pack | Two transverse 21700 cells, insulated pack ≤46 × 75 × 23 mm, leads routed separately. Thin bonded retention patches and fitted foam stops | 150 g |
| 1 | Brushless pusher and propeller | 2S-compatible 1404-class candidate, Ø20 × 17.8 mm motor gauge, four M2 holes on a **9 × 9 mm square**. Propeller clearance gauge Ø127 mm | 17 g |
| 1 | ESC with regulated BEC | 2S, ≤18 × 30 × 9 mm, insulated floor mounting, adequately rated for measured peak current and simultaneous servo load | 8 g |
| 2 | Blue Bird BMS-101DMG | 18.6 × 15.7 × 7.6 mm installed case, 26.6 mm with ears. Compression cover and shims | 8.8 g |
| 1 | Nose camera | 14 × 14 × 14 mm body, Ø11.6 mm lens gauge, Ø13.2 mm aperture. Use a fitted foam stop and retaining tape | 5 g |
| 1 | Receiver with elevon mixing or compatible radio | ≤15 × 26 × 8 mm. Secure on foam tape behind the pack, restrain aerials clear of controls | 4 g |
| 1 set | Joining and control hardware | Six straight Ø2 × 30 mm wood pins, one Ø2 mm motor retaining pin with underside restraint, two adjustable Ø1 mm pushrods, articulated ends, servo arms, M2 fasteners, eight small lid screws, hinge tape, adhesive, connectors and leads | 18 g |

**Reference dimensions.** The [Molicel M50A sheet](https://www.molicel.com/wp-content/uploads/INR21700M50A_1.4_Product-Data-Sheet-of-INR-21700-M50A-80097.pdf) gives 18 Wh typical per cell. Insulation, tabs, leads and protection must fit too. The [Blue Bird BMS-101DMG](https://www.blue-bird-model.com/products_detail/65.htm) lists a body of 18.6 × 7.6 × 15.7 mm and 4.8–6.0 V operation. Measure mounting ears, spline, arm and lead exit before ordering a pair. Use a suitable regulator. The bare 2S voltage exceeds this servo's rating. A video transmitter, flight controller or GPS needs a separate space, power and balance review.

### Dry fit in this order

1. **Nose and battery.** Fit the camera through the bay and check the Ø13.2 mm lens aperture. The pack occupies X = 21.72–67.72, Y = ±37.5 and Z = −11 to +12. Use thin bonded retention patches on the rib crowns and fitted end stops, or a separately secured tray if the bond is insufficient. Only 0.55 mm is available under the nominal pack. Check the real stack and pull-test retention in every direction. Do not rely on the hatch.
2. **Servo installation.** The [manufacturer drawing](https://www.blue-bird-model.com/upload/images/BMS-101AMG_101DMG-101HV-Dim-ok%282%29.png) specifies 26.6 mm across the ears, 22.6 mm hole spacing, Ø2 mm factory holes, a shaft center 7.7 mm from the ear end and a 7.1 mm projection from the upper flange face. The ear reliefs and shaft opening follow these dimensions. The spline diameter, boss detail, case radii and linkage hardware are approximations. Check the real servo in the sample first.
   - Thread the plug through the 9.5 × 4.85 mm windows. Lower the case into the 19.2 × 16.3 mm pocket, spline outward, ears in the reliefs. At nominal position the lower gap is 0.52 mm and the upper pad gap 0.45 mm. Start with a thin bottom shim and compressible cover liners. Adjust until the case stays still without binding. The cover clamps the servo. The factory ears do not need screws.
   - Servo cover screws sit at X = 84 and 109, Y = ±62. Hatch screws sit at (38, ±42.6) and (93, ±30.5). All eight printed lid holes, matching pilot bores and four motor screw bores are Ø1.90 mm for M2. A 1.90 mm bore is undersize for free passage of an M2 thread. Check fit with the sample and open the through-holes if a screw binds before clamping. Check thread purchase in the printed bosses. The dowel, linkage and locking-pin bores retain their own diameters.
3. **Joints.** Each socket has a nominal 2.44 mm bore, 16 mm depth per side and a 5.1 mm outside collar extending 18 mm into each side. The audit finds material joining every collar half to its surroundings. Three non-collinear sockets per side leave the servo bays clear. A fourth would add another bore and collar without a demonstrated load benefit. X/Z stations are (76, −1.6), (115, +2.35) and (128, −1.25). Dry-fit straight untapered wood. Reject loose, split or bottomed pins. Use compatible structural adhesive on collars, dowels, exposed web edges and both skin perimeters. Fixture the incidence and dihedral through cure.
4. **Controls.** Tape the upper hinge. The horn is integral at the inboard print face, with its hole centered at Y = ±94.15. Keep the 1.3 mm hole clear and inspect the horn root after printing. Start with a 13 mm servo arm, 9 mm horn lever and 45.49 mm pin-center distance. The rods run diagonally. Use articulated ends to accommodate the changing side angle. The model requires approximately ±15° servo rotation for ±25° elevon movement. Check real joint articulation, backlash and slot clearance. These are geometric limits, not recommended flight rates. For nose-up both trailing edges rise. For right roll the right edge rises and the left drops.
5. **Motor carrier.** Fit the motor to the plate before docking. Four access scallops along the tongue admit the M2 screws. Check actual head diameter, driver clearance and winding depth. Clock the radial exit upward. Thread the unterminated leads through the carrier relief into the enclosed 4.8 × 4.5 mm tunnel on the upper centerline. The gauge represents a 3.9 mm bundle. The tunnel exits inside the electronics bay, beneath the continuous hatch. Protect the entry and check actual wire bend radius and bell clearance. Slide the keyed tongue into its socket. Insert the Ø2 mm retaining pin from below into the blind Ø2.36 mm hole at X = 150. The bore stops below the cable tunnel. Provide positive retention at the underside and verify pullout strength. The red gauge represents the shank only.
6. **Propulsion and balance.** The propeller disk begins at X = 182. Confirm the real swept volume under flex. Select pitch, KV and current limits from a matched 2S test curve. Verify thrust, current, temperatures and loaded voltage on a restrained stand. Half the reference weight corresponds to about 1.70 N static thrust. No drive combination has demonstrated that here. Align the four corners of the grip base with the shallow belly crosses at X = 42 and 80, Y = ±6. Dry-fit, then bond and allow to cure. Balance at X = 84.5 and Y = ±26. The other dimples indicate the centerline. The reference mass model gives 346.30 g and X = 84.50. Recheck with the actual installation.

**Why the elevons look thin.** They use the trailing 23% of the reflexed airfoil with a beveled hinge edge. At the inboard station, the profile is 6.44 mm thick at 82% chord, 4.18 mm at 90%, 1.67 mm at 98% and 1.00 mm at the trailing edge. The loft interpolates between the end sections. The airfoil shape is retained, with a shortened lower leading edge for hinge travel.

![Exploded motor carrier, keyed tongue, retaining pin and wire route](docs/mount.png)

The exploded view separates the carrier from the stationary lead gauge. Return to the assembled view to check the wire exit.

## A1 mini printing

The [nominal build volume](https://cdn1.bambulab.com/documentation/quick-start-f507128172bdf/Quick%20start%20guide%20-%20A1%20mini-EN.pdf) is 180 × 180 × 180 mm. Import one file at a time at 100%, preserving its supplied orientation. All three primary parts stand on a seam face. The center prints from negative to positive Y.

| Part | Build X × Y × Z, mm | PLA volume estimate each |
|---|---:|---:|
| Center | 32.46 × 169.65 × 176 | 52.72 g |
| Panel | 30.65 × 158.47 × 176 | 28.07 g |
| Elevon | 18.23 × 63.60 × 125 | 6.87 g |
| Hatch | 5.38 × 92.81 × 102.15 | 5.51 g |
| Servo cover | 8.69 × 31.20 × 24.20 | 0.82 g |
| Motor carrier | 22.53 × 22.8 × 18 | 2.84 g |
| Grip | 38 × 12 × 12.72 | 2.93 g |

Start with the paired [center](fit/center_root_fit.stl) and [panel](fit/left_root_fit.stl) joint samples, [servo sample](fit/servo_fit.stl) and [motor socket](fit/motor_socket_fit.stl). Check bead continuity, socket diameter, plug passage and a cured destructive joint test before a full print. The two 19 mm joint samples reproduce the actual seam. They cannot establish full-wing strength.

- A 0.4 mm nozzle, variable-width walls and 0.20 mm layers are a starting experiment. Inspect each layer for the nominal 0.52 mm vertical skin allowance, 0.42 mm diagonal webs, socket walls and trailing edges. Vertical thickness is not constant normal thickness. Leave the modeled cavities hollow. Check solid fill in the hard points, especially the horns and motor plate.
- The center has only 5.17 mm bed margin per end before a brim. Check actual purge and exclusion areas. Use a modest brim where space allows, slow tall layers and check wobble. Avoid automatic support trapped inside sealed cells.
- The curved hatch return, servo clamp ribs, motor wire entry, servo openings and rising tips need particular attention. Use accessible removable supports where needed. The hatch has only about 8.1 mm² initial contact in its supplied orientation and needs a brim or another adhesion strategy. The previous rectangular-bay breakaway fixture is incompatible and has been retired. No Bambu Studio slicing or physical print has been completed.
- The model includes sealed hollow cells. Preserve the negative inner surfaces when importing. Do not separate the enclosed voids into positive parts. Verify a layer preview against the cutaway. Layer bonds cross the spanwise bending load. Prove a complete bonded spare under distributed load and torsion. The model estimates about 0.069 N·m per seam from aerodynamic lift at 1 g. This is no strength rating. Include maneuver, gust, launch and landing loads in a test plan.

## Flight and energy budget

The reference wing loading is **57.9 g/dm²**. This is a fast small wing. A comfortable hand launch with the full pack remains uncertain. Even assuming a maximum lift coefficient of 1.0, estimated stall speed is about 34 km/h. At 0.8 it is about 39 km/h. Neither maximum lift coefficient has been measured. Establish glide behavior and control authority with a lighter, correctly balanced test configuration first. Keep the propeller removed during setup. Verify failsafe, motor inhibit, radio range and control directions before any powered trial.

For level flight the model uses lift = weight, drag coefficient = CD₀ + CL²/(π e AR), and battery power = drag × airspeed / overall drive efficiency + auxiliary load. At CL 0.52, sea-level density and 36 Wh nominal with 20% held back, the following are **sensitivity cases**, without launch, climb or changes in wind.

| Surface and drive assumption | CD₀ | e | Drive efficiency | Aux | Total | Cruise |
|---|---:|---:|---:|---:|---:|---:|
| Clean, optimistic | .023 | .85 | 61% | 1.5 W | 7.90 W | 219 min |
| Planning | .031 | .78 | 53% | 2 W | 11.00 W | 157 min |
| Rough, lower efficiency | .045 | .70 | 42% | 3 W | 17.83 W | 97 min |

For two hours the complete average electrical load must stay below 14.4 W. For three hours the ceiling is 9.6 W. The planning case needs 41.3 Wh rated for three hours even before adding battery mass. Record watts at trimmed cruise and integrate measured Wh over a complete flight. A lighter filament shifts the balance forward. A modeled 0.95 g/cm³ print would need the pack centered near X = 51.48, which conflicts with the current pack and receiver layout. Redesign retention before attempting that substitution.

## Reproduce the checks

Use Python 3.12 from the repository root. The build recreates all ten part meshes and both joint samples. The packing step checks the 3MF ZIP/XML and reconstructed volumes. The assembly and viewer are derived from the same model.

```sh
python -m pip install -r requirements.txt
python source/build.py
python source/fixtures.py
python source/verify.py
python source/pack.py
python source/wing_study.py
```

[Mesh checks](evidence/mesh-checks.txt) · [Fixtures](evidence/fixtures.txt) · [Clearances](evidence/clearances.txt) · [Aerodynamics and balance](evidence/aero.txt) · [Viewer test](evidence/preview-check.txt)

The clearance script checks 37 static solids, pack and servo insertion, a continuous annulus around six bores and 101 linkage positions per side. The static overlap threshold is 0.00001 mm³. Nominal gauges omit manufacturing tolerances, solder joints, moving wire loops, actual retaining clips and detailed clevis shapes. The viewer solves the arm angle at fixed pushrod length as the elevon moves. Explode hides the disconnected rods.

For the optional browser check, install Playwright and its Chromium browser, then run `python source/test_preview.py`. Set `CHROMIUM_EXECUTABLE` for a local browser. To regenerate the independent section sweep install `requirements-analysis.txt` and run `python source/screen_airfoil.py`.

## From digital prototype to proven airframe

| Priority | What to improve | Evidence that would settle it |
|---|---|---|
| 1. Slicer release | Verify the actual toolpaths, not just the bounding box. Start with hatch adhesion, wall continuity and solid seam faces. Keep the 0.8 mm seam faces until there is comparative evidence to thin them. | Archive a named A1 mini profile and layer previews of the hatch edge, both seam faces, thin webs and horns. |
| 2. Repeatable assembly | Measure pins, screws and servo hardware. Use the actual glue, filament and orientations on the root coupons. Make the battery retention independent of the lid, and check that all connectors can be serviced. | Photograph the dry fit, record masses and measured clearances, and document the load and location of failure on spare specimens. |
| 3. Structure per gram | Compare the sparse R9 lattice against a denser reference in the same filament, orientation and process. The model establishes connectivity, not stiffness, fatigue life or an adhesive rating. | Compare torsion, bending, permanent set and failure location at equal mass. Do not select solely on CAD weight. |
| 4. Mass and trim | Weigh the complete configuration, including wiring, GPS and flight controller if fitted. Reconcile those additions with the available battery travel. | Record the actual mass, balance point and battery travel for each assembled configuration. |
| 5. Aerodynamic benchmark | Compare the current reflex section against established low-Re sections at the same Reynolds numbers and comparable pitching moment. Assess roughness and the complete wing, not just clean 2-D drag. | Show whether the ranking survives roughness and trim, then corroborate with measured glide and cruise data. |
| 6. Endurance | Validate launch/current reserve, then compare measured cruise energy to the planning model. | Report a complete-flight log with elapsed time, power, used Wh and landing reserve; do not turn a single modeled cruise point into a range claim. |

**Fastener coupon.** The [M2 fit strip](fit/m2_fastener_fit.stl) is separate from the flight parts. With the cutaway corner on the left, its four columns pair through-hole / blind-pilot diameters of **1.90/1.75, 2.05/1.85, 2.20/1.90 and 2.30/1.95 mm**. The shallow row is for through-fit and the raised row is for pilot engagement. Use it with your actual fastener and filament. It is not a structural test or a claim that any diameter will fit every printer.

**Measured mass and balance.** Copy [the reference ledger](evidence/reference-mass.csv), replace the assumptions with weighed parts and measured longitudinal stations, and include every installed accessory. The optional range check should use the measured pack travel with the connectors and retention in place:

```sh
python source/balance.py evidence/reference-mass.csv
python -m unittest discover -s source -p 'test_balance.py'
```

The corrected linkage sweep reads neutral ball centers from the same generated geometry as the offline viewer. **45.49 mm is ball center to ball center, not bare rod cut length.** Verify the final length with the real articulated ends installed.
