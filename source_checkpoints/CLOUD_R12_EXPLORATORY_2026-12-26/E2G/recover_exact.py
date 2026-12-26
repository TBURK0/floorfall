"""Strict continuation of four missing renders from original saved E2F model."""
import os,stat,hashlib,json,struct as _png_struct,zlib,math,runpy,time
from pathlib import Path
R=Path(__file__).absolute().parent; O=R.with_name('floorfall_cloud_r12_facade_E2F')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def plain(p):
 assert p.resolve(strict=True)==p and stat.S_ISREG(os.lstat(p).st_mode) and not p.is_symlink(),p
def verify(p,h,size=None):
 plain(p);assert sha(p)==h and (size is None or p.stat().st_size==size),p
def read(n):return json.loads((O/n).read_text())
def write(n,d):
 p=R/n;assert not os.path.lexists(p)
 with p.open('x')as f:json.dump(d,f,indent=2);f.flush();os.fsync(f.fileno())
def png(p):
 plain(p);d=p.read_bytes();assert d[:8]==b'\x89PNG\r\n\x1a\n';o=8;n=0;types=[]
 while o<len(d):
  k=_png_struct.unpack('>I',d[o:o+4])[0];t=d[o+4:o+8];v=d[o+8:o+8+k]
  assert len(v)==k and zlib.crc32(t+v)==_png_struct.unpack('>I',d[o+8+k:o+12+k])[0]
  if n==0:assert t==b'IHDR' and _png_struct.unpack('>II',v[:8])==(1920,1080)
  types.append(t);n+=1;o+=12+k
 assert o==len(d) and types[-1]==b'IEND' and b'IDAT' in types
 return {'sha256':sha(p),'bytes':len(d),'png_crc_chunks':n,'dimensions':[1920,1080]}
plan=json.loads((R/'SOURCE_PLAN.json').read_text());assert R.resolve(strict=True)==R and O.resolve(strict=True)==O
for p in [R,*R.parents]:assert stat.S_ISDIR(os.lstat(p).st_mode) and not p.is_symlink()
for n,row in plan['prior'].items():verify(O/n,row['sha256'],row['bytes'])
assert png(O/'street_eye.png')['png_crc_chunks']==502
for n in plan['remaining']+['RECOVERY_BINDING_RECEIPT.json','ACTUAL_EXPLORATORY_RECEIPT.json']:assert not os.path.lexists(R/n),n
assert os.environ.get('FLOORFALL_E2G_LOG')==str(R/'render_actual.log');plain(R/'render_actual.log')
p=R/'facade_r12E2F_exact_copy.blend';verify(p,plan['prior']['facade_r12E2F.blend']['sha256'],plan['prior']['facade_r12E2F.blend']['bytes'])
import bpy
from mathutils import Vector,Matrix
assert bpy.app.version==(4,3,2) and Path(bpy.data.filepath)==p
s=bpy.context.scene;src=read('SOURCE_RECEIPT.json');scan=read('SCAN_BINDING_RECEIPT.json');ivy=read('IVY_BINDING_RECEIPT.json');wr=read('WET_BINDING_RECEIPT.json')
assert sum(o.type=='MESH' for o in s.objects)==src['mesh_objects']
assert sum(len(o.data.polygons)for o in s.objects if o.type=='MESH')==src['mesh_base_polygons']
assert sum(o.type=='CURVE'for o in s.objects)==src['curve_objects']
assert s.camera.name=='Street eye'
def approx(a,b,t=2e-6):assert abs(a-b)<=t,(a,b)
def vals(a,b,t=2e-6):
 assert len(a)==len(b)
 for x,y in zip(a,b):approx(x,y,t)
def cam(n,loc,target,lens):
 o=s.objects[n];assert o.type=='CAMERA';vals(o.location,loc);approx(o.data.lens,lens);approx(o.data.clip_end,150)
 assert (o.matrix_world.to_quaternion()@Vector((0,0,-1))).dot((Vector(target)-o.location).normalized())>.999999
 return o
