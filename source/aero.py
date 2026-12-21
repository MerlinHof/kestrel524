"""Small-angle horseshoe vortex lattice. Geometry in mm. Positive delta = trailing edge up."""

import numpy as np
from scipy.interpolate import CubicHermiteSpline
from math import *
from design import BELLY_Z_MM


class Wing:
    def __init__(
        s,
        B=262,
        R=58,
        slope=0.47,
        wash=2.3,
        dih=2.5,
        tip=21,
        ref=0.012,
        old=False,
        thickness=0.125,
        wide=False,
        revised=False,
        elevon_end=None,
        taper=None,
    ):
        s.revised = revised
        s.old = old
        s.wide = wide
        s.thickness = thickness
        s.B = B
        s.wash = wash
        s.dih = dih
        s.tip = tip
        s.ref = ref
        s.J = 80 if old else 87
        s.T = B - (36 if old else 40)
        J = s.J
        s.join = B / 3 if wide else J
        s.e0 = 93
        s.e1 = elevon_end if elevon_end is not None else (B - 46 if wide else 216)
        s.tip_start = B - 44 if wide else 218
        s.L = CubicHermiteSpline(
            [0, 36, J, s.T, B],
            [0, 9, R, R + slope * (s.T - J), R + slope * (B - J) + 6],
            [0, 0.54, slope, slope, slope + 0.40],
        )
        s.slope = slope
        s.m = taper if taper is not None else (0.325 if old else 0.29)
        y = np.linspace(0, B, 4001)
        x = np.array([s.le(k) for k in y])
        c = np.array([s.te(k) for k in y]) - x
        s.S = 2 * np.trapezoid(c, y)
        s.mac = np.trapezoid(c * c, y) * 2 / s.S
        s.ar = (2 * B) ** 2 / s.S

    def tip_factor(s, y):
        if s.old:
            return 1.0
        t = (
            max(0.0, min(1.0, (abs(y) - s.tip_start) / (s.B - s.tip_start)))
            if s.B > s.tip_start
            else 0
        )
        # Close the revised outline to one rounded extremum. Retain the
        # historical finite end section only for the R5 comparison.
        return sqrt(max(0, 1 - (1 if s.revised else 0.99) * t**4))

    def nominal_te(s, y):
        y = abs(y)
        J = s.J
        return (
            157 + s.m * J / 2 * (y / J) ** 2 * sm((y - 12) / 17)
            if y < J
            else 157 + s.m * (y - J / 2) - 7 * (max(0, y - s.T) / (s.B - s.T)) ** 2
        )

    def le(s, y):
        left = float(s.L(abs(y)))
        right = s.nominal_te(y)
        return left + 0.48 * (right - left) * (1 - s.tip_factor(y))

    def te(s, y):
        left = float(s.L(abs(y)))
        right = s.nominal_te(y)
        return right - 0.52 * (right - left) * (1 - s.tip_factor(y))

    def point(s, y, u, d=0):
        a = abs(y)
        ch = s.te(a) - s.le(a)
        x = s.le(a) + ch * u
        t = (a - s.J) / (s.T - s.J)
        rise = (
            tan(radians(s.dih))
            * (a - s.J if a >= s.J else (a * a - s.J**2) / (2 * s.J))
            + s.tip * (max(0, a - s.T) / (s.B - s.T)) ** 2
        )
        h = 5 * (
            0.2969 * sqrt(max(u, 0))
            - 0.126 * u
            - 0.3516 * u * u
            + 0.2843 * u**3
            - 0.1036 * u**4
        )
        z = (
            rise
            + ch * s.ref * u**5
            + max(0, t)
            * (s.te(s.T) - s.le(s.T))
            * tan(radians(s.wash))
            * (u - 0.25)
            * s.tip_factor(a)
            + d
            * (
                h
                * ch
                * (
                    0.135
                    if s.old
                    else 0.125 + (s.thickness - 0.125) * sm((a - 87) / 45)
                )
                + 0.5 * u * (sm(s.tip_factor(a) / 0.38) if s.revised else 1)
            )
        )
        if a < s.J:
            blend = sm((s.J - a) / (s.J - (43 if s.revised else 39)))
            k = sqrt(max(0, 1 - (1 - min(1, (x - s.le(a)) / 8.5)) ** 2))
            top = (14.5 + 2.6 * sin(pi * min(1, x / 105))) * k
            bot = BELLY_Z_MM * k
            z += (
                ((top + bot + d * (top - bot)) * 0.5 - z)
                * blend
                * (
                    1
                    - sm((x - 99 if s.revised else x - 86) / (55 if s.revised else 65))
                )
            )
            if a < 12:
                z += sm((x - 102) / 51) * d * sqrt(max(0, 1 - (a / 12) ** 2)) * 12
        return np.array([x, y, z])


