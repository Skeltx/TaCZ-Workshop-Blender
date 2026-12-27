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
main=coll('01   /   TaCZ HK416A5')
body=coll('02   /   模型 · HK416A5')
ui=coll('03   /   控制板 · 仅视图')
studio=coll('04   /   预览灯光与相机')
ui.hide_render=True
widgets=D.collections.new('控件形状 · 保持隐藏')
main.children.link(widgets)
widgets.hide_render=True;widgets.hide_viewport=True;widgets.hide_select=True
asset=coll('HK416A5')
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
skins=[('标准',''),('扩容 I',''),('扩容 II',''),('扩容 III','')]
def texture(name,s,prefix='hk416a5'):
 m=mat('HK416A5  /  '+name,(.22,.22,.22))
 m.use_nodes=True
 nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
 bs.inputs['Roughness'].default_value=.65
 bs.inputs['Specular IOR Level'].default_value=.028
 bs.inputs['Emission Strength'].default_value=.19
 bs.inputs['Specular IOR Level'].default_value=.075
 for i,suffix in enumerate(['','_n','_s']):
  f=src/(prefix+s+suffix+'.png')
  if not f.exists():continue
  im=D.images.load(str(f))
  if i:im.colorspace_settings.name='Non-Color'
  im.pack()
  tx=nt.nodes.new('ShaderNodeTexImage');tx.image=im;tx.interpolation='Closest';tx.location=(-780,380-i*330)
  tx.label=['原色 · '+name,'法线 · 原图','高光 · 原图'][i]
  if not i:
   base=tx
   for k in ['Base Color','Emission Color']:nt.links.new(tx.outputs[0],bs.inputs[k])
   nt.links.new(tx.outputs[1],bs.inputs['Alpha'])
 nt.nodes.active=base
 for n in nt.nodes:n.select=n==base
 return m
materials=[texture('HK-416A5','')];stockmat=texture('KS 战术枪托','','stock_hk_slim_line');opticmat=texture('Coyote','','sight_coyote')
def read_geo(s):
 key=s if (src/('hk416a5'+s+'_geo.json')).exists() else ''
 return json.loads((src/('hk416a5'+key+'_geo.json')).read_bytes())['minecraft:geometry'][0]
unit=.05
def xyz(p):
 x,y,z=p;return V((z,-x,y))
offset=V((5,0,7))
def point(p):return (xyz(p)-offset)*unit
def rot(o):
 if 'rotation' not in o:return M.Identity(4)
 x,y,z=map(rad,o['rotation'])
 t=M.Translation(point(o['pivot']))
 return t@Euler((z,-x,-y),'YZX').to_matrix().to_4x4()@t.inverted()
faces={'west':[3,1,5,7],'east':[6,4,0,2],'north':[2,0,1,3],'south':[7,5,4,6],'up':[3,7,6,2],'down':[5,1,0,4]}
def part(n,bs):
 if n in ('mag_standard','mag_extended_1','mag_extended_2','mag_extended_3'):return n
 if n in ('bullet_in_barrel','bullet_in_mag','pull','dust_cover','Safety'):return n
 if n=='416d_bolt':return 'bolt'
 if n=='release':return 'bolt_release'
 if n=='MagazineCatch':return 'magrelease'
 if n in ('sight','sight_folded'):return n
 if n=='hk416a5':return 'frame'
 return part(bs[n]['parent'],bs) if 'parent' in bs[n] else None
def cube(data,c,t,w,h,omit=()):
 vs,fs,uvs=data;T=t@rot(c);idx={}
 for side,uv in c['uv'].items():
  if side in omit:continue
  face=[]
  for j in faces[side]:
   if j not in idx:
    idx[j]=len(vs)
    p=[a+((s+c.get('inflate',0)) if j&(1<<k) else -c.get('inflate',0)) for k,(a,s) in enumerate(zip(c['origin'],c['size']))]
    vs.append(T@point(p))
   face.append(idx[j])
  u,v=uv['uv'];uw,vh=uv['uv_size']
  u+=uw*.001;v+=vh*.001;uw*=.998;vh*=.998
  coords=[(u,v),(u,v+vh),(u+uw,v+vh),(u+uw,v)]
  if side in ('up','down'):coords=coords[2:]+coords[:2]
  fs.append(face);uvs.extend([(x/w,1-y/h) for x,y in coords])
