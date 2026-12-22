import bpy,math,hashlib,json
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent; F=P/'silt_exchange_storage_yard.fbx'; N=P/'silt_exchange_storage_yard.blend'
M=json.loads((P/'manifest.json').read_text()); assert F.is_file() and N.is_file()
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(F),global_scale=1)
S=bpy.context.scene;obs=[o for o in S.objects if o.type=='MESH'];assert obs
vv=[];ff=[];names=[];cnt={};geo=[];uvbad=[];nouv=[];world={}
for o in obs:
 d=o.data;d.calc_loop_triangles();cnt[o.name]=len(d.loop_triangles);uv=d.uv_layers.active
 v=[o.matrix_world@x.co for x in d.vertices];world[o.name]=v
 if uv is None:nouv.append(o.name)
 for t in d.loop_triangles:
  a,b,c=[v[i] for i in t.vertices]
  if (b-a).cross(c-a).length<=1e-10:geo.append([o.name,t.index])
  if uv:
   a,b,c=[uv.data[i].uv for i in t.loops];aa=b-a;bb=c-a
   if not all(math.isfinite(x) for x in (*a,*b,*c)) or abs(aa.x*bb.y-aa.y*bb.x)<=1e-11:uvbad.append([o.name,t.index])
 k=len(vv);vv.extend(v)
 for face in d.polygons:ff.append(tuple(k+j for j in face.vertices));names.append(o.name)
T=BVHTree.FromPolygons(vv,ff)
bounds=[[round(f(v[i] for v in vv),6) for i in range(3)] for f in (min,max)]
def hit(p,v,dist):
 a,n,i,s=T.ray_cast(Vector(p),Vector(v),dist)
 return (a,names[i],s) if a is not None else None
def subtree(pred):
 vs=[];fs=[]
 for o in obs:
  if not pred(o.name):continue
  k=len(vs);vs.extend(world[o.name]);fs.extend(tuple(k+j for j in f.vertices) for f in o.data.polygons)
 return BVHTree.FromPolygons(vs,fs) if vs and fs else None
routes=[]
for tag,points in M['walking_paths'].items():
 for direction in (1,-1):
  pts=points if direction==1 else list(reversed(points))
  for offset in (-1.25,0,1.25):
   failure=[];steps=0;sweep=0
   for a,b in zip(pts,pts[1:]):
    a,b=Vector(a),Vector(b);v=b-a;right=Vector((-v.y,v.x,0)).normalized()*offset;prev=None;N=max(2,math.ceil(v.length/.20))
    for i in range(N+1):
     p=a.lerp(b,i/N)+right;x,y=p.x,p.y;steps+=1
     r=hit((x,y,.20),(0,0,-1),.45)
     if not r:failure.append(['missing support',x,y]);prev=None;continue
     z=r[0].z
     if not -.11<=z<=.13:failure.append(['uneven support',x,y,z,r[1]])
     h=hit((x,y,z+.025),(0,0,1),2.075)
     if h:failure.append(['head',x,y,z,h[1]])
     if prev:
      for dz in (.18,1.0,2.03):
       start=prev+Vector((0,0,dz));end=Vector((x,y,z+dz));dv=end-start;sweep+=1
       if dv.length>1e-8:
        q=hit(start,dv.normalized(),dv.length)
        if q:failure.append(['sweep',x,y,dz,q[1]])
     prev=Vector((x,y,z))
   routes.append({'name':tag,'direction':direction,'offset':offset,'floor_and_head_samples':steps,'sweep_samples':sweep,'failures':failure})
