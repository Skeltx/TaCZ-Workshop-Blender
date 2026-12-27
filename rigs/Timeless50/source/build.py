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
main=coll('01   /   永恒 .50 Z')
body=coll('02   /   模型 · Timeless 50')
ui=coll('03   /   控制板 · 仅视图')
studio=coll('04   /   预览灯光与相机')
ui.hide_render=True
widgets=D.collections.new('控件形状 · 保持隐藏')
main.children.link(widgets)
widgets.hide_render=True;widgets.hide_viewport=True;widgets.hide_select=True
asset=coll('Timeless_50Z')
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
material=mat('TaCZ  |  .50 Z    •    512 px',(.08,.08,.08))
material.use_nodes=True
nt=material.node_tree
bs=nt.nodes.get('Principled BSDF')
bs.inputs['Roughness'].default_value=.63
bs.inputs['Specular IOR Level'].default_value=.085
bs.inputs['Emission Strength'].default_value=.23
for i,suffix in enumerate(['','_n','_s']):
 im=D.images.load(str(src/('timeless50'+suffix+'.png')))
 if i:im.colorspace_settings.name='Non-Color'
 im.pack()
 tx=nt.nodes.new('ShaderNodeTexImage');tx.image=im;tx.interpolation='Closest';tx.location=(-780,380-i*330)
 tx.label=['原色  ·  NEAREST','法线原图  ·  平面','高光原图  ·  LabPBR'][i]
 if not i:
  base=tx
  for k in ['Base Color','Emission Color']:nt.links.new(tx.outputs[0],bs.inputs[k])
 # 原版像素风，附图保留在节点中备用
nt.nodes.active=base
for n in nt.nodes:n.select=n==base
geo=json.loads((src/'timeless50_geo.json').read_bytes())['minecraft:geometry'][0]
bones={b['name']:b for b in geo['bones']}
unit=.1
def xyz(p):
 x,y,z=p;return V((z,-x,y))
offset=V((2.8,0,6.5))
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
 if n in ['mount','righthand_pos','lefthand_pos','bullet']:return None
 if n in ['slide','barrel','hammer','bolt_release','trigger','safety','mag_release','bullet_in_barrel','bullet_in_mag','magazine1','magazine2','magazine3','magazine4']:return n
 if n=='gun':return 'frame'
 return part(bones[n]['parent']) if 'parent' in bones[n] else None
for n,b in bones.items():
 t=trans[n]=trans.get(b.get('parent'),M.Identity(4))@rot(b)
 key=part(n)
 if not key or not b.get('cubes'):continue
 vs,fs,uvs=groups.setdefault(key,([],[],[]))
 for c in b['cubes']:
  T=t@rot(c);idx={}
  for side,uv in c['uv'].items():
   ids=faces[side];face=[]
   for j in ids:
    if j not in idx:
     idx[j]=len(vs)
     p=[a+((s+c.get('inflate',0)) if j&(1<<k) else -c.get('inflate',0)) for k,(a,s) in enumerate(zip(c['origin'],c['size']))]
     vs.append(T@point(p))
    face.append(idx[j])
   u,v=uv['uv'];w,h=uv['uv_size']
   coords=[(u,v),(u,v+h),(u+w,v+h),(u+w,v)]
   if side in ('up','down'):coords=coords[2:]+coords[:2]
   fs.append(face);uvs.extend([(x/128,1-y/128) for x,y in coords])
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
  uu.extend([((u+a)/128,1-(v+b)/128) for a,b in [(.04,.04),(.04,.20),(.20,.20),(.20,.04)]])
 prev=rim
 width=(vs[rim[0]]-vs[rim[1]]).length
 for scale,depth,px in [(.83,0,(87,15)),(.76,.06,(72,6)),(.76,1.75,(87,17.25))]:
  ids=list(range(len(vv),len(vv)+4))
  vv.extend(center+(vs[j]-center)*scale+V((depth*width,0,0)) for j in rim)
  for i in range(4):quad([prev[i-1],prev[i],ids[i],ids[i-1]],px)
  prev=ids
 quad(prev,(87,17.25))
 groups[key+'_case']=(vv,ff,uu)
