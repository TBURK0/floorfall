"""Distinct R7 early macro geometry DRAFT. Source-only, NOT NATIVE/NOT AAA. No FBX/production claim."""
from pathlib import Path
import hashlib,json,sys,importlib.util,itertools,collections,math,numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parents[3];PRE=P.parent/'candidate_facade_alley_r5_macro_source';DIAG=P.parent/'candidate_facade_alley_r5_diag_1k';sys.dont_write_bytecode=True
def sha(f):
 with f.open('rb') as x:return hashlib.file_digest(x,'sha256').hexdigest()
assert sha(PRE/'design_alley_macro.py')=='af4c727ea55be72931834532f9c4b0e0276275756a5ff8c5dc5bbd80115e063b'
assert sha(PRE/'ACTUAL_NATIVE.json')=='0a3a0dc5c90635778eceb129cb858dd3bf583c2e916e08cd4655ac04eaa77386'
assert sha(DIAG/'INDEPENDENT_R5_TRUE1K_DIAGNOSTIC_ART_CRITIQUE.md')=='8fd28a682ac4324e8d5458bcb218937ebb49574ee2f98b3165e81ff65ced13d0'
s=importlib.util.spec_from_file_location('r5_exact_historical',PRE/'design_alley_macro.py');R=importlib.util.module_from_spec(s);s.loader.exec_module(R);D=R.D;B=D.bounds
def frame(origin,u,v):
 a=np.array([*origin],float);m=np.array([[u[0],v[0],0.],[u[1],v[1],0.],[0.,0.,1.]]);assert round(np.linalg.det(m))==1;return a,m
def tf(v,fr):
 a,m=fr;return np.asarray(v)@m.T+a
def local_bounds(o,fr):
 a,m=fr;return B((o['v']-a)@m)
def box(v0,v1,role,fr=None,bevel=0):
 v,f=R.A.A.bevel_xz(np.asarray(v0,float),np.asarray(v1,float),bevel) if bevel else D.box(np.asarray(v0,float),np.asarray(v1,float))
 return {'v':v if fr is None else tf(v,fr),'f':f,'role':role,'donor':None}
def cylinder(n,r,z0,z1,xy,role):
 # Watertight capped, grounded tank; ends exact flat.
 xy=np.asarray(xy,float);q=np.array([xy+r*np.array([math.cos(2*math.pi*i/n),math.sin(2*math.pi*i/n)])for i in range(n)]);v=np.concatenate((np.column_stack((q,np.full(n,z0))),np.column_stack((q,np.full(n,z1)))));f=[]
 for j in range(1,n-1):f.extend(((0,j+1,j),(n,n+j,n+j+1)))
 for i in range(n):j=(i+1)%n;f.extend(((i,j,j+n),(i,j+n,i+n)))
 return {'v':v,'f':np.asarray(f,int),'role':role,'donor':None}
def poly_volume(a,b,z0,z1,role):
 # a,b matching CCW convex loops; closed and finite thickness.
 a=np.asarray(a,float);b=np.asarray(b,float);N=len(a);assert N==len(b)>=4
 v=np.concatenate((np.column_stack((a,np.full(N,z0))),np.column_stack((b,np.full(N,z1)))));f=[]
 for i in range(1,N-1):f.extend(((0,i+1,i),(N,N+i,N+i+1)))
 for i in range(N):j=(i+1)%N;f.extend(((i,j,j+N),(i,j+N,i+N)))
 return {'v':v,'f':np.asarray(f,int),'role':role,'donor':None}
