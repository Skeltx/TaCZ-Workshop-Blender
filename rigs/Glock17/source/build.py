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
main=coll('01   /   格洛克 17')
body=coll('02   /   模型 · Glock 17')
ui=coll('03   /   控制板 · 仅视图')
studio=coll('04   /   预览灯光与相机')
ui.hide_render=True
widgets=D.collections.new('控件形状 · 保持隐藏')
main.children.link(widgets)
widgets.hide_render=True;widgets.hide_viewport=True;widgets.hide_select=True
asset=coll('Glock17')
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
material=mat('TaCZ  |  G17    •    1024 px',(.08,.08,.08))
material.use_nodes=True
nt=material.node_tree
bs=nt.nodes.get('Principled BSDF')
bs.inputs['Roughness'].default_value=.63
bs.inputs['Specular IOR Level'].default_value=.085
bs.inputs['Emission Strength'].default_value=.23
for i,suffix in enumerate(['','_n','_s']):
 im=D.images.load(str(src/('glock_17'+suffix+'.png')))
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
geo=json.loads((src/'glock_17_geo.json').read_bytes())['minecraft:geometry'][0]
bones={b['name']:b for b in geo['bones']}
unit=.1
def xyz(p):
 x,y,z=p;return V((z,-x,y))
offset=V((1.7,-.00725,3.12))
def point(p):return (xyz(p)-offset)*unit
def rot(o):
 if 'rotation' not in o:return M.Identity(4)
 x,y,z=map(rad,o['rotation'])
 t=M.Translation(point(o['pivot']))
 return t@Euler((z,-x,-y),'YZX').to_matrix().to_4x4()@t.inverted()
# indices are bits in Bedrock X, Y, Z. Corners top left, bottom left, bottom right, top right
faces={'west':[3,1,5,7],'east':[6,4,0,2],'north':[2,0,1,3],'south':[7,5,4,6],
       'up':[2,6,7,3],'down':[6,2,3,7]}
# top seen from above with north at top: screen right is east (X-)
faces['up']=[3,7,6,2];faces['down']=[5,1,0,4]
trans={}
groups={}
def part(n):
 if n in ['righthand_pos','lefthand_pos','bullet','extd_mag3','extd_mag4']:return None
 if n in ['slide','trigger','bullet_in_barrel','bullet_in_mag']:return n
 if n in ['barrel','barrel2']:return 'barrel'
 if n=='octagon2':return 'front_detail'
 if n=='group3':return 'bolt_release'
 if n=='mag':return 'magazine1'
 if n=='extd_mag':return 'magazine4'
 if n=='lower':return 'frame'
 return part(bones[n]['parent']) if 'parent' in bones[n] else None
for n,b in bones.items():
 t=trans[n]=trans.get(b.get('parent'),M.Identity(4))@rot(b)
 key=part(n)
 if not key or not b.get('cubes'):continue
 for ci,c in enumerate(b['cubes']):
  kind='mag_release' if n=='deco' and ci>0 else key
  vs,fs,uvs=groups.setdefault(kind,([],[],[]))
  T=t@rot(c);idx={}
  for side,uv in c['uv'].items():
   if 0 in uv['uv_size']:continue
   ids=faces[side];face=[]
   for j in ids:
    if j not in idx:
     idx[j]=len(vs)
     p=[a+((s+c.get('inflate',0)) if j&(1<<k) else -c.get('inflate',0)) for k,(a,s) in enumerate(zip(c['origin'],c['size']))]
     if n in ('grip_lower','trigger','slide_base','mag','extd_mag') and c.get('rotation',[0])[0]!=0:
      p[0]+=(1 if j&1 else -1)*(.0017+(ci*7%17)*.00032)
     vs.append(T@point(p))
    face.append(idx[j])
   u,v=uv['uv'];w,h=uv['uv_size']
   coords=[(u,v),(u,v+h),(u+w,v+h),(u+w,v)]
   if side in ('up','down'):coords=coords[2:]+coords[:2]
   fs.append(face);uvs.extend([(x/1024,1-y/1024) for x,y in coords])
# Alternate meshes use the source atlas, retaining the two source orientations.
for key in ('bullet_in_barrel','bullet_in_mag'):
 vs,fs,uvs=groups[key]
 vv=[p.copy() for p in vs[:24]]
 ff=[];uu=[]
 upper=list(bones[key]['cubes'][0]['uv']).index('up')
 for j in range(18):
  if j!=upper:
   ff.append(fs[j]);uu.extend(uvs[4*j:4*j+4])
 rim=fs[upper];center=sum((vs[j] for j in rim),V())/4
 def quad(f,pixel):
  ff.append(f)
  u,v=pixel
  uu.extend([((u+a)/1024,1-(v+b)/1024) for a,b in [(.04,.04),(.04,.20),(.20,.20),(.20,.04)]])
 prev=rim
 width=(vs[rim[0]]-vs[rim[1]]).length
 for scale,depth,px in [(.83,0,(309,137)),(.76,.06,(153,285)),(.76,1.75,(309,146))]:
  ids=list(range(len(vv),len(vv)+4))
  vv.extend(center+(vs[j]-center)*scale+V((depth*width,0,0)) for j in rim)
  for i in range(4):quad([prev[i-1],prev[i],ids[i],ids[i-1]],px)
  prev=ids
 quad(prev,(309,146))
 groups[key+'_case']=(vv,ff,uu)
