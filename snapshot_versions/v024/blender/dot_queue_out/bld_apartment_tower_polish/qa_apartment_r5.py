
import bpy as b,json,math,hashlib,sys,re,struct,zlib,collections
import numpy as np
assert "--execute-r5-qa" in sys.argv
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent;m=json.loads((p/'manifest.json').read_text())
b.ops.wm.read_factory_settings(use_empty=True)
obs={};results={};bad_geometry=[];bad_uv=[];bound={};required_maps=set()
for role in ('shell','interior'):
 f=p/('apartment_polish_'+role+'.fbx');old=set(b.context.scene.objects)
 b.ops.import_scene.fbx(filepath=str(f));b.context.view_layer.update()
 oo=[o for o in set(b.context.scene.objects)-old if o.type=='MESH'];assert oo
 obs[role]=oo
 ps=[o.matrix_world@v.co for o in oo for v in o.data.vertices]
 for o in oo:
  me=o.data;me.calc_loop_triangles();uv=me.uv_layers.active
  for tr in me.loop_triangles:
   if tr.area<=1e-10:bad_geometry.append([o.name,tr.index])
   if uv is None:bad_uv.append([o.name,tr.index,'NO UV']);continue
   x,y,z=[uv.data[n].uv for n in tr.loops]
   if abs((y-x).cross(z-x))<=1e-11:bad_uv.append([o.name,tr.index])
  for mat in o.data.materials:
   if not mat or mat.name in bound:continue
   entries={}
   if mat.node_tree:
    for no in mat.node_tree.nodes:
     if no.type=='TEX_IMAGE' and no.image:
      fn=Path(no.image.filepath.replace(chr(92),'/')).name;target=p/fn
      entries[fn]={'exists':target.is_file(),'dimensions':list(no.image.size),'colorspace':no.image.colorspace_settings.name}
   bound[mat.name]=entries
 results[role]={'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'meshes':len(oo),'max_triangles':max(len(o.data.loop_triangles) for o in oo),'total_triangles':sum(len(o.data.loop_triangles) for o in oo),'bounds':[[round(fn(v[i] for v in ps),5) for i in range(3)] for fn in [min,max]],'brick_materials':sorted({ma.name for o in oo for ma in o.data.materials if ma and 'brick' in ma.name.lower()})}
vs=[];fs=[];ns=[]
for o in obs['shell']+obs['interior']:
 j=len(vs);vs.extend(o.matrix_world@v.co for v in o.data.vertices)
 for f in o.data.polygons:fs.append([j+x for x in f.vertices]);ns.append(o.name)
t=BVHTree.FromPolygons(vs,fs)
def hit(p,q,dist):
 a,n,i,d=t.ray_cast(Vector(p),Vector(q),dist);return (a,ns[i],d) if a is not None else None
def floor(p,slop=.08):
 x,y,z=p;h=hit((x,y,z+slop),(0,0,-1),slop*2)
 return h if h and abs(h[0].z-z)<=slop else None
def head(p):
 x,y,z=p;h=hit((x,y,z+.045),(0,0,1),2.055)
 return (h[1],round(h[2]+.045,4)) if h else None
records={};fails=[]
def route(name,path):
 missing=[];blocks=[];probes=0
 for a,c in zip(path,path[1:]):
  a,c=Vector(a),Vector(c);d=c-a;dist=d.length
  if dist<1e-6:continue
  perp=Vector((-d.y,d.x,0)).normalized();N=max(1,math.ceil(dist/.16))
  for k in range(N+1):
   pp=a.lerp(c,k/N)
   for off in [-.17,0,.17]:
    pos=pp+perp*off;probes+=1;fl=floor(pos,.09)
    if not fl:missing.append([round(v,3) for v in pos]);continue
    h=head((pos.x,pos.y,fl[0].z))
    if h:blocks.append([[round(v,3) for v in pos],h])
  for off in [-.17,0,.17]:
   for height in [.28,1.05,2.10]:
    start=a+perp*off+Vector((0,0,height));rh=hit(start,d.normalized(),max(0,dist-.01))
    if rh:blocks.append(['sweep',round(height,3),rh[1],round(rh[2],3)])
 records[name]={'probes':probes,'missing_floor':missing,'head_or_sweep':blocks}
 if missing or blocks:fails.append(name)
H=3.54
routes={'arrival':[(-.5,-15.76,0),(-.5,-14.55,0),(0,-14.05,0),(0,-12.305,0)]}
for k in range(6):
 z=k*H
 routes[f'corridor_{k}']=[(0,-14.05,z),(0,-12.305,z),(0,-4.1,z),(0,7.04,z),(0,12.0,z)]
 for sign in [-1,1]:
  for ii,y in enumerate([-4.1,7.04]):
   routes[f'flat_{k}_{sign}_{ii}']=[(0,y,z),(sign*2.1,y,z),(sign*4.5,y,z)]
 routes[f'stair_link_{k}_lower']=[(0,-12.305,z),(2.59,-12.305,z),(2.59,-11.21,z)]
 if k>0:routes[f'stair_link_{k}_upper']=[(4.36,-11.21,z),(4.36,-12.305,z),(0,-12.305,z)]
 zz=z+H*.5;routes[f'switchback_{k}']=[(2.59,-7.39,zz),(4.36,-7.39,zz)]
routes['roof_egress']=[(4.36,-11.21,6*H),(4.36,-12.30,6*H),(4.36,-13.3,6*H),(1.0,-13.3,6*H)]
for name,path in routes.items():route(name+'_out',path);route(name+'_back',path[::-1])
steps=[]
for k in range(6):
 z=k*H
 for j in range(10):
  for sign,x,y,zz in [('A',2.59,-10.86+j*.34,z+(j+1)*H/20),('B',4.36,-7.80-j*.34,z+H*.5+(j+1)*H/20)]:
   for ox in [-.31,0,.31]:
    for oy in [-.11,0,.11]:
     pp=(x+ox,y+oy,zz);fl=floor(pp,.04);hd=head((pp[0],pp[1],fl[0].z)) if fl else None
     if not fl or hd:steps.append([k,j,sign,pp,'floor' if not fl else hd])
doors=[]
for e in m['doors']:
 x,y,z=e['center_m'];dx,dy=(0,1) if 'Street' in e['name'] else (1,0)
 for h in [.3,1.,2.1]:
  qq=hit((x-.45*dx,y-.45*dy,z+h),(dx,dy,0),.9)
  if qq:doors.append([e['name'],[x,y,z],h,qq[1]])
 if e['clear_m'][1]<2.1:doors.append(['short',e])
chests=[]
for e in m['chest_slots']:
 x,y,z=e['position_m'];h=floor((x,y,z),.06)
 if not h:chests.append(e)
lights=[]
for e in m['lights']:
 n=e['name'];o=next((o for o in obs['shell']+obs['interior'] if o.name==n),None)
 if not o:lights.append([n,'missing']);continue
 ps=[o.matrix_world@v.co for v in o.data.vertices];mid=[(min(v[i] for v in ps)+max(v[i] for v in ps))/2 for i in range(3)]
 if (Vector(mid)-Vector(e['position_m'])).length>.065:lights.append([n,'position',mid])
missing_maps=[];rec=json.loads((p/'BOUND_TEXTURES.json').read_text())
files={x['file']:x for x in rec['map_references']}
for name,entries in bound.items():
 for fn,row in entries.items():
  f=p/fn
  if fn not in files or not row['exists'] or hashlib.sha256(f.read_bytes()).hexdigest()!=files[fn]['sha256'] or min(row['dimensions'])<1024:missing_maps.append([name,fn,row])
# Exact current new physical support probes, independent fresh imported meshes.
allob=obs['shell']+obs['interior'];byname={o.name:o for o in allob}
def bb(o):
 ps=[o.matrix_world@v.co for v in o.data.vertices];return [Vector(tuple(fn(v[i] for v in ps) for i in range(3))) for fn in (min,max)]
# Per-mesh contact AABB for orthogonal facade and attachment. Verify both original wall behind
# and actual chosen donor face at real mounting point, not just names/marker.
def in_extent(p,box,tol=.025):return all(box[0][i]-tol<=p[i]<=box[1][i]+tol for i in range(3))
def subset_tree(names):
 f=[f for f,n in zip(fs,ns) if n in names];nn=[n for n in ns if n in names]
 return BVHTree.FromPolygons(vs,f),nn
substrate={o.name for o in obs['shell'] if o.name.startswith(('Party wall structural spine','Precast load jamb','Precast sill below opening','Facade blocked return/header','Raised side stack tied to existing party wall'))}
stree,snames=subset_tree(substrate)
attach=[]
# independently confirm actual support geometry for 2 shoes per actual side/front authored bay + installed shutters.
for x in m['mount_anchors']:
 pos=Vector(x['point']);out=Vector(x['out']);o=byname.get(x['attachment']);su=byname.get(x['surface'])
 a,n,i,d=stree.ray_cast(pos+out*.02,-out,x['substrate_depth']+.04)
 # Physical mount AABB must overlap actual source wall/shutter along outward axis on matching anchor plane.
 mt=bb(o) if o else None;st=bb(su) if su else None
 donorcontact=bool(mt and st and all(mt[0][j]<=st[1][j]+.025 and st[0][j]<=mt[1][j]+.025 for j in range(3)))
 groundcontact=bool(a is not None and mt and in_extent(a,mt,.04))
 attach.append({'name':x['attachment'],'source':x['surface'],'actual_substrate':snames[i] if a is not None else None,'actual_substrate_delta':d if a is not None else None,'donor_contact_bounds':donorcontact,'substrate_contact':groundcontact,'pass':bool(donorcontact and groundcontact)})
# Actual roof side/rear/south rails verify at multiple points at waist level; retained stairhead walls and true egress route.
guards=[]
for side in (-1,1):
 for y in (-12,-7,-2,3,8,12):
  a=hit((side*7.45,y,21.84),(side,0,0),1.0)
  guards.append({'p':[side*8.05,y,21.84],'hit':a[1] if a else None,'pass':bool(a and 'roof side perimeter parapet' in a[1].lower())})
for x in (-6,-3,0,3,6):
 a=hit((x,12.20,21.84),(0,1,0),1.0);guards.append({'p':[x,12.84,21.84],'hit':a[1] if a else None,'pass':bool(a and 'rear roof perimeter parapet' in a[1].lower())})
 a=hit((x,-14.45,22.34),(0,-1,0),1.0);guards.append({'p':[x,-15.04,22.34],'hit':a[1] if a else None,'pass':bool(a and 'south roof guard' in a[1].lower())})
for side in (-1,1):
 x=1.61 if side<0 else 5.31;a=hit((x+(-.45 if side>0 else .45),-8.90,21.90),(side,0,0),.65);guards.append({'p':[x,-8.90,21.90],'hit':a[1] if a else None,'pass':bool(a and 'stairhead continuous structural flank' in a[1].lower())})
# Support checks for actual new roof bases, kitchen basin, and actual grounded reused CC0 prop meshes.
roofnames={o.name for o in obs['shell'] if o.name.startswith('Crown roof and real staircase aperture')}
rt,rn=subset_tree(roofnames)
mounts=[]
for o in obs['shell']:
 if not o.name.startswith(('Plant shade bolted post shoe','Manifold anchored bearing sleeper','Supported stacked damaged rooftop service filter')):continue
 lo,hi=bb(o);x,y=(lo.x+hi.x)/2,(lo.y+hi.y)/2
 a,_,i,d=rt.ray_cast(Vector((x,y,lo.z+.07)),Vector((0,0,-1)),.20)
 mounts.append({'mesh':o.name,'support':rn[i] if a is not None else None,'base_delta':lo.z-a.z if a is not None else None,'pass':bool(a is not None and abs(lo.z-a.z)<.055)})
# Actual physical new kitchen basin bottom rests on existing counter top.
sink=byname.get('Open scavenged sink bowl actual geometry')
counter={o.name for o in obs['interior'] if o.name.startswith('Kitchen worktop')}
kt,kn=subset_tree(counter)
if sink:
 lo,hi=bb(sink);a,_,i,d=kt.ray_cast(Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z+.07)),Vector((0,0,-1)),.25)
 mounts.append({'mesh':sink.name,'support':kn[i] if a is not None else None,'base_delta':lo.z-a.z if a is not None else None,'pass':bool(a is not None and abs(lo.z-a.z)<.06)})
