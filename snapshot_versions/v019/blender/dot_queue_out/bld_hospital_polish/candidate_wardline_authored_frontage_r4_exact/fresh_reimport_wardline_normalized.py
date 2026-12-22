import bpy,json,hashlib,math,sys,numpy as np
from collections import Counter
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;man=json.loads((P/'manifest.json').read_text());assert not (P/'REIMPORT_QA_NORMALIZED.json').exists()
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
failures=[];files={}
for role in ('shell','interior'):
 f=P/('wardline_polish_'+role+'.fbx');files[role]=H(f);assert files[role]==man[role+'_fbx_sha256'];old=set(s.objects);bpy.ops.import_scene.fbx(filepath=str(f),use_manual_orientation=False,global_scale=1)
 for o in s.objects:
  if o not in old and o.type=='MESH':o['qa_part']=role
obs=[o for o in s.objects if o.type=='MESH'];audit=man['mesh_audit'];bpy.context.view_layer.update()
geo={};bounds={};groups={};counts={};V=[];F=[];names=[]
for o in obs:
 me=o.data;me.calc_loop_triangles();u=me.uv_layers.active;v=[o.matrix_world@a.co for a in me.vertices];f=[tuple(t.vertices) for t in me.loop_triangles]
 n=len(f);counts[o.name]=n;rec=audit.get(o.name)
 if rec is None or rec['triangles']!=n or not 0<n<17000:failures.append(['mesh_count',o.name,n,rec]);continue
 r=rec['role'];groups.setdefault(r,[]).append(o);mn=[min(w[i] for w in v) for i in range(3)];mx=[max(w[i] for w in v) for i in range(3)];bounds[o.name]=[mn,mx]
 if mn[0]<-36.001 or mx[0]>36.001 or mn[1]<-24.001 or mx[1]>24.001:failures.append(['plot',o.name,mn,mx])
 ng=nu=0
 for t in me.loop_triangles:
  a,b,c=[v[i] for i in t.vertices]
  if (b-a).cross(c-a).length<1e-10:ng+=1
  if u:
   a,b,c=[u.data[i].uv for i in t.loops]
   if abs((b-a).cross(c-a))<1e-12 or not all(math.isfinite(q) for a in (a,b,c) for q in a):nu+=1
  else:nu+=1
 if ng or nu:failures.append(['degenerate',o.name,ng,nu])
 geo[o]=(v,f)
 if 'water' in r.lower() or 'water' in rec['original_name'].lower():continue
 j=len(V);V.extend(v);F.extend(tuple(j+i for i in t) for t in f);names.extend([o.name]*n)
if set(counts)!=set(audit) or sum(counts.values())!=man['total_triangles'] or sum(counts.values())>500000:failures.append(['aggregate',len(counts),sum(counts.values())])
# Exact imported material channel links, verify independently decoded source bytes and names.
expected=man['actual_material_channel_bindings'];constants=man['actual_material_channel_constants'];maps=man['source_texture_records'];actual=[];bound=set();checked=set();actual_graphs={}
def get_channels(mat):
 if mat in actual_graphs:return actual_graphs[mat]
 bs=next((k for k in mat.node_tree.nodes if k.type=='BSDF_PRINCIPLED'),None)
 if bs is None:failures.append(['no principled',mat.name]);return None
 dd={};opaque_alpha=[]
 for ch in ('Base Color','Roughness','Metallic','Normal','Alpha'):
  inp=bs.inputs[ch]
  if not inp.is_linked:continue
  lk=inp.links[0];node=lk.from_node
  if ch=='Normal':
   if node.type!='NORMAL_MAP':failures.append(['wrong normal graph',mat.name,node.type]);continue
   if not node.inputs['Color'].is_linked:
    co=list(node.inputs['Color'].default_value)
    if abs(co[0]-.5)<1e-6 and abs(co[1]-.5)<1e-6 and abs(co[2]-1)<1e-6:continue
    failures.append(['nonneutral untextured normal',mat.name,co]);continue
   node=node.inputs['Color'].links[0].from_node
  if node.type!='TEX_IMAGE' or not node.image:failures.append(['wrong channel node',mat.name,ch,node.type]);continue
  im=node.image;f=Path(bpy.path.abspath(im.filepath)).resolve();dd[ch]=f.name;bound.add(f.name)
  if f.parent!=P.resolve() or f.name not in maps or not f.is_file() or H(f)!=maps[f.name]['sha256'] or list(im.size)!=maps[f.name]['dimensions']:failures.append(['map file',mat.name,ch,str(f),list(im.size)])
  if ch=='Alpha':
   px=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(px)
   if lk.from_socket.name=='Alpha' and np.max(np.abs(px.reshape(-1,4)[:,3]-1))<1e-6:opaque_alpha.append(f.name)
 actual_graphs[mat]=(dd,opaque_alpha);return actual_graphs[mat]
