"""R7 early art diagnostic, source geometry and genuine existing true1K maps. NOT NATIVE/NOT AAA; no export. Strict native review remains future."""
import sys,os,json,math,hashlib,struct,collections,itertools,shutil,gc,numpy as np,bpy
from pathlib import Path
from mathutils import Vector
# Check literal paths before resolution or output. No source or prior attempt is writable here.
def lexical_local(raw):
 raw=os.fspath(raw);assert not any(q in ('.','..')for q in raw.replace(chr(92),'/').split('/')),(raw,'dot path alias')
 return Path(raw)
def plain_local(raw,folder=False):
 p=lexical_local(raw);assert p.is_absolute()
 for q in [p,*p.parents]:
  st=q.lstat();assert not q.is_symlink() and not getattr(st,'st_file_attributes',0)&0x400,(q,'redirected path')
  assert q.is_dir() if q!=p or folder else q.is_file(),q
 assert p.resolve()==p,(p,'resolved alias')
 return p
def fresh_local(raw):
 p=lexical_local(raw);assert p.is_absolute() and p.parent==plain_local(p.parent,True) and not os.path.lexists(p)
 return p
THIS=plain_local(lexical_local(__file__).absolute());OUT=plain_local(THIS.parent,True);P=plain_local(OUT.parent/'candidate_facade_alley_r6c_urban_depth_source',True);OLD_DIAG=plain_local(OUT.parent/'candidate_facade_alley_r6c_diag_1k_source',True);sys.dont_write_bytecode=True;sys.path.insert(0,str(P));sys.path.insert(0,str(OUT))
A8=plain_local(OUT,True);sys.path.insert(0,str(A8))
import design_r9_live_street_draft_r1c as D
import r9_existing_maps_and_meshes as E8
import chunk_urban_depth as C
import re
from durable import json_atomic as original_json_atomic,bytes_atomic,sync,frame_commit as original_frame_commit
from integrity import image,h,file_rec
from strict_portability import plain_file,actual_fbx_basis
def json_atomic(p,b):
 fresh_local(p);fresh_local(p.with_name(p.name+'.pending'));original_json_atomic(p,b);plain_local(p)
def frame_commit(pending,out,dim):
 plain_local(pending);fresh_local(out);r=original_frame_commit(pending,out,dim);plain_local(out);return r
ROOT=P.parents[3];PLAN=json.loads((P/'MATERIAL_SOURCE_PLAN.json').read_text());R=json.loads((P/'NATIVE_RUNNER_PLAN.json').read_text());DR=json.loads((OLD_DIAG/'DIAG_SOURCE_PLAN.json').read_text());review=True
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==2 and args[0]=='--facade-r9-overcast-B-early-true1k';BP=plain_local(OUT/'R9_B_SOURCE_PLAN.json');assert h(BP)==args[1];B_DATA=json.loads(BP.read_bytes());assert B_DATA['state']=='R9_B_EARLY_ART_SOURCE_ONLY_NOT_NATIVE_NOT_AAA'and B_DATA['script_sha256']==h(THIS)
RP=plain_local(A8/'R9_EARLY_ART_PLAN.json');assert h(RP)==B_DATA['exact_R9_source_plan_sha256'];RP_DATA=json.loads(RP.read_bytes());assert RP_DATA['state']=='R9_EARLY_ART_SOURCE_ONLY_NOT_NATIVE_NOT_AAA'and RP_DATA['script_sha256']==h(THIS) and RP_DATA['design_sha256']==h(A8/'design_r9_live_street_draft_r1c.py')
assert RP_DATA['frozen_r6_native_sha256']==h(P/'ACTUAL_NATIVE.json') and RP_DATA['frozen_r6_pixel_sha256']==h(P/'ACTUAL_PIXELS.json') and RP_DATA['frozen_r6_diag_plan_sha256']==h(OLD_DIAG/'DIAG_SOURCE_PLAN.json')
import importlib.util
for name,row in B_DATA['B_pins'].items():
 f=plain_local(ROOT/lexical_local(name));assert f.is_relative_to(ROOT) and file_rec(f)==row,name