def make():
 old,aa,ap,ll=R.make();historical=R.prove(old,aa,ap,ll);assert historical==json.loads((PRE/'SOURCE_GEOMETRY_PROOF.json').read_text())
 oldb={n:B(q['v']) for n,q in old.items()}
 # Rework only isolated cloned stacks and thin stuck-on damp sheets. Exact historical R5 remains immutable.
 removed={n for n in old if n.startswith(('NorthThird_','SouthWest_','SouthEast_','SouthMid_SouthEast_','South_service_')) or n in ('North_gutter_local_damp_repair','South_gutter_local_damp_repair','Alley_asphalt_panel_0','Alley_asphalt_panel_2')}
 assert 'SouthMid_level_0_front' not in removed and not any(n in removed for n in historical['prior_R4_anchor_exact']['all_rooted'])
 o={n:q for n,q in old.items()if n not in removed};retained=set(o);new_routes=[];road_names=['Alley_asphalt_panel_1','Alley_cold_joint_0','Alley_cold_joint_1'];water_pairs=[];facades={};utility_anchors={};new_lamps=[]
 def add(n,lo,hi,role='Concrete007',fr=None,bevel=0):
  assert n not in o and np.all(np.asarray(hi)>np.asarray(lo)),(n,lo,hi);o[n]=box(lo,hi,role,fr,bevel);return B(o[n]['v'])
 def raw(n,q):
  assert n not in o;o[n]=q;return B(q['v'])
 def mat_panel(n,lo,hi,phase,role='AsphaltBase'):
  b=add(n,lo,hi,role);o[n]['metric_UV_phase']=list(phase);road_names.append(n);return b
 # Actual R5 lane/curbs are the reference dimensional datum, not guessed coordinates.
 oldroad=B(np.concatenate([oldb[n]for n in ll['road_floor_names']]));wx,ex=oldroad[:,0];ys,yn=oldroad[:,1];bottom,top=oldroad[:,2];assert abs(yn-ys-4.60)<1e-9
 cx=(ys+yn)/2;sideW=wx-3.62;sideE=ex+3.62;endW=sideW-3.38;endE=sideE+3.38
 assert 24<endE-endW<28 and endE-endW+2*1.45<30
 # Physically replace two historical asphalt panels with partitioned retained-phase road and true recessed gutter bowls.
 def basin_panel(n,b,phase,north=True):
  x0,y0,z0=b[0];x1,y1,z1=b[1];w=x1-x0;mid=x0+w*.42;hx=.76 if north else .60;hy=.32 if north else .26;cy=yn-.40 if north else ys+.40;lo=mid-hx;hi=mid+hx;ly=cy-hy;hy0=cy+hy
  assert x0<lo<hi<x1 and y0<ly<hy0<y1
  # Non-overlapping real slab partitions around a rectangular cutout; top is the actual former road datum.
  for i,(a,c,d,e) in enumerate(((x0,lo,y0,y1),(hi,x1,y0,y1),(lo,hi,y0,ly),(lo,hi,hy0,y1))):mat_panel(f'{n}_slab_{i}',(a,d,z0),(c,e,z1),phase)
  # Eight ordered outer points around the repair edge and eight irregular inner points.
  outer=np.array([[lo,ly],[mid,ly],[hi,ly],[hi,cy],[hi,hy0],[mid,hy0],[lo,hy0],[lo,cy]])
  lip=np.array([[-.52,-.17],[-.03,-.25],[.50,-.16],[.63,.014],[.36,.18],[-.065,.24],[-.50,.15],[-.63,-.014]])*np.array([hx/.76,hy/.32])+[mid,cy];inner=(lip-[mid,cy])*.66+[mid,cy]
  N=len(outer);assert N==8 and all(np.cross(inner[(j+1)%N]-inner[j],inner[(j+2)%N]-inner[(j+1)%N])>0 for j in range(N))
  basez=z1-.045;waterz=z1-.018;v=np.concatenate((np.column_stack((outer,np.full(N,z0))),np.column_stack((outer,np.full(N,z1))),np.column_stack((lip,np.full(N,z1))),np.column_stack((inner,np.full(N,basez))),np.array([[mid,cy,z0]])));f=[]
  for j in range(1,N-1):f.append((3*N,3*N+j,3*N+j+1))
  for i in range(N):
   j=(i+1)%N
   f.extend(((4*N,j,i),(i,j,j+N),(i,j+N,i+N),(i+N,j+N,j+2*N),(i+N,j+2*N,i+2*N),(i+2*N,j+2*N,j+3*N),(i+2*N,j+3*N,i+3*N)))
  bn=n+'_recessed_basin';raw(bn,{'v':v,'f':np.asarray(f,int),'role':'AsphaltDamp','donor':None,'metric_UV_phase':list(phase)})
  # Water occupies the lower part of exactly the same planar slopes; no coplanar visible top or raised sticker.
  t=(waterz-basez)/(z1-basez);wl=inner+(lip-inner)*t;wn=n+'_dielectric_water';raw(wn,poly_volume(inner,wl,basez,waterz,'WaterPuddle'));water_pairs.append({'basin':bn,'water':wn,'outer_xy':outer.tolist(),'lip_xy':lip.tolist(),'inner_xy':inner.tolist(),'waterline_xy':wl.tolist(),'road_top':float(z1),'basin_bottom':float(basez),'waterline_z':float(waterz),'water_depth_m':float(waterz-basez),'slope_interpolation':float(t)})
  # No lane clear floor credit for recessed basin; it lies outside the body route.
  assert not (ly<=cx+.39 and hy0>=cx-.39)
 basin_panel('West_original_gutter',oldb['Alley_asphalt_panel_0'],[0.,0.],True)
 basin_panel('East_original_gutter',oldb['Alley_asphalt_panel_2'],[.66,.48],False)
 # Actual street extension and cross-lane branches. Main edge has no curb across T intersections.
 for key,x0,x1,s0,s1 in [('West',endW,wx,endW,sideW),('East',ex,endE,sideE,endE)]:
  mat_panel(key+'_main_road',(x0,ys,bottom),(x1,yn,top),(.17,.41)if key=='West'else(.73,.28))
  for label,a,b in [('north',yn,3.70),('south',-11.30,ys)]:
   mat_panel(key+'_T_'+label,(s0,a,bottom),(s1,b,top),(.38,.52)if key=='West'else(.62,.12))
  # sidewalk ends exactly at the cross-street edge, not across it.
  xl,xh=(sideW,wx)if key=='West'else(ex,sideE)
  for name,a,b in [('north',yn,yn+.12),('south',ys-.12,ys)]:
   add(f'{key}_{name}_curb',(xl,a,bottom),(xh,b,0),'Concrete005')
  for name,a,b in [('north',yn+.12,3.70),('south',-11.30,ys-.12)]:
   add(f'{key}_{name}_extension_apron',(xl,a,bottom),(xh,b,0),'Floor')
 # Fill only the actual gaps between former south apron and existing curb; no overlap with existing floor.
 southold=oldb['South_bank_continuous_ground_apron'];northold=oldb['North_third_ground_floor']
 add('SouthEast_ground_link',(southold[1,0],-11.30,bottom),(ex,ys-.12,0),'Floor')
 add('SouthWest_ground_link',(wx,-11.30,bottom),(southold[0,0],ys-.12,0),'Floor')
 # Extend old south foundation rear .15 to support broader new families.
 add('South_continuous_rear_foundation',(southold[0,0],-11.30,bottom),(southold[1,0],southold[0,1],0),'Floor')
 # NorthThird previously ended short of curb/extension x boundary; close true floor separation.
 add('NorthEast_ground_link',(northold[1,0],yn+.12,bottom),(ex,3.70,0),'Floor')
 add('NorthEast_rear_foundation',(northold[0,0],northold[1,1],bottom),(northold[1,0],3.70,0),'Floor')
 # R4 front sidewalk ground was asymmetric; western extension is independently supported by curb and road.
 for key,e0,e1 in [('West',endW-5.5,endW),('East',endE,endE+6.2)]:
  add(key+'_terminal_footing',(e0,-8.18,bottom),(e1,-.22,0),'Floor')
 # Real facade architecture template: broad multi-bay continuous volumes, separate piers/lintels/sills, deep actual opaque panes.
 def wall(n,fr,w,z0,z1,layout,depth=.26,back=False):
  # Each opening is actual architectural void in structural wall, not a decal. All adjacent regions exact face-seated.
  zlo=z0+(.38 if z0<.1 else .78);zhi=z1-(.38 if z0<.1 else .62)
  assert zhi-zlo>.9 and w>1.2
  spans=[];x=0.
  context=n.startswith(('WestTerminal','EastTerminal','WestTurn','EastTurn','WestFar','EastFar'))
  for i,(a,b,kind) in enumerate(layout):
   assert 0<a<b<w and a>x
   add(f'{n}_pier_{i}',(x,0,z0),(a,depth,z1),'Concrete007'if context or i!=1 else'Concrete005',fr)
   add(f'{n}_low_{i}',(a,0,z0),(b,depth,zlo),'Concrete005' if (n,i)==('WestFarSouth_front_0',0) else 'Concrete007',fr)
   add(f'{n}_lintel_{i}',(a,0,zhi),(b,depth,z1),'Concrete005' if (n,i) in (('WestTerminal_front_0',1),('EastTurnSouth_front_1',0)) else 'Concrete007',fr)
   j=.070;recess=.135;rear=.205
   add(f'{n}_jambL_{i}',(a,recess,zlo),(a+j,rear,zhi),'SteelJoint',fr)
   add(f'{n}_jambR_{i}',(b-j,recess,zlo),(b,rear,zhi),'SteelJoint',fr)
   add(f'{n}_sill_{i}',(a+j,recess,zlo),(b-j,rear,zlo+j),'SteelPolish',fr)
   add(f'{n}_head_{i}',(a+j,recess,zhi-j),(b-j,rear,zhi),'SteelJoint',fr)
   # weathered opaque receiver, exactly seats all installed elements; never transparent fake glass.
   add(f'{n}_rear_receiver_{i}',(a,rear,zlo),(b,depth,zhi),'Painted',fr)
   l=a+j;h=b-j;zl=zlo+j;zh=zhi-j
   if kind=='triple':
    x1=l+(h-l)*.37;x2=l+(h-l)*.71
    for k,xm in enumerate((x1,x2)):add(f'{n}_mullion_{i}_{k}',(xm-.025,recess,zl),(xm+.025,rear,zh),'SteelJoint',fr)
    for k,(a0,b0,role) in enumerate(((l,x1-.025,'Pane'),(x1+.025,x2-.025,'Painted'),(x2+.025,h,'Pane'))):
     if k==1:
      mz=zl+(zh-zl)*.45;add(f'{n}_leaf_{i}_{k}_low',(a0,.168,zl),(b0,rear,mz),'Painted',fr);add(f'{n}_leaf_{i}_{k}_up',(a0,.168,mz),(b0,rear,zh),'Pane',fr)
     else:add(f'{n}_leaf_{i}_{k}',(a0,.168,zl),(b0,rear,zh),role,fr)
   elif kind=='shutter':
    # Deep shutter segments with true recessed channels and shadow breaks, positive seated against rear receiver.
    seg=4;pitch=(zh-zl)/seg
    for k in range(seg):
     zz=zl+k*pitch+.002;ee=zl+(k+1)*pitch-.002
     add(f'{n}_shutter_{i}_{k}',(l,.165,zz),(h,rear,ee),'SteelJoint'if k==2 else'Painted',fr,.008)
   elif kind=='board':
    mid=l+(h-l)*.54
    add(f'{n}_repair_left_{i}',(l,.172,zl),(mid,rear,zh),'Painted',fr);add(f'{n}_repair_right_{i}',(mid,.182,zl),(h,rear,zh),'SteelJoint',fr)
   elif kind=='wide':
    xx=(l+h)/2;add(f'{n}_centre_mullion_{i}',(xx-.027,recess,zl),(xx+.027,rear,zh),'SteelJoint',fr)
    add(f'{n}_paneL_{i}',(l,.170,zl),(xx-.027,rear,zh),'Pane',fr);add(f'{n}_paneR_{i}',(xx+.027,.175,zl),(h,rear,zh),'Pane',fr)
   else:raise AssertionError(kind)
   spans.append({'opening':[a,b,zlo,zhi],'kind':kind});x=b
  add(f'{n}_end_pier',(x,0,z0),(w,depth,z1),'Concrete007',fr)
  return spans
 def void_layout(w,pattern):
  # Width fractions measured around a real 2.60m triple / 1.95m two-leaf local architectural motif, avoid cloning narrow stacks.
  if w<2.85:return [(w*.24,w*.76,'board' if pattern%2 else'wide')]
  if w<4.5:return [(w*.11,w*.58,('wide','triple','shutter')[pattern%3]),(w*.72,w*.90,'board')]
  return [(w*.075,w*.475,('triple','shutter','wide')[pattern%3]),(w*.59,w*.89,('wide','board','shutter')[(pattern+1)%3])]
 def building(key,org,u,v,w,dep,levels,seed):
  fr=frame(org,u,v);z=0.;bands=[];fronts=[]
  context=key.startswith(('WestTerminal','EastTerminal','WestTurn','EastTurn','WestFar','EastFar'))
  def real_bays(i):
   if not context:return void_layout(w,seed+i)
   if w<3.:return [(w*.17,w*.82,('wide','board','shutter')[(i+seed)%3])]
   if w<5.:return [(w*.10,w*.50,('wide','shutter','triple')[(seed+i)%3]),(w*.62,w*.89,('board','wide')[(seed+i)%2])]
   return [(w*.07,w*.31,('triple','shutter','wide')[(seed+i)%3]),(w*.39,w*.64,('wide','board','triple')[(seed+i+1)%3]),(w*.75,w*.91,('board','wide','shutter')[(seed+i+2)%3])]
  for i in range(levels):
   h=3.03 if i else 3.22;z1=z+h;layout=real_bays(i);fronts.append(wall(f'{key}_front_{i}',fr,w,z,z1,layout))
   # Side and rear real facades, not blank block faces. Each framed wall has positive thickness.
   # Relative frames transform local U,V into true outer/return directions; corner seats occur at .26m plane.
   af=frame(tf([[.0,.26,0]],fr)[0],v,(-u[0],-u[1]));bf=frame(tf([[w,dep-.26,0]],fr)[0],(-v[0],-v[1]),u)
   # side walls are placed inward from actual edge, with oriented front normal facing out.
   # local left face inward +U, so walk along -V to preserve proper handedness.
   lf=frame(tf([[0.,dep-.26,0]],fr)[0],(-v[0],-v[1]),u)
   rf=frame(tf([[w,.26,0]],fr)[0],v,(-u[0],-u[1]))
   sidew=dep-.52
   if sidew>1.25:
    # only narrow single side opening; full depth corners protected. Back has distinct actual secondary bay.
    wall(f'{key}_left_{i}',lf,sidew,z,z1,[(sidew*.23,sidew*.76,'board'if i%2 else'wide')])
    wall(f'{key}_right_{i}',rf,sidew,z,z1,[(sidew*.25,sidew*.75,'wide'if i%2 else'board')])
   else:
    add(f'{key}_left_{i}',(0,.26,z),(.26,dep-.26,z1),'Concrete007',fr)
    add(f'{key}_right_{i}',(w-.26,.26,z),(w,dep-.26,z1),'Concrete007',fr)
   backfr=frame(tf([[w,dep,0]],fr)[0],(-u[0],-u[1]),(-v[0],-v[1]))
   wall(f'{key}_back_{i}',backfr,w,z,z1,real_bays(i+1))
   band=add(f'{key}_floorplate_{i}',(0,0,z1),(w,dep,z1+.21),'Floor'if i<levels-1 else'SteelJoint',fr);bands.append((z,z1,band));z=z1+.21
  facades[key]={'frame':[list(org),list(u),list(v)],'width':w,'depth':dep,'levels':levels,'roof_z':z,'fronts':fronts,'bands':[[a,b,c.tolist()]for a,b,c in bands]}
  return fr,z,bands
 # Measured surviving SouthMid seam boundaries, rework former adjacent clones into broad continuous structural families.
 mid_names=[n for n in o if n.startswith('SouthMid_') and 'SouthEast' not in n];midb=B(np.concatenate([oldb[n]for n in mid_names]));mx0,mx1=midb[:,0]
 # Ground spans retained apron and exact new extension. Leave only real expansion seam to surviving Mid.
 buildings={}
 buildings['NorthWest']=building('NorthWest',(sideW,0.,0.),(1,0),(0,1),wx-sideW,3.20,4,1)
 buildings['NorthEast']=building('NorthEast',(northold[0,0],.18,0.),(1,0),(0,1),sideE-northold[0,0],3.52,5,0)
 buildings['SouthWest']=building('SouthWestR6',(mx0,-7.88,0.),(-1,0),(0,-1),mx0-sideW,3.42,5,2)
 buildings['SouthEast']=building('SouthEastR6',(sideE,-7.75,0.),(-1,0),(0,-1),sideE-mx1,3.55,4,1)
 # Both horizon terminators are occupied three-dimensional return buildings, not cards; T lane remains clear.
 buildings['WestTerminal']=building('WestTerminal',(endW,-8.18,0.),(0,1),(-1,0),7.96,5.50,4,2)
 buildings['EastTerminal']=building('EastTerminal',(endE,-.22,0.),(0,-1),(1,0),7.96,6.20,3,0)
 # True lower end volumes step away from the main terminal core. Each has full side/back walls, slab per floor, independent ground seat.
 # All local axes derive from measured T planes; no former protected route is occupied.
 for key,org,u,v,w,dep,lvl,seed in [
  ('WestTurnNorth',(endW,-.22,0.),(0,1),(-1,0),5.57,4.80,2,1),
  ('WestTurnSouth',(endW,-14.05,0.),(0,1),(-1,0),5.87,4.30,2,2),
  ('EastTurnNorth',(endE,5.35,0.),(0,-1),(1,0),5.57,5.10,2,2),
  ('EastTurnSouth',(endE,-8.18,0.),(0,-1),(1,0),5.87,4.40,2,1),
  ('WestFarNorth',(endW,4.0,0.),(1,0),(0,1),2.20,3.60,2,2),
  ('EastFarNorth',(endE-2.20,4.0,0.),(1,0),(0,1),2.20,3.45,2,0),
  ('WestFarSouth',(endW+2.20,-11.90,0.),(-1,0),(0,-1),2.20,3.90,2,1),
  ('EastFarSouth',(endE,-11.90,0.),(-1,0),(0,-1),2.20,3.60,2,2)]:
  ff=frame(org,u,v);add(key+'_footing',(0,0,bottom),(w,dep,0),'Floor',ff);buildings[key]=building(key,org,u,v,w,dep,lvl,seed)
 # Road continues beyond the old T endpoints to the next lower turn, with 1.18m clear side passage by each recessed corner.
 for key,s0,s1 in [('West',endW,sideW),('East',sideE,endE)]:
  for label,a,b in [('north',3.70,4.00),('south',-11.90,-11.30)]:mat_panel(key+'_R7_road_link_'+label,(s0,a,bottom),(s1,b,top),(.38,.52) if key=='West' else(.62,.12))
  x0,x1=(endW+2.20,sideW) if key=='West' else(sideE,endE-2.20)
  for label,a,b in [('north',4.00,7.60),('south',-15.80,-11.90)]:mat_panel(key+'_R7_side_lane_'+label,(x0,a,bottom),(x1,b,top),(.38,.52) if key=='West' else(.62,.12))
  for label,a,b in [('north',4.00,7.60),('south',-15.80,-11.90)]:
   # New path clear width only 0.78m body, actual continuation retains 1.18m slab.
   xc=(x0+x1)/2;new_routes.append({'name':key+'_R7_'+label+'_side_route','lo':[xc-.39,a,top],'hi':[xc+.39,b,top+2.1]})
 # Real roof parapets, offset service crown with two distinct visible ventilated faces, and tank mounted on grounded plinth.
 for key,(fr,z,bands) in buildings.items():
  cfg=facades['SouthWestR6' if key=='SouthWest' else 'SouthEastR6' if key=='SouthEast' else key];w=cfg['width'];dep=cfg['depth'];k=key+'_roof'
  for side,(a,b)in [('front',(.02,.16)),('back',(dep-.16,dep-.02))]:
   add(f'{k}_{side}_parapet',(0,a,z),(w,b,z+.34),'Concrete007' if key.startswith(('WestTerminal','EastTerminal','WestTurn','EastTurn','WestFar','EastFar')) else 'Concrete005',fr)
  add(f'{k}_left_parapet',(0,.16,z),(.14,dep-.16,z+.34),'Concrete007',fr);add(f'{k}_right_parapet',(w-.14,.16,z),(w,dep-.16,z+.34),'Concrete007',fr)
  if dep>2.5 and key in ('NorthWest','NorthEast','SouthWest','SouthEast','WestTerminal','EastTerminal'):
   sw=min(w*.39,2.30);sx=.38 if key in ('NorthEast','SouthWest')else w-sw-.35;sy=dep-1.32
   add(f'{k}_service_plinth',(sx,sy,z),(sx+sw,sy+1.02,z+.12),'Floor',fr)
   add(f'{k}_service_left',(sx,sy,z+.12),(sx+.13,sy+1.02,z+1.28),'Concrete005',fr)
   add(f'{k}_service_right',(sx+sw-.13,sy,z+.12),(sx+sw,sy+1.02,z+1.28),'Concrete007',fr)
   add(f'{k}_service_back',(sx+.13,sy+.88,z+.12),(sx+sw-.13,sy+1.02,z+1.28),'Concrete007',fr)
   add(f'{k}_service_front_low',(sx+.13,sy,z+.12),(sx+sw-.13,sy+.13,z+.46),'Painted',fr)
   add(f'{k}_service_front_head',(sx+.13,sy,z+.97),(sx+sw-.13,sy+.13,z+1.28),'SteelJoint',fr)
   add(f'{k}_service_vent_back',(sx+.13,sy+.13,z+.46),(sx+sw-.13,sy+.23,z+.97),'SteelJoint',fr)
   for i in range(4):
    zz=z+.49+i*.112;add(f'{k}_service_louver_{i}',(sx+.16,sy+.085,zz),(sx+sw-.16,sy+.13,zz+.055),'SteelPolish',fr)
   add(f'{k}_service_roof',(sx-.07,sy-.06,z+1.28),(sx+sw+.07,sy+1.08,z+1.42),'SteelJoint',fr)
   # Tank sits on solid roof plinth outside service; one cylindrical silhouette per two blocks, not random debris.
   if key in ('NorthEast','SouthEast'):
    tx=w*.72 if sx< w*.5 else w*.22;ty=.70;r=.34;add(f'{k}_tank_plinth',(tx-r-.08,ty-r-.08,z),(tx+r+.08,ty+r+.08,z+.16),'Concrete005',fr);xy=tf([[tx,ty,0]],fr)[0][:2]
    raw(f'{k}_tank',cylinder(24,r,z+.16,z+1.12,xy,'SteelJoint'));raw(f'{k}_tank_cap',cylinder(24,r,z+1.12,z+1.20,xy,'SteelPolish'))
 # Real balcony platforms span a broad window grouping, seat directly to actual structural floorplate and keep sidewalk route clear.
 for key,level,offset in [('NorthEast',1,.18),('NorthEast',3,.42),('SouthWest',1,.24),('SouthEast',2,.12),('NorthWest',1,.16)]:
  fr,z,bands=buildings[key];cfg=facades['SouthWestR6' if key=='SouthWest' else 'SouthEastR6' if key=='SouthEast' else key];w=cfg['width'];zz=bands[level-1][1];a=w*.11+offset;b=min(a+2.42,w-.30);k=f'{key}_gallery_{level}'
  add(k+'_deck',(a,-.70,zz),(b,0,zz+.21),'Floor',fr)
  add(k+'_rail_base',(a,-.70,zz+.21),(b,-.61,zz+.29),'SteelJoint',fr)
  for i,t in enumerate(np.linspace(a+.075,b-.075,5)):
   add(f'{k}_post_{i}',(t-.035,-.70,zz+.29),(t+.035,-.61,zz+1.13),'SteelJoint',fr)
  add(k+'_rail_top',(a,-.70,zz+1.13),(b,-.61,zz+1.21),'SteelPolish',fr)
  add(k+'_side_left',(a,-.61,zz+.21),(a+.08,-.08,zz+.56),'SteelJoint',fr)
  add(k+'_side_right',(b-.08,-.61,zz+.21),(b,-.08,zz+.56),'SteelJoint',fr)
 # Rooted AC housing and drain below at real solid pier center (measured from last pier width), positive seat plane.
 for key,level in [('NorthWest',1),('NorthEast',2),('NorthEast',4),('SouthWest',2),('SouthWest',4),('SouthEast',1),('EastTerminal',1)]:
  fr,z,bands=buildings[key];cfg=facades['SouthWestR6' if key=='SouthWest' else 'SouthEastR6' if key=='SouthEast' else key];w=cfg['width'];zz=bands[level][0]+.44;k=f'{key}_AC_{level}';span=cfg['fronts'][level][-1]['opening'];px=(span[1]+w)/2;rw=min(.24,(w-span[1])*.42)
  add(k+'_mount',(px-rw,-.12,zz),(px+rw,0,zz+.42),'SteelJoint',fr)
  add(k+'_case',(px-rw,-.45,zz),(px+rw,-.12,zz+.42),'SteelPolish',fr)
  for i in range(4):
   a=zz+.045+.082*i;add(f'{k}_grille_{i}',(px-rw+.055,-.48,a),(px+rw-.055,-.45,a+.045),'SteelJoint',fr)
  # Drain branch ends below case, seated and no floating free ends claimed as structural support.
  add(k+'_drain',(px-.025,-.22,zz-.28),(px+.025,-.16,zz),'SteelJoint',fr)
 # Two additional overhead rooted cable families at distinct measured bank solid piers, retaining R5 centre span.
 for keyN,keyS,level in [('NorthWest','SouthWest',1),('NorthEast','SouthEast',2)]:
  frN,_,bN=buildings[keyN];frS,_,bS=buildings[keyS];cfgN=facades[keyN];cfgS=facades['SouthWestR6'if keyS=='SouthWest'else'SouthEastR6'];xn0=frN[0][0];xn1=xn0+cfgN['width'];xs1=frS[0][0];xs0=xs1-cfgS['width'];assert max(xn0,xs0)<min(xn1,xs1)
  # Endpoint stations above each real continuous lintel (rather than requiring coincident random side piers).
  xx=(max(xn0,xs0)+min(xn1,xs1))/2;zc=min(bN[level][1],bS[level][1])-.17;ynf=frN[0][1];ysf=frS[0][1];assert zc>2.1
  n=add(f'{keyN}_cable_plate',(xx-.16,ynf-.20,zc-.10),(xx+.16,ynf,zc+.10),'SteelJoint')
  s=add(f'{keyS}_cable_plate',(xx-.16,ysf,zc-.10),(xx+.16,ysf+.20,zc+.10),'SteelJoint')
  for i,(dx,r,sag)in enumerate(((-.075,.025,.44),(.075,.020,.60))):
   vv,ff=R.cable_span(xx+dx,s[1,1],n[0,1],zc,r,sag);raw(f'{keyN}_{keyS}_sag_span_{i}',{'v':vv,'f':ff,'role':'SteelJoint','donor':None})
 # R7: remove entire 20-part low deck assembly. Actual retained high sag spans already join bank lintels.
 # Real shallow vestibule side receiver and eye-height fixture seated on retained interior side wall, outside protected passage.
 host=oldb['Return_left_front_wall'];x=host[1,0];y0=.55;z0=1.47
 add('R6_vestibule_wall_receiver',(x,y0,z0-.30),(x+.035,y0+.68,z0+.48),'Concrete005')
 add('R6_Lantern_case',(x+.035,y0+.12,z0),(x+.10,y0+.34,z0+.24),'SteelJoint')
 add('R6_Lantern_pale_lens',(x+.10,y0+.15,z0+.035),(x+.125,y0+.31,z0+.205),'glow_a')
 new_lamps.append({'case':'R6_Lantern_case','lens':'R6_Lantern_pale_lens','marker':[x+.145,y0+.23,z0+.12],'direction':[1.,0.,0.],'emission_RGB_linear':[1.,.76,.42],'receiver_mesh':'Return_right_front_wall','only_visible_owned_fixture':True})
 # Actual route main axis and both T branches, tested against actual geometry; no fake sky or stage.
 for key,x0,x1 in [('West',endW,sideW),('East',sideE,endE)]:
  xc=(x0+x1)/2
  new_routes.append({'name':key+'_T_transverse_route','lo':[xc-.39,-10.98,top],'hi':[xc+.39,3.38,top+2.1]})
 new_routes.append({'name':'R6_main_lane','lo':[endW+.12,cx-.39,top],'hi':[endE-.12,cx+.39,top+2.1]})
 # Actual Blender geometry is Float32; R6 defines all new scratch planes in that storage representation and
 # retains predecessor real stored vertices exactly. No epsilon/proximity collision exemption.
 o={n:{**q,'v':np.asarray(q['v'],dtype='<f4').astype(float)} for n,q in o.items()}
 return o,old,retained,removed,{'road_names':road_names,'new_routes':new_routes,'water_pairs':water_pairs,'facades':facades,'actual_urban_length':endE-endW,'main_clear_width':yn-ys,'cross_street_width':3.38,'new_lamps':new_lamps,'historical_proof_sha256':sha(PRE/'SOURCE_GEOMETRY_PROOF.json'),'prior_diagnostic_note_sha256':sha(DIAG/'INDEPENDENT_R5_TRUE1K_DIAGNOSTIC_ART_CRITIQUE.md')}


