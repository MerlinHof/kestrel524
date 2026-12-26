import trimesh as tr, numpy as np, manifold3d as md, itertools
from pathlib import Path
from design import (AIRFRAME_STEMS, ARM_RADIUS_MM, DOWEL_MIN_DEPTH_MM, HINGE_MIN_DEPTH_MM,
                    HINGE_FACE_MM, PRINT_ENVELOPE_MM)
from linkage_reference import verify_angle

S = tr.load("preview.glb").geometry


def solid(m):
    return md.Manifold(
        md.Mesh64(np.array(m.vertices), np.array(m.faces, dtype=np.uint64))
    )


V = {n: solid(m) for n, m in S.items()}
assert all(v.status() == md.Error.NoError for v in V.values())
for a, b in itertools.combinations(S, 2):
    if np.all(
        np.minimum(S[a].bounds[1], S[b].bounds[1])
        > np.maximum(S[a].bounds[0], S[b].bounds[0])
    ):
        overlap = V[a] ^ V[b]

        assert overlap.volume() < 1e-5, (a, b, overlap.volume())
print(
    "No static pair overlaps above 1e-5 mm³ among", len(S), "solids including gauges."
)
import json
from scipy.optimize import brentq
from build import (
    CAP, RECESS_Y, RECESS_END, SEAMS, B, union,
    cylinder,
    box,
    HATCH_POSTS,
    SERVO_POSTS,
    surf,
    E0,
    E1,
    aft,
    hx,
    te,
)

config = json.load(open("viewer-geometry.json"))
center = V["left_center"] + V["right_center"]
airframe = union([V[n] for n in AIRFRAME_STEMS])
# Independently probe the exported socket bores along their true axes.
from build import socket_frame, lattice, mirror
records=json.load(open("evidence/socket-geometry.json"))
assert len(records)==22
raw=lattice()
for rec in records:
    origin=np.asarray(rec["origin"]); direction=np.asarray(rec["direction"])
    n=np.asarray(rec["normal"]); near=rec["near"]; far=rec["far"]
    frame=socket_frame(origin,direction)
    tube=lambda lo,hi,r: cylinder(lo,hi,r).transform(frame)
    depth=rec["clear_depth"]
    is_seam=rec["mode"]=="seam"
    assert depth >= (DOWEL_MIN_DEPTH_MM if is_seam else HINGE_MIN_DEPTH_MM)
    targets=[airframe] if is_seam else ([airframe,airframe] if rec["mode"]=="hinge_fixed" else [V["left_elevon"],V["right_elevon"]])
    for side,target in enumerate(targets):
        convert=lambda shape: mirror(shape) if side else shape
        bore=tube(.7,depth-.08,1.10)
        assert (convert(bore)^target).volume()<1e-4,(rec["name"],"clear bore")
        # A diagonal web remains across the hole beyond its near plane.
        stop=tube(.5,rec["axis_depth"]+5,1.10).trim_by_plane(n,near+.025).trim_by_plane(-n,-far+.025)
        assert (convert(stop)-target).volume()<1e-4,(rec["name"],"closed web stop")
        # Verify the distal plane lies on the underlying lattice itself.
        end=tube(.5,rec["axis_depth"]+5,1.1).trim_by_plane(n,near+.025).trim_by_plane(-n,-far+.025)
        assert (end-raw).volume()<1e-4,(rec["name"],"not a lattice plane")
        # On the far side of the web the former round end cap is absent.
        # Compare cylindrical material in a short band beyond the plane,
        # excluding any other original diagonal web that crosses that band.
        farband=tube(.5,rec["axis_depth"]+7,1.75).trim_by_plane(n,far+.06).trim_by_plane(-n,-far-0.8)
        # Existing wing skins may be in this band near the tip, but there
        # must be no solid cylindrical continuation through the web.
        if is_seam and rec["origin"][1]!=0:
            assert (convert(farband)^target).volume()<farband.volume()*.75,(rec["name"],"collar extends past web")
    print(rec["name"],"minimum bore depth",round(depth,2),"mm; web stop verified")