# Physical mounted AC units and risers along party wall: actual knee/clip contact checked against actual structural wall & case.
for ob in obs['shell']:
 if not ob.name.startswith(('Side condenser load bracket','Side riser wall fixed clamp','Side deck real compression knee')):continue
 lo,hi=bb(ob);side=-1 if (lo.x+hi.x)<0 else 1;y=(lo.y+hi.y)/2;z=lo.z+.025
 orig=Vector((side*8.55,y,z));a,_,i,d=stree.ray_cast(orig,Vector((-side,0,0)),.35)
 mounts.append({'mesh':ob.name,'support':snames[i] if a is not None else None,'pass':bool(a is not None and lo.x-.09<=a.x<=hi.x+.09 and lo.y-.03<=a.y<=hi.y+.03)})
# Actual physical practical emissive lenses retain original named markers; test actual material and cage above.
fixture=[]
for e in m['lights']:
 o=byname.get(e['name']);pos=Vector(e['position_m']);lightpass=False
 if o:
  for sl in o.material_slots:
   if sl.material and sl.material.node_tree:
    for nd in sl.material.node_tree.nodes:
     if nd.type=='BSDF_PRINCIPLED' and nd.inputs['Emission Strength'].default_value>0:lightpass=True
  cage=e['name'].replace('_Lens','_Cage');cg=byname.get(cage)
  if cg:
   lo,hi=bb(cg);ll,hh=bb(o);contact=all(lo[j]<=hh[j]+.055 and ll[j]<=hi[j]+.055 for j in range(3))
  else:contact=False
 else:contact=False
 fixture.append({'name':e['name'],'emission':lightpass,'cage_contact':contact,'pass':bool(lightpass and contact)})
