"""Copy-only exact saved model recovery, no art or asset acceptance."""
import os,sys,hashlib,json,struct as binary_struct,zlib
from pathlib import Path
P=Path(os.path.abspath(__file__)).parent
D=P.parent/'floorfall_cloud_r12_ivy_E1E_context_diagnostic_r1d'
A=P.parent/'floorfall_cloud_r12_ivy_E2_context_source_r1c'
def H(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def fresh(name):p=P/name;assert not os.path.lexists(p);return p
def png(p):
 d=p.read_bytes();assert d[:8]==b'\x89PNG\r\n\x1a\n';i=8;chunks=0;seen_ihdr=seen_iend=False;idat=[]
 while i<len(d):
  assert i+12<=len(d);n,t=binary_struct.unpack_from('>I4s',d,i);assert i+12+n<=len(d)
  q=d[i+8:i+8+n];assert zlib.crc32(t+q)&0xffffffff==binary_struct.unpack_from('>I',d,i+8+n)[0];i+=12+n;chunks+=1
  if t==b'IHDR':assert not seen_ihdr and chunks==1 and binary_struct.unpack('>IIBBBBB',q)==(1920,1080,8,2,0,0,0);seen_ihdr=True
  if t==b'IDAT':idat.append(q)
  if t==b'IEND':assert n==0;seen_iend=True;break
 assert i==len(d) and seen_ihdr and seen_iend and idat
 raw=zlib.decompress(b''.join(idat));assert len(raw)==1080*(1920*3+1) and all(raw[j*(1920*3+1)] in range(5) for j in range(1080))
 return {'sha256':H(p),'bytes':len(d),'dimensions':[1920,1080],'RGB8':True,'all_chunk_crc':True,'zlib_scanlines_verified':True,'chunks':chunks}
assert os.environ.get('IVY_CONTEXT_RECOVERY')=='R1E_EXACT_SAVED_COPY'
plan=P/'PRIOR_INPUTS.json';assert H(plan)==os.environ['IVY_PRIOR_SHA256'];prior=json.loads(plan.read_text())
for rel,row in prior.items():q=P.parent/rel;assert q.stat().st_size==row['bytes'] and H(q)==row['sha256']
copy=P/'CONTEXT_R5_INPUT.blend';assert H(copy)==H(D/'CONTEXT_R5.blend')=='fa48f2f7c51e643324346619cb320ac27b741ebc10f5bfcc4306a510686c26e5'
old=json.loads((D/'ACTUAL_CONTEXT_READBACK.json').read_text());street_png=png(D/'STREET_CONTEXT.png')
for p in ['CLOSE_CONTEXT.png','CLOSE_CONTEXT.png.frame.json','STREET_CONTEXT.png.frame.json','RECOVERY_READBACK.json','ACTUAL_CONTEXT_RECOVERY_RECEIPT.json','CONTEXT_R5_INPUT.blend1','CONTEXT_R5_INPUT.blend@']:fresh(p)
sys.dont_write_bytecode=True;sys.path.insert(0,str(A));import adapter_r1c as ad
import bpy,numpy as np
from bpy_extras.object_utils import world_to_camera_view
assert Path(bpy.data.filepath).resolve()==copy;s=bpy.context.scene;bpy.context.view_layer.update()
def near(a,b,t=1e-6):return np.max(np.abs(np.asarray(a)-np.asarray(b)))<t
def exact(name):o=bpy.data.objects.get(name);assert o and o.name==name;return o
# Re-read the exact geometry, role assignments and UVs, not just the file SHA.
plant,hosts,proof,rec=ad.load();C=bpy.data.collections.get('R5 near L1 contextual growth');assert C and len(C.objects)==222
hostobjs=[exact(h['name']) for h in hosts];assert len(hostobjs)==21
for n in old['removed_exact_names']:assert n not in bpy.data.objects
for x in plant:
 o=exact('R5_context_'+x['name']);assert o in C.objects[:];me=o.data
 assert near(o.location,proof['root_world_m']) and o['R5_original_exact_mesh_name']==x['name'] and len(me.materials)==1
 assert np.array_equal(np.asarray([list(v.co)for v in me.vertices],np.float32),np.asarray(x['vertices'],np.float32))
 assert [list(f.vertices)for f in me.polygons]==x['triangles']
 uvname='Ivy_Atlas_UV' if x['role']=='ivy_leaf_atlas' else 'Ivy_Metric_Source_UV'
 expected=np.empty((len(me.loops),2),np.float32)
 for poly in me.polygons:
  for j,k in enumerate(poly.loop_indices):expected[k]=x['uv'][poly.index][j]
 ad.exact_named_uv(me,uvname,expected)
for h,o in zip(hosts,hostobjs):
 assert o.get('R5_context_exact_role')==h['role'] and [list(f.vertices)for f in o.data.polygons]==h['triangles'] and len(o.data.materials)==1
 if h['role']=='cast':
  from mathutils import Vector
  me=o.data;assert me.materials[0].name=='CC0 FineScuffed cast substrate proxy actual 2K'
  expected=np.empty((len(me.loops),2),np.float32)
  for poly in me.polygons:
   N=(o.matrix_world.to_3x3().inverted().transposed()@poly.normal).normalized();ref=Vector((0,0,1))if abs(N.z)<.88 else Vector((0,1,0));T=ref.cross(N).normalized();B=N.cross(T).normalized()
   for k in poly.loop_indices:
    w=o.matrix_world@me.vertices[me.loops[k].vertex_index].co;expected[k]=(w.dot(T)/1.6,w.dot(B)/1.6)
  ad.exact_named_uv(me,'ScanMetricPBR',expected)
actual=ad.actual_context_check(hostobjs,C,s)
assert actual==old['actual_context'],(actual,old['actual_context'])
FC=bpy.data.materials['CC0 FineScuffed cast substrate proxy actual 2K']
for row in old['actual_unchanged_FC_images']:
 n=FC.node_tree.nodes[row['node']];im=n.image;q=Path(bpy.path.abspath(im.filepath)).resolve()
 assert q==Path(row['source_path']) and tuple(im.size)==(2048,2048) and H(q)==row['sha256'] and im.colorspace_settings.name==row['colorspace']
# The exact saved copy must retain the same light, world, street camera, render configuration.
street=exact('Street eye');close=exact('R5 contextual close grazing')
assert s.camera==street and near([list(r)for r in street.matrix_world],old['actual_fixed_street_matrix']) and abs(street.data.lens-27)<1e-6
assert near(close.location,(.05,-2.65,5.20)) and abs(close.data.lens-35)<1e-6
pv=[o.matrix_world@v.co for o in C.objects for v in o.data.vertices];pr=np.array([list(world_to_camera_view(s,close,v))for v in pv])
assert near([pr.min(0),pr.max(0)],old['actual_close_projection'])
assert s.render.engine=='CYCLES' and s.cycles.device=='CPU' and s.cycles.samples==40 and not s.cycles.use_denoising and s.render.threads_mode=='FIXED' and s.render.threads==4
assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(1920,1080,100) and s.render.image_settings.file_format=='PNG' and s.render.image_settings.color_mode=='RGB' and s.render.image_settings.color_depth=='8'
def camera_dict(o):return {'camera':o.name,'matrix':[list(r)for r in o.matrix_world],'lens':o.data.lens}
street_png.update(camera_dict(street))
with fresh('STREET_CONTEXT.png.frame.json').open('x')as f:json.dump(street_png,f,indent=2)
read={'state':'ACTUAL_RELOAD_EXACT_SAVED_COPY_READBACK_NOT_ART','prior_context_readback_sha256':H(D/'ACTUAL_CONTEXT_READBACK.json'),'input_copy_sha256':H(copy),'plant_meshes':len(C.objects),'host_meshes':len(hostobjs),'actual_context':actual,'actual_close_projection':[pr.min(0).tolist(),pr.max(0).tolist()],'actual_original_street_crc':street_png,'actual_saved_light_names':[o.name for o in s.objects if o.type=='LIGHT'],'actual_saved_world':s.world.name,'no_geometry_edits':True}
with fresh('RECOVERY_READBACK.json').open('x')as f:json.dump(read,f,indent=2)
# The prior street is not rendered again or re-copied; only missing frame, never modify saved copy.
s.camera=close;s.render.filepath=str(fresh('CLOSE_CONTEXT.png'));bpy.ops.render.render(write_still=True);ev=png(P/'CLOSE_CONTEXT.png');ev.update(camera_dict(close))
with fresh('CLOSE_CONTEXT.png.frame.json').open('x')as f:json.dump(ev,f,indent=2)
for rel,row in prior.items():q=P.parent/rel;assert q.stat().st_size==row['bytes'] and H(q)==row['sha256']
assert H(copy)==H(D/'CONTEXT_R5.blend')
with fresh('ACTUAL_CONTEXT_RECOVERY_RECEIPT.json').open('x')as f:json.dump({'state':'ACTUAL_COPY_CONTEXT_DIAGNOSTIC_RECOVERED_NOT_NATIVE_NOT_ART','actual_frames':{'prior_STREET_CONTEXT.png':street_png,'CLOSE_CONTEXT.png':ev},'prior_street_path':str(D/'STREET_CONTEXT.png'),'original_unchanged':True,'same_blend_sha256':H(copy),'actual_samples':40,'threads':4,'actual_recovery_readback_sha256':H(P/'RECOVERY_READBACK.json')},f,indent=2)
