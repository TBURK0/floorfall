import bpy,math,json,hashlib,sys,shutil,numpy as np,bmesh
from pathlib import Path
from functools import lru_cache
from mathutils import Vector
from mathutils.bvhtree import BVHTree
assert '--hospital-exact-verified-linear' in sys.argv
P=Path(__file__).resolve().parent;SRC=P.parent/'candidate_wardline_authored_frontage_r4';root=P.parents[2]
assert not (P/'wardline_polish_shell.fbx').exists() and shutil.disk_usage(P).free>8*2**30
prior_raw=json.loads((P/'EXACT_EXPORT_RECIPE_COMPARE_FAIL.json').read_text())['files']
assert all((P/k).is_file() and (P/k).stat().st_size==v['bytes'] and hashlib.sha256((P/k).read_bytes()).hexdigest()==v['sha256'] for k,v in prior_raw.items()),'prior raw files changed'
source_pins=json.loads((SRC/'SOURCE_PINS.json').read_bytes());assert all(hashlib.sha256((root/r['path']).read_bytes()).hexdigest()==r['sha256'] for r in source_pins)
a=SRC/'build_wardline_polish.py';g={'__file__':str(a)};exec(compile(a.read_text(encoding='utf8'),str(a),'exec'),g)
s=g['s'];roles=g['roles'];M=g['M'];prod=[(r,o) for r,oo in roles.items() for o in oo if o.type=='MESH'];assert len(prod)>100
# Reduce only repeated donor groups; retain architectural meshes exactly.
old=json.loads((P/'PREFLIGHT.json').read_text())
for r,o in prod:
 if '_eq' not in r or 'wheelchair_01' in o.name:continue
 n=old['counts'][o.name];orig=len(o.data.polygons);o.data.calc_loop_triangles();orig=max(1,len(o.data.loop_triangles))
 # Keep hero pump compressor, generator, and visible covered car more generously.
 f=.58 if any(q in r for q in ('eq172','eq173','eq008')) else .25
 target=max(32,int(n*f))
 if n<=50:continue
 mo=next((m for m in o.modifiers if m.type=='DECIMATE'),None)
 if mo is None:mo=o.modifiers.new('Repeated donor bounded physical LOD','DECIMATE')
 mo.ratio=min(1,max(.002,target/orig))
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
(P/'LINEAR_EXPORT_SEATING_PREFLIGHT.json').write_text(json.dumps({'settle':settle,'unsupported':defects},indent=2),encoding='utf8')
print('MEASURED_SUPPORT_DEFECTS',len(defects),defects,flush=True)


# Repair only measured source-degenerate faces and UV triangle areas in the reduced donor geometry.
prior=json.loads((P/'LOD_PREFLIGHT.json').read_text());badnames={r[0] for k in ('geo','uvbad') for r in prior[k]}
repaired=[]
for r,o in prod:
 if o.name not in badnames:continue
 deps=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(deps);me=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=deps)
 for mo in list(o.modifiers):o.modifiers.remove(mo)
 o.data=me;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.triangulate(bm,faces=list(bm.faces))
 def world_cross(f):
  a,b,c=[o.matrix_world@v.co for v in f.verts]
  return (b-a).cross(c-a).length
 bad=[f for f in bm.faces if f.calc_area()<5e-11]
 if o.name=='s_r4_growth_eq116_nettle_plant.002':
  # Match demonstrated world-coordinate check precisely, only one actual degenerate.
  bad=[f for f in bm.faces if world_cross(f)<1e-10]
  assert len(bad)==1,(o.name,'exact single measured world-degenerate face required',len(bad))
  assert all(world_cross(f)<1e-10 for f in bad)
  print('EXACT_DEGENERATE_WORLD_CROSS',world_cross(bad[0]),[list(o.matrix_world@v.co) for v in bad[0].verts],flush=True)
 if bad:bmesh.ops.delete(bm,geom=bad,context='FACES')
 count=len(bad);bm.to_mesh(me);bm.free();me.update();me.calc_loop_triangles()
 uv=me.uv_layers.active;assert uv is not None;fix=0
 for t in me.loop_triangles:
  a,b,c=[uv.data[i].uv for i in t.loops]
  if abs((b-a).cross(c-a))>=1e-12 and all(math.isfinite(x) for v in (a,b,c) for x in v):continue
  v0,v1,v2=[me.vertices[i].co for i in t.vertices];u=(v1-v0).normalized();n=(v1-v0).cross(v2-v0).normalized();v=n.cross(u)
  for i,w in zip(t.loops,(v0,v1,v2)):uv.data[i].uv=((w-v0).dot(u)/2,(w-v0).dot(v)/2)
  fix+=1
 repaired.append([o.name,count,fix])