def exact_face_tokens(q,axis,coord):
 t=q['v'][q['f']];mask=np.max(abs(t[:,:,axis]-coord),axis=1)<=1e-11
 return sorted(tuple(sorted(tuple(float(x) for x in z)for z in f))for f in t[mask])
def water_seat(q,w,p):
 # Prove actual raw loops share the stated basin bottom and lie within the planar tapered bowl.
 o=np.asarray(p['outer_xy'],float);lip=np.asarray(p['lip_xy'],float);inner=np.asarray(p['inner_xy'],float);wl=np.asarray(p['waterline_xy'],float);N=len(o)
 assert len(q['v'])==4*N+1 and len(w['v'])==2*N
 f32=lambda x:np.asarray(x,dtype='<f4').astype(float)
 actual32=np.array_equal(q['v'],f32(q['v']))
 def eq(a,b):return np.array_equal(a,b) or np.array_equal(a,f32(b))
 assert eq(q['v'][2*N:3*N,:2],lip) and eq(q['v'][3*N:4*N,:2],inner)
 assert eq(w['v'][:N,:2],inner) and eq(w['v'][N:,:2],wl)
 assert eq(w['v'][:N,2],np.full(N,p['basin_bottom'])) and eq(w['v'][N:,2],np.full(N,p['waterline_z']))
 assert eq(q['v'][3*N:4*N,2],np.full(N,p['basin_bottom'])) and eq(q['v'][2*N:3*N,2],np.full(N,p['road_top']))
 assert p['basin_bottom']<p['waterline_z']<p['road_top']
 # The source construction interpolates exactly in each plane between two parallel corresponding loops.
 assert np.max(abs(wl-(inner+(lip-inner)*p['slope_interpolation'])))<1e-12
 for j in range(N):
  k=(j+1)%N;assert abs(np.cross(lip[k]-lip[j],inner[k]-inner[j]))<1e-12
 # Actual stored float32 profile is tightly bounded by float32 rounding; no generic penetration waiver.
 lim=np.max(abs(w['v'][N:,:2]-(q['v'][3*N:4*N,:2]+(q['v'][2*N:3*N,:2]-q['v'][3*N:4*N,:2])*p['slope_interpolation'])))
 assert lim<2e-6,lim
 return {'basin':p['basin'],'water':p['water'],'actual_planar_slope_interpolation_max_m':float(lim),'actual_shared_bottom_vertices':N,'separate_horizontal_surface':True,'no_raised_overlay':True,'depth_m':p['water_depth_m']}
