import math,struct,sys,zlib,json
from pathlib import Path
from collections import defaultdict
def inspect(path):
 data=path.read_bytes()
 if not data.startswith(b'Kaydara FBX Binary  \x00\x1a\x00'):raise ValueError('not FBX binary')
 ver=struct.unpack_from('<I',data,23)[0];pos=27
 spec='<QQQB' if ver>=7500 else '<IIIB'; K=struct.calcsize(spec)
 scal={'Y':'h','C':'?','I':'i','F':'f','D':'d','L':'q'}
 arrs={'f':'f','d':'d','l':'q','i':'i','b':'?','c':'B'}
 def prop(p):
  tag=chr(data[p]);p+=1
  if tag in scal:
   fmt='<'+scal[tag];return struct.unpack_from(fmt,data,p)[0],p+struct.calcsize(fmt)
  if tag in ('S','R'):
   n=struct.unpack_from('<I',data,p)[0];p+=4
   raw=data[p:p+n];return (raw.decode('utf8','replace').split('\x00')[0] if tag=='S' else raw),p+n
  if tag in arrs:
   n,enc,sz=struct.unpack_from('<III',data,p);p+=12
   assert enc in (0,1) and n<12_000_000,(n,enc)
   raw=data[p:p+sz];fmt=arrs[tag];exp=n*struct.calcsize('<'+fmt)
   d=zlib.decompress(raw) if enc else raw;assert len(d)==exp,(p,n,len(d),exp)
   return struct.unpack('<'+str(n)+fmt,d),p+sz
  raise ValueError((tag,p))
 def node(i):
  stop,n,sz,nml=struct.unpack_from(spec,data,i);i+=K
  if not stop:return None,i
  assert i+nml<=stop<=len(data)
  name=data[i:i+nml].decode('ascii');i+=nml;p0=i;P=[]
  for _ in range(n):
   item,i=prop(i);P.append(item)
  assert i==p0+sz,(name,i,p0,sz)
  kids=[]
  while i<stop:
   child,i=node(i)
   if child:kids.append(child)
  assert i==stop
  return (name,P,kids),i
 roots=[]
 while pos<len(data):
  n,pos=node(pos)
  if n is None:break
  roots.append(n)
 return ver, roots
def by(n,name):return [k for k in n[2] if k[0]==name]
def unique(n,name):return next(iter(by(n,name)),None)
def kv(n):
 p=unique(n,'Properties70')
 return {k[1][0]:k[1][4:] for k in p[2]} if p else {}

from pathlib import PurePosixPath
d=Path(sys.argv[1]) if len(sys.argv)>1 else Path('stage_r1')
MAN=json.loads((d/'manifest.json').read_text(encoding='utf8'))
files=[d/'siltvault_data_center_shell.fbx',d/'siltvault_data_center_interior.fbx']
mesh={};textures=set();matnames={}
def index_by(n,key):
 h=unique(n,key);assert h,key
 return h[1][0]
