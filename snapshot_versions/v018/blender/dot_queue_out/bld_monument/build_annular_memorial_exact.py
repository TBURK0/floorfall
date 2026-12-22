"""Broken Annular Memorial, original outdoor 48x48m abandoned civic industrial court."""
import bpy,math,random,hashlib
from pathlib import Path
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent;Q=P.parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;S.unit_settings.system='METRIC';S.unit_settings.scale_length=1
rng=random.Random(721)
roles={'shell':[],'interior':[],'stage':[]};role='shell';batches={};seq={};doors=[];lights=[];stairs=[];caches=[];routes={};donors=[]
def mat(n,folder=None,stem=None,rep=1,metal=False,col=(.10,.11,.10),rough=.74,files=None):
 m=bpy.data.materials.new(n);m.use_nodes=True;m['repeat_m']=rep;t=m.node_tree;p=t.nodes.get('Principled BSDF');p.inputs['Roughness'].default_value=rough;p.inputs['Base Color'].default_value=(*col,1)
 if not folder:return m
 spec=files or {'Base Color':stem+'_albedo.png','Normal':stem+'_normal_gl.png','Roughness':stem+'_roughness.png'}
 if metal and (Q/folder/(stem+'_metalness.png')).is_file():spec['Metallic']=stem+'_metalness.png'
 for ch,f in spec.items():
  path=Q/folder/f;im=bpy.data.images.load(str(path),check_existing=True);assert tuple(im.size)==(2048,2048),(path,im.size);im.colorspace_settings.name='sRGB' if ch=='Base Color' else 'Non-Color';x=t.nodes.new('ShaderNodeTexImage');x.image=im
  if ch=='Normal':
   no=t.nodes.new('ShaderNodeNormalMap');no.inputs['Strength'].default_value=.65;t.links.new(x.outputs['Color'],no.inputs['Color']);t.links.new(no.outputs['Normal'],p.inputs[ch])
  else:t.links.new(x.outputs['Color'],p.inputs[ch])
 return m
for f,h in [('asphalt02_calibrated_albedo.png','9c8fe4b643f81dbbda8fb584a9eb8c76ce721dd812b0cfb1beb588b5fdd78b1a'),('asphalt02_raw_normal_gl.png','f96c0a1664e556d233b3f76e8f70ab08af5b1c342786efb99b72b8854563440e'),('asphalt02_raw_roughness.png','778fc203e68ddeee5fd42214f199a3d43498f46cda75a60dc9286074d81c9fff')]:assert hashlib.sha256((Q/'bld_rail_siding'/f).read_bytes()).hexdigest()==h
road=mat('Asphalt02 physically calibrated photo aggregate','bld_rail_siding',rep=3,files={'Base Color':'asphalt02_calibrated_albedo.png','Normal':'asphalt02_raw_normal_gl.png','Roughness':'asphalt02_raw_roughness.png'})
gravel=mat('Rubble gravel bank','mat_rubble_gravel_dirt_ground','rubble_gravel_dirt_ground',2);con=mat('Moss damp precast','mat_mossy_concrete_wall','mossy_concrete',3);rib=mat('Weathered ribbed cement','mat_ribbed_precast_cement_cladding','ribbed_precast',2);plas=mat('Water-streaked neutral cement','mat_water_stained_plaster','water_stained_plaster',2)
steel=mat('Corroded exposed reinforcement steel','mat_corroded_steel_plate','corroded_steel_plate',2,True);corr=mat('Patched corrugated repair skins','mat_rusted_corrugated_metal','rusted_corrugated_metal',2,True);panel=mat('Recovered composite utility panels','mat_futuristic_composite_wall_panels','futuristic_composite',2.4,True);paint=mat('Dull worn paint patches','mat_painted_metal_panel_worn','worn_painted',1,True)
dark=mat('Dead dust glazing',col=(.029,.037,.035),rough=.38);water=mat('Standing shallow water',col=(.018,.025,.023),rough=.045);wp=water.node_tree.nodes.get('Principled BSDF');wp.inputs['Coat Weight'].default_value=.85;wp.inputs['Coat Roughness'].default_value=.025;paper=mat('Faded building notes',col=(.30,.24,.15),rough=.9)
lamp=mat('glow_a',col=(.92,.78,.50),rough=.34);p=lamp.node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color'].default_value=(1,.86,.59,1);p.inputs['Emission Strength'].default_value=1.2
# Material/region batches <=10.5k triangles; actual named passage fixtures/steps/structural slab remain inspectable.
def make(n,v,f,m,uvs=None,sm=None):
 me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new(n,me);S.collection.objects.link(o);me.materials.append(m);u=me.uv_layers.new(name='MetricUV')
 for p in me.polygons:
  if sm:p.use_smooth=sm[p.index]
  k=max(range(3),key=lambda i:abs(p.normal[i]));a,b=[i for i in range(3) if i!=k];rep=m.get('repeat_m',1)
  for j,li in enumerate(p.loop_indices):
   v=me.vertices[me.loops[li].vertex_index].co;u.data[li].uv=uvs[p.index][j] if uvs and uvs[p.index] is not None else (v[a]/rep,v[b]/rep)
 me.calc_loop_triangles();assert len(me.loop_triangles)<=17000,(n,len(me.loop_triangles));roles[role].append(o);return o
