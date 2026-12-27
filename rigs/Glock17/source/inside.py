# Work in source-model pixel units, longitudinal, lateral, up. Keep skin UVs at split edges.
shades=[]
for name,clr in [('暗面',(.009,.013,.018)),('内壁',(.025,.035,.046)),('折边',(.071,.090,.112)),('高光',(.16,.19,.22))]:
 m=mat('G17 内侧  /  '+name,clr);m.use_nodes=True
 b=m.node_tree.nodes.get('Principled BSDF')
 b.inputs['Base Color'].default_value=(*clr,1)
 b.inputs['Roughness'].default_value=.59
 b.inputs['Specular IOR Level'].default_value=.18
 b.inputs['Emission Color'].default_value=(*clr,1)
 b.inputs['Emission Strength'].default_value=.24
 shades.append(m)
def model(p):return p/unit+V((1.7,0,3.12))
def local(p):return (V(p)-V((1.7,0,3.12)))*unit
def separate(poly,axis,bound,sign):
 good=[];bad=[]
 prev=poly[-1];a=sign*(prev[axis]-bound)
 for cur in poly:
  b=sign*(cur[axis]-bound)
  if (b<0)!=(a<0):
   t=a/(a-b);cut=tuple(q+(r-q)*t for q,r in zip(prev,cur))
   good.append(cut);bad.append(cut)
  (good if b>=0 else bad).append(cur)
  prev=cur;a=b
 return good,bad
def trim(poly,limits):
 for axis in range(3):
  if max(v[axis] for v in poly)<=limits[axis*2] or min(v[axis] for v in poly)>=limits[axis*2+1]:
   yield poly;return
 for i,x in enumerate(limits):
  poly,other=separate(poly,i//2,x,1 if i%2==0 else -1)
  if len(other)>2:yield other
  if len(poly)<3:return
def cutdata(src,boxes):
 vs,fs,uvs=src;v=[];f=[];u=[];index={};j=0
 for face in fs:
  ps=[tuple(model(vs[k]))+tuple(uvs[j+i]) for i,k in enumerate(face)];j+=len(face)
  parts=[ps]
  for limits in boxes:parts=[piece for poly in parts for piece in trim(poly,limits)]
  for poly in parts:
   verts=[];co=[]
   for x,y,z,a,b in poly:
    key=(round(x,6),round(y,6),round(z,6))
    if key not in index:index[key]=len(v);v.append(local((x,y,z)))
    if index[key] not in verts:verts.append(index[key]);co.append((a,b))
   if len(verts)<3:continue
   if sum((v[k]-v[verts[0]]).cross(v[l]-v[verts[0]]).length for k,l in zip(verts[1:],verts[2:]))<1e-11:continue
   f.append(verts);u.extend(co)
 return v,f,u
def slab(data,x0,x1,y0,y1,z0,z1,color):
 vs,fs,uvs=data;i=len(vs)
 vs.extend(local((x,y,z)) for z in (z0,z1) for y in (y0,y1) for x in (x0,x1))
 for q in [(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]:
  fs.append([i+j for j in q]);uvs.extend([(-100-color,0)]*4)
# Make room in the visible port for both independent animation props.
bar=groups['barrel']
for i,p in enumerate(bar[0]):
 q=model(p)
 if i<40:
  q.y*=.89
  q.z=5.00+(q.z-4.75)*.684
  if q.x>.37:q.x=.36 if q.x>.5 else .34
  elif q.x<-.9:q.x+=.012
 else:
  q.x=min(q.x,-1.105)
  q.y*=.925
  q.z=5.34+(q.z-5.34)*.918
 p.xyz=local(q)
bar=groups['barrel']=cutdata(bar,[(-1.095,.7,-.238,.238,5.049,5.658)])
for y in [-.244,.236]:slab(bar,-1.093,.365,y,y+.008,5.054,5.657,1)
slab(bar,-1.093,.365,-.236,.236,5.043,5.055,0)
slab(bar,-1.093,.365,-.236,.236,5.656,5.663,0)
for p in groups['slide'][0]:
 q=model(p)
 if -4.82<q.x<-4.41 and 5.64<q.z<5.68:q.z=5.702
 if abs(q.z-4.750)<.0002:q.z=4.755
 p.xyz=local(q)
s=groups['slide']=cutdata(groups['slide'],[(-5.06,-2.28,-.166,.166,4.428,4.764),(-3.01,-1.08,-.634,-.628,4.1,4.76),(-5.15,-4.81,-.332,.332,4.991,5.694),(.367,.483,-.236,.236,5.03,5.599),(.368,3.507,-.519,.519,4.73,5.092)])
slab(s,.478,.491,-.236,.236,5.093,5.594,1)
slab(s,.486,3.501,-.516,.516,5.091,5.100,0)
for k in ('magazine1','magazine4'):
 for p in groups[k][0]:
  q=model(p)
  if q.z>4.91-0.29 and q.x>.795:q.y=min(.417,max(-.417,q.y))
  p.xyz=local(q)
 m=groups[k]=cutdata(groups[k],[(.52,2.20,-.249,.249,4.475,5.2)])
 slab(m,.782,2.175,-.252,.252,4.462,4.479,1)
 for y in (-.262,.248):slab(m,.8,2.172,y,y+.014,4.475,4.675,1)
def shear(data,sign):
 for p in data[0]:p.x+=sign*(p.z-.158)*.41421356237
for p in groups['frame'][0]:
 q=model(p)
 if q.x>1.84 and 4.7499<q.z<4.88 and .465<abs(q.y)<.47:
  q.y*=.978
  p.xyz=local(q)
f=groups['frame']=cutdata(groups['frame'],[(-5.1,-1.10,-.381,.381,4.275,4.752)])
shear(f,1)
f=groups['frame']=cutdata(f,[(.382,2.273,-.512,.512,-.6,5.27)])
for y in (-.516,.511):slab(f,.382,2.273,y,y+.005,.05,4.746,0)
shear(f,-1)
slab(f,-4.93,-1.112,-.38,.38,4.243,4.273,1)
for y in (-.389,.38):slab(f,-4.929,-1.116,y,y+.009,4.272,4.747,1)

# Preserve the stock dark octagonal front ornament.
v,g,uv=groups.pop('front_detail')
n=len(f[0]);f[0].extend(v);f[1].extend([[i+n for i in face] for face in g]);f[2].extend(uv)
groups['bolt_release']=cutdata(groups['bolt_release'],[(.8,1.9,-.64,.64,4,5)])
groups['mag_release']=cutdata(groups['mag_release'],[(.6,2,-.649,.521,2.3,3.6)])
# Thin chamfers inset in the front opening.
for a in (-1,1):
 for b in (-1,1):
  zz=4.991 if b<0 else 5.694
  dy=.138 if b<0 else .083
  yz=[(.332*a,zz),(.332*a,zz-b*dy),((.332-dy)*a,zz)]
  j=len(s[0])
  s[0].extend(local((x,y,z)) for x in [-5.026,-4.904] for y,z in yz)
  for face in [(0,1,2),(3,5,4),(1,4,5,2)]:
   s[1].append([j+i for i in (face if a*b>0 else face[::-1])]);s[2].extend([(-101,0)]*len(face))