# Keep the copper nose and complete its back with a stepped base.
vs,fs,uvs=groups['bullet_in_barrel']
vv=[p.copy() for p in vs[24:]]
ff=[[j-24 for j in f] for f in fs[18:]];uu=list(uvs[72:])
back=list(bones['bullet_in_barrel']['cubes'][3]['uv']).index('down')
prev=base_ring=ff.pop(back);del uu[4*back:4*back+4]
center=sum((vv[j] for j in prev),V())/4
for scale,depth,px in [(1,.021,(98,69)),(.88,.021,(104,32)),(.88,.025,(98,69)),(.98,.025,(74,98)),(.98,.030,(98,69)),(.86,.033,(74,98))]:
 ids=list(range(len(vv),len(vv)+4))
 vv.extend(center+(vv[j]-center)*scale+V((depth,0,0)) for j in base_ring)
 for i in range(4):quad([prev[i-1],prev[i],ids[i],ids[i-1]],px)
 prev=ids
quad(prev,(104,32))
projectile=V((-.80,0,.278))
delta=projectile-V(tuple((min(v[i] for v in vv)+max(v[i] for v in vv))*.5 for i in range(3)))
groups['projectile']=([v+delta for v in vv],ff,uu)
parts={}
for k,(vs,fs,uvs) in groups.items():
 print(k,len(vs),len(fs),[round(min(p[i] for p in vs)*10+offset[i],3) for i in range(3)],[round(max(p[i] for p in vs)*10+offset[i],3) for i in range(3)])
 m=mesh(k,vs,fs)
 uv=m.uv_layers.new(name='TaCZ')
 for q,val in zip(uv.data,uvs):q.uv=val
 m.materials.append(material)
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
cam=obj('正交预览',D.cameras.new('50Z'),studio);cam.data.type='ORTHO';cam.data.ortho_scale=1.21
cam.location=(-.22,-3,-.035);aim(cam,(-.22,0,-.035));S.camera=cam;cam.hide_set(True)
def render(path):
 S.render.filepath=str(path);B.ops.render.render(write_still=True)
for k in ('magazine2','magazine3','magazine4'):parts[k].hide_render=True
if 'draft' in sys.argv:
 render(src/'draft.png')
 sys.exit(0)
# Mechanical rig. Local Y points along Blender Y, leaving channels aligned to the front view.
A=D.armatures.new('50 Z   |   控制骨架')
rig=obj('永恒 .50 Z   |   RIG',A,main)
rig.show_in_front=True
C.view_layer.objects.active=rig;rig.select_set(True)
B.ops.object.mode_set(mode='EDIT')
root='总控';board='面板';free='弹匣 · 自由'
sliders=['滑套','空挂杆','弹匣','击锤','空挂联动','扳机','保险']
rounds=[('膛内弹','bullet_in_barrel','slide'),('匣内弹','bullet_in_mag',free)]
switches=[n+' · 显示' for n,*_ in rounds]
modes=['膛内弹 · 形态','匣内弹 · 形态','独立弹头 · 显示']
spare_slider='备用弹匣'
slider_order=sliders[:3]+[spare_slider]+sliders[3:]
spare='备用弹匣 · 自由'
mag_switches=['主弹匣 · 显示','备用弹匣 · 显示']
mag_keys=['magazine1','magazine4','magazine3','magazine2']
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
bx=.481;top=.575;tw=.252;tx=bx+.168
rows=[top-.142-i*.064-(.017 if i>=5 else 0) for i in range(8)]
bone(root,(0,0,0),None,ctl,True)
bone(board,(bx+.425,0,top-.052),root,panel)
for n,z in zip(slider_order,rows):bone(n,(tx,-.012,z),board,panel)
for n in ['slide','hammer','barrel','bolt_release','trigger','safety','mag_release']:
 bone(n,point(bones[n]['pivot']),root,internal,True)
