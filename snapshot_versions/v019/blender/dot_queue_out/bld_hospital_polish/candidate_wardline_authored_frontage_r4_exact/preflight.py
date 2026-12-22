import bpy, math, json, hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent;src=p.parent/'candidate_wardline_authored_frontage_r4';root=p.parents[2]
pins=json.loads((src/'SOURCE_PINS.json').read_bytes());assert all(hashlib.sha256((root/r['path']).read_bytes()).hexdigest()==r['sha256'] for r in pins)
a=src/'build_wardline_polish.py';g={'__file__':str(a)};exec(compile(a.read_text(encoding='utf-8'),str(a),'exec'),g)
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
# actual owner support ray excludes every component of its own equipment group.
support=[]
for eq in g['equipment']:
 group=eq['group'];obs=roles[group];lo=[min(bounds[o.name][0][i] for o in obs) for i in range(3)];hi=[max(bounds[o.name][1][i] for o in obs) for i in range(3)]
 x,y,z=eq['center'];ft,fo=ray((x,y,lo[2]-.005),(0,0,-1),.40)
 support.append([eq['id'],group,lo,hi,fo,None if ft is None else lo[2]-ft.z])
used={m for obs in roles.values() for o in obs for m in o.data.materials if m}
for mat in used:
 if not mat.use_nodes:continue
 bs=next((n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
 if bs is None:continue
 nodes[mat.name]={}
 for k in ('Base Color','Roughness','Metallic','Normal','Alpha'):
  def walk(sock):
   if not sock.is_linked:return ['const',list(sock.default_value) if getattr(sock.default_value,'__len__',None) else sock.default_value]
   lk=sock.links[0];n=lk.from_node
   return [n.bl_idname,lk.from_socket.name,n.image.filepath if n.type=='TEX_IMAGE' and n.image else None,[(i.name,walk(i)) for i in n.inputs if i.is_linked]]
  nodes[mat.name][k]=walk(bs.inputs[k])
out={'routes':metrics,'failures':fails,'support':support,'geo':geo,'uvbad':uvbad,'counts':counts,'groups':groups,'bounds':bounds,'graphs':nodes}
(p/'PREFLIGHT.json').write_text(json.dumps(out,indent=2),encoding='utf8');print('PREFLIGHT',len(fails),len(geo),len(uvbad),sum(counts.values()),max(counts.values()),len(support),len(nodes),flush=True)

