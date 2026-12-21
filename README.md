# Kestrel 528 · R6

**A three-piece, hand-launched electric flying wing for the A1 mini.** The design goal is economical level flight with a nose camera, a removable 2S battery and enough control authority for a practical return and landing. R6 is a digital prototype. It has passed geometry checks. No physical print, load test, propulsion test or flight has been completed.

[Interactive aircraft](https://merlinhof.github.io/kestrel524/) · [Offline viewer](docs/index.html) · [Print files](3MF/) · [Fit samples](fit/) · [Test results](evidence/)

[![Cutaway of Kestrel with the pack in blue, servo wiring in amber and the two outboard trusses exposed](docs/cutaway.png)](https://merlinhof.github.io/kestrel524/)

Select **Cutaway** to inspect the spanwise webs. Add **Hardware** to see clearance gauges, then **Explode** for the seam details. The hardware shapes describe permitted space. Only the ten individual files in [3MF](3MF/) or [STL](STL/) belong on the printer. [Assembly_reference.3mf](Assembly_reference.3mf) preserves their flight positions.

## Design brief and limits

| Requirement | R6 solution | What still needs proof |
|---|---|---|
| Three equal lengths, flat print faces | 528 mm span split at ±88 mm, each part 176 mm tall | Bed exclusions, slicer paths, adhesion and support removal |
| Low mass with a continuous load path | Hollow skins, swept webs, diagonal bracing, reinforced socket collars | Layer adhesion, bending, torsion and fatigue |
| Useful equipment space | 93.2 × 82 mm opening, contoured roof, forward camera pocket and independent strap slots | Actual connectors, cable bends, cooling and retention |
| Efficient cruise | 5.98 dm² projected area, 49 km/h study point at 361 g | Surface drag, trimmed speed, climb reserve and watts in flight |
| Three hours on two 21700 cells | Requires at most 9.6 W average on 28.8 usable Wh | Planning case needs 11.56 W. Three hours remains a stretch goal |
| Stable handling | Estimated 5.2% static margin, washout and raised tips | Stall progression, dynamic stability, launch and wind response |

### Shape before seams

Coordinates are in millimeters. X runs aft from the design nose, Y toward the left wing and Z upward. [The generator](source/build.py) builds one continuous half by symmetry. It lofts the outside, hollows it, preserves structural webs and forms the bays, cable paths and control openings. Only then does `split_and_socket` add the joint details and divide the span. The two inner halves unite into one center. The 87 mm aerodynamic transition is independent of the 88 mm manufacturing station. Moving a joint requires new clearance checks.

The section uses a NACA four-digit thickness polynomial with a finite trailing edge and a custom reflex line of 0.009 × chord × u⁵, where u is fractional chord. The thickness coefficient blends from 12.5% to 11.5%. The central body is deepened for the pack. The flat belly and motor fairing locally depart from the airfoil. The ordinary outer leading edge sweeps 24.2° and the quarter chord about 22.3°. Chord decreases from 157 mm on center to about 95 mm at Y = 220 before the rounded tip. The 2.5° dihedral and 14 mm quadratic tip rise together lift the reference line about 22 mm from seam to tip. Nominal washout is 2.2° at the outer design station. The elevons occupy the aft 23% over 125 mm each, with clearance bevels.

Compared with R5, projected area increases 3.0% and aspect ratio falls from 4.80 to 4.66. At equal lift coefficient the fine lattice predicts about 3% **more** induced drag coefficient. The gain is lower loading at equal mass and more room for structure and equipment. An efficiency improvement over a built R5 remains unproven.

The [lattice study](evidence/aero.txt) gives 118.73 mm mean aerodynamic chord and a neutral point near X = 90.64. At CL 0.52 the fine grid predicts 9.05° incidence to the flow and about 0.35° elevon down. Coarser grids change even the trim sign. Use these numbers to size travel, never as a guaranteed transmitter setting. The solver omits separation, propwash, flexibility and real hinge gaps. [Section sensitivity data](evidence/section-screen.csv) cover idealized 100 mm sections only. At the study speed the mean-chord Reynolds number is about 108,000. A printed leading edge can behave differently.

## Parts and installation

Dimensions below follow X × Y × Z in the assembled aircraft unless specified. The mass column is a **budget**. Weigh each delivered part, including its leads. The listed reference classes do not certify a particular retail assembly.

| Qty | Item | Interface and retention | Budget |
|---:|---|---|---:|
| 1 set | Ten printed pieces | PLA reference at 1.24 g/cm³, modeled volume | 148.6 g |
| 1 | Professionally assembled 2S1P Li-ion pack | Two transverse 21700 cells, insulated pack ≤46 × 75 × 23 mm, leads routed separately. Two 10 mm straps and thin anti-slip pad | 150 g |
| 1 | Brushless pusher and propeller | 2S-compatible 1404-class candidate, Ø20 × 17.8 mm motor gauge, four M2 holes on a **9 × 9 mm square**. Propeller clearance gauge Ø127 mm | 17 g |
| 1 | ESC with regulated BEC | 2S, ≤18 × 30 × 9 mm, insulated floor mounting, adequately rated for measured peak current and simultaneous servo load | 8 g |
| 2 | Thin servos | Each body ≤19 × 16 × 8 mm on its side. Bond to a removable shrink sleeve in the pocket and add a retaining tape bridge | 10 g |
| 1 | Nose camera | 14 × 14 × 14 mm body, Ø11.6 mm lens gauge, Ø13.2 mm aperture. Use a fitted foam stop and retaining tape | 5 g |
| 1 | Receiver with elevon mixing or compatible radio | ≤15 × 26 × 8 mm. Secure on foam tape behind the pack, restrain aerials clear of controls | 4 g |
| 1 set | Joining and control hardware | Six straight Ø2 × 30 mm wood pins, two adjustable Ø1 mm pushrods, keepers, servo arms, M2 fasteners, hinge tape, straps, adhesive, connectors and leads | 18 g |

**Reference dimensions.** The [Molicel M50A sheet](https://www.molicel.com/wp-content/uploads/INR21700M50A_1.4_Product-Data-Sheet-of-INR-21700-M50A-80097.pdf) gives 18 Wh typical per cell. Insulation, tabs, leads and protection must fit too. The [Blue Bird BMS-101DMG](https://www.blue-bird-model.com/products_detail/65.htm) lists a body of 18.6 × 7.6 × 15.7 mm and 4.8–6.0 V operation. Measure mounting ears, spline, arm and lead exit before ordering a pair. Use a suitable regulator. The bare 2S voltage exceeds this servo's rating. A video transmitter, flight controller or GPS needs a separate space, power and balance review.

### Dry fit in this order

1. **Nose and floor.** Slide the camera forward through the bay before inserting the pack. Check the lens field of view and provide strain relief. Thread two straps through the 2 × 11 mm slot pairs at X = 20.4 and 70, clear of the belly grip. Protect the strap edges. The battery gauge spans X = 23–69 and Z = −11 to +12. Strap thickness must fit below the roof. Use lateral foam stops. The hatch carries no battery load.
2. **Servos and leads.** The top openings are 22.6 × 23 mm with floors at Z = −2.55. Point the outputs outward toward Y = ±129. Feed the leads through the 10 × 5 mm ducts before joining the panels. The checked plug gauge is 8 × 4 mm in cross-section. Check connector latches and the bend into each pocket. Keep glue out of the conduits. Secure the receiver and ESC separately behind the battery. Keep the receiver clear of strap tails.
3. **Joints.** Each socket has a nominal 2.44 mm bore, 16 mm depth per side and a 5.1 mm outside collar. A 1.36 mm full-depth web ties each collar to both skins over 36 mm. The three X/Z stations are (76, −1.6), (115, +2.35) and (128, −1.25). Dry-fit straight untapered wood. Reject loose, split or bottomed pins. Use a compatible gap-filling structural adhesive on collars, dowels, webs and the perimeter of both mating faces. Fixture the incidence and dihedral through cure. The bonded shell and webs carry load alongside the pins.
4. **Controls.** Tape the upper hinge along the gap. Bond each horn to the moving surface only, filling the small bedding gap. Start with a 13 mm servo arm, 9 mm horn lever and 53 mm pin-center distance. Fit positive keepers. The linkage model requires roughly ±16° servo rotation for ±25° elevon movement. This is a geometric sweep, not recommended flight rates. Check backlash, horn adhesion and clearance with the real linkage. For nose-up both trailing edges rise. For right roll the right edge rises and the left drops.
5. **Propulsion.** Route motor leads through the 8.8 × 5.2 mm tunnel and plate relief. Fit the screws from inside the plate before bonding its ring to the aft face. Check screw length against the actual winding clearance. The modeled propeller disk begins at X = 182. Confirm the real swept volume under flex. The diameter gauge establishes space only. Select pitch, motor KV and current limits from a matched 2S test curve. Verify thrust, current, temperatures and loaded pack voltage on a restrained test stand. A target static thrust of half the reference weight is about 1.77 N. No drive combination has demonstrated that here.
6. **Close and balance.** Bond the rounded grip on the flat belly at X = 42–80. Seat the hatch on its front and rear ledges, shim if needed and tape both edges. Support the complete aircraft at the two belly marks X = 84.5, Y = ±26. The other two marks indicate the centerline. Check left-right balance independently. The reference mass model gives 360.6 g and X = 84.52. Recalculate with actual masses before moving the pack. The fixed slots limit adjustment.

## A1 mini printing

The [nominal build volume](https://cdn1.bambulab.com/documentation/quick-start-f507128172bdf/Quick%20start%20guide%20-%20A1%20mini-EN.pdf) is 180 × 180 × 180 mm. Import one file at a time at 100%, preserving its supplied orientation. All three primary parts stand on a seam face. The center prints from negative to positive Y.

| Part | Build X × Y × Z, mm | PLA volume estimate each |
|---|---:|---:|
| Center | 32.66 × 169.65 × 176 | 62.82 g |
| Panel | 30.65 × 158.47 × 176 | 29.61 g |
| Elevon | 13.49 × 61.90 × 125 | 6.68 g |
| Hatch | 4.69 × 92.50 × 81.20 | 8.25 g |
| Motor plate | 22.8 × 22.8 × 6.3 | 1.68 g |
| Grip | 38 × 12 × 12.72 | 2.93 g |
| Horn | 11.68 × 14.60 × 2 | 0.16 g |

Start with the paired [center](fit/center_root_fit.stl) and [panel](fit/left_root_fit.stl) joint samples and the [servo sample](fit/servo_fit.stl). Check bead continuity, socket diameter, plug passage and a cured destructive joint test before a full print. The two 19 mm joint samples reproduce the actual seam. They cannot establish full-wing strength.

- A 0.4 mm nozzle, variable-width walls and 0.20 mm layers are a starting experiment. Inspect each layer for the nominal 0.52 mm vertical skin allowance, 0.60 mm webs, thin diagonals, socket walls and trailing edges. Vertical thickness is not constant normal thickness. Leave the modeled cavities hollow. Check solid fill in the hard points, especially the horns and motor plate.
- The center has only 5.17 mm bed margin per end before a brim. Check actual purge and exclusion areas. Use a modest brim where space allows, slow tall layers and check wobble. Avoid automatic support trapped inside sealed cells.
- The 93.2 mm hatch opening creates a difficult return bridge. [Optional center with eight breakaway rails](fit/center_with_breakaways.stl) replaces the standard center for a print trial. The rails grow from the negative-Y edge and stop 0.20 mm below the opposite lip. Check the release gap in the slicer, cut the rails free through the opening and inspect for fragments. Also inspect the servo roofs, nose port and rising tips. Neither center variant has been sliced in Bambu Studio or printed.
- The structural skins are explicit. Diagonals triangulate the outer forward bays while the center keeps the battery path open. Printing along the span puts layer bonds across the bending load. Prove a complete bonded spare under distributed load and torsion. The model estimates about 0.072 N·m per seam from aerodynamic lift at 1 g. This is no strength rating. Include maneuver, gust, launch and landing loads in a test plan.

## Flight and energy budget

The reference wing loading is **60.3 g/dm²**. This is a fast small wing. A comfortable hand launch with the full pack remains uncertain. Even assuming a maximum lift coefficient of 1.0, estimated stall speed is about 35 km/h. At 0.8 it is about 40 km/h. Neither maximum lift coefficient has been measured. Establish glide behavior and control authority with a lighter, correctly balanced test configuration first. Keep the propeller removed during setup. Verify failsafe, motor inhibit, radio range and control directions before any powered trial.

For level flight the model uses lift = weight, drag coefficient = CD₀ + CL²/(π e AR), and battery power = drag × airspeed / overall drive efficiency + auxiliary load. At CL 0.52, sea-level density and 36 Wh nominal with 20% held back, the following are **sensitivity cases**, without launch, climb or changes in wind.

| Surface and drive assumption | CD₀ | e | Drive efficiency | Aux | Total | Cruise |
|---|---:|---:|---:|---:|---:|---:|
| Clean, optimistic | .023 | .85 | 61% | 1.5 W | 8.30 W | 208 min |
| Planning | .031 | .78 | 53% | 2 W | 11.56 W | 149 min |
| Rough, lower efficiency | .045 | .70 | 42% | 3 W | 18.75 W | 92 min |

For two hours the complete average electrical load must stay below 14.4 W. For three hours the ceiling is 9.6 W. The planning case needs 43.4 Wh rated for three hours even before adding battery mass. Record watts at trimmed cruise and integrate measured Wh over a complete flight. A lighter filament shifts the balance forward. A modeled 0.95 g/cm³ print would need the pack centered near X = 52.35, which conflicts with the current strap and receiver layout. Redesign retention before attempting that substitution.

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

The clearance script checks 32 static solids, pack and servo insertion, a continuous annulus around six bores and 101 linkage positions per side. The static overlap threshold is 0.00001 mm³. Nominal gauges omit manufacturing tolerances, solder joints, moving wire loops, screw heads and detailed clevis shapes. The viewer shows the rod and servo arm at neutral only.

For the optional browser check, install Playwright and its Chromium browser, then run `python source/test_preview.py`. Set `CHROMIUM_EXECUTABLE` for a local browser. To regenerate the independent section sweep install `requirements-analysis.txt` and run `python source/screen_airfoil.py`.