bpy.context.view_layer.update()
(P/'LINEAR_EXPORT_REPAIR_RECEIPT.json').write_text(json.dumps(repaired,indent=2),encoding='utf8')
assert not defects,('measured supports',defects)

p=P
roles=g['roles'];m=g['old_manifest'];deps=bpy.context.evaluated_depsgraph_get();bpy.context.view_layer.update()
V=[];F=[];owner=[];groups={};geo=[];uvbad=[];counts={};bounds={};nodes={}
for role,obs in roles.items():
 for o in obs:
  me=o.evaluated_get(deps).data;me.calc_loop_triangles();u=me.uv_layers.active;v=[o.matrix_world@vv.co for vv in me.vertices]
  bounds[o.name]=[[min(w[i] for w in v) for i in range(3)],[max(w[i] for w in v) for i in range(3)]];counts[o.name]=len(me.loop_triangles)
  groups[o.name]=role;badg=badu=0
  for t in me.loop_triangles:
   q=[v[i] for i in t.vertices]
   if (q[1]-q[0]).cross(q[2]-q[0]).length<1e-10:badg+=1
   if u:
    q=[u.data[i].uv for i in t.loops]
    if abs((q[1]-q[0]).cross(q[2]-q[0]))<1e-12:badu+=1
   else:badu+=1
  if badg:geo.append([o.name,role,badg])
  if badu:uvbad.append([o.name,role,badu])
  if o.get('noncollision_visual') or 'water' in role.lower() or 'water' in o.name.lower():continue
  i=len(V);V.extend(v);F.extend(tuple(i+j for j in t.vertices) for t in me.loop_triangles);owner.extend([o.name]*len(me.loop_triangles))
T=BVHTree.FromPolygons(V,F,all_triangles=True)
def ray(p,d,l):
 q,n,i,t=T.ray_cast(Vector(p),Vector(d),l)
 return q,owner[i] if i is not None else None
fails=[];metrics={}
for name,pts0 in m['walking_paths'].items():
 for direction,pts in (('out',pts0),('back',pts0[::-1])):
  key=name+'_'+direction;low=99;num=0
  for a,b in zip(pts,pts[1:]):
   a=Vector(a);b=Vector(b);f=b-a;H=math.hypot(f.x,f.y);t=Vector((-f.y/H,f.x/H,0));J=math.ceil(H/.13);prior={}
   for j in range(J+1):
    c=a.lerp(b,j/J)
    for off in (-.39,-.195,0,.195,.39):
     x,y,z=c+t*off;ft,fo=ray((x,y,z+.30),(0,0,-1),.61)
     if ft is None or abs(ft.z-z)>=.265:fails.append([key,'floor',[x,y,z],fo]);continue
     h,ho=ray((x,y,ft.z+.034),(0,0,1),4.1);clear=h.z-ft.z if h else 10;low=min(low,clear);num+=1
     if clear<2.1:fails.append([key,'head',[x,y,z],ho,clear])
     for hh in (.43,1.02,1.71):
      pt=Vector((x,y,ft.z+hh));kk=(off,hh)
      if kk in prior:
       dv=pt-prior[kk]
       if dv.length>.003:
        q,o=ray(prior[kk],dv.normalized(),dv.length-.002)
        if q is not None:fails.append([key,'sweep',list(pt),o])
      prior[kk]=pt
  metrics[key]=[num,low]
for t in m['tread_samples']:
 x,y,z=t['p'];ft,o=ray((x,y,z+.192),(0,0,-1),.265)
 if ft is None or abs(ft.z-z)>=.018:fails.append(['tread',t,o,list(ft) if ft else None])
