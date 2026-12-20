import os
os.makedirs("fit",exist_ok=True)
# execute only the shape definitions
s=open('source/build.py').read()
exec(s[:s.index('Y=np.unique')]+s[s.index('U=.77'):s.index('P=panel()')])
end = J+18
split = E0-2
f=[]
for y,Y2 in [(J,split),(split,end)]:
 a,b=fixed(y),fixed(Y2)
 f+=strip(a[:51],b[:51])+strip(a[51:]+a[:1],b[51:]+b[:1])
 if y==J:f+=quad(a[50],a[51],b[51],b[50])
 else:f+=strip(aft(y),aft(Y2))
for y in [J,end]:
 f+=tri(fixed(y),pins+[[(x,z) for x,_,z in web(y,i)] for i in range(4)])
for y in [split,end]:f+=tri(aft(y))
for h in pins:f+=bore(h,J,end)
for i in range(4):
 for y in range(J,end,3):f+=strip(web(y,i),web(y+3,i),True)
m=obj(f)
m.apply_transform(tr.geometry.align_vectors([0,1,0],[0,0,1]))
m.apply_translation(-m.bounds[0]+np.r_[90-m.extents[:2]/2,0])
m.export('fit/left_root_fit.stl')