# Preserve the atlas itself. Generate only opaque strips for the overlay artwork.
import numpy as np
def opacity(s):
 im=materials[[v[1] for v in skins].index(s)].node_tree.nodes.active.image
 W,H=im.size
 buf=np.empty(W*H*4,dtype=np.float32);im.pixels.foreach_get(buf)
 return buf.reshape((H,W,4))[::-1,:,3]>.5
def artwork(data,c,t,w,h,alpha,index):
 vs,fs,uvs=data;T=t@rot(c);H,W=alpha.shape
 for side,sgn in [('west',1),('east',-1)]:
  if side not in c['uv']:continue
  uv=c['uv'][side]
  u,v=uv['uv'];du,dv=uv['uv_size']
  if not du or not dv:continue
  u*=W/w;v*=H/h;du*=W/w;dv*=H/h
  left,right=sorted((u,u+du));top,bottom=sorted((v,v+dv))
  x,y,z=c['origin'];_,height,width=c['size']
  depth=.007+(index%11)*.00073
  def pos(a,b):
   tu=(a-u)/du;tv=(b-v)/dv
   return T@point((x+sgn*depth,y+height*(1-tv),z+width*(tu if sgn>0 else 1-tu)))
  def add(a,b,l,r):
   l=max(l,left);r=min(r,right);a=max(top,a);b=min(bottom,b)
   if min(b-a,r-l)<.001:return
   if du<0:l,r=r,l
   if dv<0:a,b=b,a
   j=len(vs)
   for U,Vv in [(l,a),(l,b),(r,b),(r,a)]:
    vs.append(pos(U,Vv))
    uvs.append(((U+.0005*((l+r)/2-U))/W,1-(Vv+.0005*((a+b)/2-Vv))/H))
   fs.append((j,j+1,j+2,j+3))
  lo=max(0,math.floor(left));hi=min(W,math.ceil(right))
  start=max(0,math.floor(top));end=min(H,math.ceil(bottom))
  active={}
  for row in range(start,end+1):
   runs=set()
   if row<end:
    edges=np.flatnonzero(np.diff(alpha[row,lo:hi],prepend=False,append=False))+lo
    runs=set(zip(edges[::2],edges[1::2]))
   for interval in list(active):
    if interval not in runs:add(active.pop(interval),row,*interval)
   for interval in sorted(runs):active.setdefault(interval,row)


def convert(s):
 alpha=opacity(s)
 g=read_geo(s);desc=g['description'];w=desc['texture_width'];h=desc['texture_height']
 bs={b['name']:b for b in g['bones']};trans={};data={}
 shift=V()
 for n,b in bs.items():
  t=trans[n]=trans.get(b.get('parent'),M.Translation(shift))@rot(b)
  key=part(n,bs)
  if not key or not b.get('cubes') or key in ['bullet_in_barrel','bullet_in_mag']:continue
  for ci,c in enumerate(b['cubes']):
   k='trigger' if n=='gun_body2' and ci in (10,11,12,13) else key
   block=data.setdefault(k,([],[],[]))
   if c['size'][0]==0:
    artwork(block,c,t,w,h,alpha,ci)
   else:
    if n in ('pull','gun_body2','handguard','grip','mag_standard','mag','mag4') and min(c['size'])>.025:
     c=dict(c,inflate=c.get('inflate',0)+.00024*(ci*7%13))
    cube(block,c,t,w,h)
 return data
