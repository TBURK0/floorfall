"""Render-only exact Apartment R5 preview at frozen R2 cameras; no save or export."""
import bpy as b,json,hashlib,sys,struct,shutil
from pathlib import Path
from mathutils import Vector
assert '--render-exact-r5-measured-guard' in sys.argv
HERE=Path(__file__).resolve().parent
D=HERE.parent/'candidate_authored_canyon_r5_orientation_exact_source'
R2=HERE.parent/'candidate_authored_canyon_r2'/'build_authored_canyon_blockout.py'
PINS={'apartment_polish_master.blend':'49a6c546f63e85b3b2f890852d8cc986e96861c4cc9db3054364ddb14737dcd1','apartment_polish_shell.fbx':'07fd4b4376a57e3ab08806868f8e46b843ba8c02700f84518c94d171f4ae8ef8','apartment_polish_interior.fbx':'32098c65c42c03ac888a72d26ba39e58b9465667bfe12b4f5b3a5e626059345d','QA_INDEPENDENT.json':'862d7fa72c75d763c04edf18d388b8156947e3c9a6789791beec3190194789ca','manifest.json':'231f7d5e22c561b6505e40a01bc4561accf04ff2179a6561910df42366278bbc','BOUND_TEXTURES.json':'2c0b87177eabc11e49036e4da179c664e7862dea3bfc56adfd2bd184bcac1e8f'}
QA_HASH='44db0730a11a88eee67cc9735e9590ef2dd9110afa933cdeb275d1fd3fcfc265'
QA=HERE/'QA_INDEPENDENT_MEASURED_GUARD.json'
QA_SOURCE=HERE/'qa_apartment_r5_measured_guard_scopefix.py'
QA_SOURCE_HASH='2cf7ed2b644a163ec91590a1cbb50dc835d2a8e7b09b50f3793cd7ddb6d4ebfa'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify_pins():
 assert all(sha(D/k)==v for k,v in PINS.items())
 assert sha(QA)==QA_HASH and sha(QA_SOURCE)==QA_SOURCE_HASH and sha(R2)=='d85903eed4665dd48a6bb09296d6cd011344f294216ad7eab672f9c8e9ee9f86'
verify_pins()
q=json.loads(QA.read_text());assert q['grade']=='PASS' and not q['channel_failures']
assert shutil.disk_usage('C:/').free>10*2**30+128*2**20
OUT=HERE/'exact_native_full8_1920'
assert not OUT.exists()
b.ops.wm.open_mainfile(filepath=str(D/'apartment_polish_master.blend'),load_ui=False)
assert Path(b.data.filepath).resolve()==(D/'apartment_polish_master.blend').resolve()
s=b.context.scene
context=b.data.collections['REVIEW_CONTEXT_NOT_EXPORTED']
rolecols={'shell':b.data.collections['EXPORT_SHELL'],'interior':b.data.collections['EXPORT_INTERIOR'],'stage':context}
rows=json.loads((D/'BOUND_TEXTURES.json').read_text())['map_references']
byimage={r['image']:r for r in rows};assert len(rows)==len(byimage)==63
map_evidence=[]
def verify_image(im,row):
 path=Path(b.path.abspath(im.filepath)).resolve()
 expected=(D/row['file']).resolve()
 assert path==expected and path.parent==D.resolve() and path.is_file() and sha(path)==row['sha256'] and path.stat().st_size==row['bytes'],(im.name,im.filepath,str(path))
 assert min(im.size)>=1024 and im.source=='FILE',(im.name,list(im.size),im.source)
 return {'image':im.name,'file':path.name,'sha256':row['sha256'],'shape':list(im.size),'colorspace':im.colorspace_settings.name,'bound_roles':row['bound_roles']}
for row in rows:
 im=b.data.images.get(row['image']);assert im,row['image']
 map_evidence.append(verify_image(im,row))
roles={}
for role,col in rolecols.items():
 for ob in col.objects:
  if ob.type!='MESH':continue
  for ma in ob.data.materials:
   if not ma or not ma.node_tree:continue
   for nd in ma.node_tree.nodes:
    if nd.type=='TEX_IMAGE' and nd.image and any(sk.is_linked for sk in nd.outputs):roles.setdefault(nd.image.name,set()).add(role)