for name, side in [("left", 1), ("right", -1)]:
    panel = V[name + "_panel"] + V[name + "_center"]
    pair = airframe
    print_insertion = name + " pack and servo vertical insertion clear"
    # Sliding insertion of the pack and servo, before straps or adhesive.
    for key in ("pack", name + "_servo"):
        path = V[key].minkowski_sum(md.Manifold.cube((0.001, 0.001, 35)))
        assert (path ^ pair).volume() < 1e-5
    print(print_insertion)
    handed = np.array([1, side, 1])
    a, b = np.array(config["hinge"]) * handed
    moving = V[name + "_elevon"]
    neutral = np.array(config["armBall"]) * handed
    hole = np.array(config["hornBall"]) * handed
    # The servo rotates about Y; its ball center does not translate on Y.
    # These are the same neutral centers consumed by the offline viewer.
    pivot = config["armPivot"] * handed

    def arm(t):
        return neutral + [ARM_RADIUS_MM * np.sin(t), 0, ARM_RADIUS_MM * (np.cos(t) - 1)]

    assert np.allclose(arm(0), neutral)
    length = np.linalg.norm(hole - neutral)
    measured = (
        S[name + "_rod"].vertices.min(axis=0),
        S[name + "_rod"].vertices.max(axis=0),
    )
    assert all(np.all(point >= measured[0]) and np.all(point <= measured[1])
               for point in (neutral, hole)), name
    angles = []
    for deg in np.arange(-25, 25.1, 0.5):
        r = tr.transformations.rotation_matrix(np.deg2rad(deg * side), b - a, a)
        transformed = moving.transform(r[:3])
        overlap = panel ^ transformed
        assert overlap.volume() < 1e-6, (name, deg, overlap.volume(), overlap.bounding_box())
        end = (r @ np.r_[hole, 1])[:3]
        theta = brentq(lambda t: np.linalg.norm(end - arm(t)) - length, -0.9, 0.9)
        assert abs(np.linalg.norm(end - arm(theta)) - length) < 1e-8
        verify_angle(pivot, neutral, end, length, theta)
        angles.append(np.degrees(theta))
        rot = tr.transformations.rotation_matrix(theta, [0, 1, 0], pivot)
        shaft = V[name + "_arm"].transform(rot[:3])
        stud = V[name + "_stud"].transform(rot[:3])
        pin = V[name + "_pin"].transform(r[:3])
        link = tr.geometry.align_vectors(hole - arm(0), end - arm(theta))
        # Use the shortest rotation about the joint, leaving no axial roll.
        from scipy.spatial.transform import Rotation

        axis = np.cross(hole - arm(0), end - arm(theta)) / length**2
        scale = np.linalg.norm(axis)
        if scale > 1e-10:
            link[:3, :3] = Rotation.from_rotvec(
                axis * np.arcsin(scale) / scale
            ).as_matrix()
        link[:3, 3] = arm(theta) - link[:3, :3] @ arm(0)
        rod = V[name + "_rod"].transform(link[:3])
        for key in [*AIRFRAME_STEMS, name + "_cover", name + "_servo"]:
            for item in [shaft, stud, pin, rod]:
                assert (item ^ V[key]).volume() < 1e-5, (name, key, deg)
        for item in [transformed, pin, shaft, stud]:
            assert (rod ^ item).volume() < 1e-5, (
                name,
                deg,
                "link",
                (rod ^ item).volume(),
            )
    print(
        name,
        "101 angles clear of panel, nominal rod centers %.2f mm, servo %.2f..%.2f deg"
        % (length, min(angles), max(angles)),
    )

