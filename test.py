import bpy as B,sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import tacz_workshop as tw
from tacz_workshop import i18n
missing=[s for v in tw.CAT.values() for s in [v[1],*v[3]] if s not in i18n.EN or s not in i18n.RU]
assert not missing,missing
assert i18n.tr('添加到 3D 游标') in (i18n.EN['添加到 3D 游标'],i18n.RU['添加到 3D 游标'],'添加到 3D 游标')
tw.register()
C=B.context;D=B.data;op=B.ops.tacz_workshop

roots=[]
for i,k in enumerate(list(tw.CAT)+['MCS2_M4A1S','MCS2_AK47','scout']):
 C.scene.cursor.location=(i,0,0)
 assert op.add(asset=k)=={'FINISHED'}
 r=tw.active(C);assert r['tw_id']==k and abs(r.location.x-i)<.0001
 roots.append(r)
 if r.pose:
  assert '皮肤' not in r.pose.bones
  plate=next(o for o in r.children if o.parent_type=='BONE')
  print('CTRL',k,tuple(round(i,3) for i in plate.bound_box[0]),tuple(round(i,3) for i in plate.bound_box[6]))
  if k in ('scout','AWM'):
   for n,b in [('前镜盖','cap_front'),('后镜盖','cap_rear')]:
    p=r.pose.bones[b]
    assert abs(p.rotation_axis_angle[0])<.001
    op.cap(bone=n,close=True);C.view_layer.update()
    assert abs(p.rotation_axis_angle[0])>3.5
    op.cap(bone=n,close=False);C.view_layer.update()
 if k=='scout':assert len(r.children)==4
 skins=tw.CAT[k][3]
 for j,s in enumerate(skins):
  assert op.skin(index=j)=={'FINISHED'}
  active=[o for o in r.children if o.animation_data and len(o.animation_data.drivers) and not o.hide_viewport and not o.hide_render]
  assert len(active)==(2 if k=='MCS2_M4A1S' else 1) and all(s in o.name for o in active),(k,s,[o.name for o in active])
 if i>=43 and skins:
  op.skin(index=0);assert roots[list(tw.CAT).index(k)]['tw_skin']==len(skins)-1
 assert any(o.type=='MESH' and not o.hide_render and o.data.polygons[:] for o in r.children)
def validate():
 C.view_layer.update()
 assert not [(o.name,f.data_path) for o in C.scene.objects if o.animation_data for f in o.animation_data.drivers if not f.driver.is_valid]
 assert not [i.name for i in D.images if i.users and i.source=='FILE' and not i.packed_file]
 print('validated',len(C.scene.objects),len(D.images))
validate()
B.ops.wm.save_as_mainfile(filepath=str(here/'validation.blend'),compress=True)
tw.unregister()
B.ops.wm.open_mainfile(filepath=str(here/'validation.blend'))
validate()
print('PASS')
