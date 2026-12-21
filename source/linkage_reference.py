"""Independent closed-form linkage solution for checking the numerical sweep.

The crank end traverses a circle in the XZ plane. Intersect that circle
with the pushrod sphere after deducting the fixed Y offset. Do not copy
this result into the CAD or viewer as their sole verification method.
"""

from math import acos, atan2, cos, hypot, sin, tau


def crank_intersections(pivot, neutral, moving, rod_length):
    """Return all servo angles in radians for a moving (horn-side) rod end."""
    sx, sy, sz = (v - o for v, o in zip(neutral, pivot))
    hx, hy, hz = (v - o for v, o in zip(moving, pivot))
    radius, center = hypot(sx, sz), hypot(hx, hz)
    if radius <= 0 or center <= 0:
        raise ValueError("Degenerate crank geometry")
    cosine = (radius**2 + center**2 + (hy - sy)**2 - rod_length**2) / (
        2 * radius * center
    )
    if abs(cosine) > 1 + 1e-12:
        return ()
    half_angle = acos(max(-1, min(1, cosine)))
    phase = atan2(hx, hz) - atan2(sx, sz)
    return tuple((value + tau / 2) % tau - tau / 2
                 for value in (phase - half_angle, phase + half_angle))


def verify_angle(pivot, neutral, moving, rod_length, theta, atol=1e-8):
    expected = crank_intersections(pivot, neutral, moving, rod_length)
    if not any(abs(atan2(sin(theta - t), cos(theta - t))) <= atol for t in expected):
        raise AssertionError((theta, expected))
