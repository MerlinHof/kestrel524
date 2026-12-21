"""Kestrel R6. X aft, Y port, Z up. All dimensions in mm."""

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


def aircraft():
    # Work on the continuous half-planform. No printer or joint coordinates.
    stations = np.unique(
        np.r_[
            0:13:1, 14:86:3, 87, 91, 110, 135, 170, 200, 220, 224:258:2, 258:264:0.5, B
        ]
    )
    outer = loft([section(y) for y in stations])
    hollow = loft([section(y, True) for y in stations if y <= 261])
    # Swept webs carry the skin from the center through both wing consoles.
    ribs = []
    for x, f in [(76, 0.155), (115, 0.39), (128, 0.61)]:
        ribs.append(
            web(
                [(0, x), (110, x)]
                + [
                    (y, le(y) + f * (te(y) - le(y)))
                    for y in (165, 220, 242, 252, 258, 262)
                ]
            )
        )
    ribs.extend(
        [
            web([(0, 17), (42, 17), (110, 76)]),
            web([(0, 111.7), (54, 111.7), (110, 115)]),
            web(
                [
                    (0, 144),
                    (70, 144),
                    (91, hx(91) - 0.6),
                    (220, hx(220) - 0.6),
                    (255, te(255) - 5),
                ],
                1.35,
            ),
        ]
    )
    # Triangulate the forward box without transverse printed ceilings.
    for y, Y in [(135, 175), (175, 215)]:

        def x(s, f):
            return le(s) + f * (te(s) - le(s))

        for f, g in [(0.14, 0.43), (0.43, 0.14)]:
            ribs.append(web([(y, x(y, f)), (Y, x(Y, g))], 0.53))
    # Integrate the equipment hard points, cable conduit, firewall and bay floor.
    ribs.extend(
        [
            box(16, 112, 0, 42, -14, -11.95),
            box(0, 19, 0, 10, -10, 11),
            box(87, 112, 109, 134, -3.65, 20),
            box(88, 100, 40, 112, -2.4, 4.4),
            box(87.9, 88.65, 0, 111, -20, 20),
            box(111, 157, 0, 6, -3.8, 4.3),
            box(154, 158, 0, 14, -16, 16),
        ]
    )
    body = outer - (hollow - union(ribs))
    body -= box(17.8, 111, 0, 41, -11.8, 30)
    # Keep the bay ends open for wiring. Flat webs anchor the hatch lip.
    body -= box(88.2, 110.8, 110, 133, -2.55, 20)
    body -= box(89, 99, 39, 112, -1.5, 3.5)
    body -= box(109, 158, 0, 4.4, -2.5, 2.7)
    body -= box(4, 20, 0, 8.1, -7.1, 9.1)
    body -= cylinder(-2, 6, 6.6, "x", 0, 1)
    body -= web([(91, hx(91) + 60), (220, hx(220) + 60)], 120)
    # Bonding ledges, balance references and independent strap passages.
    body += box(16.6, 20, 0, 39, 12.9, 13.55)
    body += box(108.8, 112.3, 0, 39, 11.4, 12.3)
    for x in (20.4, 70):
        body -= box(x, x + 2, 8, 19, -15, -11)
    for x, y in [(CG, 26), (30, 0), (96, 0)]:
        body -= M.sphere(1.7, 24).translate((x, y, -14.1))
    body -= box(156.6, 170, 0, 12.1, -19, 20)
    return body, outer


def split_and_socket(half, outer):
    # Manufacture only after completing the load paths and equipment cuts.
    j = B / 3
    stations = [(76, -1.6), (115, 2.35), (128, -1.25)]
    collars = []
    holes = []
    for x, z in stations:
        collars.extend(
            [
                cylinder(j - 18, j + 18, 2.55, "y", x, z),
                box(x - 0.68, x + 0.68, j - 18, j + 18, -20, 20),
            ]
        )
        holes.append(cylinder(j - 16, j + 16, 1.22, "y", x, z))
    joined = (half + (outer ^ union(collars))) - union(holes)
    mid, tip = joined.split_by_plane((0, -1, 0), -j)
    center = mid + mirror(mid)
    add("01_center", center)
    add("left_panel", tip)
    add("right_panel", mirror(tip), "Y")
    add("left_root_fit", tip ^ box(0, 200, j, j + 19, -30, 30), coupon=True)
    add("center_root_fit", mid ^ box(0, 200, j - 19, j, -30, 30), "Y", True)
    for name, side in [("left", 1), ("right", -1)]:
        for i, (x, z) in enumerate(stations, 1):
            hardware[f"{name}_dowel_{i}"] = cylinder(
                side * j - 15, side * j + 15, 1, "y", x, z
            )
    return j


