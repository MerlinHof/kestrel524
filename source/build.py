"""Kestrel R7. X aft, Y port, Z up. All dimensions in mm."""

import json
from pathlib import Path
from math import *
import numpy as np
import trimesh as tr
import manifold3d as md
from design import current_wing
from shapely import Polygon, constrained_delaunay_triangles

M = md.Manifold
wing = current_wing()
B = wing.B
E0, E1 = wing.e0, wing.e1
le, te = wing.le, wing.te
CG = 84.5
A = {}
hardware = {}
for folder in ["fit", "STL", "3MF", "evidence"]:
    Path(folder).mkdir(exist_ok=True)


def box(x, X, y, Y, z, Z):
    return M.cube((X - x, Y - y, Z - z)).translate((x, y, z))


def cylinder(a, b, r, axis="y", u=0, v=0):
    rod = M.cylinder(b - a, r, quality=32)
    if axis == "x":
        return rod.rotate((0, 90, 0)).translate((a, u, v))
    if axis == "y":
        return rod.rotate((-90, 0, 0)).translate((u, a, v))
    return rod.translate((u, v, a))


def union(items):
    return M.batch_boolean(items, md.OpType.Add)


def mirror(m):
    return m.mirror((0, 1, 0))


def mesh(s):
    a = s.to_mesh64()
    return tr.Trimesh(a.vert_properties[:, :3].copy(), a.tri_verts, process=False)


def add(n, s, axis="y", coupon=False):
    assert s.status() == md.Error.NoError, n
    s = s.simplify(0.006)
    m = mesh(s)
    for y in [-B / 3, B / 3]:
        m.vertices[abs(m.vertices[:, 1] - y) < 0.012, 1] = y
    if not coupon:
        A[n] = m.copy()
    m.apply_transform(
        tr.geometry.align_vectors(
            dict(y=[0, 1, 0], Y=[0, -1, 0], X=[-1, 0, 0], Z=[0, 0, -1])[axis], [0, 0, 1]
        )
    )
    m.apply_translation(-m.bounds[0] + np.r_[90 - m.extents[:2] / 2, 0])
    path = ("fit/" if coupon else "STL/") + n + ".stl"
    m.export(path)
    a = tr.load(path)
    contact = a.area_faces[(a.triangles[:, :, 2] < 0.001).all(1)].sum()
    print(
        n,
        a.extents.round(2),
        "bed mm2",
        round(contact, 1),
        "watertight",
        a.is_volume,
        "PLA g",
        round(a.volume * 0.00124, 2),
        flush=True,
    )
    assert a.is_volume and contact > 1 and max(a.extents) < 180, n
    assert sum(i.volume() > 1e-6 for i in s.decompose()) == 1, n


def loft(rows):
    # Identical vertex order in each XZ section. Triangulate concave ends.
    rows = np.array(rows)
    n = len(rows[0])
    faces = []
    for i in range(len(rows) - 1):
        for j in range(n):
            a = i * n + j
            b = i * n + (j + 1) % n
            faces.extend([(a, b, b + n), (a, b + n, a + n)])
    for k in [0, len(rows) - 1]:
        p = rows[k][:, [0, 2]]
        index = {tuple(q): k * n + j for j, q in enumerate(p)}
        poly = Polygon(p)
        assert poly.is_valid, rows[k][0]
        for t in constrained_delaunay_triangles(poly).geoms:
            faces.append([index[q] for q in list(t.exterior.coords)[:3]])
    m = tr.Trimesh(rows.reshape(-1, 3), faces, process=False)
    m.fix_normals()
    assert m.is_volume
    return M(md.Mesh64(np.array(m.vertices), np.array(m.faces, dtype=np.uint64)))


def prism(points, y, Y):
    return loft([[(x, s, z) for x, z in points] for s in (y, Y)])


def surf(x, y, d=1):
    return wing.point(y, (x - le(y)) / (te(y) - le(y)), d)[2]


def section(y, inside=False):
    c = te(y) - le(y)
    us = 0.5 - 0.5 * np.cos(np.linspace(0, pi, 49))
    if inside:
        us = (1.15 + us * (c - 3.8)) / c

    def point(u, d):
        x, _, z = wing.point(y, u, d)
        if inside:
            z -= d * (0.52 + 0.22 * max(0, 1 - u / 0.08))
        return x, y, z

    return [point(u, 1) for u in us] + [
        point(u, -1) for u in (us[::-1] if inside else us[:0:-1])
    ]


