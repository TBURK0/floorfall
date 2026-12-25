"""Isolated exploratory roof module review; no project/native/game/AAA admission."""
import sys,os,math,json,hashlib,struct,zlib,time,importlib.util
from pathlib import Path
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

BASE=Path(__file__).resolve().parent.parent
MODULE=BASE/'floorfall_cloud_r12_roof_service_cluster_R2B'
SRC=MODULE/'roof_service_cluster_r2b.py'
PROOF=MODULE/'SOURCE_GEOMETRY_RECEIPT.json'
SRC_SHA='8017113f71e302ab94e36d4464514717c6d48d9931cb164d63fe54b17c8730ea'
PROOF_SHA='1cd1dcc4643b6ae19efdca7ee2c6152122837703673c8b2fc22a8c7b23b281e9'
UV_OBS=BASE/'floorfall_cloud_r12_roof_uv_observation'/'actual_20261225T090326_c2786552-eebd-4e02-bb3b-181155cc9d12'/'ACTUAL_UV_OBSERVATION.json'
UV_OBS_SHA='9f91d5b0df2976c0d1c3703b810f95b74fb11ab83a18455cfa9a18bb382544a2'
PRIOR_FAIL=BASE/'floorfall_cloud_r12_roof_service_review_R1B'/'actual_20261225T085944_631e7b38-7cd0-4138-abf2-aba036d8c72c.log'
PRIOR_FAIL_SHA='99964cb83b986d75c541ab9e97b84dcec76e6e6d8a17c3c93990628e8e4fcaed'
R1C=BASE/'floorfall_cloud_r12_roof_service_review_R1C'/'actual_20261225T090713_c568f816-489e-4096-a038-102261fe81f4'
R1C_PINS={'ACTUAL_RENDER_RECEIPT.json':'ae13987b0bff9c16da057ec152dab0cd901342258d190b3f7262d21db328557b','ACTUAL_SOURCE_AND_STAGE.json':'dc87614397129a714ecb06123542ff52f4afa4657c5dcf69f94dd0519eb44615','roof_hero.png':'7abfdac276be84dd1929b9e30caaf20201e79be5c71f934c34a26ef23b5e9f2f','machinery_close.png':'0269b34d0b0c283f0b1d0083b028f24e2bb4f804ae8d7bb37d4a94b9788925fc'}
NOTE=BASE/'floorfall_cloud_r12_review'/'ROOF_R1C_INDEPENDENT_CRITIQUE.md'
NOTE_SHA='d41a335458b4d5d5d8520b9ab92459abc16f7af96bb7ff36690152f4ce7ffd66'
CAMERAS={
 'roof_hero':{'eye':(6.45,-5.15,3.75),'target':(2.30,1.64,.70),'lens_mm':35.0},
 'machinery_close':{'eye':(2.12,-1.80,1.52),'target':(2.23,1.62,.94),'lens_mm':32.0},
}
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save_json(p,data):
 assert not os.path.lexists(p)
 with p.open('x')as f:f.write(json.dumps(data,indent=2)+'\n')
def png_proof(p):
 b=p.read_bytes();assert b[:8]==b'\x89PNG\r\n\x1a\n';i=8;types=[];idat=0
 while i<len(b):
  n=struct.unpack_from('>I',b,i)[0];t=b[i+4:i+8];start=i+8;end=start+n
  assert end+4<=len(b) and zlib.crc32(t+b[start:end])&0xffffffff==struct.unpack_from('>I',b,end)[0]
  types.append(t)
  if t==b'IHDR':
   assert len(types)==1 and n==13
   w,h,depth,color,compression,filtering,interlace=struct.unpack('>IIBBBBB',b[start:end]);assert(w,h,depth,color,compression,filtering,interlace)==(1920,1080,8,2,0,0,0)
  if t==b'IDAT':idat+=n
  i=end+4
  if t==b'IEND':assert n==0 and i==len(b);break
 assert types[-1]==b'IEND' and idat>0
 return {'path':p.name,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'dimensions':[w,h],'all_png_chunk_crc_pass':True}

