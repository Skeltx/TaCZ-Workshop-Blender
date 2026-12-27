import bpy as B, math,json,sys
from mathutils import Vector as V, Euler, Matrix as M
from math import radians as rad,sin,cos,pi
from pathlib import Path
src=Path(__file__).resolve().parent
out=src.parent
D=B.data
C=B.context
S=C.scene
B.ops.object.select_all(action='SELECT')
B.ops.object.delete()
for col in list(D.collections): D.collections.remove(col)
def coll(name):
 c=D.collections.new(name);S.collection.children.link(c);return c
main=coll('01   /   精密国际 AWM')
body=coll('02   /   模型 · AWM')
ui=coll('03   /   控制板 · 仅视图')
studio=coll('04   /   预览灯光与相机')
ui.hide_render=True
widgets=D.collections.new('控件形状 · 保持隐藏')
main.children.link(widgets)
widgets.hide_render=True;widgets.hide_viewport=True;widgets.hide_select=True
asset=coll('AWM')
for child in (main,body,ui):
 asset.children.link(child)
 S.collection.children.unlink(child)
def obj(name,data,col):
 o=D.objects.new(name,data)
 if col:col.objects.link(o)
 return o
def mesh(name,v,f,e=()):
 m=D.meshes.new(name);m.from_pydata(v,e,f);m.update();return m
def mat(name,rgb):
 m=D.materials.new(name);m.diffuse_color=(*rgb,1);return m
def surface(name,filename):
 material=mat(name,(.08,.08,.08))
 material.use_nodes=True
 nt=material.node_tree
 bs=nt.nodes.get('Principled BSDF')
 bs.inputs['Roughness'].default_value=.63
 bs.inputs['Specular IOR Level'].default_value=.085
 bs.inputs['Emission Strength'].default_value=.23
 for i,suffix in enumerate(['','_n','_s']):
  im=D.images.load(str(src/(filename+suffix+'.png')))
  if i:im.colorspace_settings.name='Non-Color'
  im.pack()
  tx=nt.nodes.new('ShaderNodeTexImage');tx.image=im;tx.interpolation='Closest';tx.location=(-780,380-i*330)
  tx.label=['原色  ·  NEAREST','法线原图  ·  平面','高光原图  ·  LabPBR'][i]
  if not i:
   base=tx;nt.links.new(tx.outputs[1],bs.inputs['Alpha'])
   for k in ['Base Color','Emission Color']:nt.links.new(tx.outputs[0],bs.inputs[k])
  # 原版像素风，附图保留在节点中备用
 nt.nodes.active=base
 for n in nt.nodes:n.select=n==base
 return material,bs
material,bs=surface('TaCZ   /   AWM  ·  256','ai_awp')
optic_mat,obs=surface('TaCZ   /   斥候  4–10×','scope_scout')
optic=json.loads((src/'scope_scout_geo.json').read_bytes())['minecraft:geometry'][0]
geo=json.loads((src/'ai_awp_geo.json').read_bytes())['minecraft:geometry'][0]
bones={b['name']:b for b in geo['bones']}
unit=.044
def xyz(p):
 x,y,z=p;return V((z,-x,y))
offset=V((-4,0,6.45))
flip=V((-1,-1,1))
def point(p):return (xyz(p)-offset)*unit*flip
def rot(o):
 if 'rotation' not in o:return M.Identity(4)
 x,y,z=map(rad,o['rotation'])
 t=M.Translation(point(o['pivot']))
 return t@Euler((-z,x,-y),'YZX').to_matrix().to_4x4()@t.inverted()
# indices are bits in Bedrock X, Y, Z. Corners top left, bottom left, bottom right, top right
faces={'west':[3,1,5,7],'east':[6,4,0,2],'north':[2,0,1,3],'south':[7,5,4,6],
       'up':[2,6,7,3],'down':[6,2,3,7]}
# top seen from above with north at top: screen right is east (X-)
faces['up']=[3,7,6,2];faces['down']=[5,1,0,4]
groups={}
def model(p):return p*flip/unit+offset
def local(q):return (V(q)-offset)*unit*flip
def bounds(v):return '  '.join('%.3f..%.3f'%(min(t),max(t)) for t in zip(*[model(p) for p in v]))
def part(n):
 if n in ['R','L','mag_release','bolt_rotate','bolt_fix']:return n
 if n in ('ai_awp_default','bone','muzzle_default'):return 'frame'
 if n=='sight':return 'iron'
 if n=='mag_standard':return 'magazine1'
 if n=='mag':return 'magazine4'
 if n=='86x5':return 'shell'
 if n=='86x3':return 'nose'
 if n=='86x2':return 'maground'
 return part(bones[n]['parent']) if 'parent' in bones[n] else None