street=cam('Street eye',(-6.85,-3.30,1.67),(2.38,-.20,3.09),27)
roofcam=cam('Actual rooftop macro silhouette',(-30.,-48.,44.),(14.,-1.,8.),28)
macrocam=cam('Actual secondary court full macro',(-38.,-60.,50.),(18.,-5.,8.),28)
assert (s.render.engine,s.cycles.device,s.cycles.samples,s.cycles.use_denoising,s.cycles.max_bounces,s.cycles.diffuse_bounces)==('CYCLES','CPU',40,False,8,4)
assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage,s.render.image_settings.file_format,s.render.image_settings.color_mode,s.render.threads_mode,s.render.threads)==(1920,1080,100,'PNG','RGB','FIXED',4)
assert s.view_settings.view_transform=='AgX' and s.view_settings.look=='AgX - Medium High Contrast';approx(s.view_settings.exposure,.58)
assert s.cycles.seed==0 and not s.cycles.use_animated_seed
lights={o.name:o for o in s.objects if o.type=='LIGHT'}
assert set(lights)=={'Single owned pale area practical','Right actual threshold practical owned area source','Middle receding shop practical owned area source','Visible-sky sun'}
for n,w,loc in [('Single owned pale area practical',28,(.15,-.27,2.16)),('Right actual threshold practical owned area source',14,(4.35,-5.40,2.05)),('Middle receding shop practical owned area source',16,(14.29,.25,2.22))]:
 o=lights[n];assert o.data.type=='AREA';approx(o.data.energy,w);vals(o.data.color,(1,.79,.51));vals(o.location,loc)
assert lights['Visible-sky sun'].data.type=='SUN';approx(lights['Visible-sky sun'].data.energy,2)
# Exact shared donor image bytes, dimensions, colours and linked material roles.
def imagecheck(im,row):
 path=Path(bpy.path.abspath(im.filepath)).resolve(strict=True);verify(path,row['sha256'],row['bytes']);assert im.source=='FILE' and list(im.size)==[2048,2048]
 assert im.colorspace_settings.name==row.get('actual_colorspace',row.get('colorspace'))
 return row['sha256']
def ancestors(socket):
 visited=set();stack=[l.from_node for l in socket.links]
 while stack:
  n=stack.pop()
  if n.name in visited:continue
  visited.add(n.name);yield n;stack.extend(l.from_node for x in n.inputs for l in x.links)
def linked_hash(socket):
 return {sha(Path(bpy.path.abspath(n.image.filepath)).resolve(strict=True))for n in ancestors(socket)if n.type=='TEX_IMAGE'}
for name,row in scan['actual_roles'].items():
 m=bpy.data.materials[name];nt=m.node_tree;bs=nt.nodes['Principled BSDF'];role=row['actual_file_roles']
 actual={}
 for n in nt.nodes:
  if n.type=='TEX_IMAGE':
   h=sha(Path(bpy.path.abspath(n.image.filepath)).resolve(strict=True))
   matched=[k for k,v in role.items()if v['sha256']==h];assert len(matched)==1
   actual[matched[0]]=imagecheck(n.image,role[matched[0]])
 assert set(actual)==set(role),name
 for field,rolekey in [('Base Color','diff'),('Roughness','rough'),('Normal','nor_gl')]:assert actual[rolekey] in linked_hash(bs.inputs[field]),(name,field)
 nm=bs.inputs['Normal'].links[0].from_node;assert nm.type=='NORMAL_MAP' and nm.space=='TANGENT' and nm.uv_map=='ScanMetricPBR';approx(nm.inputs['Strength'].default_value,row['normal_strength'])
 if 'metal' in actual:assert actual['metal'] in linked_hash(bs.inputs['Metallic'])
 else:assert not bs.inputs['Metallic'].is_linked and bs.inputs['Metallic'].default_value==0
assert s.objects.get('Asphalt continuous east') is None
for name,row in scan['actual_mesh_assignments'].items():
 if name=='Asphalt continuous east':continue
 o=s.objects[name];assert o.type=='MESH' and len(o.data.polygons)==row['base_faces'] and o.data.materials[0].name==row['new_role']
 assert o.data.uv_layers.get('ScanMetricPBR').active_render
ivs=[m for m in bpy.data.materials if m.name.startswith('R12_IVY_EXACT_CC0_LEAF_SEPARATE_OPACITY')]
assert len(ivs)==3
for m in ivs:
 assert not m.use_backface_culling and any(n.type=='MATH' and n.operation=='GREATER_THAN' and abs(n.inputs[1].default_value-127.5/255)<1e-6 for n in m.node_tree.nodes)
 for k,row in ivy['exact_original_source_roles'].items():imagecheck(m.node_tree.nodes['Exact source '+k].image,row)
