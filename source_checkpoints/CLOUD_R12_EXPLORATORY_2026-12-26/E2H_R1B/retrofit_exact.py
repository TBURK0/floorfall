"""E2H copy-only primary shopfront adapter. Exact E2F water-state input; E2G must complete unchanged. No native or AAA claim."""
import os,sys,stat,hashlib,json,struct as pngstruct,zlib,math,time
from pathlib import Path
R=Path(__file__).absolute().parent;B=R.parent;E2=B/'floorfall_cloud_r12_facade_E2F';E2G=B/'floorfall_cloud_r12_facade_E2G';SRC=B/'floorfall_cloud_r12_primary_shopfront_R1';HS=B/'floorfall_cloud_r12_hero_shutter_source'
OUT=('facade_r12E2H.blend','PREFLIGHT_ACTUAL.json','STREET_SHOPFRONTS.png','BAY0_CLOSE.png','BAY2_CLOSE.png','STREET_SHOPFRONTS.png.frame.json','BAY0_CLOSE.png.frame.json','BAY2_CLOSE.png.frame.json','ACTUAL_E2H_RECEIPT.json')
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def plain(p):
 assert p.resolve(strict=True)==p and stat.S_ISREG(os.lstat(p).st_mode) and not p.is_symlink(),p
 return p
def verify(p,h,b=None):
 plain(p);assert sha(p)==h and (b is None or p.stat().st_size==b),p
 return p
def write(n,d):
 assert n in OUT and not os.path.lexists(R/n),n
 with (R/n).open('x')as f:json.dump(d,f,indent=2);f.flush();os.fsync(f.fileno())
def png(p):
 plain(p);d=p.read_bytes();assert d[:8]==b'\x89PNG\r\n\x1a\n';i=8;n=0;types=[]
 while i<len(d):
  assert i+12<=len(d);k,t=pngstruct.unpack_from('>I4s',d,i);v=d[i+8:i+8+k];assert len(v)==k and i+12+k<=len(d);assert zlib.crc32(t+v)&0xffffffff==pngstruct.unpack_from('>I',d,i+8+k)[0];i+=12+k;n+=1;types.append(t)
  if n==1:assert t==b'IHDR' and pngstruct.unpack('>IIBBBBB',v)[:4]==(1920,1080,8,2)
  if t==b'IEND':break
 assert i==len(d)and types[-1]==b'IEND'and b'IDAT'in types
 return dict(sha256=sha(p),bytes=len(d),dimensions=[1920,1080],png_crc_chunks=n,RGB8=True)
def check_E2G(h):
 assert len(h)==64 and h==h.lower() and all(c in '0123456789abcdef'for c in h)
 q=verify(E2G/'ACTUAL_EXPLORATORY_RECEIPT.json',h); rec=json.loads(q.read_text());assert rec['state']=='ACTUAL_FIVE_FRAME_EXPLORATORY_RECOVERY_NOT_NATIVE_NOT_AAA' and rec['prior_original_outputs_preserved'] is True and rec['saved_model_copy_sha256']=='9e37075f0a1d1fe2c552ffe329b315d2de936853a3b54aa407f24aa82d620efa'
 assert set(rec['frames'])=={'street_eye.png','street_eye_dry.png','street_eye_damp.png','roof_macro.png','secondary_court_macro.png'}
 for n,ev in rec['frames'].items():
  p=(E2 if n=='street_eye.png'else E2G)/n;assert str(p)==ev['file'];v=png(p);assert all(v[k]==ev[k]for k in ('sha256','bytes','dimensions','png_crc_chunks'))
 verify(E2G/'RECOVERY_BINDING_RECEIPT.json',rec['binding_sha256'])
 return {k:v['sha256']for k,v in rec['frames'].items()}
assert R.resolve(strict=True)==R and R.name=='floorfall_cloud_r12_facade_E2H_R1B'
for x in (R,*R.parents):assert stat.S_ISDIR(os.lstat(x).st_mode) and not x.is_symlink(),x
assert os.environ.get('FLOORFALL_E2H_LOG')==str(R/'render_actual.log');plain(R/'render_actual.log')
planpath=plain(R/'SOURCE_PLAN.json');assert sha(planpath)==os.environ['FLOORFALL_E2H_PLAN_SHA256'];plan=json.loads(planpath.read_text())
for rel,row in plan['inputs'].items():verify(B/rel,row['sha256'],row['bytes'])
for n in OUT+('facade_r12E2H.blend1','facade_r12E2H.blend2','facade_r12E2H.blend@','E2F_INPUT.blend1','E2F_INPUT.blend@'):assert not os.path.lexists(R/n),n
root_E2G=os.environ['FLOORFALL_E2H_E2G_FINAL_SHA256'];gframes=check_E2G(root_E2G)
copy=verify(R/'E2F_INPUT.blend',plan['inputs']['floorfall_cloud_r12_facade_E2F/facade_r12E2F.blend']['sha256'],51991424)
sys.dont_write_bytecode=True;sys.path.insert(0,str(SRC));import shopfront_source as sc;import metric_integration_plan as mp
sproof=sc.proof();mproof=mp.proof();assert json.dumps(sproof,sort_keys=True)==json.dumps(json.loads((SRC/'SOURCE_PROOF.json').read_text()),sort_keys=True);assert json.dumps(mproof,sort_keys=True)==json.dumps(json.loads((SRC/'METRIC_PLAN.json').read_text()),sort_keys=True)
sh=sc.load();shproof=sh.proof();assert json.dumps(shproof,sort_keys=True)==json.dumps(json.loads((HS/'SOURCE_PROOF.json').read_text()),sort_keys=True)
import bpy
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
assert bpy.app.version==(4,3,2) and Path(bpy.data.filepath)==copy
s=bpy.context.scene;bpy.context.view_layer.update()
orig=json.loads((E2/'SOURCE_RECEIPT.json').read_text());scan=json.loads((E2/'SCAN_BINDING_RECEIPT.json').read_text());wet=json.loads((E2/'WET_BINDING_RECEIPT.json').read_text());assert sum(o.type=='MESH'for o in s.objects)==orig['mesh_objects'] and sum(len(o.data.polygons)for o in s.objects if o.type=='MESH')==orig['mesh_base_polygons'] and sum(o.type=='CURVE'for o in s.objects)==orig['curve_objects']
def approx(a,b,t=2e-6):assert abs(a-b)<=t,(a,b)
def vals(a,b,t=2e-6):
 assert len(a)==len(b),(a,b)
 for x,y in zip(a,b):approx(x,y,t)
