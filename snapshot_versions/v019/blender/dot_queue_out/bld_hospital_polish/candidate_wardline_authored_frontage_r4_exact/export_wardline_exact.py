import bpy,math,json,hashlib,sys,shutil,numpy as np,bmesh
from pathlib import Path
from functools import lru_cache
from mathutils import Vector
from mathutils.bvhtree import BVHTree
assert '--export-exact' in sys.argv
P=Path(__file__).resolve().parent;SRC=P.parent/'candidate_wardline_authored_frontage_r4';root=P.parents[2]
assert not (P/'wardline_polish_shell.fbx').exists() and shutil.disk_usage(P).free>8*2**30
source_pins=json.loads((SRC/'SOURCE_PINS.json').read_bytes());assert all(hashlib.sha256((root/r['path']).read_bytes()).hexdigest()==r['sha256'] for r in source_pins)
a=SRC/'build_wardline_polish.py';g={'__file__':str(a)};exec(compile(a.read_text(encoding='utf8'),str(a),'exec'),g)
s=g['s'];roles=g['roles'];M=g['M'];prod=[(r,o) for r,oo in roles.items() for o in oo if o.type=='MESH'];assert len(prod)>100
# Reduce excessive repeated low-priority CC0 stock/duct fragments without altering exact original host.
for r,o in prod:
 if '_eq' not in r:continue
 for mo in o.modifiers:
  if mo.type=='DECIMATE':
   mo.ratio=min(mo.ratio,max(.12,mo.ratio*.58))
   break
 else:
  o.data.calc_loop_triangles();n=len(o.data.loop_triangles)
  if n>2200:
   mo=o.modifiers.new('Repeated donor fragment bounded LOD','DECIMATE');mo.ratio=2200/n
bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
def coords(o):
 m=o.evaluated_get(deps).data;m.calc_loop_triangles();return [o.matrix_world@v.co for v in m.vertices],[tuple(t.vertices) for t in m.loop_triangles]
geo={o:coords(o) for r,o in prod};bb={o:([min(v[i] for v in vv) for i in range(3)],[max(v[i] for v in vv) for i in range(3)]) for o,(vv,ff) in geo.items()}
def tree(obs):
 v=[];f=[]
 for o in obs:
  vv,ff=geo[o];k=len(v);v.extend(vv);f.extend(tuple(k+i for i in t) for t in ff)
 return BVHTree.FromPolygons(v,f,all_triangles=True) if f else None
