"""Read PrusaSlicer 2.9 linear G-code in the supplied part orientation."""
import re
import sys
import csv
from pathlib import Path
import numpy as np


def runs(layer):
    paths = []
    last = None
    drawing = False
    for line in layer.splitlines():
        if line.startswith("G1 X"):
            xy = tuple(map(float,re.match(r"G1 X([-\d.]+) Y([-\d.]+)",line).groups()))
            if last is not None and " E" in line:
                if not drawing:
                    paths.append([last])
                paths[-1].append(xy)
                drawing = True
            else:
                drawing = False
            last = xy
    return [np.array(p) for p in paths]


def depth(paths, sign):
    # The leading edge is max Y on left-hand prints and min Y on right-hand prints.
    # Trace the extrusion run containing the apex in both directions, stopping
    # at the first travel move. Do not join separate runs across travel.
    p = max(paths, key=lambda a: (sign*a[:,1]).max())
    y = sign*p[:,1]
    k = y.argmax()
    return y[k]-max(y[:k+1].min(),y[k:].min())


def audit(path,part):
    layers = Path(path).read_text().split(';LAYER_CHANGE')[1:]
    is_panel = part.endswith('panel')
    assert len(layers)==775
    results = {}
    for i,layer in enumerate(layers):
        z = float(re.search(r';Z:([\d.]+)',layer).group(1))
        assert abs(z-.2*(i+1))<.001
        # Check every center layer, including the foremost run at the lens.
        # The solid panel tip tapers away and cannot support this depth test.
        if not is_panel or z <= 152:
            results[z] = depth(runs(layer),1 if part.startswith('left') else -1)
    return results


if __name__ == '__main__':
    part,old,new = sys.argv[1:]
    a,b = audit(old,part),audit(new,part)
    assert a.keys()==b.keys()
    with open(f'evidence/r19-{part}-paths.csv','w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['layer_z_mm','R18_uninterrupted_depth_mm','R19_uninterrupted_depth_mm'])
        writer.writerows([z,round(a[z],3),round(b[z],3)] for z in a)
    for name,q in [('R18',a),('R19',b)]:
        misses=[k for k,v in q.items() if v<2]
        print(part,name,len(q)-len(misses),'/',len(q),'pass. First exceptions',misses[:24])
    assert min(b.values()) >= 2, part
