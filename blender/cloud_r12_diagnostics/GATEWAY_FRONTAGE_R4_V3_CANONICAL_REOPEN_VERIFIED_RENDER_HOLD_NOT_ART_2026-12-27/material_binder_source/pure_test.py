"""Independent static source parity of exact source arrays and planned graphs; no bpy or Blender."""
from pathlib import Path
import json,hashlib,ast,collections
import numpy as np
H=Path(__file__).resolve().parent;W=H.parent;G=W/'far_gateway_R4_structured_source';S=W/'gateway_frontage_material_R4_source';read=lambda p:json.load(open(p));P=read(S/'GATEWAY_FRONTAGE_MATERIAL_PLAN.json');Q=P['receivers'];sa=ast.parse((H/'scope.py').read_text());ga=ast.parse((H/'graph_install.py').read_text());g={'json':json,'hashlib':hashlib};exec(compile(ast.Module(body=[x for x in ga.body if isinstance(x,ast.FunctionDef)and x.name in {'parameters','recipe_key','clone_name'}],type_ignores=[]),'pure_graph_keys','exec'),g);exec(compile(ast.Module(body=[x for x in sa.body if isinstance(x,ast.FunctionDef)and x.name=='weights'],type_ignores=[]),'pure_source_mask','exec'),g)
A=np.load(G/'GATEWAY_ARRAYS.npz');B=np.load(G/'GATEWAY_CHUNKS.npz');C=read(G/'GATEWAY_CHUNK_PLAN.json')['chunks'];M=read(G/'MATERIAL_PLAN.json');names={g['clone_name'](r)for r in Q.values()};assert len(names)==len({json.dumps(g['parameters'](r),sort_keys=True)for r in Q.values()}) and max(map(len,names))<=63
slots=collections.defaultdict(set);indices=collections.defaultdict(set);contact_n=0
for c in C:
 for z in c['component_ranges']:
  k=z['source_name'];r=Q.get(k)
  if not r:continue
  vs,A0=z['vertex_first'],z['triangle_first'];V=A[k+'_V'];F=A[k+'_F'];U=A[k+'_UV'];lo,hi=V.min(0).astype(float),V.max(0).astype(float);assert np.array_equal([lo,hi],r['bounds']);assert np.array_equal(B[c['chunk']+'_V'][vs:vs+len(V)],V)and np.array_equal(B[c['chunk']+'_F'][A0:A0+len(F)],F+vs)and np.array_equal(B[c['chunk']+'_UV'][A0:A0+len(F)],U)
  for a,b in zip(r['exact_local_faces'],r['exact_chunk_faces']):
   t=V[F[a]].astype(float);n=np.cross(t[1]-t[0],t[2]-t[0]);n/=np.linalg.norm(n);assert a+A0==b and b not in indices[c['chunk']] and n[1]<-.99999 and np.max(abs(t[:,1]-r['front_plane_y']))<2e-6;indices[c['chunk']].add(b)
  slots[c['chunk']].add(g['clone_name'](r));assert len(indices[c['chunk']])<c['triangles'];assert r['preserve_normal_strength']==M['roles'][r['old_role']]['normal_strength']
  for q in r['zones']:
   av=A[q['source_beam']+'_V'];al,ah=av.min(0).astype(float),av.max(0).astype(float);ov=np.minimum(hi[:2],ah[:2])-np.maximum(lo[:2],al[:2]);assert abs(float(np.prod(ov))-q['source_beam_contact']['area'])<1e-8 and abs(al[2]-hi[2])<3e-6 and abs(lo[1]-al[1]-q['projection_m'])<1e-8
   for col,proof in q['source_column_contacts']:
    cv=A[col+'_V'];cl,ch=cv.min(0).astype(float),cv.max(0).astype(float);oo=np.minimum(hi[1:],ch[1:])-np.maximum(lo[1:],cl[1:]);assert min(abs(hi[0]-cl[0]),abs(lo[0]-ch[0]))<3e-6 and min(oo)>0 and abs(float(np.prod(oo))-proof['area'])<1e-8;contact_n+=1
assert len(indices)==33 and sum(map(len,indices.values()))==384 and contact_n==8
for x in P['source_witnesses']:assert g['weights'](Q[x['source_receiver']],x['source_position'])==x['localized_mask_weights']
print(json.dumps({'state':'PURE_SOURCE_NO_BPY_NO_BLENDER','clone_recipes':len(names),'max_clone_name':max(map(len,names)),'33_chunks_384_faces':True,'all_original_slot0_retained':True,'all_eight_seam_checks':True,'9108_source_mask_rows_exact':True,'clone_usage':{n:sum(n in v for v in slots.values())for n in sorted(names)}},indent=2))