def flush_key(key):
 global role
 d=batches.pop(key,None)
 if not d:return
 r,m,zone=key;save=role;role=r;seq[key]=seq.get(key,0)+1;make(f'{r}_Batch_{zone}_{m.name}_{seq[key]}',d[0],d[1],m,d[2],d[3]);role=save
def put(n,v,f,m,zone='architecture',individual=False,uvs=None,sm=None):
 if individual:return make(n,v,f,m,uvs,sm)
 key=(role,m,zone);tri=sum(len(a)-2 for a in f)
 if key in batches and batches[key][4]+tri>10500:flush_key(key)
 d=batches.setdefault(key,[[],[],[],[],0]);j=len(d[0]);d[0].extend(v);d[1].extend(tuple(j+i for i in q) for q in f);d[2].extend(uvs or [None]*len(f));d[3].extend(sm or [False]*len(f));d[4]+=tri
def flush(r=None):
 for k in list(batches):
  if r is None or k[0]==r:flush_key(k)
def box(n,p,d,m,zone='architecture',individual=False,rad=.018,ang=0):
 individual=individual or n.startswith(('WallCableAnchor','BoundaryUpperTie','BoundaryPier','RibMountBlock','CastRibShoe','KioskColumn','KioskRoof','ServiceFooting','LampFooting','MemorialLampFooting','Blade_Archive_RustedCase','MemorialGlyphPlate','MemorialPlaqueConcretePad'));a,b,c=(x*.5 for x in d);cc=Vector(p);xf=Matrix.Rotation(ang,3,'Z')
 v=[(-a,-b,-c),(a,-b,-c),(a,b,-c),(-a,b,-c),(-a,-b,c),(a,-b,c),(a,b,c),(-a,b,c)]
 f=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 o=put(n,[tuple(xf@Vector(t)+cc) for t in v],f,m,zone,individual)
 if o and rad>=.014 and min(d)>.15:
  q=o.modifiers.new('Worn edge radius','BEVEL');q.width=min(rad,min(d)*.06);q.segments=1
 return o
