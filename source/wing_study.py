"""Regenerate the R3 small-angle, inviscid results from the actual wing."""
from aero import Wing, study

w = Wing(slope=.49, tip=24, ref=.009, wash=2.2)
print('R3 main wing: root and tip chords', w.te(87)-w.le(87), w.te(262)-w.le(262))
for cl in (.3,.45,.6):
    r = study(w,cl,n=36,k=8,cg=87)
    print('CL',cl, {k:float(round(r[k],5)) for k in ('S','AR','MAC','NP','alpha','up','CDi','cl_peak')})
