"""Conditional structured gateway and urban overpass from measured source envelopes, no Blender."""
from pathlib import Path
import json,hashlib,itertools,collections
import numpy as np
H=Path(__file__).resolve().parent;W=H.parent;S=W/'far_gateway_R3_envelope_source';F=W/'far_district_R2_source'
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def read(p):return json.load(open(p))
env=read(S/'GATEWAY_ENVELOPE_PLAN.json');old=read(F/'FAR_DISTRICT_PLAN.json');E=env['conditional_envelopes'];Y=float(env['exact_old_seam_y'])
assert abs(Y-56.20000076293945)<1e-8 and env['old_far_source_positive_AABB_overlap']==0
parts={};arrays={};links={}
def prism(n,axis,a,b,poly,role,roots):
 n='GatewayR4_'+n;assert n not in parts
 P=np.array(poly,float); area=np.sum(P[:,0]*np.roll(P[:,1],-1)-P[:,1]*np.roll(P[:,0],-1));P=P if area>0 else P[::-1]
 for i in range(len(P)):
  u=P[(i+1)%len(P)]-P[i];v=P[(i+2)%len(P)]-P[(i+1)%len(P)]
  assert u[0]*v[1]-u[1]*v[0]>=-1e-9,(n,P)
 m=len(P);V=np.zeros((2*m,3),np.float32);other=[i for i in range(3)if i!=axis]
 for i,p in enumerate([a,b]):V[i*m:(i+1)*m,axis]=p;V[i*m:(i+1)*m,other]=P
 F=[]
 for i in range(1,m-1):F.extend([(0,i+1,i),(m,m+i,m+i+1)])
 for i in range(m):
  j=(i+1)%m;F.extend([(i,j,j+m),(i,j+m,i+m)])
 F=np.array(F,np.int32)
 if axis==1:F=F[:,::-1].copy()
 vv=V[F].astype(float);norm=np.cross(vv[:,1]-vv[:,0],vv[:,2]-vv[:,0]);norm/=np.linalg.norm(norm,axis=1)[:,None]
 UV=np.zeros((len(F),3,2),np.float32);cap=2*(m-2);chartgroups=[list(range(0,cap,2)),list(range(1,cap,2))]+[[ii,ii+1]for ii in range(cap,len(F),2)]
 for ids in chartgroups:
  N=norm[ids[0]];anchor=vv[ids[0],0];X=np.array([1.,0.,0.])if abs(N[0])<.9 else np.array([0.,1.,0.]);X-=N*(X@N);X/=np.linalg.norm(X);YY=np.cross(N,X)
  for ii in ids:
   assert norm[ii]@N>1-1e-6
   UV[ii]=np.column_stack([(vv[ii]-anchor)@X,(vv[ii]-anchor)@YY])/2.
 e=collections.Counter(tuple(sorted((int(f[i]),int(f[(i+1)%3]))))for f in F for i in range(3));assert set(e.values())=={2}
 volume=np.einsum('ij,ij->i',vv[:,0],np.cross(vv[:,1],vv[:,2])).sum()/6;assert volume>0
 err=max(abs(np.linalg.norm(V[f[i]]-V[f[(i+1)%3]])-2*np.linalg.norm(q[i]-q[(i+1)%3]))for f,q in zip(F,UV)for i in range(3));assert err<5e-6
 for i,j in itertools.combinations(range(len(F)),2):
  shared=set(F[i])&set(F[j])
  if len(shared)==2 and norm[i]@norm[j]>.999999:
   for v in shared:assert np.linalg.norm(UV[i,list(F[i]).index(v)]-UV[j,list(F[j]).index(v)])<5e-6
 arrays[n+'_V']=V;arrays[n+'_F']=F;arrays[n+'_UV']=UV
 parts[n]={'role':role,'bounds':[V.min(0).tolist(),V.max(0).tolist()],'triangles':len(F),'volume_m3':float(volume),'physical_metric_UV_error_m':float(err),'declared_root_ids':list(roots)}
def box(n,lo,hi,role,roots):
 prism(n,0,lo[0],hi[0],[(lo[1],lo[2]),(hi[1],lo[2]),(hi[1],hi[2]),(lo[1],hi[2])],role,roots)
