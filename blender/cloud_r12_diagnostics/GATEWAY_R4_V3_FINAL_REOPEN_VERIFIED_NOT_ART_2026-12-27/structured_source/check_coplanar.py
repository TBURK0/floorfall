"""Conditional source solid/face seats and route checks; actual broad occupancy separate."""
from pathlib import Path
import json,itertools,numpy as np
from scipy.spatial import ConvexHull
from scipy.optimize import linprog
H=Path(__file__).resolve().parent;W=H.parent;P=json.load(open(H/'GATEWAY_PLAN.json'));part=P['parts'];A=np.load(H/'GATEWAY_ARRAYS.npz');names=list(part)
V=[A[n+'_V'].astype(float)for n in names];F=[A[n+'_F']for n in names];T=[v[f]for v,f in zip(V,F)]
lo=np.array([x.min(0)for x in V]);hi=np.array([x.max(0)for x in V]);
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
norm=[np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])for t in T];norm=[q/np.linalg.norm(q,axis=1)[:,None]for q in norm]
hits=[];eps=1e-6
for i,n in enumerate(names):
 delta=np.minimum(hi[i],hi)-np.maximum(lo[i],lo);cand=np.where((delta>=-eps).all(1)&(np.arange(len(names))>i))[0]
 for j in cand:
  for ia,(a,na) in enumerate(zip(T[i],norm[i])):
   for ib,(b,nb)in enumerate(zip(T[j],norm[j])):
    if na@nb<1-1e-8 or np.max(np.abs((b-a[0])@na))>eps:continue
    axis=int(np.argmax(np.abs(na)));dims=[d for d in range(3)if d!=axis];area=clip(a[:,dims],b[:,dims])/abs(na[axis])
    if area>1e-8:hits.append({'a':n,'b':names[j],'triangles':[ia,ib],'area_m2':float(area)})
from collections import Counter
print('same-facing coplanar positive pairs',len(hits));print(Counter((part[q['a']]['role'],part[q['b']]['role'])for q in hits));print(hits[:15]);(H/'SAME_FACING_COPLANAR_AUDIT.json').write_text(json.dumps({'state':'SOURCE_ONLY_GATEWAY_EXTERIOR_COPLANAR_AUDIT','same_facing_positive_pairs':hits},indent=2)+'\n')
