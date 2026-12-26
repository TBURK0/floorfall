"""Static industrial dumpster/curbside refuse source, metre-scale, no Blender on import/proof.
Original modeled shell, two hinged lids, steel ribs, stationary casters, real source folded refuse.
No functionality, no real brand, no game/native admission.
"""
from pathlib import Path
import runpy,math,json,hashlib,itertools,struct,collections
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
ROOF=ROOT/'floorfall_cloud_r12_roof_service_cluster_R2B'/'roof_service_cluster_r2b.py'
REF=ROOT/'floorfall_cloud_r12_curb_refuse_source'
PINS={ROOF:'8017113f71e302ab94e36d4464514717c6d48d9931cb164d63fe54b17c8730ea',REF/'curb_refuse_source.py':'0433bfa2273b67e22cfeef247127294b014ae95eecd445870aa5349f929b91d7',REF/'PURE_SOURCE_RECEIPT.json':'a08d654e988b7480b9f46fa32f206850132cf8aef05138b2ae040e696ade8e0a',REF/'MANIFEST.json':'dd929a9656a8d80162b7a4b0bed0a6b0327088cf8cf151c9a82fa2e43200de20'}
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def helpers():
 for p,h in PINS.items():assert sha(p)==h,p
 return runpy.run_path(str(ROOF))
G=helpers();VADD=G['add'];SUB=G['sub'];MUL=G['mul'];DOT=G['dot'];CROSS=G['cross'];UNIT=G['unit'];NORM=G['norm'];BOX=G['box'];CYL=G['cylinder'];VALID=G['valid'];BBOX=G['bbox'];INTERIOR=G['interior']
def outline(x,y,c,z):
 return [(-x+c,-y,z),(x-c,-y,z),(x,-y+c,z),(x,y-c,z),(x-c,y,z),(-x+c,y,z),(-x,y-c,z),(-x,-y+c,z)]
def shell():
 # One closed hollow tapered plate tub: outer bottom, outer rim, inner rim, inner floor.
 rings=[outline(.746,.371,.038,.236),outline(.900,.465,.050,1.180),outline(.874,.439,.048,1.180),outline(.725,.350,.036,.268)]
 v=[p for r in rings for p in r];f=[tuple(reversed(range(8))),tuple(range(24,32))]
 for k in range(3):
  for i in range(8):
   j=(i+1)%8;f.append((8*k+i,8*k+j,8*(k+1)+j,8*(k+1)+i))
 return v,f
def lip():
 rings=[outline(.924,.489,.052,1.159),outline(.924,.489,.052,1.224),outline(.852,.417,.048,1.224),outline(.852,.417,.048,1.159)]
 v=[p for r in rings for p in r];f=[]
 for k in range(4):
  l=(k+1)%4
  for i in range(8):
   j=(i+1)%8;f.append((8*k+i,8*k+j,8*l+j,8*l+i))
 return v,f
def xprism(x0,x1,yz):
 return G['prism_x'](x0,x1,yz)
def rotate_lid(p,ang):
 x,y,z=p;cy,cz=.433,1.246;dy,dz=y-cy,z-cz
 return(x,cy+dy*math.cos(ang)+dz*math.sin(ang),cz-dy*math.sin(ang)+dz*math.cos(ang))
def transform(geom,fun):return([fun(p)for p in geom[0]],geom[1])
def front_y(z):return -.371-(.465-.371)*(z-.236)/(1.180-.236)
def side_x(z):return .746+(.900-.746)*(z-.236)/(1.180-.236)
def tapered_front_rib(x,z0,z1):
 # Stamped rectangular rib with skewed back seat following actual shell front plane.
 v,f=BOX((x-.041,-.030,z0),(x+.041,.011,z1));return ([(a,front_y(c)+b,c)for a,b,c in v],f)
def side_rib(sign,y,z0,z1):
 v,f=BOX((-.011,y-.035,z0),(.026,y+.035,z1));v=[(sign*(side_x(c)+a),b,c)for a,b,c in v]
 return(v,f if sign==1 else[tuple(reversed(q))for q in f])
def explicit(v,f):
 tris=[]
 for row in f:
  for j in range(1,len(row)-1):tris.append((row[0],row[j],row[j+1]))
 return tris
