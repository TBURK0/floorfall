"""Independent Cistern Court source. Default renders low-res review; --full is gated."""
import bpy, math, random, json, hashlib, shutil, sys
from pathlib import Path
from mathutils import Vector, Matrix
P=Path(__file__).resolve().parent; ROOT=P.parents[1]; R=random.Random(603); FULL='--full' in sys.argv
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1
groups={};maps={};lights=[];doors=[];slots=[];routes={};treads=[];donor_used=[]
def mat(name,c,rough=.72,metal=0,folder=None,stem=None,repeat=2.2,emit=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=emit
 if folder:
  for k,s in [('albedo','Base Color'),('normal_gl','Normal'),('roughness','Roughness')]:
   if stem=='RAW_ASPHALT':
    src=ROOT/folder/('input_'+{'albedo':'diff','normal_gl':'nor_gl','roughness':'rough'}[k]+'.png');dst=P/('asphalt02_original_'+k+'.png')
    pins={'albedo':'0f33cc1f8142bc1c19858b95f694dbf3a7be99a3c385462b1729cf65804af1d3','normal_gl':'f96c0a1664e556d233b3f76e8f70ab08af5b1c342786efb99b72b8854563440e','roughness':'778fc203e68ddeee5fd42214f199a3d43498f46cda75a60dc9286074d81c9fff'}
    assert hashlib.sha256(src.read_bytes()).hexdigest()==pins[k]
   else:src=ROOT/folder/f'{stem}_{k}.png';dst=P/src.name
   if not dst.exists():shutil.copyfile(src,dst)
   assert hashlib.sha256(src.read_bytes()).digest()==hashlib.sha256(dst.read_bytes()).digest()
   o=n.new('ShaderNodeTexImage');o.image=bpy.data.images.load(str(dst),check_existing=True);assert tuple(o.image.size)==(2048,2048)
   o.image.colorspace_settings.name='sRGB' if k=='albedo' else 'Non-Color';maps[o.image.name]={'file':dst.name,'size':[2048,2048],'color_space':o.image.colorspace_settings.name}
   if k=='normal_gl':
    q=n.new('ShaderNodeNormalMap');q.inputs['Strength'].default_value=.28;l.new(o.outputs['Color'],q.inputs['Color']);l.new(q.outputs[0],p.inputs[s])
   else:l.new(o.outputs['Color'],p.inputs[s])
 m['repeat_m']=repeat;return m
C=mat('Damp cast concrete',(.21,.25,.22),folder='mat_mossy_concrete_wall',stem='mossy_concrete')
RIB=mat('Ribbed precast cement',(.30,.32,.27),folder='mat_ribbed_precast_cement_cladding',stem='ribbed_precast')
M=mat('Oxidized steel',(.16,.14,.11),.69,.54,'mat_corroded_steel_plate','corroded_steel_plate',1.3)
CORR=mat('Rusted corrugation',(.22,.16,.11),.77,.31,'mat_rusted_corrugated_metal','rusted_corrugated_metal',2)
PAT=mat('Reclaimed painted panel',(.13,.20,.19),.76,.30,'mat_painted_metal_panel_worn','worn_painted',1.7)
WOOD=mat('Retrieved shutter boards',(.23,.16,.10),.82,0,'mat_rotted_wood_planks','rotted_wood_planks',1.5)
ROAD=mat('Cracked original Asphalt02',(.073,.083,.073),.69,0,'mat_wet_cracked_asphalt','RAW_ASPHALT',3.0)
LIME=mat('Water-stained plaster',(.36,.39,.31),.82,0,'mat_water_stained_plaster','water_stained_plaster',2.5)
GLASS=mat('Dead glass',(.024,.039,.038),.40,.28)
LIT=mat('Pale-yellow tube',(.82,.70,.45),.52,0,emit=3.3)
DARK=mat('Depth and gaskets',(.027,.033,.03),.92)
MOSS=mat('Muted leaves',(.10,.19,.07),.82)
ROOTMAT=mat('Wet roots',(.12,.093,.052),.83)
GLYPH=mat('Faded ochre stencil',(.44,.34,.18),.86)
WET=mat('Shallow backed damp water',(.041,.054,.050),.19,.0)
V=[(-1,-1,-1),(-1,-1,1),(-1,1,-1),(-1,1,1),(1,-1,-1),(1,-1,1),(1,1,-1),(1,1,1)]
F=[(1,3,2,0),(6,7,5,4),(4,5,1,0),(3,7,6,2),(2,6,4,0),(5,7,3,1)]
def mesh(role,n,verts,faces,m,bevel=0):
 d=bpy.data.meshes.new(n);d.from_pydata(verts,[],faces);d.update();o=bpy.data.objects.new(n,d);sc.collection.objects.link(o);d.materials.append(m)
 uv=d.uv_layers.new(name='UVMap');rep=float(m.get('repeat_m',2.5))
 for f in d.polygons:
  axes=[i for i in range(3) if i!=max(range(3),key=lambda j:abs(f.normal[j]))]
  for li in f.loop_indices:
   v=d.vertices[d.loops[li].vertex_index].co;uv.data[li].uv=(v[axes[0]]/rep+.147,v[axes[1]]/rep+.312)
 if bevel:
  b=o.modifiers.new('Worn bevel','BEVEL');b.width=bevel;b.segments=2;b.limit_method='ANGLE'
 if role!='review':groups.setdefault((role,n),[]).append(o)
 return o
def box(role,n,p,size,m,b=.014):
 assert min(size)>0
 return mesh(role,n,[(p[0]+a*size[0]/2,p[1]+c*size[1]/2,p[2]+d*size[2]/2) for a,c,d in V],F,m,min(b,min(size)*.18))
def beam(role,n,a,b,w,d,m):
 a,b=Vector(a),Vector(b);v=b-a;q=v.to_track_quat('Z','Y');p=(a+b)*.5
 return mesh(role,n,[tuple(p+q@Vector((i*w/2,j*d/2,k*v.length/2))) for i,j,k in V],F,m,min(.005,w*.18,d*.18))
def tube(role,n,pts,r,m,sides=10):
 pts=[Vector(p) for p in pts];vs=[];fs=[]
 for i,p in enumerate(pts):
  q=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized().to_track_quat('Z','Y')
  for j in range(sides):
   a=j*math.tau/sides;vs.append(tuple(p+q@Vector((r*math.cos(a),r*math.sin(a),0))))
 for i in range(len(pts)-1):
  for j in range(sides):fs.append((i*sides+j,i*sides+(j+1)%sides,(i+1)*sides+(j+1)%sides,(i+1)*sides+j))
 fs.extend([tuple(range(sides-1,-1,-1)),tuple((len(pts)-1)*sides+j for j in range(sides))])
 o=mesh(role,n,vs,fs,m)
 if n=='SinkPipe':
  uv=o.data.uv_layers.active
  arc=[0.]
  for a,b in zip(pts,pts[1:]):arc.append(arc[-1]+(b-a).length)
  for f in o.data.polygons:
   if f.index<(len(pts)-1)*sides:
    i=f.index//sides;j=f.index%sides
    coords=[(j/sides,arc[i]),((j+1)/sides,arc[i]),((j+1)/sides,arc[i+1]),(j/sides,arc[i+1])]
    for li,value in zip(f.loop_indices,coords):uv.data[li].uv=value
   else:
    for li in f.loop_indices:
     j=o.data.loops[li].vertex_index%sides;a=j*math.tau/sides
     uv.data[li].uv=(.5+.45*math.cos(a),.5+.45*math.sin(a))
 for f in o.data.polygons:
  if len(f.vertices)==4:f.use_smooth=True
 return o
def cable(role,n,a,b,sag,r,m=M):
 a,b=Vector(a),Vector(b);tube(role,n,[a.lerp(b,j/20)+Vector((0,0,-sag*math.sin(math.pi*j/20))) for j in range(21)],r,m,8)
def slab(role,n,x0,x1,y0,y1,z,th=.23,m=C):
 if x1-x0>.03 and y1-y0>.03:box(role,n,((x0+x1)/2,(y0+y1)/2,z-th/2),(x1-x0,y1-y0,th),m)
def seg(role,n,axis,dep,a,b,lo,hi,m,t=.23):
 if b-a<.025 or hi-lo<.025:return
 box(role,n,((a+b)/2,dep,(lo+hi)/2) if axis=='X' else (dep,(a+b)/2,(lo+hi)/2),(b-a,t,hi-lo) if axis=='X' else (t,b-a,hi-lo),m)
def opened(role,n,axis,dep,a,b,lo,hi,holes,m,t=.28):
 cursor=a
 for u,v,l,h in sorted(holes):
  assert a-.01<=u<v<=b+.01 and lo-.01<=l<h<=hi+.01 and u>=cursor-.01
  seg(role,n,axis,dep,cursor,u,lo,hi,m,t);seg(role,n,axis,dep,u,v,lo,l,m,t);seg(role,n,axis,dep,u,v,h,hi,m,t);cursor=v
 seg(role,n,axis,dep,cursor,b,lo,hi,m,t)
def rail(role,n,a,b,z):
 a,b=Vector((*a,z)),Vector((*b,z));N=max(1,math.ceil((a-b).length/.72))
 for j in range(N+1):
  p=a.lerp(b,j/N);beam(role,n+'Post',p,p+Vector((0,0,1.02)),.043,.043,M)
 for h in (.15,.55,1.02):beam(role,n+'Rail',a+Vector((0,0,h)),b+Vector((0,0,h)),.042,.045,M)
def lantern(role,n,p,aim,ceiling):
 x,y,z=p;box(role,'Housing_'+n,(x,y,z+.075),(.55,.23,.15),M)
 for dx in (-.18,.18):beam(role,'LampMount',(x+dx,y,z+.14),(x+dx,y,ceiling),.034,.034,M)
 box(role,n,p,(.47,.15,.019),LIT);lights.append({'mesh':n,'xyz':list(p),'aim':list(aim),'color_rgb':[.82,.70,.45]})
X0=-5.3;X1=5.2;Y0=-7.65;Y1=6.9;H=3.58;CX=2.94;W0=1.84;W1=4.04;S=-3.88;N=2.84
for k in range(3):
 z=k*H
 if not k:slab('interior','GradeSlab',X0,X1,Y0,Y1,z)
 else:
  slab('interior','SouthTransferSlab',X0,X1,Y0,S,z);slab('interior','NorthTransferSlab',X0,X1,N,Y1,z);slab('interior','WestCourtSlab',X0,W0,S,N,z);slab('interior','EastTransferSlab',W1,X1,S,N,z)
  for x in (W0,W1):rail('interior','WellSideGuard',(x,S+.05),(x,N-.07),z)
  if k==2:rail('interior','FinalLandingGuard',(W0,S),(W1,S),z)
 for x in (X0,X1):seg('shell','PartyWall','Y',x,Y0,Y1,z,z+H,C,.31)
 opened('shell','RearWall','X',Y1,X0,X1,z,z+H,[(-3.98,-2.39,z+.89,z+2.41),(1.52,3.38,z+.95,z+2.48)],C,.31)
 for x in (-3.2,2.45):box('shell','RearRecess',(x,Y1+.07,z+1.64),(1.36,.08,1.38),GLASS)
 for y0,y1,y in [(-7.4,-.10,-4.30),(-.10,6.56,2.06)]:
  opened('interior','RoomSpine','Y',-.76,y0,y1,z,z+H-.22,[(y-.58,y+.58,z,z+2.31)],LIME,.18)
  doors.append({'name':f'Room_{k}_{y}','xyz':[-.76,y,z],'width':1.16,'height':2.31})
  for s in (-1,1):box('interior','DoorJamb',(-.76,y+s*.61,z+1.13),(.29,.12,2.26),M)
  box('interior','DoorHead',(-.76,y,z+2.36),(.29,1.29,.10),M)
  slots.append({'name':f'Cache_{k}_{y}','xyz':[-3.85,y+.82,z+.08]});box('interior','CacheSupport',(-3.85,y+.82,z+.04),(.69,.49,.08),M)
 seg('interior','RoomDivider','X',-.10,X0+.16,-.76,z,z+H-.22,C,.19)
 if k<2:
  steps=[];run=(N-S)/22
  for i in range(22):
   y=S+(i+.5)*run;h=z+(i+1)*H/22;steps.append([CX,y,h]);treads.append([CX,y,h])
   box('interior','StairTread',(CX,y,h-.074),(1.89,run+.006,.148),M)
   if i%4==0:
    for x in (CX-.91,CX+.91):beam('interior','StairPost',(x,y,h),(x,y,h+.98),.043,.043,M)
  for x in (CX-.91,CX+.91):
   beam('interior','StairStringer',(x,S-.06,z-.045),(x,N+.06,z+H-.12),.14,.18,M)
   beam('interior','StairHandrail',(x,S,z+.98),(x,N,z+H+.98),.045,.045,M)
  routes[f'flight_{k}']=[[CX,S-.28,z]]+steps+[[CX,N+.35,z+H]]
 routes[f'return_{k}']=[[CX,N+.35,z],[.53,N+.35,z],[.53,S-.50,z],[CX,S-.50,z],[CX,S-.28,z]]
 for j,y in enumerate((-4.3,2.06)):routes[f'room_{k}_{j}']=[[.53,y,z],[-.76,y,z],[-2.55,y,z]]
 for x in (X0+.32,-1.06,X1-.29):
  for y in (Y0+.37,6.51):box('interior','BearingPier',(x,y,z+H/2),(.44,.49,H),C)
 if k==0:lantern('interior','Lantern_EntryInner',(.16,-5.62,z+3.19),(.40,-3.8,z+1.64),z+H-.23)
 elif k==1:lantern('interior','Lantern_LandingReturn',(CX,3.50,z+3.19),(CX,1.1,z+1.65),z+H-.23)
 else:lantern('interior','Lantern_UpperRoom',(.53,-.30,z+3.19),(.53,-2.0,z+1.6),z+H-.30)

# Three different facade layouts, not a periodic uniform grid. Real punched holes with deep returns.
fronts=[
 [(-4.85,-2.10,.38,2.54,'shutter'),(-.88,1.02,0,2.60,'entry'),(2.17,4.72,.69,2.45,'board')],
 [(-4.88,-2.28,.77,2.64,'cage'),(-1.55,.15,.94,2.31,'board'),(1.43,3.84,.66,2.95,'glass')],
 [(-4.63,-2.19,.74,2.51,'board'),(-1.47,.92,.69,2.77,'glass'),(2.10,4.82,.81,2.63,'cage')]]
def frontwindow(role,n,x0,x1,y,lo,hi,style):
 xc=(x0+x1)/2;w=x1-x0;h=hi-lo
 for x in (x0,x1):box(role,n+'Jamb',(x,y-.035,(lo+hi)/2),(.17,.48,h+.10),RIB if style=='cage' else M)
 box(role,n+'Head',(xc,y-.04,hi+.055),(w+.13,.47,.17),M)
 if style!='entry':box(role,n+'Sill',(xc,y-.17,lo-.065),(w+.28,.61,.15),C)
 if style=='entry':return
 if style=='glass':
  for j in range(3):box(role,n+'Pane',(x0+(j+.5)*w/3,y+.025,(lo+hi)/2),(w/3-.055,.07,h-.13),GLASS)
  for x in (x0+w/3,x0+w*2/3):box(role,n+'Mullion',(x,y-.09,(lo+hi)/2),(.065,.13,h),M)
 elif style=='shutter':
  box(role,n+'ShutterBack',(xc,y+.04,(lo+hi)/2),(w-.10,.12,h-.11),DARK)
  for i in range(int(h/.115)):box(role,n+'ShutterLath',(xc,y-.06,lo+.06+i*.113),(w-.12,.15,.089),CORR,.006)
  box(role,n+'RollHousing',(xc,y-.24,hi+.10),(w+.17,.41,.32),PAT)
 else:
  box(role,n+'BackRecess',(xc,y+.105,(lo+hi)/2),(w-.11,.11,h-.12),GLASS)
  for j in range(5):
   z=lo+.14+j*(h-.27)/5
   if j==2 and style=='cage':continue
   beam(role,n+'BoardedSlat',(xc-w*.48,y-.13,z),(xc+w*.48,y-.13,z+R.uniform(-.12,.12)),.08,min(.27,h/6),WOOD if j%3 else PAT)
  for x in (x0+.16,x1-.16):beam(role,n+'BoardBrace',(x,y-.19,lo+.08),(x+.09,y-.19,hi-.10),.079,.058,M)
  if style=='cage':
   for j in range(4):
    x=x0+(j+.5)*w/4;beam(role,n+'CagedBar',(x,y-.29,lo),(x,y-.29,hi),.037,.038,M)
for k,bays in enumerate(fronts):
 z=k*H;opened('shell','FrontCastWall','X',Y0,X0,X1,z,z+H,[(a,b,z+lo,z+hi) for a,b,lo,hi,s in bays],C,.32)
 for j,(a,b,lo,hi,s) in enumerate(bays):
  frontwindow('shell',f'Bay{k}_{j}',a,b,Y0,z+lo,z+hi,s)
  if k and j!=1:box('shell','WeatherRunoffPatch',((a+b)*.5,Y0-.171,z+3.13),(b-a+.15,.027,.31),PAT)
 for a,b in ((X0,-2.85),(-1.94,X1)):box('shell','DeepTransferBand',((a+b)/2,Y0-.21,z+H-.19),(b-a,.45,.22),RIB)
 for x in (-5.0,1.17,4.98):box('shell','ExternalPilasterRib',(x,Y0-.25,z+H*.5),(.29,.48,H-.03),RIB)
routes['arrival']=[[.07,Y0-1.1,0],[.07,Y0+.22,0],[.07,-5.7,0],[.53,-4.38,0],[CX,S-.50,0],[CX,S-.28,0]]
doors.append({'name':'StreetThreshold','xyz':[.07,Y0,0],'width':1.90,'height':2.60})
slab('shell','EntryThreshold',-1.01,1.27,Y0-1.45,Y0+.11,0,.18)
for x in (-1.19,1.34):
 box('shell','CanopyPier',(x,Y0-.96,1.39),(.19,.20,2.78),M);beam('shell','CanopyTension',(x,Y0-.11,3.26),(x,Y0-1.56,2.79),.052,.052,M)
for j in range(10):
 x=-1.23+(j+.5)*.267;beam('shell','CanopyFold',(x,Y0-.04,2.94),(x,Y0-1.67,2.78),.26,.061,PAT if j%4 else CORR)
box('shell','CanopyDripEdge',(.12,Y0-1.69,2.79),(2.8,.15,.14),M)
lantern('shell','Lantern_EntryHood',(.12,Y0-.95,2.69),(.12,Y0-.67,.4),2.90)
# Cage galleries with physical wall seats, braced ties and split partial infill.
for k,a,b in [(1,-5.00,-2.09),(2,-1.55,3.53)]:
 z=k*H+.065;edge=Y0-1.42
 slab('shell','SupportedBalcony',a,b,edge,Y0+.16,z,.19,M);box('shell','BearingLedger',((a+b)/2,Y0-.08,z-.20),(b-a+.12,.29,.24),M)
 for x in (a+.17,b-.18,(a+b)/2):
  beam('shell','WallSeatBracket',(x,Y0-.16,z-.96),(x,edge+.11,z-.15),.125,.11,M)
  box('shell','BracketBearingPlate',(x,Y0-.18,z-.77),(.26,.11,.41),PAT);beam('shell','BalconyTieRod',(x,Y0-.15,z+1.50),(x,edge+.17,z+.02),.046,.046,M)
 rail('shell','ReclaimedBalcony',(a,edge+.05),(b,edge+.05),z)
 for x in (a,b):rail('shell','ReturnBalcony',(x,edge+.05),(x,Y0+.03),z)
 for j in range(max(1,int((b-a)/.49))):
  if j%3:box('shell','PartialCageSteel',(a+.24+j*.49,edge+.13,z+.48),(.43,.055,.65),PAT if j%2 else CORR)
for x,z in [(-3.0,4.05),(3.67,4.45),(1.41,7.93)]:
 box('shell','ACFrame',(x,Y0-.39,z),(.66,.56,.57),PAT);box('shell','FanWell',(x,Y0-.694,z),(.48,.07,.47),DARK)
 for j in range(6):box('shell','ACGrille',(x,Y0-.745,z-.19+j*.076),(.46,.041,.028),M)
 for s in (-1,1):beam('shell','ACBracket',(x+s*.21,Y0-.10,z-.56),(x+s*.21,Y0-.57,z-.28),.05,.053,M)
 tube('shell','CondensateDrain',[(x+.31,Y0-.45,z-.18),(x+.43,Y0-.22,z-.33),(x+.43,Y0-.20,z-.64)],.019,M,8)
for x in (-4.98,4.91):
 tube('shell','Riser',[(x,Y0-.31,.35),(x,Y0-.31,6.5),(x-.09,Y0-.26,6.75),(x-.09,Y0-.26,10.53)],.069,M,12)
 for z in [1.0,2.8,4.9,6.7,8.6,10.25]:
  box('shell','RiserClampDock',(x,Y0-.145,z),(.22,.13,.19),PAT);box('shell','ClampSteelFront',(x,Y0-.35,z),(.18,.075,.067),M)
for ix,x,z,w,h in [(0,1.13,4.3,.82,2.16),(1,-4.56,6.65,.62,1.46)]:
 y=Y0-.64;box('shell','BladeHousing_'+str(ix),(x,y,z),(.15,w,h),PAT)
 for dz in (-h*.31,h*.31):beam('shell','BladeSocket',(x,Y0-.09,z+dz),(x,y,z+dz),.085,.09,M)
 for side in (-1,1):
  for j in range(3):
   Z=z+h*.28-j*h*.28;X=x+side*.084
   for a,b in [((X,y-.17,Z+.1),(X,y+.10,Z+.1)),((X,y+.10,Z+.1),(X,y-.1,Z-.11)),((X,y-.1,Z-.11),(X,y+.15,Z-.11)) if j%2 else ((X,y-.17,Z+.1),(X,y-.17,Z-.09))]:beam('shell','BladeGlyph_'+str(ix),a,b,.025,.027,GLYPH)
for j in range(4):
 a=(-5.0,Y0-.34,8.62+j*.17);b=(5.0,Y0-.33,8.79+j*.12);cable('shell','FacadeCable',a,b,.42+j*.09,.016+j*.002)
 for p in (a,b):box('shell','CableEyePlate',(p[0],Y0-.18,p[2]),(.20,.13,.23),M)
# Distinct scenic roof silhouette, not a blank box.
Z=3*H;slab('shell','StructuralRoof',X0,X1,Y0,Y1,Z,.30)
for a,b in [(X0,-3.38),(-2.8,.54),(1.14,X1)]:
 box('shell','BrokenParapet',((a+b)/2,Y0+.04,Z+.31),(b-a,.28,.62),C)
 box('shell','PatchedCap',((a+b)/2,Y0+.03,Z+.66),(b-a+.05,.38,.10),RIB)
for a,b in [(-3.38,-2.8),(.54,1.14)]:
 for j in range(3):beam('shell','ExposedParapetRebar',(a+.08+j*.14,Y0+.01,Z+.07),(a+.22+j*.12,Y0-.03,Z+.50),.025,.025,M)
cx=-2.6;cy=1.3;rad=.91
for x in (cx-.55,cx+.55):
 for y in (cy-.54,cy+.54):
  box('shell','CisternFoot',(x,y,Z+.1),(.43,.43,.20),C);beam('shell','CisternLeg',(x,y,Z+.20),(x,y,Z+1.44),.12,.12,M);beam('shell','CisternBrace',(x,y,Z+.24),(cx,cy,Z+1.40),.08,.08,M)
tube('shell','CisternCylinder',[(cx,cy,Z+1.40),(cx,cy,Z+3.15)],rad,M,48)
for zz in (Z+1.52,Z+2.06,Z+2.91):tube('shell','CisternBand',[(cx,cy,zz-.047),(cx,cy,zz+.047)],rad+.025,PAT,48)
tube('shell','CisternCap',[(cx,cy,Z+3.12),(cx,cy,Z+3.23)],rad+.05,PAT,48)
tube('shell','CisternDrain',[(cx+rad,cy,Z+1.72),(cx+rad+.15,cy,Z+1.68),(cx+rad+.15,cy,Z+.31),(cx+rad+.79,cy,Z+.27)],.043,M,12)
for x in (.8,4.48):
 for y in (-2.30,4.5):box('shell','ServiceRoomPost',(x,y,Z+1.12),(.19,.21,2.23),M)
for j in range(10):
 y=-1.98+j*.67;box('shell','SidePatchCladding',(4.45,y,Z+1.12),(.15,.64,2.10),CORR if j%3 else PAT)
for j in range(6):
 x=1.07+j*.60
 if j not in (1,2):box('shell','FrontPatchCladding',(x,-2.23,Z+1.07),(.58,.14,2.03),CORR)
 else:
  box('shell','VentLower',(x,-2.24,Z+.53),(.58,.14,1.06),PAT)
  for i in range(5):box('shell','RooftopVentLouver',(x,-2.31,Z+1.17+i*.14),(.59,.12,.072),M)
for j in range(18):
 x=.52+(j+.5)*.238;beam('shell','SlopedRoofSheet',(x,-2.53,Z+2.52),(x,4.73,Z+2.17),.248,.075,CORR if j%5 else PAT)
for y in (-2.25,.55,4.4):beam('shell','RoofPurlin',(.67,y,Z+2.38-(y+2.3)*.049),(4.65,y,Z+2.38-(y+2.3)*.049),.12,.11,M)
tube('shell','DeadAntennaPole',[(4.75,4.95,Z+.18),(4.75,4.95,Z+4.4)],.046,M)
box('shell','MastFoot',(4.75,4.95,Z+.10),(.46,.46,.20),C)
for z in (Z+3.42,Z+3.83,Z+4.1):beam('shell','AntennaElement',(4.10,4.95,z),(5.29,4.95,z),.028,.03,M)
for p in [(3.5,5.9,Z+.26),(4.65,3.7,Z+.20)]:cable('shell','MastGuy',(4.75,4.95,Z+3.3),p,.13,.012)
for qx,qy,qz in [(-4.4,Y0-.39,Z+.16),(-2.92,Y0-.37,7.22),(3.88,Y0-.49,7.25),(4.55,4.62,Z+.05)]:
 box('shell','RootTrough',(qx,qy,qz+.12),(1.03,.47,.23),M);box('shell','RootSoil',(qx,qy,qz+.245),(.91,.38,.055),ROOTMAT)
 for i in range(7):
  p=Vector((qx+R.uniform(-.43,.43),qy-.21,qz+.28))
  for j in range(R.randint(7,13)):
   u=p+Vector((R.uniform(-.13,.13),R.uniform(-.045,.02),R.uniform(-.25,-.085)));tube('shell','IvyStem',[p,u],.011,ROOTMAT,6)
   for sign in (-1,1):
    c=u+Vector((sign*.11,R.uniform(-.03,.03),-.024));a=c+Vector((-.095,0,.02));b=c+Vector((0,-.048,.066));d=c+Vector((.10,0,-.032));e=c+Vector((0,.018,-.095));mesh('shell','Leaf',[tuple(v) for v in (a,b,d,e,c)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],MOSS)
   p=u

# Reuse exact verified Caretaker geometry from approved CC0 kit.
kit=ROOT/'kit_interior_dressing_junk_and_scavenger_camp';fbx=kit/'caretaker_camp_kit.fbx';place=kit/'placement_and_materials.json'
assert hashlib.sha256(fbx.read_bytes()).hexdigest()=='09cee1fac8a9882314477b938e0b93d31cc7a253b0ae55a4806a73b17b94b65f'
assert hashlib.sha256(place.read_bytes()).hexdigest()=='22538b391dbd1907c54129eac2c6c5c8683237c8f859044ece138379a3e3e5af'
atlas=json.loads(place.read_text())['objects'];pre=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=str(fbx));imported=[o for o in bpy.data.objects if o not in pre];templates={}
for o in imported:
 n=o.name.split('.')[0]
 if o.type=='MESH' and n in atlas and atlas[n]['group'] in ('Bedroll_Bunk','Supply_Crates','Junk_Bags'):
  d=o.data.copy();d.transform(o.matrix_world);d.transform(Matrix.Translation(-Vector(atlas[n]['anchor_atlas_m'])))
  bounds=atlas[n]['local_bounds_m'];mins=[min(v.co[i] for v in d.vertices) for i in range(3)];maxs=[max(v.co[i] for v in d.vertices) for i in range(3)]
  assert max(abs(mins[i]-bounds[0][i]) for i in range(3))<.12 and max(abs(maxs[i]-bounds[1][i]) for i in range(3))<.12,(n,mins,maxs,bounds)
  for i,old in enumerate(d.materials):
   nold=old.name.lower() if old else '';d.materials[i]=LIME if 'plaster' in nold else WOOD if 'wood' in nold else PAT
  templates[n]=d
