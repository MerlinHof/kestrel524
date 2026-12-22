"""Kestrel R20. X aft, Y port, Z up. All dimensions in mm."""

import json
from pathlib import Path
from math import *
import numpy as np
import trimesh as tr
import manifold3d as md
from design import (
    ARM_BALL as ARM_BALL_MM, ARM_PIVOT, BELLY_Z_MM, HARDWARE_BOXES,
    PRINT_ENVELOPE_MM, PRINT_WALL_MM, SEAM_CAP_MM, HINGE_FACE_MM,
    DOWEL_BORE_DEPTH_MM, DOWEL_COLLAR_DEPTH_MM, DOWEL_COUPON_DEPTH_MM, SERVO_BASE_Y, SERVO_CASE_LOW_Z_MM, SERVO_CASE_MM,
    SERVO_CENTER_X, SERVO_EAR_WIDTH_MM, SERVO_EAR_Y_MM, SERVO_OUTPUT_X,
    SERVO_EAR_HOLE_PITCH_MM, SERVO_SHAFT_TIP_FROM_BASE_MM,
    TARGET_CG_MM, AIRFRAME_STEMS, current_wing, print_seams,
)
from shapely import LineString, Polygon, constrained_delaunay_triangles

M = md.Manifold
wing = current_wing()
B = wing.B
E0, E1 = wing.e0, wing.e1
le, te = wing.le, wing.te
SEAMS = print_seams(B)
RECESS_Y, RECESS_END = E0 - 2, E1 + 2
CG = TARGET_CG_MM
A = {}
hardware = {}
for folder in ["fit", "STL", "3MF", "evidence"]:
    Path(folder).mkdir(exist_ok=True)


def box(x, X, y, Y, z, Z):
    return M.cube((X - x, Y - y, Z - z)).translate((x, y, z))


def cylinder(a, b, r, axis="y", u=0, v=0):
    rod = M.cylinder(b - a, r, quality=48)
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
    s = s.simplify(0.003)
    m = mesh(s)
    if n in AIRFRAME_STEMS:
        for y in SEAMS:
            m.vertices[abs(m.vertices[:, 1] - y) < 0.012, 1] = y
    if not coupon:
        A[n] = m.copy()
    m.apply_transform(
        tr.geometry.align_vectors(
            dict(x=[1, 0, 0], y=[0, 1, 0], Y=[0, -1, 0], X=[-1, 0, 0], Z=[0, 0, -1], z=[0, 0, 1])[
                axis
            ],
            [0, 0, 1],
        )
    )
    bed_center = np.asarray(PRINT_ENVELOPE_MM[:2]) / 2
    m.apply_translation(-m.bounds[0] + np.r_[bed_center - m.extents[:2] / 2, 0])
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
    assert a.is_volume and contact > 1 and np.all(a.extents < PRINT_ENVELOPE_MM), n
    assert sum(i.volume() > 1e-6 for i in s.decompose()) == 1, (n, [(i.volume(),i.bounding_box()) for i in s.decompose() if i.volume()>1e-6])


