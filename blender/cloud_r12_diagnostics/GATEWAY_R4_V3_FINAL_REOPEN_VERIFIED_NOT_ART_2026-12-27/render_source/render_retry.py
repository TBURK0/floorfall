"""Separate render-only after exact canonical model independent natural0. No saved scene mutation."""
import bpy,_cycles,numpy as np,json,hashlib,sys,ast,runpy,struct,zlib,time,os
from pathlib import Path
from mathutils import Matrix,Vector
H=Path(__file__).resolve().parent.parent;W=H.parent;REC=W.parent
def sha(p):return hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()
def read(p):return json.load(open(p))
def write(p,d):
 with Path(p).open('x')as f:json.dump(d,f,indent=2,sort_keys=True);f.flush();os.fsync(f.fileno())
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==2;C=Path(args[0]).resolve(strict=True);I=C/'INDEPENDENT_REOPEN.json';assert sha(I)==args[1]
r=read(C/'FINAL_ACTUAL_RECEIPT.json');pf=read(C/'ACTUAL_PREFLIGHT.json');p=read(C/'DYNAMIC_PLAN.json');ind=read(I)
assert ind['state']=='ACTUAL_GATEWAY_R4_CANONICAL_REOPENED_EXACT_GEOMETRY_ATTRIBUTES_GRAPHS_59_REAL_IMAGES_NOT_RENDER_NOT_ART' and (C/'actual_natural_exit.txt').read_text().strip()=='0' and (C/'reopen_natural_exit.txt').read_text().strip()=='0'
model=Path(bpy.data.filepath).resolve();assert sha(model)==r['model_sha256']==ind['model_sha256']and sha(C/'FINAL_ACTUAL_RECEIPT.json')==ind['actual_final_receipt_sha256']and sha(C/'ACTUAL_PREFLIGHT.json')==r['actual_preflight_sha256']and sha(C/'DYNAMIC_PLAN.json')==r['dynamic_plan_sha256']and sha(bpy.app.binary_path)==p['binary_sha256'] and _cycles.with_openimagedenoise
for n,v in p['pins'].items():f=REC/n;assert sha(f)==v['sha256']and f.stat().st_size==v['bytes']
D=Path(os.environ['FLOORFALL_GATEWAY_RENDER_RETRY_PLAN']);assert sha(D)==os.environ['FLOORFALL_GATEWAY_RENDER_RETRY_PLAN_SHA256'];j=read(D)
assert j['state']=='SEALED_GATEWAY_R4_EXCLUSIVE_RENDER_ONLY_RETRY_NOT_LAUNCHED' and C==Path(j['canonical_actual_dir']) and sha(model)==j['model_sha256'] and sha(I)==j['reopen_sha256']
for n,v in j['pins'].items():f=REC/n;assert sha(f)==v['sha256']and f.stat().st_size==v['bytes']
assert (C/'render_only_natural_exit.txt').read_text().strip()=='137' and not list((C/'render_only').glob('*.png'))
O=Path(j['out']);assert O==D.parent and not list(O.glob('*.png'))and not list(O.glob('*.blend'))
s=bpy.context.scene;oldcam=s.camera
def helpers(path,names):
 tree=ast.parse(path.read_text());f=[x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name in names];assert {x.name for x in f}==set(names);exec(compile(ast.Module(body=f,type_ignores=[]),str(path),'exec'),globals())
helpers(W/'shutter_R1C_source/actual_rebind.py',{'digest','seq','objstate'})
helpers(W/'north_t_actual_binder/driver.py',{'image_byte_receipts'})
oldnames=set(s.objects.keys());before={n:objstate(s.objects[n])for n in oldnames}
cap=runpy.run_path(str(W/'north_terminal_R2_actual_binder/canonical_graph.py'))['capture'];canonical=pf['actual_all_canonical_graphs'];assert cap(sorted(canonical['materials']),sorted(canonical['groups']))==canonical
oldimages=image_byte_receipts(bpy.data.images);oldimages.pop('Render Result',None);assert oldimages==pf['actual_old_real_image_bytes']and len(oldimages)==59
cfg={k:getattr(s.render,k)for k in ['filepath','resolution_x','resolution_y','resolution_percentage','engine']};is0=(s.render.image_settings.file_format,s.render.image_settings.color_mode,s.render.image_settings.color_depth);cy0=(s.cycles.samples,s.cycles.use_denoising,s.cycles.denoiser,s.cycles.denoising_input_passes,s.cycles.denoising_prefilter,s.cycles.denoising_use_gpu)
s.render.engine='CYCLES';s.cycles.samples=40;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL';s.cycles.denoising_prefilter='ACCURATE';s.cycles.denoising_use_gpu=False;s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8'
frames={}
def make(name,lens):
 d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);s.collection.objects.link(o);d.type='PERSP';d.sensor_fit='HORIZONTAL';d.sensor_width=36;d.lens=lens;d.clip_start=.03;d.clip_end=200;s.camera=o;return o,d
