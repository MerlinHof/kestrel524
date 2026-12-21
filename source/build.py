import cadquery as c, numpy as np,trimesh as tr, os
from math import *
os.makedirs('STL',exist_ok=True)
A={}
def box(x,X,y,Y,z,Z):
 return c.Solid.makeBox(X-x,Y-y,Z-z,(x,y,z))
def prism(poly,y,Y):
 return c.Solid.extrudeLinear(c.Wire.makePolygon([(x,y,z) for x,z in poly],close=True),[],(0,Y-y,0))
def mesh(s):
 v,f=s.tessellate(.035,.12)
 return tr.Trimesh([i.toTuple() for i in v],f)
def add(n,s,axis='z'):
 m=s if isinstance(s,tr.Trimesh) else mesh(s)
 m.fix_normals(multibody=True)
 A[n]=m.copy()
 m=m.copy()
 if axis!='z':m.apply_transform(tr.geometry.align_vectors(dict(y=[0,1,0],Y=[0,-1,0],X=[-1,0,0],Z=[0,0,-1])[axis],[0,0,1]))
 m.apply_translation(-m.bounds[0]+np.r_[90-m.extents[:2]/2,0])
 path='STL/'+n+'.stl'
 m.export(path)
 a=tr.load(path)
 print(n,a.extents.round(2),round(a.area_faces[(a.triangles[:,:,2]<.001).all(1)].sum(),2),a.is_volume,a.body_count,round(a.area*.00046,1),round(a.volume*.00124,1),flush=True)
 assert a.is_volume and a.body_count==1 and max(a.extents)<180
from scipy.interpolate import CubicHermiteSpline as HS
from shapely import Polygon, constrained_delaunay_triangles
def sm(t):
 t=min(1,max(0,t));return t*t*(3-2*t)
from design import current_wing
wing=current_wing()
J,B0,E0,E1,T=wing.join,wing.B,wing.e0,wing.e1,wing.tip_start
le,te=wing.le,wing.te
def sec(y,u,d):return wing.point(y,u,d)[2]
def surf(x,y,d=1):
 z=sec(y,(x-le(y))/(te(y)-le(y)),d)
 if d<0 and x>110 and z< -12.5:z=-13+max(0,z+13.5)**2/2
 return z
def quad(a,b,c,d):return [[a,b,c],[a,c,d]]
def tri(poly,holes=[]):
 p=Polygon([(q[0],q[2]) for q in poly],holes)
 assert p.is_valid
 return [[(x,poly[0][1],z) for x,z in list(t.exterior.coords)[:3]] for t in constrained_delaunay_triangles(p).geoms]
def obj(f):
 v=np.round(np.array(f).reshape(-1,3),6)
 m=tr.Trimesh(v,np.arange(len(v)).reshape(-1,3))
 m.update_faces(m.nondegenerate_faces(height=1e-8));m.remove_unreferenced_vertices();m.fix_normals()
 if not m.is_volume:
  e,cnt=np.unique(m.edges_sorted,axis=0,return_counts=True)
  print('bad edges',len(e[cnt!=2]),m.vertices[e[cnt!=2][:4]])
 assert m.is_volume
 return m
def strip(a,b,loop=False):
 return sum([quad(a[i-1],a[i],b[i],b[i-1]) for i in range(0 if loop else 1,len(a))],[])
def loft(rows):
 return obj(tri(rows[0])+tri(rows[-1])+sum([strip(a,b,True) for a,b in zip(rows,rows[1:])],[]))
# Three structural dowels in a non-collinear pattern. The glued root
# faces and reinforced socket zones share the load. No carbon bore.
PICK_RADIUS=1.25
PICK_DEPTH=16
# (chord station, height), in assembled millimeters
pick_stations=((94,-3.3),(110,3.3),(132,-1.7))
def port(x,z,r):
 return [(x+r*cos(a),z+r*sin(a)) for a in np.linspace(3*pi/4,9*pi/4,33)]+[(x,z+r*sqrt(2))]
pins=[port(x,z,PICK_RADIUS) for x,z in pick_stations]
cable=[(76,-3),(86,-3),(86,1),(84,3),(78,3),(76,1)]
def bore(section,a,b,cap=False):
 def ring(y):return [(x,y,z) for x,z in section]
 return strip(ring(a),ring(b),True)+(tri(ring(b)) if cap else [])
def off(t,r):return r-sqrt(max(0,r*r-min(r,max(0,t))**2))
def xs(y):
 y=abs(y);a=le(y);b=te(y)
 arc=off(y-34,4)
 q=max(19+arc,a+6)
 rad=off(abs(y-57)-4.5,1.5)
 r=max(69+rad,q+4)
 v=np.r_[a+(q-a)*(1-np.cos(np.linspace(0,pi/2,14))),np.linspace(q,r,15)[1:],np.linspace(r,93-rad,9)[1:],np.linspace(93-rad,100-arc,4)[1:],np.linspace(100-arc,b,25)[1:]]
 w=a+(b-a)*np.r_[.77*(1-np.cos(np.linspace(0,pi/2,51))),np.linspace(.77,1,13)[1:]]
 v=v+(w-v)*sm((y-64)/23)
 if y<27:
  v[16:19]=[28,31,34];v[32:35]=[83.5,86,88.5]
 return v