def rod(n,a,b,r,m,zone='steelwork',N=10,individual=False):
 individual=individual or n.startswith(('VisiblePierRib','VisibleRibStandoff','MemorialFixedSteelRib','JaggedTipRebar','HookedTipRebar','ServiceVertical','ServiceRoofLongBeam','ServiceRoofCrossBeam','ServiceCrossBrace','LampPost','MemorialLampPost','BladeSupport'));A,B=Vector(a),Vector(b);vec=B-A
 if vec.length<.008:return
 xf=vec.to_track_quat('Z','Y').to_matrix();cc=(A+B)/2;h=vec.length*.5
 vv=[tuple(xf@Vector((r*math.cos(i*math.tau/N),r*math.sin(i*math.tau/N),z))+cc) for z in (-h,h) for i in range(N)]
 f=[tuple(reversed(range(N))),tuple(range(N,N*2))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
 return put(n,vv,f,m,zone,individual,sm=[False,False]+[True]*N)
def slab(n,x0,x1,y0,y1,z,m=con):return box(n,((x0+x1)/2,(y0+y1)/2,z-.12),(x1-x0,y1-y0,.24),m,'slabs',True,0)
def fixture(n,p,aim,mount):
 x,y,z=p;rod('Lantern_'+n+'_Mount',mount,(x,y,z+.07),.037,steel,'fixture',12,True)
 box('Lantern_'+n+'_Case',(x,y,z),(.52,.25,.16),steel,'fixture',True,.012)
 box('Lantern_'+n+'_Lens',(x,y,z-.094),(.38,.16,.028),lamp,'fixture',True,.003)
 lights.append({'name':n,'mesh':'Lantern_'+n+'_Lens','xyz':[x,y,z-.11],'aim':aim,'material':'glow_a'})
def patch(n,x,y,rx,ry,z,m):
 N=15;v=[(x,y,z)]+[(x+rx*math.cos(i*math.tau/N)*rng.uniform(.69,1),y+ry*math.sin(i*math.tau/N)*rng.uniform(.68,1),z) for i in range(N)]
 return put(n,v,[(0,i+1,(i+1)%N+1) for i in range(N)],m,'ground_clutter')
def load_donor(file,pin=None,md5=None):
 if pin:assert hashlib.sha256(file.read_bytes()).hexdigest()==pin,file
 if md5:assert hashlib.md5(file.read_bytes()).hexdigest()==md5,file
 old=set(S.objects);oldim=set(bpy.data.images);bpy.ops.import_scene.fbx(filepath=str(file));bpy.context.view_layer.update();fresh=[o for o in S.objects if o not in old]
 for im in bpy.data.images:
  if im in oldim or im.source!='FILE':continue
  f=file.parent/Path(bpy.path.abspath(im.filepath)).name
  if f.is_file():im.filepath=str(f);im.reload();assert tuple(im.size)==(2048,2048),(f,im.size)
 return fresh
def X(p):return Matrix.Translation(Vector(p))
def R(a):return Matrix.Rotation(a,4,'Z')
def append_donor(o,xf,tag,override=None):
 me=o.data;me.calc_loop_triangles();u=me.uv_layers.active;matgroups={}
 for t in me.loop_triangles:
  m=override or me.materials[t.material_index];assert m
  data=matgroups.setdefault(m,[[],[],[],[]]);j=len(data[0]);data[0].extend(tuple(xf@o.matrix_world@me.vertices[v].co) for v in t.vertices);data[1].append((j,j+1,j+2));data[2].append([tuple(u.data[i].uv) for i in t.loops] if u else None);data[3].append(me.polygons[t.polygon_index].use_smooth)
 for m,(v,f,uv,smooth) in matgroups.items():
  for b0 in range(0,len(f),8000):
   b1=min(len(f),b0+8000)
   put(tag,v[3*b0:3*b1],[tuple(i-3*b0 for i in t) for t in f[b0:b1]],m,tag,False,uv[b0:b1],smooth[b0:b1])
def drop(obs):
 for o in obs:bpy.data.objects.remove(o,do_unlink=True)

# A half-complete civic commemoration of the abandoned pressure transfer works.
# Two raised service banks enclose a depressed lane, with central sculpture offset east of continuous route.
role='shell'
slab('PlotBase',-24,24,-24,24,-.19,gravel)
slab('MainPassage',-6.0,1.8,-24,24,0,road)
slab('WestApproachBank',-24,-6,-24,24,0,road)
slab('EastMemorialHardstand',1.8,24,-24,24,0,con)
for x in (-6.18,1.98):
 for y in range(-23,24,2):
  if abs(y-4)<4 or abs(y+13)<3:continue
  box('BrokenLaneKerb',(x,y,.105),(.31,1.84,.21),rib,'edge',False,.01,0)
# Deliberate asymmetrical site footprint; no normal park landscaping.
for i,(x,y,w,l) in enumerate([(-17,-17,7,5),(-12,1,6,4.5),(-18,13,8,5),(16,-14,7,6),(17,11,8,4.8),(8,19,5,4)]):
 slab('RaisedRupturedRootBed',x-w/2,x+w/2,y-l/2,y+l/2,.07,gravel)
 for s in (-1,1):
  box('BrokenPlanterEdge',(x+s*w/2,y,.39),(.30,l-.12,.78),con,'planter')
  if s>0 or i%2:box('BrokenPlanterCap',(x,y+s*l/2,.29),(w-.24,.3,.58),con,'planter')
 for j in range(20):
  xx=x+rng.uniform(-w*.43,w*.43);yy=y+rng.uniform(-l*.40,l*.40);h=rng.uniform(.035,.19)
  box('SeatedRubbleChip',(xx,yy,.07+h*.5),(rng.uniform(.12,.45),rng.uniform(.10,.36),h),rib if j%2 else con,'mineral_clutter',False,.012,rng.random()*3)
# Memorial core base consists of real stepped slab sockets and two oblique fractured cast-concrete fins.
# All sculpture remains passive, inaccessible relief. No exposed route through the memorial foundation.
slab('MemorialFooting',4.3,13.8,-2.6,7.8,.24,con);box('RaisedMemorialSocket',(9.0,2.7,.395),(7.8,9.0,.33),rib,'slabs',True,0)
def prism(n,pts,y0,y1,m,zone='monument',individual=True):
 N=len(pts);v=[(x,y,z) for y in (y0,y1) for x,z in pts]
 f=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(j,(j+1)%N,(j+1)%N+N,j+N) for j in range(N)]
 return put(n,v,f,m,zone,individual)
