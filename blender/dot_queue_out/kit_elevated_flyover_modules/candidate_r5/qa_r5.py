import bpy as b, hashlib, glob, os, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
d=os.path.dirname(__file__)
b.ops.object.select_all(action='SELECT');b.ops.object.delete(use_global=False)
rows={}
for name in ['straight','ramp','straight_bearing_alt','high_landing','portal_seam_insert']:
 f=os.path.join(d,'flyover_'+name+'.fbx')
 before=set(b.context.scene.objects)
 b.ops.import_scene.fbx(filepath=f)
 oo=[o for o in set(b.context.scene.objects)-before if o.type=='MESH']
 dep=b.context.evaluated_depsgraph_get()
 bounds={}
 for key in ['Wearing_course','Precast_section','Jersey_foot','Jersey_crest','Rail','Longitudinal_girder','Girder_flange']:
  ps=[o.matrix_world@v.co for o in oo if o.name.split('.')[0]==key for v in o.data.vertices]
  ends=[]
  for x in [0,24]:
   pts=[v for v in ps if abs(v.x-x)<.0001]
   ends.append([len(pts),*(round(fn(v[y] for v in pts),6) if pts else None for y in [1,2] for fn in [min,max])])
  bounds[key]=ends
 bs=[BVHTree.FromObject(o,dep) for o in oo if o.name.split('.')[0] in ['Wearing_course','Flush_expansion_joint']]
 # Lofted drive mesh stores vertices in module world basis and object transforms should survive import.
 def ray(x,y):
  ans=[]
  for o in oo:
   if o.name.split('.')[0] not in ['Wearing_course','Flush_expansion_joint']: continue
   inv=o.matrix_world.inverted();ok,hit,normal,idx=o.ray_cast(inv@Vector((x,y,20)),inv.to_3x3()@Vector((0,0,-1)))
   if ok: ans.append((o.matrix_world@hit).z)
  return max(ans) if ans else None
 probes={}
 for x in [.001,.126,.249,3.99,4.0,4.01,12,23.751,23.875,23.999]:
  probes[str(x)]=[ray(x,y) for y in [-4.49,0,4.49]]
 tri=[]
 for o in oo:
  o.data.calc_loop_triangles();tri.append(len(o.data.loop_triangles))
 rows[name]={'sha256':hashlib.sha256(open(f,'rb').read()).hexdigest(),'portal_bounds_n_ylo_yhi_zlo_zhi':bounds,'rays_world_z':probes,'objects':len(oo),'mesh_tris_max':max(tri),'mesh_tris_total':sum(tri),'alternate_bearing_meshes':sorted(o.name for o in oo if o.name.startswith('Alternate_Bearing')),'footing_min_z':min((round((o.matrix_world@v.co).z,6) for o in oo if o.name.startswith('Spread_footing') for v in o.data.vertices),default=None)}
 for o in set(b.context.scene.objects)-before:b.data.objects.remove(o,do_unlink=True)
sizes={}
for f in glob.glob(os.path.join(d,'*.png')):
 if not os.path.basename(f).startswith('preview_'):sizes[os.path.basename(f)]=list(b.data.images.load(f).size)
print('R5_EVIDENCE '+json.dumps({'modules':rows,'texture_dimensions':sizes},sort_keys=True))
def piece(name,delta):
 before=set(b.context.scene.objects)
 b.ops.import_scene.fbx(filepath=os.path.join(d,'flyover_'+name+'.fbx'))
 oo=set(b.context.scene.objects)-before
 for o in oo:
  if o.parent not in oo:o.location+=Vector(delta)
 return oo
left=piece('straight',(0,0,0));ramp=piece('ramp',(24,0,0));right=piece('high_landing',(48,0,0)); inserts=piece('portal_seam_insert',(24,0,8))|piece('portal_seam_insert',(48,0,10.4))
b.context.view_layer.update()
def combined(x,y):
 hits=[]
 for o in left|ramp|right|inserts:
  if o.type!='MESH' or o.name.split('.')[0] not in ['Wearing_course','Portal_Seam_Insert']:continue
  inv=o.matrix_world.inverted();ok,hit,_,_=o.ray_cast(inv@Vector((x,y,18)),inv.to_3x3()@Vector((0,0,-1)))
  if ok:hits.append((o.matrix_world@hit).z)
 return max(hits) if hits else None
print('R5_ASSEMBLED '+json.dumps({str(x):[combined(x,y) for y in [-4.49,0,4.49]] for base in [24,48] for dx in [-.24,-.051,-.049,-.01,-.001,0,.001,.01,.049,.051,.24] for x in [base+dx]}))
b.ops.mesh.primitive_plane_add(size=110,location=(36,0,-.001));s=b.context.scene;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True
s.world.color=(.27,.28,.26)
b.ops.object.light_add(type='AREA',location=(33,-15,27));b.context.object.data.energy=3500;b.context.object.data.size=14
b.ops.object.camera_add(location=(38,-27,27));cam=b.context.object;cam.rotation_euler=(Vector((37,0,8))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=66;s.camera=cam
s.render.resolution_x=1100;s.render.resolution_y=605;s.render.resolution_percentage=100;s.render.filepath=os.path.join(d,'qa_r5_actual_join.png');b.ops.render.render(write_still=True)

