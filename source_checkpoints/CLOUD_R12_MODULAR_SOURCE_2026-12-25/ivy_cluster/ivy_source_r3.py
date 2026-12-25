"""Floorfall original modular climbing ivy geometry using exact CC0 atlas; source only."""
from pathlib import Path
from dataclasses import dataclass,field
import hashlib,json,zipfile,math,random,collections,struct,zlib
import numpy as np
P=Path(__file__).resolve().parent;ATLAS=P.parent/'floorfall_cloud_cc0_ivy_r12';MAN=ATLAS/'SOURCE_MANIFEST.json'
MAN_SHA='5fa7eea8d9bc7e52c1d273a281756348a574f23be5ebf4bc0382601c3b2cabfb'
def H(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def sha(b):return hashlib.sha256(b).hexdigest()
def decode_opacity_L8_png(data):
 # Actual original PNG L8 only. Strict signature/chunk CRC/IHDR, noninterlaced, all row filters.
 assert data[:8]==b'\x89PNG\r\n\x1a\n';p=8;idat=[];header=None;ended=False
 while p<len(data):
  size,kind=struct.unpack_from('>I4s',data,p);p+=8;chunk=data[p:p+size];p+=size;crc=struct.unpack_from('>I',data,p)[0];p+=4
  assert len(chunk)==size and (zlib.crc32(kind+chunk)&0xffffffff)==crc
  if kind==b'IHDR':
   assert header is None and size==13;header=struct.unpack('>IIBBBBB',chunk);assert header==(2048,2048,8,0,0,0,0)
  elif kind==b'IDAT':assert header is not None;idat.append(chunk)
  elif kind==b'IEND':assert size==0 and p==len(data);ended=True;break
  else:assert kind not in (b'PLTE',b'tRNS')
 assert ended and header and idat
 stream=zlib.decompressobj();raw=stream.decompress(b''.join(idat))+stream.flush();assert stream.eof and not stream.unused_data and not stream.unconsumed_tail and len(raw)==2048*(2048+1)
 w=h=2048;result=bytearray(w*h);prior=bytearray(w)
 for y in range(h):
  o=y*(w+1);kind=raw[o];row=bytearray(raw[o+1:o+w+1]);assert 0<=kind<=4
  for x in range(w):
   a=row[x-1]if x else 0;b=prior[x];c=prior[x-1]if x else 0
   if kind==0:q=0
   elif kind==1:q=a
   elif kind==2:q=b
   elif kind==3:q=(a+b)//2
   else:
    t=a+b-c;pa=abs(t-a);pb=abs(t-b);pc=abs(t-c);q=a if pa<=pb and pa<=pc else b if pb<=pc else c
   row[x]=(row[x]+q)&255
  result[y*w:(y+1)*w]=row;prior=row
 return np.frombuffer(result,dtype=np.uint8).reshape(h,w)
def atlas():
 assert H(MAN)==MAN_SHA
 m=json.loads(MAN.read_bytes());archive=ATLAS/m['archive']['path'];assert H(archive)==m['archive']['sha256']and archive.stat().st_size==m['archive']['bytes']
 paths={r['path']:r for r in m['members']};needed={r:'LeafSet029_2K-PNG_'+r+'.png'for r in ['Color','NormalGL','Roughness','Opacity']}
 with zipfile.ZipFile(archive)as z:
  assert z.testzip()is None
  info={}
  for r,n in needed.items():
   b=z.read(n);p=paths[n];assert len(b)==p['bytes']and sha(b)==p['sha256']
   info[r]={'archive_member':n,'sha256':p['sha256'],'bytes':p['bytes'],'width':p['width'],'height':p['height'],'bit_depth':p['png_channel_bit_depth'],'color_type':p['png_color_type']}
  opacity=decode_opacity_L8_png(z.read(needed['Opacity']));assert opacity.shape==(2048,2048)and opacity.dtype==np.uint8
 mask=opacity>=128
 # Petiole centers observed against the original source preview; validate exact inside-mask pixel.
 manual=[(157,357),(1547,341),(779,341),(1512,1019),(747,1024),(179,1019),(128,1717),(883,1723),(1603,1696)]
 boxes=m['alpha_analysis']['components_min_256_pixels'];assert len(boxes)==9
 regs=[]
 for i,(q,(x,y))in enumerate(zip(boxes,manual)):
  a,b,c,d=q['xyxy'];assert int(mask[b:d,a:c].sum())==q['pixel_count']
  x0,y0,x1,y1=a-4,b-4,c+4,d+4;assert 0<=x0<x1<=2048 and 0<=y0<y1<=2048
  assert int(mask[y0:y1,x0:x1].sum())==q['pixel_count'] # 4px bleed room includes only this leaf
  # nearest opaque petiole pixel within 24px, then 4px inward toward visible midrib if valid.
  loc=np.argwhere(mask[max(y-24,b):min(y+25,d),max(x-24,a):min(x+25,c)])
  assert len(loc);loc+=np.array([max(y-24,b),max(x-24,a)])
  pick=min(loc,key=lambda p:(int(p[0])-y)**2+(int(p[1])-x)**2);ay,ax=map(int,pick)
  if ax+4<c and opacity[ay,ax+4]>=128:ax+=4
  assert opacity[ay,ax]>=128 and a<=ax<c and b<=ay<d
  regs.append({'id':i,'bbox_xyxy_exclusive':[a,b,c,d],'padded_bbox_xyxy_exclusive':[x0,y0,x1,y1],'actual_mask_pixel_count':q['pixel_count'],'petiole_observed_px':[x,y],'actual_petiole_anchor_px':[ax,ay],'actual_anchor_alpha8':int(opacity[ay,ax]),'crop_contains_only_this_mask':True,'nominal_leaf_dimensions_m':[(c-a)*.25/2048,(d-b)*.25/2048]})
 assert sum(x['actual_mask_pixel_count']for x in regs)==int(mask.sum())
 return regs,info,{'manifest_sha256':H(MAN),'archive_sha256':H(archive),'actual_mask_pixels':int(mask.sum()),'actual_mask_coverage':float(mask.mean()),'alpha_threshold_8bit':128,'UV_origin':'PNG top-left to Blender lower-left; u=x/2048, v=1-y/2048','color_alpha_not_used':True,'decoder':'stdlib strict L8 PNG CRC and filters 0–4; NumPy view only'}
@dataclass
class Mesh:
 name:str
 vertices:list
 triangles:list
 uv:list
 role:str
 attachment:dict=field(default_factory=dict)
def A(a):return np.asarray(a,dtype=float)
def unit(a):
 a=A(a);n=np.linalg.norm(a);assert n>1e-10;return a/n
def bb(V):
 v=A(V);return [v.min(0).tolist(),v.max(0).tolist()]
def tube(name,pts,radii,role,attach,n=8):
 pts=A(pts);assert len(pts)==len(radii)>=2 and min(radii)>0;v=[]
 for i,(p,r)in enumerate(zip(pts,radii)):
  t=unit(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)])
  ref=A((0,1,0))
  if abs(t@ref)>.94:ref=A((1,0,0))
  u=unit(np.cross(ref,t));w=np.cross(t,u)
  for j in range(n):
   ang=2*math.pi*j/n;v.append(tuple(p+r*(u*math.cos(ang)+w*math.sin(ang))))
 # closed cone sections. Cross-section u×w aligns t, outward caps.
 F=[]
 for j in range(1,n-1):F.append((0,j+1,j))
 for i in range(len(pts)-1):
  for j in range(n):
   k=(j+1)%n;a=i*n;b=(i+1)*n;F.extend(((a+j,a+k,b+k),(a+j,b+k,b+j)))
 j=(len(pts)-1)*n
 for k in range(1,n-1):F.append((j,j+k,j+k+1))
 # Metric source UV triangle charts for wood only, future bake.
 uv=[]
 for f in F:
  a,b,c=A([v[i]for i in f]);u=unit(b-a);w=np.cross(unit(np.cross(b-a,c-a)),u);uv.append([(float((q-a)@u/.12),float((q-a)@w/.12))for q in (a,b,c)])
 return Mesh(name,v,F,uv,role,dict(attach,source_centerline_points_m=pts.tolist(),source_radii_m=list(radii)))