# Site grade, exact original north seam. Roads/decks meet at positive faces with no overlap.
box('Site_Bearing',[-39,Y,-.42],[2,76,-.25],'bearing',['old_FAR_W_bearing','old_FAR_N_bearing'])
rampY=Y+1.25
prism('Road_ShallowRamp',0,-31.9,-28.7,[(Y,-.25),(rampY,-.25),(rampY,-.05),(Y,0)],'asphalt',['Site_Bearing','old_FAR_W_north_walk'])
box('Road_Longitudinal',[-31.9,rampY,-.25],[-28.7,66.1,-.05],'asphalt',['Site_Bearing','Road_ShallowRamp'])
box('Road_EastDogleg',[-31.9,66.1,-.25],[-18.2,69.3,-.05],'asphalt',['Site_Bearing','Road_Longitudinal'])
box('Road_EastTurn',[-21.4,69.3,-.25],[-18.2,76,-.05],'asphalt',['Site_Bearing','Road_EastDogleg'])
# Holes exactly cover roads; full continuous physical bearing/parcel surfaces from old seam; 1.05m walking strips at structures.
siteRects=[('WestLong',-39,-31.9,Y,66.1),('EastLong',-28.7,2,Y,66.1),('WestDogleg',-39,-31.9,66.1,69.3),('EastDogleg',-18.2,2,66.1,69.3),('WestNorth',-39,-21.4,69.3,76),('EastNorth',-18.2,2,69.3,76)]
for n,x0,x1,y0,y1 in siteRects:box('Site_Parcel_'+n,[x0,y0,-.25],[x1,y1,0],'parcel',['Site_Bearing'])
# Structural parts use physically measured wall/footprint coordinates. Separate skins behind heavy jambs, no repeated window grid.
# All structural slabs are full rectangular foundation/roof templates; old route and bridge floor support remain explicit.
def shell_floor(tag,x0,x1,y0,y1,z0,z1,role,roots):
 n=f'{tag}_Slab_{z1:.2f}'.replace('.','p');box(n,[x0,y0,z0],[x1,y1,z1],role,roots);return n
def localbox(tag,side,u0,u1,a,b,z0,z1,role,roots):
 # a,b positive inward depth measured from actual exterior face.
 x0,x1,y0,y1=wallbounds[tag]
 if side=='S':lo=[u0,y0+a,z0];hi=[u1,y0+b,z1]
 elif side=='N':lo=[u0,y1-b,z0];hi=[u1,y1-a,z1]
 elif side=='W':lo=[x0+a,u0,z0];hi=[x0+b,u1,z1]
 else:lo=[x1-b,u0,z0];hi=[x1-a,u1,z1]
 box(tag+'_side_'+side+'_'+str(localbox.counter),lo,hi,role,roots);n=tag+'_side_'+side+'_'+str(localbox.counter);localbox.counter+=1;return n