PROBE_RUN=plain_local(ROOT/B_DATA['probe_run_path']);PROBE_DATA=json.loads(PROBE_RUN.read_bytes());assert h(PROBE_RUN)==B_DATA['probe_run_sha256'] and PROBE_DATA['state']=='ACTUAL_STANDALONE_CPU_OVERCAST_DIRECTION_PROBE_ONLY'and PROBE_DATA['actual_direction_sign']==-1 and PROBE_DATA['actual_cpu_only_configured'] and PROBE_DATA['all_source_pins_pre_post_exact']
PROBE_RECEIPT=plain_local(PROBE_RUN.parent/'ACTUAL_SKY_PROBE.json');assert h(PROBE_RECEIPT)==PROBE_DATA['probe_receipt_sha256']==B_DATA['probe_receipt_sha256']
HELPER=plain_local(ROOT/B_DATA['overcast_helper_path']);assert h(HELPER)==PROBE_DATA['helper_sha256']==B_DATA['overcast_helper_sha256'];spec=importlib.util.spec_from_file_location('r8_B_exact_sky',str(HELPER));OVERCAST=importlib.util.module_from_spec(spec);spec.loader.exec_module(OVERCAST)
R7_B_FRAME=plain_local(ROOT/B_DATA['verified_R7_B_forward_frame_path']);R7_B_PNG=plain_local(R7_B_FRAME.with_name(R7_B_FRAME.name.replace('.frame.json','.png')));R7_B=json.loads(R7_B_FRAME.read_bytes());assert file_rec(R7_B_PNG)=={k:R7_B[k]for k in ('sha256','bytes')} and image(R7_B_PNG)=={'dimensions':[1920,1080],'bit_depth':8,'color_type':2,'all_png_crc':True}
ALIASES=DR['inherited_read_only_alias_canonicalization']
assert len(ALIASES)==3 and set(ALIASES)=={n for n in R['pins'] if '..'in n.split('/')}=={n for n in PLAN['pins'] if '..'in n.split('/')}
def read_pin(name,v,base,allow_alias=False):
 if name in ALIASES:
  assert allow_alias and base==ROOT and ALIASES[name]['record']==v
  name=ALIASES[name]['canonical_repo_path'];assert DR['pins'][name]==v
 candidate=plain_local(base/lexical_local(name));assert candidate.is_relative_to(base) and file_rec(candidate)==v,name
for n,v in DR['pins'].items():read_pin(n,v,ROOT)
for n,v in R['pins'].items():read_pin(n,v,ROOT,True)
for n,v in R['candidate_pins'].items():read_pin(n,v,P)
# Source draft only, no production native geometry or FBX proof claimed. Preserve all inherited read-only pins.
for path,row in RP_DATA['additional_source_pins'].items():read_pin(path,row,ROOT)
assert h(A8/'r9_existing_maps_and_meshes.py')==RP_DATA['extra_helper_sha256']
physical,old,retained,removed,layout,base,changed,removed_r8,allowed,newroutes,newmarkers,context=D.make();draft=D.sanity(physical,base,changed,removed_r8,allowed,newroutes,layout)
assert draft['state']=='R9_SOURCE_DRAFT_AABB_SANITY_NOT_NATIVE_NOT_AAA' and not draft['unresolved_new_AABB_overlap_candidates'] and all(not t[1]for t in draft['route_positive_AABB_hits']),draft
assert draft==RP_DATA['exact_source_sanity_summary'] and context==RP_DATA['source_context']
# Group all changed non-atlas regular metric families without welding. Exact per-part restored geometry.
oldkey=C.key
def early_key(n,q,retained):
 if n in retained or 'metric_UV_phase' in q or q['role'] in ('WaterPuddle','glow_a') or 'atlas_uv'in q:return None
 m=re.match(r'^((?:West|East)(?:Terminal|TurnNorth|TurnSouth|FarNorth|FarSouth))_(front|back|left|right|floorplate)_(\d+)',n)
 if m:return(m[1],'L'+m[3],q['role'])
 m=re.match(r'^((?:West|East)(?:Terminal|TurnNorth|TurnSouth|FarNorth|FarSouth))_roof_',n)
 if m:return(m[1],'Roof',q['role'])
 return oldkey(n,q,retained)
C.key=early_key;source,members=C.group(physical,retained);chunkproof=C.proof(physical,retained,source,members);assert chunkproof['all_physical_part_identity_roundtrip_exact'] and chunkproof['max_chunk_triangles']<17000
roles=PLAN['pbr'];assert set(roles)|E8.EXTRA==set(q['role']for q in source.values()) and len(roles)==13
for name,pin in PLAN['pins'].items():read_pin(name,pin,ROOT,True)
uv_name=lambda role: 'SourceAtlasPBR' if role=='Shutter' else 'MetricPBR';channels={'albedo':'Base Color','normal_gl':'Normal','roughness':'Roughness','metalness':'Metallic'};NATIVE=P/'ACTUAL_NATIVE.json';PIX=P/'ACTUAL_PIXELS.json';PORT=P/'portable';REVIEW=OUT/'OVERCAST_B_EARLY_ART_DIAGNOSTIC';prior=json.loads(NATIVE.read_bytes());bound={'native_pixel_sha256':RP_DATA['frozen_r6_pixel_sha256']};assert prior['state']=='ACTUAL_NATIVE_PORTABLE_PASS_NOT_ART' and not os.path.lexists(REVIEW)
def source_file(role,channel,res):return ROOT/roles[role]['maps'][channel]['2k'if res==2048 else '1024']
def tex_name(role,channel):return f'{role}_{channel}_2048.png'
def decode(path,size):
 assert size==1024
 im=bpy.data.images.load(str(path),check_existing=False)
 try:
  assert im.source=='FILE' and im.packed_file is None and list(im.size)==[size,size];im.colorspace_settings.name='Non-Color';a=np.empty(size*size*4,np.float32);im.pixels.foreach_get(a);return a.reshape(size,size,4)[::-1]
 finally:bpy.data.images.remove(im)
