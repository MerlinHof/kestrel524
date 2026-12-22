"""Screen section families and seam-free full-wing geometry; no flight release."""
import argparse
import csv
from dataclasses import dataclass
from functools import cached_property
from itertools import product
from pathlib import Path
import numpy as np
import neuralfoil as nf

from aero import Wing, lattice, study, sm
from design import WING_PARAMETERS, TARGET_CG_MM, HARDWARE_BUDGET
from airfoil_catalog import ANALYTIC, EXTERNAL, analytic, read_uiuc, surfaces

RE_GRID = (45_000, 65_000, 85_000, 105_000, 130_000, 165_000)
CL_GRID = (.00, .15, .30, .45, .60, .75, .90, 1.05)
ALPHA = np.arange(-8., 13.01, .25)
# Early forced transition is a sensitivity proxy, not a measurement of FDM roughness.
TRANSITIONS = {"smooth": (8., 1.), "early": (3., .15)}
RHO, G, NU = 1.225, 9.80665, 1.5e-5
PACK_G = HARDWARE_BUDGET["2S"][0]
MASS_G, CG = 338.18, TARGET_CG_MM
LIFT_CASES = (.36, .44, .52, .60)
GRID = ((14,4), (26,4), (32,8), (42,8), (58,12))
LIMITS = dict(min_margin=.04, max_margin=.10, trim_deg=5., max_alpha_deg=11.,
              ranking_fraction=.05)


def inverse_polar(r, lift=CL_GRID):
    """First pre-peak rising crossing, with no interpolation through failure."""
    trend = np.convolve(np.pad(r["CL"], (2,2), mode="edge"), [.1,.2,.4,.2,.1], mode="valid")
    stop = int(np.argmax(trend)) + 1
    cl = r["CL"][:stop]
    result = np.full((len(lift),3), np.nan)
    for j,q in enumerate(lift):
        good = np.flatnonzero((cl[:-1] <= q) & (q < cl[1:]))
        if not good.size:
            continue
        i = good[0]
        u = (q-cl[i])/(cl[i+1]-cl[i])
        result[j] = [r[k][i]*(1-u)+r[k][i+1]*u for k in ("CD","CM","analysis_confidence")]
    return result


@dataclass(frozen=True)
class Section:
    name: str
    native: object
    analytic_section: bool = False

    @cached_property
    def camber_table(self):
        x = (1 - np.cos(np.linspace(0,np.pi,401)))/2
        return x, np.mean(surfaces(self.coords(.115, 100))(x), axis=0)

    def ordinates(self, x, thickness, chord, printable):
        if self.analytic_section:
            p = analytic(self.name, thickness, chord)
            return surfaces(p)(x)
        up, lo = self.native(x)
        if not printable:
            return up, lo
        c, h = (up+lo)/2, (up-lo)/2
        xx = np.linspace(0,1,1001)
        uu,ll = self.native(xx)
        # Match the baseline thickness envelope and the 1 mm CAD trailing edge,
        # without counting the original trailing-edge gap twice.
        h = (h-x*(uu[-1]-ll[-1])/2) * thickness / np.max(uu-ll)
        h += .5/chord*x
        return c+h,c-h

    def coords(self, t, chord, printable=True):
        x = (1 - np.cos(np.linspace(0,np.pi,181)))/2
        if self.analytic_section:
            return analytic(self.name, t, chord)
        u,l = self.ordinates(x,t,chord,printable)
        return np.vstack([np.c_[x[::-1],u[::-1]],np.c_[x[1:],l[1:]]])


