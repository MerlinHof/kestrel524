"""Section integration of exported CAD, plus independent local web refinement."""
import argparse
import csv
from pathlib import Path
import numpy as np
import manifold3d as md
import trimesh as tr
from structure import E, NU, LOAD, TORQUE, T, loads, save, web_fem
from design import current_wing


def properties(loops):
    # Signed Green integrals retain the negative shells of hollow prints.
    area = first = second = 0.
    zmin,zmax = 100.,-100.
    for loop in loops:
        x,z = loop.T
        X,Z = np.roll(loop,-1,axis=0).T
        cross = x*Z-X*z
        area += cross.sum()/2
        first += cross@(z+Z)/6
        second += cross@(z*z+z*Z+Z*Z)/12
        zmin,zmax = min(zmin,z.min()),max(zmax,z.max())
    assert area>0
    centroid = first/area
    inertia = second-first**2/area
    assert inertia>0
    return area,inertia,max(zmax-centroid,centroid-zmin)


def beam(path,step=2):
    scene = tr.load(path).geometry
    wing = current_wing()
    solids = []
    for key in ('left_center','left_panel'):
        m = scene[key]
        body = md.Manifold(md.Mesh64(np.array(m.vertices),np.array(m.faces,dtype=np.uint64)))
        assert body.status()==md.Error.NoError
        solids.append(body.rotate((-90,0,0)))
    rows = []
    # Midpoint quadrature. Deflection at Y=270, retaining loads from the tip.
    for y in np.arange(step/2,270,step):
        section = solids[int(y>155)].slice(-y)
        area,I,c = properties(section.to_polygons())
        assert np.isclose(area,section.area())
        shear,M = loads(y)
        rows.append(dict(y_mm=y,V_N=shear,M_Nmm=M,area_mm2=area,I_mm4=I,
                         bending_MPa=M*c/I,deflection_increment_mm=(270-y)*M*step/(E*I)))
    return rows


def torsion():
    # Closed forward cell only: omit the open center, servo and raised tips.
    w = current_wing()
    rows = []
    for y in np.arange(94.,270.,2):
        u = np.linspace(.015,.77,120)
        profile = np.array([w.point(y,v,d)[[0,2]] for d in (-1,1) for v in u[::(-d)]])
        area,_,_ = properties([profile])
        perimeter = np.linalg.norm(np.diff(np.vstack([profile,profile[0]]),axis=0),axis=1).sum()
        J = 4*area**2*T/perimeter
        rows.append(dict(y_mm=y,area_mm2=area,J_mm4=J,torque_Nmm=TORQUE,
                         shear_MPa=TORQUE/(2*area*T),
                         twist_increment_deg=np.degrees(2*TORQUE/(E/(2*(1+NU))*J))))
    return rows


def refinement():
    with open('evidence/r15-webs.csv') as f:
        choices = list(csv.DictReader(f))
    out = []
    for q in choices:
        if q['selected']!='1':
            continue
        h,a,b,F = [float(q[key]) for key in ('h','a','b','web_force_N')]
        k,s,p = web_fem(h,a,b,.375)
        out.append(dict(x=q['x'],y=q['y'],k_fine=k,
                 k_change_pct=100*(k/float(q['stiffness_N_mm'])-1),
                 fine_vm99_MPa=s*F,fine_peak_MPa=p*F,slip_mm=F/k,
                 fine_ratio=k/web_fem(h,0,0,.375)[0],floor=q['ratio_min']))
    return out


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--solid',type=Path,help='Optional control layout.glb with all web holes disabled')
    args = parser.parse_args()
    # Analytic regression: 20 by 10 mm rectangle with centered 10 by 4 hole.
    rect = np.array([[-1,-1],[1,-1],[1,1],[-1,1]])
    assert np.allclose(properties([rect*[10,5],rect[::-1]*[5,2]]),
                       [160,(20*10**3-10*4**3)/12,5])
    print("3g half-wing root V, M:",loads(0),"outboard seam:",loads(155))
    for label,path in [('graded','layout.glb'),('solid',args.solid)]:
        if not path:
            continue
        rows = beam(path)
        save('r15-'+label+'.csv',rows)
        parts = tr.load(path).geometry
        print(label,"four sections g",sum(parts[key].volume*.00124 for key in parts
                                         if key.endswith(('_center','_panel'))))
        for step in (2,1):
            values = rows if step==2 else beam(path,step)
            print("step mm",step,"peak nominal bending MPa",max(q['bending_MPa'] for q in values),
                  "deflection at 270 mm",sum(q['deflection_increment_mm'] for q in values))
    tor = torsion()
    save('r15-torsion.csv',tor)
    print("torsion model, deg",sum(r['twist_increment_deg'] for r in tor),
          "max shear MPa",max(r['shear_MPa'] for r in tor))
    fine = refinement()
    save('r15-refinement.csv',fine)
    print("fine web cases",len(fine),"max abs stiffness delta %",max(abs(q['k_change_pct']) for q in fine),
          "max VM99 MPa",max(q['fine_vm99_MPa'] for q in fine),
          "max slip mm",max(q['slip_mm'] for q in fine),
          "below stiffness floor",sum(q['fine_ratio']<float(q['floor']) for q in fine))