for gg in [geo,optic]:
 trans={};sc=gg is optic
 width=gg['description']['texture_width'];height=gg['description']['texture_height']
 for b in gg['bones']:
  n=b['name']
  par=b.get('parent')
  if sc and par and trans[par] is None:trans[n]=None;continue
  t=trans[n]=trans.get(par,M.Identity(4))@rot(b)
  if sc:
   if n in ('divisions','oculars','views','ammo_count_text') or (par and trans[par] is None):
    trans[n]=None;continue
   t=M.Translation(xyz(bones['scope_pos']['pivot'])*flip*unit)@t
  key='optic' if sc else part(n)
  if not key or not b.get('cubes'):continue
  for ci,c in enumerate(b['cubes']):
   kind='trigger' if n=='stock2' and 79<=ci<=81 else key
   if sc:
    if n=='scope' and ci in (40,41,42,43,44,45):kind='cap_front'
    if n=='bone6' or (n=='bone5' and ci in (1,2)):kind='cap_rear'
   if kind=='maground':kind='magnose' if 15<=ci<=24 else 'magshell'
   vs,fs,uvs=groups.setdefault(kind,([],[],[]))
   if n=='bone' and not sc and ci==0:mount_start=(len(vs),len(fs),len(uvs))
   T=t@rot(c);idx={}
   for side,uv in c['uv'].items():
    if 0 in uv['uv_size']:continue
    ids=faces[side];face=[]
    for j in ids:
     if j not in idx:
      idx[j]=len(vs)
      p=[a+((s+c.get('inflate',0)) if j&(1<<k) else -c.get('inflate',0)) for k,(a,s) in enumerate(zip(c['origin'],c['size']))]
      if n=='bone6':p[2]+=(1 if j&4 else -1)*(.0025*ci)
      if n in ['stock2','ai_awp_default','mag_standard','mag','ball','bolt_fix','group3','group2'] and c.get('rotation',[0])[0]:
       p[0]+=(1 if j&1 else -1)*(.0014+(ci*7%17)*.00024)
      vs.append(T@point(p))
     face.append(idx[j])
    u,v=uv['uv'];w,h=uv['uv_size']
    coords=[(u,v),(u,v+h),(u+w,v+h),(u+w,v)]
    if side in ('up','down'):coords=coords[2:]+coords[:2]
    fs.append(face);uvs.extend([(x/width,1-y/height) for x,y in coords])
  if n=='bone' and not sc:
   start,fi,ui0=mount_start
   mount=([list(v) for v in vs[start:]],[[j-start for j in face] for face in fs[fi:]],uvs[ui0:])
   (src/'mount.json').write_text(json.dumps(mount),encoding='utf8')
for k,data in groups.items():print(k,bounds(data[0]))
def merge(*chunks):
 v=[];f=[];u=[]
 for vs,fs,uvs in chunks:
  j=len(v);f.extend([[i+j for i in face] for face in fs]);v.extend(p.copy() for p in vs);u.extend(uvs)
 return v,f,u
def center(v):return V([(min(c)+max(c))/2 for c in zip(*v)])
def reposition(data,q):
 delta=local(q)-center(data[0])
 for p in data[0]:p+=delta
def ring_quad(mesh,verts,px):
 v,f,u=mesh;i=len(v)
 v.extend(local(p) for p in verts);f.append(list(range(i,i+len(verts))));u.extend([((px+.5)/256,1-92.5/256)]*len(verts))
def hollow(data):
 vs,fs,uvs=merge(data)
 candidates=[j for j,f in enumerate(fs) if all(abs(model(vs[i]).x-min(model(p).x for p in vs))<.0003 for i in f)]
 if not candidates:return vs,fs,uvs
 j=candidates[0];prev=fs.pop(j);del uvs[4*j:4*j+4]
 rim=[model(vs[k]) for k in prev];middle=sum(rim,V())/len(rim)
 for ratio,depth,color in [(.79,0,12),(.78,.085,5),(.76,.6,5)]:
  nxt=[middle+(p-middle)*ratio+V((depth,0,0)) for p in rim]
  for j in range(len(rim)):ring_quad((vs,fs,uvs),[rim[j-1],rim[j],nxt[j],nxt[j-1]],color)
  rim=nxt
 ring_quad((vs,fs,uvs),rim,5)
 return vs,fs,uvs