base=convert('')
bones={v['name']:v for v in read_geo('')['bones']}
def attachment(key,slot):
 g=json.loads((src/(key+'_geo.json')).read_bytes())['minecraft:geometry'][0]
 w=g['description']['texture_width'];h=g['description']['texture_height']
 trans={};data=([],[],[])
 for b in g['bones']:
  n=b['name']
  if n in ('division','division_illuminated','ocular'):continue
  t=trans[n]=trans.get(b.get('parent'),M.Translation(xyz(bones[slot]['pivot'])*unit))@rot(b)
  for i,c in enumerate(b.get('cubes',[])):
   if min(c['size'])>.02:c=dict(c,inflate=c.get('inflate',0)+.00025*(i*7%13))
   cube(data,c,t,w,h)
 return data
ks=attachment('stock_hk_slim_line','stock_pos')
red=attachment('sight_coyote','scope_pos')
from runpy import run_path
ic=run_path(str(src/'inside.py'),init_globals=globals());shades=ic['shades']
variants=[base]
def bounds(vs):
 return [V(tuple(f(v[i] for v in vs) for i in range(3))) for f in (min,max)]
for k,(vs,fs,uv) in variants[0].items():print(k,len(fs),bounds(vs))
bones={b['name']:b for b in read_geo('')['bones']}
# The older gun atlas has separate copper and case colors on the same 12 elements.
groups={}
for node,key in [('bullet_in_barrel','bullet_in_barrel'),('group2','bullet_in_mag')]:
 cs=bones[node]['cubes']
 for empty in [False,True]:
  data=groups[key+('_case' if empty else '')]=([],[],[])
  for j,c in enumerate(cs):
   if empty and j in [6,7,8,9]:continue
   cube(data,c,M.Identity(4),256,256,['north'] if empty and j==5 else [])
  if empty:
   v,f,uv=data
   start=cs[5]['origin'];size=cs[5]['size'];u=cs[5]['uv']['north']['uv']
   mid=point((start[0]+size[0]*.5,start[1]+size[1]*.5,start[2]))
   def quad(ids,pix):
    f.append(ids)
    uv.extend([((pix[0]+a)/256,1-(pix[1]+b)/256) for a,b in [(.05,.05),(.05,.22),(.22,.22),(.22,.05)]])
   prev=None
   for scale,deep,px in [(1,0,u),(.78,0,u),(.78,.42,cs[4]['uv']['down']['uv'])]:
    ids=list(range(len(v),len(v)+4))
    for a,b in [(1,1),(1,-1),(-1,-1),(-1,1)]:v.append(mid+unit*V((deep,a*size[0]*scale/2,b*size[1]*scale/2)))
    if prev:
     for j in range(4):quad([prev[j-1],prev[j],ids[j],ids[j-1]],px)
    prev=ids
   quad(prev,cs[6]['uv']['south']['uv'])
 if node=='bullet_in_barrel':
  data=groups['projectile']=([],[],[])
  for j in [6,7,8,9]:cube(data,cs[j],M.Identity(4),256,256)
  back=cs[6].copy();back['origin']=back['origin'][:];back['origin'][2]+=back['size'][2];back['size']=[*back['size'][:2],.34]
  back['uv']={**back['uv'],'south':back['uv']['north']}
  cube(data,back,M.Identity(4),256,256,['north'])
  projectile=V((bounds(base['frame'][0])[0].x-.09,0,.128))
  delta=projectile-sum(bounds(data[0]),V())/2
  for v in data[0]:v+=delta
for k in ('bullet_in_mag','bullet_in_mag_case'):
 for p in groups[k][0]:p.z-=.13*unit
groups['spare_bullet_in_mag']=groups['bullet_in_mag']
groups['spare_bullet_in_mag_case']=groups['bullet_in_mag_case']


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
cam=obj('正交预览',D.cameras.new('HK416A5'),studio);cam.data.type='ORTHO';cam.data.ortho_scale=1.21
cam.location=(-.22,-3,-.035);aim(cam,(-.22,0,-.035));S.camera=cam;cam.hide_set(True)
def render(path):
 S.render.filepath=str(path);B.ops.render.render(write_still=True)

