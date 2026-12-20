"""R3/R4 comparison at identical lift coefficient and nominal airframe mass."""
from math import sqrt
from aero import Wing, study
from design import current_wing

for label,w in [('R3',Wing(slope=.49, tip=24, ref=.009, wash=2.2)),('R4',current_wing())]:
 print(label,'span',2*w.B,'seam',w.join,'root and tip chords',w.te(w.join)-w.le(w.join),w.te(w.B)-w.le(w.B))
 for cl in (.3,.45,.6):
    r = study(w,cl,n=36,k=8)
    v=sqrt(2*.24*9.81/(1.225*(w.S/1e6)*cl))
    print('CL',cl, {k:float(round(r[k],5)) for k in ('S','AR','MAC','NP','CG','alpha','up','CDi','cl_peak','root_mm')},'km/h at 240 g',round(v*3.6,2))
