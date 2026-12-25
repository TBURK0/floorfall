"""Irregular chipped concrete lips around exact existing recess; physical mineral fragments rest at real cast edges."""
from pathlib import Path
import json,hashlib,math,random
P=Path(__file__).resolve().parent

def make():
 out=[]
 for kind,x,lo,hi in [('base',-.75,0,.22),('hanging',.75,2.22,2.40)]:
  rng=random.Random(191 if kind=='base'else 483)
  # Four side chips overlap actual original cast and recess, irregular inward boundary. Bottom base has ground under it.
  for side in ('left','right','top','bottom'):
   # polygon x,z CCW, containing a material overlap band and taper irregular inward points.
   if side in ('left','right'):
    sg=-1 if side=='left'else 1;edge=x+sg*.17;outer=edge+sg*.025
    inner=[edge-sg*rng.uniform(.022,.067)for i in range(3)]
    poly=[(outer,lo+.008),(outer,hi-.008),(inner[0],hi-.015),(inner[1],lo+(hi-lo)*.46),(inner[2],lo+.020)]
   else:
    sg=1 if side=='top'else -1;edge=hi if sg==1 else lo;outer=edge+sg*.014
    if kind=='base'and side=='bottom':outer=0 # host ground surface instead of projecting downward
    inner=[edge-sg*rng.uniform(.022,.052)for i in range(3)]
    poly=[(x-.152,outer),(x+.152,outer),(x+.131,inner[0]),(x+.025,inner[1]),(x-.128,inner[2])]
   # Polygon has no self intersections; use deterministic fan through centroid. Sort vertices by winding.
   area=sum(poly[i][0]*poly[(i+1)%len(poly)][1]-poly[(i+1)%len(poly)][0]*poly[i][1]for i in range(len(poly)));assert abs(area)>1e-5
   if area<0:poly.reverse()
   N=len(poly);front=-rng.uniform(.010,.025);back=.014
   V=[[a,front+rng.uniform(-.004,.004),b]for a,b in poly]+[[a,back,b]for a,b in poly]
   F=[]
   def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
   ids=list(range(N));tr=[]
   while len(ids)>3:
    found=False
    for k,j in enumerate(ids):
     i=ids[k-1];l=ids[(k+1)%len(ids)];a,b,c=[poly[z]for z in (i,j,l)]
     if cross(a,b,c)<=1e-10:continue
     if any(min(cross(a,b,poly[q]),cross(b,c,poly[q]),cross(c,a,poly[q]))>=-1e-12 for q in ids if q not in (i,j,l)):continue
     tr.append((i,j,l));ids.remove(j);found=True;break
    assert found
   tr.append(tuple(ids));assert all(cross(*[poly[z]for z in t])>1e-10 for t in tr)
   assert abs(sum(cross(*[poly[z]for z in t])for t in tr)-abs(area))<1e-10
   for a,b,c in tr:F.extend([(a,b,c),(N+a,N+c,N+b)])
   for i in range(N):j=(i+1)%N;F.extend([(i,j,N+j),(i,N+j,N+i)])
   # x,z CCW front normal -Y. side winding reverse of front edges.
   F=[(a,c,b) if idx>=2*(N-2)else(a,b,c)for idx,(a,b,c)in enumerate(F)]
   # Source contact region full y overlap ≥.014, x/z edges extend beyond niche into cast, except base bottom supported by soil/ground.
   assert min(v[1]for v in V)>-.045 and max(v[1]for v in V)==back
   assert all(abs(v[0]-x)>.025 or abs(v[2]-(.12 if kind=='base'else 2.34))>.026 for v in V)
   out.append({'name':f'{kind}_cast_chipped_niche_{side}','vertices':V,'triangles':F,'material':'cement','source_contact':'actual niche lip crosses original physical host front and inside y 0..0.014; base bottom rests against soil ground interface','side':side,'niche':kind})
 return out
if __name__=='__main__':
 q=make();(P/'R4_NICHE_CHIPS_EARCLIP.json').open('x').write(json.dumps(q,indent=2));print(len(q))