prism('BrokenNorthTransferFin',[(5.5,.56),(8.12,.56),(9.92,10.8),(9.58,11.02),(9.91,12.2),(9.6,12.75),(9.78,13.26),(9.29,13.52),(8.97,12.70),(8.37,13.08),(8.08,12.06),(7.65,12.41),(7.2,11.67),(7.04,11.2)],3.9,6.3,rib)
prism('LowerFracturedSouthFin',[(10.2,.56),(12.48,.56),(13.05,7.82),(12.55,8.16),(12.6,9.14),(12.2,8.76),(11.91,9.03),(11.52,8.42),(11.20,8.6),(10.77,7.6)],-.5,1.15,con)
# Tilted central steel ribs express the missing structure, each running socket to actual fin-side brackets.
for k in range(4):
 y=4.05+k*.63
 rod('MemorialFixedSteelRib',(7.1,y,.52),(9.02,y,12.8),.15,steel,'ribs',12,True)
 for z in (2.4,5.8,9.4,12.0):
  xx=7.1+(9.02-7.1)*(z-.64)/12.16
  box('RibMountBlock',(xx,y,z),(.32,.36,.21),steel,'ribs')
for j in range(9):
 z=2.0+j*.96
 rod('CrossTieAtActualRibs',(7.1+(9.02-7.1)*(z-.64)/12.16,4.02,z),(7.1+(9.02-7.1)*(z-.64)/12.16,6.0,z),.045,steel,'ribs')
# Partial circular relief on south-facing fin, visibly attached. Missing sectors remain air.
for j in range(15):
 a=-.50+j*.14;b=a+.102
 x0=11.2;zz=6.1;rr=1.25
 A=(x0+rr*math.cos(a),-.63,zz+rr*math.sin(a));B=(x0+rr*math.cos(b),-.63,zz+rr*math.sin(b))
 rod('FragmentOfCastMemorialRing',A,B,.13,steel,'relief',12)
 rod('ShortRingStandOff',(A[0],-.50,A[2]),A,.055,steel,'relief')
for j in range(0):
 x=10.9+(j%3)*.37;z=1.75+j//3*.37
 box('StampedMemorialInset',(x,-.57,z),(.22,.10,.17),paint,'relief')

# Offset surviving front-side fin ribs on exposed concrete: metal legs terminate in actual foundation socket.
for i in range(3):
 y=3.65-i*.31
 rod('VisiblePierRib',(6.43+i*.23,y,.52),(8.62+i*.14,y,12.14-i*.26),.115,steel,'front_ribs',12,True)
 for z in (2.6,5.1,7.9,10.2):
  xx=6.43+i*.23+(8.62+i*.14-(6.43+i*.23))*(z-.61)/(12.14-i*.26-.61)
  fin=next(o for o in roles['shell'] if o.name=='BrokenNorthTransferFin');from mathutils.bvhtree import BVHTree
  fin.data.calc_loop_triangles();tree=BVHTree.FromPolygons([v.co for v in fin.data.vertices],[tuple(t.vertices) for t in fin.data.loop_triangles],all_triangles=True)
  hit,nn,ii,dd=tree.find_nearest(Vector((xx,y,z)));assert hit is not None
  rod('VisibleRibStandoff',(xx,y,z),tuple(hit),.065,steel,'front_ribs')
  box('CastRibShoe',tuple(hit),(.35,.26,.28),steel,'front_ribs')
