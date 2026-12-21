"""Optional removable bay bridges plus an actual servo-pocket sample.
Run after build.py. Neither fixture enters the flight assembly.
"""

import trimesh as tr
import numpy as np
from build import add, box, union, surf, md, M


def load(name):
    m = tr.load("layout.glb").geometry[name]
    return M(md.Mesh64(np.array(m.vertices), np.array(m.faces, dtype=np.uint64)))


center = load("01_center")
panel = load("left_panel")
# Print grows from -Y toward +Y. Leave a one-layer release space at +41.
# Narrow longitudinal T sections land under the return edge of the upper skin.
rails = []
for x in [28, 40, 52, 64, 76, 88.25, 99, 106]:
    z = surf(x, 41)
    rails.extend(
        [
            box(x - 1.6, x + 1.6, -41.65, 40.8, z - 1.15, z - 0.25),
            box(
                x - 0.35,
                x + 0.35,
                -41.65,
                40.8,
                -11.45 if x in (76, 88.25) else z - 4,
                z - 0.45,
            ),
        ]
    )
add("center_with_breakaways", center + union(rails), coupon=True)
add("servo_fit", panel ^ box(80, 120, 105, 138, -16, 20), coupon=True)