def prove(o,old,retained,removed,layout):
 bs={n:B(q['v']) for n,q in o.items()};new=set(o)-retained
 # All retained identities are the exact historical source or its actual F32 storage; altered stacks never overwrite R5 evidence.
 for n in retained:
  assert np.array_equal(o[n]['f'],old[n]['f']) and (np.array_equal(o[n]['v'],old[n]['v']) or np.array_equal(o[n]['v'],np.asarray(old[n]['v'],dtype='<f4').astype(float))),n
 vol={n:D.closed_component(o[n]['v'],o[n]['f']) for n in new};contacts=[];edge=[];waters=[];watermap={frozenset((v['basin'],v['water'])):v for v in layout['water_pairs']}
 names=sorted(o);bounds=np.array([bs[n]for n in names]);disj=hashlib.sha256();disjoint_count=0;overlap=[];contact_failures=[]
 for i,n in enumerate(names):
  d=np.minimum(bounds[i,1],bounds[i+1:,1])-np.maximum(bounds[i,0],bounds[i+1:,0])
  for j in range(i+1,len(names)):
   m=names[j]
   if n in retained and m in retained:continue
   delta=d[j-i-1]
   if np.any(delta<0):
    disjoint_count+=1;disj.update((n+'\0'+m+'\0').encode());disj.update(np.asarray(delta,dtype='<f8').tobytes());continue
   overlap.append((n,m,delta))
 for n,m,d in overlap:
  lo=np.maximum(bs[n][0],bs[m][0]);hi=np.minimum(bs[n][1],bs[m][1]);axes=np.flatnonzero(d==0)
  wp=watermap.get(frozenset((n,m)))
  if wp is not None:
   waters.append(water_seat(o[wp['basin']],o[wp['water']],wp));continue
  if len(axes)>=2:edge.append([n,m,axes.tolist()]);continue
  if len(axes)==1:
   ax=int(axes[0]);aa,an=R.plane_area(o[n],ax,float(lo[ax]),lo,hi);bb,bn=R.plane_area(o[m],ax,float(lo[ax]),lo,hi);rect=float(np.prod([d[i]for i in range(3)if i!=ax]))
   # Exact full coverage of one seat, or identical actual triangulated face set (round tank cap).
   full=abs(aa-rect)<1e-8 or abs(bb-rect)<1e-8
   if not full:
    a=exact_face_tokens(o[n],ax,float(lo[ax]));b=exact_face_tokens(o[m],ax,float(lo[ax]));full=bool(a) and a==b and abs(aa-bb)<1e-8
   if not (full and min(aa,bb)>1e-5):
    contact_failures.append({'a':n,'b':m,'reason':'unproved positive seat','area_a':aa,'area_b':bb,'rect':rect});continue
   contacts.append({'a':n,'b':m,'axis':ax,'plane':float(lo[ax]),'area_m2':min(aa,bb),'triangles_a':an,'triangles_b':bn,'bounds':[lo.tolist(),hi.tolist()]});continue
  contact_failures.append({'a':n,'b':m,'reason':'unproved positive AABB penetration','delta':d.tolist()})
 assert not contact_failures,('strict R6 contact failures',len(contact_failures),contact_failures[:80])
 # All retained graph contacts exact from previously proved R5 lineage unless affected by removed geometry.
 oldproof=json.loads((PRE/'SOURCE_GEOMETRY_PROOF.json').read_text())
 p4=oldproof['prior_R4_anchor_exact'];p3=p4['prior_anchor_exact']
 rows=p3['prior_base_geometry_exact_replay']['exact_coplanar_contacts']+p3['positive_new_contacts']+p4['positive_new_contacts']+oldproof['positive_new_contacts']
 graph=collections.defaultdict(set)
 for c in rows+contacts:
  a,b=c['a'],c['b']
  if a in o and b in o:graph[a].add(b);graph[b].add(a)
 for w in waters:graph[w['basin']].add(w['water']);graph[w['water']].add(w['basin'])
 seen={'Entry_floor'};todo=list(seen)
 while todo:
  for n in graph[todo.pop()]-seen:seen.add(n);todo.append(n)
 assert seen==set(o),(sorted(set(o)-seen),'unrooted source assembly')
 # Protected old anchor passage and SouthMid door remain free of new geometry. Old R5 main route floor replaced/proved below.
 protected=p3['route_prisms']+[p4['connected_front_sidewalk_route']]+[r for r in oldproof['new_actual_clear_routes']if r['name']=='actual_south_door']
 for rr in protected:
  lo,hi=np.asarray(rr['bounds']);assert all(np.any(np.minimum(bs[n][1],hi)-np.maximum(bs[n][0],lo)<0)for n in new),(rr,'new geometry intersects old protected body')
 routes=[]
 for rr in layout['new_routes']:
  lo=np.asarray(rr['lo'],float).copy();hi=np.asarray(rr['hi'],float).copy();lo[2]=bs['Alley_asphalt_panel_1'][1,2];hi[2]=lo[2]+2.1;support=[n for n in layout['road_names'] if n in o and not np.any(np.minimum(bs[n][1],hi)-np.maximum(bs[n][0],lo)<0)]
  area=math.fsum(R.plane_area(o[n],2,float(lo[2]),lo,hi)[0]for n in support);want=float(np.prod((hi-lo)[:2]));assert abs(area-want)<1e-8,(rr,area,want)
  for n,q in o.items():
   if n in support:continue
   if np.any(np.minimum(bs[n][1],hi)-np.maximum(bs[n][0],lo)<0):continue
   raise AssertionError((rr['name'],n,'route overlap'))
  routes.append({'name':rr['name'],'bounds':[lo.tolist(),hi.tolist()],'support_names':support,'area_m2':area,'continuous_proven_body':True})
 extent=B(np.concatenate([q['v']for q in o.values()]));assert np.all(extent[1,:2]-extent[0,:2]<=30) and max(len(q['f'])for q in o.values())<17000
 assert len(waters)==2 and len(layout['new_lamps'])==1
 ground=[n for n in o if bs[n][1,2]<=1e-6];thin=[n for n in o if n not in ground and ('cable' in n.lower() or 'sag_span' in n.lower() or '_AC_'in n or '_gallery_'in n or 'Lantern' in n)]
 mass={}
 for n in o:
  if n in ground or n in thin:continue
  mass[n]=('SouthWestR6' if n.startswith('SouthWest_') else 'SouthEastR6' if n.startswith('SouthEast_') else 'Central_service_connector' if n.startswith('R6_service_gantry') else next((k for k in ('NorthWest','NorthEast','SouthWestR6','SouthEastR6','WestTerminal','EastTerminal','SouthMid')if n.startswith(k)),'R4_historical_anchor'))
 return {'state':'R6_SOURCE_URBAN_DEPTH_NOT_ACTUAL','historical_R5_source_sha256':layout['historical_proof_sha256'],'prior_diagnostic_note_sha256':layout['prior_diagnostic_note_sha256'],'retained_R5_count':len(retained),'removed_R5_reworked':sorted(removed),'new_parts_count':len(new),'all_rooted':sorted(seen),'new_geometry':{n:{'role':o[n]['role'],'bounds':bs[n].tolist(),'triangles':len(o[n]['f']),'components':vol[n],'vertex_F32_sha256':hashlib.sha256(np.asarray(o[n]['v'],dtype='<f4').tobytes()).hexdigest(),'triangles_SHA256':hashlib.sha256(np.asarray(o[n]['f'],dtype='<i8').tobytes()).hexdigest()} for n in sorted(new)},'positive_contacts':contacts,'exact_disjoint_pair_count':disjoint_count,'exact_disjoint_delta_digest':disj.hexdigest(),'edge_only_no_support':edge,'physical_water_basin_seats':waters,'all_original_protected_routes_clear':True,'new_route_proofs':routes,'site_extent':extent.tolist(),'main_clear_width':layout['main_clear_width'],'actual_urban_length':layout['actual_urban_length'],'cross_street_width':layout['cross_street_width'],'actual_geometry_count':len(o),'triangles_total':sum(len(x['f'])for x in o.values()),'max_triangles':max(len(x['f'])for x in o.values()),'new_lamps':layout['new_lamps'],'facades':layout['facades'],'ground_names':ground,'thin_names':thin,'mass_labels':mass,'no_actual_art_no_city_claim':True}