assert sum(o.type=='MESH' and len(o.data.materials)>0 and o.data.materials[0] in ivs for o in s.objects)==72
# Rebind exact wet source provider, not a replacement constructor.
wetdir=R.parent/'floorfall_cloud_r12_wet_street_E2_adapter_R1B'
verify(wetdir/'wet_street_E2_adapter.py','5a12603d2aa225bcb89b7ef745722f6dd1224915430eba3865010474c918a596')
verify(wetdir/'SOURCE_RECEIPT.json','e4fb67fdb21fe7c8b3d881170f37d0495a8da5f19aaa9e19be87cfcb53b98732')
wm=runpy.run_path(str(wetdir/'wet_street_E2_adapter.py'));prior=wm['load']();wide,proof,old,g=prior['load']()
g['proof']=wide['proof'];g['geometry']=wide['geometry']
road_obj=s.objects[wr['actual_replacement_road']];water_obj=s.objects[wr['actual_closed_water']]
assert len(road_obj.data.materials)==len(water_obj.data.materials)==1
mat=road_obj.data.materials[0];assert mat.name=='D4E R3 local physical asphalt moisture diagnostic';nt=mat.node_tree;n=nt.nodes;bs=n['Principled BSDF'];knob=n['D4E_R3_local_moisture_condition'];assert knob.type=='VALUE' and knob.outputs[0].default_value==1 and not water_obj.hide_render
assert any(q.type=='ATTRIBUTE' and q.attribute_name=='bounded_wetness' for q in n)
for field,role in [('Base Color','diff'),('Roughness','rough'),('Normal','nor_gl')]:
 assert knob in list(ancestors(bs.inputs[field])) if role!='nor_gl' else True
 assert scan['actual_roles']['CC0 DryAsphalt04 actual 2K']['actual_file_roles'][role]['sha256'] in linked_hash(bs.inputs[field])
wb=water_obj.data.materials[0].node_tree.nodes['Principled BSDF'];assert water_obj.data.materials[0].name=='D4E R3 real shallow clear dielectric water'
for key,v in [('Roughness',.10),('Metallic',0),('IOR',1.333),('Transmission Weight',1.),('Alpha',1.)]:approx(wb.inputs[key].default_value,v)
vals(wb.inputs['Base Color'].default_value,(.98,.99,1,1))
road,water,*_=wide['geometry']()
actual=road_obj.data
assert len(actual.attributes['bounded_wetness'].data)==len(road['wetness'])
assert max(abs(actual.attributes['bounded_wetness'].data[i].value-v)for i,v in enumerate(road['wetness']))<1e-7
for obj,model in ((road_obj,road),(water_obj,water)):
 assert obj.matrix_world==Matrix.Identity(4) and len(obj.data.vertices)==len(model['vertices'])
 assert max(abs(v.co[i]-model['vertices'][v.index][i])for v in obj.data.vertices for i in range(3))<2e-6
controls={'road':road_obj,'water':water_obj,'wetness_knob':knob,'_wide':wide,'_old':old,'_prior_adapter':prior}
def exact_fresh_uv():
 me=controls['road'].data;wa=controls['water'].data
 def topology():
  for mesh,src in ((me,road),(wa,water)):
   assert len(mesh.vertices)==len(src['vertices'])
   assert [tuple(p.vertices)for p in mesh.polygons]==[tuple(x)for x in src['faces']],mesh.name
  return {'road_faces':len(me.polygons),'water_faces':len(wa.polygons),'exact_source_face_order':True}
 tv=topology();expected={};expected_basis={}
 for poly in me.polygons:
  N=poly.normal.normalized();ref=Vector((0,0,1))if abs(N.z)<.88 else Vector((0,1,0));T=ref.cross(N).normalized();B=N.cross(T).normalized()
  assert T.cross(B).dot(N)>.999999
  for k in poly.loop_indices:
   pos=me.vertices[me.loops[k].vertex_index].co
   expected[k]=(pos.dot(T)/4.,pos.dot(B)/4.)
   cn=me.corner_normals[k].vector.normalized();et=(T-cn*T.dot(cn)).normalized();eb=cn.cross(et).normalized()
   assert et.cross(eb).dot(cn)>.999999 and cn.dot(N)>.999
   expected_basis[k]=(et,eb,cn)
 assert len(expected)==len(me.loops)
 # Each phase reacquires named UV layer and both legacy and modern array properties;
 # no RNA handles survive a tangent mutation.
 def observe(phase):
  l=me.uv_layers.get('ScanMetricPBR');assert l and l.active_render
  assert len(l.data)==len(l.uv)==len(expected)
  worst_leg=worst_mod=worst_cross=0.
  for k,q in expected.items():
   leg=tuple(l.data[k].uv);mod=tuple(l.uv[k].vector)
   worst_leg=max(worst_leg,*(abs(a-b)for a,b in zip(leg,q)))
   worst_mod=max(worst_mod,*(abs(a-b)for a,b in zip(mod,q)))
   worst_cross=max(worst_cross,*(abs(a-b)for a,b in zip(leg,mod)))
  assert max(worst_leg,worst_mod,worst_cross)<=2e-6,(phase,worst_leg,worst_mod,worst_cross)
  return {'phase':phase,'loops':len(expected),'legacy_expected_max_abs':worst_leg,'modern_expected_max_abs':worst_mod,'legacy_modern_max_abs':worst_cross,'topology':topology()}
 passes=[observe('before_second_calc')]
 me.calc_tangents(uvmap='ScanMetricPBR')
 passes.append(observe('after_second_calc'))
 minimum=1.
 for lp in me.loops:
  t,b,nrm=expected_basis[lp.index]
  minimum=min(minimum,lp.tangent.dot(t),lp.bitangent.dot(b),lp.tangent.cross(lp.bitangent).dot(nrm),lp.bitangent_sign)
 assert minimum>.999,minimum
 me.free_tangents()
 passes.append(observe('after_second_free'))
 controls['actual_fresh_uv_topology_receipt']={'exact_source_topology':tv,'named_uv_readbacks':passes,'fresh_actual_tangent_min':minimum}