def loft(rows, poles=None, *, offset=False):
    # Identical vertex order in each XZ section. Triangulate concave ends.
    # Inward offsets shed vertices at tight bends. Join ordered contours
    # directly, keeping the exterior facets and every offset corner intact.
    starts = np.cumsum([0]+[len(r) for r in rows])
    faces = []
    for k,(a,b) in enumerate(zip(rows,rows[1:])):
        if not offset:
            assert len(a)==len(b)
            for j in range(len(a)):
                p,q = starts[k]+j, starts[k]+(j+1)%len(a)
                faces.extend([(p,q,q+len(a)),(p,q+len(a),p+len(a))])
            continue
        def parameters(r):
            # Anchor both sides of the trailing edge so no triangles
            # span from the top surface to the underside.
            end = np.argmax(r[:,0])
            assert end and abs(r[end,0]-r[end+1,0])<1e-6
            def arc(v):
                d = np.linalg.norm(np.diff(v,axis=0),axis=1).cumsum()
                return d/d[-1]
            return np.r_[0,arc(r[:end+1]),2,2+arc(np.vstack([r[end+1:],r[0]])),np.inf]
        u,v = parameters(a),parameters(b)
        i=j=0
        while i<len(a) or j<len(b):
            p,q = starts[k]+i%len(a), starts[k+1]+j%len(b)
            if u[i+1]<v[j+1]:
                i+=1
                faces.append((p,starts[k]+i%len(a),q))
            else:
                j+=1
                faces.append((p,starts[k+1]+j%len(b),q))
    vertices = np.vstack(rows)
    for end, k in enumerate([0, len(rows) - 1]):
        n = len(rows[k])
        if poles is not None:
            # One fan per extremum, without a zero-area cap or coincident ring.
            apex = len(vertices)
            vertices = np.vstack([vertices, poles[end]])
            faces.extend((starts[k] + i, starts[k] + (i + 1) % n, apex) for i in range(n))
            continue
        p = np.asarray(rows[k])[:, [0, 2]]
        index = {tuple(q): starts[k] + j for j, q in enumerate(p)}
        poly = Polygon(p)
        assert poly.is_valid, rows[k][0]
        for t in constrained_delaunay_triangles(poly).geoms:
            faces.append([index[q] for q in list(t.exterior.coords)[:3]])
    m = tr.Trimesh(vertices, faces, process=False)
    m.fix_normals()
    assert m.is_volume
    return M(md.Mesh64(np.array(m.vertices), np.array(m.faces, dtype=np.uint64)))


def prism(points, y, Y):
    return loft([[(x, s, z) for x, z in points] for s in (y, Y)])


def surf(x, y, d=1):
    return wing.point(y, (x - le(y)) / (te(y) - le(y)), d)[2]


def inset_section(points, y):
    """Erode the closed print-plane profile by one line width, including its ends."""
    profile = Polygon(np.asarray(points)[:,[0,2]])
    inside = profile.buffer(-PRINT_WALL_MM,join_style="mitre")
    assert inside.geom_type=="Polygon" and not inside.is_empty and inside.is_valid
    xz = np.asarray(orient(inside,sign=-1).exterior.coords)[:-1]
    xz = np.roll(xz,-np.argmin(xz[:,0]),axis=0)
    return np.column_stack((xz[:,0],np.full(len(xz),y),xz[:,1]))


def section(y, inside=False):
    us = 0.5 - 0.5 * np.cos(np.linspace(0, pi, 81))
    row = [wing.point(y,u,1) for u in us] + [wing.point(y,u,-1) for u in us[:0:-1]]
    return inset_section(row,y) if inside else row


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
            np.linspace(0.77 + 0.95 / c, 1, 23)
            if d == 1
            else np.linspace(1, 0.77 + 4 / c, 23)
        )
    ]


def web(points, width):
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
PITCH = 30.0
WIDTH = PRINT_WALL_MM
PHASE = 3.23


from structure import choose, save
from functools import lru_cache