for d in m['doors']:
 x,y,z=d['xyz'];ft,o=ray((x,y,z+.41),(0,0,-1),.75);hit,ho=ray((x,y,z+.08),(0,0,1),4.)
 if not ft or abs(ft.z-z)>=.05 or not hit or hit.z-ft.z<2.1:fails.append(['door',d,o,ho])
out={'routes':metrics,'failures':fails,'geo':geo,'uvbad':uvbad,'counts':counts,'groups':groups,'bounds':bounds}
(P/'LINEAR_EXPORT_LOD_PREFLIGHT.json').write_text(json.dumps(out,indent=2),encoding='utf8');print('LOD_MEASURED',len(fails),len(geo),len(uvbad),sum(counts.values()),max(counts.values()),flush=True)
assert not fails and not geo and not uvbad and sum(counts.values())<=500000,('LOD route or degenerate gate',len(fails),len(geo),len(uvbad),sum(counts.values()))


assert counts==json.loads((P/'ZERO_FACE_LOD_PREFLIGHT.json').read_text())['counts'], 'geometry changed after independent visual gate'

@lru_cache(None)
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
prior_files=json.loads((P/'EXACT_EXPORT_PLAIN_NORMAL_FAIL.json').read_text())['files'];prod_mats={m for _,ob in prod for m in ob.data.materials if m};all_mats={m for ob in s.objects if ob.type=='MESH' for m in ob.data.materials if m};maps={};hashnames={};made={};binding={};raw_pins={x['sha256'] for x in source_pins}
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
 f=P/name
 if f.exists():
  assert prior_files[name]['sha256']==h==H(f) and prior_files[name]['bytes']==f.stat().st_size,('existing direct map bytes changed',name)
 else:raise RuntimeError(('unexpected new raw map during exact retry',name))
 assert H(f)==h;hashnames[h]=name;maps[name]={'sha256':h,'bytes':len(raw),'dimensions':list(im.size),'kind':'unchanged_verified_source','source':str(pp) if pp else im.filepath};return name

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
# Exact source constants and affine/color operation chains, with actual alpha proof.
def const(i):
 v=i.default_value
 return tuple(v) if hasattr(v,'__len__') else float(v)