shell,nose,ms,mn=[groups.pop(n) for n in ('shell','nose','magshell','magnose')]
groups['projectile']=merge(nose)
reposition(groups['projectile'],(-38.04,0,7.69))
projectile=center(groups['projectile'][0])
for k,x,y in [('bullet_in_barrel',shell,nose),('bullet_in_mag',ms,mn)]:
 groups[k]=merge(x,y);groups[k+'_case']=hollow(x)
from runpy import run_path
detail=run_path(str(src/'inside.py'),init_globals=globals()) if (src/'inside.py').is_file() else {'shades':[]}
parts={}
for k,(vs,fs,uvs) in groups.items():
 print('object',k,len(vs),bounds(vs))
 m=mesh(k,vs,fs);uv=m.uv_layers.new(name='TaCZ')
 assert len(uv.data)==len(uvs)
 for q,val in zip(uv.data,uvs):q.uv=val
 m.materials.append(optic_mat if k in ('optic','cap_front','cap_rear') else material)
 if any(v[0]<=-100 for v in uvs):
  for sh in detail['shades']:m.materials.append(sh)
  for face in m.polygons:
   u=uvs[face.loop_start][0]
   if u<=-100:
    face.material_index=int(-u-99)
    for l in face.loop_indices:uv.data[l].uv=(.5,.5)
 parts[k]=obj(k,m,body)

S.view_settings.view_transform='Standard'
S.render.engine='CYCLES';S.cycles.samples=5;S.cycles.use_denoising=True
S.render.resolution_x=1200;S.render.resolution_y=960;S.render.resolution_percentage=100
S.world=D.worlds.new('Studio | Ash')
S.world.use_nodes=True
bg=S.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.29,.335,.40,1)
def aim(o,target):o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler()
def lamp(name,p,w,s,color):
 l=D.lights.new(name,'AREA');l.energy=w;l.shape='DISK';l.size=s;l.color=color
 o=obj(name,l,studio);o.location=p;aim(o,(-.2,0,0));o.hide_set(True)
lamp('柔光',(-.9,-1.4,2.1),70,1.6,(1,.96,.89))
lamp('轮廓',(1,.85,1.7),100,1.1,(.82,.90,1))
lamp('补光',(.9,-1,.35),17,1,(1,.97,.92))
cam=obj('正交预览',D.cameras.new('AWM'),studio);cam.data.type='ORTHO';cam.data.ortho_scale=1.21
cam.location=(-.22,-3,-.035);aim(cam,(-.22,0,-.035));S.camera=cam;cam.hide_set(True)
def render(path):
 S.render.filepath=str(path);B.ops.render.render(write_still=True)

# Mechanical rig. Local Y points along Blender Y, leaving channels aligned to the front view.
A=D.armatures.new('AWM    |   控制骨架')
rig=obj('精密国际 AWM   |   RIG',A,main)
rig.show_in_front=True
C.view_layer.objects.active=rig;rig.select_set(True)
B.ops.object.mode_set(mode='EDIT')
root='总控';board='面板';free='弹匣 · 自由'
sliders=['抬栓','后拉','弹匣','弹匣扣','完整拉栓','扳机','弹匣款式']
rounds=[('膛内弹','bullet_in_barrel','round_path'),('匣内弹','bullet_in_mag',free)]
switches=[n+' · 显示' for n,*_ in rounds]
modes=['膛内弹 · 形态','匣内弹 · 形态','独立弹头 · 显示']
spare_slider='备用弹匣'
slider_order=['抬栓','后拉','完整拉栓','整套往返','扳机','弹匣扣','弹匣','备用弹匣','弹匣款式','瞄准镜','前镜盖','后镜盖','两脚架']
spare='备用弹匣 · 自由'
mag_switches=['主弹匣 · 显示','备用弹匣 · 显示']
mag_keys=['magazine1','magazine4']
spare_parts=mag_keys+['bullet_in_mag','bullet_in_mag_case']
ammo=A.collections.new('子弹 · 独立位置与旋转')
ctl=A.collections.new('01   总控 / 弹匣自由')
panel=A.collections.new('02   面板滑块')
internal=A.collections.new('03   内部机构')
eb=A.edit_bones
def bone(n,head,parent=None,col=internal,deform=False):
 b=eb.new(n);b.head=head;b.tail=V(head)+V((0,.05,0))
 if parent:b.parent=eb[parent]
 b.use_deform=deform;col.assign(b)