def world_v(v,o):
 prop=kv(o)
 assert not set(prop) & {'PreRotation','PostRotation','RotationOrder','RotationPivot','ScalingPivot','GeometricScaling','GeometricTranslation','GeometricRotation'},prop
 t=prop.get('Lcl Translation',(0,0,0));s=prop.get('Lcl Scaling',(1,1,1)); angles=prop.get('Lcl Rotation',(0,0,0))
 p=[v[j]*s[j] for j in range(3)]
 for i,(a,b) in enumerate(((1,2),(2,0),(0,1))):
  m=math.radians(angles[i]);c=math.cos(m);sn=math.sin(m);p[a],p[b]=p[a]*c-p[b]*sn,p[a]*sn+p[b]*c
 # For this exact exporter, signs are negative in both horizontal channels; below crosscheck all six creator anchors.
 return (-p[0]-t[0],-p[1]-t[1],p[2]+t[2])
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def mag(a):return math.sqrt(dot(a,a))
for fi in files:
 version,kids=inspect(fi);root=(None,None,kids);assert version==7400
 settings=kv(unique(root,'GlobalSettings'));assert settings['UpAxis']==[2] and settings['UpAxisSign']==[1] and settings['UnitScaleFactor']==[100.]
 O=unique(root,'Objects');LC=unique(root,'Connections')
 links=defaultdict(list)
 for _,v,_ in LC[2]:
  if v[0]=='OO':links[v[2]].append(v[1])
 GS={obj[1][0]:obj for obj in by(O,'Geometry')}; MS={obj[1][0]:obj for obj in by(O,'Material')}
 for tex in by(O,'Texture'):
  p=index_by(tex,'RelativeFilename').replace('\\','/'); assert PurePosixPath(p).name==p and p.lower().endswith('.png'),p
  textures.add(p)
 for model in by(O,'Model'):
  id,name,typ=model[1];assert typ=='Mesh'
  assert id in links[0],(name,'unexpected parent')
  geo,=tuple(GS[i] for i in links[id] if i in GS)
  matnames[name]=[MS[i][1][1] for i in links[id] if i in MS]
  assert matnames[name],name
  v=index_by(geo,'Vertices')
  verts=[world_v(v[j:j+3],model) for j in range(0,len(v),3)]
  idx=index_by(geo,'PolygonVertexIndex');tri=[];cur=[]
  uv=unique(geo,'LayerElementUV')
  assert index_by(uv,'MappingInformationType')=='ByPolygonVertex'
  coords=index_by(uv,'UV')
  assert all(math.isfinite(f) for f in coords)
  if index_by(uv,'ReferenceInformationType')=='IndexToDirect':
   qi=index_by(uv,'UVIndex'); assert len(qi)==len(idx)
   point=lambda i:(coords[2*qi[i]],coords[2*qi[i]+1])
  else:
   assert index_by(uv,'ReferenceInformationType')=='Direct' and len(coords)==2*len(idx)
   point=lambda i:(coords[2*i],coords[2*i+1])
  J=0;bad=0
  for i,vv in enumerate(idx):
   cur.append(vv if vv>=0 else -vv-1)
   if vv>=0:continue
   if len(cur)!=3:raise ValueError(('nontriangle',name,len(cur)))
   A,B,C=[point(q) for q in range(i-2,i+1)]
   bad+=abs((B[0]-A[0])*(C[1]-A[1])-(B[1]-A[1])*(C[0]-A[0]))<=1e-12
   p,q,r=map(verts.__getitem__,cur);cur=[];tri.append((p,q,r))
  assert len(tri)==MAN['triangles_by_object'][name] and len(tri)<17000 and bad==0,(name,len(tri),bad)
  mesh[name]=tri