# Validate actual exported STL placement, not only the meshes before orientation.
layout = tr.load("layout.glb").geometry
for name, original in layout.items():
    printable = tr.load(Path("STL") / f"{name}.stl")
    comparison = original.copy()
    if name == "03_motor":
        # In float32 GLB, X=156.6 rounds up 0.0000061 mm.
        # Check both flat faces before recovering the exact nominal planes.
        planes = [156.6,158.85,159.75,162.]
        for x in planes:
            face = np.abs(comparison.vertices[:,0]-x)<8e-6
            assert face.any()
            comparison.vertices[face,0] = x
        assert np.isin(comparison.vertices[:,0], planes).all()
    assert printable.is_volume and np.isclose(printable.volume, comparison.volume, rtol=2e-6), name
    assert np.all(printable.bounds[0] >= -1e-6), (name, printable.bounds)
    assert np.all(printable.bounds[1] <= np.asarray(PRINT_ENVELOPE_MM) + 1e-6), (name, printable.bounds)
    assert abs(printable.bounds[0, 2]) < 1e-6, (name, printable.bounds)
    assert printable.area_faces[(abs(printable.triangles[:, :, 2]) < .001).all(axis=1)].sum() > 1, name
print(f"Verified the exported print envelope and volume for all {len(layout)} production STLs.")
print("Independent crank circle/sphere intersections match both linkage sweeps.")

# Inspect actual negative shells separately from open pockets and seam cells.
from scipy.spatial.distance import pdist
from build import bay, mask, lattice, PITCH, WIDTH, Polygon
from math import sqrt

nominal = PITCH - sqrt(2) * WIDTH
assert nominal < 30
print("Plan-view theoretical clear diagonal %.4f mm" % nominal)
grid = lattice().slice(0)
# The shoulder dogleg enlarges cells ahead of the aircraft. Measure
# each cell up to the leading edge, keeping the 30 mm limit inboard.
from build import B, le
forward = Polygon([(le(y),y) for y in np.linspace(-B,B,2481)]
                  + [(2*B,B),(2*B,-B)])
cells = []
for loop in grid.to_polygons():
    if not Polygon(loop).exterior.is_ccw:
        inside = Polygon(loop).intersection(forward)
        if not inside.is_empty:
            diameter=pdist(inside.convex_hull.exterior.coords).max()
            # R23's local tip dogleg moves an existing rib to reach the
            # fixed hinge bore. Only these localized cells can exceed 30.
            if diameter>=30:
                assert 245<abs(inside.centroid.y)<280 and diameter<30.5
            cells.append(diameter)
assert len(cells) > 500 and max(cells) < 30.5
print(
    "Planar grid aft of leading edge:", len(cells), "closed cells, maximum %.4f mm" % max(cells)
)
# Neighboring voids now communicate. Test the web openings and flanges
# directly on the exported model instead of bounding the whole air cavity.
from build import rib_windows, CG, PHASE
from design import HARDWARE_BUDGET, TARGET_CG_MM
from balance import summarize
opened = 0
for window in rib_windows().decompose():
    x,y,z = np.asarray(window.bounding_box()).reshape(2,3).mean(axis=0)
    # A crossing is more than 10 mm from the tool center.
    sign = 1 if abs((x-y-PHASE)/PITCH-round((x-y-PHASE)/PITCH))<.001 else -1
    def across(height):
        return airframe.ray_cast((x-.48,y+sign*.48,height),(x+.48,y-sign*.48,height))
    if not across(z):
        opened += 1
        for direction in (-1,1):
            surface = surf(x,y,direction)
            assert across(surface-direction*.95), (x,y,z,surface)
print(opened,"through windows with upper and lower web material at midspan")
assert opened >= 100
for y in (-26,26):
    hits = center.ray_cast((CG,y,-16),(CG,y,-11))
    assert len(hits)>=2 and abs(hits[0].position[2]+12.73)<.02
    for side in (-1,1):
        edge = center.ray_cast((CG+side*1.1,y,-16),(CG+side*1.1,y,-11))
        assert abs(edge[0].position[2]+13)<.01
