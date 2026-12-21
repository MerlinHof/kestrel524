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

# Compare real screw fit and layer splitting before touching a flight part.
# Each slot is paired: upper through-hole tile and lower blind pilot block.
# Parts print with the bores along the same axis as a cover lifted off the bed;
# this gauges hole/fastener choice, not strength of the flight-part orientations.
SCREW_TRIALS = ((1.90, 1.75), (2.05, 1.85), (2.20, 1.90), (2.30, 1.95))


def screw_fit_coupon():
    from build import cylinder

    support = box(0, 40, 0, 18, 0, 1.2)
    for i, (through, pilot) in enumerate(SCREW_TRIALS):
        x = i * 10 + 5
        # The blind pilot has the same 5.65 mm nominal depth as the lid pilots.
        boss = box(x - 3.4, x + 3.4, 1, 7, .8, 7.3)
        boss -= cylinder(7.3 - 5.65, 8, pilot / 2, "z", x, 4)
        support += boss
        # Leave the lower bridge clear of the straight through-hole.
        tile = box(x - 3.4, x + 3.4, 10, 17, 0, 1.42)
        glue_tab = box(x - 3.4, x + 3.4, 9.5, 10.5, .15, 1.15)
        # Cut a window through the carrier under each lid drill.
        bore = cylinder(-1, 2, through / 2, "z", x, 13.5)
        support -= bore
        support += (tile - bore) + glue_tab
    # A chamfered corner makes the 1.90/1.75 end identifiable.
    return support - box(-1, 2, 15, 19, -1, 8)


add("m2_fastener_fit", screw_fit_coupon(), "z", True)
