# Work in source-model pixel units, longitudinal, lateral, up. Keep skin UVs at split edges.
shades=[]
for name,clr in [('暗面',(.009,.013,.018)),('内壁',(.025,.035,.046)),('折边',(.071,.090,.112)),('高光',(.16,.19,.22))]:
 m=mat('AWM 内侧  /  '+name,clr);m.use_nodes=True
 b=m.node_tree.nodes.get('Principled BSDF')
 b.inputs['Base Color'].default_value=(*clr,1)
 b.inputs['Roughness'].default_value=.59
 b.inputs['Specular IOR Level'].default_value=.18
 b.inputs['Emission Color'].default_value=(*clr,1)
 b.inputs['Emission Strength'].default_value=.24
 shades.append(m)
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
for k in ('bullet_in_barrel','bullet_in_barrel_case'):
 for p in groups[k][0]:p.x+=.028*unit
for k in ('bullet_in_mag','bullet_in_mag_case'):
 for p in groups[k][0]:p.z-=.181*unit
for k in ('magazine1','magazine4'):
 for p in groups[k][0]:
  q=model(p)
  if q.z>6.94:q.z=min(q.z,7.111)
  p.xyz=local(q)
 data=groups[k]=cutdata(groups[k],[(-.12,4.63,-.372,.372,6.37,7.4)])
 slab(data,.005,4.59,-.374,.374,6.35,6.373,1)
 for y in (-.384,.372):slab(data,.005,4.59,y,y+.012,6.371,7.006,1)
frame=groups['frame']=cutdata(groups['frame'],[
 (-4.661,-.041,-.376,.376,7.333,8.12),
 (-.135,6.89,-.564,.564,7.143,8.275),
 (-.06,4.632,-.642,.642,2.39,7.146),
 (6.851,13.55,-.829,.829,7.103,8.519),
 (6.429,9.251,-.561,.561,7.122,8.224)])
slab(frame,-4.61,-.17,-.38,.38,7.32,7.331,0)
for y in (-.653,.641):slab(frame,-.02,4.62,y,y+.012,4.12,7.1,1)
slab(frame,6.86,8.154,-.804,.326,6.804,7.097,1)

# Recess the inner edges at the handle and keep the painted side faces.
frame=groups['frame']=cutdata(frame,[(5.608,6.203,.329,1.04,6.435,8.532),(6.199,9.73,.36,1.029,6.637,7.994)])
def ledge(a,b,z1,z2):
 slab(frame,a,b,.312,.999,6.36,z1,5)
 for p in frame[0][-4:]:
  q=model(p)
  if q.y>.8:q.z=z2
  p.xyz=local(q)
ledge(5.606,9.729,7.184,6.669)
slab(frame,5.612,6.83,-.33,.326,6.812,7.114,0)
slab(frame,6.85,8.1,-.783,.33,7.086,7.102,1)
# Replace the game's screen-space mask with a recessed faceted glass disc.
from math import sin,cos,pi
def disk(data,x,y,z,rad,shade,rev=False):
 v,f,u=data;j=len(v)
 v.extend(local((x,y+rad*cos((i+.5)*pi/8),z+rad*sin((i+.5)*pi/8))) for i in range(16))
 f.append(list(range(j,j+16))[::-1 if rev else 1]);u.extend([(-100-shade,0)]*16)
glass=mat('斥候  /  镜片',(.006,.013,.022));glass.use_nodes=True
gn=glass.node_tree.nodes.get('Principled BSDF')
gn.inputs['Base Color'].default_value=(.003,.008,.014,1)
gn.inputs['Metallic'].default_value=.68
gn.inputs['Roughness'].default_value=.235
shades.append(glass)
disk(groups['optic'],8.18,0,10.69471,.972,4,True)
disk(groups['optic'],-7.49,0,10.69471,1.32,4)

stock=mat('AWM  /  枪托内缘',(.148,.155,.068))
stock.use_nodes=True
sb=stock.node_tree.nodes.get('Principled BSDF')
sb.inputs['Base Color'].default_value=(.148,.155,.068,1)
sb.inputs['Roughness'].default_value=.68
sb.inputs['Specular IOR Level'].default_value=.04
shades.append(stock)