@lru_cache(None)
def rib_windows():
    """One rounded opening between crossings. Only cut the grid, never the skins."""
    cuts, candidates = [], []
    # x - y = phase + i*pitch. Crossings at multiples of half pitch in Y.
    # Mirror the finished tool set for the other family of ribs.
    for i in range(-12, 17):
        for j in range(-19, 19):
            y = (j + .5)*PITCH/2
            x = PHASE + i*PITCH + y
            if abs(y) < 16 or abs(y) > wing.T-5 or min(abs(y-k) for k in SEAMS)<7:
                continue
            if not le(y)+7 < x < te(y)-6:
                continue
            if (abs(y)<58 and x<113) or (abs(y)<25 and x>123):
                continue
            if 49<abs(y)<86 and 76<x<118:
                continue
            # Find a continuous run of full-depth web away from the LE and
            # hinge. The chord of each ellipse follows the local camber.
            def limits(t):
                X,Y = x+t/sqrt(2), y+t/sqrt(2)
                if X < le(Y)+3 or X > te(Y)-4:
                    return None
                if abs(Y)>RECESS_Y-1 and X>hx(Y)-2:
                    return None
                return surf(X,Y,-1)+1.85, surf(X,Y)-1.85
            for radius in (8.35, 6.0, 4.0):
                bounds = [limits(t) for t in np.linspace(-radius,radius,21)]
                if None in bounds:
                    continue
                bottom,top = np.array(bounds).T
                # Slope the major axis with the section. Keep continuous
                # upper/lower flanges and at least 4.5 mm between windows.
                mid = (bottom+top)/2
                slope = (mid[-1]-mid[0])/(2*radius)
                axis = mid[10]+slope*np.linspace(-radius,radius,21)
                height = min(min(top-axis),min(axis-bottom),radius)
                if height < 1.25:
                    continue
                # Preserve the closed-end ribs, then size the opening from shear.
                if min(abs(abs(y)-k) for k in (29.25,125.75,184.25)) < radius/sqrt(2)+.6:
                    break
                best, options = choose(x,y,top[10]-bottom[10]+2*(1.85-WIDTH),radius,height)
                candidates.extend(options)
                radius, height = best['a'],best['b']
                if not radius:
                    break
                tool = cylinder(-.6,.6,1).scale((radius,1,height))
                tool = tool.transform(((1,0,0,0),(0,1,0,0),(slope,0,1,0)))
                cuts.append(tool.rotate((0,0,45)).translate((x,y,mid[10])))
                break
    save("r20-webs.csv", candidates)
    print("Rib window tools", 2*len(cuts), flush=True)
    return both(union(cuts))


def lattice():
    # Extrude a planar union once, before clipping against any part.
    strips = []
    for slope in (-1, 1):
        for i in range(-20, 36):
            x = PHASE + i * PITCH
            if i == -1:
                # This pair tracks the swept shoulder almost tangentially.
                # Bend it aft instead of losing the entire rib to the nose trim.
                # Rejoin the straight line before the first lightening window.
                stations = [-B-6, 25, 38, 65, 73, 82, 90, B+6]
                offsets = [0, 0, 6.5, 6.5, 5, 2, 0, 0]
                line = LineString([(x+t+d, slope*t) for t,d in zip(stations,offsets)])
                strip = line.buffer(WIDTH/2, cap_style="flat", join_style="mitre")
                strips.append(md.CrossSection([list(orient(strip).exterior.coords)[:-1]]))
                continue
            w = WIDTH / sqrt(2)
            points = [
                (x + slope * y + dx, y)
                for y, dx in [(-B-6, -w), (-B-6, w), (B+6, w), (B+6, -w)]
            ]
            strips.append(md.CrossSection([points]))
    return (
        md.CrossSection.batch_boolean(strips, md.OpType.Add)
        .extrude(65)
        .translate((0, 0, -25))
    )


from shapely.geometry import box as rect
from scipy.interpolate import CubicSpline
from shapely.geometry.polygon import orient


def mask(p, z=-25, Z=40):
    return (
        md.CrossSection([list(orient(p).exterior.coords)[:-1]])
        .extrude(Z - z)
        .translate((0, 0, z))
    )


# Curvature-continuous shoulder and tail instead of polygon offsets.
def outline_bay():
    # Follow the rounded leading edge past the camera and around the pack.
    side = [(le(y) + 9.4, y) for y in range(0, 41, 4)] + [
        (25.5, 45), (33, 50), (47, 52), (66, 51), (78, 48),
        (94, 40), (105, 31), (111, 21), (113, 12), (114, 0),
    ]
    points = np.array(side + [(x, -y) for x, y in side[-2::-1]])
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    curve = CubicSpline(arc, points, bc_type="periodic")
    return Polygon(curve(np.linspace(0, arc[-1], 224, endpoint=False)))


bay = outline_bay()
pocket = rect(83, 53.2, 112.6, 76).buffer(2.4, quad_segs=8)
HATCH_POSTS = [(x, y * s) for x, y in [(40, 47), (93, 36)] for s in (-1, 1)]
SERVO_POSTS = [(84, 62), (110.65, 62)]
HORN_Y = E0 + 1.15


def both(s):
    return s + mirror(s)