def sm(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def flow(p, a, b):
    r = p[:, None, :] - a
    t = p[:, None, :] - b

    def unit(v):
        return v / np.linalg.norm(v, axis=-1)[:, :, None]

    def leg(v):
        l = np.linalg.norm(v, axis=-1)
        return (
            np.cross([1.0, 0, 0], v)
            * ((1 + v[:, :, 0] / l) / (v[:, :, 1] ** 2 + v[:, :, 2] ** 2 + 1e-12))[
                :, :, None
            ]
        )

    c = np.cross(r, t)
    return (
        c
        * (
            np.sum((b - a) * (unit(r) - unit(t)), axis=-1)
            / (np.sum(c * c, axis=-1) + 1e-15)
        )[:, :, None]
        + leg(t)
        - leg(r)
    ) / (4 * pi)


def lattice(w, n=26, k=4):
    if n < 8 or k < 4 or k % 4:
        raise ValueError("Use n >= 8 and a chord panel count divisible by four")
    ys = np.unique(
        np.r_[
            np.linspace(0, w.e0, round(0.36 * n) + 1),
            np.linspace(w.e0, w.e1, round(0.49 * n) + 1),
            np.linspace(w.e1, w.B, round(0.15 * n) + 1),
        ]
    )
    ys = np.r_[-ys[:0:-1], ys]
    y = (ys[1:] + ys[:-1]) / 2
    us = np.r_[
        np.linspace(0, 0.77, k * 3 // 4 + 1), np.linspace(0.77, 1, k // 4 + 1)[1:]
    ]
    A = []
    B = []
    P = []
    N = []
    D = []
    for a, b in zip(ys, ys[1:]):
        for u, v in zip(us, us[1:]):
            f = u + (v - u) * 0.25
            g = u + (v - u) * 0.75
            m = (a + b) / 2
            A.append(w.point(a, f))
            B.append(w.point(b, f))
            P.append((w.point(a, g) + w.point(b, g)) / 2)
            N.append(np.cross(w.point(m, v) - w.point(m, u), B[-1] - A[-1]))
            D.append(float(w.e0 < abs(m) < w.e1 and u >= 0.7699))
    A, B, P, N = map(np.asarray, (A, B, P, N))
    N /= np.linalg.norm(N, axis=1)[:, None]
    H = np.einsum("ijk,ik->ij", flow(P, A, B), N)
    gamma = np.linalg.solve(
        H, -np.c_[N[:, 0], N[:, 2], -np.array(D) * N[:, 2], N[:, 1]]
    )
    force = np.cross([1.0, 0, 0], B - A)[:, :, None] * gamma[:, None, :] * 2 / w.S
    x = (A + B) * 0.5
    moment = np.cross(x[:, None, :], force.transpose(0, 2, 1)).sum(axis=0)
    lift = force[:, 2, :].sum(0)
    pitch = moment[:, 1]
    # Trefftz influence is geometry-only: factor once per candidate.
    YZ = np.array([w.point(j, 1)[1:] for j in ys])
    r = (YZ[:-1] + YZ[1:])[:, None, :] / 2 - YZ
    V = np.stack([-r[:, :, 1], r[:, :, 0]], axis=-1) / (
        2 * pi * np.sum(r * r, axis=2)[:, :, None]
    )
    chord = np.array([w.te(i) - w.le(i) for i in y])
    return ys, y, chord, YZ, V, gamma.reshape(-1, k, 4).sum(1), force, lift, moment


def study(w, cl=0.45, n=26, k=4, cg=None, loads=False, prepared=None):
    if cl <= 0:
        raise ValueError("Target aircraft CL must be positive")
    ys, y, chord, YZ, V, gamma, force, lift, moment = (
        lattice(w, n, k) if prepared is None else prepared
    )
    pitch = moment[:, 1]
    np0 = -pitch[1] / lift[1]
    cg = np0 - 0.06 * w.mac if cg is None else cg
    alpha, delta = np.linalg.solve(
        [lift[1:3], pitch[1:3]], [cl - lift[0], -cg * cl - pitch[0]]
    )
    G = gamma @ np.array([1, alpha, delta, 0])
    down = np.einsum("ijk,j->ik", V, -np.diff(np.r_[0, G, 0]))
    cd = (
        -np.sum(G * (down[:, 1] * np.diff(YZ[:, 0]) - down[:, 0] * np.diff(YZ[:, 1])))
        / w.S
    )
    f = G * np.diff(ys) * 2 / w.S / cl
    # Report center bending lever independently of print seam placement.
    bend = np.dot(f, np.maximum(y, 0))
    l = 2 * G / chord
    if loads:
        return y, f, l
    return dict(
        S=w.S / 1e4,
        AR=w.ar,
        MAC=w.mac,
        NP=np0,
        CG=cg,
        alpha=degrees(alpha),
        up=degrees(delta),
        CDi=cd,
        e=cl**2 / (pi * w.ar * cd),
        Clbeta=moment[3, 0] / (2 * w.B),
        Cnbeta=(moment[3, 2] - cg * force[:, 1, 3].sum()) / (2 * w.B),
        cl_peak=l.max(),
        root_mm=bend,
    )


if __name__ == "__main__":
    for name, w in [
        ("500", Wing(250, 59, 0.5, 2, 2.565, 19, 0.011, True)),
        ("mild", Wing(slope=0.36)),
        ("mid", Wing()),
        ("swept", Wing(slope=0.57)),
        ("long", Wing(310, slope=0.43)),
        ("flat", Wing(tip=0, dih=1)),
        ("twist", Wing(wash=4)),
        ("reflex", Wing(ref=0.018)),
    ]:
        print(name, *[k + "=" + str(round(v, 5)) for k, v in study(w).items()])