# Mechanical rig. Local Y points along Blender Y, leaving channels aligned to the front view.
A=D.armatures.new('HK416A5  |   控制骨架')
rig=obj('TaCZ HK416A5   |   RIG',A,main)
rig.show_in_front=True
C.view_layer.objects.active=rig;rig.select_set(True)
B.ops.object.mode_set(mode='EDIT')
root='总控';board='面板';free='弹匣 · 自由'
sliders=['枪机','弹匣扣','弹匣','扳机','拉机柄','弹匣款式','备用匣内弹']
rounds=[('膛内弹','bullet_in_barrel','bolt'),('匣内弹','bullet_in_mag',free)]
switches=[n+' · 显示' for n,*_ in rounds]
modes=['膛内弹 · 形态','匣内弹 · 形态','独立弹头 · 显示']
spare_slider='备用弹匣'
slider_order=['枪机','弹匣','备用弹匣','弹匣扣','扳机','拉机柄','空挂杆','空挂联动','快慢机','防尘盖','瞄准镜','KS 枪托','备用匣内弹']
binary={'瞄准镜':['红点','机瞄'],'KS 枪托':['有','无'],'备用匣内弹':['有','无']}
spare='备用弹匣 · 自由'
mag_switches=['主弹匣 · 显示','备用弹匣 · 显示']
mag_keys=['magazine']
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
bx=1.08;top=.81;tw=.252;tx=bx+.168
rows=[top-.142-i*.065-(.016 if i>=10 else 0) for i in range(13)]
bone(root,(0,0,0),None,ctl,True)
bone(board,(bx+.425,0,top-.052),root,panel)
for n,z in zip(slider_order,rows):bone(n,(tx+.034 if n in binary else tx,-.012,z),board,panel)
step=.28;skin_x=-.713;skin_z=.598
bone('弹匣款式',(skin_x,-.01,skin_z),board,panel)
for n,pt in [('bolt',[0,9.55,3]),('trigger',[0,7.18,5.15]),('pull',[0,10.6,8]),('bolt_release',bones['release']['pivot']),('magrelease',bones['MagazineCatch']['pivot']),('ks',bones['stock_pos']['pivot']),('red',bones['scope_pos']['pivot']),('sight',bones['scope_pos']['pivot']),('sight_folded',bones['scope_pos']['pivot']),('Safety',bones['Safety']['pivot']),('dust_cover',bones['dust_cover']['pivot'])]:
 bone(n,point(pt),root,internal,True)
bone('mag_path',point(bones['magazine']['pivot']),root)
mag_base=V((-.194,0,-.292))
bone(free,mag_base,'mag_path',ctl)
bone('magazine',point(bones['magazine']['pivot']),free,internal,True)
status_z=[top-.36-.694,top-.36-.85]
mode_z=[top-.36-.765,top-.36-.921,top-.36-1.012]
toggleX=tx+.034
travel=.184
for i,(n,k,parent) in enumerate(rounds):
 vs=groups[k][0]
 ctr=V(tuple((min(v[j] for v in vs)+max(v[j] for v in vs))/2 for j in range(3)))
 if not i:
  bone('extract_offset',ctr,parent,internal)
  parent='extract_offset'
 bone(n,ctr,parent,ammo)
 bone(k,ctr,n,internal,True)
 bone(k+'_case',ctr,n,internal,True)
 bone(switches[i],(toggleX,-.012,status_z[i]),board,panel)
for i,n in enumerate(modes):bone(n,(toggleX,-.012,mode_z[i]),board,panel)
mag_z=[top-.36-1.10,top-.36-1.174]
for n,z in zip(mag_switches,mag_z):bone(n,(toggleX,-.012,z),board,panel)
bone('spare_mag_path',point(bones['magazine']['pivot']),root)
bone(spare,mag_base,'spare_mag_path',ctl)
for k in spare_parts:
 bone('spare_'+k,eb[k].head.copy(),spare,internal,True)
