"""Small fit samples extracted from the same assembly as the flight parts."""

import trimesh as tr
import numpy as np
from build import add, box, md, M


def load(name):
    m = tr.load("layout.glb").geometry[name]
    return M(md.Mesh64(np.array(m.vertices), np.array(m.faces, dtype=np.uint64)))


center = load("01_center")
add("servo_fit", center ^ box(79.5, 111.7, 46.6, 83.8, -20, 20), coupon=True)
add("motor_socket_fit", center ^ box(141.4, 156.9, -11.8, 11.8, -20, 20), "X", True)
