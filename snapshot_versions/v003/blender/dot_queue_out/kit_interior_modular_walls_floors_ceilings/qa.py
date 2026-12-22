import bpy as b, os, glob, json, hashlib
from mathutils import Vector
d=os.path.dirname(__file__);b.ops.object.select_all(action='SELECT');b.ops.object.delete(use_global=False)
def bounds(oo):
 ps=[o.matrix_world@v.co for o in oo for v in o.data.vertices];return [[round(fn(v[i] for v in ps),5) for i in range(3)] for fn in [min,max]] if ps else None
def overlap(a,c):
 return a and c and all(a[0][i]<=c[1][i]+.0001 and c[0][i]<=a[1][i]+.0001 for i in range(3))
results={}
for f in sorted(glob.glob(os.path.join(d,'*.fbx'))):
 before=set(b.context.scene.objects);b.ops.import_scene.fbx(filepath=f);oo=[o for o in set(b.context.scene.objects)-before if o.type=='MESH']
 tris=[]
 for o in oo:o.data.calc_loop_triangles();tris.append(len(o.data.loop_triangles))
 r={'sha256':hashlib.sha256(open(f,'rb').read()).hexdigest(),'bounds':bounds(oo),'mesh_count':len(oo),'max_tris':max(tris),'total_tris':sum(tris)}
 if 'door_wall' in f:
  def probe(x,z):
   for o in oo:
    inv=o.matrix_world.inverted();hit,*rest=o.ray_cast(inv@Vector((x,-.6,z)),inv.to_3x3()@Vector((0,1,0)))
    if hit:return o.name
   return None
  r['door_open']=[probe(x,z) for x in [1.001,1.5,1.999] for z in [.015,.5,1.2,2.1,2.199]]
  r['door_blocking_controls']=[probe(1.5,2.201),probe(.9,1),probe(2.1,1)]
 if 'supported_ceiling' in f:
  family=lambda n:[bounds([o]) for o in oo if o.name.startswith(n)]
  cols=family('Ceiling_Load_Column');bear=family('Ceiling_Perimeter_Girder');cross=family('Ceiling_Cross_Bearing_Beam');drops=family('Ceiling_ThreadedDrop')
  r['columns_touch_floor']=[x[0][2] for x in cols];r['column_to_perimeter_count']=sum(any(overlap(x,z) for z in bear) for x in cols)
  r['cross_to_perimeter_count']=sum(any(overlap(x,z) for z in bear) for x in cross);r['drop_to_cross_count']=sum(any(overlap(x,z) for z in cross) for x in drops)
  r['counts']=[len(cols),len(bear),len(cross),len(drops)]
 if 'floor_tile' in f:
  r['deck_bounds']=bounds([o for o in oo if o.name.startswith('Deck_Floor')])
 if 'stair_with_rail' in f:
  ts=sorted([bounds([o]) for o in oo if o.name.startswith('Stair_Tread') and not o.name.startswith('Stair_Tread_Seat')],key=lambda x:x[0][1]);r['treads']=[[a[0][1],a[1][1],a[1][2]] for a in ts]
 results[os.path.basename(f)]=r
 for o in oo:b.data.objects.remove(o,do_unlink=True)
tex={os.path.basename(f):list(b.data.images.load(f).size) for f in glob.glob(os.path.join(d,'*.png')) if not os.path.basename(f).startswith('preview_')}
# Actual assembled wall and floor joins in imported unit frame, with protection against names elsewhere.
def add(name,delta):
 before=set(b.context.scene.objects);b.ops.import_scene.fbx(filepath=os.path.join(d,name))
 oos=set(b.context.scene.objects)-before
 for o in oos:
  if o.parent not in oos:o.location+=Vector(delta)
 return [o for o in oos if o.type=='MESH']
wall_l=add('full_wall.fbx',(0,0,0));wall_r=add('door_wall.fbx',(3,0,0));wall_key=add('wall_seam_grouted_key.fbx',(3,0,0))
floor_l=add('floor_tile.fbx',(0,0,0));floor_r=add('floor_tile_stripped.fbx',(3,0,0))
b.context.view_layer.update()
def hits(oo,pos,vec,filter_name=''):
 rr=[]
 for o in oo:
  if filter_name and not o.name.startswith(filter_name):continue
  inv=o.matrix_world.inverted();ok,v,_,_=o.ray_cast(inv@Vector(pos),inv.to_3x3()@Vector(vec))
  if ok:rr.append(round((o.matrix_world@v).z,7))
 return rr
seam={}
for x in [2.989,2.991,2.999,3.0,3.001,3.009,3.011]:
 seam[str(x)]={'wall_blocking':[bool(hits(wall_l+wall_r+wall_key,(x,-.5,z),(0,1,0))) for z in [.2,1.5,2.8]],'floor_structural_top':[max(hits(floor_l+floor_r,(x,y,2),(0,0,-1),'Deck_Floor'),default=None) for y in [.1,1.5,2.9]]}
ceil_l=add('supported_ceiling.fbx',(0,4,0));ceil_r=add('supported_ceiling.fbx',(3,4,0))
b.context.view_layer.update()
ceiling={'left_bounds':bounds(ceil_l),'right_bounds':bounds(ceil_r),'top_contact':[max(hits(ceil_l+ceil_r,(x,5.5,4),(0,0,-1),'Ceiling_True_Deck'),default=None) for x in [2.999,3.0,3.001]]}
# These are geometry samples, not gameplay collision or physical certification.
with open(os.path.join(d,'QA_REIMPORT.json'),'w',encoding='utf-8') as fp:json.dump({'modules':results,'texture_dimensions':tex,'assembled_wall_floor':seam,'assembled_ceiling':ceiling,'grouted_key_bounds':bounds(wall_key)},fp,indent=2)
print(json.dumps({'modules':results,'texture_dimensions':tex,'assembled_wall_floor':seam,'assembled_ceiling':ceiling,'grouted_key_bounds':bounds(wall_key)}))