for o in imported:
 if o.name in bpy.data.objects:bpy.data.objects.remove(o,do_unlink=True)
assert len(templates)==6,sorted(templates)
# Remove unused import-side data so native contains only asset-bound or explicitly retained stage maps.
for m in list(bpy.data.materials):
 if not m.users and m not in (ROAD,WET,C,RIB,M,CORR,PAT,WOOD,LIME,GLASS,LIT,DARK,MOSS,ROOTMAT,GLYPH):bpy.data.materials.remove(m)
for im in list(bpy.data.images):
 if not im.users and im.name not in maps:bpy.data.images.remove(im)
def donor(role,group,target,rot=0):
 q=Matrix.Rotation(rot,4,'Z')
 for n,d0 in sorted(templates.items()):
  if atlas[n]['group']!=group:continue
  d=d0.copy();d.transform(Matrix.Translation(Vector(target))@q);o=bpy.data.objects.new('CC0_'+n,d);sc.collection.objects.link(o)
  if role!='review':groups.setdefault((role,'CC0_'+n),[]).append(o)
  donor_used.append({'mesh':n,'role':role,'at':list(target),'from':'caretaker_camp_kit.fbx'})
for k in range(3):
 z=k*H;donor('interior','Bedroll_Bunk',(-3.45,-6.10,z));donor('interior','Supply_Crates',(-4.30,4.65,z),math.pi/2)
 box('interior','KitchenCounter',(-4.57,1.05,z+.49),(.58,1.19,.98),PAT)
 box('interior','CounterWorktop',(-4.57,1.05,z+1.02),(.66,1.28,.10),M)
 box('interior','CounterWashBasin',(-4.57,1.07,z+1.083),(.39,.50,.018),DARK)
 tube('interior','SinkPipe',[(-4.71,1.27,z+1.06),(-4.71,1.27,z+1.34),(-4.54,1.27,z+1.37)],.026,M)