for x,y,z in [(8.37,4.25,12.95),(8.9,4.8,12.60),(9.3,5.7,13.45),(8.2,5.2,12.0),(9.6,5.45,12.75)]:
 fin=next(o for o in roles['shell'] if o.name=='BrokenNorthTransferFin');fin.data.calc_loop_triangles();tree=BVHTree.FromPolygons([v.co for v in fin.data.vertices],[tuple(t.vertices) for t in fin.data.loop_triangles],all_triangles=True)
 h,nn,ii,dd=tree.find_nearest(Vector((x,y,z)));assert h is not None
 down=h-Vector((0,0,.09));tip=h+Vector((.12,.05,.75))
 rod('JaggedTipRebar',down,tip,.046,steel,'cap_rebar',10,True)
 rod('HookedTipRebar',tip,tip+Vector((.28,.08,.13)),.046,steel,'cap_rebar',10,True)
# Actual framed invented glyph plaque fixed to shorter fin's lower front surface.
box('MemorialPlaqueConcretePad',(11.24,-.63,2.5),(1.48,.29,1.63),rib,'plaque',True,.018)
box('MemorialGlyphPlate',(11.24,-.805,2.5),(1.27,.075,1.42),paint,'plaque',True,.009)
for x,z in [(10.70,1.89),(11.78,1.89),(10.70,3.11),(11.78,3.11)]:
 rod('PlaqueBolt',(x,-.85,z),(x,-.93,z),.04,steel,'plaque',10)
for x,z in [(10.98,2.85),(11.48,2.85),(10.98,2.35),(11.48,2.35)]:
 pts=[(x-.15,-.855,z-.18),(x,-.855,z+.14),(x+.15,-.855,z-.18),(x-.15,-.855,z-.18)]
 for a,b in zip(pts,pts[1:]):rod('ReliefGlyphDiamond',a,b,.028,paper,'plaque',8)
 rod('ReliefGlyphStem',(x,-.855,z-.18),(x,-.855,z+.19),.022,paper,'plaque',8)
# Rooted irregular weathering around physical foundation cracks, moss is authored attached stem/leaf clusters.
leafm=[mat('Muted living leaf '+str(i),col=c,rough=.74) for i,c in enumerate([(.055,.10,.040),(.10,.13,.046),(.068,.085,.035)])]
def leaf(a,b,n):
 A=Vector(a);B=Vector(b);d=B-A;v=d.cross(Vector((0,0,1)))
 if v.length<.002:v=d.cross(Vector((0,1,0)))
 v=v.normalized()*d.length*.27;mid=(A+B)*.5+Vector((0,0,.018))
 put('ActualCuppedLeaf',[tuple(A),tuple(mid+v),tuple(B),tuple(mid-v),tuple(mid)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],leafm[n%3],'undergrowth')
def creeper(x,y,z,down,scale):
 prev=Vector((x,y,z))
 for j in range(11):
  t=(j+1)/11;q=Vector((x+scale*.22*math.sin(j*1.1),y+scale*.10*math.sin(j*2.1),z+down*scale*t))
  rod('RootedLiveTwiningStem',prev,q,.011*scale,steel,'undergrowth',7);prev=q
  for u in (-1,1):
   end=q+Vector((u*scale*.23,-.13*scale,down*.08*scale));rod('ActualPetiole',q,end,.005*scale,leafm[j%3],'undergrowth',6)
   leaf(end,end+Vector((u*.14*scale,-.15*scale,down*.09*scale)),j)
for j in range(7):creeper(6.1+j*.20,3.42,3.1+j*.16,-1,1.8)
for j in range(5):creeper(8.2+j*.17,3.75,11.9+j*.04,-1,2.1)
for j in range(6):creeper(10.76+j*.17,-.70,2.7+j*.18,-1,1.2)
for x,y in [(-17,-17),(-11.8,1),(17,-14),(17,11),(8.0,19),(-18,13)]:
 for k in range(15):
  xx=x+rng.uniform(-1.8,1.8);yy=y+rng.uniform(-1.05,1.05)
  creeper(xx,yy,.07,1,rng.uniform(.45,1.15))

# Outer relief memorial (actual toppled CC0 donor) sits on dark service plinth, mostly behind the towering sculpture.
slab('ToppledFigurePlinth',6,10,-7.75,-3.0,.21,con)
for x,y,h in []:
 box('SeatedBrokenFigureSupport',(x,y,.21+h*.5),(.44,.48,h),con,'statue_contact',True,.03,.38)
# Rear supported utility kiosk, open side, steel canopy and non-illuminated glyph plates.
for x in (-12.5,-7.8):
 for y in (9.3,13.75):
  box('KioskColumn',(x,y,1.64),(.42,.43,3.28),rib,'kiosk',True)