def exact(n):
 o=s.objects.get(n);assert o is not None and o.name==n,n;return o
def vec(v):return [float(x)for x in v]
def mat4(m):return [vec(r)for r in m]
def camera_state(o):return {'matrix':mat4(o.matrix_world),'lens_mm':o.data.lens,'clip_start':o.data.clip_start,'clip_end':o.data.clip_end,'sensor_fit':o.data.sensor_fit,'sensor_width':o.data.sensor_width,'sensor_height':o.data.sensor_height,'shift':[o.data.shift_x,o.data.shift_y],'type':o.data.type}
street=exact('Street eye');assert s.camera==street and street.type=='CAMERA';vals(street.location,(-6.85,-3.30,1.67));approx(street.data.lens,27);approx(street.data.clip_end,150);assert (street.matrix_world.to_quaternion()@Vector((0,0,-1))).dot((Vector((2.38,-.20,3.09))-street.location).normalized())>.999999
assert (s.render.engine,s.cycles.device,s.cycles.samples,s.cycles.use_denoising,s.cycles.max_bounces,s.cycles.diffuse_bounces,s.cycles.seed,s.cycles.use_animated_seed)==('CYCLES','CPU',40,False,8,4,0,False)
assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage,s.render.image_settings.file_format,s.render.image_settings.color_mode,s.render.image_settings.color_depth,s.render.threads_mode,s.render.threads)==(1920,1080,100,'PNG','RGB','8','FIXED',4)
assert s.view_settings.view_transform=='AgX'and s.view_settings.look=='AgX - Medium High Contrast';approx(s.view_settings.exposure,.58)
assert not exact(wet['actual_closed_water']).hide_render and exact(wet['actual_replacement_road']).data.materials[0].node_tree.nodes['D4E_R3_local_moisture_condition'].outputs[0].default_value==1.
# Retain all original geometry, material graph and lighting except exact object names.
def val(x):
 if isinstance(x,(str,bool,int,float,type(None))):return x
 if hasattr(x,'name') and hasattr(x,'bl_rna'):return {'RNA':x.bl_rna.identifier,'name':x.name}
 try:return [val(q)for q in x]
 except TypeError:return str(type(x))
def node_graph(nt):
 if nt is None:return None
 return {'nodes':sorted([{'name':n.name,'type':n.bl_idname,'operation':getattr(n,'operation',None),'blend_type':getattr(n,'blend_type',None),'space':getattr(n,'space',None),'uv_map':getattr(n,'uv_map',None),'image':getattr(getattr(n,'image',None),'name',None),'object':getattr(getattr(n,'object',None),'name',None),'inputs':[(i.identifier,val(i.default_value)if hasattr(i,'default_value')else None)for i in n.inputs],'outputs':[(i.identifier,val(i.default_value)if hasattr(i,'default_value')else None)for i in n.outputs],'ramp':[(float(e.position),vec(e.color))for e in n.color_ramp.elements]if hasattr(n,'color_ramp')else None}for n in nt.nodes],key=lambda q:q['name']),'links':sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)for l in nt.links)}