extra_ok=all(v['pass'] for arr in (attach,guards,mounts,fixture) for v in arr) and bool(attach and guards and mounts and fixture)
for role,v in results.items():
 if v['max_triangles']>17000 or v['brick_materials'] or v['bounds'][0][0]<-12.01 or v['bounds'][1][0]>12.01 or v['bounds'][0][1]<-24.01 or v['bounds'][1][1]>24.01:fails.append(role+' bounds/material/budget')

# Fresh actual FBX channel-role QA, independently decode PNG bits and recompute original source math.
root=p.parents[3]
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
channel_fails=[];channel_checks=[];allm={}
for role,oo in obs.items():
 for ob in oo:
  for ma in ob.data.materials:
   if ma and ma.node_tree:allm[role+'::'+ma.name]=ma
def canonical(n):return re.sub(r'\.\d{3}$','',n)
for name,expected in m['channel_contracts'].items():
 role,matname=name.split('::',1);ma=allm.get(name)
 if ma is None:
  cand=[v for k,v in allm.items() if k.startswith(role+'::') and canonical(v.name)==canonical(matname)]
  if len(cand)==1:ma=cand[0]
 if ma is None:channel_fails.append([name,'material missing']);continue
 pr=next((n for n in ma.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
 if not pr:channel_fails.append([name,'no Principled']);continue
 for key,exp in expected.items():
  sk=pr.inputs[key]
  if 'constant' in exp:
   val=exp['constant'];live=sk.default_value
   if sk.is_linked:channel_fails.append([name,key,'unexpected link'])
   elif key!='Normal':
    if isinstance(val,list):error=max(abs(a-c) for a,c in zip(val,live))
    else:error=abs(val-live)
    if error>1e-4:channel_fails.append([name,key,'scalar mismatch',val,str(live)])
   continue
  if not sk.links:channel_fails.append([name,key,'missing actual channel',exp]);continue
  lk=sk.links[0];nd=lk.from_node
  if key=='Normal':
   if nd.type!='NORMAL_MAP' or not nd.inputs['Color'].links or lk.from_socket.name!='Normal':channel_fails.append([name,key,'normal chain']);continue
   lk=nd.inputs['Color'].links[0];nd=lk.from_node
  if nd.type!='TEX_IMAGE' or not nd.image or lk.from_socket.name!=exp.get('source_socket','Color'):channel_fails.append([name,key,'incorrect linked node/socket',nd.type,lk.from_socket.name]);continue
  im=nd.image;path=Path(b.path.abspath(im.filepath)).resolve();rec0=files.get(path.name)
  ok=path.parent==p.resolve() and path.name==exp['file'] and rec0 and sha(path)==rec0['sha256'] and (key=='Alpha' or im.colorspace_settings.name==exp['colorspace'])
  channel_checks.append([name,key,path.name,im.colorspace_settings.name,bool(ok)])
  if not ok:channel_fails.append([name,key,'map path hash or colorspace',str(path),exp])
# Verify mathematical full-source RGB and ARM-derived maps from independently parsed raw PNG16.
def decode(path,cs):
 # Physical decoded rows remain top-first for explicit source-coordinate verification.
 a=path.read_bytes();assert a[:8]==b'\x89PNG\r\n\x1a\n';i=8;blob=b'';chunks=[];dims=None
 while i<len(a):
  n=int.from_bytes(a[i:i+4],'big');k=a[i+4:i+8];v=a[i+8:i+8+n];assert zlib.crc32(k+v)&0xffffffff==int.from_bytes(a[i+8+n:i+12+n],'big');chunks.append(k)
  if k==b'IHDR':
   dims=struct.unpack('>IIBBBBB',v);assert dims[2:]==(16,2,0,0,0);w,h=dims[:2]
  elif k==b'sRGB':assert v==b'\0'
  elif k==b'IDAT':blob+=v
  elif k==b'IEND':assert not v
  i+=n+12
 assert i==len(a) and dims and chunks==([b'IHDR',b'sRGB',b'IDAT',b'IEND'] if cs=='sRGB' else [b'IHDR',b'IDAT',b'IEND'])
 raw=zlib.decompress(blob);stride=6*w+1;assert len(raw)==stride*h and all(raw[j*stride]==0 for j in range(h))
 return np.frombuffer(b''.join(raw[j*stride+1:(j+1)*stride] for j in range(h)),dtype='>u2').reshape(h,w,3).astype(np.float64)/65535

math_checks=[]
for item in rec['derived_maps']:
 src=root/item['source'];dst=p/item['file'];ok=sha(src)==item['source_sha256'] and sha(dst)==item['sha256'];im=b.data.images.load(str(src),check_existing=False);im.colorspace_settings.name='Non-Color';a=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(a);a=a.reshape(im.size[1],im.size[0],4);b.data.images.remove(im)
 cs=item['colorspace'];act=decode(dst,cs);a=a[::-1] # independently derive TOP-first from actual original source pixels
 kind=item['derivation']
 if kind=='albedo':
  assert cs=='sRGB'
  rgb=a[:,:,:3];lin=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4);sat,val=item['grade'];target=val*(sat*lin+(1-sat)*lin.max(axis=-1,keepdims=True));actual=np.where(act<=.04045,act/12.92,((act+.055)/1.055)**2.4);expected_encoded=np.where(target<=.0031308,target*12.92,1.055*target**(1/2.4)-.055)
 else:
  assert cs=='Non-Color';target=np.repeat(a[:,:,(1 if kind=='roughness' else 2),None]*item['factor'],3,axis=2);actual=act;expected_encoded=target
 exact_codes=np.rint(expected_encoded.astype(np.float64)*65535)/65535
 code_error=float(np.max(abs(act-exact_codes)));err=float(np.max(abs(actual-target)));ok=ok and np.array_equal(act,exact_codes) and err<.00004
 im=b.data.images.load(str(dst),check_existing=False);im.colorspace_settings.name=cs;loaded=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(loaded);loaded=loaded.reshape(im.size[1],im.size[0],4);b.data.images.remove(im)
 assert loaded.shape==(*actual.shape[:2],4)
 berr=float(np.max(abs(loaded[:,:,:3]-actual[::-1])));alphaerr=float(np.max(abs(loaded[:,:,3]-1)));ok=ok and berr<.00004 and alphaerr<=1e-7
 math_checks.append({'file':item['file'],'physical_top_first_linear_error':err,'exact_uint16_codepoint_error':code_error,'blender_bottom_first_final_cs_error':berr,'implicit_alpha_error':alphaerr,'colorspace':cs,'pass':bool(ok)})
 if not ok:channel_fails.append(['derived math orientation/codes/reload',item['file'],err,code_error,berr,alphaerr])
# Partition union independently verify actual fresh FBX triangles against pre-export exact
# world source-corner position+UV keys and actual normals; no source triangle omitted.
assert sha(p/'SUBSTITUTED_TRIANGLES.json')==m['substituted_geometry_sha256']
partsrc=json.loads((p/'SUBSTITUTED_TRIANGLES.json').read_text());partition_checks=[]
def key(c):
 return tuple(round(v*1e5) for v in c[:3])+tuple(round(v*1e5) for v in c[3:5])
for name,source in partsrc.items():
 ob=byname.get(name)
 if not ob:channel_fails.append(['partition missing',name]);continue
 me=ob.data;me.calc_loop_triangles();u=me.uv_layers.active;N=ob.matrix_world.to_3x3().inverted().transposed();index=collections.defaultdict(list)
 for t in source:
  cc=sorted(t['corners'],key=key);k=(canonical(t['mat']),tuple(key(v) for v in cc));index[k].append(cc)
 missing=0;maxnorm=0
 for t in me.loop_triangles:
  cc=[]
  for vi,li in zip(t.vertices,t.loops):
   pt=ob.matrix_world@me.vertices[vi].co;uv=u.data[li].uv;nn=(N@me.corner_normals[li].vector).normalized();cc.append([*pt,*uv,*nn])
  cc=sorted(cc,key=key);k=(canonical(me.materials[t.material_index].name),tuple(key(v) for v in cc))
  if not index[k]:missing+=1;continue
  old=index[k].pop();maxnorm=max(maxnorm,max((Vector(a[5:])-Vector(c[5:])).length for a,c in zip(old,cc)))
 left=sum(len(v) for v in index.values());ok=not missing and not left and maxnorm<=.002 and len(me.loop_triangles)==len(source);partition_checks.append([name,len(source),len(me.loop_triangles),missing,left,maxnorm,ok])
 if not ok:channel_fails.append(['partition actual union',name,missing,left,maxnorm])
substitution=m['crate_substitution'];newobs=[byname.get(n) for n in substitution['objects']]
if not all(newobs):channel_fails.append(['missing actual replacement'])
else:
 pts=[o.matrix_world@v.co for o in newobs for v in o.data.vertices];alo=[min(v[i] for v in pts) for i in range(3)];ahi=[max(v[i] for v in pts) for i in range(3)]
 total=sum(len(o.data.loop_triangles) for o in newobs)
 if total!=6576 or abs(alo[2])>.005 or any(ahi[i]-alo[i]>substitution['old_measured_dimensions'][i]+.001 for i in range(3)):channel_fails.append(['replacement actual size or budget',total,alo,ahi])
 bearing_names={o.name for o in allob if o not in newobs};bearing_tree,bearing_names0=subset_tree(bearing_names)
 for fx,fy in [(0.5,0.5),(.2,.2),(.2,.8),(.8,.2),(.8,.8)]:
  xx=alo[0]+fx*(ahi[0]-alo[0]);yy=alo[1]+fy*(ahi[1]-alo[1]);pt,_,ii,_=bearing_tree.ray_cast(Vector((xx,yy,.10)),Vector((0,0,-1)),.20)
  if pt is None or abs(pt.z)>.04:channel_fails.append(['replacement actual ground support',xx,yy,str(pt)])
if sum(x['total_triangles'] for x in results.values())>500000:channel_fails.append(['aggregate triangle budget'])
if channel_fails:fails.append('strict material/partition/aggregate verification failed')
r={'mesh':results,'uv_degenerate_count':len(bad_uv),'uv_first':bad_uv[:75],'geometry_degenerate_count':len(bad_geometry),'geometry_first':bad_geometry[:75],'routes':records,'route_fails':fails,'tread_probes':1080,'tread_fail':steps,'door_count':len(m['doors']),'door_fail':doors,'cache_count':len(m['chest_slots']),'cache_fail':chests,'light_count':len(m['lights']),'light_fail':lights,'bindings':bound,'missing_core_or_donor_maps':missing_maps,'authored_attachment_probes':attach,'roof_guard_probes':guards,'new_support_probes':mounts,'fixture_contact_probes':fixture,'channel_failures':channel_fails,'channel_checks':channel_checks,'math_checks':math_checks,'partition_checks':partition_checks,'grade':'PASS' if extra_ok and not (bad_geometry or bad_uv or fails or steps or doors or chests or lights or missing_maps) else 'FAIL'}
(p/'QA_INDEPENDENT.json').write_text(json.dumps(r,indent=2))
print('INDEPENDENT',r['grade'],'mesh',results,'geometry_bad',len(bad_geometry),'uv_bad',len(bad_uv),'route_fails',fails,'tread_fail',len(steps),'door_fail',len(doors),'cache_fail',len(chests),'light_fail',len(lights),'missing_maps',missing_maps)
if r['grade']!='PASS':sys.exit(2)

print('Polish R2 exact extra checks',json.dumps({'attach_fail':sum(not x['pass'] for x in attach),'guard_fail':sum(not x['pass'] for x in guards),'mount_fail':sum(not x['pass'] for x in mounts),'fixture_fail':sum(not x['pass'] for x in fixture),'route_fails':fails,'geometry0':len(bad_geometry),'uv0':len(bad_uv),'grade':r['grade']}),flush=True)
if r['grade']!='PASS':raise RuntimeError('Original apartment polish exact QA FAIL; preserve raw receipt')
