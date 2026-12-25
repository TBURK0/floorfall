"""Photo-directed upper industrial utility gantry, exact E1E host source only.
Not walkable gameplay access, not structural engineering, not native or actual render.
"""
from pathlib import Path
import ast,hashlib,json,math,random
import numpy as np
HERE=Path(__file__).resolve().parent
E=HERE.parent/'floorfall_cloud_r12_facade_E1E'
SRC=E/'build_facade_E1E.py';FRAME=E/'street_eye.png'
SRC_H='4d03d7b5adc04477dfc9943bcdfc171e3ceadc36b5352859fc4539def4674981'
FRAME_H='7eb7b864b676d68fd4a7255e1e959167dd13d44a763fc607995e8966e2fc3ccc'
A=np.array((18.17,-5.25,9.04)); B=np.array((15.85,.45,9.27));AX=B-A
FACE=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
SIGNS=np.array([(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)],float)
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def unit(v):
 v=np.asarray(v,float);return v/np.linalg.norm(v)
def pos(t,x=0,h=0):return A+t*AX+np.array((x,0,h))
def obj(n,c,R,half,role,kind='bridge'):
 c=np.asarray(c,float);R=np.asarray(R,float);half=np.asarray(half,float)
 assert np.min(half)>0 and np.max(np.abs(R.T@R-np.eye(3)))<1e-10 and np.linalg.det(R)>0
 v=c+(SIGNS*half)@R.T
 return dict(n=n,c=c,R=R,h=half,v=v,lo=v.min(0),hi=v.max(0),role=role,kind=kind)
def axis_box(n,c,d,role,kind='bridge'):return obj(n,c,np.eye(3),np.asarray(d)/2,role,kind)
def beam(n,a,b,width,height,role,ext=.009):
 a,b=np.asarray(a),np.asarray(b);u=unit(b-a);ref=np.array((0,0,1.))if abs(u[2])<.94 else np.array((1.,0,0));v=unit(np.cross(ref,u));w=np.cross(u,v)
 return obj(n,(a+b)/2,np.stack((u,v,w),axis=1),((np.linalg.norm(b-a)/2+ext),width/2,height/2),role)
def overlap(a,b):
 # Exact 15-axis OBB SAT, strict positive volume beyond numerical contact tolerance.
 if np.any(np.minimum(a['hi'],b['hi'])-np.maximum(a['lo'],b['lo'])<=1e-7):return None
 d=b['c']-a['c'];axes=[*a['R'].T,*b['R'].T]+[np.cross(u,v)for u in a['R'].T for v in b['R'].T]
 least=1e10
 for x in axes:
  mag=np.linalg.norm(x)
  if mag<1e-10:continue
  x=x/mag;ra=np.sum(a['h']*np.abs(a['R'].T@x));rb=np.sum(b['h']*np.abs(b['R'].T@x))
  sep=ra+rb-abs(np.dot(d,x))
  if sep<=1e-7:return None
  least=min(least,sep)
 return float(least)