exact_fresh_uv()
optics=wm['verify_actual_optical_path'](s,controls)
prior_opt=wr['actual_evaluated_optical_path']
# All source gate functions run, classifications and trace object identities must match original saved-scene evidence.
def identity(v):
 if isinstance(v,dict):return {k:identity(x)for k,x in v.items()}
 if isinstance(v,(list,tuple)):return [identity(x)for x in v]
 if isinstance(v,float):return '<numeric>'
 return v
assert identity(optics)==identity(prior_opt),'actual optical classifications/identities drift'
# Selected point and fresh tangent/UV readbacks remain strict from exact adapter.
for k in ('actual_eye_to_water_first_hit','actual_water_to_owned_lens_first_hit'):
 for a,b in zip(optics[k],prior_opt[k]):assert a[0]==b[0];vals(a[1],b[1],2e-5)
write('RECOVERY_BINDING_RECEIPT.json',{'scope':'Fresh exact model reload, role and geometry readback, actual 824 optical rays, no native claim','original_blend_sha256':sha(p),'original_water_png':png(O/'street_eye.png'),'objects':{'mesh':src['mesh_objects'],'poly':src['mesh_base_polygons'],'curve':src['curve_objects']},'seed':s.cycles.seed,'scan_assignments_verified':len(scan['actual_mesh_assignments'])-1,'ivy_leaf_objects':72,'actual_optics':optics})
print('E2G_FRESH_REBIND_PASS',flush=True)
frames={'street_eye.png':{'origin':'exact E2F initial genuine water render','file':str(O/'street_eye.png'),**png(O/'street_eye.png')}}
for condition,camera,name in [('dry',street,'street_eye_dry.png'),('damp',street,'street_eye_damp.png'),('water',roofcam,'roof_macro.png'),('water',macrocam,'secondary_court_macro.png')]:
 wm['set_condition'](controls,condition);s.camera=camera;q=R/name;assert not os.path.lexists(q)
 t=time.perf_counter();s.render.filepath=str(q);bpy.ops.render.render(write_still=True)
 frames[name]={'origin':'exact saved model continuation','file':str(q),'condition':condition,'camera':camera.name,'elapsed_seconds':time.perf_counter()-t,**png(q)}
 print('E2G_FRAME_PASS',name,frames[name],flush=True)
for n,row in plan['prior'].items():verify(O/n,row['sha256'],row['bytes'])
verify(p,plan['prior']['facade_r12E2F.blend']['sha256'],plan['prior']['facade_r12E2F.blend']['bytes'])
write('ACTUAL_EXPLORATORY_RECEIPT.json',{'state':'ACTUAL_FIVE_FRAME_EXPLORATORY_RECOVERY_NOT_NATIVE_NOT_AAA','frames':frames,'binding_sha256':sha(R/'RECOVERY_BINDING_RECEIPT.json'),'prior_original_outputs_preserved':True,'saved_model_copy_sha256':sha(p)})
print('E2G_ACTUAL_FIVE_FRAME_RECOVERY_PASS',flush=True)