def hx(y):
    return le(y) + 0.77 * (te(y) - le(y))


def hinge(y):
    x = hx(y)
    return np.array([x + 0.475, y, (surf(x, y) + surf(x + 0.95, y)) / 2])


def aft(y):
    c = te(y) - le(y)
    return [
        wing.point(y, u, d)
        for d in (1, -1)
        for u in (
            np.linspace(0.77 + 0.95 / c, 1, 15)
            if d == 1
            else np.linspace(1, 0.77 + 4 / c, 15)
        )
    ]


def web(points, width=0.60):
    return loft(
        [
            [
                (x + dx, y, z)
                for dx, z in [
                    (-width / 2, -25),
                    (width / 2, -25),
                    (width / 2, 40),
                    (-width / 2, 40),
                ]
            ]
            for y, x in points
        ]
    )


# Pitch measured along aircraft X and Y. Both families share one global datum.
PITCH = 14.0
WIDTH = 0.42
PHASE = 3.23


def lattice():
    # Extrude a planar union once, before clipping against any part.
    strips = []
    for slope in (-1, 1):
        for i in range(-20, 36):
            x = PHASE + i * PITCH
            w = WIDTH / sqrt(2)
            points = [
                (x + slope * y + dx, y)
                for y, dx in [(-270, -w), (-270, w), (270, w), (270, -w)]
            ]
            strips.append(md.CrossSection([points]))
    return (
        md.CrossSection.batch_boolean(strips, md.OpType.Add)
        .extrude(65)
        .translate((0, 0, -25))
    )


from shapely.geometry import MultiPoint, box as rect
from shapely.geometry.polygon import orient


def mask(p, z=-25, Z=40):
    return (
        md.CrossSection([list(orient(p).exterior.coords)[:-1]])
        .extrude(Z - z)
        .translate((0, 0, z))
    )


# Rounded convex envelope around camera access, transverse pack, RX and ESC.
bay = MultiPoint(
    [
        (x, y * s)
        for x, y in [(20, 4), (25.8, 34), (62, 37), (81, 32), (103, 10)]
        for s in (-1, 1)
    ]
).convex_hull.buffer(9, quad_segs=12)
pocket = rect(88, 59, 105, 76).buffer(2.4, quad_segs=6)


def both(s):
    return s + mirror(s)


def motor_route(radius):
    # Radial exit, bend forward over the trailing edge, then through the skin.
    points = [
        (166, 10.45, 0),
        (166, 12, 2.4),
        (164, 14, 4.7),
        (161, 14, 5.5),
        (144, 14, 5.5),
        (139, 14, 4.6),
        (135, 14, 1.3),
        (131, 14, 0),
        (116, 14, 0),
        (109, 11, 0),
        (103, 9, 0),
    ]
    balls = [M.sphere(radius, 12).translate(p) for p in points]
    return union([M.batch_hull([a, b]) for a, b in zip(balls, balls[1:])])