class Candidate(Wing):
    """Shape built before segmentation. Sweep shears constant-chord stations."""
    def __init__(self, section, sweep=0., dih=None, tip=None, wash=None):
        self.section = section
        self.sweep = sweep
        self.baseline_sweep = np.rad2deg(np.arctan(.75*WING_PARAMETERS["slope"]+.25*WING_PARAMETERS["taper"]))
        self.shift_per_mm = np.tan(np.deg2rad(self.baseline_sweep+sweep))-np.tan(np.deg2rad(self.baseline_sweep))
        self.base_reflex = WING_PARAMETERS["ref"]
        super().__init__(**(WING_PARAMETERS | {k: v for k,v in dict(tip=tip,wash=wash,dih=dih).items() if v is not None}))

    def shift(self,y):
        return max(0.,abs(y)-self.J)*self.shift_per_mm

    def le(self,y):
        return super().le(y)+self.shift(y)

    def te(self,y):
        return super().te(y)+self.shift(y)

    def point(self,y,u,d=0):
        pos = super().point(y,u,d)
        if self.section is None or self.section.name == "R10":
            return pos
        x = abs(y)
        w = sm((x-42)/45)
        chord = self.te(x)-self.le(x)
        if chord < 1e-8 or w == 0:
            return pos
        mean = np.interp(u, *self.section.camber_table)
        # The lattice only uses the mean line; blend the fixed central bay out.
        pos[2] += w*chord*(mean-self.base_reflex*u**5)
        return pos


def write_csv(path, rows):
    if not rows:
        raise ValueError(f"No records for {path}")
    with path.open("w", newline="") as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        out.writeheader()
        out.writerows({k: f"{v:.8g}" if isinstance(v,(float,np.floating)) else v
                       for k,v in row.items()} for row in rows)


def sections(cache, download, smoke):
    names = ("R10","NACA0012") if smoke else ANALYTIC
    for name in names:
        yield Section(name,None,True)
    if not smoke:
        for name in EXTERNAL:
            yield Section(name,surfaces(read_uiuc(name,cache,download)))


def polar_table(s, printable):
    re, a = np.meshgrid(RE_GRID, ALPHA, indexing="ij")
    rows = {}
    for case,(ncrit,xtr) in TRANSITIONS.items():
        p = nf.get_aero_from_coordinates(s.coords(.12 if s.name.startswith("NACA") else .115,100,printable),
                                       alpha=a.ravel(), Re=re.ravel(), n_crit=ncrit,
                                       xtr_upper=xtr,xtr_lower=xtr,model_size="large")
        rows[case] = np.array([inverse_polar({k:np.asarray(p[k]).reshape(a.shape)[i]
                            for k in ("CL","CD","CM","analysis_confidence")}) for i in range(len(RE_GRID))])
    return rows


def polar_interp(table, re, cl):
    """Bilinear interpolation. Report span fraction supported by the polar."""
    ii = np.clip(np.searchsorted(RE_GRID,re)-1,0,len(RE_GRID)-2)
    jj = np.clip(np.searchsorted(CL_GRID,cl)-1,0,len(CL_GRID)-2)
    outside = (re<RE_GRID[0]) | (re>RE_GRID[-1]) | (cl<CL_GRID[0]) | (cl>CL_GRID[-1])
    ri, ci = np.asarray(RE_GRID), np.asarray(CL_GRID)
    u = np.clip((re-ri[ii])/(ri[ii+1]-ri[ii]),0,1)
    v = np.clip((cl-ci[jj])/(ci[jj+1]-ci[jj]),0,1)
    c = np.stack((table[ii,jj],table[ii+1,jj],table[ii,jj+1],table[ii+1,jj+1]))
    p = np.einsum("ij,ijk->jk", np.stack(((1-u)*(1-v),u*(1-v),(1-u)*v,u*v)),c)
    valid = ~outside & np.isfinite(p).all(axis=1) & (p[:,2] >= .75)
    return p[:,0], valid


def trimmed_power(w, h, cl, mass, table, center_polar, case):
    r = study(w,cl,cg=CG,prepared=h)
    y, _, local = study(w,cl,cg=CG,prepared=h,loads=True)
    station = h[2]*np.diff(h[0])/w.S
    v = np.sqrt(2*mass/1000*G/(RHO*w.S*1e-6*cl))
    re = v*h[2]*.001/NU
    section, supported = polar_interp(table[case],re,local)
    center, valid_center = polar_interp(center_polar[case],re,local)
    f = np.array([sm((abs(z)-42)/45) for z in y])
    supported = ((f <= 0) | supported) & ((f >= 1) | valid_center)
    # Conservative proxy for out-of-polar strips; don't present them as evidence.
    section = np.where(np.isfinite(section),section,.065)
    center = np.where(np.isfinite(center),center,.065)
    cdp = np.dot(station, f*section+(1-f)*center)
    incidence_penalty = .00007*r["up"]**2
    parasitic = .012 if case == "smooth" else .020
    eta, aux = (.60,1.5) if case == "smooth" else (.46,2.4)
    electrical = (r["CDi"]+cdp+parasitic+incidence_penalty)*.5*RHO*v**3*w.S*1e-6/eta+aux
    return electrical, float(np.dot(station,supported)/sum(station)), r