# Early source-only sanity, not native validation: compare exact F32 geometry against frozen R6 bounds and protected routes.
def draft_sanity(o,layout):
 prior=P.parent/'candidate_facade_alley_r6c_urban_depth_source';a=json.loads((prior/'SOURCE_GEOMETRY_PROOF.json').read_text());bs={n:B(q['v']) for n,q in o.items()};assert not any(n.startswith('R6_service_gantry')for n in o)
 oldnew=a['new_geometry'];changed=[n for n in o if n not in oldnew or oldnew[n]['vertex_F32_sha256']!=hashlib.sha256(np.asarray(o[n]['v'],dtype='<f4').tobytes()).hexdigest()];delta=[n for n in changed if n.startswith(('WestTerminal','EastTerminal','WestTurn','EastTurn','WestFar','EastFar','West_R7_','East_R7_','West_terminal_footing','East_terminal_footing'))];assert delta
 for n in delta:
  q=o[n];assert len(q['f'])<17000 and np.isfinite(q['v']).all() and np.all(bs[n][1]>bs[n][0]),n
 # Coarse AABB positive overlap report for changed solids (not source proof). No silently ignored collisions.
 names=list(o);arr=np.array([bs[n]for n in names]);coll=[];contacts=[]
 for n in delta:
  lo,hi=bs[n];over=np.minimum(hi,arr[:,1])-np.maximum(lo,arr[:,0]);ix=np.where(np.all(over>2e-6,axis=1))[0]
  for j in ix:
   m=names[j]
   if m!=n and (m not in delta or n<m):coll.append([n,m,over[j].tolist()])
  # Exact source face seats for structural ground/floor/wall solids: AABB coplanar contact candidates only.
  ix=np.where((np.sum(abs(over)<=2e-6,axis=1)==1)&(np.sum(over>2e-6,axis=1)==2))[0]
  if len(ix):contacts.append(n)
 routes=[]
 for rr in a['new_route_proofs']:
  lo,hi=np.asarray(rr['bounds']);hits=[n for n in delta if np.all(np.minimum(bs[n][1],hi)-np.maximum(bs[n][0],lo)>2e-6)];routes.append([rr['name'],hits])
 for rr in layout['new_routes']:
  if 'R7_' not in rr['name']:continue
  lo,hi=np.asarray(rr['lo']),np.asarray(rr['hi']);hits=[n for n in o if np.all(np.minimum(bs[n][1],hi)-np.maximum(bs[n][0],lo)>2e-6)];routes.append([rr['name'],hits])
 return {'state':'R7_EARLY_ART_SOURCE_DRAFT_SANITY_NOT_NATIVE_NOT_AAA','source_part_count':len(o),'source_triangles':sum(len(q['f'])for q in o.values()),'largest_source_part_triangles':max(len(q['f'])for q in o.values()),'changed_context_part_count':len(delta),'coarse_AABB_positive_overlap_candidates':coll,'positive_AABB_face_seat_candidate_count':len(contacts),'route_candidate_penetrations':routes,'gantry_parts_remaining':0,'extent':B(np.concatenate([q['v']for q in o.values()])).tolist(),'facades':layout['facades'],'scope':'Source-mode AABB diagnostic; no exact triangle proof, native, FBX, rendering or quality approval.'}
if __name__=='__main__':
 o,old,ret,rem,ll=make();q=draft_sanity(o,ll);print(json.dumps(q),flush=True)