settle=[];defects=[]
for rec in g['equipment']:
 oo=roles[rec['group']];v=[v for o in oo for v in geo[o][0]];lo=[min(a[i] for a in v) for i in range(3)];hi=[max(a[i] for a in v) for i in range(3)];z=lo[2]
 near=[o for r,o in prod if o not in oo and not ('water' in r.lower() or 'water' in o.name.lower() or 'growth' in r.lower()) and bb[o][1][0]>=lo[0]-.025 and bb[o][0][0]<=hi[0]+.025 and bb[o][1][1]>=lo[1]-.025 and bb[o][0][1]<=hi[1]+.025 and bb[o][1][2]>=z-.20 and bb[o][0][2]<=z+.10]
 T=tree(near);gaps=[]
 if T:
  vv=[a for a in v if a.z<=z+.045]
  for a in vv[::max(1,len(vv)//180)]:
   q,n,i,d=T.ray_cast(Vector((a.x,a.y,a.z+.065)),Vector((0,0,-1)),.265)
   if q is not None and n.z>.15 and abs(q.z-z)<.17:gaps.append(q.z-a.z)
 delta=min(gaps,key=abs) if gaps else None
 if delta is not None and .008<abs(delta)<=.12:
  for o in oo:
   o.location.z+=delta;geo[o]=([a+Vector((0,0,delta)) for a in geo[o][0]],geo[o][1]);bb[o][0][2]+=delta;bb[o][1][2]+=delta
  rec['center'][2]+=delta;rec['base_z']+=delta
 if delta is None or abs(delta)>.12:defects.append([rec['id'],rec['group'],delta,lo,hi])
 settle.append({'group':rec['group'],'measured_low_vertices':len(gaps),'measured_delta':delta,'neighbor_count':len(near)})
bpy.context.view_layer.update()
(P/'SEATING_PREFLIGHT.json').write_text(json.dumps({'settle':settle,'unsupported':defects},indent=2),encoding='utf8')
assert not defects,('actual_support_defects_before_serialization',defects)

@lru_cache(None)
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
\nprod_mats={m for _,ob in prod for m in ob.data.materials if m};all_mats={m for ob in s.objects if ob.type=='MESH' for m in ob.data.materials if m};maps={};hashnames={};made={};binding={};raw_pins={x['sha256'] for x in source_pins}
def source_file(im):
 q=Path(bpy.path.abspath(im.filepath));return q if q.is_file() else None

def payload(im):
 pp=source_file(im);b=pp.read_bytes() if pp else (bytes(im.packed_file.data) if im.packed_file else None);assert b,('missing_map_source',im.name,im.filepath);h=hashlib.sha256(b).hexdigest();assert h in raw_pins,('unpinned_map_source',im.name,h);return pp,b,h

def local_copy(im):
 pp,raw,h=payload(im)
 if h in hashnames:return hashnames[h]
 name=pp.name if pp else Path(im.filepath).name
 if not name or '.' not in name:name=im.name+'.png'
 if name in maps and maps[name]['sha256']!=h:name=Path(name).stem+'_'+h[:12]+Path(name).suffix
 f=P/name;assert not f.exists();f.write_bytes(raw);assert H(f)==h;hashnames[h]=name;maps[name]={'sha256':h,'bytes':len(raw),'dimensions':list(im.size),'kind':'unchanged_verified_source','source':str(pp) if pp else im.filepath};return name

def derivative(im,label,operation,factor=None,channel=None,cv=None):
 pp,raw,h=payload(im);key=(h,operation,tuple(factor) if factor else None,channel,cv)
 if key in made:return made[key]
 buf=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(buf);a=buf.reshape(-1,4);rgb=a[:,:3]
 if operation=='multiply':rgb[:]=np.clip(rgb*np.array(factor,dtype=np.float32)[None,:],0,1)
 elif operation=='hsv_saturation_value':
  sat,val=factor;mx=np.max(rgb,axis=1,keepdims=True);rgb[:]=np.clip((rgb*sat+mx*(1-sat))*val,0,1)
 elif operation in ('packed_channel','packed_channel_scaled'):
  ch=a[:,channel:channel+1].copy();mult=(factor[0] if operation=='packed_channel_scaled' else 1.0);rgb[:]=np.clip(np.repeat(ch,3,axis=1)*mult,0,1);a[:,3]=1
 else:raise RuntimeError(operation)
 w,hh=im.size;safe=''.join(c if c.isalnum() else '_' for c in label.lower())[:48];tag=hashlib.sha256(str(key).encode()).hexdigest()[:12];nm='ward_'+safe+'_'+tag+'.png';f=P/nm
 # Any derivative created by the interrupted original attempt is verified by key, byte hash and actual decoded pixel values, and reused once.
 prior=list(P.glob('*_'+tag+'.png'));assert len(prior)<=1,('duplicate_derivative_key',tag)
 cs='Non-Color' if operation.startswith('packed_channel') else im.colorspace_settings.name
 if prior:
  f=prior[0];nm=f.name;old_receipt=json.loads((P/'EXACT_EXPORT_FAIL.md').read_text(encoding='utf-8').split('```json\n')[1].split('\n```')[0]);prev={x['file']:x for x in old_receipt};assert nm in prev and H(f)==prev[nm]['sha256'] and f.stat().st_size==prev[nm]['bytes'],('prior_derivative_changed',nm)
  di=bpy.data.images.load(str(f),check_existing=True);di.colorspace_settings.name=cs;assert tuple(di.size)==(w,hh);oldbuf=np.empty(len(di.pixels),np.float32);di.pixels.foreach_get(oldbuf);err=float(np.quantile(np.abs(oldbuf.reshape(-1,4)[:,:3]-a[:,:3]),.99));assert err<.032,('prior_derivative_pixels_differ',nm,err)
  print('REUSED_PRIOR_DERIVATIVE',nm,err,flush=True)
 else:
  di=bpy.data.images.new(nm,width=w,height=hh,alpha=not operation.startswith('packed_channel'));di.colorspace_settings.name=cs;di.pixels.foreach_set(buf);di.update();di.filepath_raw=str(f);di.file_format='PNG';di.save()
 dh=H(f);maps[nm]={'sha256':dh,'bytes':f.stat().st_size,'dimensions':[w,hh],'kind':operation,'source':str(pp) if pp else im.filepath,'source_sha256':h,'factor':factor,'source_channel':channel};hashnames[dh]=nm;made[key]=di;return di
# Bake actual linked calibration/ARM branches rather than label an unbound packed file as production PBR.
for mat in all_mats:
 if not mat.use_nodes:continue
 nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF')
 if bs is None:continue
 for sock in ('Base Color','Roughness','Metallic'):
  if not bs.inputs[sock].is_linked:continue
  old=bs.inputs[sock].links[0].from_node;out=bs.inputs[sock].links[0].from_socket;di=None
  if old.type=='TEX_IMAGE':continue
  if old.type=='MIX_RGB' and old.blend_type=='MULTIPLY':
   assert old.inputs[1].is_linked;im=old.inputs[1].links[0].from_node.image;di=derivative(im,mat.name+'_'+sock,'multiply',list(old.inputs[2].default_value)[:3])
  elif old.type=='MATH' and old.operation=='MULTIPLY':
   links=[(i,x.links[0]) for i,x in enumerate(old.inputs[:2]) if x.is_linked];assert len(links)==1,(mat.name,sock,'unexpected multiply graph',len(links));i,lk=links[0];scale=old.inputs[1-i].default_value;up=lk.from_node
   if up.type=='TEX_IMAGE':di=derivative(up.image,mat.name+'_'+sock,'multiply',[scale]*3)
   elif up.type in {'SEPARATE_COLOR','SEPRGB'}:
    assert up.inputs[0].is_linked and up.inputs[0].links[0].from_node.type=='TEX_IMAGE' and sock in ('Roughness','Metallic'),(mat.name,sock,up.type);im=up.inputs[0].links[0].from_node.image;ch={'R':0,'Red':0,'G':1,'Green':1,'B':2,'Blue':2}[lk.from_socket.name];di=derivative(im,Path(im.name).stem+'_'+sock,'packed_channel_scaled',[scale],channel=ch);print('DERIVED_NESTED_ARM',mat.name,sock,im.name,ch,scale,flush=True)
   else:raise RuntimeError(('unsupported nested multiply',mat.name,sock,up.type))
  elif old.type=='HUE_SAT':
   im=old.inputs['Color'].links[0].from_node.image;di=derivative(im,mat.name+'_'+sock,'hsv_saturation_value',[old.inputs['Saturation'].default_value,old.inputs['Value'].default_value])
  elif old.type in {'SEPARATE_COLOR','SEPRGB'}:
   im=old.inputs[0].links[0].from_node.image;ch={'R':0,'Red':0,'G':1,'Green':1,'B':2,'Blue':2}[out.name];assert sock in {'Roughness','Metallic'},(mat.name,sock);di=derivative(im,Path(im.name).stem+'_'+sock,'packed_channel',channel=ch)
  elif old.type=='MIX' and mat.name=='old_bed_frame' and sock=='Base Color':
   assert old.blend_type=='MULTIPLY' and old.data_type=='RGBA'
   active=[i for i in old.inputs if i.enabled and i.is_linked];tx=[i.links[0].from_node for i in active if i.links[0].from_node.type=='TEX_IMAGE'];vc=[i.links[0].from_node for i in active if i.links[0].from_node.type=='VERTEX_COLOR'];assert len(tx)==len(vc)==1
   vals=[]
   for r,o in prod:
    if mat not in list(o.data.materials):continue
    attr=o.data.color_attributes.get(vc[0].layer_name) or o.data.color_attributes.active_color;assert attr is not None,(o.name,vc[0].layer_name)
    vals.extend(tuple(d.color)[:3] for d in attr.data)
   arr=np.array(vals);assert len(arr) and np.max(np.ptp(arr,axis=0))<1e-5,('nonuniform genuine vertex-color requires bake; stop',np.min(arr,axis=0),np.max(arr,axis=0))
   factor=float(old.inputs[0].default_value);di=derivative(tx[0].image,mat.name+'_'+sock,'multiply',list((1-factor)+factor*arr[0]))
  elif old.type=='MIX' or old.type=='GROUP':
   raise RuntimeError(('unsupported actual production material branch',mat.name,sock,old.type))
  else:raise RuntimeError(('unexpected material input',mat.name,sock,old.type))
  assert di;n=nt.nodes.new('ShaderNodeTexImage');n.image=di;nt.links.new(n.outputs['Color'],bs.inputs[sock])
# Only images genuinely feeding Material Output are counted; glTF AO helper not part of BSDF graph.
def reachable(mat):
 nt=mat.node_tree;todo=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'];seen=set()
 while todo:
  n=todo.pop()
  if n in seen:continue
  seen.add(n)
  for inp in n.inputs:
   todo.extend(l.from_node for l in inp.links)
 return seen
loc={};native_files=set();prod_files=set();binding={}
for mat in sorted(all_mats,key=lambda m:m.name):
 if not mat.use_nodes:continue
 nt=mat.node_tree;seen=reachable(mat)
 for node in list(nt.nodes):
  if node not in seen and (node.type in {'TEX_IMAGE','HUE_SAT','MIX_RGB','MATH','SEPARATE_COLOR','SEPRGB'} or node.type=='GROUP'):nt.nodes.remove(node)
 for n in seen:
  if n.type!='TEX_IMAGE' or not n.image:continue
  im=n.image
  if im.name not in loc:
   pp=source_file(im)
   if pp and pp.parent==P and pp.name in maps:fn=pp.name
   else:fn=local_copy(im)
   loc[im.name]=fn
   if im.packed_file:
    try:im.unpack(method='REMOVE')
    except RuntimeError:pass
   im.filepath=str(P/fn)
  fn=loc[im.name];native_files.add(fn)
  if mat in prod_mats:prod_files.add(fn);binding.setdefault(mat.name,set()).add(fn)
# Evaluate all exact meshes, explicitly triangulate; repair only genuinely collapsed UV area; preserve geometry identity.
rows={};removed=0;uvrepairs=0;deps=bpy.context.evaluated_depsgraph_get();bpy.context.view_layer.update()
for i,(r,ob) in enumerate(prod):
 ev=ob.evaluated_get(deps);me=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=deps)
 for mo in list(ob.modifiers):ob.modifiers.remove(mo)
 ob.data=me;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.triangulate(bm,faces=list(bm.faces));bad=[f for f in bm.faces if f.calc_area()<5e-12]
 if bad:removed+=len(bad);bmesh.ops.delete(bm,geom=bad,context='FACES')
 bm.to_mesh(me);bm.free();me.update();me.calc_loop_triangles();uv=me.uv_layers.active or me.uv_layers.new(name='MetricRepair');local_uv=0
 for t in me.loop_triangles:
  aa,bb,cc=[uv.data[j].uv for j in t.loops];u=bb-aa;v=cc-aa
  if abs(u.x*v.y-u.y*v.x)<1e-11 or not all(math.isfinite(q) for x in (aa,bb,cc) for q in x):
   v0,v1,v2=[me.vertices[j].co for j in t.vertices];u=(v1-v0).normalized();nn=(v1-v0).cross(v2-v0).normalized();v=nn.cross(u)
   for j,p in zip(t.loops,(v0,v1,v2)):uv.data[j].uv=((p-v0).dot(u)/2,(p-v0).dot(v)/2)
   uvrepairs+=1;local_uv+=1
 n=len(me.loop_triangles);assert 0<n<17000,(ob.name,n)
 old=ob.name;ob['ff_role']=r;ob['ff_name']=old;ob['ff_index']=i;ob.name=old if old.startswith(('Lantern_','Blade_','Sign_')) else 'E%05d_%s'%(i,old[:47]);rows[ob.name]={'role':r,'original_name':old,'triangles':n,'uv_repaired':local_uv}