def row(y,d=1):
 a=[]
 for x in xs(y):
  z=surf(x,y,d)
  if d<0:
   for u,v in [(86,22),(86,-22),(31,0)]:
    z+=.58*max(0,1-((x-u)/2.45)**2-((y-v)/2.5)**2)
  if d>0 and x>=100:
   z-=2.7*sm((5-abs(y))/1.5)*(1-sm((x-140)/10))
  a.append((x,y,z))
 return a
Y=np.unique(np.r_[np.arange(-86,87,2),np.arange(-12,13,.5),np.arange(19,25.1,.5),np.arange(-25,-18.9,.5),[-J,J]])
for y,k,r in [(38,-1,4),(51,1,1.5),(63,-1,1.5)]:
 arr=y+k*r*(1-np.cos(np.linspace(0,pi/2,9)))
 Y=np.unique(np.round(np.r_[Y,arr,-arr],6))
F=[]
for y,Y2 in zip(Y,Y[1:]):
 v=abs((y+Y2)/2)
 a,b=row(y),row(Y2)
 F+=strip(row(y,-1),row(Y2,-1))+quad(a[-1],b[-1],row(Y2,-1)[-1],row(y,-1)[-1])
 if v<38 or 51<v<63:
  i,j,z=(13,38,-11.3) if v<38 else (27,35,-7)
  def floor(r):return [(x,h,z) for x,h,_ in r[i:j+1]]
  l,r=floor(a),floor(b)
  F+=strip(a[:i+1],b[:i+1])+strip(a[j:],b[j:])+strip(l,r)+quad(a[i],l[0],r[0],b[i])+quad(a[j],l[-1],r[-1],b[j])
  for h,rr in [(y,a),(Y2,b)]:
   if abs(h) in (38,51,63):F+=tri(rr[i:j+1]+floor(rr)[::-1],[cable] if abs(h)!=63 else [])
 else:F+=strip(a,b)
for side in [-1,1]:
 y=side*J
 F+=tri(row(y)+row(y,-1)[:0:-1],pins)+bore(cable,side*38,side*51)
 for h in pins:F+=bore(h,y,side*(J-PICK_DEPTH),True)
# Two spanwise rails below the existing minimum hardware envelope (z=-10).
# Their sloped shoulders tie into the bay floor without making sharp steps.
center=obj(F)
rails=[]
for x in (45,71):
 section=[(x-2,-11.65),(x+2,-11.65),(x+1.15,-10.65),(x-1.15,-10.65)]
 rails.append(mesh(prism(section,-32,32)))
center=tr.boolean.union([center,*rails],engine='manifold')
add('01_center',center)
# hatch cut-outs for servo leads, camera and motor wiring
xx=np.unique(np.r_[np.linspace(19.35,99.65,33),31,37,77,85,94])
yy=np.unique(np.r_[np.linspace(-37.65,37.65,31),np.linspace(34,37.65,10),np.linspace(-37.65,-34,10),-5,5,14,20])
verts={};B=[];edges=set()
for i,x in enumerate(xx):
 for j,y in enumerate(yy):
  x=xx[i]
  x=x+off(abs(y)-34,3.65)*(1-2*(x-19.35)/80.3) if abs(y)>34 else x
  verts[i,j]=[(x,y,surf(x,y)-d) for d in (0,.86)]
  if i*j==0:continue
  X=(x+xx[i-1])/2;Y=(y+yy[j-1])/2
  if (31<X<37 and 14<Y<20):continue
  loop=[(i-1,j-1),(i,j-1),(i,j),(i-1,j)]
  for level in [0,1]:B+=quad(*[verts[k][level] for k in loop])
  for a,b in zip(loop,loop[1:]+loop[:1]):
   if (b,a) in edges:edges.remove((b,a))
   else:edges.add((a,b))
for a,b in edges:B+=quad(verts[a][0],verts[b][0],verts[b][1],verts[a][1])
add('02_hatch',obj(B),'y')
# motor plate with screw head standoff ring
def cyl(x,r,h):return c.Solid.makeCylinder(r,h,(x,0,0),(1,0,0))
plate=cyl(157,11.4,5.8).cut(cyl(157,9.25,3.4)).cut(cyl(157,3.1,7))
for y in [-4.5,4.5]:
 for z in [-4.5,4.5]:plate=plate.cut(cyl(157,1.15,7).translate((0,y,z)))