# The separate grip now doubles as a two-foot stationary display stand.
# Confirm the actually exported feet share a plane and bracket the CG.
grip = S["04_grip"]
z0 = grip.bounds[0,2]
sole = grip.triangles[(abs(grip.triangles[:,:,2]-z0)<.0001).all(axis=1)]
assert len(sole) and abs(z0+30)<.001
front,rear = sole[sole[:,:,0].mean(1)<CG],sole[sole[:,:,0].mean(1)>CG]
for patch in (front,rear):
    assert len(patch)
    assert np.ptp(patch[:,:,1])>=25.99
    assert np.ptp(patch[:,:,0])>=3.59
assert front[:,:,0].max()<CG<rear[:,:,0].min()
# All printed pieces except the grip clear a flat display surface.
assert all(m.bounds[0,2]>z0 for n,m in layout.items() if n!="04_grip")
print("Grip stand: two coplanar transverse soles, CG between feet, printed body clear; propeller excluded.")
frame = tr.util.concatenate(list(layout.values()))
ledger = [("frame",frame.volume*.00124,frame.center_mass[0])]
ledger += [("battery" if name=="2S" else name,m,x) for name,(m,x) in HARDWARE_BUDGET.items()]
mass,cg,needed = summarize(ledger,TARGET_CG_MM)
assert abs(HARDWARE_BUDGET["2S"][1]-S["pack"].center_mass[0])<.05
print("Reference placement deliberately unchanged; required balance position is an estimate, not a fit claim.")
print("Belly dimples at X %.2f and Y ±26. Budget %.2f g, CG %.3f, pack X %.3f" %
      (CG,mass,cg,needed))
floor = center.trim_by_plane((0, 0, -1), 11.54).project()
missing = (mask(bay).project() - floor).area()
print("Bay projection %.2f mm2, missing floor %.6f mm2" % (bay.area, missing))
assert missing < 1e-4
for x, y in HATCH_POSTS + [(x, y * k) for x, y in SERVO_POSTS for k in (-1, 1)]:
    z = surf(x, y)
    lid = V["02_hatch" if abs(y) < 50 else ("left_cover" if y > 0 else "right_cover")]
    assert (cylinder(z - 5, z + 2, 0.93, "z", x, y) ^ center).volume() < 1e-5
    assert (cylinder(z - 4, z + 2, 0.93, "z", x, y) ^ lid).volume() < 1e-5
    assert (cylinder(z - 4, z - 3, 1.8, "z", x, y) ^ center).volume() > 7
print("All eight lid holes and pilot bosses checked.")
for y in [E0, (E0 + E1) / 2, E1]:
    from build import surf

    a = hx(y)
    print(
        "Station",
        y,
        "mm. Thickness at 82, 90, 98 and 100 percent chord",
        *[
            round(float(surf(t, y) - surf(t, y, -1)), 3)
            for t in (
                a + (te(y) - a) * ((u - 0.77) / 0.23) for u in (0.82, 0.90, 0.98, 1)
            )
        ],
    )
# Insert flat carrier along X, then check four independent driver paths.
for shift in range(0, 16):
    assert (V["03_motor"].translate((shift, 0, 0)) ^ center).volume() < 1e-5
for y in [-4.5, 4.5]:
    for z in [-4.5, 4.5]:
        assert (cylinder(143, 158.84, 2.15, "x", y, z) ^ V["03_motor"]).volume() < 1e-5
assert abs(S["03_motor"].extents[0]-5.4)<.001
assert (cylinder(154.5,156.59,8.5,"x") ^ center).volume() < 1e-5
from build import CORNERS
for y, z in CORNERS:
    def axial(a,b,r):
        return cylinder(a,b,r,"x",y,z)
    assert (axial(149.1,157,.93) ^ center).volume() < 1e-5
    assert ((axial(149.1,156.5,2.55)-axial(149,157,1.0))-center).volume() < 1e-5
    assert (axial(148.1,148.95,.95)-center).volume() < 1e-5
    assert (axial(156.7,160,1.07) ^ V["03_motor"]).volume() < 1e-5
    assert (axial(159.76,162,2.16) ^ V["03_motor"]).volume() < 1e-5
    assert (axial(159.76,182,2.05) ^ (V["03_motor"]+V["motor_can"]+V["motor_lead"])).volume() < 1e-5