# Keep the copper nose and complete its back with a stepped base.
vs,fs,uvs=groups['bullet_in_barrel']
vv=[p.copy() for p in vs[24:]]
ff=[[j-24 for j in f] for f in fs[18:]];uu=list(uvs[72:])
back=6+list(bones['bullet_in_barrel']['cubes'][4]['uv']).index('down')
prev=base_ring=ff.pop(back);del uu[4*back:4*back+4]
center=sum((vv[j] for j in prev),V())/4
for scale,depth,px in [(1,.021,(353,217)),(.88,.021,(309,146)),(.88,.025,(353,217)),(.98,.025,(353,113)),(.98,.030,(353,217)),(.86,.033,(353,113))]:
 ids=list(range(len(vv),len(vv)+4))
 vv.extend(center+(vv[j]-center)*scale+V((depth,0,0)) for j in base_ring)
 for i in range(4):quad([prev[i-1],prev[i],ids[i],ids[i-1]],px)
 prev=ids
quad(prev,(309,146))
projectile=V((-.765,0,.222))
delta=projectile-V(tuple((min(v[i] for v in vv)+max(v[i] for v in vv))*.5 for i in range(3)))
groups['projectile']=([v+delta for v in vv],ff,uu)
from runpy import run_path
detail=run_path(str(src/'inside.py'),init_globals={'D':D,'V':V,'unit':unit,'mat':mat,'groups':groups,'offset':offset})
parts={}
for k,(vs,fs,uvs) in groups.items():
 print(k,len(vs),len(fs),[round(min(p[i] for p in vs)*10+offset[i],3) for i in range(3)],[round(max(p[i] for p in vs)*10+offset[i],3) for i in range(3)])
 m=mesh(k,vs,fs)
 uv=m.uv_layers.new(name='TaCZ')
 for q,val in zip(uv.data,uvs):q.uv=val
 m.materials.append(material)
 if k in ('barrel','slide','frame','magazine1','magazine4'):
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
cam=obj('正交预览',D.cameras.new('G17'),studio);cam.data.type='ORTHO';cam.data.ortho_scale=1.21
cam.location=(-.22,-3,-.035);aim(cam,(-.22,0,-.035));S.camera=cam;cam.hide_set(True)
def render(path):
 S.render.filepath=str(path);B.ops.render.render(write_still=True)

# Mechanical rig. Local Y points along Blender Y, leaving channels aligned to the front view.
A=D.armatures.new('G17    |   控制骨架')
rig=obj('格洛克 17   |   RIG',A,main)
rig.show_in_front=True
C.view_layer.objects.active=rig;rig.select_set(True)
B.ops.object.mode_set(mode='EDIT')
root='总控';board='面板';free='弹匣 · 自由'
sliders=['滑套','空挂杆','弹匣','弹匣扣','空挂联动','扳机','弹匣款式']
rounds=[('膛内弹','bullet_in_barrel','round_path'),('匣内弹','bullet_in_mag',free)]
switches=[n+' · 显示' for n,*_ in rounds]
modes=['膛内弹 · 形态','匣内弹 · 形态','独立弹头 · 显示']
spare_slider='备用弹匣'
slider_order=sliders[:3]+[spare_slider]+sliders[3:]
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
bx=.44;top=.575;tw=.252;tx=bx+.168
rows=[top-.142-i*.064-(.017 if i>=5 else 0) for i in range(8)]
bone(root,(0,0,0),None,ctl,True)
bone(board,(bx+.425,0,top-.052),root,panel)
for n,z in zip(slider_order,rows):bone(n,(tx+.034 if n=='弹匣款式' else tx,-.012,z),board,panel)
for n,pt in [('slide',bones['slide']['pivot']),('barrel',bones['barrel2']['pivot']),('bolt_release',bones['group3']['pivot']),('trigger',[.00725,3.97,.11]),('mag_release',[.00725,2.88,1.13])]:
 bone(n,point(pt),root,internal,True)