add('03_motor',plate,'X')
# Round the profile without moving the mounting footprint.
outline=np.array([(43,-13),(79,-13),(78,-18),(72,-25.5),(55,-26),(47,-21)])
for _ in range(3):
 following=np.roll(outline,-1,axis=0)
 outline=np.stack((.75*outline+.25*following,.25*outline+.75*following),axis=1).reshape(-1,2)
grip=prism(outline,-2.8,2.8)
grip=grip.fillet(.72,[edge for edge in grip.Edges() if abs(edge.Center().y)>2.79])
add('04_grip',grip.fuse(box(42,80,-6,6,-14.2,-12.1)).clean(),'Z')
# panel is split at hinge and closed with two solid end cheeks
U=.77
def line(y,u,d):return (le(y)+(te(y)-le(y))*u,y,sec(y,u,d))
def fixed(y):
 u=U*(1-np.cos(np.linspace(0,pi/2,51)))
 return [line(y,j,1) for j in u]+[line(y,j,-1) for j in u[:0:-1]]
def aft(y,move=False):
 ch=te(y)-le(y)
 return [line(y,u,1) for u in np.linspace(U+(.95 if move else 0)/ch,1,13)]+[line(y,u,-1) for u in np.linspace(1,U+(4 if move else 0)/ch,13)]
# Slender reliefs in the solid core generate paired, bonded wall tracks.
# Each slot remains open at the mating face. The center closes it after bonding.
def web(y,i):
 a=le(y);c=te(y)-a
 uf=[.145,.307,.49,.685][i]
 # Keep web reliefs clear of the root socket walls.
 if y<=136:
  x0=[80,103.44,127.94,139][i]
  x1=[92,103.44,127.94,144][i]
  x=x0+(x1-x0)*(y-J)/(136-J)
 elif y<=204:
  x1=[92,103.44,127.94,144][i]
  x=x1+(le(204)+uf*(te(204)-le(204))-x1)*(y-136)/68
 else:x=a+c*uf
 low=surf(x,y,-1);high=surf(x,y,1)
 gap=min(.63,.28*(high-low))
 return [(x-.18,y,low+gap),(x+.18,y,low+gap),(x+.18,y,high-gap),(x-.18,y,high-gap)]
def panel():
 f=[]
 for ys in [[J,E0-2],[E0-2,T],np.r_[np.arange(T,B0-3,1),np.arange(B0-3,B0+.001,.25)]]:
  for y,Y2 in zip(ys,ys[1:]):
   a,b=fixed(y),fixed(Y2)
   f+=strip(a[:51],b[:51])+strip(a[51:]+a[:1],b[51:]+b[:1])
   if y==E0-2:f+=quad(a[50],a[51],b[51],b[50])
   else:f+=strip(aft(y),aft(Y2))
 for y in [E0-2,T]:f+=tri(aft(y))
 for y in [J,B0]:f+=tri(fixed(y),pins+[[(x,z) for x,_,z in web(y,i)] for i in range(4)] if y==J else [])+tri(aft(y))
 for h in pins:f+=bore(h,J,J+PICK_DEPTH,True)
 for i in range(4):
  ys=np.unique(np.r_[np.arange(J,T,3),136,204,np.arange(T,B0-3)])
  for a,b in zip(ys,ys[1:]):f+=strip(web(a,i),web(b,i),True)
  f+=tri(web(ys[-1],i))
 return obj(f)
P=panel()
E=loft([aft(y,True) for y in [E0,E1]])
def hinge(y):
 a,b=fixed(y)[50],aft(y,True)[0]
 return (np.array(a)+b)/2
print('axis',hinge(E0),hinge(E1))
import json
with open('viewer-geometry.json','w') as f:json.dump({'span':2*B0,'area':wing.S/1e4,'cg':86,'join':J,'hinge':[hinge(E0).tolist(),hinge(E1).tolist()]},f)
# tapered control horn with glue foot
hx,hy,hz=hinge(101)
xx=hx+1.5
def base(x):return surf(x,101)+.12
horn=prism([(xx,base(xx)),(xx+12,base(xx+12)),(xx+12,base(xx+12)+1.4),(xx+4,hz+4),(hx+1.7,hz+11),(hx-1.6,hz+11),(hx-1.6,hz+8)],100,102).cut(c.Solid.makeCylinder(.65,4,(hx,99,hz+9),(0,1,0)))
for n,m in [('panel',P),('elevon',E),('horn',mesh(horn))]:
 add('left_'+n,m,'y')
 add('right_'+n,m.copy().apply_scale([1,-1,1]),'Y')
tr.Scene(A).export('layout.glb')
visual=dict(A)
for side_name,side in [('left',1),('right',-1)]:
 for i,(x,z) in enumerate(pick_stations,1):
  visual[f'{side_name}_dowel_{i}']=tr.creation.cylinder(radius=1,segment=[[x,(J-15)*side,z],[x,(J+15)*side,z]],sections=24)
tr.Scene(visual).export('preview.glb')