def aircraft():
    # One nose-to-tip skin loft across BOTH wings, no seam datum or root condition.
    ys = np.unique(
        np.r_[
            0:13:1, 14:86:3, 87, 91, 110, 135, 170, 200, 220, 224:258:2, 258:264:0.5, B
        ]
    )
    ys = np.r_[-ys[:0:-1], ys]
    outer = loft([section(y) for y in ys])
    hollow = loft([section(y, True) for y in ys if abs(y) <= 261])
    grid = lattice()
    # Hardpoints are local bearing surfaces. The only internal frame is the lattice.
    seats = both(mask(pocket.buffer(0.85), -3.4, -2.62))
    socket = box(143, 158, -6.8, 6.8, -6, 6)
    pinboss = cylinder(-18, 18, 2.7, "z", 150, 0)
    hard = union(
        [
            seats,
            socket,
            pinboss,
            box(0, 14, -9, 9, -8, 10),
            box(154, 158, -12, 12, -16, 16),
        ]
    )
    skin = outer - hollow
    # Retain short ribs on the inside of the hatch and servo covers.
    lined = skin + (outer ^ grid)

    def cover(poly, depth, lower):
        cap = mask(poly.buffer(-0.30), lower)
        return (cap ^ lined) - (outer.translate((0, 0, -depth)))

    hatch = cover(bay, 1.42, 6)
    hatch -= box(0, 120, -50, -45.28, 0, 25)
    lid = cover(pocket, 1.05, 3) - box(94.5, 105.5, 74.4, 78.9, 0, 20)
    body = lined + (outer ^ hard)
    # Blind floor: retain the outer skin and the same grid beneath the equipment.
    body -= mask(bay, -11.55)
    # Interior strap anchors, bridged in the direction of print growth.
    # Each window threads along X. No tool intersects the lower skin.
    for x in (16.6, 67.5):
        foot = box(x - 1.6, x + 1.6, 8, 21, -12.78, -11.50)
        bridge = box(x - 1.15, x + 1.15, 8, 21, -11.7, -8.25) - box(
            x - 2, x + 2, 9.3, 19.7, -11.45, -9.6
        )
        body += both(foot + bridge)
    # Short contoured landing pads grow directly from the inner skin.
    pads = union(
        [
            box(9, 13, -5, 5, 8, 20),
            box(109.8, 114, -6, 6, 8, 20),
            both(box(48, 64, 43, 47, 8, 20)),
        ]
    )
    ledges = (outer.translate((0, 0, -1.55)) - outer.translate((0, 0, -2.36))) ^ pads
    ties = pads - mask(bay.buffer(0.05))
    body += ledges + ((outer - outer.translate((0, 0, -2.4))) ^ ties)
    body -= both(mask(pocket, -2.52))
    # Only open windows through the intersected webs, no ducts.
    body -= both(box(89, 98.5, 19, 60, -1.3, 3.55))
    body -= motor_route(2.6)
    body -= box(4, 21, -8.1, 8.1, -7.1, 9.1)
    body -= cylinder(-2, 6, 6.6, "x", 0, 1)
    body -= both(web([(91, hx(91) + 60), (220, hx(220) + 60)], 120))
    # End the fairing at the thrust shoulder. The keyed pocket takes torque.
    body -= box(156.6, 170, -12.1, 12.1, -19, 20)
    body -= box(144.7, 160, -5.25, 5.25, -4.25, 4.25)
    body -= cylinder(-20, 20, 1.18, "z", 150, 0)
    for x, y in [(CG, 26), (CG, -26), (30, 0), (96, 0)]:
        body -= M.sphere(1.65, 24).translate((x, y, -14.38))

    # Elevons share the exact same globally phased lattice.
    def core(y):
        return [
            (t, y, surf(t, y, d) - d * 0.61)
            for d in (1, -1)
            for t in np.linspace(hx(y) + 5.2, te(y) - 3.4, 13)[::d]
        ]

    moving = loft([aft(y) for y in (E0, E1)]) - (
        loft([core(y) for y in (E0 - 1, E1 + 1)]) - grid
    )
    return body, outer, hatch, lid, moving


def split_and_socket(body, outer):
    j = B / 3
    # Joint-only manufacturing step. Collars cross several diagonal walls.
    stations = [(76, -1.6), (115, 2.35), (128, -1.25)]
    collars = []
    holes = []
    for x, z in stations:
        collars.append(cylinder(j - 18, j + 18, 2.55, "y", x, z))
        holes.append(cylinder(j - 16, j + 16, 1.22, "y", x, z))
    joined = (body + (outer ^ both(union(collars)))) - both(union(holes))
    left, rest = joined.split_by_plane((0, 1, 0), j)
    right, center = rest.split_by_plane((0, -1, 0), j)
    print(
        "Pre-cut volume",
        body.volume(),
        "jointed",
        joined.volume(),
        "split delta",
        sum(v.volume() for v in (left, right, center)) - joined.volume(),
        flush=True,
    )
    assert abs(sum(v.volume() for v in (left, right, center)) - joined.volume()) < 1e-4
    add("01_center", center)
    add("left_panel", left)
    add("right_panel", right, "Y")
    add("left_root_fit", left ^ box(0, 200, j, j + 19, -30, 30), coupon=True)
    add("center_root_fit", center ^ box(0, 200, j - 19, j, -30, 30), "Y", True)
    for name, side in [("left", 1), ("right", -1)]:
        for i, (x, z) in enumerate(stations, 1):
            hardware[f"{name}_dowel_{i}"] = cylinder(
                side * j - 15, side * j + 15, 1, "y", x, z
            )
    return j


