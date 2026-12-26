# Kestrel 620 · R24

**A 620 mm flying wing designed around two 21700 cells, a removable pusher and four equal A1 mini prints.** The design target is three hours of level cruise with a landing reserve. The grip/stand update preserves the R24 wing geometry and moves only the belly grip locator crosses. R24 replaces planar section offsets with a three-dimensional morphological erosion targeting a minimum 0.42 mm normal shell thickness. Explicit bed-parallel closure faces remain 0.25 mm. It retains the R19 leading-edge fix, terminates the pin sockets at the existing diagonal lattice instead of added transverse diaphragms, and uses centered pin hinges with rounded elevons and 1.5 mm end gaps (previously 3.5 mm). Printability, structural strength, hand launch and endurance still need physical testing.

[Explore in 3D](https://merlinhof.github.io/kestrel524/) · [Offline viewer](docs/offline.html) · [Print 3MF](3MF/) · [STL](STL/) · [Fit samples](fit/) · [R12 archive](https://github.com/MerlinHof/kestrel524/tree/058a9109501313987f300ae334a45385174dcbee)

![Earlier R20 cutaway showing the transverse battery, centered motor and diagonal webs](docs/cutaway.png)

| Design requirement | R24 result | What must be established on the bench |
|---|---|---|
| Fit a 180 mm cube | 11 parts and 7 samples fit individually. Tallest print 174 mm | Check brim, purge, supports and exclusion zones in the actual slicer profile |
| Carry a finished 2S pack | 46 × 76 × 23.5 mm gauge, 160 g budget | Check insulation, strain relief, connectors and positive retention |
| Keep the shell light | 132.00 g modeled PLA including hatch, controls, grip and carrier | Weigh the sliced and finished parts. The complete reference build is **354.20 g**, above 250 g |
| Tolerate a removable motor | Round plate with four rear corner screws | Prove thread retention, vibration resistance, temperature and thrust |
| Cruise for three hours | 11.81 W maximum average cruise draw under the stated assumptions | Log battery-side Wh and all auxiliary loads. The [energy model](#flight-and-energy-budget) spans both sides of the target |

Use **Cutaway** to inspect the lattice, **Hardware** for the installation and **Motor → Explode** for the four red carrier screws. [Assembly_reference.3mf](Assembly_reference.3mf) preserves full-size flight coordinates for inspection only. Print the individual files at 100%. Keep all mating parts on R24.

## Motor interface

![Both faces sliced from the CAD model, with the two sets of head recesses highlighted](docs/carrier.svg)

The Ø22.8 mm circular land blends into four Ø6.4 mm ears with 2.4 mm root fillets. A rounded slot carries the motor wires through the upper edge. The **5.40 mm** plate has two bolt patterns, each counterbored from its own driver side. Both accept a nominal Ø3.8 × 2.0 mm cylindrical head in a **Ø4.40 × 2.25 mm** flat-bottom pocket. This puts the head 0.25 mm below the face with 3.15 mm of material beneath the seat. Verify the actual head, driver and printed depth. Use a flat bearing head, not a conical countersunk screw.

| Driver side | Pattern | Through bore | Mating part |
|---|---|---|---|
| Airframe, before installation | 9 × 9 mm | Ø1.90 mm nominal | Motor threads. Verify winding clearance and open the through bore if the screw binds |
| Motor, after positioning | 20 × 17 mm | Ø2.20 mm | Four Ø1.90 × 7.60 mm pilots in the aircraft |

The corner screws now carry mounting torque. There is no keyed tongue. Check the joint for movement under repeated motor starts, heating and vibration. The [carrier drawing](source/drawing.py) takes its outlines directly from the exported mesh.

## Leading-edge toolpaths

R18 brought diagonal ribs back into the single-line nose. One rib on each shoulder followed the leading edge for several centimetres. The slicer repeatedly ended the extrusion at these junctions even though the [R18 sampled skin](evidence/r19-nose.txt) was close to 0.36 mm. R19 introduced the revised rib layout. R20 bends those ribs aft by up to 6.5 mm and keeps lattice intersections at least 6.5 mm behind the nose through |Y| = 43 mm. This setback tapers to 3.6 mm at |Y| = 87 mm and remains there outboard. The external profile and camera aperture are unchanged. The historical [R20 mesh checks](evidence/r20-nose.txt) found at least 0.418 mm on the sampled center noses and 0.416 mm on the panels.

The [path checker](source/check_paths.py) tracks a single extrusion through the foremost point and at least 2 mm aft on both sides before travel. Both versions used PrusaSlicer 2.9.0 WASM, Arachne, 0.4 mm nozzle, perimeter widths matching the walls (R18 at 0.36 mm and R20 at 0.42 mm), one perimeter, 0.20 mm layers, one top and bottom layer and 0% sparse infill.

| Continuous leading-edge turns | R18 | R20 |
|---|---:|---:|
| [Left center](evidence/r20-left_center-paths.csv) | 612 / 775 | 775 / 775 |
| [Right center](evidence/r20-right_center-paths.csv) | 615 / 775 | 775 / 775 |
| [Left panel](evidence/r20-left_panel-paths.csv) | 729 / 760 | 760 / 760 |
| [Right panel](evidence/r20-right_panel-paths.csv) | 729 / 760 | 760 / 760 |

The center check includes every layer. At the lens it checks only the foremost extrusion, leaving the intended opening clear. Outside the camera surround (print Z ≥ 9.2 mm), both center halves also pass at 6 mm depth. The last 3 mm of each panel taper into a solid tip and are excluded. The independent [STL gauge](source/check_nose.py) samples the first 2 mm of the return in the print plane, skipping the camera and closures. It cannot guarantee a minimum wall everywhere. Re-slice fresh files in Bambu Studio and inspect the nose, tip and glue faces before printing. The [structural study](evidence/structure.md) covers R15. R24 preserves the exterior leading-edge shape, with [new mesh checks](evidence/r24-nose.txt). Its actual slicer toolpaths and hinge printability are not yet verified.

## Balance from geometry

Measure X aft from the nose. The [aerodynamic solver](source/aero.py) calculates the controls-fixed neutral point from the pitching-moment and lift slopes before solving trim. On the 42 × 8 grid it gives X = 90.599 mm and mean aerodynamic chord 116.947 mm. A 5% static margin places the CG at 84.751 mm. Rounding toward the nose to the next half millimetre gives **84.50 mm**, a 5.21% margin. This independent [geometry check](source/test_aero.py) confirms the existing marks. The design margin is a prototype assumption and needs glide testing.

Support the aircraft at the two dimples **X = 84.5, Y = ±26 mm**. The centerline marks are for alignment. The [mass ledger](evidence/reference-mass.csv) uses the sum of mass × station divided by total mass. The 160 g reference pack is still modeled at X = 48.87 mm. The resulting CG is X = 84.92 mm. The mass model calls for a pack center at X = 47.94 mm, 0.93 mm forward of the displayed position. Clearance must be measured with the actual pack. The actual installation must be balanced against the existing target before use. Its center is 0.55 mm to starboard to offset the receiver under the symmetric wiring assumption. The receiver gauge begins at X = 73.8, leaving 1.93 mm behind the pack. Confirm the finished installation with all connectors, restraints, propeller and wiring. The geometry of the equipment bay and all hardware gauges is unchanged.

## Geometry and trade-offs

The center blends a thick equipment section into a swept, reflexed wing. The elevons move together for pitch and differentially for roll. Aft reflex helps offset the pitching moment without a tail. Washout lowers the incidence toward the tips to moderate outboard loading. Dihedral and the upturned tips contribute to the modeled response to sideslip. These are small-angle predictions. They cannot establish stall progression or recovery.

| Parameter | R12 | R24 (nominal planform) |
|---|---:|---:|
| Projected area | 7.025 dm² | 6.978 dm² |
| Aspect ratio | 5.47 | 5.51 |
| Outer leading-edge sweep | 16.17° | 16.70° |
| Dihedral | 1.5° | 1.5° |
| Extra rise over the final 40 mm | 20 mm | 23 mm |
| Washout at Y = 270 mm | 1.2° | 1.6° |
| Static pitch margin at X = 84.5 mm | ~4.7% | 5.21% |
| Induced drag coefficient at CL 0.52 | ~0.0154 | 0.01525 |
| Hatch opening in plan | 80.18 cm² | 89.55 cm² |
| Printed mass at 1.24 g/cm³ | 138.86 g | 132.43 g |

The [54-case screen](evidence/r13-screen.csv) varied sweep, tip rise, washout and reflex around R12. It retained the chord taper and 1.5° dihedral from the [wider study](evidence/kestrel620-coarse.csv). The [ranking](source/study_620.py) screens pitch margin, trim, area, tip load and lateral derivatives before scoring induced drag with trim and tip-load penalties. The winning geometry gives up 0.67% of area. Its small calculated drag advantage is within modeling uncertainty. The main benefits are trim and margin. The [42 × 8 lattice](evidence/aero.txt) gives a neutral point of 90.60 mm, mean aerodynamic chord of 116.95 mm and 0.15° up trim at CL 0.52.

**Airfoil choice.** The [section generator](source/aero.py) transitions from a 12.5% to an 11.5% thickness law over Y = 87–132 mm, with a 1 mm printable trailing edge before the tip fade. Camber adds 0.009 × chord × (x/chord)⁵. The [five-section comparison](evidence/r20-sections.csv) retains the historical label R10 for this law. NACA 0012 saved under 0.05 W on the two-case average but required 2.53° up trim. NACA 2412 required 8.47°, beyond the 5° screen. The current section keeps trim near neutral for essentially the same modeled power as the best alternatives. Neither the 2-D polars nor the lattice resolves the complete nose, surface texture, propwash or hinge leakage.

## Equipment bay

The forward outline samples the actual leading edge plus 9.4 mm through Y = ±40 mm. A periodic spline rounds the shoulders and narrows toward the motor tunnel. The opening gains **11.7%** while retaining the camera surround, floor, joint collars and servo cradles. A 0.42 mm perimeter web ties the upper lip to the skin. The hatch follows the loft with 0.30 mm nominal side clearance and a short flat printing edge at the rear. Opening area measures access, not empty usable volume.

The pack sits across the wing close to the nose to counter the pusher and aft shell. The ESC sits on the centerline behind it. The receiver sits to port. Check lateral balance with the real wiring and aerials. The modeled underside dimples identify the balance station. The 0.55 mm gap below the battery gauge leaves very little room for retention material. Recheck lid and battery clearance with any added liner.

## True three-dimensional shell thickness

The R23 section-wise inset could produce approximately 0.074 mm of actual wall thickness near the steep rear shoulder. R24 erodes the closed outer mesh in 3D using a circumscribed convex sphere kernel. This preserves a conservative minimum normal thickness of 0.42 mm over the generated shell, regardless of curvature or slope, with a small positive faceting allowance. The same shell operation is used for the main body, elevons, hatch and servo covers. Explicit mating caps, recesses, hardware cutouts and solid hardpoints are separate features, not uniform shells. The [exported STL regression](evidence/r24-shell.txt) samples the actual rear shoulder along surface normals; the earlier leading-edge audit still runs. This is a geometric check rather than a guarantee of toolpaths or physical extrusion.

## Print joints

The airframe and nominal ±45° diagonal lattice are generated first. Only the manufacturing step adds identical **0.25 mm closure faces**, three Ø2.44 mm variable-depth blind sockets per mating side and their collars, then cuts at **Y = −155, 0 and +155 mm**. The centerline joint uses the same system but locates the sockets around the equipment openings. All four sections are **155 mm tall** on their supplied flat faces. The central joint sees higher bending load than either outboard seam; using the same joint type does not establish an equal safety margin. Test a spare bonded center joint before flight.

The main and elevon skins, hatch, servo covers, diagonal lattice and long hinge walls target **0.42 mm**. In the supplied print orientation, the flat glue faces, elevon end caps, hinge recess end cheeks are **0.25 mm** thick along printer Z. Each glued face contributes 0.25 mm per part. The leading and trailing edges, blended tips, rib junctions and local hardpoints can be thicker. Solid control horns, fastener bosses, dowel collars, the motor carrier and the grip are not single-wall shells. No physical print or flight validation has been completed for R24. The thinner glue faces need bond testing and the R15 structural results are not release evidence for R24.

## Parts and installation

Dimensions below follow X × Y × Z in the assembled aircraft unless specified. The mass column is a **budget**. Weigh each delivered part, including its leads. The listed reference classes do not certify a particular retail assembly.

| Qty | Item | Interface and retention | Budget |
|---:|---|---|---:|
| 1 set | Eleven printed pieces | PLA reference at 1.24 g/cm³, modeled volume | 132.00 g |
| 1 | Professionally assembled 2S1P Li-ion pack | Two transverse Molicel M65A 21700 cells, insulated pack ≤46 × 76 × 23.5 mm, leads routed separately. Thin bonded retention patches and fitted foam stops | 160 g |
| 1 | Brushless pusher and propeller | 2S-compatible 1404-class candidate, Ø20 × 17.8 mm motor gauge, four M2 holes on a **9 × 9 mm square**. Propeller clearance gauge Ø127 mm | 17 g |
| 1 | ESC with regulated BEC | 2S, ≤18 × 30 × 9 mm, insulated floor mounting, adequately rated for measured peak current and simultaneous servo load | 8 g |
| 2 | EMAX ES9051 **digital** | 19.76 × 19.70 × 8.34 mm modeled installed case, 28 mm across ears. Compression covers and shims. Use regulated 5 V | 8.2 g |
| 1 | Nose camera | 14 × 14 × 14 mm body, Ø11.6 mm lens gauge, Ø13.2 mm aperture. Use a fitted foam stop and retaining tape | 5 g |
| 1 | Receiver with elevon mixing or compatible radio | ≤15 × 26 × 8 mm. Secure on foam tape behind the pack, restrain aerials clear of controls | 4 g |
| 1 set | Joining and control hardware | Nine straight Ø2 × 30 mm reference wood pins and four short Ø2 mm hinge pin gauges, four M2 × 10 carrier screws, four M2 motor screws sized to the winding clearance, two adjustable Ø1 mm pushrods, articulated ends, servo arms, M2 fasteners, eight small lid screws, adhesive, connectors and leads | 20 g |

**Reference dimensions.** The [Molicel M65A sheet](https://www.molicel.com/wp-content/uploads/Product-Data-Sheet-of-INR-21700-M65A-80153-0.1_250805.pdf) lists 23.4 Wh typical, 23.0 Wh minimum, Ø21.70 × 71 mm maximum and 74.5 g maximum per cell. That leaves 11 g in the budget for pack construction at maximum cell mass. Specify a professionally built, insulated 2S pack rated for measured peak current and a compatible balance charger. Verify the finished pack drawing and actual mass before ordering the rest of the installation. The [EMAX ES9051 manufacturer sketch](https://cdn.shopify.com/s/files/1/0469/7358/3518/t/3/assets/EMX-SV-0272-DES-1.jpg?v=1598527212) gives 19.76 mm body length, 8.34 mm thickness, 23.50 mm flange hole pitch and a 4.0–5.5 V operating range. The table in the same sketch lists 19.74 × 8.34 × 23.25 mm overall. Use regulated 5 V, not 6 V or the bare pack. Order the **digital ES9051** (not the ES9051 II analog, SG90, or a continuous-rotation model). [EU product listing](https://zeller-modellbau.com/servos/digital-servos/emax-es9051-digital-servo-41g-84-mm-009sec-08kg-36-53v/). A video transmitter, flight controller or GPS needs a separate space, power and balance review.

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

[Rotorama](https://www.rotorama.de/product/gemfan-toothpick-4024-2) lists 1404 and larger motors. Gemfan specifies a 1505 at 3600 KV as its reference. The exact Kestrel motor and KV are still open. Require a compatible 2S load curve before running it. On a restrained stand, check whether it reaches **1.72 N (175 gf)** without exceeding motor, ESC or pack limits. Compare total electrical power at the same trimmed airspeed before choosing a cruise prop. Record battery voltage, thrust and watts across the usable pack voltage range. Static thrust alone cannot predict propeller efficiency in cruise.

### Dry fit in this order

1. **Nose and battery.** Fit the camera through the bay and check the Ø13.2 mm lens aperture. The pack occupies X = 25.87–71.87, Y = −38.55 to +37.45 and Z = −11 to +12.5. Use thin bonded retention patches on the rib crowns and fitted end stops, or a separately secured tray if the bond is insufficient. Only 0.55 mm is available under the nominal pack. Check the real stack and pull-test retention in every direction. Do not rely on the hatch.
2. **Servo installation.** Print [the servo sample](fit/servo_fit.stl) and a matching screw-down cover before the center. The 28 mm ear envelope is a fit allowance; the spline offset, hub/arm interface and lead exit are estimates. Check the actual servo against the sample rather than treating the CAD gauge as an exact replica.
   - Nominal pocket is 20.4 × 20.35 mm with a separate flange relief. Lower the servo into the cradle with the spline outward. Fit thin bottom shims and cover liners until the case stays still without binding. The compression cover retains the servo; the ears don't need screws. If the plug does not pass, route or re-pin it without cutting into the skin or damaging the cable.
   - Servo cover screws sit at X = 84 and 110.65, Y = ±62. Hatch screws sit at (40, ±47) and (93, ±36). All eight printed lid holes, matching pilot bores and four motor screw bores are Ø1.90 mm for M2. A 1.90 mm bore is undersize for free passage of an M2 thread. Check fit with the sample and open the through-holes if a screw binds before clamping. Check thread purchase in the printed bosses. The dowel, linkage and carrier through-bores retain their own diameters.
3. **Joints.** R24 removes the separate transverse socket-end diaphragms. A socket terminates at the nearest compatible existing diagonal web that provides its full minimum depth; its tube is clipped at the distal web face and its bore at the near face. The two forward center socket positions changed to match existing webs. The [generated socket ledger](evidence/socket-geometry.json) records the local planes and minimum clear depths (16.37–44.12 mm for the seam sockets). The 30 mm reference pin gauges engage each mating side by 15 mm. The ordinary flat seam closure faces remain. Use matching R24 parts; these new joints are not physically strength-tested.
4. **Controls.** R24 retains the centered pivot, rounded nose and 1.5 mm neutral end gaps. The hinge socket ends now follow the same lattice termination method; the fixed tip web has a local dogleg. Minimum clear bore depths are 5.97–23.61 mm, including the longer retractable channels in the moving parts. The underside loading openings remain. These provisional wooden pin gauges have not been qualified for flight, and retention, wear and durability remain unverified. The CAD checks are geometric only.
5. **Motor carrier.** Fit the motor to the plate before docking. The four inner holes are on a 9 × 9 mm square. Seat the inner heads in the four recesses facing the aircraft. Check actual head diameter, driver clearance and winding depth. Clock the radial exit upward. Thread the unterminated leads through the carrier relief into the enclosed 4.8 × 4.5 mm tunnel on the upper centerline. The gauge represents a 3.9 mm bundle. The tunnel exits inside the electronics bay, beneath the continuous hatch. Protect the entry and check actual wire bend radius and bell clearance. Seat the round plate against the rear face. Secure the carrier **from the rear at all four corners**, parallel to X at Y = ±10 and Z = ±8.5 mm. There is no underside pin. Each recessed corner has a Ø2.20 clearance hole over a Ø1.90 × 7.6 mm blind pilot. M2 × 10 gives 6.85 mm nominal engagement and 0.75 mm bottom clearance. The modeled head is Ø3.8 × 2.0 mm. The pilot gauge represents the screw core. Check head, driver, point length and thread pullout with the socket coupon. Tighten diagonally and inspect for splitting or loosening. Remove the prop before servicing.
6. **Propulsion and balance.** The propeller disk begins at X = 181. Confirm the real swept volume under flex. Select pitch, KV and current limits from a matched 2S test curve. Verify thrust, current, temperatures and loaded voltage on a restrained stand. Half the reference weight corresponds to about 1.72 N static thrust. No drive combination has demonstrated that here. Align the four corners of the new grip flange with the shallow belly crosses at X = 49 and 101, Y = ±5. Dry-fit, then bond and allow to cure. Two transverse feet support the model on a level surface, with a thin triangular-web grip between them. The vertical index on both grip faces is at X = 84.50 mm. The ground-contact plane is 17 mm below the flat belly; disconnect power and park the two-blade propeller horizontally for display. It is not landing gear. The printed grip and glue joint have not been physically load-tested. Balance at X = 84.5 and Y = ±26. The other dimples indicate the centerline. The reference mass model gives 354.20 g at the unchanged hardware placement; it is not balanced at the target. Recheck with the actual installation.

**Rounded elevons.** The curved nose is generated about a line between the vertical midpoints of the hinge end sections. The fixed recess uses the same axis. The trailing edge and overall wing outline are retained, but the hinge gap and local section shape have changed. The previous R20 aerodynamic and structural results do not validate the new hinge assembly.

![Exploded motor carrier, round plate, four rear screws and wire route](docs/mount.png)

The exploded view separates the carrier from the stationary lead gauge. Return to the assembled view to check the wire exit.

## A1 mini printing

The [nominal build volume](https://cdn1.bambulab.com/documentation/quick-start-f507128172bdf/Quick%20start%20guide%20-%20A1%20mini-EN.pdf) is 180 × 180 × 180 mm. Import one file at a time at 100%, preserving its supplied orientation. All four primary parts stand on a seam face, printing from root toward tip.

| Part | Build X × Y × Z, mm | PLA volume estimate each |
|---|---:|---:|
| Inner wing half | 31.25 × 167.30 × 155 | 33.56 g |
| Outer panel | 34.01 × 135.00 × 155 | 20.34 g |
| Elevon | 17.15 × 65.14 × 174 | 6.21 g |
| Hatch | 4.50 × 103.44 × 103.65 | 4.90 g |
| Servo cover | 9.10 × 33.80 × 27.00 | 0.84 g |
| Motor carrier | 23.40 × 26.40 × 5.40 | 2.71 g |
| Grip / stand | 52 × 26 × 16.94 | 2.61 g |

Start with the paired [center](fit/center_root_fit.stl) and [panel](fit/left_root_fit.stl) joint samples, [servo sample](fit/servo_fit.stl) and [motor socket](fit/motor_socket_fit.stl). Check bead continuity, socket diameter, plug passage and a cured destructive joint test before a full print. The outboard joint samples extend past the new variable-depth sockets. [Left centerline sample](fit/mid_left_fit.stl) and [right centerline sample](fit/mid_right_fit.stl) reproduce the new middle joint. They cannot establish full-wing strength.

### A1 mini slicer settings by file

These are starting settings for standard PLA. The **1 top / 1 bottom shell layer** setting worked on earlier wing and elevon geometry. On this revision it is a starting point. For one-layer caps, set the top and bottom minimum shell thicknesses to 0 mm so they do not override the layer counts. Use the supplied print orientation, a 0.4 mm nozzle, Arachne walls, nominal 0.42 mm line width and **0.20 mm first and subsequent layers** as a starting point. The 0.25 mm dimension is CAD thickness. At 0.20 mm layers, inspect the glue faces and lattice-terminated socket ends. Actual layer count and fill depend on slicer settings. Disable adaptive layers. Start at 15 mm/s for the first layer and 15–20 mm/s for bridges. Use the calibrated PLA preset for flow, temperatures and cooling. Speeds below are outer wall limits. Brims are outer only. Use manual supports only where indicated and accessible for removal.

| File stem (print both sides where listed) | Wall loops | Top / bottom layers | Infill | Outer wall | Brim | Support and preview checks |
|---|---:|---:|---:|---:|---:|---|
| `left_center`, `right_center` | 1 | 1 / 1 | 0% | 25 mm/s | 3 mm | Support accessible servo ledges if needed. Keep the motor tunnel open. Unverified: check both seam faces before printing. |
| `left_panel`, `right_panel` | 1 | 1 / 1 | 0% | 25 mm/s | 6 mm | Off. Check the root, elevon recess, diagonal webs and final tip layers. |
| `left_elevon`, `right_elevon` | 1 | 1 / 1 | 0% | 20 mm/s | 6 mm | Off. Check both caps, horn root, 1.3 mm eye and trailing edge. |
| `02_hatch` | 1 | 1 / 1 | 0% | 20 mm/s | 12 mm | Support the curved return if needed. Only about 5.6 mm² initially touches the bed. |
| `left_cover`, `right_cover` | 1 | 1 / 1 | 0% | 20 mm/s | 4 mm | Support clamp ribs if needed. Keep arm slots clear. |
| `03_motor` | 4 | 4 / 4 | ≤20% | 25 mm/s | 3 mm | Check both sets of counterbores for bridging and elephant foot. Check flatness, cable relief and screw access. |
| `04_grip` | 3 | 4 / 4 | ≤20% | 30 mm/s | 0 mm | Off. Keep the bonding face flat. |
| `mid_left_fit`, `mid_right_fit`, `center_root_fit`, `left_root_fit` | 1 | 1 / 1 | 0% | 25 mm/s | 3 mm | Off. Check seam coverage and pin fit before gluing. |
| `servo_fit`, `motor_socket_fit` | 1 | 0 / 0 | 0% | 25 mm/s | 3 mm | Match center supports. Test actual servo, leads, carrier and corner screws. |
| `m2_fastener_fit` | 3 | 3 / 3 | 0% | 20 mm/s | 3 mm | Off. Try the actual 2 mm SPAX screw in the strip before using a boss. |

**Use 0% sparse infill for the wings and most other parts.** The internal webs are modeled in CAD. Bambu Studio’s top and bottom shell layers are a separate setting: use **1 top and 1 bottom** for panels and elevons so the thin caps get solid paths rather than just outlines. Check both glue faces in Preview, especially on the full center body. For the motor mount and grip, use at most 20% sparse infill as a starting point. Verify the screw bosses and bonding face in the slicer preview; these settings are not strength-tested.

The [29-file bed audit](evidence/print-fit.csv) includes all eleven STL/3MF pairs and seven fit coupons. The center has 3.40 mm of edge margin after its 3 mm brim. The 174 mm elevons leave 6 mm of vertical clearance. Check purge and exclusion areas. Reduce acceleration if the tall parts wobble. The previous rectangular-bay hatch fixture is incompatible.

- The model includes sealed hollow cells. Preserve the negative inner surfaces when importing. Do not separate the enclosed voids into positive parts. Verify a layer preview against the cutaway. Layer bonds cross the spanwise bending load. Prove a complete bonded spare under distributed load and torsion. The model estimates about 0.23 N·m at the center joint from aerodynamic lift at 1 g. This is no strength rating. Include maneuver, gust, launch and landing loads in a test plan.

## Flight and energy budget

**Three-hour test criterion.** The 2S1P reference provides 46.8 Wh typical. Hold 20% in reserve and budget 2 Wh for launch, climb and approach. That leaves 35.44 Wh for cruise, or **11.81 W** over three hours. At the 46 Wh minimum rating the limit falls to 11.60 W. A 36 Wh pack under the same rules allows 8.93 W. Capacity at the real load, temperature and cutoff may be lower. Replace both allowances with measurements.

R24 changes the printed mass and hinge geometry. The R20 energy calculations are historical, not revalidated for the new hinges. The previous R16 energy estimates are historical and not measured flight performance. See the [updated mass ledger](evidence/reference-mass.csv) and [model output](evidence/aero.txt). The reference pack placement is unchanged and the finished aircraft must be independently balanced and structurally assessed. No endurance, strength or launch capability is established by this revision.

## Reproduce the checks

Use Python 3.12. Install the pinned build dependencies once, then run the single entry point from the repository root:

```sh
python -m pip install -r requirements.txt
python build.py
```

This regenerates the eleven print meshes, fit fixtures, 3MF archives, offline viewer and technical drawing; checks the exported nose, geometry, clearances and print envelope; and stops immediately if a step fails. It uses the same source modules as before and does not change design parameters. You can also invoke it from another working directory by supplying the path to `build.py`.

Optional modes:

| Command | Purpose |
|---|---|
| `python build.py --dry-run` | List the ordered steps without changing files |
| `python build.py --analysis` | Build and repeat the documented analytical studies |
| `python build.py --test` | Build and run the numerical and browser regression tests |
| `python build.py --all` | Run both optional groups after the build |

For analysis and tests, install the additional dependencies once:

```sh
python -m pip install -r requirements-analysis.txt -r requirements-validation.txt
python -m playwright install chromium
python build.py --all
```

Individual scripts remain available under `source/` for targeted work. The entry point does not install dependencies, commit files or push to GitHub automatically.

[Mesh checks](evidence/mesh-checks.txt) · [Fixtures](evidence/fixtures.txt) · [Clearances](evidence/clearances.txt) · [Aerodynamics and balance](evidence/aero.txt) · [Viewer test](evidence/preview-check.txt)

The clearance script checks 52 static solids, pack and servo insertion, lattice-terminated bores and closed web stops and 101 linkage positions per side. It also checks the actual exported STL envelope and an independent circle/sphere linkage calculation. [Shared design inputs](source/design.py) supply the production geometry, reference equipment, print envelope and viewer surface metadata. 3MF ZIP timestamps are fixed so an identical build can produce identical archives. The static overlap threshold is 0.00001 mm³. Nominal gauges omit manufacturing tolerances, solder joints, moving wire loops, actual retaining clips and detailed clevis shapes. The online viewer supports Shift/right-drag panning, a Pan button, cursor-centered zoom, two-finger pinch and pan, smooth exploded/lid transitions, and snapshot export. Pins are depth-tested in solid view; X-ray reveals concealed hardware. The viewer solves the arm angle at fixed pushrod length as the elevon moves. Explode hides the disconnected rods.

Set `CHROMIUM_EXECUTABLE` for a local browser. The included GitHub Actions
workflow runs the checks, repeats packaging and runs the offline viewer test.
The [R10 comparison](evidence/optimization.md) and kestrel620 CSV files are historical. R24 retains the R13 nominal planform screen. The r20 CSV files retain the historical R20 mass.

## From digital prototype to proven airframe

| Priority | What to improve | Evidence that would settle it |
|---|---|---|
| 1. Slicer release | Verify the actual toolpaths, not just the bounding box. Start with hatch adhesion, wall continuity and solid seam faces. Compare the 0.25 mm caps with the previous 0.80 mm joint samples for peel and bending resistance. | Archive a named A1 mini profile and layer previews of the hatch edge, both seam faces, thin webs and horns. |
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

The corrected linkage sweep reads neutral ball centers from the same generated geometry as the offline viewer. **42.67 mm is ball center to ball center, not bare rod cut length.** Verify the final length with the real articulated ends installed.
