"""2-D section screening only. No flight release or structural inference."""
import csv
from pathlib import Path
import numpy as np
import neuralfoil as nf

def coordinates(reflex, thickness):
    x = (1 - np.cos(np.linspace(0, np.pi, 251))) / 2
    t = 5 * thickness * (.2969*np.sqrt(x)-.126*x-.3516*x*x+.2843*x**3-.1036*x**4) + .5/100*x
    camber = reflex * x**5
    return np.vstack([np.c_[x[::-1], (camber+t)[::-1]], np.c_[x[1:],(camber-t)[1:]]])

def main():
    Path('evidence').mkdir(exist_ok=True)
    with open('evidence/section-screen.csv','w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(['thickness_law','reflex','Re','Ncrit','target_cl','CD','CM','confidence'])
        alphas=np.linspace(-4,12,65)
        for thickness in (.105,.115,.125,.135):
            for reflex in (.006,.009,.012,.015):
                p=coordinates(reflex,thickness)
                for re in (50000,65000,80000,100000):
                    for ncrit in (3,7):
                        r=nf.get_aero_from_coordinates(p,alpha=alphas,Re=re,n_crit=ncrit,model_size='large')
                        for cl in (.3,.45,.6):
                            crossings=np.where((r['CL'][:-1]<=cl)&(cl<r['CL'][1:]))[0]
                            if not crossings.size:
                                out.writerow([thickness,reflex,re,ncrit,cl,'','','']); continue
                            i=crossings[0]; frac=(cl-r['CL'][i])/(r['CL'][i+1]-r['CL'][i])
                            vals=[(1-frac)*r[k][i]+frac*r[k][i+1] for k in ('CD','CM','analysis_confidence')]
                            out.writerow([thickness,reflex,re,ncrit,cl,*[round(v,6) for v in vals]])
if __name__=='__main__': main()
