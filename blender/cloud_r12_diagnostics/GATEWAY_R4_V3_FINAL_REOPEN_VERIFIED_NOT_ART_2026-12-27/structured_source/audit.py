"""Conditional source solid/face seats and route checks; actual broad occupancy separate."""
from pathlib import Path
import json,itertools,numpy as np
from scipy.spatial import ConvexHull
from scipy.optimize import linprog
H=Path(__file__).resolve().parent;W=H.parent;P=json.load(open(H/'GATEWAY_PLAN.json'));part=P['parts'];A=np.load(H/'GATEWAY_ARRAYS.npz');names=list(part)
V=[A[n+'_V'].astype(float)for n in names];F=[A[n+'_F']for n in names];T=[v[f]for v,f in zip(V,F)]
lo=np.array([x.min(0)for x in V]);hi=np.array([x.max(0)for x in V]);eq=[ConvexHull(x).equations for x in V]
def cross(a,b):return a[0]*b[1]-a[1]*b[0]
def polygon_area(p):
 p=np.array(p);return abs(np.sum(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1)))/2 if len(p)>2 else 0.
def clip(A,B):
 if cross(B[1]-B[0],B[2]-B[0])<0:B=B[::-1]
 p=list(A)
 for a,b in zip(B,np.roll(B,-1,axis=0)):
  out=[];e=b-a
  for u,v in zip(p,p[1:]+p[:1]):
   du=cross(e,u-a);dv=cross(e,v-a)
   if du>=-1e-10:out.append(u)
   if (du>=-1e-10)!=(dv>=-1e-10):out.append(u+(v-u)*du/(du-dv))
  p=out
  if not p:return 0.
 return polygon_area(p)
def coplanar_area(i,j,axis,z):
 dims=[a for a in range(3)if a!=axis]
 a=[t[:,dims]for t in T[i]if np.max(np.abs(t[:,axis]-z))<1e-6];b=[t[:,dims]for t in T[j]if np.max(np.abs(t[:,axis]-z))<1e-6]
 return sum(clip(x,y)for x in a for y in b)
def declare(i,j):
 n,m=names[i],names[j];short=lambda n:n.removeprefix('GatewayR4_')
 return short(m)in part[n]['declared_root_ids']or short(n)in part[m]['declared_root_ids']or m in part[n]['declared_root_ids']or n in part[m]['declared_root_ids']
positive=[];face=[];unknown=[];eps=1e-6;g={n:set()for n in names}
for i,n in enumerate(names):
 delta=np.minimum(hi[i],hi)-np.maximum(lo[i],lo);cand=np.where((delta>=-eps).all(1)&(np.arange(len(names))>i))[0]
 for j in cand:
  d=delta[j];m=names[j]
  if (d>eps).all():
   h=np.r_[eq[i],eq[j]];M=np.c_[h[:,:3],np.ones(len(h))];r=linprog([0,0,0,-1],A_ub=M,b_ub=-h[:,3],bounds=[(None,None)]*4,method='highs')
   if r.success and r.x[3]>eps:
    q={'a':n,'b':m,'depth_m':float(r.x[3])};positive.append(q);g[n].add(m);g[m].add(n)
    if not declare(i,j):unknown.append(q)
  elif (abs(d)<=eps).sum()==1 and np.prod(np.sort(d)[1:])>1e-5:
   axis=int(np.argmin(abs(d)));z=(min(hi[i,axis],hi[j,axis])+max(lo[i,axis],lo[j,axis]))/2;ar=coplanar_area(i,j,axis,z)
   if ar>1e-6:face.append({'a':n,'b':m,'axis':axis,'area':ar});g[n].add(m);g[m].add(n)
seen={'GatewayR4_Site_Bearing'};stack=list(seen)
while stack:
 for x in g[stack.pop()]:
  if x not in seen:seen.add(x);stack.append(x)
un=[n for n in names if n not in seen]
res={'state':'SOURCE_ONLY_GATEWAY_CONTACT_NOT_ACTUAL','positive_seats':positive,'opposite_face_seats':face,'undeclared_positive_pairs':unknown,'unrooted':un,'new_bounds':[lo.min(0).tolist(),hi.max(0).tolist()]}
(H/'CONTACT_AUDIT.json').write_text(json.dumps(res,indent=2)+'\n');print('positive',len(positive),'unknown',len(unknown),'face',len(face),'unrooted',len(un));print('first unknown',unknown[:30]);print('unrooted sample',un[:20])