def generate():
 parts={};seats=[]
 def put(n,geom,role,parents=(),meta=None):
  assert n not in parts;v,f=geom;f=explicit(v,f);vol,tr=VALID(v,f);assert tr<=17000
  parts[n]={'v':v,'f':f,'role':role,'volume':vol,'triangles':tr,'bounds':BBOX(v),'uv_mode':'planar','meta':meta or {}}
  for p,w in parents:seats.append((n,p,w))
 def B(n,lo,hi,r,parents=()):put(n,BOX(lo,hi),r,parents)
 def C(n,a,b,radius,r,parents=(),N=24):put(n,CYL(a,b,radius,N),r,parents)
 host={'v':BOX((-1.34,-1.12,-.16),(1.86,.78,0))[0],'f':BOX((-1.34,-1.12,-.16),(1.86,.78,0))[1]}
 # Four stationary caster assemblies. Wheel rounded rolled tread with hexagonal hub, physical fork and cap.
 for i,(x,y)in enumerate(((-.62,-.27),(.62,-.27),(-.62,.27),(.62,.27))):
  z=.101
  t=G['lathe_x']([(x-.045,.079),(x-.040,.096),(x-.030,.105),(x+.030,.105),(x+.040,.096),(x+.045,.079)],y,z,40)
  put(f'Caster_{i}_rubber_tread',t,'rubber',(('GROUND',(x,y,-.002)),))
  C(f'Caster_{i}_static_axle',(x-.071,y,z),(x+.071,y,z),.020,'oxide',((f'Caster_{i}_rubber_tread',(x,y,z)),))
  for side in(-1,1):
   sx=x+side*.057
   B(f'Caster_{i}_fork_{side}',(sx-.011,y-.034,.081),(sx+.011,y+.034,.249),'hardware',((f'Caster_{i}_static_axle',(sx,y,z)),))
   C(f'Caster_{i}_hub_cap_{side}',(x+side*.039,y,z),(x+side*.062,y,z),.037,'hardware',((f'Caster_{i}_rubber_tread',(x+side*.042,y,z)),(f'Caster_{i}_fork_{side}',(x+side*.057,y,z))),N=12)
  B(f'Caster_{i}_mount_plate',(x-.091,y-.071,.222),(x+.091,y+.071,.258),'hardware',tuple((f'Caster_{i}_fork_{side}',(x+side*.057,y,.234))for side in(-1,1)))
 # Continuous tub floor seated over every caster mounting plate.
 put('Dumpster_hollow_tapered_steel_tub',shell(),'body',tuple((f'Caster_{i}_mount_plate',(x,y,.246))for i,(x,y)in enumerate(((-.62,-.27),(.62,-.27),(-.62,.27),(.62,.27)))))
 put('Dumpster_rolled_open_rim',lip(),'hardware',(('Dumpster_hollow_tapered_steel_tub',(0,-.455,1.171)),('Dumpster_hollow_tapered_steel_tub',(.892,0,1.171))))
 # Pressed front reinforcement ribs and side ribs; seated into actual tapered plate.
 for i,x in enumerate((-.63,-.33,0,.33,.63)):
  z0=.346+.018*(i%2);z1=1.09
  put(f'Front_pressed_rib_{i}',tapered_front_rib(x,z0,z1),'rib',(('Dumpster_hollow_tapered_steel_tub',(x,front_y(.72)+.006,.72)),))
 for side in(-1,1):
  for i,y in enumerate((-.245,.015,.255)):
   put(f'Side_pressed_rib_{side}_{i}',side_rib(side,y,.365+i*.012,1.073),'rib',(('Dumpster_hollow_tapered_steel_tub',(side*(side_x(.70)-.006),y,.70)),))
 # Front lifted handle: real two seated brackets + transverse rounded bar.
 for i,x in enumerate((-.22,.22)):
  put(f'Front_handle_mount_{i}',tapered_front_rib(x,.865,.933),'hardware',(('Dumpster_hollow_tapered_steel_tub',(x,front_y(.90)+.006,.90)),))
  C(f'Front_handle_stem_{i}',(x,front_y(.90)-.015,.90),(x,front_y(.90)-.115,.90),.018,'hardware',((f'Front_handle_mount_{i}',(x,front_y(.90)-.022,.90)),))
 C('Front_handle_rounded_bar',(-.238,front_y(.90)-.108,.90),(.238,front_y(.90)-.108,.90),.018,'hardware',tuple((f'Front_handle_stem_{i}',(x,front_y(.90)-.108,.90))for i,x in enumerate((-.22,.22))))
 # Small anonymous worn service placard, physically attached between surviving ribs.
 v,f=BOX((.055,-.013,.545),(.245,.009,.675));v=[(x,front_y(z)+y,z)for x,y,z in v]
 put('Front_faded_service_placard',(v,f),'label',(('Dumpster_hollow_tapered_steel_tub',(.15,front_y(.61)+.005,.61)),))
 for i,x in enumerate((.074,.226)):
  z=.655;C(f'Placard_old_fastener_{i}',(x,front_y(z)-.019,z),(x,front_y(z)-.009,z),.007,'oxide',(('Front_faded_service_placard',(x,front_y(z)-.011,z)),),N=12)
 # Two lids, one slightly ajar. Formed steel profile with visible sloping crowned top.
 for i,(x0,x1,ang)in enumerate(((-.897,-.020,0.),(.020,.897,math.radians(13.)))):
  center=(x0+x1)/2
  # CCW YZ profile (bottom front→bottom back→top back→top front).
  profile=[(-.485,1.213),(.432,1.232),(.455,1.255),(.388,1.279),(-.380,1.286),(-.488,1.253)]
  pts=transform(xprism(x0,x1,profile),lambda p:rotate_lid(p,ang))
  for k,x in enumerate((x0+.085,x1-.085)):
   B(f'Lid_{i}_hinge_bracket_{k}',(x-.039,.419,1.190),(x+.039,.480,1.259),'hardware',(('Dumpster_rolled_open_rim',(x,.455,1.209)),))
   C(f'Lid_{i}_hinge_pin_{k}',(x-.055,.433,1.246),(x+.055,.433,1.246),.022,'oxide',((f'Lid_{i}_hinge_bracket_{k}',(x,.444,1.246)),))
  parents=tuple((f'Lid_{i}_hinge_pin_{k}',rotate_lid((x,.427,1.246),ang))for k,x in enumerate((x0+.085,x1-.085)))
  if i==0:parents+=(('Dumpster_rolled_open_rim',(center,-.459,1.218)),)
  put(f'Lid_{i}_formed_panel',pts,'lid',parents,{'fixed_angle_deg':math.degrees(ang)})
  # Four longitudinal pressed ribs, follow real formed lid profile upper face with slight seated overlap.
  for j in range(4):
   x=x0+.12+j*(x1-x0-.24)/3
   geom=xprism(x-.020,x+.020,[(-.358,1.279),(.36,1.274),(.37,1.291),(-.35,1.304)])
   put(f'Lid_{i}_pressed_rib_{j}',transform(geom,lambda p:rotate_lid(p,ang)),'lidrib',((f'Lid_{i}_formed_panel',rotate_lid((x,0,1.280),ang)),))
 # Existing exact folded refuse source: two actual bags (body and genuine collar) and crushed carton.
 donor=runpy.run_path(str(REF/'curb_refuse_source.py'));meshes,receipt=donor['build']()
 assert json.loads(json.dumps(receipt))==json.loads((REF/'PURE_SOURCE_RECEIPT.json').read_text())
 for prefix,position in [('bag_A_heavy_creased',(1.04,-.33)),('bag_B_collapsed_black',(1.24,.13))]:
  group=[m for m in meshes if m.name in (prefix,prefix+'_gathered_tie')]
  body=group[0];bounds=BBOX(body.vertices);dx=position[0]-bounds[0][0];dy=position[1]-bounds[0][1]
  vv=lambda m:[(x+dx,y+dy,z-.003)for x,y,z in m.vertices]
  v=vv(body);bs=[p for p in v if abs(p[2]+.003)<1e-10];cx=sum(p[0]for p in bs)/len(bs);cy=sum(p[1]for p in bs)/len(bs)
  put('Refuse_'+prefix,(v,body.triangles),'bag_black'if 'B_'in prefix else'bag_green',(('GROUND',(cx,cy,-.0015)),),{'exact_source_mesh':body.name,'rigid_translation':[dx,dy,-.003],'source_role_assignments':body.roles})
  tie=group[1];vt=vv(tie)
  # Find a real volumetric intersection witness inside the exact paired collar/body, not an AABB stand-in.
  part=parts['Refuse_'+prefix];tp={'v':vt,'f':tie.triangles};found=None
  for a,b,c in G['triangles'](vt,tie.triangles):
   center=MUL(VADD(VADD(a,b),c),1/3);N=UNIT(CROSS(SUB(b,a),SUB(c,a)))
   for step in(.00045,.00075,.0012):
    w=SUB(center,MUL(N,step));ia,da=INTERIOR(w,tp);ib,db=INTERIOR(w,part)
    if ia and ib and min(da,db)>.00015:found=w;break
   if found:break
  assert found,prefix
  put('Refuse_'+tie.name,(vt,tie.triangles),'bag_tie',(('Refuse_'+prefix,found),),{'exact_source_mesh':tie.name,'rigid_translation':[dx,dy,-.003],'source_role_assignments':tie.roles})
 m=next(m for m in meshes if m.name=='crushed_carton_fold');b=BBOX(m.vertices);dx=1.03-b[0][0];dy=-.74-b[0][1];v=[(x+dx,y+dy,z-.0008)for x,y,z in m.vertices]
 # Exact flat front folded station rests on grade, source original thickness3.5mm.
 pv=[p for p in v if abs(p[2]+.0008)<1e-10];w=MUL(VADD(VADD(pv[0],pv[1]),pv[2]),1/3);w=(w[0],w[1],-.0004)
 put('Refuse_crushed_carton',(v,m.triangles),'cardboard',(('GROUND',w),),{'exact_source_mesh':m.name,'rigid_translation':[dx,dy,-.0008],'source_role_assignments':m.roles})
 return parts,seats,host