print("Carrier insertion, four blind pilots, boss walls, through bores and driver paths clear.")


# Read actual triangles from the exported build orientations.
for n in [*AIRFRAME_STEMS, "left_elevon", "right_elevon"]:
    m = tr.load("STL/" + n + ".stl")
    for h in ([0, m.extents[2]] if "panel" not in n else [0]):
        area = m.area_faces[(abs(m.triangles[:, :, 2] - h) < 0.01).all(axis=1)].sum()
        print(n, "face", round(h, 2), "area", round(area, 2))
        assert area > (50 if "elevon" in n else 150)
        # Compare actual material immediately inside/outside the end diaphragm.
        direction = 1 if h == 0 else -1
        face, core = [solid(m).slice(h + direction * offset).area()
                      for offset in (CAP - .02, CAP + .02)]
        print("  cross-section mm2 before/after cap", round(face,2), round(core,2))
        assert face > core + 8
for y in [-4.5, 4.5]:
    for z in [-4.5, 4.5]:
        assert (cylinder(156, 161, 0.93, "x", y, z) ^ V["03_motor"]).volume() < 1e-6
for y in (RECESS_Y, RECESS_END):
    d = -1 if y == RECESS_Y else 1
    for name in ("left_panel","right_panel"):
        cheek = airframe ^ box(hx(y)+.5,te(y)-.5,-B,B,-30,45)
        cross = cheek.rotate((90,0,0))
        side = 1 if name=="left_panel" else -1
        face,core=[cross.slice(side*(y+d*offset)).area() for offset in (CAP-.02,CAP+.02)]
        print(name,y,"recess before/after cap mm2", round(face,2), round(core,2))
        assert face>core+8
print("Motor plate bores and fixed elevon recess cheeks verified.")

# Independently probe the exported fixed-wing wall against the common
# rounded cutter. The reference gives the first expected cavity boundary;
# the offset cutter gives the inner boundary of the lining.
from build import hinge, hinge_cavity, mirror, axle_cylinder, axle_position
cut = hinge_cavity()
thick = hinge_cavity(HINGE_FACE_MM,CAP)
for name, side in (("left", 1), ("right", -1)):
    c = cut if side == 1 else mirror(cut)
    t = thick if side == 1 else mirror(thick)
    count = 0
    for y in np.linspace(E0+1, E1-1, 200):
        x,_,z0 = hinge(y)
        for dz in (-2.0,-1.,0.,1.,2.):
            start,end = (x+12,side*y,z0+dz),(x-12,side*y,z0+dz)
            ref=c.ray_cast(start,end)
            depth=t.ray_cast(start,end)
            hits=airframe.ray_cast(start,end)
            assert ref and depth and hits
            expected=ref[0].position[0]
            assert abs(hits[0].position[0]-expected)<.025,(name,y,dz,expected,hits[0].position)
            if len(hits)>1:
                assert hits[1].position[0]<=depth[0].position[0]+.025,(name,y,dz)
            count+=1
    print(name,count,"probe paths confirm a closed circular hinge lining")
    # The actual pin gauges must remain clear of both assembled shapes.
    elevon=V[name+"_elevon"]
    for end in ("inner","outer"):
        pin=V[name+"_hinge_axle_"+end]
        assert (pin ^ (elevon+airframe)).volume()<1e-5
    print(name,"two coaxial hinge gauges checked")
# Compare the real end sections, not a shaded silhouette.
for part in ("left_panel", "right_panel"):
    tip = tr.load(f"STL/{part}.stl")
    top = tip.vertices[:, 2].max()
    ring = tip.vertices[tip.vertices[:, 2] > top - 0.001]
    assert len(ring) == 1 and abs(top - B/2) < 0.005
    print(part, len(tip.faces), "triangles, one apex, no flat terminal face")
print("center", len(center.to_mesh().tri_verts), "triangles")