def motor_route(radius):
    # Radial exit turns through a carrier notch into the covered spine.
    points = [
        (164.6, 0, 10.2),
        (164.6, 0, 12.4),
        (163, 0, 13.8),
        (161, 0, 13.5),
        (159, 0, 10),
        (157, 0, 8.95),
        (113, 0, 8.95),
        (109, 0, 8.6),
        (104, 0, 4),
    ]
    balls = [M.sphere(radius, 12).translate(p) for p in points]
    return union([M.batch_hull([a, b]) for a, b in zip(balls, balls[1:])])


CAP = SEAM_CAP_MM
SCREW = 0.95
# ES9051 fit gauge. Cylinder sizes approximate the output hardware.
SX, SY = SERVO_OUTPUT_X, SERVO_BASE_Y
ARM_BALL = np.array(ARM_BALL_MM)


def servo():
    case_x, case_y, case_z = SERVO_CASE_MM
    lo = SERVO_CASE_LOW_Z_MM
    hi = round(lo + case_z, 2)
    case = box(
        round(SERVO_CENTER_X - case_x / 2, 2), round(SERVO_CENTER_X + case_x / 2, 2),
        SY, SY + case_y, lo, hi,
    )
    ears = box(
        round(SERVO_CENTER_X - SERVO_EAR_WIDTH_MM / 2, 2),
        round(SERVO_CENTER_X + SERVO_EAR_WIDTH_MM / 2, 2),
        SY + SERVO_EAR_Y_MM[0], SY + SERVO_EAR_Y_MM[1], lo, hi,
    )
    for sign in (-1, 1):
        x = SERVO_CENTER_X + sign * SERVO_EAR_HOLE_PITCH_MM / 2
        ears -= cylinder(67.9, 70, 1, "y", x, 2)
    crown = SY + case_y
    boss = cylinder(crown - .05, crown + .35, 3.05, "y", SX, 2)
    shaft = cylinder(crown + .30, SY + SERVO_SHAFT_TIP_FROM_BASE_MM, 1.65, "y", SX, 2)
    return case + ears + boss + shaft


def linkage(end):
    # A tapered arm, through pins, articulated ball ends and threaded sleeves.
    hub = cylinder(73.52, 76.45, 2.85, "y", SX, 2) - cylinder(
        73, 76.6, 1.89, "y", SX, 2
    )
    arm = M.batch_hull(
        [cylinder(74.55, 76.25, r, "y", SX, z) for z, r in [(2, 2.7), (15, 1.55)]]
    )
    arm -= cylinder(73, 77, 1.89, "y", SX, 2)
    for z in [9, 11, 13, 15]:
        arm -= cylinder(74, 77, 0.61, "y", SX, z)
    arm += hub
    a = ARM_BALL
    direction = (end - a) / np.linalg.norm(end - a)

    def sleeve(p, q, r):
        m = tr.creation.cylinder(radius=r, segment=[p, q], sections=16)
        return M(md.Mesh64(np.array(m.vertices), np.array(m.faces, dtype=np.uint64)))

    rod = sleeve(a, end, 0.5)
    for pt, d in [(a, direction), (end, -direction)]:
        rod += M.sphere(1.48, 20).translate(pt)
        rod += sleeve(pt + d * 0.75, pt + d * 6.2, 0.92)
        rod += sleeve(pt + d * 5.7, pt + d * 6.5, 1.04)
    stud = cylinder(74.1, 78.1, 0.5, "y", SX, 15) + cylinder(
        73.98, 74.5, 0.92, "y", SX, 15
    )
    stud += cylinder(76.35, 76.60, 0.8, "y", SX, 15)
    pin = cylinder(end[1], 95.95, 0.5, "y", end[0], end[2]) + cylinder(
        95.45, 96.1, 0.95, "y", end[0], end[2]
    )
    pin += cylinder(92.81, 92.93, 0.8, "y", end[0], end[2])
    rod -= cylinder(73, 80, 0.72, "y", SX, 15)
    rod -= cylinder(89, 97, 0.72, "y", end[0], end[2])
    return arm, rod, stud, pin


# Separate the motor bolt circle from the removable carrier attachment.
CORNERS = [(y, z) for y in (-10, 10) for z in (-8.5, 8.5)]