bone('独立弹头',projectile,root,ammo)
bone('projectile',projectile,'独立弹头',internal,True)
B.ops.object.mode_set(mode='POSE')
P=rig.pose.bones
internal.is_visible=False
for p in P:p.rotation_mode='XYZ'
P[spare].location=(-.705,0,-.16)
P[spare].lock_scale=(True,)*3
P[spare]['切换为弹壳']=False
channels=sliders+switches+modes+mag_switches+[spare_slider,'空挂杆','瞄准镜','KS 枪托','空挂联动','快慢机','防尘盖']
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
 if n=='弹匣款式':lim.max_x=step*3;lim.name='弹匣款式 · 四档'
 if n in modes:
  lim.max_x=travel;lim.name='左 整弹   /   右 弹壳' if n!=modes[2] else '左 隐藏   /   右 显示'
 if n in mag_switches:
  lim.max_x=travel;lim.name='左 显示  /  右 隐藏' if n==mag_switches[0] else '左 隐藏  /  右 显示'
 if n in switches or n in binary:
  lim.min_x=0;lim.max_x=travel
  lim.name='左 有   /   右 无'
drive('bolt','location',0,'.25*max(a,b,c)/L',0,4,18)
drive('pull','location',0,'.25*max(a,b)/L',0,4)
drive('magrelease','location',1,'-.00625*a/L',1)
drive('trigger','rotation_euler',1,f'{-rad(15)}*a/L',3)
drive('bolt_release','rotation_euler',0,f'{rad(17.5)}*max(a,b)/L',15,18)
drive('Safety','rotation_euler',1,f'{rad(90)}*a/L',19)
drive('dust_cover','rotation_euler',0,f'{pi}*a/L',20)
for path,control in [('mag_path','弹匣'),('spare_mag_path',spare_slider)]:
 drive(path,'location',2,'-.51*a/L',channels.index(control))
for i in range(3):
 for k,j in [('ks',17),('red',16),('sight_folded',16)]:drive(k,'scale',i,'1 if a<=.092001 else 0',j)
 drive('sight','scale',i,'1 if a>.092001 else 0',16)
 drive('magazine','scale',i,'1 if a<=.092001 else 0',12)
 drive('spare_magazine','scale',i,'1 if a>.092001 else 0',13)
for i in range(3):
 drive(spare,'custom_shape_scale_xyz',i,'1 if a>.092001 else 0',13)
 for n in [free,'匣内弹']:drive(n,'custom_shape_scale_xyz',i,'1 if a<=.092001 else 0',12)
 for k,condition in [('bullet_in_mag','not c'),('bullet_in_mag_case','c')]:
  drive('spare_'+k,'scale',i,'1 if a>.092001 and b<=.092001 and '+condition+' else 0',13,6,(spare,'切换为弹壳'))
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
for ctrl in [free,spare]:drive(ctrl,'custom_shape_translation',2,'0 if a<.14 else (-.057 if a<.42 else (-.133 if a<.70 else .204))',5)
def bind(data,name,material):
 vs=[];fs=[];uvs=[];ranges=[]
 for n,(v,f,uv) in data.items():
  j=len(vs);vs.extend(v);fs.extend([[p+j for p in face] for face in f]);uvs.extend(uv)
  ranges.append((root if n=='frame' else n,j,len(vs)))
 m=mesh(name,vs,fs)
 assert len(uvs)==len(m.loops)
 layer=m.uv_layers.new(name='TaCZ')
 for q,val in zip(layer.data,uvs):q.uv=val
 m.materials.append(material)
 if 'frame' in data or 'red' in data:
  for sh in shades:m.materials.append(sh)
  for face in m.polygons:
   u=uvs[face.loop_start][0]
   if u<=-100:
    face.material_index=int(-u-99)
    for l in face.loop_indices:layer.data[l].uv=(.5,.5)
 o=obj(name,m,body);o.parent=rig
 for n,l,h in ranges:o.vertex_groups.new(name=n).add(list(range(l,h)),1,'REPLACE')
 md=o.modifiers.new('刚性绑定','ARMATURE');md.object=rig
 return o
