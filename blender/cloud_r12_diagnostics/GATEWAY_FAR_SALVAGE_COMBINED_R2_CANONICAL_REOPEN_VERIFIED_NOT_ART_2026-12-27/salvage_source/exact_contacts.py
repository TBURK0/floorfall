from pathlib import Path
import json,ast,collections,numpy as np
from scipy.spatial import ConvexHull
from scipy.optimize import linprog
H=Path(__file__).resolve().parent;G=H.parent/'far_gateway_R4_structured_source'
P=json.load(open(H/'SALVAGE_PLAN.json'))['parts'];A=np.load(H/'SALVAGE_ARRAYS.npz');O=json.load(open(G/'GATEWAY_PLAN.json'))['parts'];B=np.load(G/'GATEWAY_ARRAYS.npz')
names=list(P);V=[A[n+'_V'].astype(float)for n in names];F=[A[n+'_F']for n in names];T=[v[f]for v,f in zip(V,F)];lo=np.array([v.min(0)for v in V]);hi=np.array([v.max(0)for v in V]);oldlo=np.array([q['bounds'][0]for q in O.values()]);oldhi=np.array([q['bounds'][1]for q in O.values()]);onames=list(O)
tree=ast.parse((G/'audit.py').read_text())
for fn in tree.body:
 if isinstance(fn,ast.FunctionDef)and fn.name in ('cross','polygon_area','clip','coplanar_area'):exec(compile(ast.Module(body=[fn],type_ignores=[]),'src','exec'),globals())
def face(A,B,axis,z):
 dims=[a for a in range(3)if a!=axis];a=[t[:,dims]for t in A if np.max(np.abs(t[:,axis]-z))<1e-6];b=[t[:,dims]for t in B if np.max(np.abs(t[:,axis]-z))<1e-6];return sum(clip(x,y)for x in a for y in b)
roots=set();host=[];edges=[];positive=[];graph={n:set()for n in names}
for i,n in enumerate(names):
 d=np.minimum(hi[i],oldhi)-np.maximum(lo[i],oldlo)
 for j in np.where((d>=-1e-6).all(1))[0]:
  if abs(lo[i,2]-oldhi[j,2])>1e-6 or not (d[j,:2]>0).all():continue
  oldn=onames[j];Q=B[oldn+'_V'][B[oldn+'_F']].astype(float);ar=face(T[i],Q,2,lo[i,2])
  if ar>1e-7:roots.add(n);host.append([n,oldn,'opposed face m2',ar])
  elif P[n].get('donor_native_UV'):
   q=V[i][abs(V[i][:,2]-lo[i,2])<1e-6];assert len(q) and np.all(q[:,:2]>=oldlo[j,:2])and np.all(q[:,:2]<=oldhi[j,:2]);roots.add(n);host.append([n,oldn,'exact donor min-z vertex seat',len(q)])
 d=np.minimum(hi[i],hi)-np.maximum(lo[i],lo)
 for j in np.where((d>=-1e-6).all(1)&(np.arange(len(names))>i))[0]:
  if (d[j]>1e-6).all():
   a=np.r_[ConvexHull(V[i]).equations,ConvexHull(V[j]).equations];M=np.c_[a[:,:3],np.ones(len(a))];r=linprog([0,0,0,-1],A_ub=M,b_ub=-a[:,3],bounds=[(None,None)]*4,method='highs');assert r.success and r.x[3]>1e-6;positive.append([n,names[j],float(r.x[3])]);graph[n].add(names[j]);graph[names[j]].add(n)
  elif (abs(d[j])<1e-6).sum()==1 and (d[j]>1e-6).sum()==2:
   axis=int(np.argmin(abs(d[j])));z=(min(hi[i,axis],hi[j,axis])+max(lo[i,axis],lo[j,axis]))/2;ar=face(T[i],T[j],axis,z)
   if ar>1e-7:edges.append([n,names[j],ar]);graph[n].add(names[j]);graph[names[j]].add(n)
seen=set(roots);stack=list(seen)
while stack:
 for x in graph[stack.pop()]:
  if x not in seen:seen.add(x);stack.append(x)
assert len(seen)==len(names),set(names)-seen
(H/'EXACT_CONTACTS.json').write_text(json.dumps({'state':'SOURCE_ONLY','actual_planned_host_exact_contacts':host,'new_opposed_face_contacts':edges,'declared_positive_seat':positive,'root_count':len(seen),'scope':'Exact projected coplanar contacts and positive LP seat for convex torn-sheet footing; closed original scan bags retain exact donor vertex seat where their irregular base has no planar face. Actual support still mandatory.'},indent=2)+'\n')
print(len(host),len(edges),positive,len(seen))