def corner_bores(start, end, radius):
    return union([cylinder(start, end, radius, "x", y, z) for y, z in CORNERS])


def carrier():
    """Round backplate, four radiused ears and opposing recessed head seats."""
    from shapely import Point, union_all
    # Section coordinates (-Z, Y) become (Y, Z) after rotating about Y.
    profile = union_all([Point(0,0).buffer(11.4,quad_segs=48)] + [
        Point(-z,y).buffer(3.2,quad_segs=24) for y,z in CORNERS])
    # Rolling fillet blends each ear into the circular land. The rounded
    # slot opens at the top so the leads need no tight turn under the bell.
    profile = profile.buffer(2.4,quad_segs=24).buffer(-2.4,quad_segs=24)
    slot = rect(-17,-1.6,-7.55,1.6).buffer(.9,quad_segs=12)
    profile = (profile-slot).buffer(-.65,quad_segs=12).buffer(.65,quad_segs=12)
    plate = mask(profile.simplify(.005),156.6,162).rotate((0,90,0))
    plate -= cylinder(155,164,3.1,"x")
    for y in (-4.5, 4.5):
        for z in (-4.5, 4.5):
            plate -= cylinder(155,164,SCREW,"x",y,z)
            plate -= cylinder(155,158.85,2.2,"x",y,z)
            hardware[f"bolt_{y}_{z}"] = cylinder(156.84,158.84,1.9,"x",y,z)
    for i, (y, z) in enumerate(CORNERS):
        hardware[f"corner_{i}"] = (cylinder(149.75,159.75,.90,"x",y,z)
                                   + cylinder(159.75,161.75,1.9,"x",y,z))
    return plate - corner_bores(155,164,1.1) - corner_bores(159.75,164,2.2)