box('KioskRoof',(-10.15,11.53,3.25),(5.4,5.0,.32),con,'kiosk',True)
box('KioskBack',(-10.15,13.72,1.58),(4.5,.32,3.16),corr,'kiosk')
box('KioskWestReturn',(-12.48,11.54,1.58),(.30,4.45,3.16),panel,'kiosk')
box('KioskAbandonedCounter',(-11.6,12.7,.56),(1.5,.75,1.12),steel,'kiosk')
for z in (1.2,1.53,1.86,2.19):box('KioskRearDeadShutterRail',(-10.1,13.53,z),(3.2,.06,.08),steel,'kiosk')
box('Blade_Archive_RustedCase',(-8.1,8.7,2.63),(.18,1.10,.70),steel,'glyph',True)
for a,b in [(( -8.22,8.38,2.48),(-8.22,8.66,2.74)),((-8.22,8.66,2.74),(-8.22,8.94,2.48)),((-8.22,8.38,2.48),(-8.22,8.94,2.48)),((-8.22,8.66,2.74),(-8.22,8.66,2.43))]:rod('Blade_Archive_Glyph',a,b,.026,paper,'glyph')
rod('BladeSupport',(-8.1,9.24,2.70),(-8.1,8.69,2.70),.04,steel,'glyph')
fixture('Kiosk',(-10.2,9.6,2.99),(-10.2,10.6,.4),(-10.2,9.6,3.09))
# Steel-supported path-side scaffolding, low overhangs deliberately off walkable lane.
for x in (15.0,21.2):
 for y in (-3.0,4.0):
  box('ServiceFooting',(x,y,.10),(.65,.65,.20),con,'supports',True)
  rod('ServiceVertical',(x,y,.18),(x,y,4.5),.08,steel,'supports',12)
for y in (-3,4):
 rod('ServiceCrossBrace',(15,y,.25),(21.2,y,4.45),.06,steel,'supports')
 for x in (15,21.2):rod('ServiceRoofLongBeam',(x,-3,4.4),(x,4,4.4),.10,steel,'supports')
 rod('ServiceRoofCrossBeam',(15,y,4.4),(21.2,y,4.4),.09,steel,'supports')
for x in [15.4,16.25,17.1,18.8,19.65,20.5]:
 box('PartialRecoveredRoofPanel',(x,.5,4.52),(.72,7.04,.10),corr,'supports')
fixture('ServiceBay',(18.0,-2.76,4.19),(18,-.2,.2),(18,-3,4.39))
# Route-side practical poles on own concrete and steel base. Power cable is visible scenery, not operational.
for x,y in [(-7.25,-15.0),(2.98,10.8)]:
 box('LampFooting',(x,y,.13),(.46,.46,.26),con,'lightfooting',True)
 rod('LampPost',(x,y,.20),(x,y,3.15),.065,steel,'lightfooting',12,True)
 fixture('Path_'+str(y),(x,y+.37,3.10),(x+(.8 if x<0 else -.8),y,0),(x,y,3.15))
# Cracked asphalt approach with repaired edges, patch wear and physically bounded shallow wet surfaces.
def wet(x,y,rx,ry):
 patch('IrregularWetInset',x,y,rx,ry,.012,water)
 for j in range(10):
  theta=j*math.tau/10;X0=x+rx*.97*math.cos(theta);Y0=y+ry*.97*math.sin(theta)
  rod('WaterlineCrackedEdge',(X0,Y0,.008),(X0+.13*math.cos(theta),Y0+.13*math.sin(theta),.011),.012,dark,'ground_cracks',6)
for p in [(-4.8,-19,1.05,.58),(.98,-7.4,.48,1.1),(-5.52,9.4,.34,1.57),(2.75,15.7,.81,1.32),(18.3,-8.0,.94,.69)]:wet(*p)
for i in range(9):
 x=-5.22 if i%2 else 1.18;y=-22+i*4.8
 patch('TarRepair',x,y,.55,1.35,.006,steel if i==4 else gravel)
# Physical local urban enclosure: sculptural site not a freestanding park.
def boundary(x,y0,y1,h):
 for yy in range(int(y0),int(y1),3):
  box('BoundaryPier',(x,yy,h*.5),(.52,.52,h),rib,'wall')
  box('BoundaryLowerSpandrel',(x,yy+1.2,.61),(.40,2.38,1.22),con,'wall')
  box('BoundaryUpperTie',(x,yy+1.2,h-.31),(.48,2.56,.62),rib,'wall')
  if yy%2:box('BoundaryRepairPanel',(x,yy+1.2,(h+1.2)/2),(.13,2.17,h-1.88),corr,'wall')