def match_material(mat,candidates):
 result=get_channels(mat)
 if result is None:return None
 dd,opaque_alpha=result
 matches=[]
 for n in candidates:
  if n not in expected:continue
  want=expected[n];actual_dd=dict(dd)
  # Some importers create an implicit Alpha link from opaque albedo. Accept only mathematically verified uniform alpha=1 and same expected albedo, never replacing Base Color.
  if 'Alpha' in actual_dd and 'Alpha' not in want and actual_dd['Alpha']==want.get('Base Color') and actual_dd['Alpha'] in opaque_alpha and abs(constants[n].get('Alpha',1)-1)<1e-6:del actual_dd['Alpha']
  if actual_dd==want:matches.append(n)
 # Use exact source material name when possible; then suffix names with exact channel signature.
 exact=[n for n in matches if mat.name==n]
 if len(exact)==1:return exact[0]
 suffix=[n for n in matches if mat.name.startswith(n+'.') and mat.name[len(n)+1:].isdigit()]
 if len(suffix)==1:return suffix[0]
 if len(matches)==1:return matches[0]
 failures.append(['source material channel correspondence',mat.name,list(candidates),dd,matches]);return None
mesh_material_checks=[]
for o in obs:
 rec=audit.get(o.name)
 if not rec:continue
 source_slots=rec['material_slots'];source_used=rec['used_material_slots'];source_counts=Counter()
 for k in source_used:source_counts[source_slots[k]]+=rec['material_tri_counts'][str(k)]
 actual_counts=Counter();me=o.data;me.calc_loop_triangles();slot_tri=Counter(t.material_index for t in me.loop_triangles)
 for k,ntri in slot_tri.items():
  mat=me.materials[k]
  if mat is None:failures.append(['missing material slot',o.name,k]);continue
  source=match_material(mat,list(source_counts))
  if source is None:continue
  actual_counts[source]+=ntri;checked.add(source)
  dd,opaque=get_channels(mat);actual.append([o.name,k,mat.name,source,dd,ntri,opaque])
 if actual_counts!=source_counts:failures.append(['per-mesh source material triangle-count mismatch',o.name,dict(source_counts),dict(actual_counts)])
 mesh_material_checks.append([o.name,dict(source_counts),dict(actual_counts)])
assert len(mesh_material_checks)==len(obs)
expected_used={audit[o.name]['material_slots'][k] for o in obs if o.name in audit for k in audit[o.name]['used_material_slots']}
if checked!=expected_used:failures.append(['used material coverage',sorted(expected_used-checked),sorted(checked-expected_used)])
# A separate scalar receipt reports exact native mathematical constants; FBX's standard scalar roughness encoding is approximate.
for f,meta in maps.items():
 q=P/f
 if not q.is_file() or H(q)!=meta['sha256'] or q.stat().st_size!=meta['bytes']:failures.append(['map bytes',f])
# Route checks at actual 0.13 m, five lateral lanes and 3 swept body heights each direction.
T=BVHTree.FromPolygons(V,F,all_triangles=True)
def ray(p,d,l):
 q,n,i,t=T.ray_cast(Vector(p),Vector(d),l);return q,n,names[i] if i is not None else None
m=man['base_manifest'];routes={}
for name,pts0 in m['walking_paths'].items():
 for direction,pts in (('out',pts0),('back',pts0[::-1])):
  key=name+'_'+direction;low=99;num=0;sweeps=0
  for a,b in zip(pts,pts[1:]):
   a=Vector(a);b=Vector(b);f=b-a;hh=math.hypot(f.x,f.y);t=Vector((-f.y/hh,f.x/hh,0));J=math.ceil(hh/.13);prior={}
   for j in range(J+1):
    c=a.lerp(b,j/J)
    for off in (-.39,-.195,0,.195,.39):
     x,y,z=c+t*off;ft,no,fo=ray((x,y,z+.30),(0,0,-1),.61)
     if ft is None or abs(ft.z-z)>=.265:failures.append([key,'floor',[x,y,z],fo]);continue
     h,no,ho=ray((x,y,ft.z+.034),(0,0,1),4.1);clear=h.z-ft.z if h else 10;low=min(low,clear);num+=1
     if clear<2.1:failures.append([key,'head',[x,y,z],ho,clear])
     for h in (.43,1.02,1.71):
      pt=Vector((x,y,ft.z+h));kk=(off,h)
      if kk in prior:
       dv=pt-prior[kk]
       if dv.length>.003:
        q,no,o=ray(prior[kk],dv.normalized(),dv.length-.002);sweeps+=1
        if q is not None:failures.append([key,'sweep',list(pt),o])
      prior[kk]=pt
  routes[key]=[num,sweeps,low]
