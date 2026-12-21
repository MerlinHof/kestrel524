"""Known-answer cases independent of Kestrel's CAD and test snapshots."""
import numpy as np
from aero import flow, lattice, study


class RectangularWing:
    B, S, mac, ar = 500, 100000, 100, 10
    e0, e1, join = 170, 415, 150

    def le(self, y):
        return 0.

    def te(self, y):
        return self.mac

    def point(self, y, u):
        return np.array([self.mac*u, y, 0.])


def test_horseshoe_midspan_known_value():
    # Bound vortex from y=-b to +b and two positive-x wake legs at
    # (x,0,0): analytic Biot–Savart result, in the solver's orientation.
    b, x = 2., 3.
    expected_z = -(np.sqrt(x*x+b*b)/x + 1)/(2*np.pi*b)
    actual = flow(np.array([[x,0.,0.]]), np.array([[0.,-b,0.]]), np.array([[0.,b,0.]]))
    np.testing.assert_allclose(actual[0,0], [0.,0.,expected_z], atol=1e-12)


def test_flat_rectangular_wing_symmetry_and_lift():
    w = RectangularWing()
    h = lattice(w, 22, 8)
    y, f, local_cl = study(w, .45, cg=25, prepared=h, loads=True)
    np.testing.assert_allclose(y, -y[::-1], atol=1e-12)
    np.testing.assert_allclose(local_cl, local_cl[::-1], atol=1e-11)
    assert abs(sum(f)-1) < 1e-11
    q = study(w, .45, cg=25, prepared=h)
    assert abs(q['NP']-25) < 2.5
    assert .006 < q['CDi'] < .009
    assert 4 < q['alpha'] < 7


def test_precomputed_lattice_matches_direct_run():
    w = RectangularWing()
    assert study(w, .35, n=12, k=4) == study(w, .35, prepared=lattice(w,12,4))