bone('round_path',point(bones['slide']['pivot']),'slide')
bone('mag_path',point(bones['mag_and_bullet']['pivot']),root)
bone(free,(.154,0,-.298),'mag_path',ctl)
for n in ['magazine1','magazine4']:
 bone(n,point(bones['magazine']['pivot']),free,internal,True)
status_z=[top-.694,top-.85]
mode_z=[top-.765,top-.921,top-1.012]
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
mag_z=[top-1.10,top-1.174]
for n,z in zip(mag_switches,mag_z):bone(n,(toggleX,-.012,z),board,panel)
bone('spare_mag_path',point(bones['mag_and_bullet']['pivot']),root)
bone(spare,(.154,0,-.298),'spare_mag_path',ctl)
for k in spare_parts:
 if k=='bullet_in_mag':bone('备用匣内弹',eb[k].head.copy(),spare,ammo)
 bone('spare_'+k,eb[k].head.copy(),'备用匣内弹' if k.startswith('bullet') else spare,internal,True)
bone('独立弹头',projectile,root,ammo)
bone('projectile',projectile,'独立弹头',internal,True)
B.ops.object.mode_set(mode='POSE')
P=rig.pose.bones
internal.is_visible=False
for p in P:p.rotation_mode='XYZ'

P[spare].location=(-.662,0,-.157)
P[spare].lock_scale=(True,)*3
P[spare]['匣内有弹']=True
P[spare]['切换为弹壳']=False
P[spare]['弹匣款式']=-1
P[spare].id_properties_ui('弹匣款式').update(min=-1,max=1,default=-1,description='-1 跟随主弹匣，0 标准，1 加长')
channels=sliders+switches+modes+mag_switches+[spare_slider]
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
 if n in switches:
  lim.min_x=0;lim.max_x=travel
  lim.name='左 有   /   右 无'
drive('round_path','location',2,'-.009*max(a,b)/L',0,4)
drive('slide','location',0,'0.1628*max(a,b)/L',0,4)
drive('barrel','location',0,'.0325*max(a,b)/L',0,4)
drive('barrel','rotation_euler',1,f'{rad(2.5)}*max(a,b)/L',0,4)
drive('bolt_release','rotation_euler',1,f'{-rad(9)}*max(a,b)/L',1,4)
drive('bolt_release','location',2,'.005*max(a,b)/L',1,4)
drive('mag_release','location',1,'.013*a/L',3)
for path,ctrl in [('mag_path','弹匣'),('spare_mag_path',spare_slider)]:
 drive(path,'location',0,f'{.655*sin(rad(22.5))}*a/L',channels.index(ctrl))
 drive(path,'location',2,f'{-.655*cos(rad(22.5))}*a/L',channels.index(ctrl))
drive('trigger','rotation_euler',1,f'{-rad(15)}*a/L',5)
for j,n in enumerate(mag_keys):
 for i in range(3):
  drive(n,'scale',i,f'1 if (a>.092001)=={j} and b<=.092001 else 0',6,12)
  drive('spare_'+n,'scale',i,f'1 if a>.092001 and (b if b>=0 else (c>.092001))=={j} else 0',13,(spare,'弹匣款式'),6)
P['备用匣内弹'].lock_scale=(True,)*3
for axis,dist in [(0,.162),(2,-.434)]:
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
 o.name={'bullet_in_barrel_case':'膛内弹壳','bullet_in_mag_case':'匣内弹壳','projectile':'独立弹头','frame':'枪身','slide':'滑套','barrel':'枪管','trigger':'扳机','bolt_release':'空挂杆','mag_release':'弹匣卡笋','bullet_in_barrel':'膛内弹','bullet_in_mag':'匣内弹','magazine1':'弹匣  0 · 标准','magazine4':'弹匣  1 · 加长'}[k]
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
 ob=obj('WGT_G17_'+n,mesh('WGT_'+n,vs,[],es),widgets)
 p=P[n];p.custom_shape=ob;p.use_custom_shape_bone_size=False;p.custom_shape_wire_width=width
 p.bone.show_wire=True
 c=p.bone.color;c.palette='CUSTOM';c.custom.normal=col;c.custom.select=(.48,.91,1);c.custom.active=(1,.95,.72)
def box(x,z,w,h):
 return [(x-w,z-h),(x+w,z-h),(x+w,z+h),(x-w,z+h),(x-w,z-h)]
leaf=(.65,1,.42)
for i,n in enumerate(slider_order):
 if n=='弹匣款式':
  shape(n,[box(0,0,.066,.027),[(-.014,-.031),(.014,-.031)]],gold,2.5)
  continue
 shape(n,[box(0,0,.022,.022)]+[[(x,-.012),(x,.012)] for x in (-.008,0,.008)],leaf if n==spare_slider else (mint if n=='空挂联动' else gold),2.7)
