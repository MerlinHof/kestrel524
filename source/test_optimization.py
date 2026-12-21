"""Small deterministic tests for screen logic (optional analysis requirements)."""
import numpy as np
from aero import lattice, study
from design import current_wing
from optimize import Candidate, Section, inverse_polar, polar_interp, RE_GRID, CL_GRID


def test_baseline_screen_is_same_seam_free_geometry():
    original, trial = current_wing(), Candidate(Section("R10",None,True))
    for n in (14, 26):
        assert study(original, .52, n=n) == study(trial, .52, n=n)
    swept = Candidate(Section("R10",None,True), sweep=4)
    assert np.isclose(swept.S, original.S)
    assert not np.isclose(swept.le(200), original.le(200))


def test_inverse_uses_prepeak_crossing_and_does_not_extrapolate():
    p = inverse_polar(dict(CL=np.array([0., .4, .8, 1., .7, .4]),
        CD=np.array([.01,.02,.03,.04,.05,.06]),CM=np.arange(6,dtype=float),
        analysis_confidence=np.ones(6)), (.2,.6,1.1))
    np.testing.assert_allclose(p[:2,0],[.015,.025])
    assert np.isnan(p[2]).all()


def test_interpolation_only_certifies_in_domain():
    a = np.zeros((len(RE_GRID),len(CL_GRID),3))
    a[:,:,0] = .01 + np.asarray(RE_GRID)[:,None]/1e7 + np.asarray(CL_GRID)*.01
    a[:,:,2] = .9
    cd,valid = polar_interp(a,np.array([100000,1000]),np.array([.365,.3]))
    assert np.isclose(cd[0],.02365)
    assert valid.tolist()==[True,False]


def test_coefficient_sign_is_free_to_change_with_grid():
    w = current_wing()
    # Report variance instead of relying on the documented sign at a coarse grid.
    coarse = study(w,.52,cg=84.5,prepared=lattice(w,14,4))
    fine = study(w,.52,cg=84.5,prepared=lattice(w,32,8))
    assert np.sign(coarse["up"]) != np.sign(fine["up"])
    assert abs(coarse["NP"]-fine["NP"])<1.