def f32(x):return struct.unpack('<f',struct.pack('<f',x))[0]
def plane_tri(v):
 a,b,c=v;N=UNIT(CROSS(SUB(b,a),SUB(c,a)));return N,DOT(a,N)
def area2(v):return sum(a[0]*b[1]-a[1]*b[0]for a,b in zip(v,v[1:]+v[:1]))/2
def intersect_area(A,B,N):
 # Convex polygon clipping in stable face plane.
 ref=(0,0,1)if abs(N[2])<.88 else(0,1,0);U=UNIT(CROSS(ref,N));V=CROSS(N,U)
 proj=lambda q:(DOT(q,U),DOT(q,V));a=[proj(q)for q in A];b=[proj(q)for q in B]
 if area2(a)<0:a.reverse()
 if area2(b)<0:b.reverse()
 def cr(p,q,r):return(q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
 for p,q in zip(b,b[1:]+b[:1]):
  old=a;a=[]
  for x,y in zip(old,old[1:]+old[:1]):
   dx,dy=cr(p,q,x),cr(p,q,y);ix=dx>=-1e-12;iy=dy>=-1e-12
   if ix:a.append(x)
   if ix!=iy:
    t=dx/(dx-dy);a.append((x[0]+t*(y[0]-x[0]),x[1]+t*(y[1]-x[1])))
  if len(a)<3:return 0.
 return abs(area2(a))
def coplanar(parts,as_f32=False):
 # Exact-ish bounded same-facing coplanar triangle intersection. AABB candidates first;
 # then same-directed normal/plane threshold; clip projected finite triangles.
 data={};alltri=0
 for name,p in parts.items():
  v=[tuple(f32(q)for q in x)for x in p['v']]if as_f32 else p['v'];rows=[]
  for f in p['f']:
   tri=tuple(v[i]for i in f);N,d=plane_tri(tri);rows.append((tri,N,d,BBOX(tri)));alltri+=1
  data[name]=(BBOX(v),rows)
 hits=[];pairs=0
 def overlap(a,b,tol=2e-6):return all(min(a[1][i],b[1][i])-max(a[0][i],b[0][i])>=-tol for i in range(3))
 for (a,(A,aa)),(b,(B,bb))in itertools.combinations(data.items(),2):
  if not overlap(A,B):continue
  for ta,na,da,ba in aa:
   for tb,nb,db,bc in bb:
    if DOT(na,nb)<1-1e-8 or abs(da-db)>2e-6 or not overlap(ba,bc):continue
    pairs+=1;area=intersect_area(ta,tb,na)
    if area>1e-8:hits.append((a,b,area))
 return {'triangles':alltri,'candidate_same_plane_triangle_pairs':pairs,'positive_same_facing_pairs':len(hits),'positive_same_facing_area_m2':sum(x[2]for x in hits),'hits':hits,'plane_tolerance_m':2e-6,'positive_area_tolerance_m2':1e-8}
def metric(p,f,period):return G['surface_uv'](p,f,period)
def proof():
 parts,seats,host=generate();source=G['source_maps']();hv={'v':host['v'],'f':explicit(host['v'],host['f'])}
 margins=[]
 for a,b,w in seats:
  A=parts[a];B=hv if b=='GROUND'else parts[b];ia,da=INTERIOR(w,A);ib,db=INTERIOR(w,B)
  assert ia and ib and min(da,db)>.0001,(a,b,w,ia,ib,da,db)
  margins.append(min(da,db))
 rooted={'GROUND'}
 while True:
  old=len(rooted);rooted.update(a for a,b,w in seats if b in rooted)
  if len(rooted)==old:break
 assert set(parts)<=rooted
 full={**parts,'GROUND':hv};p=coplanar(full);f=coplanar(full,True)
 assert not p['hits']and not f['hits'],(p['hits'][:20],f['hits'][:20])
 # True open cavity and ajar lid, source rays from above through actual right-front gap.
 ray=G['first_hit'];hits=[]
 for x in(.2,.45,.68):
  # horizontal ray from front below lifted lid; first shell above opening ruling at z1.31.
  q=ray(parts,(x,-.72,1.24),(0,1,0));assert q and q[0]>.90 and q[1]=='Lid_1_formed_panel';hits.append((x,q))
 for x in(-.2,-.45,-.68):
  q=ray(parts,(x,-.72,1.24),(0,1,0));assert q and q[0]<.30 and q[1]=='Lid_0_formed_panel';hits.append((x,q))
 # UV exact metric signed frame each explicit triangle.
 min_dot=1.;tr=0;maxerr=0.
 for n,p in parts.items():
  period=2. if p['role']in('body','rib','lid','lidrib','hardware','oxide','label')else 1.
  for i,face in enumerate(p['f']):
   uv,U,V,N=metric(p,i,period);a,b,c=(p['v'][j]for j in face);e1,e2=SUB(b,a),SUB(c,a);u,v=SUB(uv[1],uv[0]),SUB(uv[2],uv[0]);det=u[0]*v[1]-u[1]*v[0];assert det>1e-12
   T=MUL(SUB(MUL(e1,v[1]),MUL(e2,u[1])),1/det);B=MUL(SUB(MUL(e2,u[0]),MUL(e1,v[0])),1/det)
   min_dot=min(min_dot,DOT(UNIT(T),U),DOT(UNIT(B),V),DOT(CROSS(UNIT(T),UNIT(B)),N));maxerr=max(maxerr,NORM(SUB(T,MUL(U,period))),NORM(SUB(B,MUL(V,period))));tr+=1
 assert min_dot>1-1e-10 and maxerr<1e-7
 bounds=BBOX([v for p in parts.values()for v in p['v']])
 return {'state':'SOURCE_ONLY_STATIC_DUMPSTER_AND_REFUSE_NOT_RENDERED_NOT_NATIVE_NOT_AAA','source_sha256':sha(Path(__file__)),'exact_pins':{str(p.relative_to(ROOT)):v for p,v in PINS.items()},'source_maps':source,'parts':len(parts),'triangles':tr,'max_mesh_triangles':max(p['triangles']for p in parts.values()),'bounds_m':bounds,'part_records':{n:{k:v for k,v in p.items()if k not in('v','f')}for n,p in parts.items()},'source_seat_count':len(seats),'minimum_exact_positive_seat_radius_m':min(margins),'all_parts_rooted_ground':True,'source_seats':seats,'same_facing_source':coplanar(full),'same_facing_F32':f,'metric_signed_UV_min_dot':min_dot,'metric_derivative_max_error_m':maxerr,'source_ajar_lid_front_ray_observations':hits,'ground_sample_bounds_m':BBOX(host['v']),'all_source_meshes_closed_positive_signed_volume':True,'no_function_or_game_site_claim':True}
if __name__=='__main__':
 import sys
 assert sys.argv[1:]==['--proof'];print(json.dumps(proof(),indent=2,sort_keys=True))