def leaf(name,anchor,dirn,normal_hint,region,size,curve,gravity,attach):
 # UV pixel center anchor is actual opaque petiole in atlas. The card grid contains this vertex exactly.
 anchor=A(anchor);u=unit(dirn);N=unit(A(normal_hint)-u*(A(normal_hint)@u));w=unit(np.cross(N,u));N=np.cross(u,w)
 x0,y0,x1,y1=region['padded_bbox_xyxy_exclusive'];ax,ay=region['actual_petiole_anchor_px'];ax+=.5;ay+=.5
 # UV crop uses pixel edge coords, size relative true silhouette (not padded blank region).
 a,b,c,d=region['bbox_xyxy_exclusive'];scale=size/max(c-a,d-b)
 xs=sorted(set([float(x0),float(x1),ax,(x0+x1)/2,(ax+x1)/2]))
 ys=sorted(set([float(y0),float(y1),ay,(y0+y1)/2,(ay+y0)/2]),reverse=True)
 V=[];UV=[]
 for y in ys:
  for x in xs:
   X=(x-ax)*scale;Y=(ay-y)*scale
   # Gentle nonplanar leaf curl and gravity taper; root remains exact.
   bend=curve*((x-ax)/max(1,x1-x0))**2+curve*.42*((y-ay)/max(1,y1-y0))**2
   sag=gravity*max(0,(x-ax)/max(1,x1-x0))**2
   V.append(tuple(anchor+u*X+w*Y+N*bend+A((0,0,-sag))));UV.append((x/2048,1-y/2048))
 nx=len(xs);ny=len(ys);F=[]
 for j in range(ny-1):
  for i in range(nx-1):
   a=j*nx+i;b=a+1;c=a+nx+1;d=a+nx;F.extend(((a,b,c),(a,c,d)))
 idx=ys.index(ay)*nx+xs.index(ax);assert np.array_equal(A(V[idx]),anchor)
 return Mesh(name,V,F,[[UV[i]for i in f]for f in F],'ivy_leaf_atlas',dict(attach,atlas_region=region['id'],exact_card_anchor_vertex=idx,actual_mask_anchor_px=region['actual_petiole_anchor_px'],uv_anchor=[ax/2048,1-ay/2048],nominal_max_leaf_dimension_m=size,thin_double_sided_alpha_surface=True))