def digest(d):return hashlib.sha256(json.dumps(d,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def material_state(m):return {'name':m.name,'diffuse':vec(m.diffuse_color),'use_nodes':m.use_nodes,'nodes':node_graph(m.node_tree),'use_backface_culling':m.use_backface_culling}
def obj_digest(o):
 d={'type':o.type,'matrix':mat4(o.matrix_world),'hide_render':o.hide_render,'hide_viewport':o.hide_viewport,'collections':sorted(c.name for c in o.users_collection),'modifiers':[(q.name,q.type,q.show_render,q.show_viewport)for q in o.modifiers]}
 if o.type=='MESH':
  m=o.data;d.update(vertices=[vec(v.co)for v in m.vertices],faces=[tuple(p.vertices)for p in m.polygons],uv=[(l.name,l.active_render,[vec(q.uv)for q in l.data])for l in m.uv_layers],materials=[mat.name if mat else None for mat in m.materials],material_indices=[p.material_index for p in m.polygons],smooth=[p.use_smooth for p in m.polygons])
  if 'bounded_wetness'in m.attributes:d['bounded_wetness']=[x.value for x in m.attributes['bounded_wetness'].data]
 elif o.type=='CURVE':
  d.update(materials=[mat.name if mat else None for mat in o.data.materials],bevel_depth=o.data.bevel_depth,bevel_resolution=o.data.bevel_resolution,splines=[{'type':q.type,'cyclic':q.use_cyclic_u,'points':[vec(p.co)for p in q.points],'bezier':[(vec(p.co),vec(p.handle_left),vec(p.handle_right))for p in q.bezier_points]}for q in o.data.splines])
 elif o.type=='CAMERA':d['camera']=camera_state(o)
 elif o.type=='LIGHT':d['light']={'type':o.data.type,'energy':o.data.energy,'color':vec(o.data.color),'size':getattr(o.data,'size',None),'size_y':getattr(o.data,'size_y',None),'shape':getattr(o.data,'shape',None),'angle':getattr(o.data,'angle',None)}
 return digest(d)
material_before={m.name:digest(material_state(m))for m in bpy.data.materials};world_before=digest({'name':s.world.name,'graph':node_graph(s.world.node_tree)});street_before=camera_state(street)
old_names=set(sproof['expected_Bay0_removals']+sproof['expected_exact_removal_names']);assert len(old_names)==36 and set(o.name for o in s.objects if o.name.startswith(('G_shop_fold0_','G_shop_shutterHood0','G_shop_jamb0_','G_shop_frame0_','G_shop_sillCap0','G_shop_jamb2_','G_shop_frame2_','G_shop_sillCap2','G_shop_pane2_','G_shop_mullion2')))==old_names
before_names=set(o.name for o in s.objects);unchanged={o.name:obj_digest(o)for o in s.objects if o.name not in old_names};light_names=set(o.name for o in s.objects if o.type=='LIGHT');assert light_names=={'Single owned pale area practical','Right actual threshold practical owned area source','Middle receding shop practical owned area source','Visible-sky sun'}
# Exact role input files, channels, colour spaces and prior assignments. No new raw scan material claimed.
def ancestry(socket):
 seen=set(); stack=[l.from_node for l in socket.links]
 while stack:
  n=stack.pop()
  if n.name in seen:continue
  seen.add(n.name);yield n;stack.extend(l.from_node for x in n.inputs for l in x.links)
def image_hash(im):return sha(Path(bpy.path.abspath(im.filepath)).resolve(strict=True))
def ancestors_hash(socket):return {image_hash(n.image)for n in ancestry(socket)if n.type=='TEX_IMAGE'}
scan_role_read={}
for name,row in scan['actual_roles'].items():
 m=bpy.data.materials[name];nt=m.node_tree;bs=nt.nodes['Principled BSDF'];roles=row['actual_file_roles'];actual={}
 for n in nt.nodes:
  if n.type!='TEX_IMAGE':continue
  im=n.image;p=Path(bpy.path.abspath(im.filepath)).resolve(strict=True);h=sha(p);matches=[(k,v)for k,v in roles.items()if v['sha256']==h];assert len(matches)==1,(name,p);k,v=matches[0];assert p.stat().st_size==v['bytes']and im.source=='FILE'and list(im.size)==[2048,2048]and im.colorspace_settings.name==v['actual_colorspace'];actual[k]=h
 assert set(actual)==set(roles)
 for f,k in [('Base Color','diff'),('Roughness','rough'),('Normal','nor_gl')]:assert actual[k]in ancestors_hash(bs.inputs[f]),(name,f)
 nm=bs.inputs['Normal'].links[0].from_node;assert nm.type=='NORMAL_MAP'and nm.space=='TANGENT'and nm.uv_map=='ScanMetricPBR';approx(nm.inputs['Strength'].default_value,row['normal_strength'])
 if 'metal'in actual:assert actual['metal']in ancestors_hash(bs.inputs['Metallic'])
 else:assert not bs.inputs['Metallic'].is_linked and bs.inputs['Metallic'].default_value==0
 scan_role_read[name]=actual
removed_scan=sorted(old_names&set(scan['actual_mesh_assignments']));assert removed_scan==mproof['prior_scan_exact_remove_names'];assert 'Asphalt continuous east'not in s.objects
for n,row in scan['actual_mesh_assignments'].items():
 if n=='Asphalt continuous east':continue
 o=exact(n);assert o.type=='MESH'and len(o.data.polygons)==row['base_faces']and o.data.materials[0].name==row['new_role']and o.data.uv_layers.get('ScanMetricPBR').active_render
# Derive and check actual exact old objects from original wallrow geometry, including old raw scan replacements.
roles=mp.ROLE; mats={k:bpy.data.materials[v]for k,v in roles.items()}
def role(n):return scan['actual_mesh_assignments'][n]['new_role'] if n in scan['actual_mesh_assignments']else None
def old_boxes():
 out={}
 def add(n,loc,dim,r):out[n]=loc,dim,role(n)or roles[r]
 for i,a,b,lo,hi,mode in [(0,-3.94,-1.38,.15,2.64,'shutter'),(2,.50,2.26,.67,2.57,'mixed')]:
  for k,x in enumerate((a+.045,b-.045)):add(f'G_shop_jamb{i}_{k}',(x,.13,(hi+lo)/2),(.09,.18,hi-lo),'SS')
  for k,z in enumerate((lo+.045,hi-.045)):add(f'G_shop_frame{i}_{k}',((a+b)/2,.13,z),(b-a-.18,.18,.09),'SS')
  add(f'G_shop_sillCap{i}',((a+b)/2,-.055,lo-.045),(b-a+.17,.50,.095),'C2')
  if mode=='shutter':
   for j in range(max(1,int((hi-lo-.15)/.105))):add(f'G_shop_fold{i}_{j}',((a+b)/2,.09,lo+.10+j*.105),(b-a-.20,.055,.073),'P'if j%6 else'S')
   add(f'G_shop_shutterHood{i}',((a+b)/2,-.03,hi+.095),(b-a+.12,.28,.18),'S')
  else:
   mid=(a+b)/2
   for j,(l,h)in enumerate(((a+.10,mid-.036),(mid+.036,b-.10))):add(f'G_shop_pane{i}_{j}',((l+h)/2,.237,(lo+hi)/2),(h-l,.022,hi-lo-.14),'GL'if j==0 else'P')
   add(f'G_shop_mullion{i}',(mid,.14,(lo+hi)/2),(.072,.18,hi-lo-.15),'SS')
 return out
expected_old=old_boxes();assert set(expected_old)==old_names
for n,(loc,di,mn)in expected_old.items():
 o=exact(n);assert o.type=='MESH'and len(o.data.vertices)==8 and len(o.data.polygons)==6 and len(o.data.materials)==1 and o.data.materials[0].name==mn,(n,o.data.materials[0].name,mn);vals(o.location,loc);vals(o.dimensions,di,1e-5)
# Exact source cast hosts; source bases before modifiers, actual occupied interior checked after evaluated.
shhost={'HOST_LEFT':'G_shop_pier_0','HOST_RIGHT':'G_shop_pier_1','HOST_HEAD':'G_shop_head_0','HOST_THRESHOLD':'base_slab'};shbox={'HOST_LEFT':((-4.4,0,.15),(-3.94,.36,3.16)),'HOST_RIGHT':((-1.38,0,.15),(-.96,.36,3.16)),'HOST_HEAD':((-3.94,0,2.64),(-1.38,.36,3.16)),'HOST_THRESHOLD':((-4.4,0,-.16),(4.4,3.12,.15))}
def raw_bounds(o):
 v=[o.matrix_world@p.co for p in o.data.vertices];return [tuple(min(x[i]for x in v)for i in range(3)),tuple(max(x[i]for x in v)for i in range(3))]
for map_,bb in [(shhost,shbox),(sc.ACTUAL_HOSTS,sc.HOSTS)]:
 for k,n in map_.items():
  o=exact(n);assert o.type=='MESH' and len(o.data.polygons)==6
  for a,b in zip(raw_bounds(o),bb[k]):vals(a,b,2e-6)
# Actual unchanged route-ray comparison, on the historical main lane and through existing Bay1 entry.
route=[]
for y in (-4.35,-3.25,-2.15,-1.15):
 for z in (.25,.85,1.5,2.0):route.append(('main lane',(-4.30,y,z),(1,0,0),8.60))
for x in (-.80,-.455,-.11):
 for z in (.35,.95,1.65,2.20):route.append(('Bay1 existing entry',(x,-.90,z),(0,1,0),3.35))
def trace(q):
 label,p,d,l=q;hit,x,nrm,i,o,mat=s.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector(p),Vector(d),distance=l)
 return {'label':label,'from':p,'direction':d,'distance':l,'hit':bool(hit),'object':o.name if hit else None,'point':vec(x)if hit else None}
route_before=list(map(trace,route))
# Actual insertion: only the 36 named objects unlinked. Preserve old meshes/materials data-blocks, no other changes.
for n in sorted(old_names):bpy.data.objects.remove(exact(n),do_unlink=True)
assert not old_names&set(o.name for o in s.objects)
shparts=sh.generate()[0];mixparts=sc.generate();parts=shparts+mixparts;assert len(parts)==84 and len(set(p['name']for p in parts))==84
newcoll=bpy.data.collections.new('E2H Primary shopfront measured replacement only');s.collection.children.link(newcoll)
# Optional explicit physical weather only for selected new parts; original source materials remain unchanged.
# Clone retains exact base/rough/normal ancestors from the authored existing role. No raw scan or new glow.
anchor=exact('Shared world metric material origin')
weather_rows={
 'Bay0 lower curtain SS':{'role':'SS','bounds':[[-3.873,-1.447],[.125,.177],[.290,.560]],'diffuse_mult':[.78,.84,.77,1.],'rough_delta':.065,'cause':'actual tail drain/bottom rail'},
 'Bay0 jamb rub SS':{'role':'SS','bounds':[[-3.95,-3.84],[.035,.205],[.15,2.64]],'extra_bounds':[[-1.48,-1.37],[.035,.205],[.15,2.64]],'diffuse_mult':[1.,1.,1.,1.],'rough_delta':.10,'cause':'actual side guide contact; clone only applied to left and right guide/lips'},
 'Bay2 drain kick S':{'role':'S','bounds':[[.564,2.196],[.145,.171],[.745,.875]],'diffuse_mult':[.80,.82,.78,1.],'rough_delta':.075,'cause':'actual drain sill/threshold runoff'},
 'Bay2 jamb rub SS':{'role':'SS','bounds':[[.49,.576],[.075,.228],[.682,2.56]],'extra_bounds':[[2.184,2.27],[.075,.228],[.682,2.56]],'diffuse_mult':[1.,1.,1.,1.],'rough_delta':.10,'cause':'actual paired channel contact; clone only applied to four jamb/inner fold meshes'},
 'Bay2 right screw patch P':{'role':'P','bounds':[[1.54,1.61],[.145,.205],[1.06,1.19]],'extra_bounds':[[2.17,2.22],[.145,.205],[2.11,2.23]],'diffuse_mult':[.84,.81,.76,1.],'rough_delta':.05,'cause':'two existing inserted screw/repair anchors, not arbitrary oxide'} }
def mask_value(bd,p):
 v=1.
 for (a,b),x in zip(bd,p):v*=max(0.,1.-abs(x-(a+b)/2)/((b-a)/2))
 return v
def weather_material(label,row):
 m=mats[row['role']].copy();m.name='E2H local '+label;assert m.name=='E2H local '+label and m.node_tree is not mats[row['role']].node_tree
 n=m.node_tree.nodes;l=m.node_tree.links;bs=n['Principled BSDF'];assert bs.inputs['Base Color'].is_linked and bs.inputs['Roughness'].is_linked and not bs.inputs['Emission Strength'].is_linked and bs.inputs['Emission Strength'].default_value==0
 src_col=bs.inputs['Base Color'].links[0].from_socket;src_rough=bs.inputs['Roughness'].links[0].from_socket;src_norm=bs.inputs['Normal'].links[0].from_socket
 tc=n.new('ShaderNodeTexCoord');tc.name='E2H owned actual world origin';tc.object=anchor;sep=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Object'],sep.inputs[0])
 def mathnode(op,a,b=None):
  q=n.new('ShaderNodeMath');q.operation=op
  for i,v in enumerate((a,b)):
   if v is None:continue
   if isinstance(v,(float,int)):q.inputs[i].default_value=v
   else:l.new(v,q.inputs[i])
  return q.outputs[0]
 def field(bd):
  v=None
  for k,(a,b)in zip('XYZ',bd):
   center=(a+b)/2;inv=2/(b-a);d=mathnode('ABSOLUTE',mathnode('SUBTRACT',sep.outputs[k],center));val=mathnode('MAXIMUM',0.,mathnode('SUBTRACT',1.,mathnode('MULTIPLY',d,inv)));v=val if v is None else mathnode('MULTIPLY',v,val)
  return v
 f=field(row['bounds']);f=mathnode('MAXIMUM',f,field(row['extra_bounds']))if 'extra_bounds'in row else f
 if row['diffuse_mult']!=[1.,1.,1.,1.]:
  q=n.new('ShaderNodeMixRGB');q.name='E2H compact physical diffuse';q.blend_type='MULTIPLY';l.new(f,q.inputs[0]);l.new(src_col,q.inputs[1]);q.inputs[2].default_value=row['diffuse_mult'];l.remove(bs.inputs['Base Color'].links[0]);l.new(q.outputs[0],bs.inputs['Base Color'])
 rr=mathnode('MAXIMUM',0.,mathnode('SUBTRACT',src_rough,mathnode('MULTIPLY',f,row['rough_delta'])));l.remove(bs.inputs['Roughness'].links[0]);l.new(rr,bs.inputs['Roughness'])
 assert bs.inputs['Normal'].links[0].from_socket==src_norm and bs.inputs['Emission Strength'].default_value==0
 assert src_col.node in list(ancestry(bs.inputs['Base Color'])) and src_rough.node in list(ancestry(bs.inputs['Roughness']))
 # Exact float compact bounds numerically verified off-bound; shader graph identity captured in receipt.
 samples=[]
 for bd in [row['bounds']]+[row['extra_bounds']]if 'extra_bounds'in row else [row['bounds']]:
  center=[(a+b)/2 for a,b in bd];assert abs(mask_value(bd,center)-1.)<1e-10
  for k,(a,b)in enumerate(bd):
   for v in (a-.001,b+.001):
    x=list(center);x[k]=v;assert mask_value(bd,x)==0.;samples.append({'point':x,'mask':0.})
 return m,{'source_role':mats[row['role']].name,'contract':row,'graph_sha256':digest(material_state(m)),'source_role_graph_sha256':material_before[mats[row['role']].name],'bound_off_samples':samples,'scope':'actual linked authored shader graph and pure mathematical compact support, not sampled raster/material evaluation or raw scan'}
weather_mats={};weather_receipts={}
for label,row in weather_rows.items():weather_mats[label],weather_receipts[label]=weather_material(label,row)
def weather_label(p):
 n=p['name']
 if n.startswith(sh.PREFIX):
  q=n.removeprefix(sh.PREFIX)
  if q.startswith('formed_slats_') or q=='continuous_receiver_skin':return 'Bay0 lower curtain SS'
  if q in ('left_guide','right_guide','left_guide_inner_lip','right_guide_inner_lip'):return 'Bay0 jamb rub SS'
 else:
  q=n.removeprefix(sc.P)
  if q=='lower_kick_skin':return 'Bay2 drain kick S'
  if q in ('left_press_channel','right_press_channel','left_inner_fold','right_inner_fold'):return 'Bay2 jamb rub SS'
  if q=='right_sheet_backing':return 'Bay2 right screw patch P'
 return None
def exact_topo(me,p):
 assert len(me.vertices)==len(p['v']) and [tuple(q.vertices)for q in me.polygons]==[tuple(q)for q in p['f']],p['name']
 assert max(abs(v.co[i]-p['v'][v.index][i])for v in me.vertices for i in range(3))<2e-6,p['name']
def bind_uv(o,p):
 me=o.data;assert not me.uv_layers and o.matrix_world==Matrix.Identity(4);exact_topo(me,p);period=mp.PERIOD[p['role']];uv=me.uv_layers.new(name='AuthoredMetricPBR');uv.active_render=True;expected={};basis={};me.update()
 for poly in me.polygons:
  N=poly.normal.normalized();ref=Vector((0,0,1))if abs(N.z)<.88 else Vector((0,1,0));T=ref.cross(N).normalized();B=N.cross(T).normalized();assert T.cross(B).dot(N)>.999999
  for k in poly.loop_indices:
   v=me.vertices[me.loops[k].vertex_index].co;expected[k]=(v.dot(T)/period,v.dot(B)/period);uv.data[k].uv=expected[k]
   cn=me.corner_normals[k].vector.normalized();T1=(T-cn*T.dot(cn)).normalized();B1=cn.cross(T1).normalized();assert cn.dot(N)>.99999;basis[k]=(T1,B1,cn)
 def readback(phase):
  exact_topo(me,p);l=me.uv_layers.get('AuthoredMetricPBR');assert l and l.active_render and len(l.data)==len(l.uv)==len(expected)
  a=b=c=0.
  for k,q in expected.items():
   leg=tuple(l.data[k].uv);modern=tuple(l.uv[k].vector);a=max(a,*(abs(x-y)for x,y in zip(leg,q)));b=max(b,*(abs(x-y)for x,y in zip(modern,q)));c=max(c,*(abs(x-y)for x,y in zip(leg,modern)))
  assert max(a,b,c)<2e-6,(p['name'],phase,a,b,c)
  return [phase,a,b,c]
 passes=[readback('before_calc')];me.calc_tangents(uvmap='AuthoredMetricPBR');passes.append(readback('after_calc'));mi=1.
 for lp in me.loops:
  a,b,c=basis[lp.index];mi=min(mi,lp.tangent.dot(a),lp.bitangent.dot(b),lp.tangent.cross(lp.bitangent).dot(c),lp.bitangent_sign)
 assert mi>.999,(p['name'],mi);me.free_tangents();passes.append(readback('after_free'))
 return {'name':o.name,'source_role':mats[p['role']].name,'actual_role':o.data.materials[0].name,'physical_uv_period_m':period,'actual_signed_tangent_min':mi,'actual_loop_corners':len(expected),'fresh_UV_reads':passes,'exact_F32_source_topology':True,'no_raw_scan_claim':True}
new={};uv_rec=[]
for p in parts:
 n=p['name'];assert n not in bpy.data.objects and n not in bpy.data.meshes;me=bpy.data.meshes.new(n);me.from_pydata(p['v'],[],p['f']);me.update();o=bpy.data.objects.new(n,me);newcoll.objects.link(o);assert o.name==n;w=weather_label(p);mat=weather_mats[w]if w else mats[p['role']];assert not w or weather_rows[w]['role']==p['role'];me.materials.append(mat);assert len(me.materials)==1 and me.materials[0]==mat
 uv_rec.append(bind_uv(o,p));new[n]=o
assert len(uv_rec)==84 and sum(x['actual_loop_corners']for x in uv_rec)==mproof['proposed_metric_uv']['source_total_face_loop_corners']
bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
# Build evaluated BVHs, actual retained old surface and source closure checks. Curves converted only on nearby candidate bounds.
def triangles(o):
 eo=o.evaluated_get(deps);me=eo.to_mesh();assert me is not None and len(me.vertices)>0,o.name
 try:
  me.calc_loop_triangles();v=[eo.matrix_world@p.co for p in me.vertices];f=[tuple(p.vertices)for p in me.loop_triangles];return v,f
 finally:eo.to_mesh_clear()
def bounds(v):return tuple(min(p[i]for p in v)for i in range(3)),tuple(max(p[i]for p in v)for i in range(3))
def ov(a,b):return [min(a[1][i],b[1][i])-max(a[0][i],b[0][i])for i in range(3)]
def bv(v,f):return BVHTree.FromPolygons(v,f,all_triangles=True,epsilon=0.)
def build(o):
 v,f=triangles(o);return {'v':v,'f':f,'b':bounds(v),'tree':bv(v,f)}
cache={n:build(o)for n,o in new.items()}
partsmap={p['name']:p for p in parts}
# Actual closed, signed geometry. New identity exact source; actual evaluated triangles may triangulate quads differently, preserve manifold.
closed_rec=[]
for n,g in cache.items():
 p=partsmap[n];assert len(g['v'])==len(p['v']) and all((v-Vector(q)).length<2e-6 for v,q in zip(g['v'],p['v']));edges={};vv=0.
 for a,b,c in g['f']:
  A,B1,C=g['v'][a],g['v'][b],g['v'][c];assert (B1-A).cross(C-A).length>1e-10;vv+=A.dot(B1.cross(C))/6
  for x,y in ((a,b),(b,c),(c,a)):edges[x,y]=edges.get((x,y),0)+1
 assert vv>1e-9 and all(k==1 and edges.get((b,a))==1 for (a,b),k in edges.items()),(n,vv)
 closed_rec.append({'name':n,'actual_triangle_count':len(g['f']),'actual_positive_volume_m3':vv})
assert sum(x['actual_triangle_count']for x in closed_rec)==mproof['triangles']
# Actual positive interior witness through multiple rays. Use narrow offset radius 25% source seat radius, never assume bevel.
def inside(tree,p):
 d=Vector((1.,.271,.391)).normalized();q=Vector(p);count=0
 for i in range(10000):
  x,n,idx,dist=tree.ray_cast(q,d,100.)
  if x is None:return count%2==1
  count+=1;q=x+d*.000002
 raise AssertionError('parity ray too many intersections')
seats=[];allowed_pairs=set();newset=set(new)
for p in parts:
 n=p['name'];par=p['parent'];w=p['witness'];mpart=p['name'].startswith(sh.PREFIX);hostmap=shhost if mpart else sc.ACTUAL_HOSTS;hbox=shbox if mpart else sc.HOSTS
 if par.startswith('HOST_'):
  actualparent=hostmap[par];a,b=hbox[par];pr=min(min(x-l,h-x)for x,l,h in zip(w,a,b));allowed_pairs.add((n,actualparent))
 else:actualparent=par;pr=sh.interior_radius(w,partsmap[par])
 if actualparent not in cache:cache[actualparent]=build(exact(actualparent))
 rad=min(pr,sh.interior_radius(w,p))*.25;assert rad>.000125
 checks=[Vector(w)]+[Vector(w)+Vector(tuple((s0*rad if j==i else 0.)for j in range(3)))for i in range(3)for s0 in (-1,1)]
 assert all(inside(cache[n]['tree'],v)and inside(cache[actualparent]['tree'],v)for v in checks),(n,actualparent,w,rad)
 seats.append({'child':n,'parent':actualparent,'witness_m':w,'actual_inside_test_radius_m':rad,'actual_inside_samples':len(checks)})
assert len(seats)==84
# Source-proven secondary root contacts: some true sill/low partition pieces additionally seat into original horizontal cast.
# Allow only positive source AABB overlap against the exact listed old cast host; require actual interior midpoint too.
secondary_seats=[]
for p in parts:
 mp0=p['name'].startswith(sh.PREFIX);hm=shhost if mp0 else sc.ACTUAL_HOSTS;hb=shbox if mp0 else sc.HOSTS
 for k,(a,b)in hb.items():
  n=p['name'];host=hm[k];pair=(n,host)
  if pair in allowed_pairs:continue
  sl=[max(l,x)for l,x in zip(p['lo'],a)];su=[min(h,y)for h,y in zip(p['hi'],b)]
  if min(y-x for x,y in zip(sl,su))<=1e-8:continue
  w=tuple((x+y)/2 for x,y in zip(sl,su));assert sh.interior(w,p),('non-solid source secondary host candidate',pair,w)
  if host not in cache:cache[host]=build(exact(host))
  assert inside(cache[n]['tree'],w)and inside(cache[host]['tree'],w),(pair,w)
  allowed_pairs.add(pair);secondary_seats.append({'child':n,'additional_cast_host':host,'actual_positive_midpoint':w,'source_overlap_bounds':[sl,su]})
# Coplanar triangle positive-area test for same-oriented overlapping actual surfaces.
def clip2(subject,clip):
 orient=sum(a[0]*b[1]-b[0]*a[1]for a,b in zip(clip,clip[1:]+clip[:1]));sg=1 if orient>=0 else -1
 def side(p,a,b):return sg*((b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0]))
 out=subject
 for a,b in zip(clip,clip[1:]+clip[:1]):
  if not out:return 0.
  nxt=[];prev=out[-1];sp=side(prev,a,b)
  for q in out:
   sq=side(q,a,b)
   if (sp>=0)!=(sq>=0):
    t=sp/(sp-sq);nxt.append((prev[0]+t*(q[0]-prev[0]),prev[1]+t*(q[1]-prev[1])))
   if sq>=0:nxt.append(q)
   prev=q;sp=sq
  out=nxt
 return abs(sum(a[0]*b[1]-b[0]*a[1]for a,b in zip(out,out[1:]+out[:1])))*.5 if len(out)>2 else 0.
