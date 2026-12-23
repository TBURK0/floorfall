"""Read-only diagnostic only. No QA PASS label, no saves, no exports, no asset/receipt output."""
import bpy as b,math,json,hashlib,itertools,collections,re,sys
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent.parent/'candidate_authored_canyon_r5_orientation_exact_source'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
pins={'apartment_polish_master.blend':'49a6c546f63e85b3b2f890852d8cc986e96861c4cc9db3054364ddb14737dcd1','apartment_polish_shell.fbx':'07fd4b4376a57e3ab08806868f8e46b843ba8c02700f84518c94d171f4ae8ef8','apartment_polish_interior.fbx':'32098c65c42c03ac888a72d26ba39e58b9465667bfe12b4f5b3a5e626059345d','QA_INDEPENDENT.json':'862d7fa72c75d763c04edf18d388b8156947e3c9a6789791beec3190194789ca','SUBSTITUTED_TRIANGLES.json':'3fcfcd85fb4657fe10c74c5ecc4ded1ee0d230aa89a83e7bbcbdcde6aa962ed5'}
assert all(sha(D/k)==v for k,v in pins.items())
raw=json.loads((D/'QA_INDEPENDENT.json').read_text());assert raw['grade']=='FAIL';normals=[x[0].split('::',1) for x in raw['channel_failures'] if len(x)==3 and x[1]=='Normal'];assert len(normals)==10
names=set(x[1] for x in normals);assert len(names)==7
def canonical(n):return re.sub(r'\.\d{3}$','',n)
def input_value(sk):
 v=getattr(sk,'default_value',None)
 try:return [float(x) for x in v]
 except (TypeError,ValueError):
  try:return float(v)
  except (TypeError,ValueError):return None
def graph(m):
 pr=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'];assert len(pr)==1
 sk=pr[0].inputs['Normal'];links=[]
 for l in sk.links:
  n=l.from_node;info={'node':n.name,'type':n.type,'output':l.from_socket.name,'space':getattr(n,'space',None),'inputs':[]}
  for x in n.inputs:
   info['inputs'].append({'name':x.name,'value':input_value(x),'links':[{'node':z.from_node.name,'type':z.from_node.type,'socket':z.from_socket.name,'image':getattr(getattr(z.from_node,'image',None),'name',None)} for z in x.links]})
  links.append(info)
 return {'material':m.name,'normal_input_unlinked':not sk.links,'normal_links':links}
b.ops.wm.open_mainfile(filepath=str(D/'apartment_polish_master.blend'),load_ui=False)
native={}
for name in sorted(names):
 mats=[m for m in b.data.materials if canonical(m.name)==name and m.node_tree];assert mats,(name,'native material absent')
 native[name]=[graph(m) for m in mats]
print('NATIVE_AUTHORED_NORMAL_GRAPHS',json.dumps(native),flush=True)
b.ops.wm.read_factory_settings(use_empty=True);obs={};actual_normals={}
for role in ('shell','interior'):
 old=set(b.context.scene.objects);b.ops.import_scene.fbx(filepath=str(D/('apartment_polish_'+role+'.fbx')));b.context.view_layer.update();obs[role]=[o for o in set(b.context.scene.objects)-old if o.type=='MESH']
 mats={m for o in obs[role] for m in o.data.materials if m and m.node_tree}
 for targetrole,name in normals:
  if role!=targetrole:continue
  found=[graph(m) for m in mats if canonical(m.name)==name];assert found
  actual_normals[role+'::'+name]=found
print('FRESH_IMPORTED_NORMAL_GRAPHS',json.dumps(actual_normals),flush=True)
src=json.loads((D/'SUBSTITUTED_TRIANGLES.json').read_text());byname={o.name:o for vv in obs.values() for o in vv}
def key(c):return tuple(round(v*1e5) for v in c[:5])
def uvkey(c):return tuple(c[3:5])
def normdiff(x,y):return (Vector(x[5:])-Vector(y[5:])).length
def posdiff(x,y):return max(abs(a-c) for a,c in zip(x[:3],y[:3]))
for name,source in src.items():
 ob=byname[name];me=ob.data;me.calc_loop_triangles();u=me.uv_layers.active;N=ob.matrix_world.to_3x3().inverted().transposed()
 index=collections.defaultdict(list);src_rows=[]
 for idx,t in enumerate(source):
  c=t['corners'];k=(canonical(t['mat']),tuple(sorted(key(v) for v in c)));index[k].append(idx);src_rows.append((canonical(t['mat']),c))
 unmatched=[];maxmatchednormal=0
 for idx,t in enumerate(me.loop_triangles):
  cc=[]
  for vi,li in zip(t.vertices,t.loops):
   pt=ob.matrix_world@me.vertices[vi].co;uv=u.data[li].uv;nn=(N@me.corner_normals[li].vector).normalized();cc.append([*pt,*uv,*nn])
  mat=canonical(me.materials[t.material_index].name);k=(mat,tuple(sorted(key(v) for v in cc)))
  if not index[k]:unmatched.append((idx,mat,cc));continue
  si=index[k].pop();old=sorted(src_rows[si][1],key=key);now=sorted(cc,key=key);maxmatchednormal=max(maxmatchednormal,max(normdiff(x,y) for x,y in zip(old,now)))
 left=[idx for vs in index.values() for idx in vs];used=set();rows=[]
 for ai,mat,cc in unmatched:
  candidates=[]
  for si in left:
   if si in used:continue
   sm,sc=src_rows[si]
   if sm!=mat or sorted(uvkey(c) for c in sc)!=sorted(uvkey(c) for c in cc):continue
   for perm in itertools.permutations(range(3)):
    old=[sc[i] for i in perm]
    if not all(uvkey(x)==uvkey(y) for x,y in zip(old,cc)):continue
    dp=max(posdiff(x,y) for x,y in zip(old,cc));dn=max(normdiff(x,y) for x,y in zip(old,cc));candidates.append((dp,dn,si,perm))
  candidates.sort()
  if not candidates:
   rows.append({'actual_tri':ai,'exact_uv_candidates':0});continue
  dp,dn,si,perm=candidates[0];used.add(si);old=[src_rows[si][1][i] for i in perm]
  rows.append({'actual_tri':ai,'source_tri':si,'exact_uv_candidates':len(candidates),'nearest_position_max_m':dp,'nearest_normal_max':dn,'second_position_m':candidates[1][0] if len(candidates)>1 else None,'all_uv_exact':True,'source_corner_keys':[key(x) for x in old],'imported_corner_keys':[key(x) for x in cc],'source_positions':[x[:3] for x in old],'imported_positions':[x[:3] for x in cc]})
 result={'object':name,'source_triangles':len(source),'actual_triangles':len(me.loop_triangles),'frozen_key_actual_unmatched':len(unmatched),'frozen_key_source_unmatched':len(left),'exact_uv_candidate_pair_count':len(used),'frozen_key_matched_max_normal':maxmatchednormal,'details':rows}
 print('MEASURED_CRATE_IMPORT_PARITY_DIAGNOSTIC',json.dumps(result),flush=True)
assert all(sha(D/k)==v for k,v in pins.items())
print('READ_ONLY_DIAGNOSTIC_COMPLETE_NO_SAVES_NO_GATE',flush=True)