shape(board,[[(x,-.014),(x,.014)] for x in (-.016,-.005,.006,.017)],pale)
def ring(x,z,r):return [(x+cos(i*pi/24)*r,z+sin(i*pi/24)*r) for i in range(49)]
shape(root,[ring(-.257,-.15,.05),ring(-.257,-.15,.016)]+[[(-.257+u*t,-.15+v*t) for t in (.036,.066)] for u,v in [(0,1),(0,-1),(-1,0),(1,0)]],mint)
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
rect(bx,top-1.43,.478,1.43,0,.008)
rect(bx,top-.006,.478,.006,3,.004)
rect(bx+.03,top-.106,.418,.002,1)
label('G17',bx+.026,top-.051,.066,3)
label('格洛克 17',bx+.184,top-.049,.039)
for i,(n,z) in enumerate(zip(slider_order,rows)):
 if n=='空挂联动':rect(bx+.03,z+.040,.418,.002,1)
 label(n,bx+.023,z,.029 if len(n)>3 else .035,9 if n==spare_slider else (4 if n=='空挂联动' else 2))
 if n=='弹匣款式':
  for j,word in enumerate(['标准','加长']):
   x=toggleX+j*travel
   rect(x-.066,z-.027,.132,.054,5,.003)
   label(word,x-.032,z,.032,2)
  continue
 rect(tx-.029,z-.026,tw+.058,.052,5,.003)
 rect(tx,z-.0015,tw,.003,1)
 for j in range(11):
  h=.023 if j%5==0 else .011
  rect(tx+tw*j/10-.001,z-h/2,.002,h,6 if j%5==0 else 1,-.002)
rect(bx+.03,top-.645,.418,.002,1)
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
for depth in (.807,.967,1.057,1.22):rect(bx+.03,top-depth,.418,.002,1)
label('换弹小技巧',bx+.026,top-1.249,.035,3)
label('G 拖动    Alt G 复位',bx+.225,top-1.249,.025,2)
label('移开主弹匣，选中绿色箭头',bx+.026,top-1.297,.031,2)
label('按 Alt G、Alt R 对齐握把',bx+.026,top-1.344,.031,2)
label('备用滑块左推入位，右拉拔出',bx+.026,top-1.391,.031,9)
plate=mesh('标尺',vv,ff)
for m in mats:plate.materials.append(m)
for p,i in zip(plate.polygons,mm):p.material_index=i
face=obj('控制板  |  滑轨',plate,ui)
face.hide_select=True;face.hide_render=True
face.parent=rig;face.parent_type='BONE';face.parent_bone=board
face.matrix_parent_inverse=(rig.matrix_world@P[board].matrix@M.Translation((0,P[board].length,0))).inverted()
D.fonts.remove(font)

for o in studio.objects:
 if o.type=='LIGHT':o.data.energy*=.32
bs.inputs['Specular IOR Level'].default_value=.012
bs.inputs['Emission Strength'].default_value=.19
cam.location=(-1.52,-3,.76);aim(cam,(-.20,0,-.038));cam.data.ortho_scale=1.14
S.cycles.samples=16;S.render.resolution_x=1440;S.render.resolution_y=1080
S.render.filepath='//renders/G17_'
S.render.fps=60
S.frame_set(1)
C.view_layer.update()
B.ops.object.mode_set(mode='POSE')
B.ops.pose.select_all(action='DESELECT')
A.bones.active=A.bones['滑套'];P['滑套'].select=True
for ar in C.screen.areas:
 if ar.type=='VIEW_3D':
  sp=ar.spaces.active;r=sp.region_3d
  r.view_rotation=Euler((pi/2,0,0)).to_quaternion()
  r.view_perspective='ORTHO';r.view_location=(.054,0,-.136);r.view_distance=1.99
  sp.clip_start=.002;sp.clip_end=100
  sh=sp.shading;sh.type='SOLID';sh.color_type='TEXTURE';sh.light='FLAT';sh.show_object_outline=False
  sh.background_type='VIEWPORT';sh.background_color=(.115,.134,.16)
  ov=sp.overlay;ov.show_relationship_lines=False;ov.show_floor=False;ov.show_ortho_grid=False;ov.show_axis_x=False;ov.show_axis_y=False;ov.show_axis_z=False;ov.show_cursor=False
  ov.show_extras=False;ov.show_outline_selected=False
  sp.show_region_ui=False

guide=(src/'guide.txt').read_text(encoding='utf-8-sig')
D.texts.new('格洛克 17 · 使用说明').write(guide)
(out/'使用说明.txt').write_text(guide,encoding='utf-8-sig')
C.preferences.filepaths.save_version=0
B.ops.wm.save_as_mainfile(filepath=str(out/'Glock17.blend'),compress=True)
if 'preview' in sys.argv:render(out/'Glock17.png')