bx=1.56;top=.884;tw=.252;tx=bx+.168
rows=[top-.142-i*.064-(.017 if i>=4 else 0)-(.017 if i>=9 else 0) for i in range(len(slider_order))]
binary=('弹匣款式','瞄准镜')
bone(root,(0,0,0),None,ctl,True)
bone(board,(bx+.425,0,top-.052),root,panel)
for n,z in zip(slider_order,rows):bone(n,(tx+.034 if n in binary else tx,-.012,z),board,panel)
for n,pt in [('bolt_fix',bones['bolt_rotate']['pivot']),('trigger',[0,5.04,7.28]),('mag_release',bones['mag_release']['pivot']),('optic',bones['scope_pos']['pivot']),('iron',bones['scope_pos']['pivot']),('R',bones['R']['pivot']),('L',bones['L']['pivot'])]:
 bone(n,point(pt),root,internal,True)
# Hinge lines lie diagonally on the Scout rings. Offsets are local to the scope mount.
caps=[('前镜盖','cap_front',(12.075,-1.119,2.994),210),('后镜盖','cap_rear',(-4.134,-.842,2.717),-210)]
capnames=[c[0] for c in caps]
for ctrl,k,hinge,angle in caps:
 bone(k,point(bones['scope_pos']['pivot'])+V(hinge)*unit,'optic',internal,True)
bone('bolt_rotate',point(bones['bolt_rotate']['pivot']),'bolt_fix',internal,True)
bone('round_path',point(bones['bullet_in_bolt']['pivot']),'bolt_fix')
mp=point(bones['magzine']['pivot'])
fp=point([0,2.7,2.26])
bone('mag_path',mp,root)
bone(free,fp,'mag_path',ctl)
for n in mag_keys:bone(n,mp,free,internal,True)
lower=top-.128
status_z=[lower-0.903,lower-1.059]
mode_z=[lower-0.974,lower-1.13,lower-1.221]
toggleX=tx+.034
travel=.184
for i,(n,k,parent) in enumerate(rounds):
 vs=groups[k][0]
 ctr=V(tuple((min(v[j] for v in vs)+max(v[j] for v in vs))/2 for j in range(3)))
 bone(n,ctr,parent,ammo)
 bone(k,ctr,n,internal,True)
 bone(k+'_case',ctr,n,internal,True)
 bone(switches[i],(toggleX,-.012,status_z[i]),board,panel)
for i,n in enumerate(modes):bone(n,(toggleX,-.012,mode_z[i]),board,panel)
mag_z=[lower-1.309,lower-1.383]
for n,z in zip(mag_switches,mag_z):bone(n,(toggleX,-.012,z),board,panel)
bone('spare_mag_path',mp,root)
bone(spare,fp,'spare_mag_path',ctl)
for k in spare_parts:
 if k=='bullet_in_mag':bone('备用匣内弹',eb[k].head.copy(),spare,ammo)
 bone('spare_'+k,eb[k].head.copy(),'备用匣内弹' if k.startswith('bullet') else spare,internal,True)
bone('独立弹头',projectile,root,ammo)
bone('projectile',projectile,'独立弹头',internal,True)
B.ops.object.mode_set(mode='POSE')
P=rig.pose.bones
internal.is_visible=False
for p in P:p.rotation_mode='XYZ'

P[spare].location=(.775,0,-.278)
P[spare].lock_scale=(True,)*3
P[spare]['匣内有弹']=True
P[spare]['切换为弹壳']=False
P[spare]['弹匣款式']=-1
P[spare].id_properties_ui('弹匣款式').update(min=-1,max=1,default=-1,description='-1 跟随主弹匣，0 标准，1 加长')
channels=sliders+switches+modes+mag_switches+[spare_slider,'整套往返','瞄准镜','两脚架']+capnames
def drive(n,channel,i,expr,*refs):
 dr=P[n].driver_add(channel,i).driver;dr.type='SCRIPTED'
 for var,ref in zip('abcdefgh',refs):
  v=dr.variables.new();v.name=var
  if isinstance(ref,int):
   v.type='TRANSFORMS';t=v.targets[0];t.id=rig;t.bone_target=channels[ref];t.transform_type='LOC_X';t.transform_space='LOCAL_SPACE'
  else:
   v.type='SINGLE_PROP';t=v.targets[0];t.id=rig;owner,key=ref if isinstance(ref,tuple) else (root,ref)
   t.data_path=P[owner].path_from_id()+'["'+key+'"]'
 dr.expression=expr.replace('L',str(tw))
