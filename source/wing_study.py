"""Small-angle screening and mass-coupled energy sensitivity. No flight release."""

from math import sqrt, pi
import trimesh as tr
from aero import Wing, study
from build import wing, CG

cl = 0.52
for label, w in [
    (
        "R5",
        Wing(
            B=264, slope=0.44, tip=17, ref=0.009, wash=2.2, thickness=0.115, wide=True
        ),
    ),
    ("R10", wing),
]:
    for n, k in [(26, 4), (32, 8), (42, 8)]:
        r = study(w, cl, n=n, k=k, cg=CG if label == "R10" else 86)
        print(label, n, k, {key: round(float(v), 5) for key, v in r.items()})
print("R10 static margin percent", round(100 * (r["NP"] - CG) / wing.mac, 2))
for lift in (0.35, 0.45, 0.52, 0.60):
    t = study(wing, lift, n=32, k=8, cg=CG)
    print(
        "CL",
        lift,
        "alpha, up, peak CL",
        *[round(float(t[q]), 3) for q in ("alpha", "up", "cl_peak")]
    )
frame = tr.util.concatenate(list(tr.load("layout.glb").geometry.values()))
# grams, mm. Change the measured station of every item after assembly.
hardware = {
    "2S": (150, 44.72),
    "motor and prop": (17, 174),
    "ESC and BEC": (8, 98),
    "servo pair": (8.8, 96.5),
    "camera": (5, 11.5),
    "receiver": (4, 80),
    "consumables, retention and wiring": (18, 100),
}
print(hardware)
for density in (1.24, 0.95):
    mass = frame.volume * density / 1000
    total = mass + sum(g for g, x in hardware.values())
    moment = mass * frame.center_mass[0] + sum(g * x for g, x in hardware.values())
    print(
        "density %.2f frame %.2f g at %.2f mm, AUW %.2f g, CG %.2f mm, pack x needed %.2f mm"
        % (
            density,
            mass,
            frame.center_mass[0],
            total,
            moment / total,
            44.72 + (CG * total - moment) / 150,
        )
    )
    weight = total * 0.00981
    speed = sqrt(2 * weight / (1.225 * wing.S * 1e-6 * cl))
    print(
        "g/dm2 %.1f, km/h %.2f, Re MAC %.0f, 1g seam Nm %.4f"
        % (
            total / (wing.S / 1e4),
            3.6 * speed,
            speed * wing.mac * 0.001 / 1.5e-5,
            weight * r["root_mm"] * 0.001,
        )
    )
    for name, cd0, e, eta, aux in [
        ("clean", 0.023, 0.85, 0.61, 1.5),
        ("planning", 0.031, 0.78, 0.53, 2),
        ("rough", 0.045, 0.70, 0.42, 3),
    ]:
        drag = weight * (cd0 + cl**2 / (pi * wing.ar * e)) / cl
        watts = drag * speed / eta + aux
        print(
            "%s D %.3f N, electrical %.2f W, %.0f min, 3h rated %.1f Wh at fixed mass"
            % (name, drag, watts, 60 * 0.8 * 36 / watts, 3 * watts / 0.8)
        )
