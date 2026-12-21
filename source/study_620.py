"""Reproducible small-angle comparison of 620 mm planforms; no measured drag or stall."""
import csv
from itertools import product
from pathlib import Path
from math import degrees, atan
from aero import Wing, lattice, study

from design import TARGET_CG_MM as CG
BASE = dict(B=310, R=53, ref=.009, thickness=.115, wide=True, revised=True, elevon_end=267)
GRID = dict(slope=(.29,.34,.39,.44), taper=(.22,.28,.34), dih=(1.5,2.5,3.5),
            tip=(8,14,20), wash=(1.2,2.2,3.2))
REF = dict(B=264, R=53, slope=.45, tip=14, ref=.009, wash=2.2, thickness=.115,
           wide=True, revised=True)
LIFTS = (.35,.52,.62)

def evaluate(args,n,k):
    w=Wing(**args)
    built=lattice(w,n,k)
    r=[study(w,cl,cg=CG,prepared=built) for cl in LIFTS]
    return dict(S=w.S/1e4, AR=w.ar, MAC=w.mac, sweep_deg=degrees(atan(w.slope)),
        static_margin=(r[1]['NP']-CG)/w.mac, NP=r[1]['NP'], CDi=r[1]['CDi'],
        alpha=r[1]['alpha'], trim=r[1]['up'], roll=r[1]['Clbeta'], yaw=r[1]['Cnbeta'],
        local_cl=max(q['cl_peak'] for q in r), tip_cl=float(study(w,.62,cg=CG,prepared=built,loads=True)[2][abs(built[1])>w.B*.8].max()),
        max_trim=max(abs(q['up']) for q in r))

def gate(r):
    return (.04<=r['static_margin']<=.10 and r['S']>=6.8 and r['roll']<-.040
            and r['yaw']>.0015 and r['max_trim']<5 and r['tip_cl']<.70)

def score(r):
    # At common mass and near fixed cruise lift coefficient, induced force scales
    # directly with CDi; trim and tip loads are soft penalties, not drag models.
    return r['CDi']+.00030*r['max_trim']+.002*max(0,r['tip_cl']-.50)

def row(args,n,k):
    r=evaluate(BASE|args,n,k)
    return args|r|dict(pass_gate=int(gate(r)),score=score(r))

def write(name,rows):
    with open(Path("evidence")/name,"w",newline="") as f:
        out=csv.DictWriter(f,fieldnames=rows[0],lineterminator="\n");out.writeheader();out.writerows(rows)

def main():
    coarse=[row(dict(zip(GRID,x)),18,4) for x in product(*GRID.values())]
    coarse.sort(key=lambda r:(-r['pass_gate'],r['score']))
    write("kestrel620-coarse.csv",coarse)
    finalists=[row({key:x[key] for key in GRID},34,8) for x in coarse[:20]]
    finalists.sort(key=lambda r:(-r['pass_gate'],r['score']))
    write("kestrel620-finalists.csv",finalists)
    local=[row(dict(zip(GRID,x)),28,8) for x in product((.25,.27,.29,.31),(.19,.22,.25),(1.5,),(14,20,24),(.8,1.2,1.6))]
    local.sort(key=lambda r:(-r["pass_gate"],r["score"]))
    write("kestrel620-local.csv",local)
    configs=[("528-reference",REF)]+[(f"620-finalist-{i+1}",BASE|{key:x[key] for key in GRID})
            for i,x in enumerate(finalists[:3])]
    fine=[dict(variant=name,n=n,k=k)|args|evaluate(args,n,k)
          for name,args in configs for n,k in [(34,8),(42,8),(50,8)]]
    fields=list(dict.fromkeys(key for x in fine for key in x))
    write("kestrel620-refinement.csv",[{key:x.get(key,"") for key in fields} for x in fine])
    print("Passing coarse:",sum(r['pass_gate'] for r in coarse),"of",len(coarse))
    for x in finalists[:6]: print(x)
    for x in fine: print(x)
if __name__=="__main__":
    main()
