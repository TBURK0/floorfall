"""Guarded source-only orchestration until explicit independent peer and parent slot grant.
Runs on a new immutable byte-exact E2F copy. No original or E2G writes. Renders 3 fixed controls + extra eye-level lowpoint.
"""
import os,sys,stat,hashlib,json,time,zlib,struct as pngstruct,runpy
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;E2=ROOT/'floorfall_cloud_r12_facade_E2F';G=ROOT/'floorfall_cloud_r12_facade_E2G'
PRIOR=HERE.with_name('floorfall_cloud_r12_drainage_connected_wet_R1'); R1B=HERE.with_name('floorfall_cloud_r12_drainage_connected_wet_R1B')
PINS={'top_uv_source.py':'0cf5085845e953636eb7a85fc8a06fcf97f679be67eaf50013b3c1db2cbc6148','TOP_UV_PROOF.json':'840a84fd8daa12ce61503682e94c58ead98539e76ad255481d8c4416a350488e','copy_candidate_adapter.py':'8e87ef26049efb34249a26ce2d26fedb17e8937c2cf20526c95295c973d802d9'}
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def plain(p):
 assert p.resolve(strict=True)==p and stat.S_ISREG(os.lstat(p).st_mode)and not p.is_symlink(),p
 return p
def verify(p,h,b=None):
 plain(p);assert sha(p)==h and (b is None or p.stat().st_size==b),p
 return p
def safe_dirs(r):
 for p in (r,*r.parents):
  assert p.resolve(strict=True)==p and stat.S_ISDIR(os.lstat(p).st_mode)and not p.is_symlink(),p