def build_variant(kind,regions,seed):
 rng=random.Random(seed);M=[];sign=1 if kind=='base_crack_climber'else -1
 # Local wall plane y=0, positive y wall interior, z=0 root datum.
 Hgt=1.62 if sign==1 else 1.34
 main=[(0,.009,0),(.025,-.021,sign*.105),(-.03,-.028,sign*.23),(-.055,-.032,sign*.40),(.005,-.044,sign*.58),(.07,-.055,sign*.76),(.04,-.046,sign*.94),(-.025,-.039,sign*1.11),(.018,-.063,sign*1.28),(.095,-.078,sign*1.46),(.062,-.089,sign*Hgt)]
 # For hanging branch, actual same anchored source but gravity direction stays world -Z.
 main=[tuple(A(q))for q in main]
 rad=[.009,.008,.0075,.0068,.0062,.0056,.0051,.0045,.0038,.0032,.0023]
 root='ivy_'+kind+'_main'
 M.append(tube(root,main,rad,'ivy_woody_stem',{'type':'actual_source_root_crosses_nominal_wall_plane','embedded_center_m':main[0],'wall_plane_y_m':0,'root_kind':kind}))
 # Aerial root grippers rooted at exact main nodes, embed nominal 4 mm into damp host.
 for i in (2,4,6,8):
  p=A(main[i]);q=(p[0]+(.026 if i%4 else -.021),.004,p[2]-.018)
  mid=(p[0]+(.008 if i%4 else -.008),p[1]*.45,p[2]-.012)
  M.append(tube(f'{root}_wall_root_{i}',[p,mid,q],[.0026,.0020,.0012],'ivy_aerial_root',{'type':'root_starts_exact_parent_node_and_crosses_nominal_wall','parent':root,'node':i,'parent_center':p.tolist(),'embedded_tip':list(q)}))
 for i in range(2,10):
  p=A(main[i]);sg=-1 if i%2==0 else 1
  # Alternating but nonuniform density/length. Smaller low branch under canopy, a few trailing leaves.
  reach=[.21,.29,.35,.23,.31,.38,.26,.19][i-2]*(.92 if sign<0 else 1.)
  dz=sign*(.065+(.04 if i%3 else -.03))-.07*(i%2)
  path=[p,p+A((sg*reach*.34,-.010,dz*.44)),p+A((sg*reach*.68,-.025,dz*.72-.023)),p+A((sg*reach,-.042,dz-.045))]
  bid=f'{root}_branch_{i}';M.append(tube(bid,path,[rad[i]*.67,rad[i]*.53,rad[i]*.38,.0014],'ivy_woody_stem',{'type':'branch_centerline_starts_at_actual_parent_node','parent':root,'node':i,'center_m':p.tolist(),'parent_radius_m':rad[i],'branch_radius_m':rad[i]*.67}))
  # Real short petioles are connected branch centerline nodes; leaves face out in a distributed spray.
  for j in (1,2,3):
   bp=A(path[j]);fan=(-1 if (i+j)%2 else 1);length=.022+.014*rng.random()
   petdir=unit((sg*(.55 if j==3 else .32),-.33,fan*.65-.18))
   anchor=bp+petdir*length
   pid=f'{bid}_petiole_{j}'
   M.append(tube(pid,[bp,bp+petdir*length*.53,anchor],[.00165,.00125,.00085],'ivy_petiole',{'type':'petiole_starts_exact_branch_node','parent':bid,'node':j,'center_m':bp.tolist(),'tip_m':anchor.tolist()}))
   dirn=unit((sg*(.57+.3*rng.random()),-.12-.20*rng.random(),fan*(.22+.29*rng.random())-.18))
   hint=unit((rng.uniform(-.27,.27),-1.,rng.uniform(-.35,.37)))
   # Source atlas real measured dimensions. Darker damaged regions mainly lower/outer tips.
   rid=(7 if i in (2,3)and j==3 else 8 if i==8 and j==2 else (i*3+j*2+seed)%7)
   size=.050+.028*rng.random()
   M.append(leaf(f'{bid}_leaf_{j}',anchor,dirn,hint,regions[rid],size,.0035+.0025*rng.random(),.0025+.0025*rng.random(),{'type':'leaf_card_has_exact_opaque_petiole_vertex','parent':pid,'anchor_m':anchor.tolist()}))
 return M
