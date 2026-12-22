import math, random
import numpy as np
rng=random.Random(411)
A=np.array([[75.,18.5,61.5],[15.9,18.5,40.8],[37.5,-.12,92.],[51.,-.13,61.]])
target=np.array([[.08,.370],[.405,.10],[.51,.91],[.30,.49]])
def project(p):
 cx,cy,cz,yaw,pitch,fov=p
 s,c=math.sin(yaw),math.cos(yaw)
 a,b=math.sin(pitch),math.cos(pitch)
 ahead=np.array((s*b,-a,-c*b))
 right=np.array((-c,0.,-s))
 up=np.array((s*a,b,-c*a))
 d=A-np.array([cx,cy,cz])
 z=np.dot(d,ahead)
 scale=2*math.tan(fov/2)*z
 return np.array([.5+np.dot(d,right)/scale/(1350/590),.5-np.dot(d,up)/scale]).T,z
def cost(p):
 uv,depth=project(p)
 if min(depth)<5:return 999
 return np.sum((uv-target)**2)+.00017*(p[1]-56)**2+.72*(p[5]-.87)**2
base=[34.,57.,108.,.13,.72,.87]
best=(999,base)
for cycle in range(4):
 p=np.array(base if not cycle else best[1]); step=np.array([9.,8.,14.,.12,.15,.11]); v=cost(p)
 for stage in range(11):
  for _ in range(175):
   q=p+step*np.array([rng.gauss(0,1) for i in range(6)])
   z=cost(q)
   if z<v:p=q;v=z
  step*=.68
 if v<best[0]:best=(v,p.tolist())
print(best)
p=best[1];print(project(p))
cx,cy,cz,yaw,pitch,rad=p
s,c=math.sin(yaw),math.cos(yaw);a,b=math.sin(pitch),math.cos(pitch)
print('CFrame', [round(t,3) for t in (cx,cy,cz,cx+65*s*b,cy-65*a,cz-65*c*b,math.degrees(rad))])
