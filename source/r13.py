"""Cruise screening for the 620 mm tooling. Run from repository root."""
from itertools import product
from study_620 import evaluate, gate, write, score
from design import WING_PARAMETERS

def compare():
    results=[]
    for slope, wash, ref, tip in product((.285,.29,.30),(.8,1.2,1.6),(.006,.009,.012),(20,23)):
        cfg=dict(slope=slope,wash=wash,ref=ref,tip=tip)
        metrics=evaluate(WING_PARAMETERS|cfg,30,8)
        results.append(cfg|metrics|dict(passes=gate(metrics),cost=score(metrics)))
    results.sort(key=lambda r:(not r['passes'],r['cost']))
    write('r13-screen.csv',results)


if __name__ == "__main__":
    compare()
