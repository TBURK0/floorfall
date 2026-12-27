"""Exact material-only canonical render, independent reopen already verified. No scene save."""
import bpy,_cycles,numpy as np,json,hashlib,sys,os,struct,zlib,time,gc
from pathlib import Path
from mathutils import Matrix
H=Path(__file__).resolve().parent;W=H.parent;REC=W.parent;M=W/'gateway_frontage_material_R4_actual_binder_V3_source';E=REC/'e10';AG=REC/'corner/r9_structural_aging_actual_preflight_source';WG=E/'combined_weather_ground_integration_R2_CurveProfile_source';sys.path[:0]=[str(M),str(AG),str(WG),str(E)]
import state_verify as st
from gateway_lineage import verify_dynamic_lineage
sha=lambda p:hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest();read=lambda p:json.loads(Path(p).read_text())
def need(x,s):
 if not x:raise RuntimeError(str(s))
def write(p,d):
 with Path(p).open('x')as f:json.dump(d,f,indent=2,sort_keys=True);f.write('\n');f.flush();os.fsync(f.fileno())
def main():
 P=Path(os.environ['FLOORFALL_GATEWAY_FRONTAGE_RENDER_PLAN']).resolve(strict=True);need(sha(P)==os.environ['FLOORFALL_GATEWAY_FRONTAGE_RENDER_PLAN_SHA256'],'exact render plan');q=read(P);O=P.parent;C=Path(q['candidate_dir']);G=Path(q['prior_render_dir']);m=Path(bpy.data.filepath).resolve()
 need(q['state']=='SEALED_GATEWAY_FRONTAGE_R4_EXCLUSIVE_MATCHED_RENDER_ONLY_NOT_LAUNCHED'and Path(q['out'])==O and not list(O.glob('*.blend'))and not list(O.glob('*.png')),'fresh render-only output')
 need(bpy.app.version==(4,3,2)and _cycles.with_openimagedenoise and sha(bpy.app.binary_path)==q['binary_sha256']and m==Path(q['model']) and sha(m)==q['model_sha256']=='109eadc5070c5504faf664e265c0954d2c3dab465e4f45380fab060a1823f3d6','official runtime and exact reopened candidate')
 for k,v in q['pins'].items():
  h=REC/k;need(h.is_file()and not h.is_symlink()and h.stat().st_size==v['bytes']and sha(h)==v['sha256'],'exact source pin '+k)
 r=read(C/'INDEPENDENT_REOPEN.json');f=read(C/'FINAL_ACTUAL_RECEIPT.json');pf=read(C/'ACTUAL_PREFLIGHT.json');p=read(C/'DYNAMIC_PLAN.json');g=read(G/'ACTUAL_RENDER_ONLY_RECEIPT.json')
 need(sha(C/'FINAL_ACTUAL_RECEIPT.json')==q['final_sha256']==r['actual_final_receipt_sha256']and sha(C/'ACTUAL_PREFLIGHT.json')==f['actual_preflight_sha256']==q['actual_preflight_sha256'] and sha(C/'DYNAMIC_PLAN.json')==f['dynamic_plan_sha256']==q['dynamic_sha256'] and sha(C/'INDEPENDENT_REOPEN.json')==q['independent_reopen_sha256'] and sha(G/'ACTUAL_RENDER_ONLY_RECEIPT.json')==q['prior_render_receipt_sha256'],'exact actual material and prior render receipt chain')
 need((C/'actual_natural_exit.txt').read_text().strip()==(C/'reopen_natural_exit.txt').read_text().strip()==(G/'actual_natural_exit.txt').read_text().strip()=='0'and r['state']=='ACTUAL_GATEWAY_FRONTAGE_R4_SCOPED_MATERIAL_ONLY_REOPENED_EXACT_GEOMETRY_GRAPHS_OPTICS_59_IMAGES_NOT_RENDER_NOT_ART'and r['model_sha256']==f['model_sha256']==sha(m),'natural candidate save and reopen and prior four-frame render')
 need(all(r[k] is True for k in ('actual_old_4302_and_gateway_1152_components_exact','actual_full_protected_rays_exact','actual_original_59_real_images_exact','actual_all_original_graphs_and_new_declared_graphs_exact','actual_native_material_and_image_user_deltas_exact'))and r['actual_scoped_exact_chunks']==33 and r['actual_scoped_faces']==384,'exact independently reopened material+geometry+route/optics scope')
 verify_dynamic_lineage(p);st.configure_gateway_helpers(p);D=Path(p['gateway_dir']);s=bpy.context.scene;oldcam=s.camera
 need({'mode':s.render.threads_mode,'threads':s.render.threads}==q['active_threads']==r['active_threads']=={'mode':'FIXED','threads':4} and s.cycles.device=='CPU','same fixed CPU4 canonical/runtime settings')
 def canonical():
  need(sha(C/'CANDIDATE_CANONICAL.json')==pf['candidate_canonical_sha256'],'exact prior whole-state receipt')
  a=st.full_capture();b=read(C/'CANDIDATE_CANONICAL.json');av=a.pop('exact_real_empty_viewer_presence');bv=b.pop('exact_real_empty_viewer_presence')
  need(a==b,'all candidate canonical objects, graphs, maps, native user counts, scene collection/world/light/camera/render state exact')
  need(st.actual_old_regions(D)=={'old150':150,'old27':27,'old_gateway2':2},'exact old evaluated regions');del a,b;gc.collect();return {'actual_candidate_full_state_exact':True,'strict_empty_unreferenced_viewer_present':av,'saved_viewer_present':bv}
 before=canonical();print('GATEWAY_FRONTAGE_RENDER_CANONICAL_PRECHECK',flush=True)
 cfg={k:getattr(s.render,k)for k in ('filepath','resolution_x','resolution_y','resolution_percentage','engine')};is0=(s.render.image_settings.file_format,s.render.image_settings.color_mode,s.render.image_settings.color_depth);cy0=(s.cycles.samples,s.cycles.use_denoising,s.cycles.denoiser,s.cycles.denoising_input_passes,s.cycles.denoising_prefilter,s.cycles.denoising_use_gpu)
 s.render.engine='CYCLES';s.cycles.samples=40;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL';s.cycles.denoising_prefilter='ACCURATE';s.cycles.denoising_use_gpu=False;s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8'
 frames={};need(len(g['frames'])==4 and g['model_sha256']==f['exact_input_sha256']==p['model_sha256'],'exact original four cameras from candidate predecessor')
 for n,v in g['frames'].items():
  need(n.startswith('GATEWAY_R4_') and v['dimensions']==[1920,1080] and v['mode']=='RGB8'and v['samples']==40 and v['OIDN']=='RGB_ALBEDO_NORMAL_ACCURATE_CPU','exact prior render settings')
  name='TEMP_GATEWAY_FRONTAGE_'+n;need(bpy.data.objects.get(name)is None and bpy.data.cameras.get(name)is None,'unique temporary camera');d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);s.collection.objects.link(o);d.type='PERSP';d.sensor_fit='HORIZONTAL';d.sensor_width=36;d.lens=v['lens_mm'];d.clip_start=.03;d.clip_end=200;s.camera=o;o.matrix_world=Matrix(v['camera_matrix']);bpy.context.view_layer.update()
  delta=float(np.max(abs(np.asarray(o.matrix_world)-np.asarray(v['camera_matrix']))));need(delta<1e-6 and d.lens==v['lens_mm'],'exact previous actual camera within original F32 roundtrip gate')
  out='GATEWAY_FRONTAGE_R4_'+n.removeprefix('GATEWAY_R4_');x=O/out;s.render.filepath=str(x);t=time.monotonic();bpy.ops.render.render(write_still=True);raw=x.read_bytes()
  need(raw[:8]==b'\x89PNG\r\n\x1a\n' and raw[24:26]==b'\x08\x02'and struct.unpack('>II',raw[16:24])==(1920,1080),'actual four RGB8 PNG');i=8;k=0
  while i<len(raw):
   z=struct.unpack('>I',raw[i:i+4])[0];need(zlib.crc32(raw[i+4:i+8+z])==struct.unpack('>I',raw[i+8+z:i+12+z])[0],'all actual PNG CRC');typ=raw[i+4:i+8];i+=12+z;k+=1
  need(i==len(raw)and typ==b'IEND','actual complete PNG')
  rec={'sha256':sha(x),'bytes':len(raw),'crc_chunks':k,'dimensions':[1920,1080],'mode':'RGB8','lens_mm':d.lens,'camera_matrix':[list(row)for row in o.matrix_world],'prior_frame_name':n,'prior_frame_sha256':v['sha256'],'max_prior_camera_matrix_abs_delta':delta,'samples':40,'OIDN':'RGB_ALBEDO_NORMAL_ACCURATE_CPU','elapsed_s':time.monotonic()-t,'scope':'exact prior actual Gateway matched camera; no reframe or saved mutation'};frames[out]=rec;write(O/(out+'.frame.json'),rec);s.camera=oldcam;bpy.data.objects.remove(o,do_unlink=True);bpy.data.cameras.remove(d);del raw;gc.collect();print('GATEWAY_FRONTAGE_RENDER_FRAME_COMPLETE',out,flush=True)
 for k,v in cfg.items():setattr(s.render,k,v)
 s.render.image_settings.file_format,s.render.image_settings.color_mode,s.render.image_settings.color_depth=is0;s.cycles.samples,s.cycles.use_denoising,s.cycles.denoiser,s.cycles.denoising_input_passes,s.cycles.denoising_prefilter,s.cycles.denoising_use_gpu=cy0;s.camera=oldcam;bpy.context.view_layer.update()
 after=canonical();need(sha(m)==q['model_sha256']and sha(p['model'])==f['exact_input_sha256']and len(frames)==4,'candidate and original disk immutable')
 write(O/'ACTUAL_RENDER_ONLY_RECEIPT.json',{'state':'ACTUAL_GATEWAY_FRONTAGE_R4_EXCLUSIVE_MATCHED_FOUR_FRAMES_NO_SAVE_NOT_ART','model_sha256':sha(m),'final_receipt_sha256':q['final_sha256'],'independent_reopen_sha256':q['independent_reopen_sha256'],'prior_render_receipt_sha256':q['prior_render_receipt_sha256'],'actual_preflight_sha256':q['actual_preflight_sha256'],'actual_source_visibility_sha256':pf['actual_source_visibility_sha256'],'actual_protected_rays_sha256':pf['actual_protected_rays_sha256'],'candidate_canonical_before':before,'candidate_canonical_after':after,'model_and_original_disk_unchanged':True,'frames':frames,'scope':'four real official matched Blender views, no saved scene/geometry/material mutation and no art/native approval'})
 print('GATEWAY_FRONTAGE_RENDER_ONLY_COMPLETE',len(frames),flush=True)
if __name__=='__main__':main()