for i,(name,k) in enumerate(zip([n for n,s in skins],['mag_standard','mag_extended_1','mag_extended_2','mag_extended_3'])):
 data=base.pop(k)
 o=bind({'magazine':data,'spare_magazine':data},'弹匣 · '+name,materials[0])
 for attr in ['hide_render','hide_viewport']:
  dr=o.driver_add(attr).driver;dr.type='SCRIPTED'
  var=dr.variables.new();var.type='TRANSFORMS';var.name='a'
  t=var.targets[0];t.id=rig;t.bone_target='弹匣款式';t.transform_type='LOC_X';t.transform_space='LOCAL_SPACE'
  dr.expression=f'floor(a/{step} + 0.5) != {i}'
bind(base,'HK-416A5',materials[0])
bind({'ks':ks},'KS 战术枪托',stockmat)
bind({'red':red},'Coyote 红点瞄具',opticmat)
bind({'red':ic['lens']},'Coyote 镜片',ic['glass']).display_type='WIRE'
print('ks',bounds(ks[0]),'red',bounds(red[0]))
ammo_mat=materials[0].copy();ammo_mat.name='HK 弹药 / 铜色'
ammo_mat.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=.48
for k,data in groups.items():
 name={'bullet_in_barrel_case':'膛内弹壳','bullet_in_mag_case':'匣内弹壳','projectile':'独立弹头','bullet_in_barrel':'膛内弹','bullet_in_mag':'匣内弹','spare_bullet_in_mag':'备用 · 匣内弹','spare_bullet_in_mag_case':'备用 · 匣内弹壳'}[k]
 bind({k:data},name,ammo_mat)


gold=(1,.53,.16);mint=(.22,.88,.85);pale=(.83,.88,.93)
def shape(n,paths,col,width=2.5):
 vs=[];es=[]
 for path in paths:
  start=len(vs);vs.extend([(x,0,z) for x,z in path])
  es.extend([(j-1,j) for j in range(start+1,len(vs))])
 ob=obj('WGT_HK416A5_'+n,mesh('WGT_'+n,vs,[],es),widgets)
 p=P[n];p.custom_shape=ob;p.use_custom_shape_bone_size=False;p.custom_shape_wire_width=width
 p.bone.show_wire=True
 c=p.bone.color;c.palette='CUSTOM';c.custom.normal=col;c.custom.select=(.48,.91,1);c.custom.active=(1,.95,.72)
def box(x,z,w,h):
 return [(x-w,z-h),(x+w,z-h),(x+w,z+h),(x-w,z+h),(x-w,z-h)]
leaf=(.65,1,.42)
for i,n in enumerate(slider_order):
 if n in binary:
  shape(n,[box(0,0,.066,.027),[(-.014,-.031),(.014,-.031)]],leaf,2.5)
  continue
 shape(n,[box(0,0,.022,.022)]+[[(x,-.012),(x,.012)] for x in (-.008,0,.008)],leaf if n in (spare_slider,'备用匣内弹') else (mint if n=='空挂联动' else gold),2.7)