def host_source():
 assert sha(SRC)==SRC_H and sha(FRAME)==FRAME_H
 tree=ast.parse(SRC.read_text());fn=next(x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name=='bank')
 boxes=[];pipes=[]
 def box(n,c,d,m,*args):boxes.append(axis_box(n,c,d,m,'existing'));return None
 def bounds(n,x0,x1,y0,y1,z0,z1,m,*args):return box(n,((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(x1-x0,y1-y0,z1-z0),m)
 def cyl(n,a,b,r,m,*args):pipes.append((n,np.array(a),np.array(b),r))
 env=dict(box=box,bounds=bounds,cyl=cyl,math=math,random=random,**{k:k for k in 'C C2 context SS detail S P D RUST service GL'.split()})
 exec(compile(ast.Module(body=[fn],type_ignores=[]),str(SRC),'exec'),env)
 for node in tree.body:
  call=node.value if isinstance(node,(ast.Expr,ast.Assign))else None
  if isinstance(call,ast.Call)and isinstance(call.func,ast.Name)and call.func.id=='bank':
   exec(compile(ast.Module(body=[node],type_ignores=[]),str(SRC),'exec'),env)
 # Source cables are explicitly parameter-derived; conservative sweep bound.
 wire=next(x for x in tree.body if isinstance(x,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='deep_wire_routes'for t in x.targets))
 routes=ast.literal_eval(wire.value)
 for xx,yn,ys,z0,z1 in routes:
  for j,rr in enumerate((.009,.006,.013)):
   pts=[]
   for i in range(23):
    t=i/22;pts.append(np.array((xx+.04*j,(yn-.10)*(1-t)+(ys+.10)*t,z0*(1-t)+z1*t+.032*j-(.38+.12*j)*4*t*(1-t))))
   pipes.extend(('deep cable',a,b,rr)for a,b in zip(pts,pts[1:]))
 return boxes,pipes
def assembly():
 M=[]
 def add(n,t0,t1,s,h,w,hh,role='S',ext=.009):M.append(beam(n,pos(t0,s,h),pos(t1,s,h),w,hh,role,ext))
 def local(n,a,b,w,h,role='S',ext=.012):M.append(beam(n,pos(*a),pos(*b),w,h,role,ext))
 # Paired actual girders enter continuous cast floor bands at both ends; deck not a gameplay route.
 for side,x in enumerate((-.56,.56)):
  add('Main seated lower chord '+str(side),-.027,1.027,x,-.08,.14,.14,'S')
  add('Upper weather frame chord '+str(side),.075,.925,x,1.73,.09,.09,'SS')
  for i,t in enumerate((.075,.28,.53,.73,.925)):
   local(f'Actual vertical side frame {side}.{i}',(t,x,-.05),(t,x,1.73),.075,.075,'SS')
  for i,(a,b) in enumerate(zip((.075,.28,.53,.73),(.28,.53,.73,.925))):
   z0,z1=(-.04,1.73)if (i+side)%2==0 else (1.73,-.04)
   local(f'Side alternating truss diagonal {side}.{i}',(a,x,z0),(b,x,z1),.066,.066,'S')
 add('Continuous old service deck',.012,.988,0,.005,1.23,.115,'SS',.015)
 for i,t in enumerate((.075,.28,.53,.73,.925)):
  local(f'Floor transverse physical frame {i}',(t,-.56,-.075),(t,.56,-.075),.11,.10,'S')
  local(f'Upper transverse physical frame {i}',(t,-.56,1.73),(t,.56,1.73),.09,.085,'SS')
 # Selective corrugated replacement roof, genuine open-sided truss silhouette.
 add('Offset roof weather shield A',.28,.53,0,1.79,1.30,.08,'P')
 add('Offset roof weather shield B',.53,.925,0,1.79,1.30,.08,'SS')
 for i,t in enumerate((.32,.39,.46,.57,.65,.76,.84)):
  local(f'Folded raised roof seam {i}',(t,-.63,1.836),(t,.63,1.836),.045,.045,'SS')
 # One partial side sheet rather than uniform cladding. Fastened to actual vertical frames.
 add('Recovered dark weather side shield',.28,.53,-.56,.86,.045,1.25,'P')
 add('Short lower repair plate after old sheet loss',.53,.73,-.56,.36,.050,.52,'RUST')
 # Real mounted utilitarian trunk under shelter, restrained, no emitter.
 add('Upper service conduit carrier',.28,.925,.22,1.67,.13,.12,'SS')
 add('Second underslung narrow conduit carrier',.28,.925,-.16,1.67,.075,.075,'S')
 # Braced host plates on actual solid source piers, nearest existing bay had no authored opening.
 south=(18.17,-5.25+.030,8.35);north=(15.85,.45-.030,8.55)
 M.append(axis_box('South recessed pier bearing plate',south,(.21,.12,.30),'S'))
 M.append(axis_box('North recessed pier bearing plate',north,(.21,.12,.30),'S'))
 for side,x in enumerate((-.56,.56)):
  M.append(beam('South actual fan bracket '+str(side),south,pos(.15,x,-.08),.094,.094,'S',.02))
  M.append(beam('North actual fan bracket '+str(side),north,pos(.85,x,-.08),.094,.094,'S',.02))
 return M
def segment_box_distance_lower(a,b,q):
 # Sample centerline distance to an OBB with rigorous Lipschitz lower bound.
 length=np.linalg.norm(b-a);steps=max(1,int(math.ceil(length/.03)))
 endpoints=np.array([a+(b-a)*i/steps for i in range(steps+1)])
 local=(endpoints-q['c'])@q['R'];dist=np.linalg.norm(np.maximum(np.abs(local)-q['h'],0),axis=1)
 return float(np.min(dist)-length/steps/2)
def proof():
 boxes,pipes=host_source();M=assembly();names=[q['n']for q in M];assert len(set(names))==len(M)
 contacts=[];unexpected=[]
 for q in M:
  for h in boxes:
   val=overlap(q,h)
   if val is None:continue
   n=q['n'];hn=h['n']
   # Intentionally only main chord seats into solid floor band/head and bracket plates onto real source pier.
   permit=(n=='Continuous old service deck'and hn in ('Depth1North_L2_loadbearing_plate','Depth1South_L2_loadbearing_plate'))or(n.startswith('Main seated lower chord')and (hn.startswith('Depth1North_L2_loadbearing_plate')or hn.startswith('Depth1South_L2_loadbearing_plate')or hn.startswith('Depth1North_L2_head')or hn.startswith('Depth1South_L2_head')or hn.startswith('Depth1North_L2_pier')or hn.startswith('Depth1South_L2_pier')))or (n.startswith('South recessed pier bearing')and hn=='Depth1South_L2_pier2')or(n.startswith('North recessed pier bearing')and hn=='Depth1North_L2_pier1')or(n.startswith('South actual fan bracket')and hn=='Depth1South_L2_pier2')or(n.startswith('North actual fan bracket')and hn=='Depth1North_L2_pier1')
   (contacts if permit else unexpected).append({'bridge':n,'host':hn,'minimum_positive_SAT_projection_m':val})
 pipe_hits=[]
 for q in M:
  for n,a,b,r in pipes:
   # Conservative AABB broad-phase, then Lipschitz bound.
   lo=q['v'].min(0);hi=q['v'].max(0)
   if np.any(np.maximum(a,b)+r<lo)or np.any(np.minimum(a,b)-r>hi):continue
   v=segment_box_distance_lower(a,b,q)
   if v<=r:pipe_hits.append({'bridge':q['n'],'source_pipe':n,'conservative_lower_m':v,'radius_m':r})
 own=[]
 for i,q in enumerate(M):
  for h in M[i+1:]:
   if (v:=overlap(q,h))is not None:own.append((q['n'],h['n'],v))
 rooted={q['bridge']for q in contacts}
 while True:
  r=set(rooted)
  for a,b,v in own:
   if a in r or b in r:rooted|={a,b}
  if r==rooted:break
 minz=min(q['v'][:,2].min()for q in M)
 assert minz>2.1
 # Verify exact known street camera projected bridge, not occlusion claim.
 eye=np.array((-6.85,-3.30,1.67));target=np.array((2.38,-.20,3.09));D=unit(target-eye);right=unit(np.cross(D,(0,0,1)));U=np.cross(right,D)
 V=np.concatenate([q['v']for q in M])-eye;dep=V@D
 pix=np.stack(((.5+V@right/dep*27/36)*1920,(.5-V@U/dep*27/36*1920/1080)*1080),1)
 return {'state':'SOURCE_HOLD'if unexpected or pipe_hits or len(rooted)!=len(M)else'SOURCE_CLEAR_FOR_EXPLORATORY_NOT_NATIVE_NOT_ART',
 'exact_E1E_source_sha256':SRC_H,'exact_actual_E1E_street_png_sha256':FRAME_H,'source_meshes':len(M),'triangles':len(M)*12,'max_triangles_per_chunk':12,
 'source_host_boxes_tested':len(boxes),'source_pipe_segments_tested':len(pipes),'host_positive_intentional_contacts':contacts,'unexpected_host_positive_OBB_overlaps':unexpected,'conservative_pipe_clearance_HOLD':pipe_hits,
 'internal_positive_contact_edges':len(own),'rooted_count':len(rooted),'unrooted':sorted(set(names)-rooted),'minimum_overhead_underside_m':float(minz),'fixed_camera_projected_pixel_bounds':[pix.min(0).tolist(),pix.max(0).tolist()],
 'scope':'exact E1E bank source boxes and cylinders/deep-cable sweep, not all-scene actual collision/render/structural/game access; bridge is inert overhead service gantry'}
def emit(bpy,scene,material_roles,collection):
 """Future explicit integration after peer/actual root grant only; exact geometry, no lights or new maps."""
 assert proof()['state']=='SOURCE_CLEAR_FOR_EXPLORATORY_NOT_NATIVE_NOT_ART'
 result=[]
 for q in assembly():
  me=bpy.data.meshes.new(q['n']);me.from_pydata(q['v'].tolist(),[],FACE);me.update();assert not me.validate(verbose=False)
  ob=bpy.data.objects.new(q['n'],me);collection.objects.link(ob);ob.data.materials.append(material_roles[q['role']]);result.append(ob)
 return result
if __name__=='__main__':
 print(json.dumps(proof(),indent=2))
