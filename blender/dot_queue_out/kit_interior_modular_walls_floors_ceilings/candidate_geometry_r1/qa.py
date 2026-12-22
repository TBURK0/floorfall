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
with open(os.path.join(d,'QA_REIMPORT.json'),'w',encoding='utf-8') as fp:json.dump({'modules':results,'texture_dimensions':tex},fp,indent=2)
print(json.dumps({'modules':results,'texture_dimensions':tex}))