def norm(x):
 n=np.linalg.norm(x,axis=-1,keepdims=True);assert n.min()>1e-8;return x/n

def pixels_1k_only():
 assert h(PIX)==prior['actual_pixel_proof_sha256']==bound['native_pixel_sha256'];original=json.loads(PIX.read_text());out={}
 for role in roles:
  for c in channels:
   key=f'{role}/{c}';old=original[key];f=source_file(role,c,1024)
   assert file_rec(source_file(role,c,2048))==old['actual_2k']
   assert file_rec(f)==old['actual_1k'] and image(f)==old['actual_1k_png'] and old['actual_true_1k_independent_max_error']<2e-5
   assert old['actual_1k_png']['dimensions']==[1024,1024] and old['actual_1k_png']['bit_depth']==16
   b=decode(f,1024);bh=hashlib.sha256()
   for y in range(0,1024,8):
    z=b[y:y+8,:,:3].astype(np.float64)
    if c in ('roughness','metalness'):assert np.array_equal(z[:,:,0],z[:,:,1]) and np.array_equal(z[:,:,0],z[:,:,2])
    bh.update(np.rint(z*65535).astype('<u2').tobytes())
   assert bh.hexdigest()==old['actual_1k_top_first_rgb16_sha'];del b
   out[key]={'actual_1k':old['actual_1k'],'actual_1k_top_first_rgb16_sha':bh.hexdigest(),'sealed_prior_2k_parent':old['actual_2k'],'sealed_prior_reduction_max_error':old['actual_true_1k_independent_max_error'],'no_2k_decode_here':True}
 assert len(out)==52;return out
one_k_pixels=pixels_1k_only();gc.collect()


def reset():
 bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1.;s.render.engine='CYCLES';s.cycles.device='CPU';return s

