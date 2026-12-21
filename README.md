# Kestrel 620 · R12

A four-section, hand-launched model-aircraft prototype for the Bambu A1 mini. R12 redesigns the planform around the existing 2S 21700 pack, equipment bay and EMAX ES9051 servo envelope. It is not a uniform scale-up. [The previous 528 mm release](https://github.com/MerlinHof/kestrel524/tree/abd3820e26fff58a5fbed209206dc9bd1da5c59a) remains available.

[Interactive aircraft](https://merlinhof.github.io/kestrel524/) · [Offline viewer](docs/index.html) · [Print files](3MF/) · [Fit samples](fit/) · [Test results](evidence/)

Use **Cutaway** to inspect the assembled hardware and **Explode** to separate the four airframe sections. **Hardware** shows the equipment gauges, motor and animated prop. The [assembled 3MF](Assembly_reference.3mf) preserves flight positions and does not fit on one print bed.

## Shape before seams

The [geometry sweep](source/study_620.py) uses a seam-free model at a common **84.5 mm CG**. It compares 324 combinations of sweep, taper, dihedral, washout and raised-tip height at lift coefficients 0.35, 0.52 and 0.62. A 108-case local check probes beyond the original grid, and the leading wide-wing candidates were checked on three finer lattice grids. [Initial screen](evidence/kestrel620-coarse.csv) · [Local screen](evidence/kestrel620-local.csv) · [Refinement](evidence/kestrel620-refinement.csv).

| | R11 reference | R12 selected |
|---|---:|---:|
| Span | 528 mm | 620 mm |
| Projected area | 5.97 dm² | 7.02 dm² |
| Aspect ratio | 4.67 | 5.47 |
| Ordinary outer leading-edge sweep | 24.2° | 16.2° |
| Dihedral away from tip blend | 2.5° | 1.5° |
| Additional curved-tip rise | 14 mm | 20 mm |
| Washout at the outer design station | 2.2° | 1.2° |
| Static pitch margin, fine grid | ~5.2% MAC | ~4.7% MAC |
| Induced drag coefficient at CL 0.52, fine grid | ~0.0183 | ~0.0154 |

The selected design prioritizes area and pitch margin over the narrower 6.82 dm² variant that scored lower in the local small-angle drag/trim model. The raised tips are smoothly curved, not separate vertical winglets. A taller tip improves the model's yaw-restoring derivative, but it does not prove a total-drag gain or dynamic yaw stability. The reflexed section and fixed-size hardware interfaces were retained; span, taper, sweep, washout and tip rise were not scaled from R11. The tests do not model separation, print roughness, propwash, launch behavior or dynamic modes.

## Print joints

The airframe and continuous ±45° diagonal lattice are generated first. Only the manufacturing step adds identical **0.42 mm closure faces**, three Ø2.44 × 18 mm blind sockets per mating side and their collars, then cuts at **Y = −155, 0 and +155 mm**. The centerline joint uses the same system but locates the sockets around the equipment openings. All four sections are **155 mm tall** on their supplied flat faces. The central joint sees higher bending load than either outboard seam; using the same joint type does not establish an equal safety margin. Test a spare bonded center joint before flight.

The main skins, elevon skins, hatch, covers, internal lattice and recess walls target **0.42 mm nominal** thickness. The leading and trailing edges, blended tips, rib junctions and local hardpoints can be thicker. Solid control horns, fastener bosses, dowel collars, the motor carrier and the grip are not single-wall shells. No physical print or flight validation has been completed for R12.

## Parts and installation

Dimensions below follow X × Y × Z in the assembled aircraft unless specified. The mass column is a **budget**. Weigh each delivered part, including its leads. The listed reference classes do not certify a particular retail assembly.

| Qty | Item | Interface and retention | Budget |
|---:|---|---|---:|
| 1 set | Eleven printed pieces | PLA reference at 1.24 g/cm³, modeled volume | 138.86 g |
| 1 | Professionally assembled 2S1P Li-ion pack | Two transverse 21700 cells, insulated pack ≤46 × 75 × 23 mm, leads routed separately. Thin bonded retention patches and fitted foam stops | 150 g |
| 1 | Brushless pusher and propeller | 2S-compatible 1404-class candidate, Ø20 × 17.8 mm motor gauge, four M2 holes on a **9 × 9 mm square**. Propeller clearance gauge Ø127 mm | 17 g |
| 1 | ESC with regulated BEC | 2S, ≤18 × 30 × 9 mm, insulated floor mounting, adequately rated for measured peak current and simultaneous servo load | 8 g |
| 2 | EMAX ES9051 **digital** | 19.76 × 19.70 × 8.34 mm modeled installed case, 28 mm across ears. Compression covers and shims. Use regulated 5 V | 8.2 g |
| 1 | Nose camera | 14 × 14 × 14 mm body, Ø11.6 mm lens gauge, Ø13.2 mm aperture. Use a fitted foam stop and retaining tape | 5 g |
| 1 | Receiver with elevon mixing or compatible radio | ≤15 × 26 × 8 mm. Secure on foam tape behind the pack, restrain aerials clear of controls | 4 g |
| 1 set | Joining and control hardware | Nine straight Ø2 × 30 mm wood pins, one Ø2 mm motor retaining pin with underside restraint, two adjustable Ø1 mm pushrods, articulated ends, servo arms, M2 fasteners, eight small lid screws, hinge tape, adhesive, connectors and leads | 18 g |

**Reference dimensions.** The [Molicel M50A sheet](https://www.molicel.com/wp-content/uploads/INR21700M50A_1.4_Product-Data-Sheet-of-INR-21700-M50A-80097.pdf) gives 18 Wh typical per cell. Insulation, tabs, leads and protection must fit too. The [EMAX ES9051 manufacturer sketch](https://cdn.shopify.com/s/files/1/0469/7358/3518/t/3/assets/EMX-SV-0272-DES-1.jpg?v=1598527212) gives 19.76 mm body length, 8.34 mm thickness, 23.50 mm flange hole pitch and a 4.0–5.5 V operating range. The table in the same sketch lists 19.74 × 8.34 × 23.25 mm overall. Use regulated 5 V, not 6 V or the bare pack. Order the **digital ES9051** (not the ES9051 II analog, SG90, or a continuous-rotation model). [EU product listing](https://zeller-modellbau.com/servos/digital-servos/emax-es9051-digital-servo-41g-84-mm-009sec-08kg-36-53v/). A video transmitter, flight controller or GPS needs a separate space, power and balance review.

For the economical **receiver-only** build, reuse your FlySky radio and
receiver if the radio supports elevon mixing; use a suitable **2S ESC with a
regulated 5 V BEC** rated for both digital servos and the receiver. For optional
stabilization, the SpeedyBee F405 WING MINI and EMAX Bullet 15A ESC are candidates
only: the board has no dedicated pocket, the Bullet has no BEC, and the
controller power board's low-voltage limit must be checked with the selected
pack. Keep GPS/video optional. For a first order, include a 2S Li-ion balance
charger and compatible charge lead if you don't have one, XT30 aircraft lead,
heat-shrink and battery retention. You can reuse the M2 screws you have,
subject to the hole-fit gauge and correct screw lengths.

### Propeller recommendation for the first bench test

Start with the **[Gemfan LR 4024 PC two-blade](https://www.gemfanhobby.com/lr-4024-pc-2-blade.html)** (4 × 2.4 in, 1.6 g) if the chosen 2S motor supports this load and the 1.5 mm three-hole hub. Check the bolt spacing, 5.5 mm hub thickness and screw engagement against the motor drawing. The 9 × 9 mm square attaches the motor to the carrier and says nothing about the prop hub.

The modest pitch and diameter make this a useful first candidate for comparing cruise watts. Its 102.3 mm disc leaves 12.35 mm per side inside the 127 mm reference circle. Measure actual clearance to the airframe with the prop installed and the blades flexed. Fit the leading edges for the selected rotation, with the front of the prop facing the nose and airflow directed aft.

[Rotorama](https://www.rotorama.de/product/gemfan-toothpick-4024-2) lists 1404 and larger motors. Gemfan specifies a 1505 at 3600 KV as its reference. The exact Kestrel motor and KV are still open. Require a compatible 2S load curve before running it. On a restrained stand, check whether it reaches **1.71 N (174 gf)** without exceeding motor, ESC or pack limits. Compare total electrical power at the same trimmed airspeed before choosing a cruise prop. Two hours requires an average of at most 14.4 W including electronics.

### Dry fit in this order

1. **Nose and battery.** Fit the camera through the bay and check the Ø13.2 mm lens aperture. The pack occupies X = 21.72–67.72, Y = ±37.5 and Z = −11 to +12. Use thin bonded retention patches on the rib crowns and fitted end stops, or a separately secured tray if the bond is insufficient. Only 0.55 mm is available under the nominal pack. Check the real stack and pull-test retention in every direction. Do not rely on the hatch.
2. **Servo installation.** Print [the servo sample](fit/servo_fit.stl) and a matching screw-down cover before the center. The 28 mm ear envelope is a fit allowance; the spline offset, hub/arm interface and lead exit are estimates. Check the actual servo against the sample rather than treating the CAD gauge as an exact replica.
   - Nominal pocket is 20.4 × 20.35 mm with a separate flange relief. Lower the servo into the cradle with the spline outward. Fit thin bottom shims and cover liners until the case stays still without binding. The compression cover retains the servo; the ears don't need screws. If the plug does not pass, route or re-pin it without cutting into the skin or damaging the cable.
   - Servo cover screws sit at X = 84 and 110.65, Y = ±62. Hatch screws sit at (38, ±42.6) and (93, ±30.5). All eight printed lid holes, matching pilot bores and four motor screw bores are Ø1.90 mm for M2. A 1.90 mm bore is undersize for free passage of an M2 thread. Check fit with the sample and open the through-holes if a screw binds before clamping. Check thread purchase in the printed bosses. The dowel, linkage and locking-pin bores retain their own diameters.
3. **Joints.** Each socket has a nominal 2.44 mm bore, 18 mm depth per side (36 mm across the joint, up from 32 mm), with a 5.1 mm outside collar extending 20 mm into each side. The audit finds material joining every collar half to its surroundings. Three non-collinear sockets span each joint. Open the viewer or inspect the generator for the station locations; they adapt to the local section. Dry-fit straight untapered wood. Reject loose, split or bottomed pins. Use compatible structural adhesive on collars, dowels, exposed web edges and both skin perimeters. Fixture the incidence and dihedral through cure.
4. **Controls.** Tape the upper hinge. The horn is integral at the inboard print face, with its hole centered at Y = ±94.15. Keep the 1.3 mm hole clear and inspect the horn root after printing. Use a compatible servo arm with a 13 mm effective radius (measure the supplied arms; source a compatible arm if needed), 9 mm horn lever and 42.64 mm pin-center distance. The rods run diagonally. Use articulated ends to accommodate the changing side angle. The model requires approximately ±15° servo rotation for ±25° elevon movement. Check real joint articulation, backlash and slot clearance. These are geometric limits, not recommended flight rates. For nose-up both trailing edges rise. For right roll the right edge rises and the left drops.
5. **Motor carrier.** Fit the motor to the plate before docking. Four access scallops along the tongue admit the M2 screws. Check actual head diameter, driver clearance and winding depth. Clock the radial exit upward. Thread the unterminated leads through the carrier relief into the enclosed 4.8 × 4.5 mm tunnel on the upper centerline. The gauge represents a 3.9 mm bundle. The tunnel exits inside the electronics bay, beneath the continuous hatch. Protect the entry and check actual wire bend radius and bell clearance. Slide the keyed tongue into its socket. Insert the Ø2 mm retaining pin from below into the blind Ø2.36 mm hole at X = 150. The bore stops below the cable tunnel. Provide positive retention at the underside and verify pullout strength. The red gauge represents the shank only.
6. **Propulsion and balance.** The propeller disk begins at X = 182. Confirm the real swept volume under flex. Select pitch, KV and current limits from a matched 2S test curve. Verify thrust, current, temperatures and loaded voltage on a restrained stand. Half the reference weight corresponds to about 1.71 N static thrust. No drive combination has demonstrated that here. Align the four corners of the grip base with the shallow belly crosses at X = 42 and 80, Y = ±6. Dry-fit, then bond and allow to cure. Balance at X = 84.5 and Y = ±26. The other dimples indicate the centerline. The reference mass model gives 349.06 g and X = 85.04 mm. Recheck with the actual installation.

**Why the elevons look thin.** They use the trailing 23% of the reflexed airfoil with a beveled hinge edge. At the inboard station, the profile is 6.44 mm thick at 82% chord, 4.18 mm at 90%, 1.67 mm at 98% and 1.00 mm at the trailing edge. The loft interpolates between the end sections. The airfoil shape is retained, with a shortened lower leading edge for hinge travel.

![Exploded motor carrier, keyed tongue, retaining pin and wire route](docs/mount.png)

The exploded view separates the carrier from the stationary lead gauge. Return to the assembled view to check the wire exit.

## A1 mini printing

The [nominal build volume](https://cdn1.bambulab.com/documentation/quick-start-f507128172bdf/Quick%20start%20guide%20-%20A1%20mini-EN.pdf) is 180 × 180 × 180 mm. Import one file at a time at 100%, preserving its supplied orientation. All four primary parts stand on a seam face, printing from root toward tip.

| Part | Build X × Y × Z, mm | PLA volume estimate each |
|---|---:|---:|
| Inner wing half | 31.94 × 167.19 × 155 | 34.50 g |
| Outer panel | 31.15 × 135.67 × 155 | 20.85 g |
| Elevon | 18.06 × 65.16 × 174 | 8.28 g |
| Hatch | 4.35 × 92.81 × 102.15 | 4.19 g |
| Servo cover | 9.10 × 33.80 × 27.00 | 0.82 g |
| Motor carrier | 22.52 × 22.8 × 18 | 2.85 g |
| Grip | 38 × 12 × 12.72 | 2.93 g |

Start with the paired [center](fit/center_root_fit.stl) and [panel](fit/left_root_fit.stl) joint samples, [servo sample](fit/servo_fit.stl) and [motor socket](fit/motor_socket_fit.stl). Check bead continuity, socket diameter, plug passage and a cured destructive joint test before a full print. The two 21 mm root samples reproduce an outboard seam. [Left centerline sample](fit/mid_left_fit.stl) and [right centerline sample](fit/mid_right_fit.stl) reproduce the new middle joint. They cannot establish full-wing strength.

### A1 mini slicer settings by file

These are starting settings for standard PLA. The **1 top / 1 bottom shell layer** setting worked on earlier wing and elevon geometry. On this revision it is a starting point. For one-layer caps, set the top and bottom minimum shell thicknesses to 0 mm so they do not override the layer counts. Use the supplied print orientation, a 0.4 mm nozzle, Arachne walls, nominal 0.42 mm line width and **0.20 mm first and subsequent layers**. Disable adaptive layers. Start at 15 mm/s for the first layer and 15–20 mm/s for bridges. Use the calibrated PLA preset for flow, temperatures and cooling. Speeds below are outer wall limits. Brims are outer only. Use manual supports only where indicated and accessible for removal.

| File stem (print both sides where listed) | Wall loops | Top / bottom layers | Infill | Outer wall | Brim | Support and preview checks |
|---|---:|---:|---:|---:|---:|---|
| `left_center`, `right_center` | 1 | 1 / 1 | 0% | 25 mm/s | 3 mm | Support accessible servo ledges if needed. Keep the motor tunnel open. Unverified: check both seam faces before printing. |
| `left_panel`, `right_panel` | 1 | 1 / 1 | 0% | 25 mm/s | 6 mm | Off. Check the root, elevon recess, diagonal webs and final tip layers. |
| `left_elevon`, `right_elevon` | 1 | 1 / 1 | 0% | 20 mm/s | 6 mm | Off. Check both caps, horn root, 1.3 mm eye and trailing edge. |
| `02_hatch` | 1 | 1 / 1 | 0% | 20 mm/s | 12 mm | Support the curved return if needed. Only about 6.3 mm² initially touches the bed. |
| `left_cover`, `right_cover` | 1 | 1 / 1 | 0% | 20 mm/s | 4 mm | Support clamp ribs if needed. Keep arm slots clear. |
| `03_motor` | 4 | 4 / 4 | ≤20% | 25 mm/s | 3 mm | Support exposed ledges if needed. Check tongue, cable relief and screw access. |
| `04_grip` | 3 | 4 / 4 | ≤20% | 30 mm/s | 0 mm | Off. Keep the bonding face flat. |
| `center_root_fit`, `left_root_fit` | 1 | 1 / 1 | 0% | 25 mm/s | 3 mm | Off. Check seam coverage and pin fit before gluing. |
| `servo_fit`, `motor_socket_fit` | 1 | 0 / 0 | 0% | 25 mm/s | 3 mm | Match center supports. Test actual servo, leads, carrier and pin. |
| `m2_fastener_fit` | 3 | 3 / 3 | 0% | 20 mm/s | 0 mm | Off. Try the actual 2 mm SPAX screw in the strip before using a boss. |

**Use 0% sparse infill for the wings and most other parts.** The internal webs are modeled in CAD. Bambu Studio’s top and bottom shell layers are a separate setting: use **1 top and 1 bottom** for panels and elevons so the thin caps get solid paths rather than just outlines. Check both glue faces in Preview, especially on the full center body. For the motor mount and grip, use at most 20% sparse infill as a starting point. Verify the screw bosses and bonding face in the slicer preview; these settings are not strength-tested.

The center has about 6.4 mm of nominal bed margin per end before adding a brim. Check purge and exclusion areas. Reduce acceleration if the tall parts wobble. The previous rectangular-bay hatch fixture is incompatible.

- The model includes sealed hollow cells. Preserve the negative inner surfaces when importing. Do not separate the enclosed voids into positive parts. Verify a layer preview against the cutaway. Layer bonds cross the spanwise bending load. Prove a complete bonded spare under distributed load and torsion. The model estimates about 0.22 N·m at the center joint from aerodynamic lift at 1 g. This is no strength rating. Include maneuver, gust, launch and landing loads in a test plan.

## Flight and energy budget

The reference wing loading is **49.7 g/dm²**. This is a fast small wing. A comfortable hand launch with the full pack remains uncertain. Even assuming a maximum lift coefficient of 1.0, estimated stall speed is about 32 km/h. At 0.8 it is about 36 km/h. Neither maximum lift coefficient has been measured. Establish glide behavior and control authority with a lighter, correctly balanced test configuration first. Keep the propeller removed during setup. Verify failsafe, motor inhibit, radio range and control directions before any powered trial.

For level flight the model uses lift = weight, drag coefficient = CD₀ + CL²/(π e AR), and battery power = drag × airspeed / overall drive efficiency + auxiliary load. At CL 0.52, sea-level density and 36 Wh nominal with 20% held back, the following are **sensitivity cases**, without launch, climb or changes in wind.

| Surface and drive assumption | CD₀ | e | Drive efficiency | Aux | Total | Cruise |
|---|---:|---:|---:|---:|---:|---:|
| Clean, optimistic | .023 | .85 | 61% | 1.5 W | 7.04 W | 245 min |
| Planning | .031 | .78 | 53% | 2 W | 9.86 W | 175 min |
| Rough, lower efficiency | .045 | .70 | 42% | 3 W | 16.09 W | 107 min |

For two hours the complete average electrical load must stay below 14.4 W. For three hours the ceiling is 9.6 W. The planning case needs 37.0 Wh rated for three hours even before adding battery mass. Record watts at trimmed cruise and integrate measured Wh over a complete flight. A lighter filament shifts the balance forward. A modeled 0.95 g/cm³ print would need the pack centered near X = 50.51, which conflicts with the current pack and receiver layout. Redesign retention before attempting that substitution.

## Reproduce the checks

Use Python 3.12 from the repository root. The build recreates all eleven part meshes and four joint samples. The packing step checks the 3MF ZIP/XML and reconstructed volumes. The assembly and viewer are derived from the same model.

```sh
python -m pip install -r requirements.txt
python source/build.py
python source/fixtures.py
python source/verify.py
python source/pack.py
python source/wing_study.py
python source/study_620.py
python source/balance.py evidence/reference-mass.csv
```

[Mesh checks](evidence/mesh-checks.txt) · [Fixtures](evidence/fixtures.txt) · [Clearances](evidence/clearances.txt) · [Aerodynamics and balance](evidence/aero.txt) · [Viewer test](evidence/preview-check.txt)

The clearance script checks 41 static solids, pack and servo insertion, a continuous annulus around nine bores and 101 linkage positions per side. It also checks the actual exported STL envelope and an independent circle/sphere linkage calculation. [Shared design inputs](source/design.py) supply the production geometry, reference equipment, print envelope and viewer surface metadata. 3MF ZIP timestamps are fixed so an identical build can produce identical archives. The static overlap threshold is 0.00001 mm³. Nominal gauges omit manufacturing tolerances, solder joints, moving wire loops, actual retaining clips and detailed clevis shapes. The viewer solves the arm angle at fixed pushrod length as the elevon moves. Explode hides the disconnected rods.

To run the regression suite, install `requirements-analysis.txt` and
`requirements-validation.txt`, then run:

```sh
python -m pytest -q source/test_aero.py source/test_balance.py source/test_linkage_reference.py source/test_optimization.py
python -m playwright install chromium
python source/test_preview.py
```

Set `CHROMIUM_EXECUTABLE` for a local browser. The included GitHub Actions
workflow runs the checks, repeats packaging and runs the offline viewer test.
Use the [study instructions](evidence/optimization.md) to reproduce the full
design comparison independently.

## From digital prototype to proven airframe

| Priority | What to improve | Evidence that would settle it |
|---|---|---|
| 1. Slicer release | Verify the actual toolpaths, not just the bounding box. Start with hatch adhesion, wall continuity and solid seam faces. Compare the 0.42 mm caps with the previous 0.80 mm joint samples for peel and bending resistance. | Archive a named A1 mini profile and layer previews of the hatch edge, both seam faces, thin webs and horns. |
| 2. Repeatable assembly | Measure pins, screws and servo hardware. Use the actual glue, filament and orientations on the root coupons. Make the battery retention independent of the lid, and check that all connectors can be serviced. | Photograph the dry fit, record masses and measured clearances, and document the load and location of failure on spare specimens. |
| 3. Structure per gram | Compare the sparse R10 lattice against a denser reference in the same filament, orientation and process. The model establishes connectivity, not stiffness, fatigue life or an adhesive rating. | Compare torsion, bending, permanent set and failure location at equal mass. Do not select solely on CAD weight. |
| 4. Mass and trim | Weigh the complete configuration, including wiring, GPS and flight controller if fitted. Reconcile those additions with the available battery travel. | Record the actual mass, balance point and battery travel for each assembled configuration. |
| 5. Aerodynamic benchmark | Compare the current reflex section against established low-Re sections at the same Reynolds numbers and comparable pitching moment. Assess roughness and the complete wing, not just clean 2-D drag. | Show whether the ranking survives roughness and trim, then corroborate with measured glide and cruise data. |
| 6. Endurance | Validate launch/current reserve, then compare measured cruise energy to the planning model. | Report a complete-flight log with elapsed time, power, used Wh and landing reserve; do not turn a single modeled cruise point into a range claim. |

**Fastener coupon.** The [M2 fit strip](fit/m2_fastener_fit.stl) is separate from the flight parts. With the cutaway corner on the left, its four columns pair through-hole / blind-pilot diameters of **1.90/1.75, 2.05/1.85, 2.20/1.90 and 2.30/1.95 mm**. The shallow row is for through-fit and the raised row is for pilot engagement. Use it with your actual fastener and filament. It is not a structural test or a claim that any diameter will fit every printer.

**Measured mass and balance.** Copy [the reference ledger](evidence/reference-mass.csv), replace the assumptions with weighed parts and measured longitudinal stations, and include every installed accessory. The optional range check should use the measured pack travel with the connectors and retention in place:

```sh
python source/balance.py evidence/reference-mass.csv
python -m unittest discover -s source -p 'test_balance.py'
```

The corrected linkage sweep reads neutral ball centers from the same generated geometry as the offline viewer. **42.64 mm is ball center to ball center, not bare rod cut length.** Verify the final length with the real articulated ends installed.