def coplanarity(g,h,pairs):
 out=[]
 for i,j in pairs:
  a=[g['v'][x]for x in g['f'][i]];b=[h['v'][x]for x in h['f'][j]];n=(a[1]-a[0]).cross(a[2]-a[0]).normalized();m=(b[1]-b[0]).cross(b[2]-b[0]).normalized()
  if n.dot(m)<.99999 or max(abs((x-a[0]).dot(n))for x in b)>2e-6:continue
  k=max(range(3),key=lambda i:abs(n[i]));project=lambda x:tuple(float(x[i])for i in range(3)if i!=k);area=clip2(list(map(project,a)),list(map(project,b)))
  if area>1e-9:out.append((i,j,area))
 return out
new_pairs=[];bad=[];near_set=set();old_tree_count=0
# Actual source new/new contacts are checked against exact pure geometry converted to BVH; no additional actual intersections.
source_bvh={n:bv([Vector(v)for v in p['v']],[[f[0],f[i],f[i+1]]for f in p['f']for i in range(1,len(f)-1)])for n,p in partsmap.items()}
for i,p in enumerate(parts):
 n=p['name'];g=cache[n]
 for q in parts[i+1:]:
  k=q['name'];h=cache[k];ifov=ov(g['b'],h['b'])
  if min(ifov)<=1e-8:continue
  hits=g['tree'].overlap(h['tree']);source_hits=source_bvh[n].overlap(source_bvh[k]);assert bool(hits)==bool(source_hits),(n,k,len(hits),len(source_hits));cp=coplanarity(g,h,hits)
  if cp:bad.append((n,k,cp))
  if hits:new_pairs.append({'a':n,'b':k,'actual_surface_triangle_pairs':len(hits),'source_expected_surface_contact':True})