for n in channels:
 p=P[n];p.lock_rotation=(True,)*3;p.lock_rotation_w=True;p.lock_scale=(True,)*3;p.lock_location=(False,True,True)
 lim=p.constraints.new('LIMIT_LOCATION');lim.name='滑轨  |  左端复位';lim.owner_space='LOCAL';lim.use_transform_limit=True
 for a in 'xyz':
  setattr(lim,'use_min_'+a,True);setattr(lim,'use_max_'+a,True)
 lim.max_x=tw
 if n in modes:
  lim.max_x=travel;lim.name='左 整弹   /   右 弹壳' if n!=modes[2] else '左 隐藏   /   右 显示'
 if n in mag_switches:
  lim.max_x=travel;lim.name='左 显示  /  右 隐藏' if n==mag_switches[0] else '左 隐藏  /  右 显示'
 if n=='弹匣款式':lim.max_x=travel;lim.name='左 标准 / 右 加长'
 if n=='瞄准镜':lim.max_x=travel;lim.name='左 斥候 / 右 机瞄'
 if n in switches:
  lim.min_x=0;lim.max_x=travel
  lim.name='左 有   /   右 无'
# Controls use the source bolt channels. One half of the linked opening for each independent gesture.
anim=json.loads((src/'ai_awp.animation.json').read_bytes())['animations']['bolt']['bones']
turn=rad(max(v[2] for v in anim['bolt_rotate']['rotation'].values()))
pull=unit*max(v[2] for v in anim['bolt_group']['position'].values())
drive('bolt_rotate','rotation_euler',0,f'-{turn}*min(1,max(a/L,2*b/L,min(6*c/L,36*(1-c/L))))',0,4,15)
drive('bolt_fix','location',0,f'-{pull}*max(a/L,2*b/L-1,max(0,min(1,(36*c/L-7)/7,(29-36*c/L)/2)))',1,4,15)
drive('mag_release','rotation_euler',1,f'-{rad(14)}*a/L',3)
for path,ctrl in [('mag_path','弹匣'),('spare_mag_path',spare_slider)]:
 drive(path,'location',2,'-.335*a/L',channels.index(ctrl))
drive('trigger','rotation_euler',1,f'{rad(13)}*a/L',5)
for ctrl,k,hinge,angle in caps:
 P[k].rotation_mode='AXIS_ANGLE'
 P[k].rotation_axis_angle=(0,0,2**-.5,2**-.5)
 drive(k,'rotation_axis_angle',0,f'{rad(angle)}*a/L',channels.index(ctrl))
 P[ctrl].constraints[0].name='左端打开   /   右端合上'
for j,n in enumerate(['optic','iron']):
 for i in range(3):drive(n,'scale',i,f'1 if (a>.092001)=={j} else 0',16)
for n,side in [('R',1),('L',-1)]:
 P[n].rotation_mode='YZX'
 for i,v in enumerate((-22.5*side,90,-25*side)):drive(n,'rotation_euler',i,f'{rad(v)}*a/L',17)
for j,n in enumerate(mag_keys):
 for i in range(3):
  drive(n,'scale',i,f'1 if (a>.092001)=={j} and b<=.092001 else 0',6,12)
  drive('spare_'+n,'scale',i,f'1 if a>.092001 and (b if b>=0 else (c>.092001))=={j} else 0',13,(spare,'弹匣款式'),6)
P['备用匣内弹'].lock_scale=(True,)*3
for axis,dist in [(2,-.065)]:
 drive(free,'custom_shape_translation',axis,f'{dist} if a>.092001 else 0',6)
 drive(spare,'custom_shape_translation',axis,f'{dist} if (a if a>=0 else (b>.092001)) else 0',(spare,'弹匣款式'),6)
for i in range(3):
 drive('备用匣内弹','custom_shape_scale_xyz',i,'1 if a>.092001 else 0',13)
 drive(spare,'custom_shape_scale_xyz',i,'1 if a>.092001 else 0',13)
 for n in [free,'匣内弹']:drive(n,'custom_shape_scale_xyz',i,'1 if a<=.092001 else 0',12)
 for k,condition in [('bullet_in_mag','not c'),('bullet_in_mag_case','c')]:
  drive('spare_'+k,'scale',i,'1 if a>.092001 and b and '+condition+' else 0',13,(spare,'匣内有弹'),(spare,'切换为弹壳'))