# Donor support against independent authored supports, never against donor itself.
ground=subtree(lambda n:n.startswith(('GradeBasinSegment','GradeFoundation','RecoveredHardstanding','HoistGroundFooting')))
shoes=subtree(lambda n:n.startswith('StackBearingShoe'))
anchor=subtree(lambda n:n.startswith(('PerimeterCastPanel','Coping','Container_','RearCastBulkhead','CastRib')))
support=[]
for d in M['donor_placements']:
 tag=d['placement_name'];loc=Vector(d['translation']);rz=d['rotation_z_rad'];q=Matrix.Rotation(rz,3,'Z');scale=d['scale'];bb=d['source_extent']
 cand=[]
 for n,vs in world.items():
  if not n.startswith(tag+'__'):continue
  for v in vs:
   local=q.transposed()@(v-loc)/scale
   if all(bb[0][i]-.16<=local[i]<=bb[1][i]+.16 for i in range(3)):cand.append(v)
 if not cand:
  support.append({'tag':tag,'donor':d['donor'],'ok':False,'failure':'missing actual named donor vertices'});continue
 zmin=min(v.z for v in cand);zmax=max(v.z for v in cand)
 if d['donor']=='ivy':
  # Real upper anchor nearest structural wall/assembly. Find nearest surface for each sampled high vertex.
  hi=[v for v in cand if v.z>zmax-.35];nearest=[]
  for v in hi[::max(1,len(hi)//80)]:
   h=anchor.find_nearest(v,1.0)
   if h and h[0] is not None:nearest.append(h[3])
  ok=bool(nearest and min(nearest)<.24)
  support.append({'tag':tag,'donor':d['donor'],'upper_anchor_distance':min(nearest) if nearest else None,'ok':ok});continue
 tr=shoes if '_upper' in tag else ground
 low=[v for v in cand if v.z<zmin+.095]
 gaps=[]
 for v in low[::max(1,len(low)//100)]:
  a=tr.ray_cast((v.x,v.y,v.z+.22),(0,0,-1),.46)[0] if tr else None
  if a is not None:gaps.append(v.z-a.z)
 # At least two actual low vertex rays contact the independent host within .10m.
 contacts=[x for x in gaps if -.10<=x<=.10]
 support.append({'tag':tag,'donor':d['donor'],'translation':list(loc),'actual_min_z':zmin,'sample_count':len(gaps),'contacts':len(contacts),'min_gap':min(gaps) if gaps else None,'max_gap':max(gaps) if gaps else None,'ok':len(contacts)>=2})
# All four exact declared load shoes each stack receive actual upper donor and lower top contact.
stack=[]
for d in M['donor_placements']:
 tag=d['placement_name']
 if d['donor']!='container' or '_upper' not in tag:continue
 q=Matrix.Rotation(d['rotation_z_rad'],3,'Z');p=Vector(d['translation']);base=tag.replace('_upper','_base');baseT=subtree(lambda n:n.startswith(base+'__'));upperT=subtree(lambda n:n.startswith(tag+'__'))
 for sx in (-1,1):
  for sy in (-1,1):
   loc=p+q@Vector((sx*1.23,sy*2.98,0))
   low=baseT.ray_cast((loc.x,loc.y,2.70),(0,0,-1),.22)[0] if baseT else None
   shoe=shoes.ray_cast((loc.x,loc.y,2.85),(0,0,-1),.20)[0] if shoes else None
   up=upperT.ray_cast((loc.x,loc.y,2.70),(0,0,1),.22)[0] if upperT else None
   stack.append({'tag':tag,'xy':[loc.x,loc.y],'base_z':low.z if low else None,'shoe_z':shoe.z if shoe else None,'upper_z':up.z if up else None,'ok':bool(low and shoe and up and abs(low.z-2.635)<.10 and abs(shoe.z-up.z)<.08)})
lights=[]
housing=subtree(lambda n:n.startswith(('Housing_Lantern','LampAnchor','ServiceLampOutrigger','PortalHead','RepairLongSupport','ShedCorrugatedRoof')))
for g in M['lights']:
 o=next((o for o in obs if o.name.startswith(g['mesh'])),None)
 center=None;mats=[]
 if o:
  pts=world[o.name];center=[(min(p[i] for p in pts)+max(p[i] for p in pts))*.5 for i in range(3)];mats=[s.material.name for s in o.material_slots if s.material]
 h=housing.find_nearest(Vector(g['xyz']),.3) if housing else None
 lights.append({'mesh':g['mesh'],'actual_center':center,'host_gap':h[3] if h and h[0] is not None else None,'materials':mats,'ok':bool(o and (Vector(center)-Vector(g['xyz'])).length<.03 and any('glow_a' in m for m in mats) and h and h[0] is not None and h[3]<.15)})
mapdict={r['file']:r for r in M['local_2k_sidecars']};bindings={};badmaps=[]
matset={ss.material for o in obs for ss in o.material_slots if ss.material}
for ma in sorted(matset,key=lambda m:m.name):
 if not ma.node_tree:continue
 rows=[]
 for n in ma.node_tree.nodes:
  if n.type!='TEX_IMAGE' or not n.image or not any(t.is_linked for t in n.outputs):continue
  im=n.image;fn=Path(im.filepath).name;p=P/fn
  ok=fn in mapdict and p.is_file() and tuple(im.size)==(2048,2048) and hashlib.sha256(p.read_bytes()).hexdigest()==mapdict[fn]['sha256']
  targets=[l.to_socket.name for l in ma.node_tree.links if l.from_node==n]
  if not ok:badmaps.append([ma.name,fn])
  rows.append({'file':fn,'targets':targets,'size':list(im.size),'colorspace':im.colorspace_settings.name,'ok':ok})
 if rows:bindings[ma.name]=rows
got={r['file'] for vv in bindings.values() for r in vv}
expected={r['file'] for vv in M['native_bindings'].values() for r in vv if not any(k in r['file'].lower() for k in ('metallic','metalness','opacity','alpha'))}
missing=sorted(expected-got)
brick=[m.name for m in matset if 'brick' in m.name.lower()]
result={'fbx_sha256':hashlib.sha256(F.read_bytes()).hexdigest(),'native_sha256':hashlib.sha256((P/'silt_exchange_storage_yard.blend').read_bytes()).hexdigest(),'mesh_count':len(obs),'total_triangles':sum(cnt.values()),'max_chunk':max(cnt.values()),'bounds':bounds,'geom_degenerate_count':len(geo),'uv_degenerate_count':len(uvbad),'uv_missing_count':len(nouv),'geo_samples':geo[:35],'uv_samples':uvbad[:35],'uv_missing':nouv,'routes':routes,'donor_support':support,'stack_shoe_contacts':stack,'lights':lights,'actual_bound_map_count':len(got),'image_bindings':bindings,'missing_required_native_maps':missing,'bad_maps':badmaps,'brick_materials':brick,'nonmesh_lights':sum(o.type=='LIGHT' for o in S.objects)}
ok=(result['max_chunk']<=17000 and not geo and not uvbad and not nouv and not any(r['failures'] for r in routes) and all(r['ok'] for r in support+stack+lights) and not badmaps and not missing and not brick and not result['nonmesh_lights'] and all(bounds[0][i]>=-24.001 and bounds[1][i]<=24.001 for i in (0,1)))
result['pass']=ok
out=P/'QA_INDEPENDENT.json';assert not out.exists();out.write_text(json.dumps(result,indent=2))
print('FRESH_STORAGE_QA',json.dumps({k:v for k,v in result.items() if k not in ('routes','donor_support','stack_shoe_contacts','image_bindings')}),flush=True)
print('ROUTES',[(r['name'],r['direction'],r['offset'],r['floor_and_head_samples'],r['sweep_samples'],len(r['failures'])) for r in routes],flush=True)
print('DONOR_SUPPORT',sum(r['ok'] for r in support),len(support),[r for r in support if not r['ok']],flush=True)
print('STACK_SUPPORT',sum(r['ok'] for r in stack),len(stack),[r for r in stack if not r['ok']],flush=True)
