"""Measure print-plane skin on the exported STL, independently of slicer paths."""
from design import PRINT_WALL_MM, SEAM_CAP_MM, DOWEL_BORE_DEPTH_MM
from pathlib import Path
import sys
import manifold3d as md
import numpy as np
from shapely import LineString, MultiLineString
import trimesh as tr


def gauge(mesh, z, sign):
    loops = mesh.slice(z).to_polygons()
    # Follow the outer boundary from the apex to 2 mm depth on both
    # sides. Leave another 0.6 mm along each side before measuring
    # distance to the remaining boundaries, including open cavities.
    j = max(range(len(loops)), key=lambda k: max(sign*loops[k][:,1]))
    p = loops.pop(j)
    p = np.roll(p, -(sign*p[:,1]).argmax(), axis=0)
    d = sign*(p[0,1]-p[:,1])
    def ends(depth):
        ids = np.flatnonzero(d >= depth)
        return ids[0], ids[-1]
    a,b = ends(2)
    c,e = ends(2.6)
    face = LineString(np.vstack([p[b+1:],p[:a]]))
    return face.distance(MultiLineString([p[c:e+1]] + [np.vstack([q,q[0]]) for q in loops]))


def inspect(path):
    part = tr.load(path)
    mesh = md.Manifold(md.Mesh64(np.array(part.vertices), np.array(part.faces,dtype=np.uint64)))
    assert mesh.status() == md.Error.NoError
    panel = path.stem.endswith('panel')
    # Probe both faces of each transverse dowel diaphragm in bed coordinates.
    d = DOWEL_BORE_DEPTH_MM + 1.25
    half = SEAM_CAP_MM / 2
    for z in ([d] if panel else [d, part.extents[2]-d]):
        areas = [mesh.slice(z+u).area() for u in (-half-.02,-half+.02,half-.02,half+.02)]
        a,b,c,e = areas
        assert min(b,c) > max(a,e)+8, (path,z,areas)
        print(path, 'diaphragm at', z, 'mm, outer/inner/inner/outer areas mm²', np.round(areas,2))
    sign = 1 if path.stem.startswith('left') else -1
    # Skip the lens aperture and solid tip. Check at layer midplanes.
    values = [(i, gauge(mesh, i*.2+.1, sign))
              for i in (range(5,760) if panel else range(45,770))]
    i,width = min(values, key=lambda pair: pair[1])
    assert width >= PRINT_WALL_MM - .005, (path, i, width)
    print(path, len(values), 'sections, minimum %.5f mm at Z %.1f mm' % (width,i*.2+.1),flush=True)


if __name__ == '__main__':
    for name in sys.argv[1:] or sorted(Path("STL").glob("*_center.stl")) + sorted(Path("STL").glob("*_panel.stl")):
        inspect(Path(name))