localbox.counter=0
wallbounds={}
openings=[]
# Different bay spans/planes are deliberately asymmetric, not a parametric repeated apartment grid.
def wall_level(tag,side,z0,z1,cuts,modes,bottom,bridge=None):
 assert len(cuts)==len(modes)+1
 cuts=list(cuts)
 if side in ('E','W'):
  x0,x1,y0,y1=wallbounds[tag];cuts[0]=y0+.97;cuts[-1]=y1-.97
 # structural end points use physical bay junction width from real footprint; consecutive columns are nonoverlap.
 cols=[]
 for i,x in enumerate(cuts):
  width=(1.90 if side in ('S','N') else .46) if i in(0,len(cuts)-1)else (.36 if i%2 else .56)
  lo=x if i==0 else max(x-width/2,(cuts[i-1]+x)/2);hi=x if i==len(cuts)-1 else min(x+width/2,(cuts[i+1]+x)/2)
  # Each side own ends trimmed by corner offset handled by supplied cuts.
  if hi-lo<.1:raise AssertionError((tag,side,lo,hi))
  cols.append((lo,hi,localbox(tag,side,lo,hi,0,.42,z0,z1,'cast_column',[bottom])))
 roots=cols[:]
 for i,(mode,left,right) in enumerate(zip(modes,cols,cols[1:])):
  u=left[1];U=right[0]
  if U-u<.015:assert mode!='bridge';continue
  if U-u<.32:assert mode!='bridge';mode='blind'
  root=[left[2],right[2],bottom]
  top=z1-.38
  lint=localbox(tag,side,u,U,0,.36,top,z1,'cast_beam',root)
  root+=[lint]
  if mode=='bridge':
   # Actual walkable opening across exact deck at z6.3; no sill and head high enough.
   openings.append({'tag':tag,'side':side,'u':[u,U],'z':[z0,top],'kind':'bridge_transfer'});continue
  if mode=='open':
   # Deep loading/service void: solid back wall only 0.82m behind facade, no fake black aperture; return piers physically remain.
   # One side bay kept genuinely passable at ground; template interior empty by design.
   openings.append({'tag':tag,'side':side,'u':[u,U],'z':[z0,top],'kind':'ground_service_access'});continue
  if mode=='blind':
   localbox(tag,side,u,U,.12,.42,z0,top,'cast_field',root);continue
  sill=0 if mode=='shutter' else min(.70,(top-z0)*.3)
  if sill>0:root+=[localbox(tag,side,u,U,0,.32,z0,z0+sill,'cast_sill',root)]
  if mode in ('recess','shutter','vent','slot'):
   depth={'recess':.91,'shutter':.77,'vent':.65,'slot':.63}[mode]
   for uu,vv in [(u,u+.09),(U-.09,U)]:root+=[localbox(tag,side,uu,vv,.36,depth,z0+sill,top,'cast_field',root)]
  if mode=='recess':
   # True 0.78m setback, no opaque front fake window; deep mechanical alcove.
   localbox(tag,side,u+.09,U-.09,.78,.91,z0+sill,top,'recess_dark',root);continue
  if mode=='shutter':
   back=localbox(tag,side,u+.09,U-.09,.67,.77,z0,top,'steel_dark',root)
   for k in range(10):
    a=z0+.07+k*(top-z0-.12)/10;localbox(tag,side,u+.10,U-.10,.59,.675,a,a+.11,'sheet_rust',[back])
  elif mode=='vent':
   back=localbox(tag,side,u+.09,U-.09,.54,.65,z0+sill,top,'recess_dark',root)
   # broad horizontal mechanical fins, not facade-wide window grids.
   for k in range(5):
    z=z0+sill+.10+k*(top-z0-sill-.16)/5;localbox(tag,side,u+.10,U-.10,.34,.55,z,z+.12,'dark_steel',[back])
  elif mode=='slot':
   # Narrow high industrial opening; no repeated broad glazing bands.
   mid=(u+U)/2;w=min(.52,(U-u)*.34)
   lwing=localbox(tag,side,u+.09,mid-w/2-.035,.15,.42,z0+sill,top,'cast_field',root);rwing=localbox(tag,side,mid+w/2+.035,U-.09,.15,.42,z0+sill,top,'cast_field',root)
   back=localbox(tag,side,mid-w/2,mid+w/2,.52,.63,z0+sill,top,'glass_dark',root)
   localbox(tag,side,mid-w/2-.035,mid-w/2,.34,.56,z0+sill,top,'dark_steel',[back,lwing]);localbox(tag,side,mid+w/2,mid+w/2+.035,.34,.56,z0+sill,top,'dark_steel',[back,rwing])
 return [q[2]for q in cols]
def build_structure(tag,b,levels,patterns,groundroot):
 lo,hi=np.asarray(b);x0,y0=lo[:2];x1,y1=hi[:2];wallbounds[tag]=(x0,x1,y0,y1)
 roots=[groundroot];last=shell_floor(tag,x0,x1,y0,y1,lo[2],lo[2]+.18,'cast_base',roots)
 allcols=[]
 for j,(zlow,ztop) in enumerate(zip(levels,levels[1:])):
  z0=zlow+.18 if j==0 else zlow;z1=ztop-.18
  layercols=[]
  for side,(cuts,modes)in patterns[j].items():
   layercols+=wall_level(tag,side,z0,z1,cuts,modes,last)
  last=shell_floor(tag,x0,x1,y0,y1,z1,ztop,'cast_slab',layercols)
  allcols+=layercols
 return last