if __name__ == "__main__":
    half, outer = aircraft()
    print("airframe", half.status(), half.volume(), flush=True)
    J = split_and_socket(half, outer)

    # Conformal lift-off panel and two underside bearing strips.
    def lid(y):
        xs = np.linspace(18.15, 110.65, 38)
        return [
            (x, y, surf(x, y) - d)
            for d in (0, 0.86)
            for x in (xs if d == 0 else xs[::-1])
        ]

    hatch = loft(
        [lid(y) for y in [-40.6, -38, -12, -9, -6, -3, 0, 3, 6, 9, 12, 38, 40.6]]
    )
    hatch += box(18.5, 19.7, -38, 38, 13.66, 15.58)
    hatch += box(109.1, 110.3, -38, 38, 12.41, 13.98)
    add("02_hatch", hatch)
    plate = (
        cylinder(156.7, 163, 11.4, "x")
        - cylinder(156, 160.6, 9.25, "x")
        - cylinder(156, 164, 3.1, "x")
    )
    for y in (-4.5, 4.5):
        for z in (-4.5, 4.5):
            plate -= cylinder(156, 164, 1.15, "x", y, z)
    plate -= box(156, 160.35, -3, 3, 8, 13)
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
    elevon = loft([aft(y) for y in (E0, E1)])

    # Open-ended hollow control with a continuous shear web.
    def core(y):
        return [
            (t, y, surf(t, y, d) - d * 0.61)
            for d in (1, -1)
            for t in np.linspace(hx(y) + 5.2, te(y) - 3.4, 13)[::d]
        ]

    void = loft([core(y) for y in (E0 - 1, E1 + 1)])
    spine = web([(y, hx(y) + 10) for y in (E0 - 2, E1 + 2)])
    elevon -= void - spine
    x, y, z = hinge(129)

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
        128,
        130,
    ) - cylinder(127, 131, 0.65, "y", x, z + 9)
    for name, side in [("left", 1), ("right", -1)]:
        for key, m in [("elevon", elevon), ("horn", horn)]:
            add(
                name + "_" + key,
                m if side == 1 else mirror(m),
                "y" if side == 1 else "Y",
            )
        hardware[name + "_servo"] = (
            box(90, 109, 111, 127, -2.1, 5.9)
            if side == 1
            else box(90, 109, -127, -111, -2.1, 5.9)
        )
        hardware[name + "_lead"] = (
            box(90, 98, 40, 111, -1, 3) if side == 1 else box(90, 98, -111, -40, -1, 3)
        )
        hardware[name + "_arm"] = (
            box(103, 105, 128, 130, 1.9, 15.2)
            if side == 1
            else box(103, 105, -130, -128, 1.9, 15.2)
        )
        rod = tr.creation.cylinder(
            radius=0.5,
            segment=[[104, side * 130.65, 14.9], [x, side * 130.65, z + 9]],
            sections=16,
        )
        hardware[name + "_rod"] = M(
            md.Mesh64(np.array(rod.vertices), np.array(rod.faces, dtype=np.uint64))
        )
    hardware.update(
        pack=box(23, 69, -37.5, 37.5, -11, 12),
        camera=box(5, 19, -7, 7, -6, 8),
        lens=cylinder(-1, 5, 5.8, "x", 0, 1),
        receiver=box(72, 87, 9, 35, -11, -3),
        esc=box(89, 107, -15, 15, -11, -2),
        motor_lead=box(106, 159, -4, 4, -1.9, 2.1),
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