def render(o,d,n,scope):
 bpy.context.view_layer.update();f=O/n;s.render.filepath=str(f);start=time.monotonic();bpy.ops.render.render(write_still=True);v=f.read_bytes();assert v[:8]==b'\x89PNG\r\n\x1a\n'and v[24:26]==b'\x08\x02'and struct.unpack('>II',v[16:24])==(1920,1080);i=8;k=0
 while i<len(v):
  z=struct.unpack('>I',v[i:i+4])[0];assert zlib.crc32(v[i+4:i+8+z])==struct.unpack('>I',v[i+8+z:i+12+z])[0];typ=v[i+4:i+8];i+=12+z;k+=1
 assert i==len(v)and typ==b'IEND'
 r0={'sha256':sha(f),'bytes':len(v),'crc_chunks':k,'dimensions':[1920,1080],'mode':'RGB8','lens_mm':d.lens,'camera_matrix':[list(q)for q in o.matrix_world],'elapsed_s':time.monotonic()-start,'samples':40,'OIDN':'RGB_ALBEDO_NORMAL_ACCURATE_CPU','scope':scope};frames[n]=r0;write(O/(n+'.frame.json'),r0);s.camera=oldcam;bpy.data.objects.remove(o,do_unlink=True);bpy.data.cameras.remove(d)
F=Path(p['far_dir']);ff=read(F/'FINAL_ACTUAL_RECEIPT.json');assert len(ff['frames'])==3
for n,v in ff['frames'].items():
 o,d=make('TEMP_GATEWAY_MATCH_'+n,v['lens_mm']);o.matrix_world=Matrix(v['camera_matrix']);bpy.context.view_layer.update();assert np.max(abs(np.array(o.matrix_world)-np.array(v['camera_matrix'])))<1e-6
 render(o,d,'GATEWAY_R4_'+n,'exact matched preceding Far camera, no reframe')
ce=pf['actual_supported_gateway_eye'];assert len(ce['supports'])==5;o,d=make('TEMP_GATEWAY_UNDER_SPINE',ce['lens_mm']);o.location=ce['eye'];o.rotation_euler=(Vector(ce['aim'])-o.location).to_track_quat('-Z','Y').to_euler();render(o,d,'GATEWAY_R4_SUPPORTED_UNDERPASS_EYE.png','supplemental gateway player eye, five actual old source support/headroom witnesses')
for k,v in cfg.items():setattr(s.render,k,v)
s.render.image_settings.file_format,s.render.image_settings.color_mode,s.render.image_settings.color_depth=is0;s.cycles.samples,s.cycles.use_denoising,s.cycles.denoiser,s.cycles.denoising_input_passes,s.cycles.denoising_prefilter,s.cycles.denoising_use_gpu=cy0;s.camera=oldcam;bpy.context.view_layer.update()
assert set(s.objects.keys())==oldnames and {n:objstate(s.objects[n])for n in oldnames}==before and cap(sorted(canonical['materials']),sorted(canonical['groups']))==canonical and sha(model)==r['model_sha256']
raw=image_byte_receipts(bpy.data.images);v=raw.pop('Render Result',None);assert raw==oldimages
if v is not None:
 i=bpy.data.images['Render Result'];assert v['kind']=='non_file'and i.source=='VIEWER'and not i.packed_file and not i.filepath and not bpy.data.user_map().get(i,set())and 'Render Result'not in canonical['image_identity_cache']
write(O/'ACTUAL_RENDER_ONLY_RECEIPT.json',{'state':'ACTUAL_GATEWAY_R4_READ_ONLY_GENUINE_FOUR_FRAMES_NOT_ART','model_sha256':r['model_sha256'],'independent_reopen_receipt_sha256':sha(I),'frames':frames,'render_generated_viewer_scope':v,'canonical_disk_unchanged':True})
print('GATEWAY_R4_RENDER_ONLY_COMPLETE',len(frames),flush=True)