shape('弹匣款式',[box(0,0,.13,.045),[(-.027,-.051),(.027,-.051)]],gold,3.2)
shape(board,[[(x,-.014),(x,.014)] for x in (-.016,-.005,.006,.017)],pale)
def ring(x,z,r):return [(x+cos(i*pi/24)*r,z+sin(i*pi/24)*r) for i in range(49)]
shape(root,[ring(.315,-.353,.05),ring(.315,-.353,.016)]+[[(.315+u*t,-.353+v*t) for t in (.036,.066)] for u,v in [(0,1),(0,-1),(-1,0),(1,0)]],mint)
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
colors=[(.012,.018,.026),(.088,.115,.145),(.67,.755,.8),(1,.34,.055),(.11,.73,.68),(.033,.044,.058),(.26,.35,.41),(.21,.64,1),(1,.36,.58),(.48,.90,.22)]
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
rect(bx,top-1.79,.478,1.79,0,.008)
rect(bx,top-.006,.478,.006,3,.004)
rect(bx+.03,top-.106,.418,.002,1)
label('HK416A5',bx+.026,top-.051,.048,3)
label('TaCZ',bx+.301,top-.05,.043)
for i,(n,z) in enumerate(zip(slider_order,rows)):
 if i==10:rect(bx+.03,z+.046,.418,.002,1)
 label('备匣弹' if i==12 else n,bx+.023,z,.029 if len(n)>3 else .035,9 if n in (spare_slider,'备用匣内弹') else 2)
 if n in binary:
  for m,word in enumerate(binary[n]):
   x=toggleX+travel*m
   rect(x-.066,z-.027,.132,.054,5,.003)
   label(word,x-.016*len(word),z,.032,2)
  continue
 rect(tx-.029,z-.026,tw+.058,.052,5,.003)
 rect(tx,z-.0015,tw,.003,1)
 for j in range(11):
  h=.023 if j%5==0 else .011
  rect(tx+tw*j/10-.001,z-h/2,.002,h,6 if j%5==0 else 1,-.002)
rect(bx+.03,top-.36-.645,.418,.002,1)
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
for depth in (.807,.967,1.057,1.22):rect(bx+.03,top-.36-depth,.418,.002,1)
label('换弹小技巧',bx+.026,top-.36-1.249,.035,3)
label('G 拖动    Alt G 复位',bx+.225,top-.36-1.249,.025,2)
label('移开主弹匣，选中绿色箭头',bx+.026,top-.36-1.297,.031,2)
label('按 Alt G、Alt R 对齐匣口',bx+.026,top-.36-1.344,.031,2)
label('备用滑块左推入位，右拉拔出',bx+.026,top-.36-1.391,.031,9)
label("弹匣款式",skin_x-.35,skin_z,.04,3)
rect(skin_x-.145,skin_z-.066,step*3+.29,.132,0,.008)
for i,(name,s) in enumerate(skins):
 x=skin_x+i*step
 rect(x-.13,skin_z-.045,.26,.09,5,.003)
 label(name,x-.017*len(name),skin_z,.041,2)
plate=mesh('标尺',vv,ff)
for m in mats:plate.materials.append(m)
for p,i in zip(plate.polygons,mm):p.material_index=i
face=obj('控制板  |  滑轨',plate,ui)
face.hide_select=True;face.hide_render=True
face.parent=rig;face.parent_type='BONE';face.parent_bone=board
face.matrix_parent_inverse=(rig.matrix_world@P[board].matrix@M.Translation((0,P[board].length,0))).inverted()
D.fonts.remove(font)

for o in studio.objects:
 if o.type=='LIGHT':o.data.energy*=.88;o.location*=2;o.data.size*=2
rig.scale=(2,2,2)
cam.location=(-1.95,-10,2.94);aim(cam,(-.255,0,-.023));cam.data.ortho_scale=4.08
S.cycles.samples=32;S.render.resolution_x=1800;S.render.resolution_y=810
S.render.filepath='//renders/HK416A5_'
S.render.fps=60
S.frame_set(1)
C.view_layer.update()
B.ops.object.mode_set(mode='POSE')
B.ops.pose.select_all(action='DESELECT')
A.bones.active=A.bones['枪机'];P['枪机'].select=True
for ar in C.screen.areas:
 if ar.type=='VIEW_3D':
  sp=ar.spaces.active;r=sp.region_3d
  r.view_rotation=Euler((pi/2,0,0)).to_quaternion()
  r.view_perspective='ORTHO';r.view_location=(.345,0,-.165);r.view_distance=4.51
  sp.clip_start=.012;sp.clip_end=100
  sh=sp.shading;sh.type='SOLID';sh.color_type='TEXTURE';sh.light='FLAT';sh.show_object_outline=False
  sh.background_type='VIEWPORT';sh.background_color=(.115,.134,.16)
  ov=sp.overlay;ov.show_relationship_lines=False;ov.show_floor=False;ov.show_ortho_grid=False;ov.show_axis_x=False;ov.show_axis_y=False;ov.show_axis_z=False;ov.show_cursor=False
  ov.show_extras=False;ov.show_outline_selected=False
  sp.show_region_ui=False