def evaluate(w, tables, base, n, k, *, mass=MASS_G, lift_cases=LIFT_CASES):
    h = lattice(w,n,k)
    opt = {}
    for case in TRANSITIONS:
        cases = [(cl,*trimmed_power(w,h,cl,mass,tables,base,case)) for cl in lift_cases]
        # Score the best supported practical operating point; no extrapolated win.
        feasible = [q for q in cases if q[2]>=.91 and abs(q[3]["up"])<=LIMITS["trim_deg"]
                    and q[3]["alpha"]<=LIMITS["max_alpha_deg"]]
        opt[case] = min(feasible or cases,key=lambda q:q[1])
    cl, watts, coverage, rr = opt["early"]
    nominal = study(w,.52,cg=CG,prepared=h)
    margin = (nominal["NP"]-CG)/w.mac
    ok = (LIMITS["min_margin"]<=margin<=LIMITS["max_margin"]
          and nominal["Clbeta"]<0 and nominal["Cnbeta"]>0
          and all(q[2]>=.91 and abs(q[3]["up"])<=LIMITS["trim_deg"]
                  and q[3]["alpha"]<=LIMITS["max_alpha_deg"] for q in opt.values()))
    return dict(section=w.section.name,sweep_delta=w.sweep,dihedral=w.dih,tip_rise=w.tip,
                washout=w.wash,n=n,k=k,trim_at_cl052=nominal["up"],margin=margin,
                induced_at_cl052=nominal["CDi"],roll_proxy=nominal["Clbeta"],
                yaw_proxy=nominal["Cnbeta"],smooth_w=opt["smooth"][1],
                early_w=watts,smooth_cl=opt["smooth"][0],early_cl=cl,
                coverage=min(coverage,opt["smooth"][2]),eligible=int(ok),
                score=(watts+opt["smooth"][1])/2)


