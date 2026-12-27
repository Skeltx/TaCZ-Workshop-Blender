# Work in source-model pixel units, longitudinal, lateral, up. Keep skin UVs at split edges.
shades=[]
for name,clr in [('暗面',(.009,.013,.018)),('内壁',(.025,.035,.046)),('折边',(.071,.090,.112)),('高光',(.16,.19,.22))]:
 m=mat('HK416 内侧  /  '+name,clr);m.use_nodes=True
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

for p in base['bolt'][0]:
 q=model(p);q.y*=.86;q.z=9.597+(q.z-9.56)*.77;q.x=max(-1.009,q.x);p.xyz=local(q)
f=base['frame']=cutdata(base['frame'],[(-3.83,-.97,-.228,.228,9.318,9.77),(-1.02,9.36,-.539,.539,9.115,10.105),(.415,3.28,-.228,.228,6.3,9.19)])
slab(f,-1.01,4.57,-.553,-.54,9.21,10.096,0)
for k in list(base):
 if k.startswith('mag_'):
  for p in base[k][0]:p.z=min(p.z,.1055)
  base[k]=cutdata(base[k],[(.41,3.28,-.223,.223,8.697,9.26)])
import math
def pane(data,x,outline,num):
 v,f,u=data;j=len(v)
 v.extend(local((x,y,11.30332+z)) for y,z in outline)
 f.append(tuple(range(j,len(v))));u.extend([(-100-num,0)]*len(outline))
dot=mat('Coyote | 红点',(1,.005,.002));dot.use_nodes=True
nt=dot.node_tree;e=nt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(1,.003,.001,1);e.inputs[1].default_value=4
nt.links.new(e.outputs[0],nt.nodes.get('Material Output').inputs[0])
shades.append(dot)
pane(red,1.19,[(.053*math.cos(i*math.pi/12),1.68+.053*math.sin(i*math.pi/12)) for i in range(24)],4)
glass=mat('Coyote | 镀膜',(.075,.21,.28));glass.use_nodes=True
nt=glass.node_tree
t=nt.nodes.new('ShaderNodeBsdfTransparent');t.inputs[0].default_value=(.89,.975,1,1)
m=nt.nodes.new('ShaderNodeMixShader');m.inputs[0].default_value=.09
b=nt.nodes.get('Principled BSDF');b.inputs[0].default_value=(.039,.14,.22,1);b.inputs['Roughness'].default_value=.19
nt.links.new(t.outputs[0],m.inputs[1]);nt.links.new(b.outputs[0],m.inputs[2]);nt.links.new(m.outputs[0],nt.nodes.get('Material Output').inputs[0])
lens=([],[],[])
pane(lens,1.155,[(-.63,1.14),(.63,1.14),(.837,1.47),(.837,1.86),(.63,2.19),(-.63,2.19),(-.837,1.86),(-.837,1.47)],-100)
