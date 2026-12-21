import trimesh as tr, numpy as np, manifold3d as md, itertools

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
from build import cylinder

config = json.load(open("viewer-geometry.json"))
J = config["join"]
# Verify material continuity around each hole as well as negative clearance.
for name, side in [("left", 1), ("right", -1)]:
    panel = V[name + "_panel"]
    center = V["01_center"]
    pair = center + panel
    for i in range(1, 4):
        x, _, z = S[f"{name}_dowel_{i}"].centroid

        def gauge(r):
            return cylinder(side * J - 15.5, side * J + 15.5, r, "y", x, z)

        assert (gauge(1.15) ^ pair).volume() < 1e-5
        assert ((gauge(2.40) - gauge(1.30)) - pair).volume() < 1e-5
        print(name, i, "clear bore and continuous collar verified")
    print_insertion = name + " pack and servo vertical insertion clear"
    # Sliding insertion of the pack and servo, before straps or adhesive.
    for key in ("pack", name + "_servo"):
        path = V[key].minkowski_sum(md.Manifold.cube((0.001, 0.001, 35)))
        assert (path ^ pair).volume() < 1e-5
    print(print_insertion)
    a, b = (np.array(q) * [1, side, 1] for q in config["hinge"])
    moving = V[name + "_elevon"] + V[name + "_horn"]
    pivot = np.array([104, side * 129, 1.9])
    hole = a + (b - a) * ((129 * side - a[1]) / (b[1] - a[1])) + [0, 0, 9]

    def arm(t):
        return pivot + [13 * np.sin(t), 0, 13 * np.cos(t)]

    length = np.linalg.norm(hole - arm(0))
    angles = []
    for deg in np.arange(-25, 25.1, 0.5):
        r = tr.transformations.rotation_matrix(np.deg2rad(deg * side), b - a, a)
        transformed = moving.transform(r[:3])
        assert (panel ^ transformed).volume() < 1e-6, (name, deg)
        end = (r @ np.r_[hole, 1])[:3]
        theta = brentq(lambda t: np.linalg.norm(end - arm(t)) - length, -0.9, 0.9)
        angles.append(np.degrees(theta))
        rod = tr.creation.cylinder(
            radius=0.5,
            segment=[arm(theta) + [0, side * 1.65, 0], end + [0, side * 1.65, 0]],
            sections=16,
        )
        crank = V[name + "_arm"].transform(
            tr.transformations.rotation_matrix(theta, [0, 1, 0], pivot)[:3]
        )
        assert ((solid(rod) + crank) ^ panel).volume() < 1e-6, (name, deg)
    print(
        name,
        "101 angles clear of panel, nominal rod centers %.2f mm, servo %.2f..%.2f deg"
        % (length, min(angles), max(angles)),
    )