def eval_link(lk,mat,linear=False):
 n=lk.from_node;t=n.type
 if t=='TEX_IMAGE':
  assert n.image
  buf=np.empty(len(n.image.pixels),np.float32);n.image.pixels.foreach_get(buf);a=buf.reshape(-1,4)
  rgb=a[:,:3].copy()
  if linear and lk.from_socket.name!='Alpha':
   assert n.image.colorspace_settings.name=='sRGB',(mat.name,n.image.name,n.image.colorspace_settings.name)
   rgb=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
  return n.image,(a[:,3:4].copy() if lk.from_socket.name=='Alpha' else rgb),[n.image.name,lk.from_socket.name]
 if t in ('SEPARATE_COLOR','SEPRGB'):
  im,a,r=eval_link(n.inputs[0].links[0],mat,linear);ch={'R':0,'Red':0,'G':1,'Green':1,'B':2,'Blue':2}[lk.from_socket.name];return im,a[:,ch:ch+1],r+[('channel',ch)]
 if t=='MATH':
  ins=n.inputs[:2];a0=[i for i in range(2) if ins[i].is_linked];assert len(a0)==1,(mat.name,t,n.operation,a0);i=a0[0];im,a,r=eval_link(ins[i].links[0],mat,linear);v=const(ins[1-i])
  if n.operation=='MULTIPLY':a=a*v
  elif n.operation=='GREATER_THAN':a=(a>v if i==0 else v>a).astype(np.float32)
  elif n.operation=='LESS_THAN':a=(a<v if i==0 else v<a).astype(np.float32)
  elif n.operation=='ADD':a=a+v
  elif n.operation=='SUBTRACT':a=a-v if i==0 else v-a
  elif n.operation=='COMPARE':a=(np.abs(a-v)<=float(n.inputs[2].default_value)).astype(np.float32)
  elif n.operation=='MINIMUM':a=np.minimum(a,v)
  elif n.operation=='MAXIMUM':a=np.maximum(a,v)
  else:raise RuntimeError((mat.name,n.operation,'unhandled actual math'))
  return im,a,r+[(n.operation,i,v)]
 if t=='MIX_RGB':
  assert n.blend_type=='MULTIPLY' and not n.inputs[0].is_linked and not n.inputs[2].is_linked
  im,a,r=eval_link(n.inputs[1].links[0],mat,linear);f=const(n.inputs[0]);v=np.array(const(n.inputs[2])[:3],np.float32);return im,a*((1-f)+f*v),r+[('mixrgb_multiply',f,v.tolist())]
 if t=='MIX':
  assert n.blend_type=='MULTIPLY' and n.data_type=='RGBA'
  aa=next(i for i in n.inputs if i.enabled and i.name=='A');bb=next(i for i in n.inputs if i.enabled and i.name=='B');ff=next(i for i in n.inputs if i.enabled and i.name=='Factor');assert aa.is_linked and not ff.is_linked
  im,a,r=eval_link(aa.links[0],mat,linear);f=const(ff)
  if bb.is_linked:
   vc=bb.links[0].from_node;assert vc.type=='VERTEX_COLOR',(mat.name,vc.type)
   vals=[]
   for rr,o in prod:
    if mat not in list(o.data.materials):continue
    attr=o.data.color_attributes.get(vc.layer_name) or o.data.color_attributes.active_color;assert attr is not None,(o.name,vc.layer_name)
    vals.extend(tuple(d.color)[:3] for d in attr.data)
   arr=np.array(vals);assert len(arr) and np.max(np.ptp(arr,axis=0))<1e-5,('nonuniform actual vertex color',mat.name,np.min(arr,axis=0),np.max(arr,axis=0))
   v=arr[0];r+=[('uniform_vertex_color',vc.layer_name,v.tolist(),len(arr))]
  else:v=np.array(const(bb)[:3],np.float32)
  return im,a*((1-f)+f*v),r+[('mix_multiply',f,v.tolist())]
 if t=='HUE_SAT':
  assert all(not n.inputs[x].is_linked for x in ('Hue','Saturation','Value','Fac'));h,sa,v,f=[const(n.inputs[x]) for x in ('Hue','Saturation','Value','Fac')];assert abs(h-.5)<1e-6
  im,a,r=eval_link(n.inputs['Color'].links[0],mat,linear);mx=np.max(a,axis=1,keepdims=True);out=(a*sa+mx*(1-sa))*v;return im,(1-f)*a+f*out,r+[('hsv_saturation_value',sa,v,f)]
 raise RuntimeError((mat.name,t,'unsupported actual source graph'))