def audit(m):
 V=A(m.vertices);F=np.asarray(m.triangles,int);U=A(m.uv)
 t=V[F];normal=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);area=np.linalg.norm(normal,axis=1)/2
 uv=(U[:,1,0]-U[:,0,0])*(U[:,2,1]-U[:,0,1])-(U[:,1,1]-U[:,0,1])*(U[:,2,0]-U[:,0,0])
 assert np.isfinite(V).all()and len(F)<=17000 and area.min()>1e-12 and np.min(abs(uv))>1e-12
 q={'vertices':len(V),'triangles':len(F),'bounds_m':bb(V),'min_triangle_area_m2':float(area.min()),'min_UV_area':float(np.min(abs(uv))*.5),'geometry_UV_sha256':sha(json.dumps([m.vertices,m.triangles,m.uv],separators=(',',':')).encode())}
 if m.role=='ivy_leaf_atlas':
  assert np.min(uv)>0 # actual ordered tangent UV, same winding, NormalGL
  tangent=((t[:,1]-t[:,0])*(U[:,2,1]-U[:,0,1])[:,None]-(t[:,2]-t[:,0])*(U[:,1,1]-U[:,0,1])[:,None])/uv[:,None]
  bitan=(-(t[:,1]-t[:,0])*(U[:,2,0]-U[:,0,0])[:,None]+(t[:,2]-t[:,0])*(U[:,1,0]-U[:,0,0])[:,None])/uv[:,None]
  d=np.einsum('ij,ij->i',np.cross(tangent,bitan),normal);assert d.min()>0
  assert np.array_equal(V[m.attachment['exact_card_anchor_vertex']],A(m.attachment['anchor_m']))
  assert .05<=m.attachment['nominal_max_leaf_dimension_m']<=.08
  q.update({'thin_two_sided_alpha_surface':True,'positive_tangent_UV_handedness':True,'actual_anchor_vertex_equals_petiole_tip':True})
 else:
  edges=collections.defaultdict(list)
  for f in F:
   for a,b in zip(f,np.roll(f,-1)):edges[tuple(sorted((int(a),int(b))))].append((int(a),int(b)))
  assert all(len(x)==2 and x[0]==x[1][::-1]for x in edges.values()),m.name
  vol=float(np.sum(np.einsum('ij,ij->i',t[:,0],np.cross(t[:,1],t[:,2])))/6);assert vol>1e-12,(m.name,vol)
  q.update({'closed_oriented_manifold':True,'signed_volume_m3':vol})
 return q