for j,(n,k,parent) in enumerate(rounds):
 P[n].lock_scale=(True,)*3
 for i in range(3):
  test=' and c <= .092001' if j else ''
  refs=[7+j,9+j]+([12] if j else [])
  drive(k,'scale',i,'1 if a <= .092001 and b <= .092001'+test+' else 0',*refs)
  drive(k+'_case','scale',i,'1 if a <= .092001 and b > .092001'+test+' else 0',*refs)
for i in range(3):
 drive('projectile','scale',i,'1 if a > .092001 else 0',11)
 drive('独立弹头','custom_shape_scale_xyz',i,'1 if a > .092001 else 0',11)
for k,o in parts.items():
 o.hide_render=False
 g=o.vertex_groups.new(name=root if k=='frame' else k)
 g.add(list(range(len(o.data.vertices))),1,'REPLACE')
 md=o.modifiers.new('刚性绑定','ARMATURE');md.object=rig
 o.parent=rig
 o.name={'bullet_in_barrel_case':'膛内弹壳','bullet_in_mag_case':'匣内弹壳','projectile':'独立弹头','frame':'枪身','bolt_fix':'枪栓 · 平移','bolt_rotate':'栓柄 · 旋转','trigger':'扳机','mag_release':'弹匣扣','bullet_in_barrel':'膛内弹','bullet_in_mag':'匣内弹','magazine1':'弹匣  0 · 标准','magazine4':'弹匣  1 · 加长','cap_front':'斥候 · 前镜盖','cap_rear':'斥候 · 后镜盖','optic':'斥候 4–10× 光学瞄具','iron':'机械瞄具','L':'两脚架 · 左','R':'两脚架 · 右'}[k]
for k in spare_parts:
 source=parts[k]
 m=source.data.copy();m.name='spare_'+k
 o=obj('备用 · '+source.name,m,body);o.parent=rig
 assert len(o.vertex_groups)==1
 o.vertex_groups[0].name='spare_'+k
 o.modifiers.new('刚性绑定','ARMATURE').object=rig
gold=(1,.685,.26);mint=(.22,.88,.85);pale=(.83,.88,.93)
def shape(n,paths,col,width=2.5):
 vs=[];es=[]
 for path in paths:
  start=len(vs);vs.extend([(x,0,z) for x,z in path])
  es.extend([(j-1,j) for j in range(start+1,len(vs))])
 ob=obj('WGT_AWM_'+n,mesh('WGT_'+n,vs,[],es),widgets)
 p=P[n];p.custom_shape=ob;p.use_custom_shape_bone_size=False;p.custom_shape_wire_width=width
 p.bone.show_wire=True
 c=p.bone.color;c.palette='CUSTOM';c.custom.normal=col;c.custom.select=(.48,.91,1);c.custom.active=(1,.95,.72)
def box(x,z,w,h):
 return [(x-w,z-h),(x+w,z-h),(x+w,z+h),(x-w,z+h),(x-w,z-h)]
leaf=(.65,1,.42)
for i,n in enumerate(slider_order):
 if n in binary:
  shape(n,[box(0,0,.066,.027),[(-.014,-.031),(.014,-.031)]],gold,2.5)
  continue
 if n in capnames:
  shape(n,[box(0,0,.022,.022),[(-.012,-.025),(.012,-.025)]],mint,2.7)
  continue
 shape(n,[box(0,0,.022,.022)]+[[(x,-.012),(x,.012)] for x in (-.008,0,.008)],leaf if n==spare_slider else (mint if n=='完整拉栓' or n in capnames else gold),2.7)
shape(board,[[(x,-.014),(x,.014)] for x in (-.016,-.005,.006,.017)],pale)
def ring(x,z,r):return [(x+cos(i*pi/24)*r,z+sin(i*pi/24)*r) for i in range(49)]
shape(root,[ring(-.633,-.361,.05),ring(-.633,-.361,.016)]+[[(-.633+u*t,-.361+v*t) for t in (.036,.066)] for u,v in [(0,1),(0,-1),(-1,0),(1,0)]],mint)
shape(free,[[(-.058,-.104),(-.058,-.133),(-.018,-.133)],[(.058,-.104),(.058,-.133),(.018,-.133)],[(0,-.095),(0,-.145)],[(-.016,-.127),(0,-.145),(.016,-.127)]],mint)
for j,(n,k,parent) in enumerate(rounds):
 color=[(.42,.80,1),(1,.53,.75)][j]
 dia=[(0,.035),(.044,0),(0,-.035),(-.044,0),(0,.035)]
 shape(n,[dia,ring(0,0,.011)],color,2.2)
 shape(switches[j],[box(0,0,.066,.027),[(-.014,-.031),(.014,-.031)]],color,2.5)
