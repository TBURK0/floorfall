"""Distinct E3 exact-copy full-fit diagnostic camera far-clip correction only.
No geometry/material/light/world edits. Render only corrected diagnostic frame.
"""
from pathlib import Path
import hashlib,json,os,stat,struct as _png_struct,zlib,ast,time,sys
import numpy as np
R=Path(__file__).absolute().parent;BASE=R.parent;O=BASE/'floorfall_cloud_r12_facade_E3_macro_R1B';H=BASE/'floorfall_cloud_r12_facade_E2H_R1B'
def sha(q):
 with Path(q).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def plain(q):
 q=Path(q);assert q.resolve(strict=True)==q and stat.S_ISREG(os.lstat(q).st_mode)and not q.is_symlink(),q;return q
def verify(q,row):
 q=plain(q);assert sha(q)==row['sha256'] and q.stat().st_size==row['bytes'],q;return q
def read(q):return json.loads(plain(q).read_text())
def write(n,d):
 q=R/n;assert not os.path.lexists(q)
 with q.open('x')as f:json.dump(d,f,indent=2);f.flush();os.fsync(f.fileno())
P=read(R/'SOURCE_PLAN.json');assert P['state']=='SOURCE_ONLY_E3_EXACT_COPY_CAMERA_CLIP_CORRECTION_NOT_LAUNCHED'
assert all(p.resolve(strict=True)==p and stat.S_ISDIR(os.lstat(p).st_mode)and not p.is_symlink()for p in(R,*R.parents))
for n,row in P['inputs'].items():verify(BASE/n,row)
input_=verify(R/'E3_INPUT.blend',P['inputs']['floorfall_cloud_r12_facade_E3_macro_R1B/facade_r12E3_macro.blend'])
assert os.environ.get('FLOORFALL_E3CLIP_LOG')==str(R/'render_actual.log');plain(R/'render_actual.log')
for n in P['planned_outputs']+['facade_r12E3_fullfit_clip_corrected.blend1','facade_r12E3_fullfit_clip_corrected.blend2','facade_r12E3_fullfit_clip_corrected.blend@']:assert not os.path.lexists(R/n)
import bpy, math
from mathutils import Vector
assert bpy.app.version==(4,3,2)and Path(bpy.data.filepath)==input_
s=bpy.context.scene;bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get()
prior=read(O/'ACTUAL_MACRO_PREFLIGHT.json');final=read(O/'ACTUAL_E3_RECEIPT.json');decode=read(O/'INDEPENDENT_FRAME_DECODE_RECEIPT.json')
assert final['editable_sha256']==sha(input_) and final['preflight_sha256']==sha(O/'ACTUAL_MACRO_PREFLIGHT.json') and decode['actual_receipt_sha256']==sha(O/'ACTUAL_E3_RECEIPT.json')
assert final['frames']['WHOLE_FIT.png']['sha256']=='ebf7f057ae935c0709804d89b1669630899c47b93eb337f8e93cdf505ea6e04d'
def exact(n):o=s.objects.get(n);assert o and o.name==n;return o
def vec(v):return [float(x)for x in v]
def vals(a,b,t=2e-6):
 assert len(a)==len(b)and all(abs(x-y)<=t for x,y in zip(a,b)),(a,b)