boundary(-23.1,-21,21,7.6);boundary(23.1,-21,21,9.5)
for yy in (-15.5,-4.8,7.2,17.8):
 for i in range(3):
  a=(-23.1,yy+i*.22,7.55);b=(23.1,yy-.35+i*.19,9.45)
  box('WallCableAnchor',a,(.62,.32,.35),steel,'cable');box('WallCableAnchor',b,(.62,.32,.35),steel,'cable')
  p=a
  for j in range(1,17):
   t=j/16;q=(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t-2.75*4*t*(1-t));rod('AnchoredSaggingCable',p,q,.024,steel,'cable',8);p=q

# Irregular service-bank salvage with real supports and visible clothes/utility stack. Center lane untouched.
for x,y in [(-14.8,-12.2),(-11.0,-16.4),(-7.8,3.5),(16.8,-8.9),(18.6,7.3),(9.6,15.3)]:
 for j in range(9):
  xx=x+rng.uniform(-1.0,1.0);yy=y+rng.uniform(-.75,.75);h=.06+rng.random()*.12
  box('GroundedRustedSheetSalvage',(xx,yy,h*.5),(rng.uniform(.38,.76),rng.uniform(.52,1.13),h),corr,'salvage',False,.012,rng.uniform(-1.2,1.2))
 for j in range(8):
  xx=x+rng.uniform(-1.4,1.4);yy=y+rng.uniform(-.8,.8);h=.10+rng.random()*.23
  box('IrregularBrokenCement',(xx,yy,h*.5),(rng.uniform(.16,.50),rng.uniform(.20,.55),h),con,'salvage',False,.024,rng.uniform(-1.1,1.1))
for x,y in [(-13.7,-13.5),(18.2,-9.1),(18.0,8.5)]:
 box('SeatedServiceCabinet',(x,y,.76),(.85,.65,1.52),panel,'service',True,.018)
 for j in range(5):box('CabinetVentSlot',(x,y-.34,.5+j*.13),(.56,.04,.05),dark,'service')
 box('CabinetFooting',(x,y,.085),(1.0,.78,.17),steel,'service')
 for dx in (-.31,.31):rod('CabinetConduit',(x+dx,y+.31,.3),(x+dx,y+.31,1.70),.038,steel,'service',10)
# Plaque service light on an actual grounded post rather than floating illumination.
box('MemorialLampFooting',(4.0,-1.96,.12),(.47,.48,.24),con,'fixture',True)
rod('MemorialLampPost',(4.0,-1.96,.18),(4.0,-1.96,3.35),.065,steel,'fixture',12,True)
fixture('MemorialPlaque',(4.0,-1.57,3.27),(10.9,-.8,2.5),(4.0,-1.96,3.35))

# Grounded physical debris / distinct genuine CC0 donor. Preserve donor UVs and names by material batches.
def normalized_asset(folder,filename,pin,placements,tag):
 path=Q/folder/filename;fresh=load_donor(path,pin);obs=[o for o in fresh if o.type=='MESH'];assert obs
 v=[o.matrix_world@x.co for o in obs for x in o.data.vertices];mn=[min(x[i] for x in v) for i in range(3)];mx=[max(x[i] for x in v) for i in range(3)];c=Vector(((mn[0]+mx[0])/2,(mn[1]+mx[1])/2,0 if tag=='ActualToppledCC0Memorial' else mn[2]))
 for i,(x,y,z,a,w) in enumerate(placements):
  xf=X((x,y,z))@R(a)@Matrix.Scale(w/max(mx[0]-mn[0],mx[1]-mn[1]),4)@X(-c)
  for o in obs:append_donor(o,xf,tag+'_%d'%i+'_'+o.name if tag=='ActualToppledCC0Memorial' else tag+'_%d'%i)
  donors.append({'name':tag+'_%d'%i,'source':filename,'sha256':pin,'anchor_m':[x,y,z],'bounds_source':[mn,mx]})
 drop(fresh)
normalized_asset('prop_plaza_monument_statue_ruined','B_toppled_statuary_and_fractured_plaza_base.fbx','ec6b4a5e0e9a7e30ef57c44d8c7e2f9f1a3e17a002fdfc94fff816de4e37ad86',[(8,-5.4,.21,.3,3.8)],'ActualToppledCC0Memorial')

