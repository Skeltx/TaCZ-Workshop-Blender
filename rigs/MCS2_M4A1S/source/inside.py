# Work in source-model pixel units, longitudinal, lateral, up. Keep skin UVs at split edges.
shades=[]
for name,clr in [('暗面',(.009,.013,.018)),('内壁',(.025,.035,.046)),('折边',(.071,.090,.112)),('高光',(.16,.19,.22))]:
 m=mat('M4A1-S 内侧  /  '+name,clr);m.use_nodes=True
 b=m.node_tree.nodes.get('Principled BSDF')
 b.inputs['Base Color'].default_value=(*clr,1)
 b.inputs['Roughness'].default_value=.59
 b.inputs['Specular IOR Level'].default_value=.18
 b.inputs['Emission Color'].default_value=(*clr,1)
 b.inputs['Emission Strength'].default_value=.24
 shades.append(m)
def model(p):return p/unit+V((5,0,7))
def local(p):return (V(p)-V((5,0,7)))*unit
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

def interior(data):
 # Clear only enclosed surfaces along the animated travel.
 for p in data['bolt'][0]:
  q=model(p);q.y*=.86;q.z=9.595+(q.z-9.56)*.88;p.xyz=local(q)
 for p in data['magazine'][0]:
  q=model(p)
  if q.z>8.65:q.z=min(8.963,q.z)
  p.xyz=local(q)
 m=data['magazine']=cutdata(data['magazine'],[(2.48,5.56,-.225,.225,8.649,9.5)])
 slab(m,2.78,5.293,-.228,.228,8.625,8.65,1)
 f=data['frame']=cutdata(data['frame'],[(-1.61,2.46,-.254,.254,9.342,9.826),(1.227,10.248,-.538,.538,9.036,10.149),(2.51,5.48,-.235,.235,6.3,9.21)])
 slab(f,2.45,6.08,-.553,-.54,9.245,10.017,0)