def build():
 regions,deps,atlasproof=atlas();variants={}
 for kind,seed in [('base_crack_climber',41),('parapet_hanging_drape',77)]:
  M=build_variant(kind,regions,seed);by={m.name:m for m in M};checks={m.name:audit(m)for m in M};assert len(by)==len(M)
  root=[m for m in M if 'parent'not in m.attachment];assert len(root)==1 and root[0].attachment['embedded_center_m'][1]>0
  contacts=[]
  for m in M:
   if m.role!='ivy_leaf_atlas':
    assert np.linalg.norm(A(m.vertices[:8]).mean(0)-A(m.attachment['source_centerline_points_m'][0]))<1e-12
   if 'parent'in m.attachment:
    parent=by[m.attachment['parent']];pp=parent.attachment['source_centerline_points_m']
    if m.role=='ivy_leaf_atlas':
     assert np.array_equal(A(m.attachment['anchor_m']),A(pp[-1]))
     contacts.append({'child':m.name,'parent':parent.name,'actual_source_centerline_endpoint_exact_leaf_anchor':True})
    else:
     node=m.attachment['node'];assert np.array_equal(A(m.attachment['source_centerline_points_m'][0]),A(pp[node]))
     assert m.attachment['source_radii_m'][0]>0 and parent.attachment['source_radii_m'][node]>0
     contacts.append({'child':m.name,'parent':parent.name,'exact_source_centerline_node':node,'child_radius_m':m.attachment['source_radii_m'][0],'parent_radius_m':parent.attachment['source_radii_m'][node]})
  assert len(contacts)==len(M)-1
  assert max(q[1]for m in M if m.role=='ivy_leaf_atlas'for q in m.vertices)<0
  extent=bb([v for m in M for v in m.vertices]);max_out=-extent[0][1]
  assert max_out<.445 and 1.26-max_out>=.78
  wall_roots=[m for m in M if m.attachment['type']=='root_starts_exact_parent_node_and_crosses_nominal_wall'];assert len(wall_roots)==4 and all(m.attachment['embedded_tip'][1]>0 for m in wall_roots)
  leaves=[m for m in M if m.role=='ivy_leaf_atlas'];assert len(leaves)==24
  variants[kind]=(M,{'mesh_count':len(M),'triangle_count':sum(q['triangles']for q in checks.values()),'max_triangles_per_chunk':max(q['triangles']for q in checks.values()),'leaf_count':len(leaves),'extent_m':extent,'wall_root_tip_count':len(wall_roots),'nominal_max_outward_m':max_out,'nominal_clear_walkway_m':1.26-max_out,'required_root_world_height_for_hanging_m':max(0,-extent[0][2]),'geometry':checks,'actual_source_centerline_attachment_witnesses':contacts,'all_leaves_strictly_outside_nominal_wall':True,'attachments':{m.name:m.attachment for m in M},'host_plane_contact_scope':'Analytic anchored root/branches relative local wall plane; actual host mesh contacts, continuous curve overlap and occlusion need native validation.'})
 receipt={'state':'ACTUAL_CC0_ATLAS_ORIGINAL_PURE_SOURCE_IVY_NOT_NATIVE_NOT_ART','atlas':atlasproof,'exact_material_dependencies':deps,'actual_nine_leaf_regions':regions,'variants':{k:v[1]for k,v in variants.items()},'source_host_contract':{'local_wall_plane_y_m':0,'inside_wall_positive_y':True,'walkway_clear_envelope_y_m':[-1.26,-.445],'minimum_body_clear_m':.78,'root_kind':'crack base or actual parapet soil/damp niche; verify actual host before placing','no_collision_vegetation_source_intent':True},'no_Blender_or_render':True}
 return variants,receipt