shape('备用匣内弹',[dia,ring(0,0,.011)],leaf,2.2)
copper=(1,.68,.36)
for j,n in enumerate(modes):
 shape(n,[box(0,0,.066,.027),[(-.014,-.031),(.014,-.031)]],[(.42,.80,1),(1,.53,.75),copper][j],2.4)
shape('独立弹头',[[(-.053,0),(-.025,.032),(.044,.032),(.044,-.032),(-.025,-.032),(-.053,0)],ring(0,0,.010)],copper,2.2)
shape(spare,[[(-.063,-.096),(-.063,-.132),(-.026,-.132)],[(.063,-.096),(.063,-.132),(.026,-.132)],[(0,-.15),(0,-.094)],[(-.018,-.115),(0,-.094),(.018,-.115)]],leaf,2.7)
for n,color in zip(mag_switches,[mint,leaf]):
 shape(n,[box(0,0,.066,.027),[(-.014,-.031),(.014,-.031)]],color,2.5)
# Non-rendering faceplate, rigidly attached to the panel handle
B.ops.object.mode_set(mode='OBJECT')
C.view_layer.update()
colors=[(.012,.018,.026),(.088,.115,.145),(.67,.755,.8),(.98,.58,.18),(.11,.73,.68),(.033,.044,.058),(.26,.35,.41),(.21,.64,1),(1,.36,.58),(.48,.90,.22)]
mats=[]
for i,c in enumerate(colors):
 m=mat('Panel  /  %02d'%i,c);m.use_nodes=True
 node=m.node_tree.nodes.new('ShaderNodeEmission');node.inputs[0].default_value=(*c,1)
 m.node_tree.links.new(node.outputs[0],m.node_tree.nodes.get('Material Output').inputs[0]);mats.append(m)
vv=[];ff=[];mm=[]
def rect(x,z,w,h,mat,y=0):
 j=len(vv)
 vv.extend([(x,y,z),(x+w,y,z),(x+w,y,z+h),(x,y,z+h)])
 ff.append((j,j+1,j+2,j+3));mm.append(mat)
font=D.fonts.load('C:/Windows/Fonts/msyhbd.ttc')
def label(s,x,z,size,color=2):
 cu=D.curves.new('type','FONT');cu.font=font;cu.body=s;cu.size=size;cu.align_y='CENTER';cu.resolution_u=5
 ob=obj('type',cu,ui);C.view_layer.update()
 tm=ob.to_mesh();j=len(vv)
 vv.extend([(x+v.co.x,-.006,z+v.co.y) for v in tm.vertices])
 for f in tm.polygons:ff.append(tuple(j+k for k in f.vertices));mm.append(color)
 ob.to_mesh_clear();D.objects.remove(ob,do_unlink=True);D.curves.remove(cu)
rect(bx,top-1.767,.478,1.767,0,.008)
rect(bx,top-.006,.478,.006,3,.004)
rect(bx+.03,top-.106,.418,.002,1)
label('AWM',bx+.026,top-.051,.059,3)
label('精密国际',bx+.196,top-.049,.039)
for i,(n,z) in enumerate(zip(slider_order,rows)):
 if n in ('扳机','瞄准镜'):rect(bx+.03,z+.040,.418,.002,1)
 label(n,bx+.023,z,.029 if len(n)>3 else .035,9 if n==spare_slider else (4 if n=='完整拉栓' or n in capnames else 2))
 if n in binary:
  for j,word in enumerate(['标准','加长'] if n=='弹匣款式' else ['斥候','机瞄']):
   x=toggleX+j*travel
   rect(x-.066,z-.027,.132,.054,5,.003)
   label(word,x-.032,z,.032,2)
  continue
 rect(tx-.029,z-.026,tw+.058,.052,5,.003)
 if n in capnames:
  label('开',tx-.015,z,.03,2);label('合',tx+tw-.015,z,.03,2)
  rect(tx+.027,z-.0015,tw-.054,.003,1)
  for i in range(2,9):
   h=.023 if i==5 else .011
   rect(tx+tw*i/10-.001,z-h/2,.002,h,6 if i==5 else 1,-.002)
  continue
 rect(tx,z-.0015,tw,.003,1)
 for j in range(11):
  h=.023 if j%5==0 else .011
  rect(tx+tw*j/10-.001,z-h/2,.002,h,6 if j%5==0 else 1,-.002)