# West forecourt: large cast bands, side loading void and vertical vent shaft, upper bridge access opening at z6.3.
# S/N full x span, E/W exclude actual .42m end to avoid corner interpenetration.
west=E['west_plant_forecourt'];x0,y0,z=west[0];x1,y1,_=west[1]
U=[x0,x0+2.1,x1];V=[y0+.42,61.1-.22,63.5+.22,y1-.42]
P0={'S':(U,['blind','shutter']),'N':([x0,x1],['blind']),'W':([y0+.42,y0+3.3,y1-.42],['blind','vent']),'E':([y0+.42,y0+2.7,y1-.42],['open','shutter'])}
P1={'S':([x0,x0+3.4,x1],['vent','blind']),'N':([x0,x1],['blind']),'W':([y0+.42,y1-.42],['blind']),'E':([y0+.42,y0+3.4,y1-.42],['blind','recess'])}
P2={'S':([x0,x1],['blind']),'N':([x0,x1],['blind']),'W':([y0+.42,y1-.42],['vent']),'E':(V,['blind','bridge','vent'])}
P3={'S':([x0,x0+2.2,x1],['slot','blind']),'N':([x0,x1],['blind']),'W':([y0+.42,y0+4.5,y1-.42],['blind','vent']),'E':([y0+.42,y0+3.2,y1-.42],['vent','blind'])}
westroof=build_structure('WestPlant',west,[0,3.35,6.3,9.5,12.8],[P0,P1,P2,P3],'Site_Parcel_WestLong')
# East exchange podium: deeper large service void south, different mass cadence with thicker blind slabs, no cute glazing.
east=E['east_exchange_podium'];x0,y0,z=east[0];x1,y1,_=east[1]
B0={'S':([x0,x0+2.0,x0+5.45,x1],['blind','open','shutter']),'N':([x0,x1],['blind']),'W':([y0+.42,y0+3.0,y1-.42],['shutter','open']),'E':([y0+.42,y1-.42],['blind'])}
B1={'S':([x0,x0+4.65,x1],['recess','blind']),'N':([x0,x1],['blind']),'W':([y0+.42,y0+4.6,y1-.42],['vent','blind']),'E':([y0+.42,y1-.42],['vent'])}
B2={'S':([x0,x0+2.2,x1],['slot','blind']),'N':([x0,x1],['blind']),'W':([y0+.42,61.1-.22,63.5+.22,y1-.42],['blind','bridge','recess']),'E':([y0+.42,y1-.42],['blind'])}
B3={'S':([x0,x0+5.4,x1],['vent','blind']),'N':([x0,x1],['blind']),'W':([y0+.42,y0+3.6,y1-.42],['blind','vent']),'E':([y0+.42,y1-.42],['recess'])}
eastroof=build_structure('EastExchange',east,[0,3.6,6.3,9.5,12.2],[B0,B1,B2,B3],'Site_Parcel_EastLong')
# Stepped towers: large blind service planes and uncommon tall slit, different skylines.
def tower(tag,b,levels,base):
 x0,y0,_=b[0];x1,y1,_=b[1];xy=[x0,x1];yy=[y0+.42,y1-.42];patterns=[]
 for i in range(len(levels)-1):
  patterns.append({'S':(xy,['vent'if i%2==0 else'blind']),'N':(xy,['blind']),'E':(yy,['vent'if i==0 else'blind']),'W':(yy,['slot'if i==1 else'recess'])})
 return build_structure(tag,b,levels,patterns,base)
weststack=tower('WestProcessStack',E['west_process_stack_setback'],[12.8,15.9,18.5],westroof)
easttower=tower('EastSetbackStack',E['east_exchanger_setback_tower'],[12.2,15.3,18.6,21.5],eastroof)
# Terminal dogleg hall: broad asymmetric closure mass; visible south entrance recessed, never obstruct route.
terminal=E['terminal_dogleg_mass'];x0,y0,_=terminal[0];x1,y1,_=terminal[1]
Q0={'S':([x0,-34.9,-30.1,-26.4,x1],['blind','open','shutter','blind']),'N':([x0,x1],['blind']),'W':([y0+.42,y1-.42],['vent']),'E':([y0+.42,y1-.42],['open'])}
Q1={'S':([x0,-32.9,-27.6,x1],['blind','recess','vent']),'N':([x0,x1],['blind']),'W':([y0+.42,y1-.42],['blind']),'E':([y0+.42,y1-.42],['vent'])}
Q2={'S':([x0,-35.0,-28.0,x1],['vent','blind','recess']),'N':([x0,x1],['blind']),'W':([y0+.42,y1-.42],['blind']),'E':([y0+.42,y1-.42],['blind'])}
Q3={'S':([x0,-31.6,x1],['blind','vent']),'N':([x0,x1],['blind']),'W':([y0+.42,y1-.42],['recess']),'E':([y0+.42,y1-.42],['slot'])}
terminalroof=build_structure('TerminalDogleg',terminal,[0,4.0,7.4,11.2,15],[Q0,Q1,Q2,Q3],'Site_Parcel_WestNorth')
terminalupper=tower('TerminalSetbackStack',E['terminal_setback_upper'],[15,18.7,22.3,25.8],terminalroof)
# Distant eastern support mass: intentionally broad monolithic industrial slab, stepped secondary tower, no grid.
eastmass=E['east_secondary_mass_distant'];x0,y0,_=eastmass[0];x1,y1,_=eastmass[1];R=[]
for i in range(5):
 R.append({'S':([x0,x0+6,x1],['blind','vent'if i%2==0 else'recess']),'N':([x0,x1],['blind']),'W':([y0+.42,y0+6.5,y1-.42],['open'if i==0 else'blind','vent']),'E':([y0+.42,y1-.42],['blind'])})