bone('mag_path',point(bones['mag_and_bullet']['pivot']),root)
bone(free,(.193,0,-.385),'mag_path',ctl)
for n in ['magazine1','magazine4','magazine3','magazine2']:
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
bone(spare,(.193,0,-.385),'spare_mag_path',ctl)
for k in spare_parts:
 bone('spare_'+k,eb[k].head.copy(),spare,internal,True)
bone('独立弹头',projectile,root,ammo)
bone('projectile',projectile,'独立弹头',internal,True)
B.ops.object.mode_set(mode='POSE')
P=rig.pose.bones
internal.is_visible=False
for p in P:p.rotation_mode='XYZ'
P[root]['弹匣款式']=0
P[root].id_properties_ui('弹匣款式').update(min=0,max=3,description='0 标准，1 至 3 为三种扩展弹匣')
P[spare].location=(-.625,0,-.155)
P[spare].lock_scale=(True,)*3
P[spare]['匣内有弹']=True
P[spare]['切换为弹壳']=False
P[spare]['弹匣款式']=-1
P[spare].id_properties_ui('弹匣款式').update(min=-1,max=3,default=-1,description='-1 跟随主弹匣，0 标准，1 到 3 扩展')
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
 if n in switches:
  lim.min_x=0;lim.max_x=travel
  lim.name='左 有   /   右 无'
drive('slide','location',0,'0.2*max(a,b)/L',0,4)
drive('barrel','location',2,'-0.0125*max(a,b)/L',0,4)
drive('barrel','rotation_euler',1,f'{rad(2.25)}*max(a,b)/L',0,4)
drive('bolt_release','rotation_euler',1,f'{-rad(7.5)}*max(a,b)/L',1,4)
drive('hammer','rotation_euler',1,f'{-rad(74.5)}*a/L',3)
for path,control in [('mag_path','弹匣'),('spare_mag_path',spare_slider)]:
 drive(path,'location',0,f'{.76*sin(rad(17.5))}*a/L',channels.index(control))
 drive(path,'location',2,f'{-.76*cos(rad(17.5))}*a/L',channels.index(control))
drive('trigger','location',0,'.028*a/L',5)
drive('safety','rotation_euler',1,f'{rad(22.5)}*a/L',6)
for j,n in enumerate(mag_keys):
 for i in range(3):
  drive(n,'scale',i,f'1 if a=={j} and b<=.092001 else 0','弹匣款式',12)
  drive('spare_'+n,'scale',i,f'1 if a>.092001 and (b if b>=0 else c)=={j} else 0',13,(spare,'弹匣款式'),'弹匣款式')
for i in range(3):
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
 o.name={'bullet_in_barrel_case':'膛内弹壳','bullet_in_mag_case':'匣内弹壳','projectile':'独立弹头','frame':'枪身','slide':'滑套','hammer':'击锤','barrel':'枪管','trigger':'扳机','safety':'保险','bolt_release':'空挂杆','mag_release':'弹匣卡笋','bullet_in_barrel':'膛内弹','bullet_in_mag':'匣内弹','magazine1':'弹匣  0 · 标准','magazine4':'弹匣  1','magazine3':'弹匣  2','magazine2':'弹匣  3'}[k]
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
 ob=obj('WGT_50Z_'+n,mesh('WGT_'+n,vs,[],es),widgets)
 p=P[n];p.custom_shape=ob;p.use_custom_shape_bone_size=False;p.custom_shape_wire_width=width
 p.bone.show_wire=True
 c=p.bone.color;c.palette='CUSTOM';c.custom.normal=col;c.custom.select=(.48,.91,1);c.custom.active=(1,.95,.72)
def box(x,z,w,h):
 return [(x-w,z-h),(x+w,z-h),(x+w,z+h),(x-w,z+h),(x-w,z-h)]
leaf=(.65,1,.42)
for i,n in enumerate(slider_order):
 shape(n,[box(0,0,.022,.022)]+[[(x,-.012),(x,.012)] for x in (-.008,0,.008)],leaf if n==spare_slider else (mint if n=='空挂联动' else gold),2.7)