assert set(roles)==set(byimage),('native actual image bindings differ',sorted(set(roles)-set(byimage)),sorted(set(byimage)-set(roles)))
assert all(sorted(roles[n])==sorted(byimage[n]['bound_roles']) for n in roles)
# Exact camera list from the source-pinned R2 comparison. Stage toggles only.
fog=[o for o in s.objects if o.name.startswith('REVIEW terminal depth haze') and o.type=='MESH' and (o.location-Vector((0,22,14))).length<1e-5 and (o.scale-Vector((42,16,31))).length<1e-5]
pad=[o for o in s.objects if o.name.startswith('REVIEW isolation pad') and o.type=='MESH' and len(o.data.vertices)==4 and tuple(round(min(v.co[i] for v in o.data.vertices),5) for i in range(3))==(-36.0,-43.0,-.245)]
assert len(fog)==1 and len(pad)==1,([o.name for o in fog],[o.name for o in pad])
fog=fog[0];pad=pad[0]
assert fog not in context.objects[:] and pad not in context.objects[:]
for ma in pad.data.materials:
 if ma and ma.node_tree:
  for nd in ma.node_tree.nodes:
   if nd.type=='TEX_IMAGE' and nd.image and any(sk.is_linked for sk in nd.outputs):assert nd.image.name in byimage
cam=s.camera;assert cam and cam.type=='CAMERA' and cam.name.startswith('Polish review')
views=[
('street_eye',(-1.72,-36.5,1.68),(.65,-14.9,6.2),25,False),
('hero_close',(2.2,-23.3,1.68),(-3.3,-15.42,3.3),31,False),
('wide_complete',(32,-49,13.5),(0,-1.4,12),26,True),
('roof',(14,-19,34),(0,.3,20.6),30,True),
('hall',(-.55,-14.8,1.63),(1.7,-12.3,1.46),26,False),
('flat',(-2.78,-5.08,1.67),(-7.19,-7.39,1.05),24,False),
('kitchen',(-3.25,-4.0,1.66),(-7.15,-1.30,1.0),24,False),
('stairs',(2.07,-12.81,1.67),(3.82,-8.0,2.22),25,False)]
assert s.render.engine=='BLENDER_EEVEE'
s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
OUT.mkdir()
images=[]
for n,loc,targ,lens,isolated in views:
 assert shutil.disk_usage('C:/').free>10*2**30+16*2**20
 for o in context.objects:o.hide_render=isolated
 fog.hide_render=isolated;pad.hide_render=not isolated
 cam.location=loc;cam.rotation_euler=(Vector(targ)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 f=OUT/('preview_r5_exact_'+n+'.png');assert not f.exists()
 s.render.filepath=str(f);b.ops.render.render(write_still=True)
 data=f.read_bytes();assert data[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',data[16:24])==(1920,1080)
 images.append({'file':f.name,'sha256':sha(f),'bytes':f.stat().st_size,'dimensions':[1920,1080],'camera_m':loc,'target_m':targ,'lens_mm':lens,'isolated':isolated})
 print('ACTUAL_EXACT_R5_NATIVE_RENDER',json.dumps(images[-1]),flush=True)
verify_pins()
assert all(sha(D/row['file'])==row['sha256'] for row in rows)
result={'status':'EXACT_NATIVE_RENDERS_COMPLETE','qa_sha256':QA_HASH,'native_sha256':PINS['apartment_polish_master.blend'],'source_camera_sha256':sha(R2),'engine':s.render.engine,'stage_context_meshes':sum(o.type=='MESH' for o in context.objects),'stage_only_preview_pad_and_haze':[pad.name,fog.name],'stage_not_exported':True,'native_image_role_hash_verification':map_evidence,'images':images,'no_native_save_or_export':True}
with (OUT/'RENDER_RECEIPT.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2)
print('EXACT_NATIVE_R5_RENDER_COMPLETE',len(images),flush=True)
