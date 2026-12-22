"""Parking Structure exact paired-FBX PASS native review, 10 full1920 views. No native save."""
import hashlib,json,sys
from pathlib import Path
p=Path(__file__).resolve().parent;old=p.parent/'candidate_underpass_terrace_r2_exact'
pins={'parking_structure_shell.fbx':'74186710d1d0b966179e80cd38464e51ff08d1f503f21d49dc8b21dbe3ee4ec2','parking_structure_interior.fbx':'721044179cf1c15005fdd34c8319d26042ee8d4acd01487ffae98f1ec9ea641b','parking_structure_master.blend':'2a859533dac93777e3c5bd3c1534d786e10c32e24f480955f7d5defe62465bc5','manifest.json':'335aa9261fec2791023dda09bd149acf33d586c7d0b853f758d2969a2b5a2b24','QA_INDEPENDENT.json':'9026cda57fe95acbccbb02c0e97316d451a1ab42312fde04a41116ca7f03b51d'}
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
for n,h in pins.items():assert sha(p/n)==h,n
m=json.loads((p/'manifest.json').read_text());q=json.loads((p/'QA_INDEPENDENT.json').read_text());assert q['grade']=='PASS' and not q['route_fails'] and not q['geometry_degenerate_count'] and not q['uv_degenerate_count']
prior=json.loads((old/'QA_INDEPENDENT.json').read_text());assert sha(old/'QA_INDEPENDENT.json')=='01cfc53ec43a37e07b851ea457d397edddcdfc6c91910c771520fc73c28b1af7'
maps={fn:v['sha256'] for row in prior['bindings'].values() for fn,v in row.items()}
for fn,h in maps.items():assert sha(old/fn)==h,fn
for a,r in m['source_alpha_receipt'].items():assert sha(p/r['file'])==r['sha256'] and sha(p.parents[2]/r['source'])==r['source_sha256'];maps[r['file']]=r['sha256']
original=p.parent/'candidate_underpass_terrace_r2_blockout_metric_fix'/'build_underpass_terrace_r2_metric_fix.py';assert sha(original)=='ac727927574b0a15d79b4296d534d867e183435667e531d3c2886c12ea2b7f05'
if '--source-check' in sys.argv:print('Parking exact geometry/QA/map/original-camera pins PASS')
else:
 assert '--execute-reviewed-exact-native-render' in sys.argv
 import bpy,math
 from mathutils import Vector
 from mathutils.bvhtree import BVHTree
 bpy.ops.wm.open_mainfile(filepath=str(p/'parking_structure_master.blend'));s=bpy.context.scene
 groups={k:list(bpy.data.collections[v].objects) for k,v in {'shell':'EXPORT_SHELL','interior':'EXPORT_INTERIOR','stage':'REVIEW_CONTEXT_NOT_EXPORTED'}.items()}
 core=groups['shell']+groups['interior'];assert len(core)==2195
 # Every actual native bound map path is still the pinned existing source or one of two exact alpha files.
 checked={}
 for o in core+groups['stage']:
  if o.type!='MESH':continue
  for mat in o.data.materials:
   if not mat or not mat.node_tree:continue
   nt=mat.node_tree;seen=set()
   def visit(node):
    if node in seen:return
    seen.add(node)
    for ip in node.inputs:
     for l in ip.links:visit(l.from_node)
   for node in nt.nodes:
    if node.type=='OUTPUT_MATERIAL':visit(node)
   for n in seen:
    if n.type!='TEX_IMAGE' or not n.image:continue
    f=Path(bpy.path.abspath(n.image.filepath)).resolve()
    if f not in checked:
     assert f.name in maps and f.is_file() and sha(f)==maps[f.name],(mat.name,f)
     checked[f]=maps[f.name]
 print('Exact native actual texture paths',len(checked),flush=True)
 # Physical camera aim evidence. Correct two original views without altering model.
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();vs=[];fs=[];owners=[]
 for o in core:
  ev=o.evaluated_get(dg);me=ev.to_mesh();i=len(vs);vs.extend(ev.matrix_world@v.co for v in me.vertices)
  for f in me.polygons:fs.append([i+j for j in f.vertices]);owners.append(o.name)
  ev.to_mesh_clear()
 tree=BVHTree.FromPolygons(vs,fs)
 def ray(a,b,dist):
  h,n,i,d=tree.ray_cast(Vector(a),Vector(b),dist);return (h,owners[i]) if h is not None else (None,None)
 def midpoint(o,z=None):
  pts=[o.matrix_world@v.co for v in o.data.vertices];lo=[min(pt[i] for pt in pts) for i in range(3)];hi=[max(pt[i] for pt in pts) for i in range(3)]
  return [(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,z if z is not None else (lo[2]+hi[2])/2]
 def select_view(name,orig,target,origins,expected_floor,accept):
  records=[]
  for loc in origins:
   floor,fo=ray(loc,(0,0,-1),2.2);d=Vector(target)-Vector(loc);hit,owner=ray(loc,d.normalized(),d.length+.25)
   records.append({'location':loc,'floor':list(floor) if floor is not None else None,'floor_owner':fo,'target':target,'first_hit':list(hit) if hit is not None else None,'hit_owner':owner})
   if floor is not None and abs(floor.z-expected_floor)<.08 and owner is not None and accept(owner):
    return (loc,target),{'name':name,'actual_visible':True,'selected':records[-1],'attempts':records}
  return orig,{'name':name,'actual_visible':False,'attempts':records,'note':'Original valid review camera retained because focal object not directly visible'}
 cab=bpy.data.objects['CC0_P016_00_utility_box_02']
 cabinet_target=midpoint(cab)
 top,top_evidence=select_view('top_deck',((1.7,11.8,9.35),(-5,-9,8.92)),cabinet_target,[(-12.65,3,9.25),(-12.65,5,9.25),(-11.7,0,9.25)],7.6,lambda n:n==cab.name)
 desk=[o for o in core if 'metal_office_desk' in o.name];assert desk
 pts=[o.matrix_world@v.co for o in desk for v in o.data.vertices];lo=[min(pt[i] for pt in pts) for i in range(3)];hi=[max(pt[i] for pt in pts) for i in range(3)]
 desk_target=[(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,hi[2]-.015]
 service,service_evidence=select_view('service_room',((-13.8,-13.05,1.66),(-14.27,-16.85,1.05)),desk_target,[(-13.8,-13.55,1.66),(-12.75,-13.55,1.66),(-12.75,-15.5,1.66)],0.,lambda n:'metal_office_desk' in n or 'clipboard' in n)
 print('Parking camera actual subject evidence',top_evidence,service_evidence,flush=True)
 # Rebuild ONLY non-exported original review-light rig, no edit to stored native geometry/materials.
 s.world=bpy.data.worlds.new('Green-grey overcast street');s.world.use_nodes=True;bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.28,.35,.35,1);bg.inputs[1].default_value=.53
 def light(n,l,t,e,w,c):
  d=bpy.data.lights.new(n,'AREA');d.energy=e;d.size=w;d.color=c;o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=l;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
 light('Sky-directed exterior overcast daylight',(-10,-30,29),(0,-18,5.1),15000,13,(.83,.95,1))
 for a in m['lights']:
  x,y,z=a['position_m'];light(a['name'],(x,y,z-.09),a['aim_m'],300,.42,(1,.88,.60))
 # Original R2 isolated review-only pad (not game mesh), added only to in-memory review setup.
 bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,-.32));pad=bpy.context.object;pad.name='REVIEW isolated ground display only';pad.scale=(48,48,.15);pad.data.materials.append(bpy.data.materials['Cement stained poured panels'])
 bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam;s.render.engine='BLENDER_EEVEE';s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.view_settings.exposure=.04
 views=[('street_eye',(-18.4,-27.0,1.68),(5.4,-23.0,4.7),31,False),('wide',(52,-46,26),(0,0,6.0),32,True),('ramp_facade',(32,10,8),(15,-4,6.5),30,True),('ground_aisle',(-.25,-17.8,1.65),(6.4,-8.6,1.70),28,False),('ramp_lower',(13.05,-15.4,1.7),(13.05,5.5,4.1),29,False),('ramp_upper',(19.27,15.4,5.45),(19.27,-4.5,7.3),27,False),('stairs',(-18.15,-6.6,1.65),(-17.23,-2.5,2.03),28,False),('service_room',service[0],service[1],28,False),('top_deck',top[0],top[1],28,False),('roof',(33,-31,27),(-4,2,10.0),28,True)]
 for n,l,t,f,iso in views:
  for o in groups['stage']:o.hide_render=iso
  pad.hide_render=not iso
  cam.location=l;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=f
  s.render.filepath=str(p/('preview_r3_exact_'+n+'.png'));bpy.ops.render.render(write_still=True)
 (p/'REVIEW_CAMERA_EVIDENCE.json').write_text(json.dumps({'source_original_camera_sha256':sha(original),'actual_views':views,'actual_focus':[top_evidence,service_evidence],'native_sha256':pins['parking_structure_master.blend'],'qa_sha256':pins['QA_INDEPENDENT.json'],'verified_native_live_texture_count':len(checked)},indent=2))
 print('Ten 1920 exact-native review frames; no save',flush=True)