def aircraft(solid_webs=False):
    # One nose-to-tip skin loft across BOTH wings, no seam datum or root condition.
    # Resolve the nose, motor blend and rapidly changing tip curvature.
    # Quadratic spacing keeps the rounded extremum free of a visible facet.
    ys = np.unique(np.r_[
        0:12:0.5, 12:87:1.5, 87, RECESS_Y, np.arange(90, B-6, 3.0),
        E0, E1, RECESS_END, wing.T, wing.tip_start,
        B - 6 * (np.arange(1, 21) / 20) ** 2,
    ])
    ys = np.r_[-ys[:0:-1], ys]
    outer = loft([section(y) for y in ys], poles=[wing.point(y, 0.5) for y in (-B, B)])
    hollow = loft([section(y, True) for y in ys if abs(y) <= B - 2.9], offset=True)
    grid = lattice() if solid_webs else lattice() - rib_windows()
    # Reserve the one-line return for the skin. The fuselage has a much
    # broader turn than the wing. Blend the setback through the shoulder.
    def setback(y):
        return np.interp(abs(y), [43, 87], [6.5, 3.6])
    nose = Polygon([(-2,-B), *[(le(y)+setback(y), y) for y in ys], (-2,B)])
    grid -= mask(nose, -32, 55)
    # Hardpoints are local bearing surfaces. The only internal frame is the lattice.
    # Integral side stops and two end towers form each servo cradle.
    cradle = box(86.7, 108.9, 52.0, 74.4, -3.45, 4.7) - box(
        87.6, 108.0, 53.1, 73.45, -2.47, 6.45
    )
    cradle -= box(83.45, 112.15, 67.75, 69.75, -2.47, 6.45)
    cradle -= box(98.4, 105.8, 72.8, 75.0, -2.47, 6.45)
    seats = both(cradle)
    head_space = cylinder(154.35, 158, 8.65, "x")
    # Taper the four load paths into the fairing. Leave the underside closed.
    mounts = union([M.batch_hull([
        cylinder(136, 137, 1.8, "x", .67*y, .62*z),
        cylinder(148, 156.6, 2.7, "x", y, z)
    ]) for y, z in CORNERS])
    hard = union(
        [
            seats,
            box(112, 157, -3.0, 3.0, 6.10, 11.8),

            box(0, 14, -9, 9, -8, 10),
            box(153.8, 158, -12, 12, -16, 16),
        ]
    )
    skin = outer - hollow

    # Keep one shared cut plane: its forward edge is the long fixed-wing
    # hinge face. Extend both rails past the cheeks and across the cut so
    # the Boolean leaves a continuous wall without moving the hinge gap.
    recess_y, recess_end = RECESS_Y, RECESS_END
    slope = (hx(recess_end) - hx(recess_y)) / (recess_end - recess_y)
    def recess_strip(start, end, shift=0.0, width=120.0):
        return web([(y, hx(recess_y) + slope * (y - recess_y) + 60 + shift)
                    for y in (start, end)], width)

    dx = HINGE_FACE_MM * hypot(1, slope)
    overlap = 0.10
    hinge_wall = recess_strip(recess_y - CAP, recess_end + CAP,
                              -60 + (overlap - dx) / 2, dx + overlap)
    cheeks = recess_strip(recess_y - CAP, recess_end + CAP, -WIDTH * hypot(1, slope))
    lined = skin + (outer ^ (grid + both(cheeks + hinge_wall)))

    def cover(poly, lower):
        cap = mask(poly.buffer(-0.30), lower)
        return (cap ^ lined) - (outer.translate((0, 0, -PRINT_WALL_MM)))

    # A short aft landing provides a printable edge without clipping the nose.
    hatch = (mask(bay.buffer(-.30), 6) ^ outer) - outer.translate((0, 0, -PRINT_WALL_MM))
    hatch -= box(113.35, 120, -50, 50, 0, 25)
    lid = cover(pocket, 3) - box(97, 107.2, 73.96, 78.9, 0, 20)
    rim = mask(bay.buffer(PRINT_WALL_MM), 10) - mask(bay)
    body = lined + (outer ^ (hard + rim)) + mounts
    body -= mask(bay, -11.55)
    body -= both(mask(pocket, -2.52))
    body += seats

    def fasteners(panel, points, depth, servo=False):
        nonlocal body
        for x, y in points:
            # Through-hole in cap, blind pilot below. A buried flange joins the rim.
            z = surf(x, y)
            disc = cylinder(0, 22, 2.4, "z", x, y)
            boss = (disc ^ outer.translate((0, 0, -depth - 0.14))) - box(
                0, 130, -90, 90, -20, z - 6.2
            )
            if servo:
                # Land the servo screw tower on the actual lower skin.
                floor = surf(x, y, -1)
                boss += cylinder(floor - .4, z - 4, 2.35, "z", x, y) ^ outer
            else:
                foot = box(
                    x - 2, x + 2, min(y, y * 1.22), max(y, y * 1.22), z - 5.8, 19
                )
                boss += foot ^ outer.translate((0, 0, -depth - 0.15))
                boss += ((outer - outer.translate((0, 0, -5))) ^ foot) - mask(
                    bay.buffer(0.05)
                )
            pilot = cylinder(z - 5.65, z + 2, SCREW, "z", x, y)
            body = (body + (both(boss) if servo else boss)) - (
                both(pilot) if servo else pilot
            )
            panel += (
                disc
                ^ (outer - outer.translate((0, 0, -depth)))
                ^ mask((pocket if servo else bay).buffer(-0.30))
            )
            panel -= cylinder(z - 4, z + 3, SCREW, "z", x, y)
        return panel

    hatch = fasteners(hatch, HATCH_POSTS, 1.42)
    lid = fasteners(lid, SERVO_POSTS, 1.05, True)
    # Captive pressure pads on cover. A compliant liner takes up tolerance.
    for x in (90, 102):
        lid += box(x - 1.6, x + 1.6, 60, 70, 6.25, 16) ^ outer

    # Only open windows through the intersected webs, no ducts.
    keepout = union([
        mask(bay, -11.55),
        box(4, 21, -8.1, 8.1, -7.1, 9.1),
        cylinder(-2, 6, 6.6, "x", 0, 1),
        box(109, 158, -2.4, 2.4, 6.7, 11.2),
        box(156.6, 170, -12.1, 12.1, -19, 20),
        head_space,
        corner_bores(149, 160, SCREW),
        both(recess_strip(recess_y, recess_end)),
    ])
    body -= both(box(89, 98.5, 19, SY, -1.3, 3.55))
    body -= box(109, 158, -2.4, 2.4, 6.7, 11.2)
    # Shallow footprint ticks locate all four grip corners without piercing the belly.
    for x in (42, 80):
        for y in (-6, 6):
            body -= box(x - 0.34, x + 0.34, y - 1.9, y + 1.9, -14, -12.76)
            body -= box(x - 1.9, x + 1.9, y - 0.34, y + 0.34, -14, -12.76)
    body -= box(4, 21, -8.1, 8.1, -7.1, 9.1)
    body -= cylinder(-2, 6, 6.6, "x", 0, 1)
    body -= both(recess_strip(recess_y, recess_end))
    # End the fairing at the thrust shoulder. The four screws carry torque.
    body -= box(156.6, 170, -12.1, 12.1, -19, 20)
    body -= head_space
    body -= corner_bores(149, 160, SCREW)
    for x, y in [(CG, 26), (CG, -26), (30, 0), (96, 0)]:
        body -= M.sphere(1.65, 24).translate((x, y, -14.38))

    # Keep the thin elevon webs solid. The tools stop before the hinge.
    def core(y):
        # The outer elevon is a ruled loft, not the uncut wing profile.
        t = (y-E0)/(E1-E0)
        row = (1-t)*np.asarray(aft(E0)) + t*np.asarray(aft(E1))
        return inset_section(row,y)

    # Retain a short, full-depth pad at the integral control horn.
    pad = box(hx(E0), hx(E0)+14.4, E0, E0+2.8, -20, 20)
    moving = loft([aft(y) for y in (E0, E1)]) - (
        loft([core(y) for y in (E0 + CAP, E1 - CAP)], offset=True) - (grid + pad)
    )
    return body, outer, hatch, lid, moving, keepout


