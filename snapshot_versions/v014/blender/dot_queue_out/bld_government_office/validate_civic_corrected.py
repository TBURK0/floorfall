import bpy,math,json,hashlib
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;M=json.loads((P/'manifest_corrected.json').read_text())
F=[P/'civic_registry_corrected_shell.fbx',P/'civic_registry_corrected_interior.fbx'];N=P/'civic_registry_corrected.blend'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
bpy.ops.wm.read_factory_settings(use_empty=True)
for f in F:bpy.ops.import_scene.fbx(filepath=str(f),global_scale=1)
sc=bpy.context.scene;obs=[o for o in sc.objects if o.type=='MESH'];assert obs
vs=[];faces=[];names=[];counts={};world={};badgeo=[];baduv=[];no_uv=[]
for o in obs:
 d=o.data;d.calc_loop_triangles();counts[o.name]=len(d.loop_triangles);u=d.uv_layers.active
 v=[o.matrix_world@q.co for q in d.vertices];world[o.name]=v
 if u is None:no_uv.append(o.name)
 for t in d.loop_triangles:
  a,b,c=[v[i] for i in t.vertices]
  if (b-a).cross(c-a).length<=1e-10:badgeo.append([o.name,t.index])
  if u:
   a,b,c=[u.data[i].uv for i in t.loops];a1=b-a;b1=c-a
   if not all(math.isfinite(x) for x in (*a,*b,*c)) or abs(a1.x*b1.y-a1.y*b1.x)<=1e-11:baduv.append([o.name,t.index])
 k=len(vs);vs.extend(v)
 for f in d.polygons:faces.append(tuple(k+i for i in f.vertices));names.append(o.name)
T=BVHTree.FromPolygons(vs,faces)
bounds=[[round(fn(v[i] for v in vs),6) for i in range(3)] for fn in (min,max)]
def hit(p,v,D):
 a,n,i,s=T.ray_cast(Vector(p),Vector(v),D)
 return (a,names[i],s) if a is not None else None
def subtree(pred):
 vv=[];ff=[]
 for o in obs:
  if not pred(o.name):continue
  k=len(vv);vv.extend(world[o.name]);ff.extend(tuple(k+j for j in f.vertices) for f in o.data.polygons)
 return BVHTree.FromPolygons(vv,ff) if vv and ff else None
# For every floor/branch, actual continuous independently reimported sweep out and back. Include explicit links from each occupied room to connected stair return.
paths=dict(M['walking_paths'])
for z in M['floors_m']:
 for y in (-7.0,6.10):
  edge=-3.90 if y<0 else 5.45
  paths[f'connector_{z}_{y}']=[[5.58,edge,z],[5.58,y,z]]
routes=[]
for name,points in paths.items():
 stair=name.startswith('flight_')
 for direction in (1,-1):
  pts=points if direction==1 else list(reversed(points))
  for offset in (-.43,0,.43):
   fails=[];sample=0;sweeps=0;minhead=99
   for a,b in zip(pts,pts[1:]):
    a,b=Vector(a),Vector(b);d=b-a;horiz=Vector((d.x,d.y,0))
    if horiz.length<1e-8:continue
    right=Vector((-d.y,d.x,0)).normalized()*offset;steps=max(1,math.ceil(horiz.length/.20));prev=None
    for i in range(steps+1):
     p=a.lerp(b,i/steps)+right
     r=hit((p.x,p.y,p.z+.21),(0,0,-1),.47);sample+=1
     if not r:fails.append(['missing floor',list(p)]);prev=None;continue
     z=r[0].z;tol=.18 if stair else .055
     if abs(z-p.z)>tol:fails.append(['floor elevation',list(p),z,r[1]])
     h=hit((p.x,p.y,z+.027),(0,0,1),10)
     space=h[2]+.027 if h else 10;minhead=min(minhead,space)
     if h and space<2.10:fails.append(['headroom',list(p),space,h[1]])
     if prev:
      for dz in (.17,1.0,2.035):
       aa=prev+Vector((0,0,dz));bb=Vector((p.x,p.y,z+dz));dv=bb-aa;sweeps+=1
       if dv.length>1e-9:
        q=hit(aa,dv.normalized(),dv.length)
        if q:fails.append(['sweep',list(p),dz,q[1]])
     prev=Vector((p.x,p.y,z))
   routes.append({'name':name,'direction':direction,'offset':offset,'floor_head_samples':sample,'sweep_samples':sweeps,'minimum_headroom_m':minhead,'failure':fails})
treads=[]
for x,y,z in M['tread_samples']:
 for xx in (x-.48,x,x+.48):
  r=hit((xx,y,z+.08),(0,0,-1),.18);h=hit((xx,y,z+.025),(0,0,1),2.075)
  treads.append({'xyz':[xx,y,z],'support':r[1] if r else None,'z_hit':r[0].z if r else None,'head':h[1] if h else None,'ok':bool(r and abs(r[0].z-z)<.018 and not h)})
