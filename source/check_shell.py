"""Measure true surface-normal wall thickness in exported rear shoulder meshes."""
import numpy as np
import manifold3d as md
import trimesh as tr
from design import PRINT_WALL_MM

def inspect(name):
    # Recover assembly coordinates from the exported bed-oriented STL.
    side=1 if name.startswith("left") else -1
    original=tr.load("layout.glb").geometry[name].copy()
    transform=tr.geometry.align_vectors([0,side,0],[0,0,1])
    original.apply_transform(transform)
    offset=-original.bounds[0]+np.r_[[90,90]-original.extents[:2]/2,0]
    part=tr.load("STL/"+name+".stl")
    part.apply_translation(-offset)
    part.apply_transform(np.linalg.inv(transform))
    body=md.Manifold(md.Mesh64(part.vertices.copy(),part.faces.astype("uint64")))
    assert body.status()==md.Error.NoError
    readings=[]
    for x in np.arange(120,149.51,.5):
        for y in np.arange(.5,20.01,.5):
            for sign in (-1,1):
                hits=body.ray_cast((x,side*y,sign*30),(x,side*y,-sign*30))
                if not hits: continue
                p=np.array(hits[0].position);n=np.array(hits[0].normal)
                if n[2]*sign<.25: continue
                inner=body.ray_cast(p-n*.0001,p-n*2)
                if inner:
                    readings.append(np.linalg.norm(np.array(inner[0].position)-p))
    assert len(readings)>4000
    assert min(readings)>=PRINT_WALL_MM-.005,(name,min(readings))
    print(name,len(readings),"surface-normal measurements, minimum %.5f mm"%min(readings))

if __name__=="__main__":
    for name in ("left_center","right_center"):inspect(name)
