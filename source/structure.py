"""Static screening in N, mm, MPa. Surrogates for comparing designs, not allowables."""
from functools import lru_cache
import csv
from pathlib import Path
import numpy as np
from scipy.spatial import Delaunay
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from aero import study
from design import current_wing, TARGET_CG_MM, PRINT_WALL_MM

E, NU = 2000., .35  # sensitivity assumptions, not measured filament properties
W = 30 / np.sqrt(2)
T = PRINT_WALL_MM
LOAD = .36 * 9.81 * 3
TORQUE = 60.  # independent half-wing torque, N mm


def save(name, rows):
    with open(Path("evidence") / name, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


@lru_cache(None)
def web_fem(h, a, b, step=.75):
    """Plane stress constant-strain triangles. Two bonded rails, free ends.
    Return shear stiffness and peak element von Mises stress per N of reaction.
    """
    x, y = np.meshgrid(np.linspace(-W/2,W/2,1+int(np.ceil(W/step))),
                       np.linspace(-h/2,h/2,1+int(np.ceil(h/step))))
    pts = np.c_[x.ravel(),y.ravel()]
    if a:
        def radius(p):
            return np.linalg.norm(p / [a,b], axis=1)
        theta = np.linspace(0,2*np.pi,max(48,int(2*np.pi*a/step)),endpoint=False)
        ring = np.c_[a*np.cos(theta),b*np.sin(theta)]
        pts = np.vstack([pts[radius(pts)>1+.32*step/a],ring])
    tri = Delaunay(pts).simplices
    if a:
        tri = tri[radius(pts[tri].mean(axis=1)) > 1-1e-8]
    p = pts[tri]
    u,v = p[:,1]-p[:,0],p[:,2]-p[:,0]
    area = (u[:,0]*v[:,1]-u[:,1]*v[:,0])/2
    assert min(area)>0
    exact = W*h - (a*b*len(ring)*np.sin(2*np.pi/len(ring))/2 if a else 0)
    assert np.isclose(area.sum(),exact)
    dy,dx = ((np.roll(p,-1,axis=1)-np.roll(p,1,axis=1))/(2*area[:,None,None])).transpose(2,0,1)
    B = np.zeros((len(p),3,6))
    B[:,0,::2] = B[:,2,1::2] = dx
    B[:,1,1::2] = B[:,2,::2] = -dy
    D = E/(1-NU**2)*np.array([[1,NU,0],[NU,1,0],[0,0,(1-NU)/2]])
    k = (B.transpose(0,2,1)@D@B)*(T*area[:,None,None])
    dof = (2*tri[:,:,None]+[0,1]).reshape(-1,6)
    K = coo_matrix((k.ravel(),(np.repeat(dof,6,axis=1).ravel(),
                                np.tile(dof,(1,6)).ravel())),shape=(2*len(pts),)*2).tocsr()
    fixed = np.repeat(np.isclose(abs(pts[:,1]),h/2),2)
    top = 2*np.where(np.isclose(pts[:,1],h/2))[0]
    d = np.zeros(2*len(pts))
    d[top] = 1
    free = ~fixed
    d[free] = spsolve(K[free][:,free],-(K@d)[free])
    reaction = K@d
    stiffness = reaction[top].sum()
    assert stiffness>0 and abs(reaction[::2].sum())<1e-6
    sx,sy,tau = ((D@B)@d[dof][...,None])[:,:,0].T
    vm = np.sqrt(sx*sx-sx*sy+sy*sy+3*tau*tau)
    # Area-weighted 99th percentile avoids scoring a single rail corner.
    order = np.argsort(vm)
    q = np.searchsorted(area[order].cumsum(), .99*area.sum())
    return stiffness,vm[order[q]]/stiffness,vm.max()/stiffness


@lru_cache(None)
def distribution():
    wing = current_wing()
    y, f, _ = study(wing,.52,n=42,k=8,cg=TARGET_CG_MM,loads=True)
    assert np.isclose(f.sum(),1)
    return y,f*LOAD


def loads(station):
    y, force = distribution()
    mask = y>station
    return force[mask].sum(), force[mask]@(y[mask]-station)


def choose(x,y,depth,a,b):
    # Evaluate intact and original openings along with graded alternatives.
    # Use the clear depth at the center of the sloping web strip.
    shear, moment = loads(abs(y))
    # Two effective shear paths separated by 50 mm, worst torque sign.
    # 45 degree rib resolves the spanwise resultant; other paths ignored.
    force = (shear/2+TORQUE/50)*np.sqrt(2)
    h = round(depth,2)
    k0 = web_fem(h,0,0)[0]
    options = []
    for scale,aspect in [(0,1),(1,1),(.95,.90),(.88,1),(.80,1),(.72,1),(.64,1),(.56,1),(.48,1)]:
        ra,rb = round(scale*a,2),round(scale*aspect*b,2)
        if scale and rb<1.2:
            continue
        k,stress,peak = web_fem(h,ra,rb)
        fraction = k/k0
        floor = .20+.20*shear/(LOAD/2)
        # Relative screening budgets, never strength ratings.
        passed = fraction>=floor and stress*force<6 and force/k<.070
        options.append(dict(x=x,y=y,h=h,a=ra,b=rb,shear_N=shear,moment_Nmm=moment,
                       web_force_N=force,stiffness_N_mm=k,ratio=fraction,ratio_min=floor,
                       displacement_mm=force/k,vm99_MPa=stress*force,peak_MPa=peak*force,
                       removed_mm3=np.pi*ra*rb*T,passed=int(passed)))
    # Refine in decreasing void area. Reject coarse-grid false positives.
    for q in sorted(options,key=lambda q:-q['removed_mm3']):
        if q['passed']:
            k,s,p = web_fem(h,q['a'],q['b'],.375)
            if k/web_fem(h,0,0,.375)[0]>=floor and s*force<6 and force/k<.070:
                best = q
                break
            q['passed'] = 0
    else:
        raise ValueError(f"No feasible web at {x}, {y}")
    for row in options:
        row['selected'] = int(row is best)
    return best,options
