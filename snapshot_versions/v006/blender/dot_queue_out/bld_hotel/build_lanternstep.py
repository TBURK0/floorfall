"""Original Lantern-Step Hotel: offline metric Blender authoring. No inherited mesh or scripts."""
import bpy, math, random, json, shutil
from pathlib import Path
from mathutils import Vector, Matrix
P=Path(__file__).resolve().parent;ROOT=P.parents[1];rng=random.Random(773)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1
groups={};maps={};lights=[];doors=[];slots=[];routes={};treads=[]
def material(name,rgb,rough=.67,metal=0,folder=None,stem=None,emit=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;p.inputs['Emission Color'].default_value=(*rgb,1);p.inputs['Emission Strength'].default_value=emit
 if folder:
  for k,s in [('albedo','Base Color'),('normal_gl','Normal'),('roughness','Roughness')]:
   src=ROOT/folder/f'{stem}_{k}.png';dst=P/src.name
   if not dst.exists():shutil.copyfile(src,dst)
   o=n.new('ShaderNodeTexImage');im=bpy.data.images.load(str(dst),check_existing=True);o.image=im;assert tuple(im.size)==(2048,2048);im.colorspace_settings.name='sRGB' if k=='albedo' else 'Non-Color';maps[im.name]={'file':dst.name,'color_space':im.colorspace_settings.name,'size':[2048,2048]}
   if k=='normal_gl':
    a=n.new('ShaderNodeNormalMap');a.inputs['Strength'].default_value=.29;l.new(o.outputs['Color'],a.inputs['Color']);l.new(a.outputs['Normal'],p.inputs[s])
   else:l.new(o.outputs['Color'],p.inputs[s])
 return m
C=material('Moss in poured concrete',(.20,.22,.18),folder='mat_mossy_concrete_wall',stem='mossy_concrete')
M=material('Weathered blackened galvanised steel',(.172,.14,.114),.72,.45,'mat_corroded_steel_plate','corroded_steel_plate')
PANEL=material('Patched systems composite',(.082,.111,.106),.62,.12,'mat_futuristic_composite_wall_panels','futuristic_composite')
ROAD=material('Wet passage aggregate',(.071,.081,.081),.68,0,'mat_wet_cracked_asphalt','wet_cracked_asphalt')
RUST=material('Faded oxidized oxide primer',(.243,.138,.083),.74,.19)
PAINT=material('Chalked muted petrol enamel',(.056,.139,.139),.73,.14)
SAND=material('Silt ochre stencil',(.41,.323,.16),.84)
DEAD=material('Deep smoke glass',(.067,.082,.073),.30,.13)
OFF=material('Smoke-wet fold canvas',(.143,.156,.104),.93)
MOSS=material('Wet leaf dark olive',(.062,.10,.047),.76)
LAMP=material('Pale warm glass',(.80,.692,.447),.49,0,emit=1.38)
BED=material('Mildewed cotton',(.168,.166,.128),.89)
LIME=material('Subdued painted utility plaster',(.29,.306,.258),.77)
V=[(-1,-1,-1),(-1,-1,1),(-1,1,-1),(-1,1,1),(1,-1,-1),(1,-1,1),(1,1,-1),(1,1,1)]
F=[(1,3,2,0),(6,7,5,4),(4,5,1,0),(3,7,6,2),(2,6,4,0),(5,7,3,1)]
def mesh(role,n,v,f,mt,b=.016):
 d=bpy.data.meshes.new(n);d.from_pydata(v,[],f);d.update();o=bpy.data.objects.new(n,d);sc.collection.objects.link(o);d.materials.append(mt)
 uv=d.uv_layers.new(name='UVMap')
 for p in d.polygons:
  a,c=[j for j in range(3) if j!=max(range(3),key=lambda j:abs(p.normal[j]))]
  for j in p.loop_indices:
   v=d.vertices[d.loops[j].vertex_index].co;uv.data[j].uv=(v[a]*.44+.32,v[c]*.44+.17)
 if b:
  mod=o.modifiers.new('Small weathered edge','BEVEL');mod.width=b;mod.segments=2
 if role in ('shell','interior'):groups.setdefault((role,n.split('__')[0]),[]).append(o)
 return o
def box(role,n,p,size,mt,b=.016):
 if n.startswith(('CollapsedGuestPillow','FixtureBraces','Lantern_')):b=min(b,min(size)*.22)
 o=mesh(role,n,[(a*size[0]/2,c*size[1]/2,d*size[2]/2) for a,c,d in V],F,mt,b);o.location=p;return o
def beam(role,n,a,b,w,d,mt):
 a,b=Vector(a),Vector(b);o=box(role,n,(a+b)*.5,(w,d,(b-a).length),mt,.006);o.rotation_euler=(b-a).to_track_quat('-Z','Y').to_euler();return o
def slab(n,x0,x1,y0,y1,z,t=.22):
 box('interior',n,((x0+x1)/2,(y0+y1)/2,z-t/2),(x1-x0,y1-y0,t),C)
def rail(role,n,a,b,z):
 a,b=Vector(a),Vector(b)
 for h in (.42,.98):beam(role,n,(*a,z+h),(*b,z+h),.041,.041,M)
 count=max(1,math.ceil((a-b).length/.88))
 for i in range(count+1):
  x,y=a.lerp(b,i/count);beam(role,n,(x,y,z),(x,y,z+1.0),.047,.047,M)
def seg(role,n,axis,dep,a,b,lo,hi,mt,thick=.20):
 if b-a<.026 or hi-lo<.026:return
 o=box(role,n,((a+b)/2,dep,(lo+hi)/2) if axis=='X' else (dep,(a+b)/2,(lo+hi)/2),(b-a,thick,hi-lo) if axis=='X' else (thick,b-a,hi-lo),mt);return o
def openings(role,n,axis,dep,a,b,lo,hi,holes,mt,t=.22):
 cursor=a
 for u,v,l,h in sorted(holes):
  seg(role,n,axis,dep,cursor,u,lo,hi,mt,t)
  seg(role,n,axis,dep,u,v,lo,l,mt,t);seg(role,n,axis,dep,u,v,h,hi,mt,t);cursor=v
 seg(role,n,axis,dep,cursor,b,lo,hi,mt,t)
def lamp(name,p,role,ceiling):
 x,y,z=p;box(role,'FixtureHousing',(x,y,z+.089),(.69,.18,.16),M)
 for s in (-1,1):beam(role,'FixtureBraces',(x+s*.24,y,z+.125),(x+s*.24,y,ceiling),.039,.039,M)
 ob=box(role,name,p,(.57,.112,.021),LAMP)
 lights.append({'mesh':ob.name,'xyz':list(p),'color_rgb':[.80,.692,.447]})
H=3.69; yf=-7.8; yr=8; xmin=-14.2; xmax=14.2; wellx=7.12; l=6.00; r=8.24; south=-3.04; north=3.12
for k in range(5):
 z=k*H; west=xmin if k<3 else -10.5; east=xmax if k<4 else 11.2
 if not k:slab('Int_GradeSlab',west,east,yf,yr,z)
 else:
  slab('Int_Thickness_South',west,east,yf,south,z);slab('Int_Thickness_North',west,east,north,yr,z)
  slab('Int_Thickness_Main',west,l,south,north,z);slab('Int_Thickness_Staff',r,east,south,north,z)
  for x in (l,r):rail('interior','StairWellSideGuard',(x,south+.04),(x,north-.06),z)
  if k==4:rail('interior','ClosedUpperSouthWell',(l,south),(r,south),z)
 for x in (west,east):seg('shell','LoadBearingPartyWall','Y',x,yf,yr,z,z+H,C,.33)
 openings('shell','RearStaffWall','X',yr,west,east,z,z+H,[(8.98,10.17,z+.89,z+2.56)],C,.29)
 for x in (9.03,9.45,9.87,10.15):beam('shell','RearStaffBars',(x,yr-.052,z+.91),(x,yr-.052,z+2.53),.033,.039,M)
 for x in (west+.32,-6.2,.16,5.65,east-.31):
  for y in (yf+.30,-3.61,4.29,yr-.37):box('interior','CastColumnOnStructuralGrid',(x,y,z+H/2),(.37,.43,H),C)
 if k<4:
  n=22;run=(north-south)/n
  current=[]
  for i in range(n):
   y=south+(.5+i)*run;h=z+(i+1)*H/n;p=(wellx,y,h);current.append(p);treads.append(p)
   box('interior','StaffStairActualTread',(wellx,y,h-.081),(1.83,run+.013,.162),M,.009)
   if i%4==0:
    for x in (wellx-.86,wellx+.86):beam('interior','StaffStairPost',(x,y,h),(x,y,h+.98),.041,.041,M)
  for x in (wellx-.86,wellx+.86):
   beam('interior','StairStringerBearsAtLandings',(x,south-.07,z-.04),(x,north+.06,z+H-.145),.118,.142,M)
   beam('interior','StairContinuousHandGrip',(x,south,z+.98),(x,north,z+H+.98),.043,.044,M)
  routes[f'flight_{k}']=[(wellx,south-.22,z)]+current+[(wellx,north+.32,z+H)]
 routes[f'corridor_{k}']=[(wellx,north+.35,z),(3.75,north+.35,z),(3.75,1.43,z),(-4.02,1.43,z)]
 routes[f'southside_{k}']=[(3.75,1.43,z),(4.70 if k else 3.75,1.43,z),(4.70 if k else 3.75,-4.28,z),(wellx,-4.28,z),(wellx,south-.22,z)]
 # Five physical room separation thresholds per populated upper floors; only authored widths are advertised.
 if k:
  for j,(a,b,dw) in enumerate([(max(west+.4,-12.85),-6.6,-8.45),(-6.6,-1.1,-3.94),(-1.1,4.07,1.68)]):
   openings('interior','HotelSpinePart','X',-.2,a,b,z,z+H-.24,[(dw-.61,dw+.61,z,z+2.34)],LIME,.17)
   seg('interior','HotelGuestParty','Y',a,yf+.24,-.20,z,z+H-.24,C,.16)
   doors.append({'name':f'Guest_{k}_{j}','xyz':[dw,-.2,z],'width':1.22,'height':2.34})
   bx=a+.85
   box('interior','BedFloorSupport',(bx,-4.43,z+.22),(1.02,2.0,.154),M)
   for t in (-.39,.39):
    for d in (-.79,.79):box('interior','BunkFoot',(bx+t,-4.43+d,z+.089),(.09,.087,.178),RUST)
   box('interior','MattressWornFace',(bx,-4.43,z+.388),(.94,1.91,.191),BED,b=.077)
   box('interior','FoldedBlanketWithGravity',(bx,-4.08,z+.509),(.91,1.07,.076),OFF,b=.032)
   box('interior','CollapsedGuestPillow',(bx,-5.026,z+.541),(.68,.401,.11),LIME,b=.065)
   box('interior','GuestEntryLockbox',(b-.36,-1.14,z+.43),(.52,.62,.86),PANEL)
   slots.append({'xyz':[dw,-2.1,z],'kind':'guest floor placement'})
   routes[f'guest_{k}_{j}']=[(dw,1.43,z),(dw,-.2,z),(dw,-2.24,z)]
   if k==2 and j==1:lamp('Lantern_OccupiedWindowRemnant',(bx,-4.43,z+3.25),'interior',z+H-.234)
 else:
  # Keep main arrival open; counters back on reclaimed side bay, not the corridor.
  box('interior','ConciergeCountersBackedShell',(-4.99,-3.69,.510),(4.24,.88,1.02),PAINT)
  box('interior','ConciergeFrontCappedTerrazzo',(-4.99,-3.69,1.07),(4.46,1.02,.14),C)
  for x in (-6.78,-5.42,-4.06,-3.17):box('interior','ConciergeInsetReturnGroove',(x,-4.16,.53),(.079,.078,.83),RUST)
  for j in range(6):
   x=-6.55+j*.56
   for z0 in (1.22,1.62,2.01):box('interior','SalvagedReceptionKeyBins',(x,-2.17,z0),(.49,.18,.25),M)
  for x in (-1.44,2.48):
   lamp('Lantern_LobbyWest' if x<0 else 'Lantern_LobbyEast',(x,-4.66,3.25),'interior',3.46)
  box('interior','ConciergeKeyBackboardOnSeatedSupports',(-5.18,-2.011,1.57),(3.79,.232,1.50),PANEL)
  for x in (-6.84,-3.49):
   box('interior','FloorToKeyBackboardRail',(x,-1.951,1.13),(.124,.18,2.25),M)
   box('interior','KeyBackboardFloorFoot',(x,-1.945,.043),(.34,.31,.086),M)
  for z0 in (1.11,1.51,1.90):box('interior','ContinuousShelfSeatUnderBins',(-5.18,-2.15,z0),(3.66,.251,.072),M)
  box('interior','RecoveredWaitingBenchPlank',(-2.58,-5.30,.475),(1.52,.58,.085),PAINT)
  for x in (-3.19,-1.97):
   box('interior','BenchFeet',(x,-5.26,.224),(.079,.48,.448),M)
  for x,y,w,h in [(-2.94,-5.83,.48,.45),(-2.37,-5.76,.44,.32),(-3.37,-4.91,.54,.48)]:
   box('interior','LeftLuggageScuffedCase',(x,y,h/2),(w,.29,h),PANEL if h>.4 else RUST,.046)
   for ss in (-1,1):box('interior','LeftLuggageCornerHardware',(x+ss*w*.37,y-.147,h*.86),(.055,.034,.075),M,.012)
   beam('interior','LeftLuggageHandle',(x-w*.19,y,h+.047),(x+w*.19,y,h+.047),.041,.038,M)
   for ss in (-1,1):beam('interior','LeftLuggageHandleSeat',(x+ss*w*.19,y,h-.002),(x+ss*w*.19,y,h+.047),.032,.035,M)
  lamp('Lantern_StairDecision',(5.42,-3.88,3.26),'interior',3.46)
  for i,x in enumerate((4.51,4.90,5.29)):
   beam('interior','DullQuarterTurnGuidance',(x,-3.84,.023),(x+.13,-3.70,.023),.034,.028,SAND)
  # Zoned reception at left; intentional queue rail terminates before the crossing routes.
  box('interior','VestibuleDividingLowPlinth',(-2.15,-5.19,.498),(.235,2.11,.996),C)
  box('interior','VestibuleDivisionCap',(-2.15,-5.19,1.04),(.357,2.23,.093),PANEL)
  for y in (-6.12,-5.18,-4.24):box('interior','DividerFloorSeat',(-2.15,y,.058),(.389,.24,.116),M)
  for x in (4.08,5.93):
   box('interior','StairApproachLobbySeatedLining',(x,-5.71,1.33),(.19,.38,2.66),PANEL)
   box('interior','StairApproachLobbyPlinth',(x,-5.71,.106),(.29,.48,.212),C)
  box('interior','StairApproachRecessBack',(5.00,-5.75,1.48),(1.95,.22,2.96),LIME)
  box('interior','StairApproachRecessTop',(5.00,-5.61,2.894),(2.06,.53,.168),M)
  box('interior','StairApproachRoomSideBench',(5.00,-5.44,.472),(1.50,.53,.095),PAINT)
  for x in (4.37,5.59):box('interior','ApproachBenchSeatFoot',(x,-5.47,.225),(.11,.40,.45),M)
  for zz in (1.79,2.03,2.27):
   beam('interior','WayfindingStroke',(4.78,-5.603,zz),(5.16,-5.603,zz),.038,.036,SAND)
   beam('interior','WayfindingTurn',(5.16,-5.603,zz),(5.27,-5.603,zz+.11),.038,.036,SAND)
  # Visible pale fixture physically mounted above the niche; decision fixture remains at stair.
  lamp('Lantern_CoatNiche',(5.0,-5.47,2.776),'interior',2.908)
  routes['arrival_to_concierge_and_core']=[(-.75,-8.42,0),(-.75,-7.68,0),(-.75,-4.86,0),(-.24,-2.73,0),(3.75,-2.73,0),(3.75,1.43,0)]
 holes=[]
 for x in (-11.1,-7.56,-3.39,.16,4.26,8.07,11.67):
  if x-1.26<west or x+1.26>east:continue
  if k==0 and x in (-3.39,.16):continue
  holes.append((x-1.03,x+1.03,z+.89,z+2.76))
 if k==0:
  holes.append((-2.29,1.12,z,z+2.74));doors.append({'name':'HotelLobby','xyz':[-.58,yf,0],'width':3.41,'height':2.74})
 openings('shell','PrecastPrimaryFacade','X',yf,west,east,z,z+H,holes,C,.46)
 for j,(a,b,dn,up) in enumerate(holes):
  x=(a+b)*.5;w=b-a
  if dn==0:continue
  zc=(dn+up)*.5
  for s in (-1,1):
   box('shell','DeepRecessJamb',(x+s*(w/2-.056),yf-.17,zc),(.117,.56,up-dn+.19),PANEL if (j+k)%3 else RUST)
  box('shell','SlabSillDrip',(x,yf-.34,dn+.04),(w+.27,.63,.16),C)
  box('shell','WindowHeaderWithRollShade',(x,yf-.14,up-.045),(w+.048,.49,.21),M)
  modes=((j+3*k)%7)
  if modes in (0,3,6):
   for s in (-1,1):
    box('shell','RecessedDeadGlazing',(x+s*w*.25,yf+.09,zc),(w*.45,.061,up-dn-.21),DEAD)
   beam('shell','RetainedMullion',(x,yf+.05,dn+.04),(x,yf+.05,up-.07),.048,.06,M)
  elif modes in (1,2):
   for q in range(5):
    xx=x+(q-2)*w*.165
    o=box('shell','ReclaimedPanelIntoJamb',(xx,yf+.057,zc),(.271,.07,up-dn-.23),PANEL if q%2 else RUST)
    o.rotation_euler.y=.049*(-1)**q
  elif modes==4:
   box('interior','RoomRecessCurtain',(x,yf+.28,zc),(w*.91,.11,up-dn-.15),OFF)
   for q in range(9):box('interior','FabricFold',(x+(q-4)*w*.095,yf+.218+.019*math.cos(2*q),zc),(.105,.082,up-dn-.18),BED)
  for q in range(3) if modes==5 else range(0):
   zz=dn+.31+q*.32
   beam('shell','ScrewedSalvageBars',(a+.035,yf-.08,zz),(b-.035,yf-.08,zz+.126*(-1)**q),.075,.091,M)
 # Structural header band prevents floating edges above openings; split left/right length deliberately.
 for x,w in [(max(west+3.81,-8.9),6.9),(8.3,5.47)]:
  box('shell','ReturnLayeredFacadeBelt',(x,yf-.245,z+3.24),(w,.62,.34),PANEL if k%2 else C)
 if k in (1,2,3):
  left,right=(4.71,11.97) if k<3 else (3.36,8.24)
  depth=1.46 if k==2 else 1.17
  box('shell','GuestAccessBalconyRealSlab',((left+right)*.5,yf-depth/2,z-.16),(right-left,depth+.14,.31),C)
  for q in range(4):
   xx=left+.24+(right-left-.48)*q/3
   beam('shell','AngleGussetIntoCastWall',(xx,yf-.181,z-.99),(xx,yf-depth+.11,z-.25),.136,.116,RUST)
   box('shell','VisibleLoadPlate',(xx,yf-.153,z-.89),(.31,.16,.42),M)
  rail('shell','ActualBalconyFrontGuard',(left+.10,yf-depth+.07),(right-.10,yf-depth+.07),z)
  for x in (left+.11,right-.11):rail('shell','AttachedBalconyReturns',(x,yf-depth+.07),(x,yf-.19),z)
# A tighter offset service-window projection on the left wing; seats bear at the actual intact lower tiers.
for k in (1,2):
 zz=k*H;x=-10.93; yy=yf-.94
 box('shell','LeftStaffOrialProjectedSill',(x,yy+.27,zz+.73),(2.28,.97,.19),C)
 box('shell','LeftStaffOrialHead',(x,yy+.24,zz+2.83),(2.30,.95,.17),PANEL)
 for side in (-1,1):
  xx=x+side*1.04
  box('shell','LeftStaffOrialPhysicalSide',(xx,yy+.24,zz+1.79),(.16,.89,1.95),PANEL)
  beam('shell','LeftOrialBracketSeatedIntoPier',(xx,yf-.202,zz+.15),(xx,yy-.055,zz+.68),.103,.099,M)
  box('shell','LeftOrialContinuousWallSeat',(xx,yf-.213,zz+.25),(.27,.127,.30),RUST)
 for i in range(5):
  xx=x+(i-2)*.372
  box('shell','LeftOrialPartialPlates',(xx,yy-.135,zz+1.11),(.338,.15,.60),PAINT if (k+i)%3==0 else RUST)
  if i in (1,3):box('shell','LeftOrialFixedGlazing',(xx,yy-.09,zz+1.95),(.34,.09,1.12),DEAD)
RZ=5*H
box('shell','PlantSeatedRoofCover',(.37,.10,RZ-.149),(21.90,15.78,.298),C)
for z,x0,x1 in [(3*H,-14.21,-10.25),(4*H,10.93,14.22)]:
 box('shell','SetbackCantileverRoof',((x0+x1)*.5,.10,z-.105),(x1-x0,15.77,.231),C)
 rail('shell','SetbackMaintenanceGuard',(x0+.16,yf+.15),(x1-.15,yf+.15),z)
for n,(x,w,h) in enumerate([(-6.38,4.08,1.81),(5.45,4.87,2.65)]):
 box('shell','RoofPlantOnRecoverableFooting',(x,3.07,RZ+.138),(w+.4,3.24,.29),M)
 box('shell','RoofPlantSteppedServiceEnclosure',(x,3.08,RZ+.24+h/2),(w,2.79,h),PANEL)
 for j in range(8):box('shell','PlantLouvreSlot',(x,1.664,RZ+.55+j*.14),(w*.84,.15,.056),M)
# The recognizable entrance hood: folded stepped metal front on concrete side piers, not a full-width belt.
for x in (-2.94,1.91):
 box('shell','EntranceSeatOuterPier',(x,yf-1.035,1.45),(.43,.43,2.9),C)
 beam('shell','EntranceCantileverTensionRod',(x,yf-.17,4.05),(x,yf-1.76,3.0),.052,.057,M)
for j in range(8):
 x=-2.93+j*.699
 o=box('shell','EntranceFoldCanopy',(x,yf-.96,3.007),(.72,1.97,.129),PAINT if j not in (2,5) else RUST)
 o.rotation_euler.x=.082
box('shell','EntranceHoodEdge',( -.48,yf-1.895,2.94),(5.76,.19,.26),M)
box('shell','DoorThresholdReclaimedSlab',(-.60,yf-.535,-.102),(3.53,1.51,.204),C)
lamp('Lantern_ArrivalThreshold',(-.28,yf-1.28,2.82),'shell',2.955)
# Two blades and one vertical. Every face has real non-Latin fabricated strokes (not emissive).
for n,x,y,z,w,h,blade in [('Blade_EntranceSeal',2.16,yf-.75,3.87,.78,1.36,True),('Blade_StaffCore',9.16,yf-.73,6.38,.68,1.58,True),('Sign_VerticalHotel',-3.56,yf-.56,8.42,1.24,5.22,False)]:
 box('shell',n,(x,y,z),(.122,w,h) if blade else(w,.142,h),PAINT if blade else PANEL,.024)
 for zz in (z-h*.34,z+h*.34):
  q=(x,y+w*.19,zz) if blade else (x,y+.057,zz);beam('shell','MountedSignTie',q,(x,yf-.187,zz),.127,.127,M)
  box('shell','SignSeatPlate',(x,yf-.192,zz),(.30,.12,.29),RUST)
 for j in range(3):
  Z=z+h*(.30-j*.30);s=min(w,h*.28)*.33
  for (a,b,c,d) in ([(-s,-s,-s,s),(-s,s,s,s),(s,s,s,s*.10)] if j%2==0 else [(-s,-s,s,-s),(0,-s,s,s),(s,s,-s,s)]):
   for side in ((-1,1) if blade else (1,)):
    q=(x+.068*side,y+a,Z+b) if blade else (x+a,y-.077,Z+b);u=(x+.068*side,y+c,Z+d) if blade else (x+c,y-.077,Z+d)
    beam('shell','DullRaisedGlyphStroke',q,u,.036,.036,SAND)
for x in (6.28,11.14):
 for k in (1,2,3):
  z=k*H+1.41
  box('shell','RealACCase',(x,yf-.393,z),(1.11,.69,.54),PAINT)
  for i in range(7):box('shell','RecessedACGrille',(x,yf-.752,z-.17+i*.055),(.93,.075,.022),M,.004)
  for side in (-1,1):beam('shell','ACPlateStructure',(x+side*.41,yf-.22,z-.73),(x+side*.41,yf-.61,z-.24),.079,.081,M)
# Private building-mounted cable run, no floating opposite endpoints.
for k in range(3):
 z=5.11+k*.23;a=Vector((-8.87,yf-.87,z));b=Vector((11.72,yf-.61,z+.62))
 for q in (a,b):
  beam('shell','CableStrainEndAgainstWall',q,(q.x,yf-.19,q.z),.060,.065,M)
  box('shell','CableAnchorBackplate',(q.x,yf-.18,q.z),(.25,.144,.28),RUST)
 pts=[a.lerp(b,j/21)+Vector((0,0,-1.10*math.sin(math.pi*j/21))) for j in range(22)]
 for q,u in zip(pts,pts[1:]):beam('shell','LayeredSwoopingCable',q,u,.027,.028,M)
for x in (-7.42,11.80):
 z=3*H if x<0 else 4*H; y=yf-.26
 box('shell','ReclaimedRoofPlanterFixedSeat',(x,y,z+.21),(.54,.43,.46),RUST)
 q=(x,y-.19,z+.32)
 for j in range(9):
  u=(q[0]+rng.uniform(-.12,.10),q[1]-.012,q[2]-rng.uniform(.24,.39))
  beam('shell','PlantedDrainRoot',q,u,.018,.019,MOSS)
  f=box('shell','MatteDrainLeaves',(u[0]+.079*(-1)**j,u[1],u[2]),(.18,.025,.098),MOSS,.011);f.rotation_euler.y=.66*(-1)**j;q=u
# Produce bounded grouped chunks; named lamp/sign faces stay individual via distinct group names.
dg=bpy.context.evaluated_depsgraph_get(); grouped={'shell':[],'interior':[]}; counts={}
for (role,base),objs in groups.items():
 for i in range(0,len(objs),45):
  converted=[]
  for o in objs[i:i+45]:
   d=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);d.transform(o.matrix_world)
   uv=d.uv_layers.active
   if uv:
    d.calc_loop_triangles()
    bad=set()
    for t in d.loop_triangles:
     a,b,c=(uv.data[j].uv for j in t.loops)
     if abs((b.x-a.x)*(c.y-a.y)-(c.x-a.x)*(b.y-a.y))<=1e-12:bad.add(t.polygon_index)
    for idx in bad:
     f=d.polygons[idx];axis=max(range(3),key=lambda j:abs(f.normal[j]));a,b=[j for j in range(3) if j!=axis]
     for j in f.loop_indices:
      q=d.vertices[d.loops[j].vertex_index].co;uv.data[j].uv=(q[a]*.45+.31,q[b]*.45+.47)
   ob=bpy.data.objects.new('Temporary',d);sc.collection.objects.link(ob);converted.append(ob)
  bpy.ops.object.select_all(action='DESELECT')
  for o in converted:o.select_set(True)
  bpy.context.view_layer.objects.active=converted[0]
  if len(converted)>1:bpy.ops.object.join()
  o=converted[0]; name=base if len(objs)==1 else(base+'_Chunk%02d'%(i//45));name=name.split('.')[0]
  for old in objs[i:i+45]:bpy.data.objects.remove(old,do_unlink=True)
  o.name=name;grouped[role].append(o);o.data.calc_loop_triangles();count=len(o.data.loop_triangles);assert 0<count<17000
  counts[o.name]=count
for role,obs in grouped.items():
 bpy.ops.object.select_all(action='DESELECT')
 for o in obs:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(P/('lantern_step_hotel_'+role+'.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',path_mode='RELATIVE',embed_textures=False,object_types={'MESH'},add_leaf_bones=False)
(P/'manifest.json').write_text(json.dumps({'title':'Lantern-Step Hotel','meters_per_unit':1,'Z_up':True,'plot_m':[48,24],'occupied_above_grade':5,'basement':False,'basement_chance':.60,'basement_geometry':'not selected in this authored variant','scenic_roof_service_tiers':1,'not_walkable':['service balconies and ladder','roof structures'], 'lights':lights,'doors':doors,'chest_slots':slots,'walking_paths':routes,'tread_samples':treads,'tris':counts,'images':list(maps.values())},indent=2))
for im in bpy.data.images:
 if im.source=='FILE':im.filepath='//'+Path(im.filepath).name
bpy.ops.wm.save_as_mainfile(filepath=str(P/'lantern_step_hotel.blend'),relative_remap=False)
if '--export-only' in __import__('sys').argv: quit()
# Review-only dark urban context with actual recesses, keep full building in wide camera.
nd=ROAD.node_tree.nodes; lk=ROAD.node_tree.links; pr=nd.get('Principled BSDF'); sock=pr.inputs['Roughness']; old=sock.links[0].from_socket; q=nd.new('ShaderNodeMapRange'); q.inputs['To Min'].default_value=.48; q.inputs['To Max'].default_value=.73; lk.new(old,q.inputs['Value']); lk.new(q.outputs[0],sock)
road=box('review','WornAsphaltSurround',(0,-9,-.19),(90,56,.17),ROAD,0)
for j in range(len(road.data.loops)):
 q=road.matrix_world@road.data.vertices[road.data.loops[j].vertex_index].co;road.data.uv_layers.active.data[j].uv=(q.x/3.8,q.y/3.8)
for x in range(-31,33,2):
 box('review','FormedCurb',(x,yf-2.17,-.057),(1.87,.25,.18),C)
for x,y,w,h in [(-24,1.8,8.8,13.8),(23,1.4,8.7,16.3),(35,.6,9.1,20.2),(-35,2.9,9.4,17.1)]:
 for i in range(round(h/3.6)):
  z=i*3.6
  # True frontage voids, dark backing behind the solid jambs rather than projecting stickers.
  gaps=[(x-2.23,x-.85,z+.93,z+2.56),(x+.43,x+1.76,z+.93,z+2.56)]
  openings('review','JoinedNeighborWall','X',yf+.59,x-w/2,x+w/2,z,z+3.6,gaps,C,.58)
  box('review','NeighborShadowBacking',(x,yf+1.58,z+1.76),(w-.09,.13,3.47),PANEL)
  for dx in (-1.54,1.09):box('review','NeighborRealSill',(x+dx,yf+.26,z+.96),(1.61,.47,.13),M)
 box('review','NeighborGroundedReturn',(x+w/2,yf+3.71,h*.5),(.50,6.20,h),C)
for x,z in [(-31,16),(-22,21),(18,11),(30,14)]:
 box('review','OpposingNarrowContext',(x,-24.7,z*.5),(8.5,5.9,z),C)
 for j in range(3):box('review','OccludingOppositeGroundedBands',(x,-21.66,3+j*3.36),(8.1,.24,.21),PANEL)
def area(p,t,E,sz,c):
 d=bpy.data.lights.new('ReviewArea','AREA');d.energy=E;d.shape='DISK';d.size=sz;d.color=c
 o=bpy.data.objects.new('ReviewArea',d);sc.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
area((-10,-16,25),(0,-6,7.6),17200,12,(.80,.94,1.0));area((20,5.8,20),(1,0,9),7200,16,(.85,.95,.91))
for g in lights:
 x,y,z=g['xyz'];area((x,y,z-.034),(x,y+.48,z-1.86),103,.44,(1,.89,.64))
sc.world.use_nodes=True;bg=sc.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.19,.24,.24,1);bg.inputs[1].default_value=.40
o=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'));sc.collection.objects.link(o);sc.camera=o
sc.render.engine='CYCLES';sc.cycles.samples=6;sc.cycles.use_denoising=True;sc.render.threads_mode='FIXED';sc.render.threads=2
sc.render.resolution_x=640;sc.render.resolution_y=360;sc.render.resolution_percentage=100
for n,p,t,lens in [('street_eye',(-7.1,-16.13,1.68),(-.31,-6.84,4.09),23),('full_curb_to_roof',(-18.16,-34.50,9.80),(-.36,-2.0,10.60),24),('lobby_route',(-7.31,-6.55,1.68),(2.5,-3.44,1.62),23)]:
 o.location=p;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler();o.data.lens=lens;sc.render.filepath=str(P/f'preview_{n}.png');bpy.ops.render.render(write_still=True)