def rotate_180_variant(meshes,source_receipt):
 import copy
 out=copy.deepcopy(meshes)
 def rot(q):return [-float(q[0]),-float(q[1]),float(q[2])]
 for m in out:
  m.vertices=[tuple(rot(q))for q in m.vertices]
  for k in ('embedded_center_m','parent_center','embedded_tip','center_m','tip_m','anchor_m'):
   if k in m.attachment:m.attachment[k]=rot(m.attachment[k])
  if 'source_centerline_points_m'in m.attachment:m.attachment['source_centerline_points_m']=[rot(q)for q in m.attachment['source_centerline_points_m']]
  if 'wall_plane_y_m'in m.attachment:assert m.attachment['wall_plane_y_m']==0
 # Proper rotation diag(-1,-1,1): determinant +1; no mirror UV or normal sign inversion.
 T=np.diag([-1.,-1.,1.]);assert np.linalg.det(T)==1
 by={m.name:m for m in out};checks={m.name:audit(m)for m in out};contacts=[]
 for old,m in zip(meshes,out):
  assert m.name==old.name and m.triangles==old.triangles and m.uv==old.uv and m.role==old.role
  assert np.array_equal(A(m.vertices),A(old.vertices)@T)
  if 'parent'in m.attachment:
   parent=by[m.attachment['parent']];pp=parent.attachment['source_centerline_points_m']
   if m.role=='ivy_leaf_atlas':
    assert np.array_equal(A(m.attachment['anchor_m']),A(pp[-1]));contacts.append([m.name,parent.name,'exact endpoint'])
   else:
    i=m.attachment['node'];assert np.array_equal(A(m.attachment['source_centerline_points_m'][0]),A(pp[i]));contacts.append([m.name,parent.name,i])
 root=[m for m in out if 'parent'not in m.attachment];assert len(root)==1 and root[0].attachment['embedded_center_m'][1]<0
 roots=[m for m in out if m.attachment['type']=='root_starts_exact_parent_node_and_crosses_nominal_wall'];assert len(roots)==4 and all(m.attachment['embedded_tip'][1]<0 for m in roots)
 assert min(q[1]for m in out if m.role=='ivy_leaf_atlas'for q in m.vertices)>0 and len(contacts)==len(out)-1
 ex=bb([q for m in out for q in m.vertices]);clear=1.26-ex[1][1]
 assert ex[1][1]<.445 and clear>=.78
 assert abs(clear-source_receipt['nominal_clear_walkway_m'])<1e-12
 return out,{'orientation':'rigid 180deg around local Z, exterior positive Y and wall interior negative Y','proper_rotation_determinant':1.,'all_indices_UVs_roles_unchanged':True,'exact_rotated_vertices':True,'max_outward_m':ex[1][1],'nominal_clear_walkway_m':clear,'extent_m':ex,'all_leaves_outside_rotated_nominal_host':True,'all_centerline_attachment_witnesses':contacts,'geometry':checks}
if __name__=='__main__':
 variants,r=build()
 prior=json.loads((P/'PURE_SOURCE_IVY_R2_RECEIPT.json').read_bytes())
 assert r['actual_nine_leaf_regions']==prior['actual_nine_leaf_regions'] and r['exact_material_dependencies']==prior['exact_material_dependencies']
 for k,v in r['variants'].items():assert json.loads(json.dumps(v))==prior['variants'][k],k
 r['identical_R2_geometry_UV_anchors_proven']=True
 r['R2_source_receipt_sha256']=H(P/'PURE_SOURCE_IVY_R2_RECEIPT.json')
 r['optional_rigid_rotated_variants']={k:rotate_180_variant(v[0],v[1])[1]for k,v in variants.items()}
 p=P/'PURE_SOURCE_IVY_R3_RECEIPT.json';assert not p.exists();p.write_text(json.dumps(r,indent=2))
 print({k:{x:v[1][x]for x in ['mesh_count','triangle_count','leaf_count','nominal_clear_walkway_m']}for k,v in variants.items()})