def png(path):
 a=path.read_bytes();assert a[:8]==b'\x89PNG\r\n\x1a\n';i=8;Z=[];head=None;end=False
 while i<len(a):
  n,tag=struct.unpack_from('>I4s',a,i);i+=8
  chunk=a[i:i+n];i+=n
  crc=struct.unpack_from('>I',a,i)[0];i+=4
  assert (zlib.crc32(tag+chunk)&0xffffffff)==crc, (path,tag)
  if tag==b'IHDR':head=struct.unpack('>IIBBBBB',chunk)
  if tag==b'IDAT':Z.append(chunk)
  if tag==b'IEND':end=True;break
 assert end and head and Z
 w,h,bd,ty,cm,fm,im=head
 assert im==0 and cm==0 and fm==0 and bd in (8,16) and ty in (0,2,4,6),head
 channels={0:1,2:3,4:2,6:4}[ty]
 raw=zlib.decompress(b''.join(Z))
 pitch=w*channels*(bd//8)+1
 assert len(raw)==h*pitch and all(raw[q]<=4 for q in range(0,len(raw),pitch)),(path,len(raw),h*pitch)
 return w,h
for p in textures:assert png(d/p)==(2048,2048),p
preview_files=sorted(d.glob('preview*.png'))
for p in preview_files: assert min(png(p))>=550,p
for l in MAN['lights']:
 pts=[v for t in mesh[l['mesh']] for v in t]
 pos=[(min(v[i] for v in pts)+max(v[i] for v in pts))*.5 for i in range(3)]
 assert mag(sub(l['xyz'],pos))<.013 and matnames[l['mesh']]==['glow_a'],(l,pos,matnames[l['mesh']])
ts=[t for ws in mesh.values() for t in ws]
bounds=[[op(v[i] for t in ts for v in t) for i in range(3)] for op in (min,max)]
assert bounds[0][0]>=-24 and bounds[1][0]<=24 and bounds[0][1]>=-36 and bounds[1][1]<=36,bounds
print('RAW_FBX',len(mesh),len(ts),max(map(len,mesh.values())),len(textures),len(preview_files),bounds,flush=True)
# Pure, independent triangle intersections over parsed and anchor-validated world transforms.
cell=2.0; grid=defaultdict(list); geo=[]
def rng(a,b):return range(math.floor((min(a,b)-1e-6)/cell),math.floor((max(a,b)+1e-6)/cell)+1)
for j,(a,b,c) in enumerate(ts):
 geo.append((a,sub(b,a),sub(c,a)))
 for i in rng(min(a[0],b[0],c[0]),max(a[0],b[0],c[0])):
  for k in rng(min(a[1],b[1],c[1]),max(a[1],b[1],c[1])):grid[i,k].append(j)
def ray(p,n,dist):
 Q=tuple(p[i]+n[i]*dist for i in range(3));ids=set()
 for i in rng(p[0],Q[0]):
  for j in rng(p[1],Q[1]):ids.update(grid.get((i,j),()))
 best=None
 for i in ids:
  a,e1,e2=geo[i];h=cross(n,e2);det=dot(e1,h)
  if abs(det)<1e-10:continue
  inv=1/det;ss=sub(p,a);u=inv*dot(ss,h)
  if u< -1e-7 or u>1+1e-7:continue
  q=cross(ss,e1);v=inv*dot(n,q)
  if v< -1e-7 or u+v>1+1e-7:continue
  t=inv*dot(e2,q)
  if 1e-7<t<=dist and (best is None or t<best):best=t
 return tuple(p[i]+n[i]*best for i in range(3)) if best is not None else None
def route(name,points):
 count=0; low=20; hlist=[];last=None
 for a,b in zip(points,points[1:]):
  f=sub(b,a);L=math.hypot(f[0],f[1]);assert L>.05
  per=(-f[1]/L,f[0]/L);P={};J=math.ceil(L/.13)
  for j in range(J+1):
   q=tuple(a[i]+f[i]*j/J for i in range(3))
   for off in (-.39,-.195,0,.195,.39):
    x=q[0]+off*per[0];y=q[1]+off*per[1];z=q[2]
    lowhit=ray((x,y,z+.30),(0,0,-1),.61)
    assert lowhit and abs(lowhit[2]-z)<.265,(name,'support',x,y,z,lowhit)
    h=lowhit[2];hlist.append(h)
    high=ray((x,y,h+.034),(0,0,1),4.1)
    if high:
     assert high[2]-h>=2.1,(name,'height',x,y,h,high[2])
     low=min(low,high[2]-h)
    for zoff in (.43,1.02,1.71):
     key=(off,zoff);n=(x,y,h+zoff)
     if key in P:
      delta=sub(n,P[key]);size=mag(delta)
      block=ray(P[key],tuple(d/size for d in delta),size-.002) if size>.003 else None
      assert block is None,(name,'forward sweep',n,block,key)
     P[key]=n
    if off==0:
     if last and math.hypot(last[0]-x,last[1]-y)<.16:assert abs(last[2]-h)<.195,(name,'riser',last,lowhit)
     last=lowhit
    count+=1
 print('RAW_ROUTE',name,count,round(min(hlist),5),round(max(hlist),5),round(low,5),flush=True)
errors=[]
for n,P in MAN['walking_paths'].items():
 for suf,Q in [('_out',P),('_back',list(reversed(P)))]:
  try:route(n+suf,Q)
  except AssertionError as ex:errors.append(str(ex));print('BLOCK',ex,flush=True)
for slot in MAN['chest_slots']:
 x,y,z=slot['xyz'];W,L=slot['clear']
 for dx in [-W*.44,0,W*.44]:
  for dy in [-L*.44,0,L*.44]:
   h=ray((x+dx,y+dy,z+.34),(0,0,-1),.65)
   if not h or abs(h[2]-z)>.045:errors.append((slot['name'],h));print('BLOCK chest',slot['name'],h)
for p in MAN['tread_samples']:
 x,y,z=p['p'];h=ray((x,y,z+.19),(0,0,-1),.27)
 if not h or abs(h[2]-z)>.018:errors.append((p['name'],h));print('BLOCK tread',p,h)
for p in MAN['doors']:
 x,y,z=p['xyz']; h=ray((x,y,z+.4),(0,0,-1),.75);H=ray((x,y,z+.06),(0,0,1),3.95)
 if not h or abs(h[2]-z)>.05 or not H or H[2]-h[2]<2.1:errors.append((p,h,H));print('BLOCK door',p,h,H)
assert not errors,errors
print('RAW_FBX_PASS',len(MAN['doors']),len(MAN['chest_slots']),len(MAN['tread_samples']),flush=True)