def actual_links(mat,role,res,imported=False):
 assert mat.name==role if imported else (mat.name in (role,role+str(res)) or (role=='glow_a' and mat.name=='glow_a_R6_owned_review') or (role=='WaterPuddle' and mat.name=='WaterPuddle_R6_optical_review')); bs=[n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'];assert len(bs)==1;bs=bs[0];out={}
 for c,slot in channels.items():
  ll=bs.inputs[slot].links;assert len(ll)==1;tx=ll[0].from_node;normal_strength=None
  if c=='normal_gl':
   assert tx.type=='NORMAL_MAP' and tx.space=='TANGENT' and len(tx.inputs['Color'].links)==1;normal_strength=float(tx.inputs['Strength'].default_value)
   assert f32((normal_strength,))==f32((roles[role]['normal_strength'],)),(role,res,imported,normal_strength,'actual nonunit normal-strength mismatch, fail closed')
   assert ll[0].from_socket.name=='Normal'
   ll2=tx.inputs['Color'].links[0];assert ll2.from_socket.name=='Color'
   tx=ll2.from_node
  else:assert ll[0].from_socket.name=='Color'
  assert tx.type=='TEX_IMAGE' and tx.image.source=='FILE' and tx.image.packed_file is None;im=tx.image;raw=im.filepath;expanded=bpy.path.abspath(raw,library=im.library);f=plain_file(raw,expanded,PORT if imported else ROOT);original=source_file(role,c,res)
  if imported:assert f==plain_file(str(PORT/'facade.fbm'/tex_name(role,c)),str(PORT/'facade.fbm'/tex_name(role,c)),PORT)
  else:assert f==plain_file(str(original),str(original),ROOT) or (res==2048 and f==plain_file(str(PORT/tex_name(role,c)),str(PORT/tex_name(role,c)),PORT))
  assert file_rec(f)==file_rec(original) and list(im.size)==[res,res] and im.colorspace_settings.name==('sRGB'if c=='albedo'else 'Non-Color')
  if tx.inputs['Vector'].is_linked:assert len(tx.inputs['Vector'].links)==1 and tx.inputs['Vector'].links[0].from_node.type=='UVMAP'and tx.inputs['Vector'].links[0].from_node.uv_map==uv_name(role)
  else:assert imported
  out[c]={'actual_socket':slot,'actual_file':str(f.relative_to(ROOT)).replace('\\','/'),'sha256':h(f),'bytes':f.stat().st_size,'dimensions':list(im.size),'actual_colorspace':im.colorspace_settings.name,'actual_normal_strength':normal_strength,'required_runtime_normal_strength':roles[role]['normal_strength']if c=='normal_gl'else None,'actual_imported_strength_exact':None if normal_strength is None else f32((normal_strength,))==f32((roles[role]['normal_strength'],)), 'actual_from_socket':ll[0].from_socket.name, 'actual_image_output_socket':'Color', 'actual_uv_role':uv_name(role)}
 return out

MEMORY_RELEASE=[]
def release_file_buffer(im,expected,source_expected,colorspace,res,stage,check_size=False):
 # CPU native only. Official Blender 5.2 Image.buffers_free releases cached file image buffer;
 # no image deletion, packing, conversion or path/name/role/UV/node change. Exact source and fresh link proofs retained.
 assert not review and im.source=='FILE' and im.packed_file is None and not im.is_dirty and callable(im.buffers_free)
 raw=im.filepath;expanded=bpy.path.abspath(raw,library=im.library);expected=Path(expected);base=PORT if expected.is_relative_to(PORT) else ROOT
 actual=plain_file(raw,expanded,base);assert actual==plain_file(str(expected),str(expected),base) and file_rec(actual)==file_rec(source_expected) and im.colorspace_settings.name==colorspace
 if check_size:assert list(im.size)==[res,res]
 meta=(im.as_pointer(),im.name,im.filepath,im.colorspace_settings.name,im.source,im.packed_file is None,im.is_dirty);had=bool(im.has_data);im.buffers_free();after=bool(im.has_data)
 assert meta==(im.as_pointer(),im.name,im.filepath,im.colorspace_settings.name,im.source,im.packed_file is None,im.is_dirty) and not after,(stage,im.name,'buffer not released or datablock metadata changed')
 MEMORY_RELEASE.append({'stage':stage,'image':im.name,'actual_file':actual.relative_to(ROOT).as_posix(),'sha256':h(actual),'had_data_before':had,'has_data_after':after,'identity_and_metadata_unchanged':True,'colorspace':colorspace,'source_file_only_unpacked_unmodified':True})

def release_role_buffers(m,role,res,rows,stage):
 expected={ROOT/row['actual_file']:(c,row)for c,row in rows.items()};nodes=[tx for tx in m.node_tree.nodes if tx.type=='TEX_IMAGE'];assert len(nodes)==4
 for tx in nodes:
  im=tx.image;raw=im.filepath;expanded=bpy.path.abspath(raw,library=im.library);path=Path(expanded);assert path in expected,(role,path,'unverified role buffer')
  c,row=expected[path];release_file_buffer(im,path,source_file(role,c,res),row['actual_colorspace'],res,stage)
 gc.collect()

def material(role,res,portable=False):
 assert res==1024 and not portable
 mat=bpy.data.materials.new(role if res==2048 else role+str(res));mat.use_nodes=True;nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF')
 if role=='WaterPuddle':bs.inputs['IOR'].default_value=1.333;bs.inputs['Transmission Weight'].default_value=0.
 for c,slot in channels.items():
  f=PORT/tex_name(role,c)if portable else source_file(role,c,res);tx=nt.nodes.new('ShaderNodeTexImage');im=bpy.data.images.load(str(f),check_existing=True);im.colorspace_settings.name='sRGB'if c=='albedo'else 'Non-Color';tx.image=im;tx.extension='REPEAT';uv=nt.nodes.new('ShaderNodeUVMap');uv.uv_map=uv_name(role);nt.links.new(uv.outputs['UV'],tx.inputs['Vector'])
  if c=='normal_gl':nm=nt.nodes.new('ShaderNodeNormalMap');nm.space='TANGENT';nm.inputs['Strength'].default_value=roles[role]['normal_strength'];nt.links.new(tx.outputs['Color'],nm.inputs['Color']);nt.links.new(nm.outputs['Normal'],bs.inputs[slot])
  else:nt.links.new(tx.outputs['Color'],bs.inputs[slot])
  if not review:release_file_buffer(im,f,source_file(role,c,res),'sRGB' if c=='albedo' else 'Non-Color',res,'native_material_construction',True)
 return mat

def water_state(mat,imported):
 bs=[n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'];assert len(bs)==1;bs=bs[0];ior=float(bs.inputs['IOR'].default_value);tr=float(bs.inputs['Transmission Weight'].default_value);assert tr==0.0 and (imported or f32((ior,))==f32((1.333,)));return {'actual_IOR':ior,'actual_transmission_weight':tr,'native_opaque_fallback':True,'no_runtime_optical_claim':True,'source_IOR_not_assumed_preserved_by_FBX':bool(imported)}

def copy_exact(src,dst):
 assert not dst.exists();tmp=dst.with_name(dst.name+'.pending');assert not tmp.exists()
 with src.open('rb')as a,tmp.open('xb')as b:shutil.copyfileobj(a,b,1048576);b.flush();os.fsync(b.fileno())
 assert file_rec(src)==file_rec(tmp);os.replace(tmp,dst);sync(dst);assert file_rec(src)==file_rec(dst)

def build(portable=False):
 s=reset();mats={role:material(role,1024,portable)for role in roles};obs={}
 for n,o in source.items():
  v=o['v'].astype(np.float32);f=o['f'];me=bpy.data.meshes.new(n);me.from_pydata(v.tolist(),[],f.tolist());me.update();ob=bpy.data.objects.new(n,me);s.collection.objects.link(ob);me.materials.append(mats[o['role']]);uv=me.uv_layers.new(name=uv_name(o['role']));uv.active_render=True
  repeat=roles[o['role']]['metric_repeat_m']
  for poly in me.polygons:
   normal=poly.normal.normalized();ref=Vector((0,0,1))if abs(normal.z)<.88 else Vector((0,1,0));t=ref.cross(normal).normalized();b=normal.cross(t).normalized()
   for local_i,li in enumerate(poly.loop_indices):
    q=me.vertices[me.loops[li].vertex_index].co;phase=o.get('metric_UV_phase');uv.data[li].uv=tuple(o['atlas_uv'][poly.index,local_i]) if o['role']=='Shutter' else ((q.dot(t)/repeat,q.dot(b)/repeat) if phase is None else (q.dot(t)/repeat+phase[0],q.dot(b)/repeat+phase[1]))
  obs[n]=ob
 bpy.context.view_layer.update();return s,mats,obs

def f32(q):return b''.join(struct.pack('<f',0. if float(x)==0 else float(x))for x in q)
def digest_rows(rows):
 hh=hashlib.sha256()
 for row in sorted(rows):hh.update(struct.pack('<I',len(row)));hh.update(row)
 return hh.hexdigest()

additional_pixels=E8.check_additional_pixels(RP_DATA,ROOT,plain_local,file_rec,decode)
s,mats,obs=E8.build_scene(reset,material,roles,source,RP_DATA,ROOT,plain_local,file_rec)
# Actual current scene geometry readback: exact source F32 vertices and triangle indices, no FBX/export/reimport.
actual={}
for n,ob in obs.items():
 me=ob.data;me.calc_loop_triangles();v=np.array([tuple(ob.matrix_world@q.co)for q in me.vertices]);f=np.array([tuple(t.vertices)for t in me.loop_triangles]);assert np.array_equal(v,source[n]['v'].astype(np.float32).astype(float)) and np.array_equal(f,source[n]['f']);actual[n]={**source[n],'v':v,'f':f}
assert set(C.split(actual,physical,members))==set(physical)
for r,m in mats.items():
 if r in E8.EXTRA:E8.extra_links(m,r,RP_DATA,ROOT,plain_local,file_rec)
 else:
  actual_roles=actual_links(m,r,1024);assert all(actual_roles[c]['sha256']==one_k_pixels[f'{r}/{c}']['actual_1k']['sha256']for c in channels)
sourceproof=layout
# Locked R5 diagnostic renderer, now R6 scene, no reuse of prior art receipts.
if hasattr(s,'compositing_node_group'):s.compositing_node_group=None
if hasattr(s.render,'use_compositing'):s.render.use_compositing=False
assert hasattr(s,'compositing_node_group')and s.compositing_node_group is None and not getattr(s.render,'use_compositing',False)
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8';s.view_settings.view_transform='ACES 2.0';assert s.view_settings.view_transform=='ACES 2.0'
s.cycles.device='GPU';pref=bpy.context.preferences.addons['cycles'].preferences;pref.compute_device_type='OPTIX';pref.refresh_devices()
for d in pref.devices:d.use=d.type=='OPTIX'
gpu=[d.name for d in pref.devices if d.use and d.type=='OPTIX'];assert gpu;s.cycles.samples=48;s.cycles.seed=101;s.cycles.use_animated_seed=False;s.cycles.use_denoising=True
world=bpy.data.worlds.new('REVIEW_ONLY natural overcast');world.use_nodes=True;bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.40,.43,.42,1);bg.inputs[1].default_value=.75;s.world=world
sun=bpy.data.lights.new('REVIEW_ONLY daylight','SUN');sun.energy=2.9;sun.angle=math.radians(13);so=bpy.data.objects.new(sun.name,sun);s.collection.objects.link(so);camera=bpy.data.cameras.new('FIXED_CAMERA');co=bpy.data.objects.new(camera.name,camera);s.collection.objects.link(co);s.camera=co
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.241));stage=bpy.context.object;stage.name='REVIEW_ONLY charcoal ground';mm=bpy.data.materials.new('REVIEW_ONLY road matte');mm.diffuse_color=(.075,.08,.08,1);mm.use_nodes=True;bs=mm.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.075,.08,.08,1);bs.inputs['Roughness'].default_value=.82;stage.data.materials.append(mm)
camera.sensor_width=36.;s.view_settings.exposure=0.;assert s.view_settings.view_transform=='ACES 2.0' and s.view_settings.exposure==0.
world_B=OVERCAST.make_world(bpy,-1);actual_probe=OVERCAST.verify_probe_receipt(bpy,world_B,PROBE_RECEIPT,B_DATA['probe_receipt_sha256']);assert actual_probe['sign']==-1
prior_B=R7_B['actual_scene']['actual_overcast_B'];assert OVERCAST.graph(world_B)==prior_B['world_graph'] and prior_B['probe_sign']==-1 and prior_B['actual_probe_receipt_sha256']==B_DATA['probe_receipt_sha256'] and prior_B['no_added_local_fill'] and prior_B['no_compositor']
before={'max':s.cycles.max_bounces,'diffuse':s.cycles.diffuse_bounces,'glossy':s.cycles.glossy_bounces,'transmission':s.cycles.transmission_bounces};s.world=world_B;sun.energy=OVERCAST.SUN_ENERGY;sun.angle=OVERCAST.SUN_ANGLE;s.cycles.max_bounces=max(before['max'],12);s.cycles.diffuse_bounces=max(before['diffuse'],6)
after={'max':s.cycles.max_bounces,'diffuse':s.cycles.diffuse_bounces,'glossy':s.cycles.glossy_bounces,'transmission':s.cycles.transmission_bounces};assert before==prior_B['bounce_before'] and after==prior_B['bounce_after'] and float(sun.energy)==prior_B['actual_sun_energy'] and float(sun.angle)==prior_B['actual_sun_angle']
B_LIGHT={'state':'ACTUAL_R9_B_RENDERER_STATE_NOT_SAME_SCENE_A_COMPARISON','world_graph':OVERCAST.graph(world_B),'actual_probe_receipt_sha256':B_DATA['probe_receipt_sha256'],'actual_probe_sign':-1,'exact_verified_R7_B_forward_frame_sha256':h(R7_B_FRAME),'actual_sun_energy':float(sun.energy),'actual_sun_angle':float(sun.angle),'exposure':s.view_settings.exposure,'view':s.view_settings.view_transform,'bounce_before':before,'bounce_after':after,'no_added_local_fill':True,'no_R8_A_actual_comparison_claim':True}
marker=sourceproof['new_lamps'][0];assert marker['lens']=='R6_Lantern_pale_lens' and marker['case']=='R6_Lantern_case' and marker['receiver_mesh']=='Return_right_front_wall'
assert all(n in obs for n in (marker['lens'],marker['case'],marker['receiver_mesh'])) and source[marker['lens']]['role']=='glow_a'
glow_old=mats['glow_a'];glow_new=glow_old.copy();glow_new.name='glow_a_R6_owned_review';assert glow_new.name=='glow_a_R6_owned_review'
obs[marker['lens']].data.materials[0]=glow_new
for m in (glow_old,glow_new):
 pr=m.node_tree.nodes.get('Principled BSDF');pr.inputs['Emission Color'].default_value=(*marker['emission_RGB_linear'],1.);pr.inputs['Emission Strength'].default_value=0.