rect(bx+.03,lower-0.854,.418,.002,1)
for j,(n,k,parent) in enumerate(rounds):
 z=status_z[j]
 label(n,bx+.028,z,.035,7+j)
 for m,word in enumerate(['有','无']):
  x=toggleX+travel*m
  rect(x-.066,z-.027,.132,.054,5,.003)
  label(word,x-.016*len(word),z,.032,2)
for j,z in enumerate(mode_z):
 label(['膛内形态','匣内形态','独立弹头'][j],bx+.028,z,.029,[7,8,3][j])
 for m,word in enumerate(['整弹','弹壳'] if j<2 else ['隐藏','显示']):
  x=toggleX+travel*m
  rect(x-.066,z-.027,.132,.054,5,.003)
  label(word,x-.032,z,.032,2)
for j,z in enumerate(mag_z):
 label(['主弹匣','备用弹匣'][j],bx+.028,z,.03,[4,9][j])
 for m,word in enumerate(['显示','隐藏'] if not j else ['隐藏','显示']):
  x=toggleX+travel*m
  rect(x-.066,z-.027,.132,.054,5,.003)
  label(word,x-.032,z,.032,2)
for depth in (.807,.967,1.057,1.22):rect(bx+.03,lower-depth-.209,.418,.002,1)
label('换弹小技巧',bx+.026,lower-1.458,.035,3)
label('G 拖动    Alt G 复位',bx+.225,lower-1.458,.025,2)
label('移开主弹匣，选中绿色箭头',bx+.026,lower-1.506,.031,2)
label('按 Alt G、Alt R 对齐匣口',bx+.026,lower-1.553,.031,2)
label('备用滑块左推入位，右拉拔出',bx+.026,lower-1.6,.031,9)
plate=mesh('标尺',vv,ff)
for m in mats:plate.materials.append(m)
for p,i in zip(plate.polygons,mm):p.material_index=i
face=obj('控制板  |  滑轨',plate,ui)
face.hide_select=True;face.hide_render=True
face.parent=rig;face.parent_type='BONE';face.parent_bone=board
face.matrix_parent_inverse=(rig.matrix_world@P[board].matrix@M.Translation((0,P[board].length,0))).inverted()
D.fonts.remove(font)

for o in studio.objects:
 if o.type=='LIGHT':
  o.location*=2.15;o.data.energy*=1.75;o.data.size*=1.8;aim(o,(0,0,.08))
for node in (bs,obs):
 node.inputs['Specular IOR Level'].default_value=.052
 node.inputs['Emission Strength'].default_value=.21
cam.location=(-2.12,-6,1.36);aim(cam,(.086,0,.031));cam.data.ortho_scale=2.83
S.cycles.samples=12;S.render.resolution_x=1920;S.render.resolution_y=760
S.render.filepath='//renders/AWM_'
S.render.fps=60
S.frame_set(1)
C.view_layer.update()
B.ops.object.mode_set(mode='POSE')
B.ops.pose.select_all(action='DESELECT')
A.bones.active=A.bones['前镜盖'];P['前镜盖'].select=True
for ar in C.screen.areas:
 if ar.type=='VIEW_3D':
  sp=ar.spaces.active;r=sp.region_3d
  r.view_rotation=Euler((pi/2,0,0)).to_quaternion()
  r.view_perspective='ORTHO';r.view_location=(.316,0,0);r.view_distance=2.76
  sp.clip_start=.002;sp.clip_end=100
  sh=sp.shading;sh.type='SOLID';sh.color_type='TEXTURE';sh.light='FLAT';sh.show_object_outline=False
  sh.background_type='VIEWPORT';sh.background_color=(.115,.134,.16)
  ov=sp.overlay;ov.show_relationship_lines=False;ov.show_floor=False;ov.show_ortho_grid=False;ov.show_axis_x=False;ov.show_axis_y=False;ov.show_axis_z=False;ov.show_cursor=False
  ov.show_extras=False;ov.show_outline_selected=False
  sp.show_region_ui=False

guide=(src/'guide.txt').read_text(encoding='utf-8-sig')
D.texts.new('精密国际 AWM · 使用说明').write(guide)
(out/'使用说明.txt').write_text(guide,encoding='utf-8-sig')
C.preferences.filepaths.save_version=0
B.ops.wm.save_as_mainfile(filepath=str(out/'AWM.blend'),compress=True)
if 'preview' in sys.argv:render(out/'AWM.png')