if __name__ == "__main__":
    body, outer, hatch, lid, elevon = aircraft()
    print("whole airframe", body.status(), body.volume(), flush=True)
    J = split_and_socket(body, outer)
    add("02_hatch", hatch)
    add("left_cover", lid)
    add("right_cover", mirror(lid), "Y")
    plate = (
        cylinder(156.75, 163, 11.4, "x")
        - cylinder(157.85, 160.6, 9.25, "x")
        - cylinder(157.8, 164, 3.1, "x")
    )
    for y in (-4.5, 4.5):
        for z in (-4.5, 4.5):
            plate -= cylinder(157.8, 164, 1.15, "x", y, z)
    plate = (plate + box(145, 157, -5, 5, -4, 4)) - cylinder(-6, 6, 1.18, "z", 150, 0)
    for y in (-4.5, 4.5):
        for z in (-4.5, 4.5):
            plate -= cylinder(144, 160.6, 2.1, "x", y, z)
    add("03_motor", plate, "X")
    outline = np.array(
        [(43, -13.3), (79, -13.3), (78, -18), (72, -25.5), (55, -26), (47, -21)]
    )
    for _ in range(4):
        following = np.roll(outline, -1, axis=0)
        outline = np.stack(
            (0.75 * outline + 0.25 * following, 0.25 * outline + 0.75 * following),
            axis=1,
        ).reshape(-1, 2)
    grip = prism(outline, -2.8, 2.8) + box(42, 80, -6, 6, -14.5, -13.06)
    add("04_grip", grip, "Z")
    x, y, z = hinge(99)

    def base(t):
        return surf(t, y) + 0.32

    horn = prism(
        [
            (x + 1.6, base(x + 1.6)),
            (x + 13, base(x + 13)),
            (x + 13, base(x + 13) + 1.4),
            (x + 4, z + 4),
            (x + 1.7, z + 11),
            (x - 1.6, z + 11),
            (x - 1.6, z + 8),
        ],
        98,
        100,
    ) - cylinder(97, 101, 0.65, "y", x, z + 9)
    for name, side in [("left", 1), ("right", -1)]:
        for key, m in [("elevon", elevon), ("horn", horn)]:
            add(
                name + "_" + key,
                m if side == 1 else mirror(m),
                "y" if side == 1 else "Y",
            )

        def handed(s):
            return s if side == 1 else mirror(s)

        hardware[name + "_servo"] = handed(box(87, 106, 58, 74, -2.1, 5.9))
        hardware[name + "_lead"] = handed(box(89.75, 97.75, 24, 58, -1, 3))
        hardware[name + "_arm"] = handed(box(99, 101, 75, 77, 2, 15))
        rod = tr.creation.cylinder(
            radius=0.5,
            segment=[[100, side * 77.65, 15], [x, side * 97.35, z + 9]],
            sections=16,
        )
        hardware[name + "_rod"] = M(
            md.Mesh64(np.array(rod.vertices), np.array(rod.faces, dtype=np.uint64))
        )
    hardware.update(
        pack=box(19, 65, -37.5, 37.5, -11, 12),
        camera=box(4.5, 18.5, -7, 7, -6, 8),
        lens=cylinder(-1, 4.5, 5.8, "x", 0, 1),
        receiver=box(72, 87, 9, 35, -11, -3),
        esc=box(89, 107, -15, 15, -11, -2),
        motor_lead=motor_route(1.95) - cylinder(162, 170, 10.15, "x"),
        lock_pin=cylinder(-14, 12.5, 1, "z", 150, 0),
        motor_can=cylinder(163.2, 181, 10, "x"),
        prop_disc=cylinder(182, 185, 63.5, "x"),
    )
    Path("viewer-geometry.json").write_text(
        json.dumps(
            {
                "span": 2 * B,
                "area": wing.S / 1e4,
                "cg": CG,
                "join": J,
                "hinge": [hinge(E0).tolist(), hinge(E1).tolist()],
            }
        )
    )
    tr.Scene(A).export("layout.glb")
    tr.Scene(A | {k: mesh(v) for k, v in hardware.items()}).export("preview.glb")
