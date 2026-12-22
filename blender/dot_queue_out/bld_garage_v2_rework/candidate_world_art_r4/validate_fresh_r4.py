import bpy,json,hashlib,math
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent/'review_outputs'
files=[P/'garage_shell_r4.fbx',P/'garage_interior_r4.fbx']
assert not (P/'fresh_reimport_r4.json').exists()
scene=bpy.context.scene
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
roles={}
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for f in files:
 prior=set(scene.objects)
 bpy.ops.import_scene.fbx(filepath=str(f),use_manual_orientation=False)
 imported=set(scene.objects)-prior
 keys={}
 for o in imported:
  if o.type!='MESH':continue
  o.data.calc_loop_triangles()
  keys[o.name]=len(o.data.loop_triangles)
 roles[f.stem]={'sha256':digest(f),'mesh_count':len(keys),'max_mesh_triangles':max(keys.values()),'total_triangles':sum(keys.values()),'role_samples':sorted(keys)[:24]}
assert all(v['mesh_count']>0 for v in roles.values())
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
meshes=[o for o in scene.objects if o.type=='MESH']
world=[o.matrix_world@Vector(c) for o in meshes for c in o.bound_box]
bounds=[[round(fn(p[i] for p in world),4) for i in range(3)] for fn in (min,max)]
maps={}
for i in bpy.data.images:
 if i.source!='FILE':continue
 p=Path(bpy.path.abspath(i.filepath,library=i.library))
 # FBX uses relative asset path; report path existence as imported rather than relocating.
 maps[i.name]={'file':str(p),'actual_dimensions':list(i.size),'exists':p.is_file(),'within_export_textures':p.parent.resolve()==(P/'textures').resolve(),'hash':digest(p) if p.is_file() else None}
def ray(pos,direction,maxdist=12):
 r=scene.ray_cast(dg,Vector(pos),Vector(direction),distance=maxdist)
 return [r[4].name,[round(t,4) for t in r[1]]] if r[0] else None
def zhit(h):return h[1][2] if h else None
step=[]
for i in range(22):
 z0=(i+1)*3.8/22;y=13.66+.265*i
 for x in (16.22,16.55,16.88):
  foot=ray((x,y,z0+.06),(0,0,-1),.20)
  top=ray((x,y,z0+.04),(0,0,1),2.10)
  body=[]
  # Forward slices avoid foot-level rise, then sample torso and head.
  for h in (.32,.83,1.33,1.87):
   u=ray((x,y-.10,z0+h),(0,1,0),.20)
   if u:body.append(u)
  step.append({'i':i,'x':x,'foot':foot,'upper_2p1m_sweep':top,'body_forward_20cm':body})
pit=[]
for x in (13.18,13.55,13.90):
 for y in (13.5,14.75,15.85,16.56):pit.append(ray((x,y,.18),(0,0,-1)))
gate=[ray((x,12.7,z),(0,1,0),.75) for x in (13.26,13.54,13.82) for z in (.47,1.02)]
ramp=[]
for y in (1.90,2.25,3,5,8,11,13,15,16.92,17.06):
 for x in (19.45,20.45,21.45):
  h=ray((x,y,4.25),(0,0,-1),4.4)
  expected=max(0,min(3.8,(y-1.87)*3.8/(17-1.87)))
  ramp.append({'xy':(x,y),'actual':h,'nominal_m':round(expected,4),'error_m':round(zhit(h)-expected,4) if h else None})
grade=[ray((x,y,.20),(0,0,-1),.35) for x in (14.58,15.11,22.75) for y in (13.5,14.75,15.85,16.56)]
flags={'every_step_supported':all(v['foot'] and 'Interior_Caged_Stair_Tread' in v['foot'][0] for v in step),'body_and_top_no_hit':all(not v['upper_2p1m_sweep'] and not v['body_forward_20cm'] for v in step),'pit_bottom_all':all(h and zhit(h)<-1.5 for h in pit),'closed_gate_all':all(h and 'SouthGate' in h[0] for h in gate),'ramp_top_all_within_4cm':all(v['error_m'] is not None and abs(v['error_m'])<.04 for v in ramp),'grade_all':all(h and abs(zhit(h))<.04 for h in grade),'maps_all_found_2k':len(maps)==9 and all(v['exists'] and v['actual_dimensions']==[2048,2048] for v in maps.values())}
receipt={'mode':'fresh shell and interior FBX import, original .blend not loaded; sample tests only, no player runtime','scene_world_bounds_xyz':bounds,'native_sha256':digest(P.parent/'garage_body_r4.blend'),'sources':roles,'maps':maps,'checks':flags,'steps':step,'pit':pit,'gate':gate,'ramp':ramp,'grade':grade}
(P/'fresh_reimport_r4.json').write_text(json.dumps(receipt,indent=2))
print(json.dumps({'checks':flags,'bounds':bounds,'roles':roles,'receipt_sha256':digest(P/'fresh_reimport_r4.json')}))