for t in m['tread_samples']:
 x,y,z=t['p']
 for off in (-.32,0,.32):
  ft,no,o=ray((x,y+off,z+.192),(0,0,-1),.265)
  if ft is None or abs(ft.z-z)>=.018:failures.append(['tread',t,off,o,list(ft) if ft else None])
for d in m['doors']:
 x,y,z=d['xyz'];normal=Vector((0,1,0)) if d['name']=='Ambulance_Entry' or 'Ward' in d['name'] else Vector((1,0,0));lat=Vector((-normal.y,normal.x,0))
 for off in (-.39,0,.39):
  xyz=Vector((x,y,z))+lat*off
  ft,no,o=ray(xyz+Vector((0,0,.41)),(0,0,-1),.75);hit,no,ho=ray(xyz+Vector((0,0,.08)),(0,0,1),4)
  if not ft or abs(ft.z-z)>=.05 or not hit or hit.z-ft.z<2.1:failures.append(['door',d,off,o,ho])
  for h in (.43,1.02,1.71,2.05):
   for sg in (-1,1):
    q,no,ho=ray(xyz+Vector((0,0,h))-.40*sg*normal,sg*normal,.80)
    if q is not None:failures.append(['door sweep',d['name'],off,h,ho])
for c in m['chest_slots']:
 x,y,z=c['xyz'];w,l=c['clear']
 for dx in (-w*.45,0,w*.45):
  for dy in (-l*.45,0,l*.45):
   ft,no,o=ray((x+dx,y+dy,z+.3),(0,0,-1),.61)
   if not ft or abs(ft.z-z)>=.045:failures.append(['cache',c['name'],dx,dy,o])
# Real contact distribution of donor assemblies. Ignore own mesh and noncollision water.
support=[]
for rec in man['donor_support']:
 rr=rec['group'];oo=groups[rr];vv=[a for o in oo for a in geo[o][0]];lo=[min(v[i] for v in vv) for i in range(3)];hi=[max(v[i] for v in vv) for i in range(3)];z=lo[2]
 near=[]
 for o in geo:
  r=audit[o.name]['role'];a,b=bounds[o.name]
  if o in oo or 'water' in r or 'growth' in r or b[0]<lo[0]-.025 or a[0]>hi[0]+.025 or b[1]<lo[1]-.025 or a[1]>hi[1]+.025 or b[2]<z-.20 or a[2]>z+.10:continue
  near.append(o)
 V0=[];F0=[]
 for o in near:
  v,f=geo[o];off=len(V0);V0.extend(v);F0.extend(tuple(off+i for i in t) for t in f)
 tt=BVHTree.FromPolygons(V0,F0,all_triangles=True) if F0 else None;gaps=[]
 if tt:
  low=[a for a in vv if a.z<=z+.045]
  for a in low[::max(1,len(low)//180)]:
   q,n,i,d=tt.ray_cast(Vector((a.x,a.y,a.z+.065)),Vector((0,0,-1)),.265)
   if q is not None and n.z>.15 and abs(q.z-z)<.17:gaps.append(q.z-a.z)
 gap=min(gaps,key=abs) if gaps else None
 support.append([rr,rec['id'],gap,len(gaps)])
 if gap is None or abs(gap)>.12:failures.append(['actual donor contact',rr,gap])
# All original and added visible pale lamp positions.
lamps=[]
for l in man['base_lights']+man['additional_lights']:
 o=next((a for a in obs if audit[a.name]['original_name']==l['mesh']),None)
 if not o:failures.append(['missing lamp',l['mesh']]);continue
 lo,hi=bounds[o.name];c=Vector([(a+b)*.5 for a,b in zip(lo,hi)]);err=(c-Vector(l['xyz'])).length
 names0=[m.name for m in o.data.materials if m];lamps.append([l['mesh'],err,names0])
 if err>.015 or not all(n.startswith('glow_a') for n in names0):failures.append(['lamp placement/material',l['mesh'],err,names0])
out={'status':'PASS' if not failures else 'FAIL','files':files,'mesh_count':len(counts),'triangles':sum(counts.values()),'max_chunk':max(counts.values()),'routes':routes,'tread_count':len(m['tread_samples']),'door_count':len(m['doors']),'cache_count':len(m['chest_slots']),'donor_support':support,'lamps':lamps,'actual_material_link_receipts':actual,'mesh_material_checks':mesh_material_checks,'used_bound_primary_and_donor':sorted(bound),'map_records':maps,'material_coverage':sorted(checked),'failures':failures,'roof_access':'No roof route in original approved canonical; roof mechanical modules not advertised player-accessible. Actual roof plant donor supports checked.'}
(P/'REIMPORT_QA_NORMALIZED.json').write_text(json.dumps(out,indent=2),encoding='utf8');print('WARDLINE_FRESH',out['status'],len(failures),len(counts),sum(counts.values()),len(actual),len(bound),len(support),flush=True)
assert not failures,failures[:20]