C.preferences.filepaths.save_version=0
guide="""TaCZ  /  HK416A5    ·    Blender 5.3

打开文件后处于姿态模式。小键盘 1 回到面板正视图。选彩色框或滑块，按 G 左右移动，单击确定。Alt G 复位，I 插入关键帧。
青色圆环控制整把枪，面板与弹匣款式栏跟随移动。右上角的竖线手柄可以调整面板位置和朝向。面板不参与渲染。

KS 战术枪托和 Coyote 红点瞄具默认安装。切换到机瞄时，红点隐藏且机械瞄具升起。上方「弹匣款式」用 G 左右拖动，四档局部位置从 0 开始，间距 0.28，主备同步。
枪机、拉机柄同步后移，空挂联动同时后移枪机和抬起空挂杆。用 Alt G 复位未使用的滑块。防尘盖默认打开，向右关闭。快慢机、扳机和弹匣扣可单独插帧。连续滑块局部 X 行程 0 到 0.252。
两个弹匣右拉拔出、左推入位。下箭头控制主弹匣，上箭头控制备用弹匣。G 移动，R 旋转。
备用弹匣默认隐藏。在面板下方把「备用弹匣」设为「显示」，它会出现在左下方。可同时显示两个弹匣。
换弹小技巧
先移开或隐藏主弹匣。拉到最右的备用滑块对应拔出位置。选绿色上箭头按 Alt G、Alt R 对齐弹匣口。再将备用滑块推到最左即入位。
若使用过自由控制器，也要为绿色箭头的位置和旋转插帧。它的初始偏移是 (-0.705, 0, -0.16)。

弹药
蓝色菱形控制膛内弹，粉色菱形控制主匣内弹。G、R 分别移动和旋转。切换成弹壳会保留姿势。枪机后拉不会隐藏弹药。膛内弹和弹壳跟随枪机后移，菱形保留自由偏移。
「备匣弹」独立控制备用弹匣内的子弹。选中绿色上箭头，可在自定义属性中切换备用匣内弹壳。
「独立弹头」默认隐藏，开启后选枪口前的橙色控制器来调整位置、旋转和缩放。两档开关的局部 X 为 0 和 0.184。

追加到其他项目
在物体模式中选择 文件 → 追加 → HK416A5.blend → Collection → HK416A5。关闭实例化集合，只追加这一项。
取消全选，单选 01 集合中的 RIG，按 Ctrl + Tab 进入姿态模式。打开叠加层和骨骼显示。看不到颜色时切换材质预览。
保留与上一份 .50 Z 工程相同的模型单位比例。骨架物体的初始缩放为 2，整体摆放时只操作骨架。无预制动画或脚本依赖。

模型与附件来自 TaCZ 模组。动作参考模组数据，扳机和弹匣行程为手动动画设置。镜片与红点为 Blender 视觉效果。
"""
D.texts.new('使用说明  |  TaCZ HK416A5').write(guide)
(out/'使用说明.txt').write_text(guide,encoding='utf-8-sig')
B.ops.wm.save_as_mainfile(filepath=str(out/'HK416A5.blend'),compress=True)
if 'preview' in sys.argv:render(out/'HK416A5.png')
