import json
from design import current_wing
J=current_wing().join
hinge=json.load(open("viewer-geometry.json"))["hinge"]
import numpy as np,trimesh as tr,vtk
from vtk.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray
S=tr.load('layout.glb').geometry
def vtkmesh(m):
 p=vtk.vtkPoints();p.SetData(numpy_to_vtk(m.vertices,deep=True))
 t=vtk.vtkCellArray();t.SetCells(len(m.faces),numpy_to_vtkIdTypeArray(np.c_[np.full(len(m.faces),3),m.faces].flatten(),deep=True))
 d=vtk.vtkPolyData();d.SetPoints(p);d.SetPolys(t);return d
def collide(a,b):
 f=vtk.vtkCollisionDetectionFilter()
 for i,m in enumerate([a,b]):
  f.SetInputData(i,vtkmesh(m));f.SetMatrix(i,vtk.vtkMatrix4x4())
 f.SetCollisionModeToFirstContact();f.SetBoxTolerance(0);f.SetCellTolerance(0);f.Update()
 return f.GetNumberOfContacts()
for name,side in [('left',1),('right',-1)]:
 panel=S[name+'_panel'];center=S['01_center']
 # Outer root profile is unchanged. Check all four mating socket centers
 # for solid clearance below, where they cross the same y=87 face.
 assert abs(center.bounds[1 if side==1 else 0,1]-J*side)<1e-5
 assert abs(panel.bounds[0 if side==1 else 1,1]-J*side)<1e-5
 a,b=(np.array(q)*[1,side,1] for q in hinge);e=S[name+'_elevon'];horn=S[name+'_horn']
 print('horn neutral intersection',collide(e,horn))
 print('Testing -25 through +25 degrees by 0.5')
 for deg in np.arange(-25,25.1,.5):
  r=tr.transformations.rotation_matrix(np.deg2rad(deg*side),b-a,a)
  m=(e+horn).apply_transform(r)
  assert not collide(panel,m) and not collide(center,m),deg
 print('101 angles clear')
print('hatch overlap',collide(S['01_center'],S['02_hatch']))
# The old full-width cylinder must now intersect the solid airframe.
former=tr.creation.cylinder(radius=1.5,segment=[[106,-132,0],[106,132,0]],sections=48)
for n in ('01_center','left_panel','right_panel'):
 assert collide(S[n],former),n
 print(n,'former tube path intersects solid')
for name,gauge in tr.load('preview.glb').geometry.items():
 if '_dowel_' not in name: continue
 assert not collide(S['01_center'],gauge),name
 assert not collide(S[name.split('_')[0]+'_panel'],gauge),name
 print(name,'2 mm gauge clears both parts')
for side in [-1,1]:
 assert not collide(center,tr.creation.box([8.5,19,3.8]).apply_translation([81,44.5*side,-.5]))
for x,y,z in [(37,0,17),(71,0,21),(69,0,15)]:
 pack=tr.creation.box([{37:30,71:40,69:34}[x],{37:55,71:70,69:65}[x],z]).apply_translation([x,y,-10+z/2])
 assert not collide(center,pack) and not collide(S['02_hatch'],pack)
for side in [-1,1]:assert not collide(center,tr.creation.box([22,10,16]).apply_translation([81,57*side,1.3]))
print('Clear: all six 2 mm toothpick gauges, cable, pack, and servo envelopes.')
