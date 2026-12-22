"""Audit each delivered print in machine coordinates, with its recommended outer brim."""
import csv
from pathlib import Path
import numpy as np
import trimesh as tr
from design import PRINT_ENVELOPE_MM


def brim(name):
    if name.endswith('_fit') or name.endswith('_center') or name == '03_motor':
        return 3
    if name.endswith(('_panel', '_elevon')):
        return 6
    if name.endswith('_cover'):
        return 4
    return {'02_hatch':12, '04_grip':0}[name]


def audit():
    bed = np.array(PRINT_ENVELOPE_MM)
    production = sorted(Path('STL').glob('*.stl'))
    samples = sorted(Path('fit').glob('*.stl'))
    archives = sorted(Path('3MF').glob('*.3mf'))
    assert [p.stem for p in archives] == [p.stem for p in production]
    assert len(production) == 11 and len(samples) == 7
    rows = []
    for path in production + samples + archives:
        mesh = tr.load_mesh(path)
        assert mesh.is_volume, path
        lo, hi = mesh.bounds
        edge = min(*lo[:2], *(bed-hi)[:2]) - brim(path.stem)
        assert abs(lo[2]) < 1e-5 and hi[2] <= bed[2] and edge >= 0, path
        if path.suffix == '.3mf':
            source = tr.load_mesh('STL/' + path.stem + '.stl')
            assert np.allclose(mesh.bounds, source.bounds, atol=1e-5, rtol=0)
        rows.append([str(path), *mesh.extents.round(3), brim(path.stem),
                     round(edge,3), round(bed[2]-hi[2],3)])
    with open('evidence/print-fit.csv','w', newline='') as file:
        writer = csv.writer(file, lineterminator='\n')
        writer.writerow(['file','x_mm','y_mm','z_mm','brim_mm','min_xy_left_mm','z_left_mm'])
        writer.writerows(rows)
    print(len(rows), 'files. Minimum XY after brim and Z margins in mm:',
          min(r[-2] for r in rows), min(r[-1] for r in rows))


if __name__ == '__main__':
    audit()
