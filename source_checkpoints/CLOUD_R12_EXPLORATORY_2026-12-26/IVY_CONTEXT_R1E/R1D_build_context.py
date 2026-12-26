"""Copy-only actual E1E contextual R5 diagnostic, not production. Root slot required."""
import sys,os,json,hashlib,math,struct,zlib
from pathlib import Path
P=Path(os.path.abspath(__file__)).parent;R=P.parent/'floorfall_cloud_r12_facade_E1E';A=P.parent/'floorfall_cloud_r12_ivy_E2_context_source_r1c';IV=P.parent/'floorfall_cloud_r12_ivy_cluster'
def H(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
OUTS=('CONTEXT_R5.blend','STREET_CONTEXT.png','CLOSE_CONTEXT.png','STREET_CONTEXT.png.frame.json','CLOSE_CONTEXT.png.frame.json','ACTUAL_CONTEXT_READBACK.json','ACTUAL_CONTEXT_RECEIPT.json')
def plain(p,require=True):
 p=Path(p);assert p.is_absolute() and '..' not in p.parts
 for q in reversed([p,*p.parents]):
  if not os.path.lexists(q):assert not require;continue
  assert not q.is_symlink(),q
 if require:assert p.exists()
 return p
plain(P);assert os.environ.get('IVY_CONTEXT_DIAG')=='E1E_EXACT_COPY_R1D' and all(not os.path.lexists(P/n)for n in OUTS+('CONTEXT_R5.blend1','CONTEXT_R5.blend@','E1E_INPUT.blend1','E1E_INPUT.blend@')) and plain(P/'render_context.log').is_file()
plan=plain(P/'SOURCE_PLAN.json');assert H(plan)==os.environ.get('IVY_CONTEXT_PLAN_SHA256');planrows=json.loads(plan.read_text())['exact_source_inputs']
for rel,row in planrows.items():
 q=plain(P.parent/rel);assert q.is_file() and q.stat().st_size==row['bytes'] and H(q)==row['sha256']
for p,h in [(R/'facade_r12E1E.blend','aa9df5fe70b27d85e4d7d02ecb7b03dff54397ebec58086920717429a015c489'),(P/'E1E_INPUT.blend','aa9df5fe70b27d85e4d7d02ecb7b03dff54397ebec58086920717429a015c489'),(R/'ACTUAL_EXPLORATORY_RECEIPT.json','889cffead6420274ab783401343f0a17605302af06fd7803e7fee0bea89be781'),(R/'SCAN_BINDING_RECEIPT.json','cc7f12593caf4c47aecb0639e197e3a6fdda863bc047e503f68264624517aa95'),(R/'IVY_BINDING_RECEIPT.json','f25b25b4526fa7812c521960f961f7c37e2a49bc65e54122c6bf1d50854cf30d'),(R/'build_facade_E1E.py','4d03d7b5adc04477dfc9943bcdfc171e3ceadc36b5352859fc4539def4674981'),(A/'adapter_r1c.py','5bb7c663fdba0c94c73ab345e67b15697aa97d570dc332b85d7c359f66800ef4'),(IV/'PURE_SOURCE_IVY_R3_RECEIPT.json','c8b74aa1e09e66c208c6c1704a87f9b5ae37e1e2003b472a623aabe734842df8')]:assert H(p)==h
sys.dont_write_bytecode=True;sys.path.insert(0,str(A));import adapter_r1c as ad
import bpy,numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
assert Path(bpy.data.filepath).resolve()==(P/'E1E_INPUT.blend').resolve();s=bpy.context.scene;bpy.context.view_layer.update();before=set(o.name for o in s.objects);light_before={o.name:([list(r)for r in o.matrix_world],o.data.energy,list(o.data.color))for o in s.objects if o.type=='LIGHT'};world_before=s.world.name

def exact(n):o=bpy.data.objects.get(n);assert o is not None and o.name==n,n;return o
def bounds(o):V=np.asarray([list(o.matrix_world@v.co)for v in o.data.vertices]);return [V.min(0),V.max(0)]
def near(a,b,t=2e-5):return np.max(np.abs(np.asarray(a)-np.asarray(b)))<t
pier=exact('L1_mixed_pier_3');assert pier.type=='MESH' and near(bounds(pier),[[2.02,0,3.36],[2.81,.36,6.34]]) and len(pier.data.polygons)==6 and len(pier.data.materials)==1
FC=pier.data.materials[0];role=json.loads((R/'SCAN_BINDING_RECEIPT.json').read_text())['actual_mesh_assignments']['L1_mixed_pier_3'];assert FC.name==role['new_role']=='CC0 FineScuffed cast substrate proxy actual 2K' and role['physical_UV_repeat_m']==1.6
# Preserve exact old original CC0 scan roles; actual image source paths and hash from manifest.
SM=P.parent/'floorfall_cloud_cc0_smoothcast_r12';manifest=SM/'SOURCE_MANIFEST.json';assert H(manifest)=='8e08c54f495535017740f07f7c42fab52e2013dda409e6d1bd8d4d39d01d1dd4';raw=json.loads(manifest.read_text());rrows=raw['sets']['scuffed_cement']['actual_2k_role_files'];assert set(rrows)=={'diff','nor_gl','rough'};print('source manifest roles',list(rrows))
# Actual scan binding receipt is authoritative for exact path and hashes; source material object retained unchanged.
role_images=[]
for tex in FC.node_tree.nodes:
 if tex.type=='TEX_IMAGE':
  im=tex.image;assert im is not None and tuple(im.size)==(2048,2048);p=Path(bpy.path.abspath(im.filepath)).resolve();assert p.is_file()and p.is_relative_to(SM);matches=[(r,row)for r,row in rrows.items()if p.name==row['file']];assert len(matches)==1;rr,row=matches[0];assert H(p)==row['sha256']and p.stat().st_size==row['bytes']and im.colorspace_settings.name==('sRGB'if rr=='diff'else'Non-Color');role_images.append({'node':tex.name,'role':rr,'source_path':str(p),'sha256':H(p),'colorspace':im.colorspace_settings.name})
assert len(role_images)==3 and {x['role']for x in role_images}==set(rrows)
oldcradle=[('Ivy real cast cradle seated back',(2.18,-.019,5.813),(.13,.064,.075)),('Ivy cradle real bottom',(2.18,-.075,5.773),(.16,.10,.025)),('Ivy real fractured niche side',(2.108,-.075,5.808),(.016,.10,.07)),('Ivy real fractured niche side.001',(2.252,-.075,5.808),(.016,.10,.07)),('Ivy real low retaining edge',(2.18,-.125,5.795),(.16,.015,.043)),('Ivy damp rooted soil pocket',(2.18,-.047,5.808),(.129,.09,.045))]
cradle=[]
for n,loc,dim in oldcradle:
 o=exact(n);assert near(o.location,loc)and near(o.dimensions,dim),(n,list(o.location),list(o.dimensions));cradle.append(o)
soil=cradle[-1].data.materials[0];assert soil is not None
seam=exact('repaired vertical cast seam.006');assert near(seam.location,(2.40,-.025,4.74))and near(seam.dimensions,(.075,.055,2.64))
C=bpy.data.collections.get('R12_IVY_SOURCE_ONLY_parapet_hanging_drape');assert C is not None and len(C.objects)==61
oldrec=json.loads((IV/'PURE_SOURCE_IVY_R3_RECEIPT.json').read_text())['variants']['parapet_hanging_drape'];assert set(o.name for o in C.objects)==set(oldrec['geometry']);assert all(near(o.location,(2.18,0,5.82))and len(o.users_collection)==1 and len(o.data.polygons)==oldrec['geometry'][o.name]['triangles']for o in C.objects)
assert len(pier.users_collection)==1;struct=pier.users_collection[0];street=exact('Street eye');assert street.type=='CAMERA' and near(street.location,(-6.85,-3.30,1.67))and abs(street.data.lens-27)<1e-6;street_matrix=[list(r)for r in street.matrix_world]
removed=[pier.name,seam.name]+[o.name for o in cradle]+[o.name for o in C.objects];assert len(removed)==69 and len(set(removed))==69
for o in [pier,seam]+cradle+list(C.objects):bpy.data.objects.remove(o,do_unlink=True)
bpy.data.collections.remove(C);assert all(n not in bpy.data.objects for n in removed)
# New triangle host explicitly dedicated FC binder. Soil stays old physically rooted soil material.
newpier=ad.emit_pier(FC,soil,struct);cast_rows=[]
for o in newpier:
 if o['R5_context_exact_role']=='cast':cast_rows.append(ad.bind_context_fine_cast(o,FC))
 else:assert o.data.materials[0]==soil
assert len(cast_rows)==15 and len(newpier)==21
plant=ad.create_collection();bpy.context.view_layer.update();actual=ad.actual_context_check(newpier,plant,s)
assert light_before=={o.name:([list(r)for r in o.matrix_world],o.data.energy,list(o.data.color))for o in s.objects if o.type=='LIGHT'} and world_before==s.world.name and street_matrix==[list(r)for r in street.matrix_world]
assert set(o.name for o in s.objects)==before.difference(removed)|set(o.name for o in newpier)|set(o.name for o in plant.objects)
# Exact old street camera untouched. Supplemental close is honest grazing eye, aim at real source cluster center.
bpy.ops.object.camera_add(location=(.05,-2.65,5.20));close=bpy.context.object;close.name='R5 contextual close grazing';close.rotation_euler=(Vector((2.19,-.045,5.08))-close.location).to_track_quat('-Z','Y').to_euler();close.data.lens=35.;bpy.context.view_layer.update()
pv=[o.matrix_world@v.co for o in plant.objects for v in o.data.vertices];p=np.array([list(world_to_camera_view(s,close,v))for v in pv]);assert p[:,2].min()>0 and p[:,0].min()>0 and p[:,0].max()<1 and p[:,1].min()>0 and p[:,1].max()<1,(p.min(0),p.max(0))
assert H(R/'facade_r12E1E.blend')==H(P/'E1E_INPUT.blend');read={'state':'ACTUAL_COPY_ONLY_CONTEXT_DIAGNOSTIC_NOT_NATIVE_NOT_ART','original_sha256':H(R/'facade_r12E1E.blend'),'removed_exact_names':removed,'actual_cast_triangle_scan_rows':cast_rows,'actual_unchanged_FC_images':role_images,'actual_context':actual,'actual_fixed_street_matrix':street_matrix,'actual_close_projection':[p.min(0).tolist(),p.max(0).tolist()],'actual_no_new_lights':True,'unchanged_original_copy_input':True}
with (P/'ACTUAL_CONTEXT_READBACK.json').open('x')as f:json.dump(read,f,indent=2)
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=40;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=4;s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.camera=street;s.render.filepath=str(P/'STREET_CONTEXT.png');assert all(not os.path.lexists(P/n)for n in ('CONTEXT_R5.blend','CONTEXT_R5.blend1','CONTEXT_R5.blend@'));bpy.ops.wm.save_as_mainfile(filepath=str(P/'CONTEXT_R5.blend'))
def png(p):
 d=p.read_bytes();assert d[:8]==b'\x89PNG\r\n\x1a\n';i=8;count=0
 while i<len(d):
  n,t=struct.unpack_from('>I4s',d,i);q=d[i+8:i+8+n];assert zlib.crc32(t+q)&0xffffffff==struct.unpack_from('>I',d,i+8+n)[0];i+=12+n;count+=1
  if t==b'IHDR':assert struct.unpack('>IIBBBBB',q)[:4]==(1920,1080,8,2)
  if t==b'IEND':break
 assert i==len(d) and t==b'IEND';return {'sha256':H(p),'bytes':len(d),'dimensions':[1920,1080],'RGB8':True,'all_chunk_crc':True,'chunks':count}
frames={}
for cam,name in [(street,'STREET_CONTEXT.png'),(close,'CLOSE_CONTEXT.png')]:
 s.camera=cam;s.render.filepath=str(P/name);assert not os.path.lexists(P/name)and not os.path.lexists(P/(name+'.frame.json'));bpy.ops.render.render(write_still=True);ev=png(P/name);ev.update({'camera':cam.name,'matrix':[list(r)for r in cam.matrix_world],'lens':cam.data.lens});frames[name]=ev
 with (P/(name+'.frame.json')).open('x')as f:json.dump(ev,f,indent=2)
assert H(R/'facade_r12E1E.blend')==H(P/'E1E_INPUT.blend')=='aa9df5fe70b27d85e4d7d02ecb7b03dff54397ebec58086920717429a015c489'
with (P/'ACTUAL_CONTEXT_RECEIPT.json').open('x')as f:json.dump({'state':'ACTUAL_COPY_CONTEXT_DIAGNOSTIC_NOT_NATIVE_NOT_ART','actual_frames':frames,'readback_sha256':H(P/'ACTUAL_CONTEXT_READBACK.json'),'blend_sha256':H(P/'CONTEXT_R5.blend'),'original_unchanged':True,'actual_samples':40,'threads':4},f,indent=2)