normalized_asset('prop_workshop_bench_and_tools','A_corner_repair_bench_vice_and_hand_tools.fbx','c13ae129c33390c15f7f5d734eefa05eadd42b5b898bcaba327e26e4b5c55148',[(-10.1,12.65,0,0,1.7),(18.3,.88,0,.11,1.8)],'ActualCC0RepairBench')
normalized_asset('prop_fallen_ceiling_tiles_and_rubble_pile','A_ceiling_debris_low_spill.fbx','f51b9527283f252f5e22072b2aed99e8f0c45434eece7943dc3e5ffe7902e5d7',[(-8.4,-19.4,0,.3,2.3),(4.8,-12.2,0,-.4,2.5),(14.4,8.6,0,.2,2.2),(-9.4,5.1,0,1.2,2.5)],'OriginalDebris')
role='shell';veget=Q/'kit_vegetation_overgrowth';fresh=load_donor(veget/'vegetation_r4.fbx','6e5f84a2316b5525dd3ddea2c6e085265db87ecb539e2b98d8c37ab58fa8738d')
anchors={k:next(o for o in fresh if o.type=='EMPTY' and o.name.startswith(k)) for k in ('Ledge_Ivy','Slab_RootIntrusion','Flooded_Planter')}
def vine(key,p,ang,scale,tag):
 a=anchors[key];obs=[]
 for o in fresh:
  if o.type!='MESH':continue
  parent=o.parent
  while parent:
   if parent==a:obs.append(o);break
   parent=parent.parent
 assert obs
 xf=X(p)@R(ang)@Matrix.Scale(scale,4)@X(-a.matrix_world.translation)
 for o in obs:append_donor(o,xf,tag)
 donors.append({'name':tag,'source':'vegetation_r4.fbx','anchor_m':p,'module':key})
for tag,key,p0,a,sc in [
 ('RootWestForebank','Slab_RootIntrusion',(-16,-16,.07),.22,1.2),
 ('RootWestMidbank','Slab_RootIntrusion',(-12.4,1.1,.07),-.4,1.22),
 ('RootEastBank','Slab_RootIntrusion',(17,-14,.07),.42,1.4),
 ('RootFarBank','Slab_RootIntrusion',(17.1,11,.07),-.32,1.25),
 ('IvyFinBack','Ledge_Ivy',(9.25,6.3,11.6),3.14159,1.20),
 ('IvyKiosk','Ledge_Ivy',(-12.32,9.18,3.38),0,1.2),
 ('IvyWest','Ledge_Ivy',(-22.8,-7.0,7.55),1.57,1.4),
 ('IvyEast','Ledge_Ivy',(22.8,6.0,9.45),-1.57,1.6),
 ('FloodedBench','Flooded_Planter',(-15.2,15.2,0),.42,1.3),
 ('FloodedEastCorner','Flooded_Planter',(9,18.0,.07),-.30,1.1)]:vine(key,p0,a,sc,tag)
drop(fresh);flush()
routes={'spine':[[ -2.1,-23.4,0],[-2.1,-8.8,0],[-2.1,7.0,0],[-2.1,23.4,0]],'front_access':[[-2.1,-10.7,0],[4.4,-10.7,0],[8.0,-10.7,0]],'memorial_approach':[[-2.1,1.0,0],[2.8,1.0,0],[2.8,5.1,0]],'kiosk_access':[[-2.1,7.0,0],[-10.15,7.0,0],[-10.15,11.5,0]]}
# Source-only preliminary traversability (fresh exact FBX QA required later).
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();errs=[];n=0
for key,ps in routes.items():
 for a,b in zip(ps,ps[1:]):
  a,b=Vector(a),Vector(b);d=(b-a);cnt=max(1,math.ceil(d.length/.33));u=d.normalized();side=Vector((-u.y,u.x,0))
  for j in range(cnt+1):
   p0=a+d*j/cnt
   for off in (-.30,0,.30):
    p1=p0+side*off;n+=1
    hit,loc,*_=S.ray_cast(dg,p1+Vector((0,0,.24)),Vector((0,0,-1)),distance=.50)
    if not hit or abs(loc.z-p1.z)>.20:errs.append(('support',key,tuple(p1),tuple(loc) if hit else None))
    hit,loc,*_=S.ray_cast(dg,p1+Vector((0,0,.20)),Vector((0,0,1)),distance=1.92)
    if hit:errs.append(('overhead',key,tuple(p1),tuple(loc)))
print('SOURCE_PRECHECK',n,len(errs),errs[:24],flush=True)