def srgb_encode(a):return np.where(a<=.0031308,12.92*a,1.055*np.maximum(a,0)**(1/2.4)-.055)
def srgb_decode(a):return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
math_receipt=[];binding_channels={};binding_constants={}
for mat in sorted(prod_mats,key=lambda m:m.name):
 if not mat.use_nodes:continue
 nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF')
 if bs is None:continue
 for sock in ('Base Color','Roughness','Metallic','Alpha'):
  inp=bs.inputs[sock]
  if not inp.is_linked:continue
  lk=inp.links[0]
  if lk.from_node.type=='TEX_IMAGE' and sock!='Alpha':continue
  im,a,recipe=eval_link(lk,mat,sock=='Base Color');pp,raw,h=payload(im);a=np.clip(a,0,1)
  if sock=='Alpha':
   # JPEG sources are opaque; actual decoded alpha and mask graph must evaluate a proven uniform scalar.
   assert float(np.ptp(a))<1e-6,(mat.name,'nonuniform alpha needs actual separate mask',float(np.ptp(a)))
   scalar=float(a.flat[0]);nt.links.remove(lk);inp.default_value=scalar;math_receipt.append({'material':mat.name,'channel':sock,'recipe':recipe,'source_sha256':h,'uniform':scalar,'binding':'constant proof, no albedo steal'});continue
  if sock in ('Roughness','Metallic') and float(np.ptp(a))<1e-6:
   scalar=float(a.flat[0]);nt.links.remove(lk);inp.default_value=scalar;math_receipt.append({'material':mat.name,'channel':sock,'recipe':recipe,'source_sha256':h,'uniform':scalar,'binding':'exact scalar proof, no redundant uniform texture'});continue
  # Blender byte-image pixel samples are encoded sRGB. Perform actual shader operations in scene linear.
  buf=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(buf);orig=buf.reshape(-1,4)
  if sock=='Base Color':
   expected=srgb_encode(a);original_linear=srgb_decode(orig[:,:3]);identity=np.max(np.abs(a-original_linear))<1e-6
   if mat.name=='WetAsphalt':
    w,h0=im.size;ix=(h0-1-100)*w+100;assert np.max(np.abs(orig[ix,:3]-np.array([79,77,69])/255))<=2/255
    assert np.max(np.abs(np.rint(expected[ix,:3]*255)-np.array([37,39,32])))<=2,('known actual linear tint',expected[ix,:3])
   if identity:di=im;nm=pp.name
   else:
    key=('linear_srgb_color',tuple(im.size),hashlib.sha256(np.ascontiguousarray(expected).tobytes()).hexdigest());tag=hashlib.sha256(str(key).encode()).hexdigest()[:14];nm='ward_linear_base_color_'+tag+'.png'
    if key in made:di=made[key];nm=Path(di.filepath).name
    else:
     w,hh=im.size;rgba=np.ones((w*hh,4),np.float32);rgba[:,:3]=expected;rgba[:,3]=orig[:,3];di=bpy.data.images.new(nm,width=w,height=hh,alpha=True);di.colorspace_settings.name='sRGB';di.pixels.foreach_set(rgba.ravel());di.update();f=P/nm;assert not f.exists();di.filepath_raw=str(f);di.file_format='PNG';di.save()
     chk=bpy.data.images.load(str(f),check_existing=False);chk.colorspace_settings.name='sRGB';nb=np.empty(len(chk.pixels),np.float32);chk.pixels.foreach_get(nb);pix=nb.reshape(-1,4);de=np.abs(pix[:,:3]-expected);dl=np.abs(srgb_decode(pix[:,:3])-a)
     assert np.all(np.isfinite(de)) and np.all(np.isfinite(dl)) and float(np.max(de))<.006 and float(np.max(dl))<.013 and np.max(np.abs(pix[:,3]-orig[:,3]))<.006,(mat.name,'scene-linear full-image decoder error',float(np.max(de)),float(np.max(dl)))
     maps[nm]={'sha256':H(f),'bytes':f.stat().st_size,'dimensions':[w,hh],'kind':'scene_linear_color_math','source':str(pp),'source_sha256':h,'recipe':recipe,'decoded_encoded_p99':float(np.quantile(de,.99)),'decoded_scene_linear_p99':float(np.quantile(dl,.99)),'decoded_encoded_max':float(np.max(de)),'decoded_scene_linear_max':float(np.max(dl)),'decoded_scene_linear_rmse':float(np.sqrt(np.mean(dl*dl)))};hashnames[maps[nm]['sha256']]=nm;made[key]=di
  else:
   assert im.colorspace_settings.name=='Non-Color',(mat.name,sock,im.colorspace_settings.name)
   key=(sock,tuple(im.size),hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest());tag=hashlib.sha256(str(key).encode()).hexdigest()[:14];nm='ward_'+sock.lower().replace(' ','_')+'_'+tag+'.png'
   if key in made:di=made[key];nm=Path(di.filepath).name
   else:
    w,hh=im.size;rgba=np.ones((w*hh,4),np.float32);rgba[:,:3]=a if a.shape[1]==3 else np.repeat(a,3,axis=1)
    f=P/nm;assert f.is_file() and nm in prior_files and H(f)==prior_files[nm]['sha256'] and f.stat().st_size==prior_files[nm]['bytes'],('exact prior non-color derivative bytes changed',nm)
    di=bpy.data.images.load(str(f),check_existing=True);di.colorspace_settings.name='Non-Color';assert tuple(di.size)==(w,hh)
    nb=np.empty(len(di.pixels),np.float32);di.pixels.foreach_get(nb);de=np.abs(nb.reshape(-1,4)[:,:3]-rgba[:,:3]);assert float(np.max(de))<.006,(mat.name,sock,float(np.max(de)))
    maps[nm]={'sha256':H(f),'bytes':f.stat().st_size,'dimensions':[w,hh],'kind':'exact_noncolor_graph_math','source':str(pp),'source_sha256':h,'recipe':recipe,'decode_p99':float(np.quantile(de,.99)),'decode_max':float(np.max(de))};hashnames[maps[nm]['sha256']]=nm;made[key]=di
  q=nt.nodes.new('ShaderNodeTexImage');q.image=di;nt.links.new(q.outputs['Color'],inp);math_receipt.append({'material':mat.name,'channel':sock,'recipe':recipe,'source_sha256':h,'local_name':nm})