def main():
 assert bpy.app.version[:3]==(4,3,2)
 args=sys.argv[sys.argv.index('--')+1:]
 assert len(args)==2 and args[0]=='--actual-roof-r2-review'
 out=Path(args[1]);assert out.is_absolute() and '..'not in out.parts and not os.path.lexists(out) and out.parent==MODULE and out.name.startswith('actual_') and out.parent.is_dir()
 assert not any(p.is_symlink() for p in [out,*out.parents])
 for n,h in R1C_PINS.items():assert H(R1C/n)==h
 assert H(NOTE)==NOTE_SHA
 assert H(SRC)==SRC_SHA and H(PROOF)==PROOF_SHA and H(UV_OBS)==UV_OBS_SHA and H(PRIOR_FAIL)==PRIOR_FAIL_SHA
 old=json.loads(PROOF.read_text());assert old['source_sha256']==SRC_SHA and old['parts']==111 and old['triangles']==10100
 out.mkdir(exist_ok=False)
 spec=importlib.util.spec_from_file_location('roof_service_original_source',SRC);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
 # Exact source geometry and role inputs. Source proof is repeated independently of renderer.
 rerun=json.loads(json.dumps(mod.proof()));assert rerun==old
 maps=mod.source_maps();rawparts,seats,host=mod.generate();parts=mod.explicit_triangles(rawparts,maps)
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene; s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
 coll=mod.build_bpy(s,origin=(0.,0.,0.),yaw_radians=0.)
 objects={o.name:o for o in coll.objects if o.type=='MESH'}
 assert set(objects)==set(parts)
 roles=mod.MATERIAL_NAMES
 mesh_receipts={};tangent_min=1.;tris=0;loops=0
 for n,p in parts.items():
  o=objects[n];me=o.data
  assert len(me.vertices)==len(p['v']) and [tuple(q.vertices)for q in me.polygons]==[tuple(q)for q in p['f']]
  assert all(len(q.vertices)==3 and not q.use_smooth for q in me.polygons) and p['source_ordered_boundary_preserved']
  assert max(abs(a-b)for v,q in zip(me.vertices,p['v'])for a,b in zip(v.co,q))<=2e-6
  assert o.location.length==0 and o.rotation_euler.to_quaternion().angle==0 and tuple(o.scale)==(1.,1.,1.)
  assert len(me.materials)==1 and me.materials[0].name==roles[p['role']]
  period=maps['rusty_metal_04']['physical_width_m'] if p['role']in mod.HYBRID|{'oxide'} else maps['scuffed_cement']['physical_width_m']if p['role']=='repair_concrete'else 1.
  expected_rows=[]
  for poly in me.polygons:
   coords,U,V,N,pp=p['charts'][poly.index];assert pp==period
   for idx,xy in zip(poly.loop_indices,coords):expected_rows.append((idx,tuple(xy),U,V,N))
  assert [row[0]for row in expected_rows]==list(range(len(me.loops)))
  def fresh_uv_values():
   # Blender4.3.2 actual observation proves retained RNA layer invalidation at calc_tangents.
   # Query exact actual named layer anew at every phase; do not reuse proxy across mutation.
   uv=me.uv_layers.get('ScanMetricPBR');assert uv is not None and uv.active_render
   legacy=[tuple(uv.data[idx].uv)for idx,xy,U,V,N in expected_rows]
   modern=[tuple(uv.uv[idx].vector)for idx,xy,U,V,N in expected_rows]
   assert legacy==modern
   err=max(max(abs(a-b)for a,b in zip(v,row[1]))for v,row in zip(legacy,expected_rows))
   assert err<2e-6,(n,err)
   return legacy,err
  pre_uv,pre_err=fresh_uv_values()
  me.calc_tangents(uvmap='ScanMetricPBR')
  after_uv,after_err=fresh_uv_values();assert after_uv==pre_uv
  mesh_min=1.
  for idx,xy,U,V,N in expected_rows:
   q=me.loops[idx];T=tuple(q.tangent);B=tuple(q.bitangent)
   mesh_min=min(mesh_min,mod.dot(T,U),mod.dot(B,V),mod.dot(mod.cross(T,B),N),q.bitangent_sign)
  assert mesh_min>.999,(n,mesh_min)
  loops+=len(me.loops);tangent_min=min(tangent_min,mesh_min);me.free_tangents()
  free_uv,free_err=fresh_uv_values();assert free_uv==pre_uv
  uv_err=max(pre_err,after_err,free_err);assert uv_err<2e-6,(n,uv_err)
  me.calc_loop_triangles()
  assert len(me.loop_triangles)==p['triangles']<=17000
  tris+=len(me.loop_triangles)
  mesh_receipts[n]={'actual_triangles':len(me.loop_triangles),'role':p['role'],'minimum_GL_tangent_basis_dot':mesh_min,'actual_UV_max_abs':uv_err,'fresh_named_legacy_modern_values_exact_equal_pre_calc_post_calc_post_free':True}
 assert tris==10100
 all_actual=[tuple(v.co)for obj in objects.values()for v in obj.data.vertices]
 actual_extents=[[min(v[i]for v in all_actual)for i in range(3)],[max(v[i]for v in all_actual)for i in range(3)]]
 assert max(abs(a-b)for qr,qs in zip(actual_extents,old['part_bounds_m'])for a,b in zip(qr,qs))<2e-6
 # Verify exact shader connections after actual build, including normal-map named UV and color role.
 shader_receipts={}
 def source(socket,typ):
  assert len(socket.links)==1
  node=socket.links[0].from_node;assert node.type==typ;return node
 for role,asset in [('oxide','rusty_metal_04'),('repair_concrete','scuffed_cement')]+[(r,'rusty_metal_04')for r in sorted(mod.HYBRID)]:
  m=bpy.data.materials[roles[role]];bs=m.node_tree.nodes.get('Principled BSDF')
  if role in mod.HYBRID:
   base=source(bs.inputs['Base Color'],'MIX_RGB');rough=source(bs.inputs['Roughness'],'MIX_RGB');metal=source(bs.inputs['Metallic'],'MIX_RGB')
   bump=source(bs.inputs['Normal'],'BUMP');normal=source(bump.inputs['Normal'],'NORMAL_MAP')
   nmix=source(normal.inputs['Color'],'MIX_RGB')
   assert [x.name for x in (base,rough,metal,nmix)]==['R2_masked_diffuse','R2_masked_roughness','R2_masked_metallic','R2_masked_GL_normal']
   masks=[source(x.inputs[0],'MATH')for x in(base,rough,metal,nmix)]
   assert all(x==masks[0]for x in masks)and masks[0].name=='R2_SHARED_PHYSICAL_EXPOSURE_MASK'
   tx={r:source(x.inputs[2],'TEX_IMAGE')for r,x in zip(('diff','rough','metal','nor_gl'),(base,rough,metal,nmix))}
   assert tuple(nmix.inputs[1].default_value)==(.5,.5,1.,1.)
   shader_receipts[role+'/shared_mask']={'shared_identical_four_channel_pointer':True,'name':masks[0].name,'source_role':'bounded physical exposure from actual local geometry coordinates, not visual pixel segmentation'}
  else:
   normal=source(bs.inputs['Normal'],'NORMAL_MAP')
   tx={'diff':source(bs.inputs['Base Color'],'TEX_IMAGE'),'rough':source(bs.inputs['Roughness'],'TEX_IMAGE'),'nor_gl':source(normal.inputs['Color'],'TEX_IMAGE')}
   if asset=='rusty_metal_04':tx['metal']=source(bs.inputs['Metallic'],'TEX_IMAGE')
   else:assert not bs.inputs['Metallic'].is_linked and bs.inputs['Metallic'].default_value==0
  assert normal.space=='TANGENT' and normal.uv_map=='ScanMetricPBR'
  assert set(tx)==set(maps[asset]['roles'])
  for r,node in tx.items():
   row=maps[asset]['roles'][r];im=node.image;actual=Path(bpy.path.abspath(im.filepath)).resolve();expected=(BASE/row['relative_path']).resolve()
   assert actual==expected and H(actual)==row['sha256'] and actual.stat().st_size==row['bytes']
   assert list(im.size)==[2048,2048] and im.source=='FILE' and im.packed_file is None
   assert im.colorspace_settings.name==('sRGB'if r=='diff'else'Non-Color')
   assert node.extension=='REPEAT' and node.projection=='FLAT'
   uvnode=source(node.inputs['Vector'],'UVMAP');assert uvnode.uv_map=='ScanMetricPBR'
   shader_receipts[role+'/'+asset+'/'+r]={'actual_path':str(actual.relative_to(BASE)),'sha256':row['sha256'],'size':list(im.size),'color_space':im.colorspace_settings.name,'named_UV':'ScanMetricPBR'}
 # Emit exact previously virtual sample host as an independent actual review object.
 support=bpy.data.collections.new('Standalone sample roof slab only');s.collection.children.link(support)
 me=bpy.data.meshes.new('Exact virtual roof receiver review geometry');me.from_pydata(host['v'],[],host['f']);me.update()
 slab=bpy.data.objects.new(me.name,me);support.objects.link(slab);me.materials.append(bpy.data.materials[roles['concrete']])
 assert len(me.vertices)==8 and len(me.polygons)==6
 assert min(v.co.z for v in me.vertices)<-.19 and max(v.co.z for v in me.vertices)==0
 # Every original virtual roof witness is now inside measured actual slab bbox and original built module.
 roots=[(n,w)for n,parent,w in seats if parent=='VIRTUAL_ROOF']
 for n,w in roots:
  assert 0<w[0]<4.6 and 0<w[1]<3.2 and -.20<w[2]<0
  assert mod.interior(w,parts[n])[0]
 assert all(o.type!='LIGHT' for o in s.objects)
 # Single natural diffuse cool overcast environment, zero invented practical or area source.
 world=bpy.data.worlds.new('Cool natural overcast sky');world.use_nodes=True
 bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.54,.64,.67,1);bg.inputs[1].default_value=1.15;s.world=world
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=32;s.cycles.use_adaptive_sampling=False;s.cycles.use_denoising=False;s.cycles.seed=179
 s.render.threads_mode='FIXED';s.render.threads=4
 s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8';s.render.film_transparent=False
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.35
 s.render.use_compositing=False;s.render.use_sequencer=False
 camrec={}
 for name,c in CAMERAS.items():
  d=bpy.data.cameras.new(name);d.lens=c['lens_mm'];d.sensor_width=36.;d.sensor_fit='HORIZONTAL'
  o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=c['eye'];o.rotation_euler=(Vector(c['target'])-o.location).to_track_quat('-Z','Y').to_euler();s.camera=o
  bpy.context.view_layer.update()
  def projected(q):return tuple(world_to_camera_view(s,o,Vector(q)))
  if name=='roof_hero':
   points=[projected(v.co) for obj in [*objects.values(),slab] for v in obj.data.vertices]
   assert all(.015<p[0]<.985 and .015<p[1]<.985 and p[2]>0 for p in points),('hero framing',min(x[0]for x in points),max(x[0]for x in points),min(x[1]for x in points),max(x[1]for x in points))
  else:
   # Close shot intentional crop; both focal assembly centers must be within the image.
   assert all(.06<p[0]<.94 and .10<p[1]<.90 and p[2]>0 for p in map(projected,[(1.23,1.84,1.03),(3.17,1.20,.99)]))
  camrec[name]={**c,'actual_camera_location':list(o.location),'actual_rotation_euler':list(o.rotation_euler),'actual_sensor_width':d.sensor_width}
  if name=='roof_hero':hero=o
 s.camera=hero
 # Editable candidate scene, actual validated geometry/materials with external exact maps.
 blend=out/'roof_R2_editable.blend';assert not os.path.lexists(blend);bpy.ops.wm.save_as_mainfile(filepath=str(blend),relative_remap=False);assert blend.is_file() and blend.stat().st_size>100000
 save_json(out/'ACTUAL_SOURCE_AND_STAGE.json',{'state':'EXPLORATORY_ACTUAL_MODULE_SOURCE_VALIDATION_NOT_NATIVE_NOT_ART','source_sha256':SRC_SHA,'source_receipt_sha256':PROOF_SHA,'prior_actual_R1C_pins':R1C_PINS,'prior_independent_note_sha256':NOTE_SHA,'actual_editable_blend_sha256':H(blend),'actual_editable_blend_bytes':blend.stat().st_size,'pure_source_replayed_equal':True,'exact_source_triangle_topology_and_flat_faces':True,'prior_actual_UV_proxy_observation_sha256':UV_OBS_SHA,'prior_actual_failed_log_sha256':PRIOR_FAIL_SHA,'actual_meshes':len(objects),'actual_module_triangles':tris,'actual_tangent_loops':loops,'minimum_actual_GL_tangent_basis_dot':tangent_min,'meshes':mesh_receipts,'exact_CC0_graph_roles':shader_receipts,'actual_sample_roof_box_m':[[0,0,-.20],[4.6,3.2,0]],'actual_module_vertex_bounds_m':actual_extents,'source_module_bounds_match_actual':True,'actual_source_root_witness_count':len(roots),'camera_settings':camrec,'render_settings':{'engine':'Cycles CPU','threads':4,'samples':32,'seed':179,'denoise':False,'natural_overcast_environment_only':True,'no_light_objects':True,'actual_resolution':[1920,1080]},'scope':'sample host, not actual D4E roof, not native/game ready'})
 files={}
 for name in CAMERAS:
  s.camera=bpy.data.objects[name];png_target=out/(name+'.png');assert not os.path.lexists(png_target);s.render.filepath=str(png_target);start=time.perf_counter();bpy.ops.render.render(write_still=True)
  files[name]=dict(png_proof(out/(name+'.png')),render_wall_sec=time.perf_counter()-start)
  save_json(out/(name+'_FRAME_RECEIPT.json'),files[name])
 save_json(out/'ACTUAL_RENDER_RECEIPT.json',{'state':'EXPLORATORY_ACTUAL_TWO_VIEWS_NOT_NATIVE_NOT_AAA','source_stage_sha256':H(out/'ACTUAL_SOURCE_AND_STAGE.json'),'actual_frames':files})
 print('ROOF_SERVICE_R2_ACTUAL_RENDER_COMPLETE',flush=True)
if __name__=='__main__':main()