eastmassroof=build_structure('EastRemoteProcess',eastmass,[0,4.6,9.3,14.1,18.9,24],R,'Site_Parcel_EastLong')
eastrear=tower('EastRearPlantStack',E['rear_east_plant_tower'],[24,27.4,31.4],eastmassroof)
# Physical transfer bridge span between actual opposite masses, no support in road.
# Exact floor slabs meet bridge deck z6.30. Full-span open truss and roof; supported by massive seat jambs from side masonry.
BX0,BX1=-32.95,-27.65;BY0,BY1=61.1,63.5
box('Bridge_MainDeck',[BX0,BY0,6.04],[BX1,BY1,6.30],'cast_slab',['WestPlant_Slab_6p30','EastExchange_Slab_6p30'])
# Side chords and deck edge rails, open lattice with true physical seat on slab.
for side,y in [('S',BY0+.12),('N',BY1-.12)]:
 box('Bridge_LowerChord_'+side,[BX0+.02,y-.11,6.17],[BX1-.02,y+.11,6.42],'steel_dark',['Bridge_MainDeck'])
 box('Bridge_UpperChord_'+side,[BX0+.02,y-.11,8.78],[BX1-.02,y+.11,9.03],'steel_dark',['Bridge_RoofCap'])
 for j,x in enumerate(np.linspace(BX0+.13,BX1-.13,5)):
  box(f'Bridge_Column_{side}_{j}',[x-.095,y-.095,6.39],[x+.095,y+.095,8.81],'rust_frame',['Bridge_LowerChord_'+side,'Bridge_UpperChord_'+side])
 # Diagonal bracing as physical formed quadrilateral, open service slots.
 for j,(x,z)in enumerate(zip(np.linspace(BX0+.13,BX1-.13,5)[:-1],np.linspace(BX0+.13,BX1-.13,5)[1:])):
  poly=[(x+.05,6.42),(x+.18,6.42),(z-.03,8.80),(z-.16,8.80)]if j%2==0 else[(x+.03,8.80),(x+.16,8.80),(z-.05,6.42),(z-.18,6.42)]
  prism(f'Bridge_Diagonal_{side}_{j}',1,y-.08,y+.08,poly,'rust_frame',['Bridge_LowerChord_'+side,'Bridge_UpperChord_'+side,f'Bridge_Column_{side}_{j}',f'Bridge_Column_{side}_{j+1}'])
 # Rail infill lower 1.05m on outer edge only, so actual source deck interior is clear.
 yg=y+(.19 if side=='S'else -.19)
 box('Bridge_GuardTop_'+side,[BX0+.025,yg-.05,7.26],[BX1-.025,yg+.05,7.35],'dark_steel',[f'Bridge_GuardPost_{side}_{j}'for j in range(10)])
 for j,x in enumerate(np.linspace(BX0+.40,BX1-.40,10)):
  box(f'Bridge_GuardPost_{side}_{j}',[x-.027,yg-.027,6.288],[x+.027,yg+.027,7.28],'dark_steel',['Bridge_MainDeck','Bridge_GuardTop_'+side])
# Upper roof a substantial stepped side sheet cap, broad visible silhouette but not opaque full wall.
box('Bridge_RoofCap',[BX0,BY0,9.00],[BX1,BY1,9.20],'sheet_worn',['Bridge_UpperChord_S','Bridge_UpperChord_N'])
# Lower braces below the deck attach to opposite building structure, still above 5.5m protected road head.
for side,sign,x in [('W',1,BX0),('E',-1,BX1)]:
 for i,y in enumerate([BY0+.22,BY1-.22]):
  prism(f'Bridge_Seat_{side}_{i}',1,y-.18,y+.18,[(x-sign*.012,5.50),(x+sign*.46,6.02),(x+sign*.46,6.11),(x-sign*.012,6.11)],'cast_column',['Bridge_MainDeck','WestPlant_Slab_6p30'if side=='W'else'EastExchange_Slab_6p30',('WestPlant_side_E_84'if side=='W'else 'EastExchange_side_W_230'if i==0 else'EastExchange_side_W_240')])
# Visible overhead ducts under bridge in exact permitted height range; no road obstruction.
for i,y in enumerate([61.72,62.90]):
 box(f'Bridge_UndersideDuct_{i}',[BX0+.04,y-.17,5.67],[BX1-.04,y+.17,6.06],'rust_frame',['Bridge_MainDeck'])
 for j,x in enumerate(np.linspace(BX0+.3,BX1-.3,6)):
  box(f'Bridge_DuctCollar_{i}_{j}',[x-.035,y-.19,5.65],[x+.035,y+.19,6.08],'dark_steel',[f'Bridge_UndersideDuct_{i}','Bridge_MainDeck'])