# Strict canonical shader recipe values are unchanged, except intentionally new scene-linear output file names.
def canonical_recipe_bytes(rows):return json.dumps(rows,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode('utf8')
oldfile=P/'SHADER_MATH.json';oldrecipe=json.loads(oldfile.read_text());newrecipe=json.loads(canonical_recipe_bytes(math_receipt));assert len(oldrecipe)==len(newrecipe)
old_sem=[];new_sem=[];name_changes=[]
for old,new in zip(oldrecipe,newrecipe):
 o=dict(old);n=dict(new);assert (o['material'],o['channel'])==(n['material'],n['channel'])
 if o['channel']=='Base Color':
  oldnm=o.pop('local_name',None);newnm=n.pop('local_name',None)
  if oldnm!=newnm:
   assert oldnm in prior_files and H(P/oldnm)==prior_files[oldnm]['sha256'] and newnm.startswith('ward_linear_base_color_')
   name_changes.append({'material':o['material'],'old_historical_encoded':oldnm,'old_sha256':H(P/oldnm),'new_linear':newnm,'new_sha256':H(P/newnm)})
 old_sem.append(o);new_sem.append(n)
oldbytes=canonical_recipe_bytes(old_sem);newbytes=canonical_recipe_bytes(new_sem)
proof={'original_raw_sha256':H(oldfile),'original_semantic_canonical_sha256':hashlib.sha256(oldbytes).hexdigest(),'new_semantic_canonical_sha256':hashlib.sha256(newbytes).hexdigest(),'rows':len(oldrecipe),'strict_graph_value_equality':oldbytes==newbytes,'intentional_new_linear_color_output_names':name_changes}
if oldbytes!=newbytes:proof['differences']=[{'i':i,'old':o,'new':n} for i,(o,n) in enumerate(zip(old_sem,new_sem)) if o!=n]
(P/'LINEAR_SHADER_COMPARISON.json').write_text(json.dumps(proof,indent=2),encoding='utf8')
assert oldbytes==newbytes,('actual graph values changed',proof)
(P/'SHADER_MATH_VERIFIED_LINEAR.json').write_text(json.dumps(math_receipt,indent=2),encoding='utf8')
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

plain_unlinked_normal=[]
plain_expected={'Dull split enamel rail','Dead glass and deep well.001','Dead glass and deep well','Sub-basement contaminated still water','glow_a.002','Salvaged smoke stained canvas','glow_a.001','Stressed shaded leaf'}
graphs=json.loads((P/'PREFLIGHT.json').read_text())['graphs']
for mat in sorted(prod_mats,key=lambda m:m.name):
 if not mat.use_nodes:continue
 bs=mat.node_tree.nodes.get('Principled BSDF')
 if bs is None:continue
 d={};c={}
 for ch in ('Base Color','Roughness','Metallic','Normal','Alpha'):
  inp=bs.inputs[ch]
  if not inp.is_linked:
   if ch!='Normal':c[ch]=const(inp)
   continue
  n=inp.links[0].from_node
  if ch=='Normal':
   assert n.type=='NORMAL_MAP'
   if not n.inputs['Color'].is_linked:
    assert mat.name in plain_expected and graphs[mat.name]['Normal']==['ShaderNodeNormalMap','Normal',None,[]],(mat.name,'unexpected missing sourced normal')
    info={'material':mat.name,'preflight_graph':graphs[mat.name]['Normal'],'node_type':n.bl_idname,'strength':float(n.inputs['Strength'].default_value),'default_color':list(n.inputs['Color'].default_value),'actual_image_links':0}
    assert abs(info['default_color'][0]-.5)<1e-6 and abs(info['default_color'][1]-.5)<1e-6 and abs(info['default_color'][2]-1)<1e-6,(mat.name,'untextured nonneutral actual normal',info)
    mat.node_tree.links.remove(inp.links[0]);plain_unlinked_normal.append(info);continue
   n=n.inputs['Color'].links[0].from_node
  assert n.type=='TEX_IMAGE' and n.image,(mat.name,ch,n.type)
  f=Path(n.image.filepath);assert f.parent==P and f.name in maps
  d[ch]=f.name
 binding_channels[mat.name]=d;binding_constants[mat.name]=c
assert {r['material'] for r in plain_unlinked_normal}==plain_expected
(P/'LINEAR_PLAIN_UNTEXTURED_NORMAL_RECEIPT.json').write_text(json.dumps(plain_unlinked_normal,indent=2),encoding='utf8')

rows={}
for i,(r,o) in enumerate(prod):
 old=o.name;ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get())
 for mo in list(o.modifiers):o.modifiers.remove(mo)
 o.data=me;me.calc_loop_triangles();n=len(me.loop_triangles);assert n==counts[old] and 0<n<17000
 o['ff_role']=r;o['ff_name']=old;o['ff_index']=i
 material_slots=[m.name if m else None for m in me.materials];used_slots=sorted({f.material_index for f in me.polygons})
 assert all(material_slots[k] is not None for k in used_slots)
 material_tri_counts={str(k):sum(t.material_index==k for t in me.loop_triangles) for k in used_slots}
 o.name=old if old.startswith(('Lantern_','Blade_','Sign_')) else 'E%05d_%s'%(i,old[:47]);rows[o.name]={'role':r,'original_name':old,'triangles':n,'material_slots':material_slots,'used_material_slots':used_slots,'material_tri_counts':material_tri_counts}