# Candidate bounds from actual evaluated bound boxes (not just old source). No arbitrary exclusions except dedicated volume shell.
for o in list(s.objects):
 n=o.name
 if n in newset or o.type not in ('MESH','CURVE'):continue
 eo=o.evaluated_get(deps);bound=[eo.matrix_world@Vector(x)for x in eo.bound_box];ob=bounds(bound)
 for p in parts:
  g=cache[p['name']];pair=(p['name'],n)
  if min(ov(g['b'],ob))<=1e-8:continue
  near_set.add(n)
  if n not in cache:cache[n]=build(o);old_tree_count+=1
  h=cache[n];hits=g['tree'].overlap(h['tree']);cp=coplanarity(g,h,hits)
  if cp:bad.append((pair,cp))
  # AABB overlap alone isn't intersection. Actual interior containment checked on vertices when no crossing.
  contained=False
  if not hits:
   for v in g['v']:
    if all(h['b'][0][i]+2e-6<v[i]<h['b'][1][i]-2e-6 for i in range(3)) and inside(h['tree'],v):contained=True;break
   if not contained and all(g['b'][0][i]<h['b'][0][i]and h['b'][1][i]<g['b'][1][i]for i in range(3)):contained=any(inside(g['tree'],v)for v in h['v'])
  # Deliberately enclosed atmosphere is explicitly not collidable/opaque geometry.
  vol=bool(o.type=='MESH' and len(o.data.materials)==1 and o.data.materials[0].use_nodes and (lambda t:bool(t and t.inputs['Volume'].is_linked and not t.inputs['Surface'].is_linked))(o.data.materials[0].node_tree.nodes.get('Material Output')))
  if hits or contained:
   if vol:assert not hits,(pair,'unexpected actual atmosphere surface intersects');continue
   assert pair in allowed_pairs,(pair,'unexpected old actual contact',len(hits),contained)