# Broad sign affixed to bridge fascia, visibly DEAD glyph sign, not neon.
box('Bridge_SignPlate',[BX0+1.25,BY0+.002,8.48],[BX0+3.72,BY0+.035,8.93],'sign_base',['Bridge_UpperChord_S','Bridge_Column_S_1','Bridge_Column_S_2'])
for i,(x,z,dx,dz)in enumerate([(1.46,8.59,.42,.07),(1.46,8.67,.075,.17),(1.94,8.59,.38,.07),(2.16,8.68,.075,.15),(2.58,8.78,.44,.07),(2.58,8.61,.075,.16),(3.18,8.60,.28,.08)]):
 box(f'Bridge_SignGlyph_{i}',[BX0+x,BY0,z],[BX0+x+dx,BY0+.004,z+dz],'sign_paint',['Bridge_SignPlate'])
# Roof industrial equipment pods with visibly different silhouettes instead of generic small huts.
def tank(n,axis,a,b,c,r,role,roots):
 t=np.linspace(0,2*np.pi,16,endpoint=False);prism(n,axis,a,b,np.array(c)+r*np.c_[np.cos(t),np.sin(t)],role,roots)
for tag,roof,b,variant in [('WestProcessStack',weststack,E['west_process_stack_setback'],0),('EastSetbackStack',easttower,E['east_exchanger_setback_tower'],1),('TerminalSetbackStack',terminalupper,E['terminal_setback_upper'],2),('EastRearPlantStack',eastrear,E['rear_east_plant_tower'],3)]:
 x0,y0,_=b[0];x1,y1,z=b[1];cx=x0+.60+(x1-x0)*.15;cy=y0+.60+(y1-y0)*.26
 # low plant, asym parapet, piping on actual roof slab. Do not extend beyond established query z32.5.
 h=.70 if variant==3 else 1.0
 box(tag+'_PlantFoot',[cx-.22,cy-.45,z-.012],[cx+1.15,cy+.48,z+.20],'cast_slab',[roof])
 tank(tag+'_Tank',0,cx-.16,cx+1.05,(cy,z+.45),.32,'tank_steel',[tag+'_PlantFoot'])
 box(tag+'_OffsetVent',[cx+.90,cy+.55,z-.012],[cx+1.44,cy+1.05,z+h],'steel_dark',[roof])
 # Roof-side oxidized moss cluster at an actual slab seam.
 box(tag+'_MossSeat',[x0+.22,y1-.65,z-.006],[x0+.75,y1-.23,z+.08],'moss_dark',[roof])
# Visible hero-side architectural depth: deep cast/steel vertical service fins on near West/East side shoulder.
# Explicit physical anchor blocks straddle exact existing new slab edge; bridge opening y61.1..63.5 deliberately clear.
for tag,x,sgn,ys,levels0 in [('EastExchange',E['east_exchange_podium'][0][0],-1,[58.47,59.08,59.72,60.30,64.26],(6.3,9.5,12.2)),('WestPlant',E['west_plant_forecourt'][1][0],1,[58.69,59.37,60.03,64.33],(6.3,9.5,12.8))]:
 for i,y in enumerate(ys):
  dep=(.40,.58,.32,.50,.41)[i];z0=levels0[0]+.12;z1=levels0[-1]-(.42,.17,.63,.25,.35)[i]
  for j,zlev in enumerate(levels0[:-1]):
   aa,bb=sorted([x-sgn*.012,x+sgn*.17]);box(f'{tag}_FinSeat_{i}_{j}',[aa,y-.075,zlev-.04],[bb,y+.075,zlev+.07],'rust_frame',[f'{tag}_Slab_{zlev:.2f}'.replace('.','p')])
  # taper depth at top, not another glazing cadence. All parts above 6.3m.
  prism(f'{tag}_VerticalServiceRib_{i}',1,y-.074,y+.074,[(x+sgn*.11,z0),(x+sgn*dep,z0+.22),(x+sgn*dep,z1-.32),(x+sgn*.20,z1),(x+sgn*.11,z1)],'steel_dark',[f'{tag}_FinSeat_{i}_{j}'for j in range(len(levels0)-1)])
# Thick visible rail-side integrated electrical trunks on West shoulder; mounted through slab at 3.35 and 6.3, no road obstruction.
x=E['west_plant_forecourt'][1][0]
for i,(y,z,rad)in enumerate([(58.72,4.20,.18),(59.34,4.66,.14),(60.03,5.12,.21)]):
 box(f'WestPlant_UtilityMount_{i}',[x-.012,y-.15,3.29],[x+.27,y+.15,3.43],'rust_frame',['WestPlant_Slab_3p35'])
 box(f'WestPlant_UtilityRiser_{i}',[x+.19,y-.11,3.38],[x+.39,y+.11,z+.11],'metal_panel',[f'WestPlant_UtilityMount_{i}'])
 tank(f'WestPlant_UtilityElbow_{i}',1,y-.17,y+.17,(x+.29,z),rad,'tank_steel',[f'WestPlant_UtilityRiser_{i}'])
