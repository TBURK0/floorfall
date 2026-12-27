"""Read-only exact combined candidate: four matched cameras, optional source-proven close."""
import bpy,_cycles,numpy as np,json,hashlib,sys,os,struct,zlib,time,gc,ast
from pathlib import Path
from mathutils import Matrix,Vector
from bpy_extras.object_utils import world_to_camera_view
H=Path(__file__).resolve().parent;W=H.parent;REC=W.parent;CH=W/'gateway_far_salvage_combined_R2_native_polygon_scope_source';SH=W/'gateway_salvage_R1_actual_binder_V2';sys.path.insert(0,str(SH))
from material_lineage import current_anchor
sys.path.insert(0,str(CH))
from combined_helpers import far_modules
sha=lambda p:hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest();read=lambda p:json.loads(Path(p).read_text())
def need(x,s):
 if not x:raise RuntimeError(str(s))
def write(p,d):
 with Path(p).open('x')as f:json.dump(d,f,indent=2,sort_keys=True);f.write('\n');f.flush();os.fsync(f.fileno())
def main():
 P=Path(os.environ['FLOORFALL_GATEWAY_COMBINED_RENDER_PLAN']).resolve(strict=True);need(sha(P)==os.environ['FLOORFALL_GATEWAY_COMBINED_RENDER_PLAN_SHA256'],'exact render plan');q=read(P);O=P.parent;C=Path(q['candidate_dir']);G=Path(q['prior_render_dir']);FR=Path(q['prior_frontage_hold_dir']);m=Path(bpy.data.filepath).resolve()
 need(q['state']=='SEALED_GATEWAY_COMBINED_EXCLUSIVE_MATCHED_RENDER_ONLY_NOT_LAUNCHED' and Path(q['out'])==O and not list(O.glob('*.blend')) and not list(O.glob('*.png')),'fresh render-only output')
 need(bpy.app.version==(4,3,2) and _cycles.with_openimagedenoise and sha(bpy.app.binary_path)==q['binary_sha256'] and m==Path(q['model']) and sha(m)==q['model_sha256']=='b274267b884173fa00300fdcdf9eb756804f65aefbf580954be099c7bd121aea','official runtime and independently reopened exact combined candidate')
 for k,v in q['pins'].items():
  h=REC/k;need(h.is_file()and not h.is_symlink()and h.stat().st_size==v['bytes']and sha(h)==v['sha256'],'exact source pin '+k)
 r=read(C/'INDEPENDENT_REOPEN.json');f=read(C/'FINAL_ACTUAL_RECEIPT.json');pf=read(C/'ACTUAL_PREFLIGHT.json');p=read(C/'DYNAMIC_PLAN.json');cp=read(C/'COMBINED_PLAN.json');g=read(G/'ACTUAL_RENDER_ONLY_RECEIPT.json');hf=read(FR/'INDEPENDENT_FRAME_DECODE_POST_RENDER_HOLD.json')
 need(sha(C/'FINAL_ACTUAL_RECEIPT.json')==q['final_sha256']==r['actual_final_receipt_sha256']and sha(C/'ACTUAL_PREFLIGHT.json')==f['actual_preflight_sha256']==q['actual_preflight_sha256']and sha(C/'DYNAMIC_PLAN.json')==f['dynamic_plan_sha256']==q['dynamic_sha256']and sha(C/'COMBINED_PLAN.json')==f['combined_plan_sha256']==q['combined_sha256']and sha(C/'INDEPENDENT_REOPEN.json')==q['independent_reopen_sha256']and sha(G/'ACTUAL_RENDER_ONLY_RECEIPT.json')==q['prior_render_receipt_sha256']and sha(FR/'INDEPENDENT_FRAME_DECODE_POST_RENDER_HOLD.json')==q['prior_frontage_hold_decode_sha256'],'exact actual receipt/source and prior genuine frame chain')
 need((C/'actual_natural_exit.txt').read_text().strip()==(C/'reopen_natural_exit.txt').read_text().strip()==(G/'actual_natural_exit.txt').read_text().strip()=='0'and r['state']=='ACTUAL_GATEWAY_FAR_SALVAGE_COMBINED_REOPEN_EXACT_OLD_NEW_GEOMETRY_NATIVE_NORMALS_GRAPHS_61_IMAGES_NOT_RENDER_NOT_ART'and r['model_sha256']==f['model_sha256']==sha(m),'natural actual canonical and independent reopen')
 need(all(r[k]is True for k in ('native_bag_7_loop_normals_exact','all_old_new_graphs_exact','all_35_prior_designed_clones_exact_native_users_and_graphs','actual_far_6_chunks_268_faces_and_protected_endpoints_exact'))and r['actual_old_objects']==10211 and len(r['actual_new_48'])==48 and len(r['actual_real_images'])==61,'independent combined geometry/graph/source/protected endpoint receipt exact')
 fsv,fsc,fgi,frays=far_modules();fp=read(cp['far_dynamic_path']);need(sha(cp['far_dynamic_path'])==cp['far_dynamic_sha256'],'exact combined Far source');fsv.configure_gateway_helpers(fp)
 D=Path(p['gateway_dir']);s=bpy.context.scene;oldcam=s.camera
 need({'mode':s.render.threads_mode,'threads':s.render.threads}==q['active_threads']==pf['actual_scene_thread_settings']=={'mode':'FIXED','threads':4} and s.cycles.device=='CPU','same fixed CPU4 canonical runtime')
 def canonical(post=False):
  need(sha(C/'COMBINED_FINAL_CANONICAL.json')==f['combined_canonical_sha256']==r['actual_final_combined_canonical_sha256'],'exact combined final canonical snapshot');b=read(C/'COMBINED_FINAL_CANONICAL.json');saved_view=b['exact_real_empty_viewer_presence']
  need(len(b['real_images'])==61 and b['real_images']==r['actual_real_images']==pf['actual_all_real_images']and len(b['objects'])==10259,'exact real map count and combined object inventory')
  if not post:
   a=fsv.full_capture();need(a==b,'exact complete combined candidate current canonical before any render')
   viewer={'scope':'strict saved empty-viewer policy','present':a['exact_real_empty_viewer_presence']}
  else:
   # Explicit runtime-only native ID diagnostic. All actual real image bytes and native user counts still go through ORIGINAL full_capture.
   viewer={}
   def runtime_realimages():
    nonlocal viewer
    raw=fsv.image_byte_receipts(bpy.data.images);vr=raw.get('Render Result');im=bpy.data.images.get('Render Result')
    if im is None:
     need(vr is None,'no ambiguous native runtime viewer report');viewer={'present':False,'scope':'no native runtime Viewer'}
    else:
     refs=sorted((x.bl_rna.identifier,x.name_full) for x in bpy.data.user_map().get(im,set()))
     graphrefs=[]
     for x in list(bpy.data.materials)+list(bpy.data.worlds)+list(bpy.data.lights)+list(bpy.data.scenes)+list(bpy.data.node_groups):
      t=x if isinstance(x,bpy.types.NodeTree)else getattr(x,'node_tree',None)
      if t:
       graphrefs.extend([x.name_full,n.name]for n in t.nodes if getattr(n,'image',None)==im)
     objrefs=[o.name_full for o in bpy.data.objects if isinstance(o.data,bpy.types.Image)and o.data==im]
     viewer={'present':True,'name':im.name,'source':im.source,'type':im.type,'users':int(im.users),'fake_user':bool(im.use_fake_user),'extra_user':bool(im.use_extra_user),'has_data':bool(im.has_data),'size':list(im.size),'pixels_len':len(im.pixels),'packed':bool(im.packed_file),'filepath':im.filepath,'filepath_raw':im.filepath_raw,'library':None if im.library is None else im.library.filepath,'asset_data':im.asset_data is not None,'user_map_refs':refs,'graph_refs':graphrefs,'object_refs':objrefs,'image_byte_receipt':vr}
     # Write actual observed native runtime ID facts before failure; no generic VIEWER/name allowance.
     write(O/'POST_RENDER_RUNTIME_VIEWER_DIAGNOSTIC.json',viewer)
     need(im.name=='Render Result'and im.source=='VIEWER'and im.type=='RENDER_RESULT'and vr is not None and vr['kind']=='non_file' and vr['source']=='VIEWER','exact native Runtime Render Result identity')
     need(viewer['users'] in (0,1) and not viewer['fake_user'] and not viewer['packed'] and not viewer['filepath'] and not viewer['filepath_raw'] and viewer['library'] is None and not viewer['asset_data']and not refs and not graphrefs and not objrefs,'runtime viewer bounded native nonasset and no references')
     need(viewer['size'] in ([0,0],[1920,1080]) and 0<=viewer['pixels_len']<=1920*1080*4,'runtime viewer bounded exact render dimensions/payload')
     del raw['Render Result']
    need(raw==b['real_images'] and len(raw)==61 and 'Render Result'not in b['canonical']['image_identity_cache'],'all and only exact 61 real image bytes/roles; no referenced runtime viewer')
    return raw,bool(im is not None)
   original=fsv.realimages
   try:
    fsv.realimages=runtime_realimages;a=fsv.full_capture()
   finally:fsv.realimages=original
   observed_view=a.pop('exact_real_empty_viewer_presence');b.pop('exact_real_empty_viewer_presence')
   need(a==b,'all actual combined candidate canonical objects, graphs, real image/native users, scene and render/visibility state exact after rendering')
   need(observed_view==viewer['present'],'exact runtime viewer presence recorded')
   if not viewer['present']:write(O/'POST_RENDER_RUNTIME_VIEWER_DIAGNOSTIC.json',viewer)
  need(fsv.actual_old_regions(D)=={'old150':150,'old27':27,'old_gateway2':2},'exact old evaluated regional scope preserved')
  del a,b;gc.collect();return {'all_saved_asset_state_exact':True,'saved_empty_viewer_present':saved_view,'runtime_viewer':viewer}
 before=canonical();print('COMBINED_RENDER_CANONICAL_PRECHECK',flush=True)
 # Optional salvage close uses EXACT supported prior camera center, not a guessed coordinate. Actual two bag arrays and actual first-solid ownership.
 src=read(W/'gateway_salvage_R1_source/SALVAGE_PLAN.json');ar=np.load(W/'gateway_salvage_R1_source/SALVAGE_ARRAYS.npz',allow_pickle=False);ce=q['optional_close']['source_supported_eye'];targets=q['optional_close']['target_exact_salvage_names'];dep=bpy.context.evaluated_depsgraph_get()
 namespace={'s':s,'dep':dep,'Vector':Vector};tree=ast.parse(Path(fp['gateway_actual_source_driver']).read_text());nodes=[x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name in ('detail','isvolume')];need({x.name for x in nodes}=={'detail','isvolume'},'exact Gateway detail helper source');exec(compile(ast.Module(body=nodes,type_ignores=[]),str(fp['gateway_actual_source_driver']),'exec'),namespace);detail=namespace['detail']
 supports=[]
 for v in ce['supports']:
  x,y=v['point'][:2];h=detail([x,y,.35],[0,0,-1],.8);up=detail([x,y,.025],[0,0,1],2.1);need(h and h['name']==v['name']and h['face_index']==v['face_index']and np.max(abs(np.array(h['point'])-v['point']))<2e-5 and np.max(abs(np.array(h['normal'])-v['normal']))<2e-5 and up is None,'actual exact supported close-origin same five old floor/headroom probes');supports.append(h)
 eye=Vector(ce['eye']);centers=[];bounds=[];target_hits=[]
 for n in targets:
  ob=s.objects[n];V=np.asarray([tuple(ob.matrix_world@v.co)for v in ob.data.vertices],dtype='<f4');need(np.array_equal(V,ar[n+'_V'])and r['actual_new_48'][n]['native_normals_exact'],'exact actual donor source location')
  lo,hi=V.min(0),V.max(0);need(np.array_equal([lo,hi],np.asarray(src['parts'][n]['bounds'],dtype='<f4')),'exact actual donor source bounds')
  cen=(lo.astype(float)+hi.astype(float))/2;centers.append(cen);bounds.append((lo,hi));d=Vector(cen)-eye;target_hits.append(detail(eye,d,d.length+.02))
 close={'source_eye':list(eye),'actual_five_supports':supports,'target_names':targets,'actual_target_center_world':[[float(a)for a in x]for x in centers],'actual_target_first_solid':target_hits,'optional_close_eligible':all(h and h['name']==n for h,n in zip(target_hits,targets))}
 close['aim_world']=list(np.mean(centers,axis=0));close['lens_mm']=q['optional_close']['lens_mm']
 cfg={k:getattr(s.render,k)for k in ('filepath','resolution_x','resolution_y','resolution_percentage','engine')};is0=(s.render.image_settings.file_format,s.render.image_settings.color_mode,s.render.image_settings.color_depth);cy0=(s.cycles.samples,s.cycles.use_denoising,s.cycles.denoiser,s.cycles.denoising_input_passes,s.cycles.denoising_prefilter,s.cycles.denoising_use_gpu)
 s.render.engine='CYCLES';s.cycles.samples=40;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL';s.cycles.denoising_prefilter='ACCURATE';s.cycles.denoising_use_gpu=False;s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8'
 frames={}
 def make(name,lens):
  need(bpy.data.objects.get(name)is None and bpy.data.cameras.get(name)is None,'unique temp camera');d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);s.collection.objects.link(o);d.type='PERSP';d.sensor_fit='HORIZONTAL';d.sensor_width=36;d.lens=lens;d.clip_start=.03;d.clip_end=200;s.camera=o;return o,d
 def remove(o,d):s.camera=oldcam;bpy.data.objects.remove(o,do_unlink=True);bpy.data.cameras.remove(d)
 def render(o,d,out,extra):
  x=O/out;s.render.filepath=str(x);t=time.monotonic();bpy.ops.render.render(write_still=True);raw=x.read_bytes()
  need(raw[:8]==b'\x89PNG\r\n\x1a\n' and raw[24:26]==b'\x08\x02'and struct.unpack('>II',raw[16:24])==(1920,1080),'actual RGB8 PNG');i=8;k=0
  while i<len(raw):
   z=struct.unpack('>I',raw[i:i+4])[0];need(zlib.crc32(raw[i+4:i+8+z])==struct.unpack('>I',raw[i+8+z:i+12+z])[0],'all actual PNG CRC');typ=raw[i+4:i+8];i+=12+z;k+=1
  need(i==len(raw)and typ==b'IEND','actual complete PNG')
  rec={'sha256':sha(x),'bytes':len(raw),'crc_chunks':k,'dimensions':[1920,1080],'mode':'RGB8','lens_mm':d.lens,'camera_matrix':[list(row)for row in o.matrix_world],'samples':40,'OIDN':'RGB_ALBEDO_NORMAL_ACCURATE_CPU','elapsed_s':time.monotonic()-t,**extra};frames[out]=rec;write(O/(out+'.frame.json'),rec);remove(o,d);del raw;gc.collect();print('COMBINED_RENDER_FRAME_COMPLETE',out,flush=True)
 need(len(g['frames'])==4,'exact four reference cameras')
 for n,v in g['frames'].items():
  fn='GATEWAY_FRONTAGE_R4_'+n.removeprefix('GATEWAY_R4_');previous=read(FR/(fn+'.frame.json'));need(previous['sha256']==hf['frames'][fn]['sha256']and v['dimensions']==previous['dimensions']==[1920,1080]and v['lens_mm']==previous['lens_mm'],'exact prior original and material HOLD camera receipts')
  o,d=make('TEMP_COMBINED_MATCH_'+n,v['lens_mm']);o.matrix_world=Matrix(v['camera_matrix']);bpy.context.view_layer.update()
  dv=float(np.max(abs(np.asarray(o.matrix_world)-np.asarray(v['camera_matrix']))));df=float(np.max(abs(np.asarray(o.matrix_world)-np.asarray(previous['camera_matrix']))));need(dv<1e-6 and df<1e-6 and d.lens==v['lens_mm'],'both prior actual matched camera F32 roundtrip')
  render(o,d,'GATEWAY_COMBINED_R2_'+n.removeprefix('GATEWAY_R4_'),{'prior_frame_name':n,'prior_frame_sha256':v['sha256'],'prior_frontage_hold_frame_name':fn,'prior_frontage_hold_frame_sha256':previous['sha256'],'max_prior_camera_matrix_abs_delta':dv,'max_frontage_hold_camera_matrix_abs_delta':df,'scope':'exact prior actual Gateway matched camera, no reframe'})
 if close['optional_close_eligible']:
  o,d=make('TEMP_COMBINED_SALVAGE_CLOSE',close['lens_mm']);o.location=eye;o.rotation_euler=(Vector(close['aim_world'])-o.location).to_track_quat('-Z','Y').to_euler();bpy.context.view_layer.update();project=[]
  for lo,hi in bounds:
   xy=[list(world_to_camera_view(s,o,Vector((x,y,z))))for x in (lo[0],hi[0])for y in(lo[1],hi[1])for z in(lo[2],hi[2])];project.append(xy)
  close['actual_target_bounds_camera_ndc']=project;close['optional_close_eligible']=all(.04<=x<=.96 and .04<=y<=.96 and z>0 for box in project for x,y,z in box)
  if close['optional_close_eligible']:
   write(O/'ACTUAL_OPTIONAL_SALVAGE_CLOSE_PROOF.json',close);render(o,d,'GATEWAY_COMBINED_R2_SUPPORTED_SALVAGE_CLOSE.png',{'scope':'measured old five supported eye witnesses and two direct actual donor first-solid hits, source-fit both target bounds','optional_close_proof_sha256':sha(O/'ACTUAL_OPTIONAL_SALVAGE_CLOSE_PROOF.json')})
  else:remove(o,d);close['not_rendered_reason']='exact source targets do not both fit the physical camera bounds'
 else:close['not_rendered_reason']='both exact target first-solid visibility not achieved; no guessed fallback'
 if not close['optional_close_eligible']:write(O/'ACTUAL_OPTIONAL_SALVAGE_CLOSE_PROOF.json',close)
 for k,v in cfg.items():setattr(s.render,k,v)
 s.render.image_settings.file_format,s.render.image_settings.color_mode,s.render.image_settings.color_depth=is0;s.cycles.samples,s.cycles.use_denoising,s.cycles.denoiser,s.cycles.denoising_input_passes,s.cycles.denoising_prefilter,s.cycles.denoising_use_gpu=cy0;s.camera=oldcam;bpy.context.view_layer.update()
 after=canonical(post=True);need(sha(m)==q['model_sha256']and sha(p['model'])==f['exact_input_sha256']and len(frames)==4+int(close['optional_close_eligible']),'candidate and original disk unchanged; expected actual frames')
 write(O/'ACTUAL_RENDER_ONLY_RECEIPT.json',{'state':'ACTUAL_GATEWAY_COMBINED_R2_EXCLUSIVE_MATCHED_RENDER_NO_SAVE_NOT_ART','model_sha256':sha(m),'final_receipt_sha256':q['final_sha256'],'independent_reopen_sha256':q['independent_reopen_sha256'],'prior_render_receipt_sha256':q['prior_render_receipt_sha256'],'actual_preflight_sha256':q['actual_preflight_sha256'],'far_scope_sha256':f['far_scope_sha256'],'combined_canonical_sha256':f['combined_canonical_sha256'],'candidate_canonical_before':before,'candidate_asset_state_after':after,'optional_close_proof_sha256':sha(O/'ACTUAL_OPTIONAL_SALVAGE_CLOSE_PROOF.json'),'actual_runtime_viewer_diagnostic_sha256':sha(O/'POST_RENDER_RUNTIME_VIEWER_DIAGNOSTIC.json'),'model_and_original_disk_unchanged':True,'frames':frames,'scope':'four exact prior visual cameras, optional measured close, actual rendered PNGs only; no saved mutation or art/native approval'})
 print('COMBINED_RENDER_ONLY_COMPLETE',len(frames),flush=True)
if __name__=='__main__':main()