def png(p):
 d=plain(p).read_bytes();assert d[:8]==b'\x89PNG\r\n\x1a\n';i=8;cnt=0;types=[];data=[]
 while i<len(d):
  assert i+12<=len(d);k,t=pngstruct.unpack_from('>I4s',d,i);v=d[i+8:i+8+k];assert len(v)==k and i+12+k<=len(d) and zlib.crc32(t+v)&0xffffffff==pngstruct.unpack_from('>I',d,i+8+k)[0]
  i+=12+k;cnt+=1;types.append(t)
  if cnt==1:assert t==b'IHDR' and pngstruct.unpack('>IIBBBBB',v)==(1920,1080,8,2,0,0,0)
  if t==b'IDAT':data.append(v)
  if t==b'IEND':assert not v;break
 assert i==len(d)and types[-1]==b'IEND'and len(data)>0 and types.count(b'IHDR')==types.count(b'IEND')==1
 # Validates complete deflate stream and reverses every row's filter to prove RGB raster decode.
 dz=zlib.decompressobj();raw=dz.decompress(b''.join(data))+dz.flush();stride=1920*3;assert dz.eof and not dz.unused_data and not dz.unconsumed_tail and len(raw)==1080*(stride+1)
 old=bytearray(stride);rgb=hashlib.sha256();filters=[]
 for y in range(1080):
  f=raw[y*(stride+1)];filters.append(f);r=bytearray(raw[y*(stride+1)+1:(y+1)*(stride+1)]);assert 0<=f<=4
  if f==1:
   for k in range(3,stride):r[k]=(r[k]+r[k-3])&255
  elif f==2:
   for k in range(stride):r[k]=(r[k]+old[k])&255
  elif f==3:
   for k in range(stride):r[k]=(r[k]+((r[k-3]if k>=3 else 0)+old[k])//2)&255
  elif f==4:
   for k in range(stride):
    a=r[k-3]if k>=3 else 0;b=old[k];c=old[k-3]if k>=3 else 0;v=a+b-c
    pa,pb,pc=abs(v-a),abs(v-b),abs(v-c);r[k]=(r[k]+(a if pa<=pb and pa<=pc else b if pb<=pc else c))&255
  rgb.update(r);old=r
 return dict(sha256=sha(p),bytes=len(d),dimensions=[1920,1080],png_crc_chunks=cnt,decoded_RGB_sha256=rgb.hexdigest(),filter_types=sorted(set(filters)))
def check_E2G(h):
 verify(G/'ACTUAL_EXPLORATORY_RECEIPT.json',h)
 rec=json.loads((G/'ACTUAL_EXPLORATORY_RECEIPT.json').read_text())
 assert rec['state']=='ACTUAL_FIVE_FRAME_EXPLORATORY_RECOVERY_NOT_NATIVE_NOT_AAA' and rec['prior_original_outputs_preserved'] is True and rec['saved_model_copy_sha256']=='9e37075f0a1d1fe2c552ffe329b315d2de936853a3b54aa407f24aa82d620efa'
 assert set(rec['frames'])=={'street_eye.png','street_eye_dry.png','street_eye_damp.png','roof_macro.png','secondary_court_macro.png'}
 r={}
 for n,ev in rec['frames'].items():
  p=(E2 if n=='street_eye.png'else G)/n;assert str(p)==ev['file']
  v=png(p);assert all(v[k]==ev[k]for k in ('sha256','bytes','dimensions','png_crc_chunks'));r[n]=v
 verify(G/'RECOVERY_BINDING_RECEIPT.json',rec['binding_sha256'])
 return r
def write(p,d):
 assert not os.path.lexists(p)
 with p.open('x')as f:json.dump(d,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
def digest(d):return hashlib.sha256(json.dumps(d,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def val(x):
 if isinstance(x,(str,bool,int,float,type(None))):return x
 if hasattr(x,'name')and hasattr(x,'bl_rna'):return {'RNA':x.bl_rna.identifier,'name':x.name}
 try:return [val(q)for q in x]
 except TypeError:return str(type(x))
def node_graph(nt):
 if nt is None:return None
 return {'nodes':sorted([{'name':n.name,'type':n.bl_idname,'operation':getattr(n,'operation',None),'blend_type':getattr(n,'blend_type',None),'space':getattr(n,'space',None),'uv_map':getattr(n,'uv_map',None),'image':getattr(getattr(n,'image',None),'name',None),'object':getattr(getattr(n,'object',None),'name',None),'inputs':[(i.identifier,val(i.default_value)if hasattr(i,'default_value')else None)for i in n.inputs],'outputs':[(i.identifier,val(i.default_value)if hasattr(i,'default_value')else None)for i in n.outputs],'ramp':[(float(e.position),val(e.color))for e in n.color_ramp.elements]if hasattr(n,'color_ramp')else None}for n in nt.nodes],key=lambda q:q['name']),'links':sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)for l in nt.links)}
def camera_state(o):return {'matrix':val(o.matrix_world),'lens':o.data.lens,'clip_start':o.data.clip_start,'clip_end':o.data.clip_end,'sensor_fit':o.data.sensor_fit,'sensor_width':o.data.sensor_width,'sensor_height':o.data.sensor_height,'shift':[o.data.shift_x,o.data.shift_y],'type':o.data.type}
def material_state(m):return {'name':m.name,'diffuse':val(m.diffuse_color),'use_nodes':m.use_nodes,'nodes':node_graph(m.node_tree),'use_backface_culling':m.use_backface_culling}
def obj_digest(o):
 d={'type':o.type,'matrix':val(o.matrix_world),'hide_render':o.hide_render,'hide_viewport':o.hide_viewport,'collections':sorted(c.name for c in o.users_collection),'modifiers':[(q.name,q.type,q.show_render,q.show_viewport)for q in o.modifiers]}
 if o.type=='MESH':
  m=o.data;d.update(vertices=[val(v.co)for v in m.vertices],faces=[tuple(p.vertices)for p in m.polygons],uv=[(l.name,l.active_render,[val(q.uv)for q in l.data])for l in m.uv_layers],materials=[mat.name if mat else None for mat in m.materials],material_indices=[p.material_index for p in m.polygons],smooth=[p.use_smooth for p in m.polygons])
  if 'bounded_wetness'in m.attributes:d['bounded_wetness']=[x.value for x in m.attributes['bounded_wetness'].data]
 elif o.type=='CURVE':
  d.update(materials=[mat.name if mat else None for mat in o.data.materials],bevel_depth=o.data.bevel_depth,bevel_resolution=o.data.bevel_resolution,splines=[{'type':q.type,'cyclic':q.use_cyclic_u,'points':[val(p.co)for p in q.points],'bezier':[(val(p.co),val(p.handle_left),val(p.handle_right))for p in q.bezier_points]}for q in o.data.splines])
 elif o.type=='CAMERA':d['camera']=camera_state(o)
 elif o.type=='LIGHT':d['light']={'type':o.data.type,'energy':o.data.energy,'color':val(o.data.color),'size':getattr(o.data,'size',None),'size_y':getattr(o.data,'size_y',None),'shape':getattr(o.data,'shape',None),'angle':getattr(o.data,'angle',None)}
 return digest(d)
def controls_state(s):return {'engine':s.render.engine,'device':s.cycles.device,'samples':s.cycles.samples,'seed':s.cycles.seed,'animated_seed':s.cycles.use_animated_seed,'denoise':s.cycles.use_denoising,'bounces':s.cycles.max_bounces,'diffuse_bounces':s.cycles.diffuse_bounces,'res':[s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage],'mode':s.render.image_settings.color_mode,'depth':s.render.image_settings.color_depth,'format':s.render.image_settings.file_format,'threadmode':s.render.threads_mode,'threads':s.render.threads,'view':s.view_settings.view_transform,'look':s.view_settings.look,'exposure':s.view_settings.exposure}
def main():
 # Verify this is the path-only successor and previous failed attempt inputs remain immutable.
 old_attempt=R1B/'actual_20261226T023425Z_ee736fb2-40e8-402c-abab-1e2d5bb81c9b'
 verify(old_attempt/'E2F_INPUT.blend','9e37075f0a1d1fe2c552ffe329b315d2de936853a3b54aa407f24aa82d620efa',51991424)
 verify(old_attempt/'render_actual.log','c2660ad3389f80ce4294ef8a8f17c98b3a62c4a914d0d36e61be72379ab7a227')
 verify(R1B/'render_candidate.py','8a8c2fda9f461847d69c6fa7385ac5438127b87efc1528646fe61f7c034750fd')
 verify(R1B/'launch_guard.sh','badf8d3490648912a110ac97d051082222cddee20c6b605051277a27c29dba8f')
 arg=sys.argv[sys.argv.index('--')+1:];assert len(arg)==2 and arg[0]=='--candidate'
 o=Path(arg[1]);assert o.parent==ROOT and o.name.startswith('floorfall_cloud_r12_drainage_connected_wet_R1C_actual_')
 safe_dirs(o);safe_dirs(E2);safe_dirs(G)
 for n,h in PINS.items():verify(R1B/n,h)
 adapter=runpy.run_path(str(R1B/'copy_candidate_adapter.py'));new,src=adapter['load']();sourceproof=json.loads((PRIOR/'SOURCE_PROOF.json').read_text());top,topproof=adapter['load_top']()
 rootg=os.environ['FLOORFALL_DRAIN_E2G_FINAL_SHA256'];prior=check_E2G(rootg)
 assert os.environ['FLOORFALL_DRAIN_LOG']==str(o/'render_actual.log');plain(o/'render_actual.log')
 original=verify(o/'E2F_INPUT.blend',new['PINS'][E2/'facade_r12E2F.blend'],51991424)
 for n in ('drainage_R1C.blend','drainage_R1C.blend1','drainage_R1C.blend@','ACTUAL_STAGE.json','street_water.png','street_dry.png','street_damp.png','street_lowpoint.png','ACTUAL_RENDER_RECEIPT.json'):assert not os.path.lexists(o/n),n
 import bpy
 from mathutils import Vector
 assert Path(bpy.data.filepath)==original and bpy.app.version==(4,3,2)
 s=bpy.context.scene;s.view_layers[0].update();street=s.objects['Street eye'];street0=camera_state(street);ctrl0=controls_state(s)
 assert ctrl0['res']==[1920,1080,100]and ctrl0['mode']=='RGB'and ctrl0['depth']=='8'and ctrl0['threads']==4
 old={'E2 wide replacement east integral road','E2 wide closed real water'}
 retained={x.name:obj_digest(x)for x in s.objects if x.name not in old}
 materials={m.name:digest(material_state(m))for m in bpy.data.materials}
 world=digest({'name':s.world.name,'graph':node_graph(s.world.node_tree)})
 # Guard on exact existing collection measured old object linked in it.
 c=s.objects['E2 wide replacement east integral road'].users_collection[0]
 ctrl=adapter['build_candidate'](s,c);optics=adapter['verify_actual_optics'](s,ctrl)
 def check_retained(extra=()):
  assert retained=={x.name:obj_digest(x)for x in s.objects if x.name not in {ctrl['road'].name,ctrl['water'].name,*extra}}
  assert materials=={m.name:digest(material_state(m))for m in bpy.data.materials if m.name in materials}
  assert world==digest({'name':s.world.name,'graph':node_graph(s.world.node_tree)}) and street0==camera_state(street) and ctrl0==controls_state(s)
 check_retained()
 # Supplemental lowpoint eye remains in exact old lane. No replacement of fixed street controls.
 name='E3 drainage side lowpoint eye';d=bpy.data.cameras.new(name);d.lens=27;d.sensor_width=36;d.sensor_fit='HORIZONTAL';d.clip_end=150
 close=bpy.data.objects.new(name,d);s.collection.objects.link(close);close.location=(5.6,-3.3,1.67);close.rotation_euler=(Vector((4.15,-1.65,.12))-close.location).to_track_quat('-Z','Y').to_euler()
 s.view_layers[0].update();assert -4.77<close.location.y<-.97 and abs(close.location.z-1.67)<2e-6
 # Confirm actual camera eye isn't embedded; vertical first hit is true candidate road from source lane.
 deps=bpy.context.evaluated_depsgraph_get();hit,loc,nrm,idx,obj,mx=s.ray_cast(deps,close.location,Vector((0,0,-1)),distance=3.)
 assert hit and obj==ctrl['road'] and abs(loc.z-new['GRADE'])<.02
 check_retained((name,))
 stage={'state':'ACTUAL_EXPLORATORY_DRAINAGE_R1C_PRE_RENDER_NOT_NATIVE_NOT_ART','original_E2F_sha256':sha(original),'exact_E2G_final_sha256':rootg,'E2G_all_frames_preserved_and_RGB_decoded':prior,'source_sha256':sha(PRIOR/'drainage_source.py'),'source_receipt_sha256':sha(PRIOR/'SOURCE_PROOF.json'),'candidate_adapter_sha256':sha(R1B/'copy_candidate_adapter.py'),'continuous_top_UV_source_sha256':sha(R1B/'top_uv_source.py'),'continuous_top_UV_proof_sha256':sha(R1B/'TOP_UV_PROOF.json'),'actual_fixed_camera':street0,'actual_side_camera':camera_state(close),'actual_side_eye_floor':val(loc),'actual_controls':ctrl0,'actual_optical_path_and_geometry':optics,'actual_retained_object_sha256':digest(retained),'actual_retained_material_sha256':digest(materials),'actual_world_sha256':world,'scope':'R1C path-only relocation successor to immutable R1B; actual copy-only controlled diagnostic; no rendered or native claim'}
 # Save distinct editable water state (fixed camera, new diagnostic camera included).
 s.camera=street;s.render.filepath=str(o/'street_water.png');adapter['set_condition'](ctrl,'water')
 dest=o/'drainage_R1C.blend';bpy.ops.wm.save_as_mainfile(filepath=str(dest),relative_remap=False)
 plain(dest);stage['editable_sha256']=sha(dest);stage['editable_bytes']=dest.stat().st_size
 write(o/'ACTUAL_STAGE.json',stage);print('DRAINAGE_R1C_ACTUAL_STAGE_PASS',flush=True)
 frames={}
 for state,camera,n in [('water',street,'street_water.png'),('dry',street,'street_dry.png'),('damp',street,'street_damp.png'),('water',close,'street_lowpoint.png')]:
  adapter['set_condition'](ctrl,state);s.camera=camera;check_retained((name,));f=o/n;assert not os.path.lexists(f)
  s.render.filepath=str(f);t=time.perf_counter();bpy.ops.render.render(write_still=True)
  ev=png(f);ev.update(condition=state,camera=camera.name,camera_matrix=val(camera.matrix_world),seconds=time.perf_counter()-t)
  frames[n]=ev;write(o/(n+'.frame.json'),ev);print('DRAINAGE_R1C_FRAME_PASS',n,flush=True)
 assert sha(dest)==stage['editable_sha256'] and sha(original)==stage['original_E2F_sha256']
 for n,h in PINS.items():verify(R1B/n,h)
 new['check_pins']()
 assert check_E2G(rootg)==prior;check_retained((name,))
 write(o/'ACTUAL_RENDER_RECEIPT.json',{'state':'ACTUAL_EXPLORATORY_DRAINAGE_R1C_4_VIEWS_NOT_NATIVE_NOT_AAA','stage_sha256':sha(o/'ACTUAL_STAGE.json'),'editable_sha256':sha(dest),'frames':frames,'all_prior_originals_preserved':True,'exact_E2G_final_sha256':rootg})
 print('DRAINAGE_R1C_ACTUAL_FOUR_FRAME_COMPLETE',flush=True)
if __name__=='__main__':main()