def main(argv=None):
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--cache",type=Path,default=Path(".airfoil-cache"))
    cli.add_argument("--out",type=Path,default=Path("evidence"))
    cli.add_argument("--download",action="store_true")
    cli.add_argument("--smoke",action="store_true")
    cli.add_argument("--only-polar",action="store_true")
    a=cli.parse_args(argv)
    a.out.mkdir(parents=True,exist_ok=True)
    s={q.name:q for q in sections(a.cache,a.download,a.smoke)}
    tables,section_rows={},[]
    for name,section in s.items():
        for printable in ((True,) if section.analytic_section else (False,True)):
            p=polar_table(section,printable)
            if printable:
                tables[name]=p
            for case,t in p.items():
                for (i,re),(j,cl) in product(enumerate(RE_GRID), enumerate(CL_GRID)):
                    section_rows.append(dict(section=name,shape="printable" if printable else "native",
                      transition=case,re=re,cl=cl,cd=t[i,j,0],cm=t[i,j,1],confidence=t[i,j,2]))
    write_csv(a.out/"section-comparison.csv",section_rows)
    if a.only_polar:
        return
    base = tables["R10"]
    baseline=("R10",0.,WING_PARAMETERS["dih"],WING_PARAMETERS["tip"],WING_PARAMETERS["wash"])
    if a.smoke:
        specs=[baseline,("NACA0012",*baseline[1:])]
    else:
        specs=[baseline]+list(product(s,(-4.,0.,4.),(1.,2.5,4.),(0.,14.,21.),(0.8,2.2,3.6)))
    def eval_spec(spec,n,k,**kwargs):
        return evaluate(Candidate(s[spec[0]],*spec[1:]),tables[spec[0]],base,n,k,**kwargs)
    first=[]
    for i,spec in enumerate(specs,1):
        first.append(eval_spec(spec,*GRID[0]))
        if i%162==0:
            print(f"Coarse screening {i}/{len(specs)}",flush=True)
    write_csv(a.out/"wing-screen.csv",first)
    if a.smoke:
        print(f"Smoke: {len(section_rows)} polar points, {len(first)} wing designs.")
        return
    def key(r):
        return (r["section"],r["sweep_delta"],r["dihedral"],r["tip_rise"],r["washout"])
    first.sort(key=lambda r:r["score"])
    per_section={name:next((key(r) for r in first if r["section"]==name and r["eligible"]),
                           next(key(r) for r in first if r["section"]==name)) for name in s}
    # Coarse-grid trim can flip direction. Keep the best contenders from
    # every family, including some irrespective of the coarse eligibility.
    shortlist=list(dict.fromkeys([baseline,*per_section.values(),
             *[key(r) for r in first if r["eligible"]][:24],*[key(r) for r in first[:12]]]))
    mid = [eval_spec(spec,*GRID[2]) for spec in shortlist]
    mid.sort(key=lambda r:r["score"])
    top=list(dict.fromkeys([baseline,*[key(r) for r in mid if r["eligible"]][:8],*[key(r) for r in mid[:4]]]))
    fine=[eval_spec(spec,n,k) for spec in top for n,k in GRID[1:]]
    write_csv(a.out/"wing-refinement.csv",mid+fine)
    detailed=[]
    for spec in top:
        q=[r for r in fine if key(r)==spec]
        before,final=q[-2:]
        stable=(abs(before["trim_at_cl052"]-final["trim_at_cl052"])<=.30
                and abs(before["margin"]-final["margin"])<=.005
                and abs(before["score"]/final["score"]-1)<=.025)
        detailed.append(dict(**final,converged=int(stable),
                             trim_change=final["trim_at_cl052"]-before["trim_at_cl052"]))
    by_base=next(r for r in detailed if key(r)==baseline)
    for r in detailed:
        r["relative_gain"] = (by_base["score"]-r["score"])/by_base["score"]
        r["worth_prototyping"] = int(r["eligible"] and r["converged"]
            and r["relative_gain"] >= LIMITS["ranking_fraction"]
            and r["smooth_w"] <= by_base["smooth_w"] and r["early_w"] <= by_base["early_w"])
    sensitivity=[]
    for spec in top:
        w=Candidate(s[spec[0]],*spec[1:])
        h=lattice(w,*GRID[-1])
        for battery,extra,case in product((120,150,160,180,210),(0,15),TRANSITIONS):
            mass=MASS_G-PACK_G+battery+extra
            e=46.8/PACK_G*battery
            scores=[(cl,*trimmed_power(w,h,cl,mass,tables[spec[0]],base,case)) for cl in LIFT_CASES]
            eligible = [q for q in scores if q[2]>=.91 and abs(q[3]["up"])<=LIMITS["trim_deg"]
                        and q[3]["alpha"]<=LIMITS["max_alpha_deg"]]
            cl,watts,coverage,_=min(eligible or scores,key=lambda q:q[1])
            sensitivity.append(dict(section=spec[0],sweep_delta=spec[1],dihedral=spec[2],
                tip_rise=spec[3],washout=spec[4],battery_g=battery,extra_g=extra,
                model_mass_g=mass,transition=case,cl=cl,watts=watts,coverage=coverage,
                supported=int(bool(eligible)),usable_wh=.8*e,modeled_minutes=60*.8*e/watts,
                physical_pack_fit="not_checked"))
    write_csv(a.out/"mass-power-sensitivity.csv",sensitivity)
    detailed.sort(key=lambda r:r["score"])
    write_csv(a.out/"wing-final.csv",detailed)
    print(f"{len(section_rows)} polar points; {len(first)} coarse wings; {len(mid)} refined; {len(top)} fine-grid comparisons.")
    for r in detailed:
        print(key(r), "eligible/converged",r["eligible"],r["converged"],"smooth/early W",
              round(r["smooth_w"],3),round(r["early_w"],3),
              "margin/trim",round(r["margin"]*100,2),round(r["trim_at_cl052"],3))


if __name__=="__main__":
    main()