shape(board,[[(x,-.014),(x,.014)] for x in (-.016,-.005,.006,.017)],pale)
def ring(x,z,r):return [(x+cos(i*pi/24)*r,z+sin(i*pi/24)*r) for i in range(49)]
shape(root,[ring(-.22,-.086,.05),ring(-.22,-.086,.016)]+[[(-.22+u*t,-.086+v*t) for t in (.036,.066)] for u,v in [(0,1),(0,-1),(-1,0),(1,0)]],mint)
shape(free,[[(-.058,-.104),(-.058,-.133),(-.018,-.133)],[(.058,-.104),(.058,-.133),(.018,-.133)],[(0,-.095),(0,-.145)],[(-.016,-.127),(0,-.145),(.016,-.127)]],mint)
for j,(n,k,parent) in enumerate(rounds):
 color=[(.42,.80,1),(1,.53,.75)][j]
 dia=[(0,.035),(.044,0),(0,-.035),(-.044,0),(0,.035)]
 shape(n,[dia,ring(0,0,.011)],color,2.2)
 shape(switches[j],[box(0,0,.066,.027),[(-.014,-.031),(.014,-.031)]],color,2.5)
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
label('.50 Z',bx+.026,top-.051,.066,3)
label('永恒',bx+.198,top-.049,.047)
for i,(n,z) in enumerate(zip(slider_order,rows)):
 if n=='空挂联动':rect(bx+.03,z+.040,.418,.002,1)
 label(n,bx+.023,z,.029 if len(n)>3 else .035,9 if n==spare_slider else (4 if n=='空挂联动' else 2))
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
S.cycles.samples=16;S.render.resolution_x=1440;S.render.resolution_y=1080
S.render.filepath='//renders/50Z_'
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
  r.view_perspective='ORTHO';r.view_location=(.058,0,-.134);r.view_distance=2.12
  sp.clip_start=.002;sp.clip_end=100
  sh=sp.shading;sh.type='SOLID';sh.color_type='TEXTURE';sh.light='FLAT';sh.show_object_outline=False
  sh.background_type='VIEWPORT';sh.background_color=(.115,.134,.16)
  ov=sp.overlay;ov.show_relationship_lines=False;ov.show_floor=False;ov.show_ortho_grid=False;ov.show_axis_x=False;ov.show_axis_y=False;ov.show_axis_z=False;ov.show_cursor=False
  ov.show_extras=False;ov.show_outline_selected=False
  sp.show_region_ui=False