ld=bpy.data.lights.new('R6_owned_vestibule_pale_yellow','AREA');ld.shape='RECTANGLE';ld.size=.14;ld.size_y=.15;ld.energy=0.;ld.color=tuple(marker['emission_RGB_linear']);lamp_obj=bpy.data.objects.new(ld.name,ld);lamp_obj.location=marker['marker'];lamp_obj.rotation_euler=Vector(marker['direction']).to_track_quat('-Z','Y').to_euler();s.collection.objects.link(lamp_obj)
s.view_layers[0].update();assert f32(lamp_obj.location)==f32(marker['marker']) and np.max(np.abs(np.asarray(tuple(lamp_obj.matrix_world.to_3x3()@Vector((0,0,-1))))-np.asarray(marker['direction'])))<1e-6
sm=newmarkers[0];assert sm['lens'] in obs and source[sm['lens']]['role']=='glow_a';store_glow=glow_old.copy();store_glow.name='glow_a_R8_store_owned';obs[sm['lens']].data.materials[0]=store_glow
sp=store_glow.node_tree.nodes.get('Principled BSDF');sp.inputs['Emission Color'].default_value=(*sm['emission_RGB_linear'],1.);sp.inputs['Emission Strength'].default_value=2.5
sl=bpy.data.lights.new('R8_owned_storefront_lens','AREA');sl.shape='RECTANGLE';sl.size=.095;sl.size_y=.065;sl.color=tuple(sm['emission_RGB_linear']);sl.energy=12.;sob=bpy.data.objects.new(sl.name,sl);sob.location=sm['marker'];sob.rotation_euler=Vector(sm['direction']).to_track_quat('-Z','Y').to_euler();s.collection.objects.link(sob)
nm=newmarkers[1];assert nm['lens'] in obs and source[nm['lens']]['role']=='glow_a';near_glow=glow_old.copy();near_glow.name='glow_a_R9_NE_store_owned';obs[nm['lens']].data.materials[0]=near_glow
np9=near_glow.node_tree.nodes.get('Principled BSDF');np9.inputs['Emission Color'].default_value=(*nm['emission_RGB_linear'],1.);np9.inputs['Emission Strength'].default_value=2.5
nl=bpy.data.lights.new('R9_owned_NE_storefront_lens','AREA');nl.shape='RECTANGLE';nl.size=.095;nl.size_y=.065;nl.color=tuple(nm['emission_RGB_linear']);nl.energy=12.;nob=bpy.data.objects.new(nl.name,nl);nob.location=nm['marker'];nob.rotation_euler=Vector(nm['direction']).to_track_quat('-Z','Y').to_euler();s.collection.objects.link(nob)
water_base=mats['WaterPuddle'];water_opt=water_base.copy();water_opt.name='WaterPuddle_R6_optical_review';assert water_opt.name=='WaterPuddle_R6_optical_review'
wb=water_base.node_tree.nodes.get('Principled BSDF');wt=water_opt.node_tree.nodes.get('Principled BSDF')
assert f32((wb.inputs['IOR'].default_value,))==f32((1.333,)) and wb.inputs['Transmission Weight'].default_value==0.
wt.inputs['IOR'].default_value=1.333;wt.inputs['Transmission Weight'].default_value=1.;wt.inputs['Emission Strength'].default_value=0.
water_names=sorted(n for n,v in source.items()if v['role']=='WaterPuddle');assert len(water_names)==2 and set(water_names)=={'East_original_gutter_dielectric_water','West_original_gutter_dielectric_water'}
assert actual_links(water_opt,'WaterPuddle',1024)==actual_links(water_base,'WaterPuddle',1024)
assert actual_links(glow_new,'glow_a',1024)==actual_links(glow_old,'glow_a',1024)
assert all(im.source!='FILE' or list(im.size)==[1024,1024]for im in bpy.data.images)
oldviews=json.loads((P/'SOURCE_CAMERA_PLAN.json').read_text())['fixed_views'];assert RP_DATA['fixed_views'][:3]==[oldviews[0],oldviews[1],oldviews[7]]
assert len(RP_DATA['fixed_views']) in (4,5) and RP_DATA['fixed_views'][-1]['require_full_fit']
fresh_local(REVIEW);REVIEW.mkdir(exist_ok=False);plain_local(REVIEW,True);rows={};json_atomic(REVIEW/'ACTUAL_1K_PIXEL_REPLAY.json',one_k_pixels)
for v in RP_DATA['fixed_views']:
 on=v['practical']=='on';opt=v['water_optical']=='on';assert not on or v['id']=='r6_vestibule_on';assert not opt or v['id']=='r6_gutter_optical'
 ld.energy=24. if on else 0.;glow_new.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=2.5 if on else 0.
 for n in water_names:obs[n].data.materials[0]=water_opt if opt else water_base
 for n,x in obs.items():
  expected=glow_new if n==marker['lens'] else (store_glow if n==sm['lens']else (near_glow if n==nm['lens']else ((water_opt if opt else water_base)if n in water_names else mats[source[n]['role']])));assert x.data.materials[0]==expected
 links={r:(E8.extra_links(m,r,RP_DATA,ROOT,plain_local,file_rec)if r in E8.EXTRA else actual_links(m,r,1024))for r,m in mats.items()};assert actual_links(glow_new,'glow_a',1024)==links['glow_a'] and actual_links(water_opt,'WaterPuddle',1024)==links['WaterPuddle']
 assert glow_old.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value==0. and wb.inputs['Transmission Weight'].default_value==0. and wt.inputs['Transmission Weight'].default_value==1.
 co.location=v['eye'];co.rotation_euler=(Vector(v['target'])-co.location).to_track_quat('-Z','Y').to_euler();camera.lens=v['lens'];so.rotation_euler=Vector(v['light']).to_track_quat('Z','Y').to_euler();bpy.context.view_layer.update()
 mat=[list(q)for q in co.matrix_world]
 if v.get('historical_actual_camera_matrix'):assert mat==v['historical_actual_camera_matrix']
 scene={'actual_camera_matrix':mat,'actual_sun_matrix':[list(q)for q in so.matrix_world],'actual_active_meshes':sorted(o.name for o in s.objects if o.type=='MESH' and not o.hide_render),'actual_compositor_group_none':s.compositing_node_group is None,'actual_use_compositing':bool(getattr(s.render,'use_compositing',False)),'actual_sun_energy':sun.energy,'actual_sun_angle':sun.angle,'actual_world_color':None,'actual_world_strength':None,'actual_world_strength_is_linked':True,'actual_overcast_B':B_LIGHT,'seed':s.cycles.seed,'samples':s.cycles.samples,'view':s.view_settings.view_transform,'camera_lens':camera.lens}
 assert scene['actual_compositor_group_none']and not scene['actual_use_compositing'] and set(scene['actual_active_meshes'])==set(obs)|{stage.name};assert s.world==world_B and OVERCAST.graph(world_B)==B_LIGHT['world_graph'] and {x.name for x in s.objects if x.type=='LIGHT'}=={so.name,lamp_obj.name,sob.name,nob.name}
 fit=None
 if v.get('require_full_fit'):
  from bpy_extras.object_utils import world_to_camera_view
  pts=[tuple(world_to_camera_view(s,co,o.matrix_world@x.co))for o in obs.values()for x in o.data.vertices];lo=[min(q[i]for q in pts)for i in range(3)];hi=[max(q[i]for q in pts)for i in range(3)];margin=.10;assert lo[0]>=margin and lo[1]>=margin and hi[0]<=1-margin and hi[1]<=1-margin and lo[2]>co.data.clip_start and hi[2]<co.data.clip_end,(lo,hi,'whole specimen clipped');fit={'actual_world_vertex_count':len(pts),'actual_ndc_bounds':[lo,hi]}
 n=f"preview_{v['id']}_1024_overcast_B.png";f=REVIEW/n;t=f.with_name(f.stem+'.pending.png');fresh_local(f);fresh_local(t);s.render.filepath=str(t);bpy.ops.render.render(write_still=True);plain_local(t);assert image(t)=={'dimensions':[1920,1080],'bit_depth':8,'color_type':2,'all_png_crc':True}
 im=bpy.data.images.load(str(t),check_existing=False);assert im.source=='FILE' and im.packed_file is None and list(im.size)==[1920,1080];im.colorspace_settings.name='Non-Color';q=np.empty(1920*1080*4,np.float32);im.pixels.foreach_get(q);bpy.data.images.remove(im);q=q.reshape(1080,1920,4)[::-1];hh=hashlib.sha256()
 for i in range(0,1080,24):hh.update(np.rint(np.clip(q[i:i+24,:,:3],0,1)*255).astype(np.uint8).tobytes())
 del q;frame_commit(t,f,(1920,1080))
 row={**file_rec(f),**image(f),'decoded_rgb8_sha256':hh.hexdigest(),'fixed_view':v,'actual_resolution_maps':1024,'actual_shader_roles':links,'actual_scene':scene,'actual_full_fit':fit,'R9_owned_NE_store_practical':{'lens':nm['lens'],'marker':list(nob.location),'color':list(nl.color),'energy_W':float(nl.energy),'emission_strength':float(np9.inputs['Emission Strength'].default_value),'source_marker':nm},'R8_owned_store_practical':{'lens':sm['lens'],'marker':list(sob.location),'color':list(sl.color),'energy_W':float(sl.energy),'emission_strength':float(sp.inputs['Emission Strength'].default_value),'source_marker':sm},'actual_owned_practical':{'mode':'on'if on else'off','source_marker':marker,'lens_material':glow_new.name,'old_lens_material':glow_old.name,'old_lens_emission':float(glow_old.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value),'marker':list(lamp_obj.location),'light_matrix':[list(q)for q in lamp_obj.matrix_world],'energy_W':float(ld.energy),'light_color':list(ld.color),'size_m':[float(ld.size),float(ld.size_y)],'emission_strength':float(glow_new.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value)},'actual_water_review':{'mode':'on'if opt else'off','mesh_names':water_names,'bound_material':water_opt.name if opt else water_base.name,'IOR':float(wt.inputs['IOR'].default_value) if opt else float(wb.inputs['IOR'].default_value),'transmission_weight':float(wt.inputs['Transmission Weight'].default_value)if opt else float(wb.inputs['Transmission Weight'].default_value),'fallback_transmission0_preserved':True,'identical_maps_and_uv':links['WaterPuddle'],'no_runtime_optical_claim':True}}
 rows[n]=row;json_atomic(REVIEW/(f.stem+'.frame.json'),row)