# Prior exact digest functions independently loaded (only AST defs, not old builder execution).
tree=ast.parse((H/'retrofit_exact.py').read_text());needed={'vec','mat4','camera_state','val','node_graph','digest','material_state','obj_digest'}
nodes=[q for q in tree.body if isinstance(q,ast.FunctionDef)and q.name in needed];assert {q.name for q in nodes}==needed
exec(compile(ast.Module(body=nodes,type_ignores=[]),str(H/'retrofit_exact.py'),'exec'),globals())
cam=exact('E3 whole context full-fit');street=exact('Street eye');roof=exact('Actual rooftop macro silhouette');secondary=exact('Actual secondary court full macro')
assert s.camera==street and camera_state(cam)==prior['actual_new_full_fit_camera'] and cam.data.clip_end==150
assert camera_state(street)==prior['fixed_street_camera']and camera_state(roof)==prior['fixed_roof_camera']and camera_state(secondary)==prior['old_secondary_camera_preserved_not_rendered_this_round']
assert (s.render.engine,s.cycles.device,s.cycles.samples,s.cycles.use_denoising,s.cycles.max_bounces,s.cycles.diffuse_bounces,s.cycles.seed,s.cycles.use_animated_seed)==('CYCLES','CPU',40,False,8,4,0,False)
assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage,s.render.image_settings.file_format,s.render.image_settings.color_mode,s.render.image_settings.color_depth,s.render.threads_mode,s.render.threads)==(1920,1080,100,'PNG','RGB','8','FIXED',4)
assert s.view_settings.view_transform=='AgX'and s.view_settings.look=='AgX - Medium High Contrast'and abs(s.view_settings.exposure-.58)<2e-6
before={o.name:obj_digest(o)for o in s.objects if o.name!=cam.name};mat_before={m.name:digest(material_state(m))for m in bpy.data.materials};world_before=digest({'name':s.world.name,'graph':node_graph(s.world.node_tree)});cam_before=camera_state(cam)
E=cam.matrix_world.translation.copy();forward=(cam.matrix_world.to_quaternion()@Vector((0,0,-1))).normalized();right=cam.matrix_world.to_quaternion()@Vector((1,0,0));up=cam.matrix_world.to_quaternion()@Vector((0,1,0))
# Actual conservative bound of every renderable object, including evaluated modifier bounds, curves, fog and finite site bearing.
ranges=[];maxdepth=0.;maxradial=0.;mindepth=1e6;straddle=[];beyond=[]
for o in s.objects:
 if o.hide_render or o.type not in ('MESH','CURVE','SURFACE','FONT','META'):continue
 ev=o.evaluated_get(dep);bb=[ev.matrix_world@Vector(q)for q in ev.bound_box]
 ds=[(q-E).dot(forward)for q in bb];lo=min(ds);hi=max(ds);assert math.isfinite(lo)and math.isfinite(hi)
 row={'actual_object':o.name,'evaluated_world_camera_depth_bounds_m':[lo,hi]};ranges.append(row);maxdepth=max(maxdepth,hi);maxradial=max(maxradial,max((q-E).length for q in bb));mindepth=min(mindepth,lo)
 if lo<150<hi:straddle.append(row)
 elif lo>=150:beyond.append(row)
assert maxdepth>150 and len(straddle)>0 and len(beyond)>0
# Actual source-group semantic part resolution on evaluated identity grouped mesh polygon index.
group=read(BASE/'floorfall_cloud_r12_macro_megablock_source'/'GROUPED_PREFLIGHT_R4.json');chunks={q['actual_blender_object_name']:q for q in group['chunks']}
def direction(x,y):
 d=forward+((x+.5)/1920-.5)*36/28*right+(.5-(y+.5)/1080)*36/28*1080/1920*up
 return d.normalized()
def ray(x,y):
 d=direction(x,y);p=E.copy();end=p+d*300
 for k in range(16):
  remain=(end-p).dot(d)
  if remain<=0:return None
  hit,loc,n,idx,o,m=s.ray_cast(dep,p,d,distance=remain)
  if not hit:return None
  if o.name=='Physical deep street air volume':
   nt=o.data.materials[0].node_tree;out=nt.nodes.get('Material Output');assert not out.inputs['Surface'].is_linked and out.inputs['Volume'].is_linked
   p=loc+d*.005;continue
  depth=(loc-E).dot(forward);r={'object':o.name,'actual_face_index':idx,'actual_hit_world_m':vec(loc),'actual_camera_depth_m':depth,'actual_camera_distance_m':(loc-E).length,'within_old_clip':depth<=150}
  if o.name in chunks:
   c=chunks[o.name];cand=[z for z in c['semantic_components']if z['first_triangle']<=idx<z['first_triangle']+z['triangle_count']]
   assert len(cand)==1;r['source_part_id']=cand[0]['part_id'];r['source_part_name']=cand[0]['source_name']
  return r
 raise AssertionError('ray unresolved through volume-only host')
samples=[]
for x,y in [(1309,314),(1300,304),(1320,306),(1310,331),(1341,308),(950,390),(970,380),(991,395),(1008,397),(1020,406)]+[(x,y)for x in range(1284,1354,7)for y in range(286,370,7)]:
 samples.append({'pixel':[x,y],'actual_first_geometry':ray(x,y)})