# Terminal physical loading hood above broad approach opening. Exact old proposed facade face y70.35; four cast piers and slab4.0 remain.
yy=E['terminal_dogleg_mass'][0][1]
for i,xx in enumerate([-34.65,-30.35,-26.67]):
 box(f'Terminal_HoodMount_{i}',[xx-.12,yy-.13,3.86],[xx+.12,yy+.013,4.06],'rust_frame',['TerminalDogleg_Slab_4p00'])
 prism(f'Terminal_HoodBracket_{i}',0,xx-.075,xx+.075,[(yy-.11,3.58),(yy-.69,3.92),(yy-.69,4.04),(yy-.11,4.04)],'dark_steel',[f'Terminal_HoodMount_{i}'])
box('Terminal_HoodRail',[-34.85,yy-.72,3.91],[-26.50,yy-.61,4.08],'rust_frame',[f'Terminal_HoodBracket_{i}'for i in range(3)])
# Folded roof segmented deep dark canopy with visible full-width fascia.
cuts=[-34.85,-33.44,-31.85,-30.10,-28.15,-26.50]
for i,(aa,bb)in enumerate(zip(cuts,cuts[1:])):
 tip=yy-.78+(.015,.07,0,.04,.06)[i]
 prism(f'Terminal_HoodSheet_{i}',0,aa+.005,bb-.005,[(tip,3.94),(tip+.02,4.11),(yy-.07,4.22),(yy-.04,4.06)],'sheet_worn',['Terminal_HoodRail']+[f'Terminal_HoodBracket_{j}'for j in range(3)]+[f'Terminal_HoodMount_{j}'for j in range(3)])
 box(f'Terminal_HoodFascia_{i}',[aa+.015,yy-.735,3.72],[bb-.015,yy-.665,3.98],'metal_panel',['Terminal_HoodRail',f'Terminal_HoodSheet_{i}']+[f'Terminal_HoodBracket_{j}'for j in range(3)])
# Massive nonemitting facade identifier plate on EastExchange south, physically supported at actual 6.3 floor band.
yy=E['east_exchange_podium'][0][1]
xx=-24.8
box('Exchange_DeadBillboardSeat',[xx-1.44,yy-.14,6.20],[xx+1.44,yy+.014,6.44],'rust_frame',['EastExchange_Slab_6p30'])
box('Exchange_DeadBillboardPlate',[xx-1.38,yy-.24,5.85],[xx+1.38,yy-.12,6.78],'sign_base',['Exchange_DeadBillboardSeat'])
for i,(dx,z,w,h)in enumerate([(-1.16,6.00,.50,.09),(-1.16,6.14,.09,.36),(-.46,6.42,.49,.09),(-.46,6.01,.09,.31),(.18,6.11,.51,.09),(.55,6.22,.09,.33),(.83,6.02,.30,.09),(.99,6.15,.09,.34)]):
 box(f'Exchange_DeadGlyph_{i}',[xx+dx,yy-.251,z],[xx+dx+w,yy-.234,z+h],'sign_paint',['Exchange_DeadBillboardPlate'])
# Rare physically visible pale practicals: existing old lights untouched, only two new actual lens meshes.
# Bridge source lamp housing/lens attached underside duct, minimum z5.55 preserves road 5.5m headroom.
box('Bridge_PracticalHousing',[-30.48,61.60,5.57],[-30.12,61.84,5.695],'dark_steel',['Bridge_UndersideDuct_0'])
box('Bridge_PracticalLens',[-30.43,61.645,5.55],[-30.17,61.795,5.581],'glow_a',['Bridge_PracticalHousing'])
# Terminal hood physical lamp, seated underside broad fascia; no new ambient source.
yt=E['terminal_dogleg_mass'][0][1]
box('Terminal_PracticalHousing',[-31.22,yt-.74,3.60],[-30.90,yt-.65,3.754],'dark_steel',['Terminal_HoodFascia_2'])
box('Terminal_PracticalLens',[-31.17,yt-.732,3.582],[-30.95,yt-.658,3.612],'glow_a',['Terminal_PracticalHousing'])
# Measured entrance threshold ramps from actual parcel grade z0 to structural foundation top .18.
# Every ground opening gets a physically seated wedge, kept wholly outside protected road and old seam.
for i,q in enumerate(openings):
 if q['kind']!='ground_service_access':continue
 tag,side=q['tag'],q['side'];u,U=q['u'];x0,x1,y0,y1=wallbounds[tag];ua=u+.05;ub=U-.05;assert ub-ua>.8
 axis=0 if side in ('S','N')else 1;wall=y0 if side=='S'else y1 if side=='N'else x0 if side=='W'else x1;sgn=-1 if side in('S','W')else 1
 # Extend 0.70m outward; avoid same-facing coincident top via exact separate wedge and face seat.
 roots=[f'{tag}_Slab_0p18']
 if tag=='WestPlant':roots+=['Site_Parcel_WestLong']
 elif tag=='EastExchange':roots+=['Site_Parcel_EastLong']
 elif tag=='TerminalDogleg':roots+=['Site_Parcel_WestNorth']
 elif tag=='EastRemoteProcess':roots+=['Site_Parcel_EastLong','Site_Parcel_EastDogleg','Site_Parcel_EastNorth']
 corners=[(wall+sgn*.70,0),(wall,0),(wall,.18)]
 prism(f'ThresholdRamp_{i:02d}',axis,ua,ub,corners,'cast_sill',roots)