def seam_stations(y):
    # Same cap, collar, bore and wood gauge at each seam. Layout alone adapts
    # to the local section and the existing equipment spaces.
    if y == 0:
        return [(14.8, -9.75), (110, -9.75), (120, 0)]
    return [(le(y)+(te(y)-le(y))*u, wing.point(y,u)[2]+dz)
            for u, dz in ((.27,-1.25),(.44,1.35),(.58,-.8))]


def collar_solid(y,x,z):
    # Broad bearing lands at the glue joint and end diaphragm. Between
    # them, a two-bead wall plus allowance with 2.5 mm transitions.
    stations = [(0,2.55),(2,2.55),(4.5,2.08),(25.5,2.08),(28,2.55),(30,2.55)]
    assert stations[-1][0] == DOWEL_COLLAR_DEPTH_MM
    steps = [(-d,r) for d,r in stations[:0:-1]]+stations
    return union([M.cylinder(b-a,r,R,quality=48).rotate((-90,0,0)).translate((x,y+a,z))
                  for (a,r),(b,R) in zip(steps,steps[1:])])


def split_and_socket(body, outer, keepout):
    collar, depth = DOWEL_COLLAR_DEPTH_MM, DOWEL_BORE_DEPTH_MM
    additions, holes = [], []
    for label, y in zip(("right", "mid", "left"), SEAMS):
        additions.append(box(-1, 350, y-CAP, y+CAP, -40, 70) - keepout)
        # A chordwise diaphragm crosses all three blind ends within the
        # solid 2 mm stop. Trim it against all equipment openings.
        for sign in (-1, 1):
            station = y + sign*(depth+1.25)
            diaphragm = box(0, 250, station-CAP/2, station+CAP/2, -25, 40)
            if y == 0:
                diaphragm -= box(21, 100, -40, 40, -25, 40)
            additions.append(diaphragm - keepout)
        for i, (x, z) in enumerate(seam_stations(y), 1):
            additions.append(collar_solid(y,x,z))
            if y == 0 and z < -8:
                additions.append(box(x-2.2, x+2.2, -collar, collar, -17, z-1.6))
            holes.append(cylinder(y-depth, y+depth, 1.22, "y", x, z))
            hardware[f"{label}_dowel_{i}"] = cylinder(y-25, y+25, 1, "y", x, z)
    joined = (body + (outer ^ union(additions))) - union(holes)
    tr.Scene({"joined": mesh(joined)}).export("joined.glb")
    rest = joined
    parts = []
    for y in SEAMS:
        rest, part = rest.split_by_plane((0, 1, 0), y)
        parts.append(part)
    parts.append(rest)
    delta = sum(v.volume() for v in parts) - joined.volume()
    print("Pre-cut volume", body.volume(), "jointed", joined.volume(),
          "split delta", delta, flush=True)
    assert abs(delta) < 1e-4
    for name, part in zip(AIRFRAME_STEMS, parts):
        add(name, part, "y" if name.startswith("left") else "Y")
    j = SEAMS[-1]
    add("left_root_fit", parts[3] ^ box(0, 350, j, j+DOWEL_COUPON_DEPTH_MM, -40, 70), coupon=True)
    add("center_root_fit", parts[2] ^ box(0, 350, j-DOWEL_COUPON_DEPTH_MM, j, -40, 70), "Y", True)
    for name, part, lo, hi, axis in [
        ("mid_left_fit", parts[2], 0, DOWEL_COUPON_DEPTH_MM, "y"),
        ("mid_right_fit", parts[1], -DOWEL_COUPON_DEPTH_MM, 0, "Y"),
    ]:
        add(name, part ^ box(0, 350, lo, hi, -40, 70), axis, True)