far=[q for q in samples if q['pixel'][:1]and q['pixel'][0]>=1280 and q['actual_first_geometry']and q['actual_first_geometry']['object'].startswith('DistalTallCompound')]
middle=[q for q in samples if q['pixel'][0]<1100 and q['actual_first_geometry']]
assert any(q['actual_first_geometry']['within_old_clip']for q in far) and any(not q['actual_first_geometry']['within_old_clip']for q in far),(len(far),'far wedge actual hit depth straddle')
assert any(q['actual_first_geometry']['within_old_clip']for q in middle) and any(not q['actual_first_geometry']['within_old_clip']for q in middle)
# Only diagnostic camera far plane changes. Conservative max from all evaluated object bounds +20m margin, minimum 220m.
clip=max(220.,float(math.ceil(max(maxdepth,maxradial)+20.)))
assert clip-maxdepth>=20 and clip-maxradial>=20 and clip>cam.data.clip_end
cam.data.clip_end=clip;bpy.context.view_layer.update()
now=camera_state(cam);assert {k:v for k,v in now.items()if k!='clip_end'}=={k:v for k,v in cam_before.items()if k!='clip_end'}
assert now['clip_end']==clip
assert before=={o.name:obj_digest(o)for o in s.objects if o.name!=cam.name}and mat_before=={m.name:digest(material_state(m))for m in bpy.data.materials}
assert digest({'name':s.world.name,'graph':node_graph(s.world.node_tree)})==world_before
assert camera_state(street)==prior['fixed_street_camera']and camera_state(roof)==prior['fixed_roof_camera']and camera_state(secondary)==prior['old_secondary_camera_preserved_not_rendered_this_round']
pre={'state':'ACTUAL_EXACT_E3_CAMERA_FAR_CLIP_CORRECTION_PRE_RENDER_NOT_NATIVE_NOT_ART','input_exact_sha256':sha(input_),'original_flawed_whole_fit_sha256':final['frames']['WHOLE_FIT.png']['sha256'],'old_camera':cam_before,'corrected_camera':now,'actual_renderable_object_bounds_count':len(ranges),'actual_conservative_camera_depth_range_m':[mindepth,maxdepth],'actual_old_clip_straddling_objects':straddle,'actual_old_clip_beyond_objects':beyond,'actual_clip_depth_margin_m':clip-maxdepth,'actual_conservative_maximum_radial_bound_m':maxradial,'actual_clip_radial_margin_m':clip-maxradial,'actual_ray_localization_samples':samples,'actual_retained_object_digest':digest(before),'actual_retained_material_digest':digest(mat_before),'actual_retained_world_digest':world_before,'scope':'Only full-fit camera far clip changed; all geometry, material, original cameras, light and world retained. Ray identities/depth actual evaluated scene; corrected visible outcome independent PNG review pending. No AAA/native claim.'}
write('ACTUAL_CLIP_PREFLIGHT.json',pre)
# Keep default open editable camera as Street eye, save only new full-fit clip state.
s.camera=street;save=R/'facade_r12E3_fullfit_clip_corrected.blend';assert not os.path.lexists(save);bpy.ops.wm.save_as_mainfile(filepath=str(save));plain(save);saved=sha(save)
print('ACTUAL_E3_CLIP_CORRECTION_MODEL_SAVED',saved,'depth max',maxdepth,'clip',clip,'old straddle',len(straddle),'old beyond',len(beyond),flush=True)
def png(q):
 b=plain(q).read_bytes();assert b[:8]==b'\x89PNG\r\n\x1a\n';o=8;c=0;types=[]
 while o<len(b):
  k=_png_struct.unpack('>I',b[o:o+4])[0];t=b[o+4:o+8];v=b[o+8:o+8+k];assert len(v)==k and zlib.crc32(t+v)==_png_struct.unpack('>I',b[o+8+k:o+12+k])[0]
  if c==0:assert t==b'IHDR' and _png_struct.unpack('>II',v[:8])==(1920,1080)and v[8:10]==bytes((8,2))
  o+=12+k;c+=1;types.append(t)
 assert o==len(b)and types[-1]==b'IEND'and b'IDAT'in types
 return {'sha256':sha(q),'bytes':len(b),'crc_chunks':c,'dimensions':[1920,1080],'mode':'RGB8'}
s.camera=cam;out=R/'WHOLE_FIT_CORRECTED.png';assert not os.path.lexists(out);s.render.filepath=str(out);t=time.perf_counter();bpy.ops.render.render(write_still=True);fr=png(out);fr.update(camera=cam.name,elapsed_seconds=time.perf_counter()-t)
write('WHOLE_FIT_CORRECTED.png.frame.json',fr)
for n,row in P['inputs'].items():verify(BASE/n,row)
assert sha(input_)==final['editable_sha256']and sha(save)==saved
write('ACTUAL_CLIP_FINAL_RECEIPT.json',{'state':'ACTUAL_E3_FULLFIT_CAMERA_CLIP_CORRECTED_NOT_NATIVE_NOT_ART','preflight_sha256':sha(R/'ACTUAL_CLIP_PREFLIGHT.json'),'editable_sha256':saved,'frame':fr,'original_E3_unchanged':True})
print('ACTUAL_E3_CLIP_CORRECTION_COMPLETED',fr,flush=True)