assert not bad,bad[:8]
# Actual fixed opening ray first hits exact replacement surfaces and exact route old/new classifications.
route_after=list(map(trace,route));assert route_after==route_before,'existing lane/entry ray drift'
assert min(p['lo'][0]for p in mixparts)>.47 and max(p['hi'][0]for p in shparts)<-1.35;assert all(g['b'][0][1]>-.09 for n,g in cache.items()if n in newset)
actual_rays=[];actual_exterior_rays=[]
# Existing real centre awning brace can mask the high exterior Bay0 rays. Aperture-first-hit starts at y+.005, behind that exterior bracket and in front of every sampled new slat/sheet/partition.
brace=exact('Anchored diagonal steel awning brace.002');assert brace.type=='MESH';vals(brace.location,(-2.645,-.5125,2.63),2e-5);assert len(brace.data.vertices)==32 and len(brace.data.polygons)==18
bb=raw_bounds(brace);assert bb[1][1]<.005 and bb[0][1]<-.95,bb
for row in shproof['source_rays']:
 x=row['x'];z=row['z'];expected=row['first'][1];t=trace(('Bay0 aperture exact first-hit',(x,.005,z),(0,1,0),1.3));assert t['hit']and t['object']==expected,(row,t);approx(t['point'][1],row['first'][0],1e-5);actual_rays.append(t)
 e=trace(('Bay0 exterior fixture visibility',(x,-.10,z),(0,1,0),1.4));assert e['hit']and e['object']in(expected,brace.name),(row,e);e['expected_aperture_first_hit']=expected;e['retained_legal_awning_brace_occlusion']=e['object']==brace.name;actual_exterior_rays.append(e)