doors=[]
for d in M['doors']:
 x,y,z=d['xyz'];w=d['width'];h=d['height'];out=[]
 front=d['name']=='PublicEntrance';norm=Vector((0,1,0) if front else (1,0,0));right=Vector((1,0,0) if front else (0,1,0))
 for dx in (-w*.34,0,w*.34):
  for zz in (.13,1.07,2.10):
   p=Vector((x,y,z+zz))+right*dx-norm*.56;r=hit(p,norm,1.12);out.append({'blocked':r[1] if r else None,'dx':dx,'z':zz})
 doors.append({'name':d['name'],'xyz':[x,y,z],'height':h,'width':w,'hits':out,'ok':h>=2.10 and w>=1.15 and all(not r['blocked'] for r in out)})
stash=[]
for d in M['chest_slots']:
 x,y,z=d['xyz'];r=hit((x,y,z+.06),(0,0,-1),.16);stash.append({'name':d['name'],'hit':r[1] if r else None,'ok':bool(r and abs(r[0].z-z)<.025 and r[1].startswith('CacheSupport'))})
# Actual support, no self-support rays: structural slab BVH and separate physical furniture feet.
ground=subtree(lambda n:n.startswith(('ArchiveFoundationSlab','SouthTransferSlab','NorthTransferSlab','WestTransfer','EastTransfer','RegistrySidewalk')))
supports=[]
trees={k:subtree(lambda n,k=k:n.startswith(k)) for k in set(r['kind'] for r in M['support_sites'])}
for d in M['support_sites']:
 x,y,z=d['xyz'];tr=trees[d['kind']];g=ground.ray_cast((x,y,z+.075),(0,0,-1),.16)[0] if ground else None
 q=tr.ray_cast((x,y,z+.08),(0,0,-1),.16)[0] if tr else None
 gap=q.z-g.z if q is not None and g is not None else None
 supports.append({'kind':d['kind'],'xyz':[x,y,z],'ground_z':g.z if g else None,'foot_z':q.z if q else None,'gap':gap,'ok':gap is not None and -.025<=gap<=d['gap_tol'] and abs(g.z-z)<.035})
shelf=subtree(lambda n:n.startswith('ArchiveBankShelf'))
folder=subtree(lambda n:n.startswith('ArchiveBoundFolder'))
seats=[]
for d in M['file_folder_seats']:
 x,y,z=d['xyz'];a=shelf.ray_cast((x,y,z+.05),(0,0,-1),.14)[0] if shelf else None;b=folder.ray_cast((x,y,z-.04),(0,0,1),.14)[0] if folder else None
 seats.append({'xyz':[x,y,z],'shelf_z':a.z if a else None,'folder_z':b.z if b else None,'ok':bool(a and b and -.006<=b.z-a.z<=.018)})