# Explicit exact supporting wall component seats observed in source contact audit; mounting penetration ≤14mm, no blanket acceptance.
seat_roots={'GatewayR4_WestPlant_UtilityMount_0': ['GatewayR4_WestPlant_side_E_79'], 'GatewayR4_WestPlant_FinSeat_0_0': ['GatewayR4_WestPlant_side_E_109'], 'GatewayR4_WestPlant_FinSeat_0_1': ['GatewayR4_WestPlant_side_E_151', 'GatewayR4_WestPlant_side_E_155'], 'GatewayR4_WestPlant_FinSeat_1_1': ['GatewayR4_WestPlant_side_E_155'], 'GatewayR4_WestPlant_FinSeat_2_1': ['GatewayR4_WestPlant_side_E_155'], 'GatewayR4_Exchange_DeadBillboardSeat': ['GatewayR4_EastExchange_side_S_255', 'GatewayR4_EastExchange_side_S_258'], 'GatewayR4_EastExchange_FinSeat_0_0': ['GatewayR4_EastExchange_side_W_272'], 'GatewayR4_EastExchange_FinSeat_4_0': ['GatewayR4_EastExchange_side_W_275'], 'GatewayR4_EastExchange_FinSeat_0_1': ['GatewayR4_EastExchange_side_W_304'], 'GatewayR4_EastExchange_FinSeat_4_1': ['GatewayR4_EastExchange_side_W_306'], 'GatewayR4_Terminal_HoodMount_1': ['GatewayR4_TerminalDogleg_side_S_519'], 'GatewayR4_Terminal_HoodMount_2': ['GatewayR4_TerminalDogleg_side_S_524']}
for anchor,roots in seat_roots.items():
 assert parts[anchor]['role']=='rust_frame' and all(parts[r]['role']in('cast_column','cast_sill')for r in roots)
 parts[anchor]['declared_root_ids']+=roots
# Final conditional source geometry; no actual occupancy or render claim.
np.savez_compressed(H/'GATEWAY_ARRAYS.npz',**arrays)
out={'state':'SOURCE_ONLY_STRUCTURED_FAR_GATEWAY_R4_NOT_ACTUAL_NOT_ART','exact_envelope_sha256':sha(S/'GATEWAY_ENVELOPE_PLAN.json'),'exact_far_actual_nat0_model_sha256':env['exact_far_actual_nat0_model_sha256'],'exact_old_seam_y':Y,'parts':parts,'arrays_sha256':sha(H/'GATEWAY_ARRAYS.npz'),'new_triangles':sum(q['triangles']for q in parts.values()),'openings':openings,'physical_practicals':[{'lens':'GatewayR4_Bridge_PracticalLens','source_center_world_m':[-30.30,61.72,5.548],'orientation':'negative_Z','area_m':[.26,.15],'initial_power_W':18,'palette':'pale yellow only'},{'lens':'GatewayR4_Terminal_PracticalLens','source_center_world_m':[-31.06,float(E['terminal_dogleg_mass'][0][1])-.695,3.58],'orientation':'negative_Z','area_m':[.22,.074],'initial_power_W':17,'palette':'pale yellow only'}],'scope':'Large measured conditional gateway with real site bearing, grade and routes; side industrial masses/terminal dogleg/offset stacks and physically supported open transfer bridge across lane. No brick/neon. Two physically seated pale practical lens emitters only; actual lamps conditional. Full actual current occupancy, peer and project geometry/route validation mandatory before Blender.'}
(H/'GATEWAY_PLAN.json').write_text(json.dumps(out,indent=2)+'\n');print(len(parts),out['new_triangles'],out['arrays_sha256'])