donor('shell','Junk_Bags',(-4.61,Y0-.90,0));donor('shell','Supply_Crates',(3.23,Y0-.97,0),math.pi/2)
# R2 actual grade room furnishings deliberately away from nominal branch x=-2.55..0.53.
donor('interior','Supply_Crates',(-4.52,-4.69,0),math.pi/2)
box('interior','ActualBedsideDrawer',(-4.73,-3.18,.39),(.60,.84,.78),PAT)
box('interior','DrawerTop',(-4.73,-3.18,.815),(.65,.89,.07),M)
for i in range(3):
 z=.22+i*.22
 box('interior','DrawerFront',(-4.406,-3.18,z),(.052,.64,.19),PAT)
 beam('interior','DrawerHandle',(-4.36,-3.32,z),(-4.36,-3.03,z),.035,.037,M)
for z in (1.32,1.86):
 box('interior','ReuseShelf',(-4.80,-5.15,z),(.43,1.24,.078),WOOD)
 for y in (-5.68,-4.63):beam('interior','ShelfBearingKnee',(-5.13,y,z-.33),(-4.57,y,z-.04),.07,.06,M)
tube('interior','ColdBentTinCup',[(-4.82,-5.38,1.91),(-4.82,-5.38,2.02)],.061,M,24)
box('interior','FoldedParcel',(-4.82,-4.94,1.99),(.25,.21,.17),PAT)
lantern('interior','Lantern_Bedside',(-3.48,-5.08,3.19),(-3.45,-5.85,.75),H-.23)
# Grounded extra scenic roof utility pads and supported duct.
for x,y in [(-1.02,-2.22),(2.72,4.95)]:
 box('shell','RoofUtilityPad',(x,y,Z+.095),(.95,.82,.19),M)
 box('shell','RoofUtilityScreen',(x,y,Z+.46),(.72,.58,.59),PAT)
 for j in range(5):box('shell','UtilityVentLath',(x,y-.32,Z+.29+j*.085),(.56,.08,.032),M)