C.preferences.filepaths.save_version=0
guide="""永恒 .50 Z 型   |   TaCZ · Blender 5.3

打开后在姿态模式操作。正面视图为小键盘 1。
选中方形滑块，按 G 左右拖动，左键确认。Alt G 归零。I 插入关键帧。
上方八个滑块只开放局部 X 位移，行程 0 到 0.252。可在 N 面板的「项目」中直接输入。

滑套      滑套和枪管联动，空挂杆独立。
空挂杆    只动金色空挂杆。
弹匣      沿握把方向拔出。再用底部青色箭头 G 移动、R 旋转。
备用弹匣  与主弹匣滑块同方向、同行程，可独立插帧。下方绿色开关控制是否显示。
击锤      左端为图中位置，向右扳动。
空挂联动  同时后拉滑套、抬起空挂杆，全程保持原有的整弹或弹壳显示设置。单独控制时请先将联动归零。
扳机      位移为补充的动画控制。
保险      仿照模组检视动作。

子弹控制
蓝色菱形是膛内弹，跟随滑套。粉色菱形是匣内弹，跟随弹匣。两者可独立用 G 移动、R 旋转，Alt G、Alt R 复位。
面板的「膛内弹」「匣内弹」各有一个同色方框，选中后按 G 左右拖动。左「有」显示，右「无」隐藏，Alt G 回到「有」。
隐藏只影响子弹模型，菱形仍可编辑。子弹在枪内可能被遮挡，Alt Z 可透视查看。
菱形和显示方框分别按 I 插帧。要在指定帧瞬间切换有无，可将方框的位置关键帧插值设为常量。

弹壳与独立弹头
「膛内形态」和「匣内形态」分别切换整弹与弹壳，沿用对应菱形的位置和旋转。两行都默认整弹。
要显示弹壳，把对应行设置为「有」，形态设为「弹壳」。空挂联动不改变这两项设置。
「独立弹头」默认隐藏。将橙色框按 G 移到「显示」，枪口前会出现一个独立铜色弹头和橙色控制器。
它跟随总控，不跟随滑套。选中橙色轮廓可用 G、R、S 调整并用 I 插帧。和整弹、弹壳的显示互不影响。
面板下方七个两档开关的局部 X 左端为 0，右端为 0.184，超过 0.092 时切换。Alt G 可复位当前开关。
换弹小技巧
「主弹匣」默认显示，「备用弹匣」默认隐藏。两个框可各自按 G 切换、按 I 插帧，允许同时显示。隐藏会连同对应的匣内弹及手柄一起隐藏。
打开备用弹匣后，在枪身左下方选中绿色上箭头，按 G 移动、R 旋转。它跟随枪身总控，独立于原来的弹匣滑块。
备用弹匣起始放在左侧，局部坐标 (-0.625, 0, -0.155)。先移开或隐藏主弹匣。将上方绿色「备用弹匣」滑块拉到最右，选中绿色上箭头按 Alt G、Alt R，弹匣即对准握把下方。
选中备用弹匣滑块按 I 插帧，移到下一目标帧，把滑块推到最左，再按 I 插帧即可完成插入。向右拉则拔出。若使用过自由控制器，记得也为其位置和旋转插帧。
若要直接复位到握把内，将备用滑块归零，选中绿色箭头按 Alt G、Alt R。
备用弹匣默认有整弹。选中绿色箭头，在骨骼自定义属性里可改「匣内有弹」「切换为弹壳」「弹匣款式」。款式 -1 跟随主弹匣，也可单独选 0 至 3。
青色圆环是枪身总控，G 移动，R 旋转。总控骨骼的自定义属性中可改弹匣款式。
弹匣款式 0 为标准，1、2、3 为扩展款。自由控制用 Alt G、Alt R 复位。
面板跟随总控移动、旋转和缩放。选中面板右上角的竖线，用 G 或 R 单独调整位置或朝向。面板不参与渲染。

追加到已有工程
在目标文件中切到物体模式。文件 → 追加 → Timeless_50Z.blend → Collection → Timeless_50Z。
关闭「实例化集合」（如有），只追加这个总集合。它包括模型、绑定与控制板，不带预览相机和灯光。
追加后先取消全选，在大纲的 01 子集合里单选名字带 RIG 的骨架，用 G、R、S 调整整把枪。
Ctrl + Tab 进入姿态模式，可用青色圆环调整枪身，滑块按 G 操作。
如果看不到贴图，切换到材质预览。若看不到控制器，请打开视图叠加层并显示骨骼。
若要关闭面板，在大纲中隐藏 03 集合，并在骨架数据中隐藏「02 面板滑块」骨骼集合。
全部复位时在姿态模式按 A、Alt G、Alt R、Alt S。自定义属性另行重置。

原始模型与贴图来自所提供的 TaCZ NeoForge 1.21.1 1.2.0 hotfix2。
默认使用原色贴图，最近邻采样。保留原始法线与高光图，未直接套用 Minecraft 的高光通道。
工程内嵌贴图，无外部脚本依赖，未制作动画。
"""
D.texts.new('使用说明  |  .50 Z').write(guide)
(out/'使用说明.txt').write_text(guide,encoding='utf-8-sig')
B.ops.wm.save_as_mainfile(filepath=str(out/'Timeless_50Z.blend'),compress=True)
if 'preview' in sys.argv:
 cam.location=(-1.36,-3,.61);aim(cam,(-.207,0,-.045));cam.data.ortho_scale=1.34
 render(out/'Timeless_50Z.png')
