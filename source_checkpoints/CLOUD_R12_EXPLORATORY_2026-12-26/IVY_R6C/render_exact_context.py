"""Future exact R6C actual context diagnostics, only after actual stage PASS and root slot. No edit/save."""
from pathlib import Path
import os,sys,hashlib,json,struct as st,zlib
P=Path(os.path.abspath(__file__)).parent;D=P.parent/'floorfall_cloud_r12_ivy_r6c_mixed_stage';E=P.parent/'floorfall_cloud_r12_facade_E2F'
def H(q):
 with q.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def plain(p):
 assert p.is_absolute() and '..' not in p.parts
 for q in (p,*p.parents):assert q.exists() and not q.is_symlink()
 return p
def png(p):
 data=plain(p).read_bytes();assert data[:8]==b'\x89PNG\r\n\x1a\n';i=8;chunks=0;idat=[];types=[]
 while i<len(data):
  assert i+12<=len(data);n,t=st.unpack_from('>I4s',data,i);assert i+12+n<=len(data)
  q=data[i+8:i+8+n];assert zlib.crc32(t+q)&0xffffffff==st.unpack_from('>I',data,i+8+n)[0];i+=12+n;chunks+=1;types.append(t)
  if t==b'IHDR':assert chunks==1 and st.unpack('>IIBBBBB',q)==(1920,1080,8,2,0,0,0)
  if t==b'IDAT':idat.append(q)
  if t==b'IEND':assert n==0;break
 assert i==len(data)and types[-1]==b'IEND'and types.count(b'IHDR')==types.count(b'IEND')==1 and idat
 de=zlib.decompressobj();raw=de.decompress(b''.join(idat))+de.flush();stride=5760;assert de.eof and not de.unused_data and not de.unconsumed_tail and len(raw)==1080*(stride+1)
 old=bytearray(stride);h=hashlib.sha256()
 for y in range(1080):
  f=raw[y*(stride+1)];r=bytearray(raw[y*(stride+1)+1:(y+1)*(stride+1)]);assert f in range(5)
  if f==1:
   for j in range(3,stride):r[j]=(r[j]+r[j-3])&255
  elif f==2:
   for j in range(stride):r[j]=(r[j]+old[j])&255
  elif f==3:
   for j in range(stride):r[j]=(r[j]+((r[j-3]if j>=3 else 0)+old[j])//2)&255
  elif f==4:
   for j in range(stride):
    a=r[j-3]if j>=3 else 0;b=old[j];c=old[j-3]if j>=3 else 0;predict=a+b-c;pa,pb,pc=abs(predict-a),abs(predict-b),abs(predict-c);r[j]=(r[j]+(a if pa<=pb and pa<=pc else b if pb<=pc else c))&255
  h.update(r);old=r
 return {'sha256':H(p),'bytes':len(data),'dimensions':[1920,1080],'png_crc_chunks':chunks,'full_decoded_rgb_sha256':h.hexdigest()}
old=plain(D/'R6C_ACTUAL_STAGE_RECEIPT.json');oldsha=os.environ['R6C_ACTUAL_STAGE_SHA256'];assert H(old)==oldsha
j=json.loads(old.read_text());assert j['state']=='ACTUAL_R6C_SAVED_COPY_SCOPED_GEOMETRY_MATERIAL_UV_HOST_CLIP_AND_NONHOST_BVH_NOT_NATIVE_NOT_ART' and j['no_render_performed'] and j['actual_no_camera_light_or_world_changes']
assert len(j['actual_all_611_face_material_slot_bindings'])==611 and len(j['actual_opaque_geometry_leaf_tangents'])==244 and len(j['actual_cast_map_bindings'])==69 and len(j['actual_material_role_graph_readback'])==4
assert all(q['actual_exact_F32_allowed_clip_ids_and_areas_match_pinned_source'] and not q['actual_unexpected_positive_area_interior_clips'] for q in j['actual_full_f32_own_host_triangle_prism_clips'].values())
model=plain(D/'R6C_ACTUAL_CONTEXT.blend');copy=plain(P/'R6C_EXACT_INPUT.blend');assert H(model)==H(copy)==j['saved_actual_context_sha256']
assert H(E/'facade_r12E2F.blend')==j['same_unchanged_input_sha256']=='9e37075f0a1d1fe2c552ffe329b315d2de936853a3b54aa407f24aa82d620efa'
for name in ('street_context.png','lower_context.png','upper_context.png','ACTUAL_CONTEXT_RENDER_RECEIPT.json'):
 assert not os.path.lexists(P/name)and not os.path.lexists(P/(name+'.frame.json'))
import bpy,numpy as np
assert bpy.app.version==(4,3,2) and Path(bpy.data.filepath)==copy
s=bpy.context.scene;bpy.context.view_layer.update();assert s.render.engine=='CYCLES' and s.cycles.device=='CPU' and s.cycles.samples==40 and not s.cycles.use_denoising and s.cycles.seed==0 and not s.cycles.use_animated_seed and s.render.threads_mode=='FIXED' and s.render.threads==4
assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage,s.render.image_settings.file_format,s.render.image_settings.color_mode,s.render.image_settings.color_depth)==(1920,1080,100,'PNG','RGB','8')
street=s.objects['Street eye'];assert np.max(np.abs(np.asarray(list(street.location))-[-6.85,-3.3,1.67]))<2e-6 and street.data.lens==27.;cameras=[('street_context.png',street)]
for role,name in [('near_shutter_damp_seam','lower_context.png'),('upper_l1_old_ivy_replacement','upper_context.png')]:
 q=j['actual_supplemental_camera_projection'][role];o=s.objects[q['name']];assert o.type=='CAMERA' and abs(o.data.lens-q['lens'])<1e-6 and np.max(np.abs(np.asarray([list(r)for r in o.matrix_world])-np.asarray(q['matrix'])))<2e-6;cameras.append((name,o))
# Actual saved model verified through byte-exact copy plus read-back current slot assignments.
for q in j['actual_all_611_face_material_slot_bindings']:
 o=s.objects[q['actual_object']];assert len(o.material_slots)==1 and o.material_slots[0].material.name==q['actual_material'] and len(o.data.polygons)==q['actual_face_count'] and all(p.material_index==0 for p in o.data.polygons)
frames={}
for name,cam in cameras:
 s.camera=cam;s.render.filepath=str(P/name);bpy.ops.render.render(write_still=True);ev=png(P/name);ev.update(camera=cam.name,matrix=[list(r)for r in cam.matrix_world],lens=cam.data.lens);frames[name]=ev
 with (P/(name+'.frame.json')).open('x')as f:json.dump(ev,f,indent=2)
assert H(old)==oldsha and H(copy)==H(model)==j['saved_actual_context_sha256'] and H(E/'facade_r12E2F.blend')==j['same_unchanged_input_sha256']
with (P/'ACTUAL_CONTEXT_RENDER_RECEIPT.json').open('x')as f:json.dump({'state':'ACTUAL_R6C_THREE_VIEW_DIAGNOSTIC_NOT_NATIVE_NOT_ART','exact_actual_stage_receipt_sha256':oldsha,'input_model_sha256':H(copy),'actual_frames':frames,'originals_unchanged':True,'actual_cpu4_samples40':True},f,indent=2)