assert len(rows)==len(RP_DATA['fixed_views']) and not list(REVIEW.glob('*.pending*'))
assert all(im.source!='FILE' or list(im.size)==[1024,1024]for im in bpy.data.images)
assert all(file_rec(plain_local(ROOT/lexical_local(n)))==r for n,r in B_DATA['B_pins'].items());assert h(NATIVE)==RP_DATA['frozen_r6_native_sha256'] and h(PIX)==RP_DATA['frozen_r6_pixel_sha256'] and h(A8/'design_r9_live_street_draft_r1c.py')==RP_DATA['design_sha256']
json_atomic(REVIEW/'ACTUAL_EARLY_ART_DIAGNOSTIC.json',{'state':'ACTUAL_R9_B_EARLY_ART_DIAGNOSTIC_NOT_NATIVE_NOT_AAA','source_plan_sha256':h(BP),'exact_R9_source_plan_sha256':h(RP),'exact_probe_run_sha256':h(PROBE_RUN),'exact_probe_receipt_sha256':h(PROBE_RECEIPT),'exact_prior_R7_B_forward_frame_sha256':h(R7_B_FRAME),'new_R9_source_geometry_controls_no_same_scene_A_claim':True,'source_draft_sha256':RP_DATA['design_sha256'],'prior_r6_native_material_only':h(NATIVE),'prior_r6_pixel_parent_sha':h(PIX),'actual_1k_pixel_replay_sha':h(REVIEW/'ACTUAL_1K_PIXEL_REPLAY.json'),'source_part_count':len(physical),'actual_chunk_count':len(source),'actual_triangle_count':sum(len(q['f'])for q in source.values()),'actual_geometry_source_reconstructed':True,'no_native_fbx_reimport_or_production_proof':True,'no_queue_or_canonical_credit':True,'no_2k_texture_image_load':True,'additional_exact_source_pixels':additional_pixels,'actual_gpu':gpu,'frames':rows,'frame_receipts':{Path(n).stem+'.frame.json':h(REVIEW/(Path(n).stem+'.frame.json'))for n in rows}});print('R9_B_EARLY_ART_TRUE1K_NOT_NATIVE_NOT_AAA',h(REVIEW/'ACTUAL_EARLY_ART_DIAGNOSTIC.json'),flush=True)