if __name__ == "__main__":
    import sys
    body, outer, hatch, lid, elevon, keepout = aircraft("--solid-webs" in sys.argv)
    print("whole airframe", body.status(), body.volume(), flush=True)
    add("02_hatch", hatch, "X")
    add("left_cover", lid)
    add("right_cover", mirror(lid), "Y")
    plate = carrier()
    add("03_motor", plate, "X")
    split_and_socket(body, outer, keepout)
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
    x, y, z = hinge(HORN_Y)

    def base(t):
        return surf(t, y) - 0.48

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
        E0,
        E0 + 2.3,
    ) - cylinder(E0 - 1, E0 + 3, 0.65, "y", x, z + 9)
    elevon += horn
    for name, side in [("left", 1), ("right", -1)]:
        add(
            name + "_elevon",
            elevon if side == 1 else mirror(elevon),
            "y" if side == 1 else "Y",
        )

        def handed(s):
            return s if side == 1 else mirror(s)

        hardware[name + "_servo"] = handed(servo())
        hardware[name + "_lead"] = handed(box(89.75, 97.75, 24, SY, -1, 3))
        end = np.array([x, HORN_Y - 2.85, z + 9])
        for key, m in zip(("arm", "rod", "stud", "pin"), linkage(end)):
            hardware[name + "_" + key] = handed(m)
    hardware.update(
        pack=box(*HARDWARE_BOXES["pack"]),
        camera=box(*HARDWARE_BOXES["camera"]),
        lens=cylinder(-1, 4.5, 5.8, "x", 0, 1),
        receiver=box(*HARDWARE_BOXES["receiver"]),
        esc=box(*HARDWARE_BOXES["esc"]),
        motor_lead=motor_route(1.95) - cylinder(162.05, 170, 10.15, "x"),
        motor_can=cylinder(162.2, 180, 10, "x"),
        prop_disc=cylinder(181, 184, 63.5, "x"),
    )
    Path("viewer-geometry.json").write_text(
        json.dumps(
            {
                "armBall": ARM_BALL.tolist(),
                "armPivot": ARM_PIVOT,
                "bellyPlaneZ": BELLY_Z_MM,
                "hornBall": end.tolist(),
                "span": 2 * B,
                "area": wing.S / 1e4,
                "cg": CG,
                "seams": list(SEAMS),
                "cutProfile": [[y, float(wing.point(y, 0.50)[2]+1)] for y in np.linspace(0, B, 156)],
                "hinge": [hinge(E0).tolist(), hinge(E1).tolist()],
            }
        )
    )
    tr.Scene(A).export("layout.glb")
    tr.Scene(A | {k: mesh(v) for k, v in hardware.items()}).export("preview.glb")