for row in sproof['source_rays']:
 x,z=row['x_z'];expected=row['first_source_hit'][1];t=trace(('Bay2 aperture exact first-hit',(x,.005,z),(0,1,0),1.3));assert t['hit']and t['object']==expected,(row,t);approx(t['point'][1],row['first_source_hit'][0],1e-5);actual_rays.append(t)
 e=trace(('Bay2 exterior visibility',(x,-.10,z),(0,1,0),1.4));assert e['hit']and e['object']==expected,(row,e);e['expected_aperture_first_hit']=expected;e['retained_legal_awning_brace_occlusion']=False;actual_exterior_rays.append(e)
assert len(actual_rays)==79 and len(actual_exterior_rays)==79
# Actual original snapshots match, all prior retained scan rows verified and original graphs unchanged.
assert set(o.name for o in s.objects)==before_names-old_names|newset
assert unchanged=={o.name:obj_digest(o)for o in s.objects if o.name not in newset};assert material_before=={m.name:digest(material_state(m))for m in bpy.data.materials if m.name in material_before};assert world_before==digest({'name':s.world.name,'graph':node_graph(s.world.node_tree)}) and camera_state(street)==street_before
assert light_names==set(o.name for o in s.objects if o.type=='LIGHT') and s.camera==street
for n,row in scan['actual_mesh_assignments'].items():
 if n in old_names or n=='Asphalt continuous east':assert n not in s.objects;continue
 o=exact(n);assert o.data.materials[0].name==row['new_role']and o.data.uv_layers.get('ScanMetricPBR').active_render
