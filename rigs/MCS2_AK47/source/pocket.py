# Work in source-model pixel units, longitudinal, lateral, up. Keep skin UVs at split edges.
shades=[]
for name,clr in [('暗面',(.009,.013,.018)),('内壁',(.025,.035,.046)),('折边',(.071,.090,.112)),('高光',(.16,.19,.22))]:
 m=mat('AK 内侧  /  '+name,clr);m.use_nodes=True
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
def interior(data,bs,w,h):
 # Open the original solid faces without changing the external livery.
 f=data['frame']=cutdata(data['frame'],[
  (-3.072,4.115,-.711,.712,9.40,10.655),
  (-3.072,1.76,-.617,.617,8.755,9.595),
  (-5.57,-3.04,-.295,.295,9.07,10.055),
  (-6.68,4.10,-.287,.287,10.38,10.73)])
 b=data['bolt']=cutdata(data['bolt'],[
  (-3.16,.46,-.60,.60,8.82,9.532),
  (-3.15,-2.756,-.277,.277,9.45,10.035),
  (-3.16,.46,-.60,.60,10.651,11.2)])
 # Preserve the painted rear lip on the outside of the recessed track.
 panel=bs['cover']['cubes'][1]
 if panel['size'][0]>1.4:
  uv=panel['uv']['east']
  def lip(x0,x1,z0,z1):
   vs,fs,uvs=f;ix=len(vs)
   for x,z in [(x1,z1),(x1,z0),(x0,z0),(x0,z1)]:
    vs.append(local((x,.734,z)))
    uvs.append(((uv['uv'][0]+(3.61139-x)/4.5*uv['uv_size'][0])/w,1-(uv['uv'][1]+(10.30984-z)/.75*uv['uv_size'][1])/h))
   fs.append([ix,ix+1,ix+2,ix+3])
  lip(.83,3.612,9.558,10.31)
  lip(.115,.83,10.026,10.31)
  slab(f,.823,3.61,.703,.733,9.577,10.025,1)
  slab(f,.115,3.61,.701,.733,10.025,10.31,2)
 # Flat shaded edges and a dark recess behind the moving part.
 slab(f,-3.067,4.10,-.734,-.699,9.38,10.64,1)
 slab(f,-3.067,1.73,-.733,-.61,8.76,9.40,0)
 slab(f,-3.07,1.74,.602,.735,8.76,9.545,1)
 slab(f,-3.07,1.74,.604,.712,9.546,9.562,2)
 slab(f,-3.07,1.74,.602,.624,9.55,9.57,3)
 slab(f,-3.07,-1.78,-.612,.611,8.79,8.89,0)
 slab(f,1.49,1.75,-.612,.611,8.79,9.468,0)
 slab(f,-3.066,1.73,-.696,-.654,9.18,9.443,2)
 slab(f,-3.066,1.73,-.696,-.653,9.446,9.485,3)
 slab(f,-3.066,1.73,-.699,-.654,9.487,9.524,0)
 slab(f,-3.069,4.08,-.702,.695,10.657,10.677,0)
 slab(f,4.07,4.107,-.702,.70,9.59,10.65,0)
 for y0,y1 in [(-.68,-.302),(.302,.68)]:
  slab(f,-3.079,-3.071,y0,y1,8.91,10.37,1)
  slab(f,-3.071,-3.041,y0,y1,9.265,9.52,2)
 # Cutout beneath the moving assembly leaves the loaded and extracted rounds separate.
 slab(b,-2.754,.421,-.582,.578,9.515,9.566,1)
 slab(b,-2.753,-2.738,-.281,.281,9.524,10.038,0)
 slab(b,-3.078,-2.754,-.28,.28,10.03,10.053,2)
 for y0,y1 in [(-.30,-.275),(.275,.30)]:
  slab(b,-3.078,-2.752,y0,y1,9.544,10.034,2)
 # Leave a small separation at the outer edges of the slot.
 for v in b[0]:
  xyz=model(v)
  if xyz.z>10.646:xyz.z=10.646+(xyz.z-10.646)*.012
  if xyz.z<9.594 and xyz.y>.59:xyz.z+=.024
  if xyz.y<-.65:xyz.y=max(xyz.y,-.68)
  if xyz.x< -3.070 and xyz.x>-3.08:xyz.x=-3.062
  v[:]=local(xyz)