# Exact original donor anchors checked from transformed fresh geometry and independent floor host probes.
donors=[]
for d in M['donor_mesh_placements']:
 if d['role']=='review':continue
 pts=[p for n,ps in world.items() if n.startswith(d['tag']) for p in ps]
 if not pts:donors.append({'tag':d['tag'],'ok':False,'error':'not imported'});continue
 rot=Matrix.Rotation(d['rotation_z'],3,'Z');loc=Vector(d['at'])
 local=[rot.transposed()@(v-loc) for v in pts];bb=[[min(v[i] for v in local) for i in range(3)],[max(v[i] for v in local) for i in range(3)]]
 err=max(abs(bb[i][j]-d['local_bounds'][i][j]) for i in range(2) for j in range(3));zmin=min(v.z for v in pts);low=[p for p in pts if p.z<zmin+.065];gaps=[]
 for v in low[::max(1,len(low)//70)]:
  a=ground.ray_cast((v.x,v.y,v.z+.10),(0,0,-1),.22)[0] if ground else None
  if a is not None:gaps.append(v.z-a.z)
 donors.append({'tag':d['tag'],'role':d['role'],'actual_min_z':zmin,'bbox_error':err,'contact_count':sum(-.055<=z<=.070 for z in gaps),'ok':err<.12 and sum(-.055<=z<=.070 for z in gaps)>=2})
lights=[]
host=subtree(lambda n:n.startswith(('ArchiveFoundationSlab','SouthTransferSlab','NorthTransferSlab','WestTransfer','EastTransfer','StructuralRoof','CivicThresholdCanopy')))
mounts=subtree(lambda n:n.startswith('LampMount'))
for d in M['lights']:
 nm=d['mesh'];p=Vector(d['xyz']);o=next((o for o in obs if o.name.startswith(nm)),None)
 center=None;mats=[]
 if o:
  pts=world[o.name];center=Vector([(min(v[i] for v in pts)+max(v[i] for v in pts))*.5 for i in range(3)]);mats=[ss.material.name for ss in o.material_slots if ss.material]
 house=subtree(lambda n:n.startswith('Housing_'+nm));a=house.find_nearest(p,.30) if house else None
 m=mounts.find_nearest(p+Vector((-.18,0,.15)),.25) if mounts else None
 h=host.ray_cast((p.x-.18,p.y,p.z+.14),(0,0,1),.40)[0] if host else None
 top=mounts.ray_cast((p.x-.18,p.y,p.z+.32),(0,0,-1),.23)[0] if mounts else None
 gap=h.z-top.z if h is not None and top is not None else None
 lights.append({'mesh':nm,'center':list(center) if center is not None else None,'housing_gap':a[3] if a and a[0] is not None else None,'host_gap':gap,'materials':mats,'ok':bool(o and (center-p).length<.025 and any('glow_a' in n for n in mats) and a and a[0] is not None and a[3]<.15 and m and m[0] is not None and m[3]<.10 and gap is not None and -.02<=gap<=.045)})
# Exact bound map actual imported image decode and file hash, required union and actual path.
mapset={q['file']:q for q in M['maps']};bindings={};badmap=[]
matset={ss.material for o in obs for ss in o.material_slots if ss.material}
for ma in sorted(matset,key=lambda m:m.name):
 if not ma.node_tree:continue
 rr=[]
 for n in ma.node_tree.nodes:
  if n.type!='TEX_IMAGE' or not n.image or not any(o.is_linked for o in n.outputs):continue
  im=n.image;name=Path(im.filepath).name;p=P/name;ok=name in mapset and p.is_file() and tuple(im.size)==(2048,2048) and sha(p)==mapset[name]['sha256']
  resolved=Path(bpy.path.abspath(im.filepath))
  if resolved.is_absolute() and resolved.exists():ok=ok and sha(resolved)==mapset[name]['sha256'] if name in mapset else False
  if not ok:badmap.append([ma.name,name,im.filepath])
  rr.append({'file':name,'size':list(im.size),'targets':[l.to_socket.name for l in ma.node_tree.links if l.from_node==n],'ok':ok})
 if rr:bindings[ma.name]=rr
actual={r['file'] for rr in bindings.values() for r in rr};missing=sorted(set(mapset)-actual)
brick=[ma.name for ma in matset if 'brick' in ma.name.lower()]
result={'shell_sha256':sha(F[0]),'interior_sha256':sha(F[1]),'native_sha256':sha(N),'review_native_sha256':sha(P/'civic_registry_corrected_review_only.blend'),'mesh_count':len(obs),'total_triangles':sum(counts.values()),'max_chunk':max(counts.values()),'bounds':bounds,'geo_zero_count':len(badgeo),'uv_zero_count':len(baduv),'no_uv':no_uv,'geo_examples':badgeo[:50],'uv_examples':baduv[:50],'routes':routes,'treads':treads,'doors':doors,'stash':stash,'furniture_supports':supports,'file_seats':seats,'donor_support':donors,'lights':lights,'image_bindings':bindings,'actual_bound_map_count':len(actual),'missing_bound_maps':missing,'bad_maps':badmap,'brick_materials':brick,'nonmesh_lights':sum(o.type=='LIGHT' for o in sc.objects)}
ok=(result['max_chunk']<=17000 and not badgeo and not baduv and not no_uv and all(not r['failure'] for r in routes) and all(q['ok'] for q in treads+doors+stash+supports+seats+donors+lights) and not missing and not badmap and not brick and not result['nonmesh_lights'] and all(bounds[0][i]>=-24.001 and bounds[1][i]<=24.001 for i in (0,1)))
result['pass']=ok
out=P/'QA_CORRECTED.json';assert not out.exists();out.write_text(json.dumps(result,indent=2))
print('FRESH_CIVIC_QA',json.dumps({k:v for k,v in result.items() if k not in ('routes','treads','doors','stash','furniture_supports','file_seats','donor_support','image_bindings','lights')}),flush=True)
print('ROUTES',len(routes),sum(r['floor_head_samples'] for r in routes),sum(r['sweep_samples'] for r in routes),[(r['name'],r['direction'],r['offset'],len(r['failure']),r['failure'][:2]) for r in routes if r['failure']],flush=True)
for name,arr in [('treads',treads),('doors',doors),('stash',stash),('supports',supports),('seats',seats),('donors',donors),('lights',lights)]:print(name,sum(x['ok'] for x in arr),len(arr),[x for x in arr if not x['ok']][:18],flush=True)