# New cameras actual projection only, no change to historical fixed street.
close=[]
for spec,pp in zip(mproof['camera_projection'][1:],(shparts,mixparts)):
 name='E2H '+spec['camera'];assert name not in bpy.data.objects and name not in bpy.data.cameras;d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=spec['location_m'];o.rotation_euler=(Vector(spec['target_m'])-o.location).to_track_quat('-Z','Y').to_euler();d.lens=spec['lens_mm'];d.clip_end=150;d.sensor_width=36.;d.sensor_fit='HORIZONTAL';bpy.context.view_layer.update()
 pr=[world_to_camera_view(s,o,new[p['name']].matrix_world@v.co)for p in pp for v in new[p['name']].data.vertices];lo=tuple(min(x[i]for x in pr)for i in range(3));hi=tuple(max(x[i]for x in pr)for i in range(3));assert 0<lo[0]<hi[0]<1 and 0<lo[1]<hi[1]<1 and lo[2]>0,(name,lo,hi)
 expected=[1920*lo[0],1080*(1-hi[1]),1920*hi[0],1080*(1-lo[1])];vals(expected,spec['source_projection_bbox_1920_1080_pixels'],.10)
 close.append((o,{'camera_state':camera_state(o),'actual_projection_normalized':[lo,hi],'source_projection_match_px':expected}))
assert camera_state(street)==street_before and set(o.name for o in s.objects)==(before_names-old_names|newset)|{o.name for o,_ in close}
pre={'state':'ACTUAL_E2H_COPY_REPLACEMENT_PRE_RENDER_NOT_NATIVE_NOT_ART','input_sha256':sha(copy),'E2G_final_sha256':root_E2G,'E2G_preserved_frames':gframes,'actual_removed_exact_names':sorted(old_names),'actual_removed_old_source_geometry_roles':expected_old,'new_count':len(new),'actual_triangles':sum(x['actual_triangle_count']for x in closed_rec),'actual_closed_meshes':closed_rec,'actual_scan_source_roles_retained':scan_role_read,'actual_removed_prior_scan_names':removed_scan,'actual_retained_prior_scan_count':len(scan['actual_mesh_assignments'])-1-len(removed_scan),'actual_UV_and_role_records':uv_rec,'actual_84_seat_records':seats,'actual_secondary_cast_seats':secondary_seats,'actual_new_pairs':new_pairs,'actual_near_old_objects':sorted(near_set),'actual_near_old_evaluated_BVH_new_builds':old_tree_count,'actual_same_facing_positive_area_pairs':bad,'actual_79_opening_first_hits':actual_rays,'actual_79_exterior_visibility_rays':actual_exterior_rays,'measured_retained_legal_brace':{'name':brace.name,'raw_bounds':bb,'occluded_count':sum(x['retained_legal_awning_brace_occlusion']for x in actual_exterior_rays)},'actual_unchanged_28_route_trace':route_after,'classification':'equal old/new route ray samples, no swept gameplay claim','actual_existing_object_digests_sha256':digest(unchanged),'actual_existing_material_digests_sha256':digest(material_before),'actual_world_digest':world_before,'actual_fixed_camera':street_before,'actual_close_views':[p for o,p in close],'actual_local_weather_shaders':weather_receipts,'actual_light_names_unchanged':sorted(light_names)}
write('PREFLIGHT_ACTUAL.json',pre);print('E2H_ACTUAL_PREFLIGHT_PASS',len(new),len(seats),len(actual_rays),flush=True)
s.camera=street;s.render.filepath=str(R/'STREET_SHOPFRONTS.png');bpy.ops.wm.save_as_mainfile(filepath=str(R/'facade_r12E2H.blend'));plain(R/'facade_r12E2H.blend');saved=sha(R/'facade_r12E2H.blend')
frames={}
for o,n in [(street,'STREET_SHOPFRONTS.png'),(close[0][0],'BAY0_CLOSE.png'),(close[1][0],'BAY2_CLOSE.png')]:
 assert not os.path.lexists(R/n);s.camera=o;s.render.filepath=str(R/n);t=time.perf_counter();bpy.ops.render.render(write_still=True);ev=png(R/n);ev.update(camera=o.name,matrix=mat4(o.matrix_world),lens=o.data.lens,elapsed_seconds=time.perf_counter()-t);frames[n]=ev;write(n+'.frame.json',ev);print('E2H_FRAME_PASS',n,ev,flush=True)
assert sha(R/'facade_r12E2H.blend')==saved and sha(copy)==pre['input_sha256'];assert camera_state(street)==street_before
for rel,row in plan['inputs'].items():verify(B/rel,row['sha256'],row['bytes'])
assert check_E2G(root_E2G)==gframes
write('ACTUAL_E2H_RECEIPT.json',{'state':'ACTUAL_THREE_FRAME_COPY_SHOPFRONT_NOT_NATIVE_NOT_AAA','source_sha256':sha(Path(__file__)),'input_sha256':sha(copy),'E2G_final_sha256':root_E2G,'actual_preflight_sha256':sha(R/'PREFLIGHT_ACTUAL.json'),'actual_editable_sha256':saved,'frames':frames,'original_E2F_and_E2G_preserved':True});print('E2H_ACTUAL_COMPLETED',flush=True)