for im in bpy.data.images:
 if im.filepath and Path(bpy.path.abspath(im.filepath)).parent==P:im.filepath='//'+Path(im.filepath).name
manifest=g['manifest_draft'];manifest['status']='Exact production candidate, independent fresh reimport pending';manifest['mesh_audit']=rows;manifest['production_bound_files']=sorted(prod_files);manifest['source_texture_records']=maps;manifest['source_graph_normalized_receipt_sha256']=H(P/'LINEAR_SHADER_COMPARISON.json');manifest['plain_untextured_normal_receipt_sha256']=H(P/'LINEAR_PLAIN_UNTEXTURED_NORMAL_RECEIPT.json');manifest['actual_material_channel_bindings']=binding_channels;manifest['actual_material_channel_constants']=binding_constants;manifest['actual_material_bindings']={k:sorted(v) for k,v in binding.items()};manifest['donor_seating_preflight']=settle;manifest['source_uv_triangle_repairs']=repaired;manifest['total_triangles']=sum(counts.values());manifest['source_pin_count']=len(source_pins);manifest['source_math_receipt_sha256']=H(P/'SHADER_MATH_VERIFIED_LINEAR.json');manifest['historical_wrong_encoded_albedo_receipt_sha256']=H(P/'SHADER_MATH.json');manifest['geometry_preflight_sha256']=H(P/'ZERO_FACE_LOD_PREFLIGHT.json');manifest['source_only_nonbound_maps']='Pinned raw donor inputs, detached glTF AO helpers and historical incorrect encoded-space tint PNGs are retained as provenance, not claimed production PBR bindings.'
# Native standalone and two separately selected exact FBX meshes.
bpy.ops.wm.save_as_mainfile(filepath=str(P/'wardline_polish_native.blend'),compress=True,relative_remap=False)
for role in ('shell','interior'):
 for o in s.objects:o.select_set(False)
 oo=[o for r,o in prod if (r.startswith('s_') or r=='base_shell')==(role=='shell')];assert oo
 for o in oo:o.select_set(True)
 bpy.context.view_layer.objects.active=oo[0]
 bpy.ops.export_scene.fbx(filepath=str(P/('wardline_polish_'+role+'.fbx')),use_selection=True,object_types={'MESH'},use_custom_props=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',path_mode='RELATIVE',embed_textures=False,add_leaf_bones=False,use_mesh_modifiers=False)
manifest['native_sha256']=H(P/'wardline_polish_native.blend')
manifest['shell_fbx_sha256']=H(P/'wardline_polish_shell.fbx');manifest['interior_fbx_sha256']=H(P/'wardline_polish_interior.fbx')
(P/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
print('WARDLINE_EXACT',len(rows),manifest['total_triangles'],max(counts.values()),len(prod_files),len(binding_channels),flush=True)
