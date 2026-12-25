"""Standalone corrected service span R2 sample host review. No native/game/AAA admission."""
import sys,os,math,json,hashlib,struct,zlib,time,runpy
from pathlib import Path
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;MODULE=BASE/'floorfall_cloud_r12_service_span_r2_joint_skin'
PINS={'service_span_r2.py':'4ab1f681a5554d41df2dbf7ddbb3d89baa941239845160ea3de86e34c7d5e46e','SOURCE_PLAN.json':'3b6c3ff3c4e3920b4b44d7e30e82ea92d7a795114a80825ac32784f711092f03'}
OLD_REVIEW=BASE/'floorfall_cloud_r12_service_span_review_r1'/'review_service_span.py'
OLD_REVIEW_SHA='372be67aaff628f629b7f314bfe6f855cba7e60449744dfbd2030916a9e23b5f'
ORIGIN=(3.37,0.,0.)
CAMERAS={'span_hero':{'eye':(10.,-9.,10.1),'target':(3.37,-2.8,6.85),'lens_mm':40.},
         'span_grazing':{'eye':(10.,-3.2,3.9),'target':(3.37,-2.8,6.8),'lens_mm':33.}}
MATERIAL_NAMES={'oxide':'Crossover CC0 oxidized steel','galvanised':'Crossover worn galvanised scalar study','paint_repair':'Crossover old maintenance enamel scalar study','host':'Sample CC0 FormSlab02 receiver concrete'}
def H(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def src():
 for n,h in PINS.items():assert H(MODULE/n)==h,n
 assert H(OLD_REVIEW)==OLD_REVIEW_SHA
 mod=runpy.run_path(str(MODULE/'service_span_r2.py'));p=mod['proof']()
 assert json.loads(json.dumps(p))==json.loads((MODULE/'SOURCE_PLAN.json').read_text())
 assert p['parts']==226 and p['triangles']==2712 and p['source_contact_count']==673 and p['new_F32_world_same_facing_pairs']==0
 prior=mod['prior']()
 parts,hosts,seats,changes=mod['generate'](prior)
 m={**prior,'generate':lambda:(parts,hosts,seats),'build_bpy':mod['build_bpy'],'coplanar':mod['coplanar'],'mask_rules':mod['mask_rules'],'mask_at':mod['mask_at']}
 # Same exact prior protected routes, source-only corrected geometry/material proof additional.
 base=prior['proof']()
 return m,{**p,'street_clear_prism_m':base['street_clear_prism_m'],'T_route_prism_m':base['T_route_prism_m']}
def proof():
 m,p=src();parts,hosts,seats=m['generate']();vv=[v for b in [*[q['bounds']for q in parts.values()],*hosts.values()]for v in m['world_vertices'](b,ORIGIN)]
 views={}
 for name,c in CAMERAS.items():
  f=m['unit'](m['sub'](c['target'],c['eye']));r=m['unit'](m['cross'](f,(0,0,1)));u=m['cross'](r,f);pts=[]
  for v in vv:
   q=m['sub'](v,c['eye']);z=m['dot'](q,f);assert z>0
   pts.append((.5+m['dot'](q,r)/z*c['lens_mm']/36,.5+m['dot'](q,u)/z*c['lens_mm']/36*1920/1080))
  ext=[[min(x[i]for x in pts)for i in(0,1)],[max(x[i]for x in pts)for i in(0,1)]]
  assert min(ext[0])>.015 and max(ext[1])<.985
  views[name]={**c,'camera_frame_xy_bounds':ext}
 return {'state':'SOURCE_ONLY_STANDALONE_SERVICE_SPAN_R2_REVIEW_NOT_NATIVE_NOT_ART','source_sha256':H(Path(__file__)),'exact_module_pins':PINS,'module_prior_proof':p,'sample_actual_receivers_local':hosts,'exact_R2_corrected_source_geometry':True,'sample_host_faces_and_metric_CC0_FormSlab02':True,'sample_host_scope':'two exact virtual receiver volumes materialized as isolated sample objects; neither foundation nor game site/upper access claim','camera_source_projection':views,'actual_required':['exact F32 mesh and quad order, fresh named legacy/modern UV before/calc/free, signed tangent/bitangent','exact CC0 source roles, raw color spaces, shared four channel physical weather mask, scalar original steel retained','actual all673 source seat overlaps incl two sample receivers, zero same-facing coplanar overlaps, protected street bounds','actual two1920 RGB CRC PNGs, editable blend and natural exit'],'controls':{'engine':'Cycles CPU','samples':32,'threads':4,'seed':179,'no_denoise':True,'world_only_cool_overcast':True,'view':'AgX Medium High Contrast exposure .35','no_fake_light':True}}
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
   w,h,d,c,co,fi,inter=struct.unpack('>IIBBBBB',b[start:end]);assert(w,h,d,c,co,fi,inter)==(1920,1080,8,2,0,0,0)
  if t==b'IDAT':idat+=n
  i=end+4
  if t==b'IEND':assert n==0 and i==len(b);break
 assert types[-1]==b'IEND' and idat>0
 return {'path':p.name,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'dimensions':[w,h],'all_png_chunk_crc_pass':True}
def actual(out):
 import bpy
 from mathutils import Vector
 from bpy_extras.object_utils import world_to_camera_view
 assert bpy.app.version[:3]==(4,3,2)
 source=proof();assert json.loads(json.dumps(source))==json.loads((HERE/'SOURCE_PLAN.json').read_text())
 m,p=src();parts,hosts,seats=m['generate']();maps=m['exact_inputs']();uv_name=m['UV_NAME']
 out.mkdir(exist_ok=False)
 bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
 coll=m['build_bpy'](s,origin=ORIGIN);objects={o.name:o for o in coll.objects if o.type=='MESH'};assert set(objects)==set(parts)
 # Exact two nominal receiver sockets become independent sample host boxes.
 support=bpy.data.collections.new('Standalone nominal receiver samples only');s.collection.children.link(support)
 host_mat=bpy.data.materials.new(MATERIAL_NAMES['host']);host_mat.use_nodes=True
 nt=host_mat.node_tree;n=nt.nodes;l=nt.links;bs=n.get('Principled BSDF');bs.inputs['Metallic'].default_value=0.
 uv=n.new('ShaderNodeUVMap');uv.uv_map=uv_name
 cfg=maps['concrete_slab_wall_02']
 for role,row in cfg['files'].items():
  assert role in ('diff','nor_gl','rough')
  im=bpy.data.images.load(str(BASE/row['path']),check_existing=False);im.colorspace_settings.name='sRGB'if role=='diff'else'Non-Color'
  tex=n.new('ShaderNodeTexImage');tex.image=im;tex.extension='REPEAT';l.new(uv.outputs['UV'],tex.inputs['Vector'])
  if role=='nor_gl':
   nm=n.new('ShaderNodeNormalMap');nm.space='TANGENT';nm.uv_map=uv_name;nm.inputs['Strength'].default_value=.50;l.new(tex.outputs['Color'],nm.inputs['Color']);l.new(nm.outputs['Normal'],bs.inputs['Normal'])
  else:l.new(tex.outputs['Color'],bs.inputs[{'diff':'Base Color','rough':'Roughness'}[role]])
 for name,b in hosts.items():
  vv=m['world_vertices'](b,ORIGIN);me=bpy.data.meshes.new(name);me.from_pydata(vv,[],m['world_faces']());me.update();assert not me.validate(verbose=False)
  ob=bpy.data.objects.new(name,me);support.objects.link(ob);me.materials.append(host_mat);objects[name]=ob
  ly=me.uv_layers.new(name=uv_name);ly.active_render=True
  for poly in me.polygons:
   U,V=m['metric_basis'](tuple(poly.normal))
   for idx in poly.loop_indices:
    v=tuple(me.vertices[me.loops[idx].vertex_index].co);ly.data[idx].uv=m['metric_uv'](v,U,V,cfg['width_m'])
 descriptors={**parts,**{n:{'bounds':b,'material':'host','tris':12}for n,b in hosts.items()}}
 meshrec={};actual_bounds={};tangent_min=1.;actual_tri=0;actual_loops=0
 for name,row in descriptors.items():
  ob=objects[name];me=ob.data;role=row['material']
  sv=m['world_vertices'](row['bounds'],ORIGIN);sf=m['world_faces']()
  assert len(me.vertices)==8 and [tuple(p.vertices)for p in me.polygons]==sf and all(not p.use_smooth for p in me.polygons)
  err=max(abs(a-b)for v,q in zip(me.vertices,sv)for a,b in zip(v.co,q));assert err<2e-6
  assert ob.location.length==0 and ob.rotation_euler.to_quaternion().angle==0 and tuple(ob.scale)==(1.,1.,1.)
  assert len(me.materials)==1 and me.materials[0].name==('R2 seated coating '+name if role=='oxide' else MATERIAL_NAMES[role])
  period=maps['rusty_metal_04']['width_m']if role=='oxide'else cfg['width_m']if role=='host'else 1.
  expected={}
  for poly in me.polygons:
   N=tuple(poly.normal);U,V=m['metric_basis'](N)
   for idx in poly.loop_indices:expected[idx]=(m['metric_uv'](sv[me.loops[idx].vertex_index],U,V,period),U,V,N)
  def observe():
   uv=me.uv_layers.get(uv_name);assert uv and uv.active_render and len(uv.data)==len(uv.uv)==len(expected)
   legacy=[tuple(uv.data[idx].uv)for idx in range(len(expected))];modern=[tuple(uv.uv[idx].vector)for idx in range(len(expected))]
   assert legacy==modern and [tuple(p.vertices)for p in me.polygons]==sf
   uv_err=max(abs(a-b)for i,q in enumerate(legacy)for a,b in zip(q,expected[i][0]));assert uv_err<2e-6
   return legacy,uv_err
  before,be=observe();me.calc_tangents(uvmap=uv_name);after,ae=observe();assert after==before;mn=1.
  for idx,(xy,U,V,N)in expected.items():
   q=me.loops[idx];T=tuple(q.tangent);B=tuple(q.bitangent)
   mn=min(mn,m['dot'](T,U),m['dot'](B,V),m['dot'](m['cross'](T,B),N),q.bitangent_sign)
  assert mn>.9999,(name,mn)
  me.free_tangents();free,fe=observe();assert free==before
  me.calc_loop_triangles();assert len(me.loop_triangles)==12<=17000
  actual_tri+=len(me.loop_triangles);actual_loops+=len(me.loops);tangent_min=min(tangent_min,mn)
  vs=[tuple(ob.matrix_world@v.co)for v in me.vertices];actual_bounds[name]=[min(v[i]for v in vs)for i in range(3)]+[max(v[i]for v in vs)for i in range(3)]
  meshrec[name]={'triangles':12,'source_F32_max_abs':err,'exact_face_order':True,'UV_max_abs':max(be,ae,fe),'fresh_legacy_modern_pre_calc_post_calc_post_free_exact_same':True,'signed_tangent_min':mn,'role':role,'actual_world_bounds_m':actual_bounds[name]}
 assert actual_tri==2736 and len(objects)==228
 # Exact shader graph for original raw oxide and concrete receiver maps. Scalar original roles stay scalar.
 shader={}
 def linked(socket,kind):
  assert len(socket.links)==1;node=socket.links[0].from_node;assert node.type==kind;return node
 materials=[('oxide',n,'rusty_metal_04','R2 seated coating '+n)for n,q in parts.items()if q['material']=='oxide']+[('host','host','concrete_slab_wall_02',MATERIAL_NAMES['host'])]
 for role,name,asset,matname in materials:
  mt=bpy.data.materials[matname];bs=mt.node_tree.nodes.get('Principled BSDF');normal=linked(bs.inputs['Normal'],'NORMAL_MAP')
  assert normal.space=='TANGENT'and normal.uv_map==uv_name and abs(normal.inputs['Strength'].default_value-.50)<1e-7
  if role=='oxide':
   slots=(bs.inputs['Base Color'],bs.inputs['Roughness'],bs.inputs['Metallic'],normal.inputs['Color'])
   mix=[linked(v,'MIX_RGB')for v in slots];labels=('diff','rough','metal','nor_gl')
   assert [q.name for q in mix]==['R2_joint_coating_'+r for r in labels]
   mask=[q.inputs[0].links[0].from_socket for q in mix];assert all(q==mask[0]for q in mask)and mask[0].node.name=='R2_SHARED_PHYSICAL_JOINT_WEATHER_MASK'
   for v,expected in zip(mix,((.16,.19,.18,1.),(.68,.68,.68,1.),(.32,.32,.32,1.),(.5,.5,1.,1.))):
    assert v.blend_type=='MIX'and max(abs(a-b)for a,b in zip(v.inputs[1].default_value,expected))<1e-6
   tx={r:linked(q.inputs[2],'TEX_IMAGE')for r,q in zip(labels,mix)}
   # Verify every actual MapRange node and actual coordinate axis/source/parameters against the physical rules.
   observed=[]
   for ramp in (q for q in mt.node_tree.nodes if q.type=='MAP_RANGE'):
    assert ramp.interpolation_type=='SMOOTHSTEP'and ramp.clamp
    dist=linked(ramp.inputs['Value'],'MATH');assert dist.operation=='ABSOLUTE'
    sub=linked(dist.inputs[0],'MATH');assert sub.operation=='SUBTRACT'
    sep=linked(sub.inputs[0],'SEPXYZ');assert linked(sep.inputs['Vector'],'NEW_GEOMETRY')
    axis={'X':0,'Y':1,'Z':2}[sub.inputs[0].links[0].from_socket.name]
    assert abs(ramp.inputs['To Max'].default_value)<1e-7
    observed.append((axis,sub.inputs[1].default_value,ramp.inputs['From Min'].default_value,ramp.inputs['From Max'].default_value,ramp.inputs['To Min'].default_value,ramp.label))
   expected=m['mask_rules'](name,parts[name]['bounds'])
   assert len(observed)==len(expected)
   for o,e in zip(observed,expected):assert o[0]==e[0]and o[-1]==e[-1]and max(abs(a-b)for a,b in zip(o[1:-1],e[1:-1]))<2e-6,(name,o,e)
   # Follow actual shared mask all the way to every expected ramp, no extra unsupported branch.
   leaf=[]
   def visit(sock):
    q=sock.node
    if q.type=='MAP_RANGE':leaf.append(q.name);return
    assert q.type=='MATH'and q.operation=='MAXIMUM'
    visit(q.inputs[0].links[0].from_socket);visit(q.inputs[1].links[0].from_socket)
   visit(mask[0]);assert len(leaf)==len(observed)and len(set(leaf))==len(observed)
   shader[name+'/shared_mask']={'actual_shared_four_channel_pointer':True,'actual_rules':observed,'raw_source_retained':True}
  else:
   tx={'diff':linked(bs.inputs['Base Color'],'TEX_IMAGE'),'nor_gl':linked(normal.inputs['Color'],'TEX_IMAGE'),'rough':linked(bs.inputs['Roughness'],'TEX_IMAGE')}
   assert not bs.inputs['Metallic'].is_linked and bs.inputs['Metallic'].default_value==0.
  assert set(tx)==set(maps[asset]['files'])
  for r,t in tx.items():
   row=maps[asset]['files'][r];im=t.image;actual=Path(bpy.path.abspath(im.filepath)).resolve()
   assert actual==(BASE/row['path']).resolve()and H(actual)==row['sha256']
   assert list(im.size)==[2048,2048]and im.source=='FILE'and im.packed_file is None
   assert im.colorspace_settings.name==('sRGB'if r=='diff'else'Non-Color')and t.extension=='REPEAT'and t.projection=='FLAT'
   assert linked(t.inputs['Vector'],'UVMAP').uv_map==uv_name
   shader[name+'/'+r]={'sha256':row['sha256'],'path':row['path'],'size':list(im.size),'color_space':im.colorspace_settings.name}
 for role,base,rough,metal in [('galvanised',(.22,.25,.24),.68,.78),('paint_repair',(.24,.26,.20),.81,.23)]:
  bs=bpy.data.materials[MATERIAL_NAMES[role]].node_tree.nodes.get('Principled BSDF')
  assert all(not bs.inputs[q].is_linked for q in ('Base Color','Roughness','Metallic','Normal'))
  assert max(abs(a-b)for a,b in zip(bs.inputs['Base Color'].default_value,(*base,1)))<1e-6 and abs(bs.inputs['Roughness'].default_value-rough)<1e-6 and abs(bs.inputs['Metallic'].default_value-metal)<1e-6
  shader[role]={'actual_scalar_base':list(bs.inputs['Base Color'].default_value),'actual_scalar_rough':bs.inputs['Roughness'].default_value,'actual_scalar_metal':bs.inputs['Metallic'].default_value,'no_scan_claim':True}
 # Exact actual positive seat intersections and actual root host support; closed axis-aligned source meshes.
 roots=[];seatmin=10.;actual_seats=[]
 for a,b in seats:
  spans=m['intersect'](actual_bounds[a],actual_bounds[b]);assert min(spans)>1e-6,(a,b,spans)
  seatmin=min(seatmin,*spans);actual_seats.append((a,b,spans))
  if b in hosts:roots.append((a,b,spans))
 assert len(actual_seats)==673 and len(roots)==2
 assert not m['coplanar'](actual_bounds),'actual same-facing coplanar positive overlaps'
 for nominal in (p['street_clear_prism_m'],p['T_route_prism_m']):
  assert not any(min(m['intersect'](actual_bounds[n],nominal))>1e-6 for n in parts)
 assert all(o.type!='LIGHT'for o in s.objects)
 world=bpy.data.worlds.new('Cool natural overcast sample');world.use_nodes=True;bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.54,.64,.67,1);bg.inputs[1].default_value=1.15;s.world=world
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=32;s.cycles.use_adaptive_sampling=False;s.cycles.use_denoising=False;s.cycles.seed=179
 s.render.threads_mode='FIXED';s.render.threads=4;s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8';s.render.film_transparent=False
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.35
 s.render.use_compositing=False;s.render.use_sequencer=False
 camrec={}
 for name,c in CAMERAS.items():
  d=bpy.data.cameras.new(name);d.lens=c['lens_mm'];d.sensor_width=36.;d.sensor_fit='HORIZONTAL'
  ob=bpy.data.objects.new(name,d);s.collection.objects.link(ob);ob.location=c['eye'];ob.rotation_euler=(Vector(c['target'])-ob.location).to_track_quat('-Z','Y').to_euler();s.camera=ob;bpy.context.view_layer.update()
  pts=[tuple(world_to_camera_view(s,ob,v.co))for o in objects.values()for v in o.data.vertices]
  assert all(.015<x<.985 and .015<y<.985 and z>0 for x,y,z in pts)
  camrec[name]={**c,'actual_projection_bounds_xy':[[min(q[i]for q in pts)for i in(0,1)],[max(q[i]for q in pts)for i in(0,1)]],'actual_rotation_euler':list(ob.rotation_euler)}
 s.camera=bpy.data.objects['span_hero']
 blend=out/'service_span_editable.blend';assert not os.path.lexists(blend);bpy.ops.wm.save_as_mainfile(filepath=str(blend),relative_remap=False);assert blend.is_file()and blend.stat().st_size>100000
 save_json(out/'ACTUAL_SOURCE_AND_STAGE.json',{'state':'EXPLORATORY_ACTUAL_SAMPLE_NOT_NATIVE_NOT_ART','source_plan_sha256':H(HERE/'SOURCE_PLAN.json'),'source_pins':PINS,'actual_editable_blend_sha256':H(blend),'actual_editable_blend_bytes':blend.stat().st_size,'actual_module_meshes':226,'actual_module_triangles':2712,'sample_host_meshes':2,'sample_host_triangles':24,'tangent_loops_incl_hosts':actual_loops,'actual_signed_tangent_min':tangent_min,'mesh_receipts':meshrec,'actual_shader_roles':shader,'actual_seats':actual_seats,'actual_seat_min_overlap_m':seatmin,'actual_sample_host_root_contacts':roots,'actual_same_facing_positive_overlap_pairs':0,'actual_camera_settings':camrec,'no_route_positive_overlap_sample_only':True,'controls':source['controls'],'scope':'nominal receiver volumes only; no E1 integration, structural engineering, access or gameplay claim'})
 frames={}
 for name in CAMERAS:
  s.camera=bpy.data.objects[name];png=out/(name+'.png');assert not os.path.lexists(png);s.render.filepath=str(png);start=time.perf_counter();bpy.ops.render.render(write_still=True)
  frames[name]=dict(png_proof(png),render_wall_sec=time.perf_counter()-start);save_json(out/(name+'_FRAME_RECEIPT.json'),frames[name])
 save_json(out/'ACTUAL_RENDER_RECEIPT.json',{'state':'EXPLORATORY_ACTUAL_TWO_VIEWS_NOT_NATIVE_NOT_AAA','source_stage_sha256':H(out/'ACTUAL_SOURCE_AND_STAGE.json'),'actual_frames':frames})
 print('SERVICE_SPAN_R2_ACTUAL_RENDER_COMPLETE',flush=True)
if __name__=='__main__':
 if sys.argv[1:]==['--proof']:print(json.dumps(proof(),indent=2,sort_keys=True))
 else:
  args=sys.argv[sys.argv.index('--')+1:];assert len(args)==2 and args[0]=='--actual-service-span-r2-review'
  raw=args[1];out=Path(raw);assert raw==str(out)and out.is_absolute()and '..'not in out.parts and out.parent==HERE and out.name.startswith('actual_')and not os.path.lexists(out)
  assert not any(p.is_symlink()for p in[out,*out.parents]);actual(out)