tube('shell','RoofDuct',[(-1.02,-1.88,Z+.56),(-.98,-1.37,Z+.56),(-.98,-1.37,Z+1.05),(.10,-1.37,Z+1.05)],.14,CORR,20)
for x in (-.98,-.13):
 box('shell','DuctFoot',(x,-1.37,Z+.09),(.39,.37,.18),C);beam('shell','DuctSupport',(x,-1.37,Z+.18),(x,-1.37,Z+.93),.08,.08,M)
box('shell','ServicePullboxSeat',(-1.63,Y0-.19,1.66),(.43,.10,.75),M)
box('shell','ServicePullbox',(-1.63,Y0-.33,1.66),(.36,.20,.66),PAT)
tube('shell','VertServiceConduit',[(-1.63,Y0-.32,1.99),(-1.63,Y0-.32,2.40),(-1.55,Y0-.25,2.54),(-1.55,Y0-.25,3.34)],.027,M,10)
for z in (2.23,2.81,3.19):box('shell','ServiceClamp',(-1.55,Y0-.18,z),(.13,.12,.092),M)
slab('shell','BrokenSidewalk',X0,X1,Y0-1.43,Y0,-.02,.20,C)
# Export is intentionally never executed in default cheap review. Not QA.
def export_full():
 dg=bpy.context.evaluated_depsgraph_get();byrole={'shell':[],'interior':[]};counts={}
 for (role,name),obs in groups.items():
  chunk=[];tris=0;part=0
  def output(items,num):
   if not items:return
   bpy.ops.object.select_all(action='DESELECT')
   for o in items:o.select_set(True)
   bpy.context.view_layer.objects.active=items[0]
   if len(items)>1:bpy.ops.object.join()
   o=items[0];o['release_name']=f'{name}_chunk{num:02d}' if len(obs)>1 else name
   o.data.calc_loop_triangles();v=len(o.data.loop_triangles);assert 0<v<17000
   counts[o.name]=v;byrole[role].append(o)
  for old in obs:
   d=bpy.data.meshes.new_from_object(old.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);d.transform(old.matrix_world);d.calc_loop_triangles()
   if tris+len(d.loop_triangles)>15000 or len(chunk)>=72:
    output(chunk,part);part+=1;chunk=[];tris=0
   ob=bpy.data.objects.new('Temporary',d);sc.collection.objects.link(ob);chunk.append(ob);tris+=len(d.loop_triangles)
  output(chunk,part)
  for old in obs:
   if old.name in bpy.data.objects:bpy.data.objects.remove(old,do_unlink=True)
 for obs in byrole.values():
  for o in obs:o.name=o['release_name']
 for role,obs in byrole.items():
  out=P/f'cistern_court_{role}.fbx';assert not out.exists()
  bpy.ops.object.select_all(action='DESELECT')
  for o in obs:o.select_set(True)
  bpy.ops.export_scene.fbx(filepath=str(out),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',path_mode='RELATIVE',embed_textures=False,object_types={'MESH'},add_leaf_bones=False)
 meta={'title':'Cistern Court','meters_per_unit':1,'Z_up':True,'plot_m':[24,24],'occupied_above_grade':3,'basement':False,'basement_chance':.70,'basement_geometry':'not selected in this authored variant','scenic_roof_service_tiers':1,'not_walkable':['service balconies','roof structures'],'lights':lights,'doors':doors,'chest_slots':slots,'walking_paths':routes,'tread_samples':treads,'tris':counts,'images':list(maps.values()),'donor_mesh_placements':donor_used}
 out=P/'manifest.json';assert not out.exists();out.write_text(json.dumps(meta,indent=2))
 for im in bpy.data.images:
  if im.source=='FILE' and Path(im.filepath).name in [r['file'] for r in maps.values()]:im.filepath='//'+Path(im.filepath).name
 out=P/'cistern_court.blend';assert not out.exists();bpy.ops.wm.save_as_mainfile(filepath=str(out),relative_remap=False)
if FULL:export_full()
# Real review context is separate from exported plot, with different built-up facade types and lane endpoint.
nt=ROAD.node_tree;ln=nt.links;nd=nt.nodes;pr=nd.get('Principled BSDF')
old=pr.inputs['Base Color'].links[0].from_socket;mix=nd.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(.61,.66,.62,1);ln.new(old,mix.inputs[1]);ln.new(mix.outputs[0],pr.inputs['Base Color'])
old=pr.inputs['Roughness'].links[0].from_socket;q=nd.new('ShaderNodeMapRange');q.inputs['To Min'].default_value=.24;q.inputs['To Max'].default_value=.76;ln.new(old,q.inputs['Value']);ln.new(q.outputs[0],pr.inputs['Roughness'])
for x in nd:
 if x.type=='NORMAL_MAP':x.inputs['Strength'].default_value=.55
WET.node_tree.nodes.get('Principled BSDF').inputs['IOR'].default_value=1.333
box('review','ExtendedWideReviewStreet',(0,-24.6,-.169),(57,9.35,.24),ROAD,0)
box('review','AsphaltCanyonGrade',(8,-12.1,-.169),(57,15.8,.24),ROAD,0)
for j in range(51):
 x=-12+j*.83;box('review','GutterCurb',(x,-9.32,-.045),(.81,.24,.21),C,.01)
 if not int(x*10)%5:box('review','RepairedSidewalk',(x,-8.76,-.07),(.79,.85,.13),C)
def puddle(x,y,rx,ry):
 pts=[(x,y,-.047)]
 for j in range(49):
  a=j*math.tau/49;f=.88+.08*math.sin(a*3)+.035*math.cos(a*7)+R.uniform(-.025,.025);pts.append((x+math.cos(a)*rx*f,y+math.sin(a)*ry*f,-.047))
 mesh('review','IrregularFlushPuddle',pts,[(0,j+1,1+(j+1)%49) for j in range(49)],WET)
for a in [(-5.8,-11.7,1.35,.60),(-1.6,-10.55,1.53,.43),(3.44,-12.2,1.26,.63),(9.3,-9.98,2.12,.58),(14.7,-12,1.45,.61),(20,-10.3,1.8,.55)]:puddle(*a)
def neighbor(x0,x1,y,levels,offset):
 w=x1-x0
 for k in range(levels):
  z=k*3.48;sty=['shutter','board','glass'] if not k else ['glass','board','cage'];count=3 if w>7.4 else 2;bays=[]
  for j in range(count):
   xc=x0+(j+.5)*w/count+(.12 if (k+j)%2 else -.09);ww=(w/count)*(.63 if k else .75);bays.append((xc-ww/2,xc+ww/2,z+.64,z+2.65,sty[(k+j+offset)%3]))
  opened('review','ContextActualOpenings','X',y,x0,x1,z,z+3.48,[(a,b,l,h) for a,b,l,h,s in bays],RIB if (k+offset)%3==0 else C,.35)
  for a,b,l,h,s in bays:frontwindow('review','ContextBay',a,b,y,l,h,s)
  if (k+offset)%3!=0 and (k+offset)%2==1:
   edge=y-1.04;slab('review','ContextGallery',x0+.35,x1-.39,edge,y+.16,z,.17,M);rail('review','ContextGalleryGuard',(x0+.35,edge),(x1-.39,edge),z)
   for t in (x0+.58,x1-.58):beam('review','ContextBracket',(t,y-.15,z-.78),(t,edge+.09,z-.10),.1,.09,M)
 for x in (x0+.20,x1-.20):seg('review','ContextPartyReturn','Y',x,y,y+4.35,0,levels*3.48,C,.27);box('review','ContextFrontRib',(x,y-.20,levels*1.74),(.30,.41,levels*3.48),RIB)
 slab('review','ContextRoof',x0,x1,y,y+4.35,levels*3.48,.21)
 if offset%2==0:
  xc=(x0+x1)*.5;box('review','ContextBlade',(xc,y-.61,4.2),(.14,1.04,1.53),PAT)
  for dz in (-.48,.48):beam('review','ContextBladeStrut',(xc,y-.09,4.2+dz),(xc,y-.63,4.2+dz),.074,.071,M)
neighbor(-13,-5.48,Y0+.05,4,0);neighbor(5.39,12.35,Y0-.02,5,1);neighbor(12.54,20.4,Y0+.26,4,2);neighbor(20.6,28.45,Y0+.22,6,3)
# Reflect context by object transform; negative scale remains a preview-only transform.
for i,(a,b,h) in enumerate([(-13,-6,5),(-5.78,1,4),(1.2,8.22,5),(8.43,15.42,5),(15.58,22.9,4),(23.11,29.27,6)]):
 pre=set(sc.objects);neighbor(a,b,-16.85,h,i+5)
 for o in [o for o in sc.objects if o not in pre]:o.scale.y=-1;o.location.y=-33.70;o['review_opposite']=True
pre=set(sc.objects);neighbor(-16.85,-7.70,29.55,5,11)
for o in [o for o in sc.objects if o not in pre]:o.matrix_world=Matrix(((0,1,0,0),(1,0,0,0),(0,0,1,0),(0,0,0,1)))
for i,(x,z) in enumerate([(-7.0,6.7),(-2.6,7.8),(3.4,8.1),(9.5,6.6),(15.1,9.0),(20.8,7.8),(26.3,8.37)]):
 for j in range(3):
  a=(x+j*.18,Y0-.24,z+j*.19);b=(x+.40+.21*math.sin(i)+j*.16,-16.61,z+.25*math.sin(i+j)+j*.17);cable('review','StreetCableSpan',a,b,.58+j*.20+.09*(i%3),.016+j*.003)
  box('review','CableHostPlate',(a[0],Y0-.18,a[2]),(.18,.13,.21),M);box('review','CableHostPlate',(b[0],-16.76,b[2]),(.18,.13,.21),M)
for pos in [(-6.9,-9.04,-.02),(6.31,-9.07,-.02),(14.44,-9,-.02),(21.21,-9.02,-.02)]:donor('review','Junk_Bags',pos)
for pos in [(9.75,-16.1,-.047),(19.15,-16.1,-.047)]:donor('review','Supply_Crates',pos)
def area(p,t,E,size,c,name):
 d=bpy.data.lights.new(name,'AREA');d.energy=E;d.shape='DISK';d.size=size;d.color=c;o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
area((2,-12.4,22),(2,-8,3),12800,8.2,(.79,.90,.97),'OvercastSkyOpening')
area((23,-12,23),(18,-11,4),9300,11,(.86,.93,.90),'DistantSkyOpening')
for l in lights:
 x,y,z=l['xyz'];area((x,y,z-.035),l['aim'],145 if 'Hood' in l['mesh'] else 183,.42,(1,.88,.62),'Preview_'+l['mesh'])
sc.world.use_nodes=True;bg=sc.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.17,.23,.23,1);bg.inputs[1].default_value=.46
fog=bpy.data.materials.new('Review humidity');fog.use_nodes=True;nd=fog.node_tree.nodes;lk=fog.node_tree.links
for n in list(nd):nd.remove(n)
o=nd.new('ShaderNodeOutputMaterial');v=nd.new('ShaderNodeVolumeScatter');v.inputs['Color'].default_value=(.61,.72,.70,1);v.inputs['Density'].default_value=.0035;v.inputs['Anisotropy'].default_value=.15;lk.new(v.outputs[0],o.inputs['Volume'])
box('review','BoundedReviewHaze',(5,-11.6,9.5),(64,25,26),fog,0)
cam=bpy.data.objects.new('ReviewCamera',bpy.data.cameras.new('ReviewCamera'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.clip_end=150
sc.render.engine='BLENDER_EEVEE';sc.eevee.taa_render_samples=48 if FULL else 24
sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.resolution_x=1920 if FULL else 640;sc.render.resolution_y=1080 if FULL else 360;sc.render.resolution_percentage=100
if FULL and '--package-only' in sys.argv:
 out=P/'cistern_court_review_scene.blend';assert not out.exists()
 bpy.ops.wm.save_as_mainfile(filepath=str(out),relative_remap=False)
 print('PACKAGE AND REVIEW CONTEXT SAVED; NO RENDER',flush=True)
 sys.exit(0)
for n,p,t,lens in [('street_eye',(-10.5,-12.89,1.68),(1.8,-8.7,3.33),21),('wide_roof',(0,-27.2,13.0),(0,-2.0,6.8),26),('entry_detail',(.08,-9.85,1.66),(.13,-4.7,1.73),24),('furnished_room',(-2.45,-3.12,1.66),(-3.75,-5.55,.90),24),('interior_return',(.53,-5.7,1.66),(2.96,-2.25,1.82),23),('stair_route',(CX,S-.50,1.67),(CX,-.30,2.61),24)]:
 for o in sc.objects:
  if o.get('review_opposite'):o.hide_render=(n=='wide_roof')
 f=P/('preview_'+n+'.png' if FULL else 'blockout_'+n+'.png');assert not f.exists()
 cam.location=p;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;sc.render.filepath=str(f);bpy.ops.render.render(write_still=True);print('ACTUAL VIEW',f,flush=True)





