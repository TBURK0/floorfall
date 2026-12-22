"""Civic Registry Exchange / original government office source. Default renders low-res review; --full is gated."""
import bpy, math, random, json, hashlib, sys
from pathlib import Path
from mathutils import Vector, Matrix
P=Path(__file__).resolve().parent; ROOT=P.parents[1]; R=random.Random(818); FULL=False
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1
groups={};maps={};lights=[];doors=[];slots=[];routes={};treads=[];donor_used=[];support_sites=[];file_seats=[]
PINNED_SOURCE_MAPS={'mat_mossy_concrete_wall/mossy_concrete_albedo.png': '768fbc2771b815615f13c3df378ae8caf6e6ccdef09fdd9f246ecba18d1d65c4', 'mat_mossy_concrete_wall/mossy_concrete_normal_gl.png': '2b307c8c53ba6cdc9140c1a9861fbf567919a13b39d1c8321babd07bbce6c377', 'mat_mossy_concrete_wall/mossy_concrete_roughness.png': '762465add5d427903cf01dc46166af281ab6a084c12218614df4c83ec856d781', 'mat_ribbed_precast_cement_cladding/ribbed_precast_albedo.png': 'ce9e033933072d8498b55c62b3fef6b450a02bbf1c1da9b484940c6fa992a826', 'mat_ribbed_precast_cement_cladding/ribbed_precast_normal_gl.png': '32b17b6d87129501fc6b832eac6de1cbe4a1629117d3a9524c19992696e5da79', 'mat_ribbed_precast_cement_cladding/ribbed_precast_roughness.png': '54e70ff20578b180845c4357979612ce37375c09c7b7a76f6b5736651e02c2a2', 'mat_corroded_steel_plate/corroded_steel_plate_albedo.png': 'c679be5929d24fe66e0ce58c86575d613f41faa9e1cd8666c014205c861d4570', 'mat_corroded_steel_plate/corroded_steel_plate_normal_gl.png': 'e65adce5ddc611e4c91d9cb710c4bb4735a1629edbbc49e834fd9b2b2a9e8907', 'mat_corroded_steel_plate/corroded_steel_plate_roughness.png': '93e183ee5b666e1e8e87634fd415ac28b0702120f5882c2bb2fd6e1668f4f486', 'mat_rusted_corrugated_metal/rusted_corrugated_metal_albedo.png': '8df3cfe296caf887a0c526aeff428260f0804a63bdab35dc91bf5e3ece9101b4', 'mat_rusted_corrugated_metal/rusted_corrugated_metal_normal_gl.png': 'f8409d9e9649af5966089d55b49eed89f51e011de525960fa2ee70bf0dd883e4', 'mat_rusted_corrugated_metal/rusted_corrugated_metal_roughness.png': '2d81718846e83308640fd8ed2e342cf9d21963dca5c6052cc657e05b7267754d', 'mat_painted_metal_panel_worn/worn_painted_albedo.png': '6286bc1659da60098008b2f0f5a2421f52b75f38323e3c74697e70d4938a4090', 'mat_painted_metal_panel_worn/worn_painted_normal_gl.png': '84f95ceb49ffc4cf737632255a96c4c0238f08327c5d27b46ccc970cd513e73f', 'mat_painted_metal_panel_worn/worn_painted_roughness.png': '703e2dc97c7f99f7799a765fea4f980729c5513960e16b94fd21808d755bd9b0', 'mat_rotted_wood_planks/rotted_wood_planks_albedo.png': 'f31c791748ae888252bfc21fc15a1aad29f276830395a41fb8049df2c85b844f', 'mat_rotted_wood_planks/rotted_wood_planks_normal_gl.png': '1a9b7351ac74f53b6520290311932a0f0a8f2c22cc2ab04cc1de7263eae46276', 'mat_rotted_wood_planks/rotted_wood_planks_roughness.png': '4293cff9965ca60321955a62216ef9f4886cae02dcf390d5652a515ce74a94b7', 'bld_rail_siding/candidate_dead_rail_canyon_r2/asphalt02_calibrated_albedo.png': '9c8fe4b643f81dbbda8fb584a9eb8c76ce721dd812b0cfb1beb588b5fdd78b1a', 'mat_wet_cracked_asphalt/input_nor_gl.png': 'f96c0a1664e556d233b3f76e8f70ab08af5b1c342786efb99b72b8854563440e', 'mat_wet_cracked_asphalt/input_rough.png': '778fc203e68ddeee5fd42214f199a3d43498f46cda75a60dc9286074d81c9fff', 'mat_water_stained_plaster/water_stained_plaster_albedo.png': 'c78bf87138b55fbef0e44347636245d76afc1f426b8d933c4ead7d7094f2138c', 'mat_water_stained_plaster/water_stained_plaster_normal_gl.png': '6ecf0d0d6afb1ecd0caeeb51625e9b4827a5d216afab07967b1b6c7b4c7ed4e5', 'mat_water_stained_plaster/water_stained_plaster_roughness.png': '3341291972d29273fff0f73d5e72767030508da0cc016b7c7b16e348fb2915bf', 'mat_broken_terrazzo_floor/broken_terrazzo_floor_albedo.png': 'faefb98445e7b86e3d9ffa6363d9cb89e873b6cd774e1c61e58220c8834f13e6', 'mat_broken_terrazzo_floor/broken_terrazzo_floor_normal_gl.png': 'caf3df2c6a67b863a182df30d91212dc86bd7f6438bfac1dc08844771deb1216', 'mat_broken_terrazzo_floor/broken_terrazzo_floor_roughness.png': 'd54d3e9860253f6a1e5daf6dae650fd27483dd20dbd91ee5d6b66cbdb0f3fc4b', 'mat_futuristic_composite_wall_panels/futuristic_composite_albedo.png': 'c820ba22204c3bca1c2a12d961be183ad24ad3eb22a1d2efba7ff673d90c0312', 'mat_futuristic_composite_wall_panels/futuristic_composite_normal_gl.png': '94b51898aabcd0ad44ed2bda4e6155797a7c670b80efa4488d0abfe74efec101', 'mat_futuristic_composite_wall_panels/futuristic_composite_roughness.png': 'c898068d2cb91bc569792e63eb40a4fe29e392512bd4fa712801a8e76b8877f6', 'mat_dirty_glass_cracked/dirty_glass_cracked_albedo.png': '33b11e841236c94641b97692d220609ad67adfeb851aed10b135184c25dcc5b0', 'mat_dirty_glass_cracked/dirty_glass_cracked_normal_gl.png': '4cc875b5d0c5526756da72da9465d5240c8d8767c67b979d9bc4a38b6792e178', 'mat_dirty_glass_cracked/dirty_glass_cracked_roughness.png': '5bf7ec8162ada2ae865980337eaebb59e099c6b46fa7c7715903e855ade9a2e7'}
def mat(name,c,rough=.72,metal=0,folder=None,stem=None,repeat=2.2,emit=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=emit
 if folder:
  for k,s in [('albedo','Base Color'),('normal_gl','Normal'),('roughness','Roughness')]:
   if stem=='RAW_ASPHALT':
    src=ROOT/folder/('input_'+{'albedo':'diff','normal_gl':'nor_gl','roughness':'rough'}[k]+'.png');dst=P/('asphalt02_original_'+k+'.png')
    pins={'albedo':'0f33cc1f8142bc1c19858b95f694dbf3a7be99a3c385462b1729cf65804af1d3','normal_gl':'f96c0a1664e556d233b3f76e8f70ab08af5b1c342786efb99b72b8854563440e','roughness':'778fc203e68ddeee5fd42214f199a3d43498f46cda75a60dc9286074d81c9fff'}
    assert hashlib.sha256(src.read_bytes()).hexdigest()==pins[k]
    if k=='albedo':
     src=ROOT/'bld_rail_siding/candidate_dead_rail_canyon_r2/asphalt02_calibrated_albedo.png';dst=P/'asphalt02_calibrated_albedo.png'
     assert hashlib.sha256(src.read_bytes()).hexdigest()=='9c8fe4b643f81dbbda8fb584a9eb8c76ce721dd812b0cfb1beb588b5fdd78b1a'
   else:src=ROOT/folder/f'{stem}_{k}.png';dst=P/src.name
   key=src.relative_to(ROOT).as_posix();assert key in PINNED_SOURCE_MAPS and hashlib.sha256(src.read_bytes()).hexdigest()==PINNED_SOURCE_MAPS[key],key
   dst=src
   o=n.new('ShaderNodeTexImage');o.image=bpy.data.images.load(str(src),check_existing=True);assert tuple(o.image.size)==(2048,2048)
   o.image.colorspace_settings.name='sRGB' if k=='albedo' else 'Non-Color';maps[o.image.name]={'file':dst.name,'size':[2048,2048],'color_space':o.image.colorspace_settings.name,'sha256':hashlib.sha256(dst.read_bytes()).hexdigest()}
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
TER=mat('Broken civic aggregate terrazzo',(.25,.27,.23),.65,0,'mat_broken_terrazzo_floor','broken_terrazzo_floor',2.0)
COM=mat('Institutional charcoal service composite',(.14,.18,.17),.64,.32,'mat_futuristic_composite_wall_panels','futuristic_composite',2.4)
SCRATCH=mat('Opaque damaged service window backed pane',(.046,.054,.052),.52,.18,'mat_dirty_glass_cracked','dirty_glass_cracked',1.25)
GLASS=mat('Dead glass',(.024,.039,.038),.40,.28)
LIT=mat('glow_a_Pale-yellow tube',(.82,.70,.45),.52,0,emit=3.3)
DARK=mat('Depth and gaskets',(.027,.033,.03),.92)
MOSS=mat('Muted leaves',(.10,.19,.07),.82)
ROOTMAT=mat('Wet roots',(.12,.093,.052),.83)
GLYPH=mat('Faded ochre stencil',(.44,.34,.18),.86)
WET=mat('Shallow rainwater basin',(.031,.044,.040),.055,.24)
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
 if True:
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

# Metric public registry service station: actual three floors plus archival basement.
# Wide 48m tile, 26m wide main shell; sidewalk/plinth and context obey 24m bound.
X0=-13;X1=13;Y0=-13.4;Y1=13.1;H=3.65;CX=8.65;W0=7.46;W1=9.84;S=-3.25;N=5.00
# Assign physical floor top face only; avoid terrazzo texture on the exposed concrete ceiling underside.
def floor_panel(n,x0,x1,y0,y1,z,th=.23):
 o=box('interior',n,((x0+x1)/2,(y0+y1)/2,z-th/2),(x1-x0,y1-y0,th),C)
 o.data.materials.append(TER)
 uv=o.data.uv_layers.active
 for f in o.data.polygons:
  if f.normal.z>.9:
   f.material_index=1
   for li in f.loop_indices:
    v=o.data.vertices[o.data.loops[li].vertex_index].co;uv.data[li].uv=(v.x/2.0+.137,v.y/2.0+.321)
# The front admissions hall is open on ground; upper rooms open to true corridor/stair.
for k in (-1,0,1,2):
 z=k*H
 if k==-1:floor_panel('ArchiveFoundationSlab',X0,X1,Y0,Y1,z,.28)
 else:
  floor_panel('SouthTransferSlab',X0,X1,Y0,S,z);floor_panel('NorthTransferSlab',X0,X1,N,Y1,z)
  floor_panel('WestTransfer',X0,W0,S,N,z);floor_panel('EastTransfer',W1,X1,S,N,z)
  for x in (W0,W1):rail('interior','WellGuard',(x,S+.08),(x,N-.08),z)
  if k==2:rail('interior','FinalTopLandingGuard',(W0,S),(W1,S),z)
 # Each storey has an actual shell, not a series of stacked solid mass cubes.
 for x in (X0,X1):seg('shell','LateralCastWall','Y',x,Y0,Y1,z,z+H,C,.32)
 if k==-1:seg('shell','BelowGradeFront','X',Y0,X0,X1,z,z+H,C,.35)
 opened('shell','RearCastWall','X',Y1,X0,X1,z,z+H,[] if k==-1 else [(-10.6,-8.3,z+.82,z+2.78),(-3.5,-1.25,z+.95,z+2.72),(4.7,6.5,z+.96,z+2.77)],C,.32)
 if k!=-1:
  for x in (-9.45,-2.38,5.60):box('shell','RearInsetGlazing',(x,Y1+.07,z+1.80),(1.88,.08,1.68),GLASS)
 # Actual load-bearing piers at front/rear and west side; no piers on declared corridors or stairs.
 for x in (-12.45,-5.35,10.9,12.46):
  for y in (Y0+.42,Y1-.43):box('interior','BearingColumn',(x,y,z+H*.5),(.65,.67,H),C)
 if k<2:
  route=[];step=(N-S)/22
  for i in range(22):
   y=S+(i+.5)*step;h=z+(i+1)*H/22
   route.append([CX,y,h]);treads.append([CX,y,h])
   box('interior','StairTread',(CX,y,h-.081),(2.10,step+.006,.162),M)
   if i%4==0:
    for x in (CX-1.015,CX+1.015):beam('interior','StairPost',(x,y,h),(x,y,h+1.02),.046,.046,M)
  for x in (CX-1.015,CX+1.015):
   beam('interior','StairStringer',(x,S-.08,z-.055),(x,N+.08,z+H-.14),.16,.19,M)
   beam('interior','StairHandrail',(x,S,z+1.02),(x,N,z+H+1.02),.055,.055,M)
  routes['flight_%s'%k]=[[CX,S-.32,z]]+route+[[CX,N+.45,z+H]]
 routes['return_%s'%k]=[[CX,N+.45,z],[5.58,N+.45,z],[5.58,S-.65,z],[CX,S-.65,z],[CX,S-.32,z]]
 # West service rooms and private archive/offices. Ground front is main public admissions room.
 for yy0,yy1,dy in ((Y0+.22,-1.10,-7.0),(-1.10,Y1-.22,6.10)):
  if not(k==0 and dy<0):
   opened('interior','RegistrySpine','Y',-1.8,yy0,yy1,z,z+H-.24,[(dy-.75,dy+.75,z,z+2.34)],LIME,.22)
   doors.append({'name':f'Office_{k}_{dy}','xyz':[-1.8,dy,z],'width':1.5,'height':2.34})
   for t in (-1,1):box('interior','OfficeDoorJamb',(-1.8,dy+t*.78,z+1.16),(.30,.12,2.32),M)
   box('interior','OfficeDoorHead',(-1.8,dy,z+2.39),(.31,1.68,.12),M)
  routes[f'office_{k}_{dy}']=[[5.58,dy,z],[-.85,dy,z],[-1.8,dy,z],[-4.25,dy,z]]
  cache=(-10.7,dy+2.5,z+.07);slots.append({'name':f'RecordsCache_{k}_{dy}','xyz':list(cache)});box('interior','CacheSupport',(cache[0],cache[1],z+.035),(.74,.50,.07),M)
 seg('interior','WestRoomDivider','X',-1.10,X0+.18,-1.8,z,z+H-.24,C,.24)
 # Sparse actual mounted fixture at each circulation core, practical only.
 lantern('interior',f'Lantern_Core_{k}',(5.58,1.25,z+3.22),(5.58,-.5,z+1.1),z+H-.24)
 # Ceiling-mounted conduits and dead grille, out of headspace.
 for y in (-9.9,8.9):tube('interior','CeilingServiceRun',[(-12.3,y,z+3.13),(-3.1,y,z+3.13),(-2.6,y,z+3.26)],.065,M,12)
route_entry=[[.55,Y0-1.0,0],[.55,Y0+.3,0],[.55,-10,0],[5.58,-10,0],[5.58,S-.65,0],[CX,S-.65,0],[CX,S-.32,0]]
routes['entry_to_stairs']=route_entry;doors.append({'name':'PublicEntrance','xyz':[.55,Y0,0],'width':2.36,'height':2.78})
# Human-scale sheltered civic admission vestibule: true walls with apertures, corridor bends and desk alcove.
# Main route still turns east at y=-10 through actual 2.15m aperture.
opened('interior','EntryCheckinLeftPartition','Y',-1.25,Y0+.21,-7.0,0,H-.24,[(-11.35,-8.75,0,2.48)],LIME,.22)
opened('interior','EntryCheckinRightPartition','Y',3.20,Y0+.21,-8.30,0,H-.24,[(-11.12,-8.84,0,2.48)],COM,.24)
for x,y,l,h in [(-1.25,-10.05,-11.35,-8.75),(3.20,-9.98,-11.12,-8.84)]:
 for yy in (l-.06,h+.06):box('interior','AdmissionJamb',(x,yy,1.23),(.32,.11,2.46),M)
 box('interior','AdmissionHead',(x,y,2.53),(.32,h-l+.22,.11),RIB)
 doors.append({'name':f'AdmissionsOpening{x}','xyz':[x,y,0],'width':h-l,'height':2.48})
routes['admissions_checkin']=[[.55,-10.75,0],[-1.25,-10.05,0],[-3.7,-10.05,0],[-3.7,-6.16,0]]
# Upper floor partitioned office banks with actual connected portals, not one empty big room.
for k in (1,2):
 z=k*H
 for a,b,y in [(Y0+.21,-1.25,-7.0),(-.95,Y1-.22,6.10)]:
  opened('interior','OfficeBankPartition','Y',-9.20,a,b,z,z+H-.24,[(y-.80,y+.80,z,z+2.36)],LIME,.19)
  for yy in (y-.84,y+.84):box('interior','OfficeBankJamb',(-9.20,yy,z+1.16),(.27,.10,2.32),M)
  box('interior','OfficeBankHead',(-9.20,y,z+2.40),(.27,1.78,.12),M)
  doors.append({'name':f'BankOffice_{k}_{y}','xyz':[-9.20,y,z],'width':1.6,'height':2.36})
  routes[f'bank_office_{k}_{y}']=[[-4.25,y,z],[-7.50,y,z],[-9.20,y,z],[-10.2,y,z]]
# A physically attached light under the first landing over the stair, not floating in the shaft.
lantern('interior','Lantern_StairLanding',(CX,N+.62,H+3.22),(CX,1.60,2.20),2*H-.24)
# Recessed public faÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â§ade: precast pier fins, screen blade signs and concrete cantilever supported by pillars.
facades=[
 [(-11.9,-8.8,.68,2.75,'shutter'),(-7.7,-4.2,.85,2.73,'glass'),(-.63,1.73,0,2.78,'entry'),(3.5,6.9,.84,2.78,'board'),(9.15,11.48,.84,2.63,'glass')],
 [(-11.6,-8.6,.70,2.79,'glass'),(-7.45,-4.55,.90,2.80,'board'),(-2.8,.4,.75,2.80,'glass'),(2.5,5.48,.68,2.89,'glass'),(8.8,11.1,.90,2.66,'shutter')],
 [(-11.5,-8.6,.92,2.68,'board'),(-7.2,-4.0,.64,2.84,'glass'),(-2.32,.5,.91,2.78,'glass'),(3.0,5.65,.72,2.87,'board'),(9.2,11.33,.77,2.75,'glass')]]
def window(role,n,a,b,y,l,h,style):
 x=(a+b)/2;w=b-a
 for u in (a,b):box(role,n+'DeepJamb',(u,y-.12,(l+h)/2),(.18,.59,h-l+.12),RIB)
 box(role,n+'SteelHead',(x,y-.12,h+.07),(w+.25,.60,.18),M)
 if style=='entry':return
 box(role,n+'DeepSill',(x,y-.19,l-.065),(w+.24,.66,.145),C)
 if style=='glass':
  for j in range(3):
   u=a+(j+.5)*w/3
   box(role,n+'RecessedPane',(u,y+.085,(l+h)/2),(w/3-.07,.08,h-l-.12),SCRATCH if (n in ('RegistryWindow0_1','RegistryWindow2_2') and j==0) else GLASS)
   if j==1:box(role,n+'Mullion',(u,y-.10,(l+h)/2),(.076,.23,h-l-.08),M)
 elif style=='shutter':
  box(role,n+'ShutterBack',(x,y+.06,(l+h)/2),(w-.12,.10,h-l-.10),DARK)
  for i in range(int((h-l)/.15)):box(role,n+'ShutterLath',(x,y-.09,l+.08+i*.15),(w-.12,.14,.11),CORR,.004)
  box(role,n+'ShutterMotor',(x,y-.20,h+.19),(w+.15,.41,.28),PAT)
 else:
  box(role,n+'SealedDarkRecess',(x,y+.07,(l+h)/2),(w-.1,.1,h-l-.08),GLASS)
  for j in range(4):beam(role,n+'BentMetalBoard',(a+.10,y-.14,l+.22+j*.39),(b-.11,y-.13,l+.20+j*.39+R.uniform(-.13,.13)),.12,.28,PAT if j%2 else M)
for k,bays in enumerate(facades):
 z=k*H
 opened('shell','StreetFacade','X',Y0,X0,X1,z,z+H,[(a,b,z+l,z+h) for a,b,l,h,sty in bays],C,.36)
 for i,(a,b,l,h,sty) in enumerate(bays):
  window('shell',f'RegistryWindow{k}_{i}',a,b,Y0,z+l,z+h,sty)
  if sty!='entry':box('shell','LocalizedRunoffLine',((a+b)/2,Y0-.195,z+3.17),(b-a+.2,.032,.18),PAT)
 # Heavy concrete transfer beams offset every floor; strong civic rhythm rather than generic repeated panes.
 for a,b in [(X0,-3.15),(-2.25,7.60),(8.12,X1)]:box('shell','CastTransferBand',((a+b)/2,Y0-.28,z+H-.27),(b-a,.67,.31),RIB)
for x in (-12.6,-8.1,-3.3,2.18,7.82,12.52):
 box('shell','GroundedCivicPier',(x,Y0-.36,5.47),(.48,.73,10.94),RIB)
 # Insets at upper, exterior weather strips instead of decorative brick.
 for z in (1.2,4.9,8.57):box('shell','BearingPlatePatch',(x,Y0-.76,z),(.38,.05,.76),PAT)
# Public entry sheltered bridge plinth; structural columns clear of door route.
slab('shell','CivicThresholdCanopy',-3.0,4.0,Y0-2.05,Y0+.16,3.08,.25,RIB)
for x in (-2.63,3.62):
 box('shell','CanopyFoot',(x,Y0-1.77,.10),(.66,.65,.20),C);box('shell','CanopyPier',(x,Y0-1.77,1.55),(.35,.42,2.95),C)
 beam('shell','CanopyBrace',(x,Y0-1.71,2.28),(x,Y0-.22,2.88),.13,.14,M)
lantern('shell','Lantern_RegistryEntry',(.55,Y0-1.1,2.70),(.55,Y0+.4,1.10),2.83)
# Habitation details clustered at admission: durable scuffed panel wall with bolted threshold guard.
for x in (-1.16,2.92):
 box('interior','ThresholdKickplate',(x,-12.35,.38),(.07,1.28,.54),PAT)
 for y in (-12.83,-11.90):box('interior','KickplateSeat',(x,y,.43),(.09,.28,.10),M)
# Institutional oversized signage: faded embossed emblem composed from original invented glyph strokes.
box('shell','Sign_RegistryLintel',(.5,Y0-2.08,3.23),(6.8,.16,.65),PAT)
for i in range(8):
 x=-2.45+i*.83;y=Y0-2.175;z=3.23
 for a,b in [((x-.21,y,z+.17),(x+.18,y,z+.17)),((x+.18,y,z+.17),(x-.14,y,z-.15)),((x-.14,y,z-.15),(x+.17,y,z-.15)) if i%2 else ((x-.21,y,z+.17),(x-.21,y,z-.14))]:beam('shell','Sign_RegistryGlyph',a,b,.046,.035,GLYPH)
for i,(x,z,h) in enumerate([(-8.10,4.68,2.75),(7.82,7.87,2.30)]):
 y=Y0-.91;box('shell',f'Blade_Registry_{i}',(x,y,z),(.15,1.18,h),PAT)
 for zz in (z-h*.33,z+h*.33):beam('shell','BladeWallSocket',(x,Y0-.17,zz),(x,y,zz),.10,.11,M)
 for sign in (-1,1):
  X=x+sign*.085
  for k in range(4):
   zz=z+h*.32-k*h*.22
   for a,b in [((X,y-.25,zz+.13),(X,y+.16,zz+.13)),((X,y+.16,zz+.13),(X,y-.13,zz-.13))]:beam('shell','Blade_RegistryGlyph',a,b,.028,.035,GLYPH)
# Asymmetric landmark registry identity: deep narrow civic sign spine mechanically seated on existing cast pier.
# No giant repeated billboard; one stacked directory with a distinct crest and salvaged repairs.
x=-3.30;y=Y0-.91
for j,(zz,hh,ww) in enumerate([(4.05,1.45,1.46),(5.70,1.64,1.24),(7.62,1.90,1.43),(9.04,.76,1.16)]):
 box('shell','Sign_CivicDirectoryBackplate',(x,y,zz),(ww,.18,hh),COM if j%2==0 else PAT)
 for dz in (-hh*.32,hh*.32):
  beam('shell','DirectoryStructuralSocket',(x,Y0-.31,zz+dz),(x,y,zz+dz),.11,.11,M)
  box('shell','DirectoryBearingPad',(x,Y0-.31,zz+dz),(.35,.15,.27),M)
 for dx in (-ww*.43,ww*.43):
  beam('shell','DirectoryMetalEdgeFrame',(x+dx,y-.13,zz-hh*.47),(x+dx,y-.13,zz+hh*.47),.052,.052,M)
 # Bent top plaque, broken graphic stripe and two distinctly shaped invented characters.
 box('shell','Sign_DirectoryFadedHeader',(x,y-.115,zz+hh*.34),(ww*.75,.055,.16),GLYPH)
 for t in (-1,1):
  a=x+t*.22;c=zz-.04
  beam('shell','Sign_DirectoryGlyph',(a-.13,y-.16,c+.22),(a+.13,y-.16,c+.22),.031,.029,GLYPH)
  beam('shell','Sign_DirectoryGlyph',(a-.13,y-.16,c+.22),(a-.13,y-.16,c-.17),.031,.029,GLYPH)
  beam('shell','Sign_DirectoryGlyph',(a-.13,y-.16,c-.17),(a+.15,y-.16,c-.17+t*.07),.031,.029,GLYPH)
# Practical lamp and damaged protective cowl, mounted within the portal and above head height.
box('shell','EntryCanopyServiceFascia',(.55,Y0-1.91,2.95),(3.2,.18,.22),COM)
for dx in (-.96,.96):box('shell','CanopyFasciaScrew',(.55+dx,Y0-2.01,2.95),(.062,.025,.062),M)
# Real setback balcony service shelf and bracket load path. Scenic, not declared accessible.
for level,a,b in [(1,-11.7,-4.2),(2,2.65,6.6)]:
 z=level*H+.08;edge=Y0-1.14
 slab('shell','ServiceBalcony',a,b,edge,Y0+.12,z,.19,M);box('shell','BalconyWallLedger',((a+b)*.5,Y0-.13,z-.16),(b-a+.15,.31,.24),M)
 for x in (a+.21,(a+b)/2,b-.19):beam('shell','LoadBracket',(x,Y0-.17,z-.95),(x,edge+.10,z-.14),.15,.14,M)
 rail('shell','ServiceBalconyGuard',(a,edge+.06),(b,edge+.06),z)
 for x in (a,b):rail('shell','BalconyReturn',(x,edge+.06),(x,Y0+.04),z)
 for j in range(int((b-a)/.55)):
  if j%3!=1:box('shell','ScavengedGuardPanel',(a+.27+j*.55,edge+.07,z+.53),(.49,.065,.76),PAT if j%2 else CORR)
# Mounted external AC banks, visible mount brackets and conduits.
for x,z in [(-10.2,4.22),(-6.1,4.51),(-1.4,7.66),(5.2,7.63),(10.1,7.92)]:
 box('shell','ACChassis',(x,Y0-.46,z),(.78,.63,.64),PAT);box('shell','ACFanRecess',(x,Y0-.80,z),(.59,.04,.50),DARK)
 for j in range(6):box('shell','ACGrille',(x,Y0-.845,z-.20+j*.082),(.55,.046,.03),M)
 for a in (-.27,.27):beam('shell','ACBearing',(x+a,Y0-.17,z-.57),(x+a,Y0-.68,z-.27),.07,.07,M)
 tube('shell','ACCondensate',[(x+.36,Y0-.48,z-.21),(x+.46,Y0-.28,z-.39),(x+.46,Y0-.28,z-.79)],.027,M,10)
for x in (-12.07,7.08,12.06):
 tube('shell','FacadeServiceRiser',[(x,Y0-.47,.30),(x,Y0-.47,5.42),(x+.14,Y0-.41,5.62),(x+.14,Y0-.41,10.92)],.085,M,12)
 for z in (1.15,3.05,4.89,6.68,8.65,10.12):box('shell','RiserBearingClamp',(x,Y0-.30,z),(.29,.29,.18),M)
for j in range(6):
 a=(-12.5,Y0-.42,9.87+j*.13);b=(12.5,Y0-.45,9.76+j*.15);cable('shell','FacadeCableBundle',a,b,.55+j*.11,.02+j*.001)
 for p in (a,b):box('shell','CableWallSocket',(p[0],Y0-.22,p[2]),(.24,.25,.23),M)
# Roof: stepped administration tower crown, utility workshop, cistern load frames, ducts and antennas.
Z=3*H
roof=box('shell','StructuralRoof',((X0+X1)/2,(Y0+Y1)/2,Z-.15),(X1-X0,Y1-Y0,.30),C)
roof.data.materials.append(PAT)
for face in roof.data.polygons:
 if face.normal.z>.9:face.material_index=1
# Real coalesced plant court facing street: weathered dark mechanical plinth, louver bank, duct and bearing steel.
box('shell','MechanicalPlantPlinth',(1.55,-7.3,Z+.15),(5.60,2.80,.30),C)
for i,x in enumerate([-.38,1.51,3.39]):
 box('shell','AirHandlerFoot',(x,-7.3,Z+.38),(1.70,2.20,.16),M)
 box('shell','AirHandlerCasing',(x,-7.3,Z+1.20),(1.63,2.05,1.48),COM)
 for j in range(7):box('shell','AirHandlerRealLouver',(x,-8.37,Z+.58+j*.18),(1.42,.10,.073),M)
 for dx in (-.64,.64):box('shell','AirHandlerFramePost',(x+dx,-8.39,Z+1.19),(.075,.12,1.28),PAT)
 tube('shell','AirHandlerFanDuct',[(x,-7.3,Z+1.93),(x,-7.3,Z+2.45)],.41,M,24)
 tube('shell','AirHandlerFanCap',[(x,-7.3,Z+2.43),(x,-7.3,Z+2.54)],.49,PAT,24)
 for dx in (-.64,.64):beam('shell','AirHandlerTie',(x+dx,-7.99,Z+.48),(x+dx,-8.35,Z+.67),.06,.07,M)
tube('shell','PlantCollectorDuct',[(-.38,-7.3,Z+2.53),(-.38,-6.05,Z+2.53),(3.39,-6.05,Z+2.53),(3.39,-7.3,Z+2.53)],.19,M,16)
for xx in (-.38,1.55,3.39):
 box('shell','CollectorFoot',(xx,-6.05,Z+.17),(.43,.43,.34),C)
 beam('shell','CollectorBearingPost',(xx,-6.05,Z+.34),(xx,-6.05,Z+2.34),.097,.097,M)
# Taller weathered rooftop exhaust spine supported by its own plinth rather than a floating box.
for x,y in [(-10.75,-9.6),(-9.65,-9.6)]:
 box('shell','ExhaustPierFoot',(x,y,Z+.17),(.62,.62,.34),C);tube('shell','ExhaustTowerTube',[(x,y,Z+.34),(x,y,Z+4.66)],.26,M,20)
 tube('shell','ExhaustRainCap',[(x,y,Z+4.63),(x,y,Z+4.76)],.36,PAT,20)
 for zz in (Z+.95,Z+2.35,Z+3.65):tube('shell','ExhaustFlange',[(x,y,zz-.04),(x,y,zz+.04)],.31,PAT,20)
 beam('shell','ExhaustTowerBrace',(x,y,Z+2.3),(x+(.63 if x< -10 else -.63),y+.68,Z+.30),.08,.09,M)
for x0,x1,y0,y1,h in [(-12.6,-5.2,-11.2,-2.2,2.9),(-4.9,-.8,-10.4,-4.3,1.55),(5.2,11.7,2.8,10.8,2.3)]:
 for x in (x0+.19,x1-.19):
  for y in (y0+.16,y1-.16):box('shell','RoofPlantBearingPost',(x,y,Z+h*.5),(.32,.35,h),M)
 for y in (y0,y1):seg('shell','PlantPartialWall','X',y,x0,x1,Z,Z+h*.65,PAT,.15)
 for x in (x0,x1):seg('shell','PlantSideWall','Y',x,y0,y1,Z,Z+h*.88,CORR,.14)
 for j in range(int((x1-x0)/.38)):
  x=x0+.19+j*.38;beam('shell','ScavengedRoofSheet',(x,y0-.22,Z+h+.13),(x,y1+.18,Z+h-.15),.39,.09,CORR if j%4 else PAT)
 for y in (y0+.14,y1-.18):beam('shell','RoofBearingRail',(x0-.1,y,Z+h-.02),(x1+.12,y,Z+h-.02),.14,.14,M)
for i,(cx,cy) in enumerate([(-8.0,6.4),(-4.7,7.8)]):
 rad=1.15
 for xx in (cx-.72,cx+.72):
  for yy in (cy-.71,cy+.71):
   box('shell','TankFoot',(xx,yy,Z+.12),(.52,.52,.24),C);beam('shell','TankLeg',(xx,yy,Z+.24),(xx,yy,Z+1.46),.16,.16,M);beam('shell','TankBrace',(xx,yy,Z+.24),(cx,cy,Z+1.39),.09,.09,M)
 tube('shell','WeatherTank',[(cx,cy,Z+1.46),(cx,cy,Z+3.63)],rad,M,40)
 for zz in (Z+1.56,Z+2.42,Z+3.51):tube('shell','SteelTankBand',[(cx,cy,zz-.045),(cx,cy,zz+.045)],rad+.035,PAT,40)
 tube('shell','TankCap',[(cx,cy,Z+3.60),(cx,cy,Z+3.74)],rad+.05,PAT,40)
 tube('shell','TankDrain',[(cx+rad,cy,Z+1.78),(cx+rad+.23,cy,Z+1.65),(cx+rad+.23,cy,Z+.33),(cx+rad+.85,cy,Z+.33)],.06,M,12)
for x,y in [(0.2,2.7),(2.8,2.7),(4.9,-4.4)]:
 box('shell','RoofHVACPad',(x,y,Z+.13),(1.45,1.34,.26),C);box('shell','RoofHVACChassis',(x,y,Z+.69),(1.22,1.10,.85),PAT)
 for j in range(5):box('shell','HVACLouver',(x,y-.58,Z+.38+j*.14),(1.08,.075,.065),M)
tube('shell','ExhaustDuct',[(.2,2.7,Z+.70),(.2,1.3,Z+.72),(2.8,1.3,Z+.72),(2.8,2.7,Z+.73)],.17,M,18)
for x in (.2,2.8):box('shell','ExhaustFoot',(x,1.3,Z+.30),(.35,.31,.60),M)
for x,y in [(11.0,10.9),(-11.2,11.0)]:
 box('shell','AntennaFoundation',(x,y,Z+.12),(.64,.67,.24),C);tube('shell','AntennaMast',[(x,y,Z+.24),(x,y,Z+4.1)],.056,M,12)
 for z in (Z+2.70,Z+3.44,Z+3.88):beam('shell','AntennaElement',(x-.81,y,z),(x+.77,y,z),.034,.035,M)
 for dx,dy in [(-1.1,-1.2),(.73,-1.3)]:cable('shell','MastGuy',(x,y,Z+3.35),(x+dx,y+dy,Z+.18),.13,.010)
for a,b in [(-13,-9.1),(-8.5,-3.2),(-2.6,3.9),(4.7,13)]:
 box('shell','BrokenRoofParapet',((a+b)/2,Y0+.08,Z+.37),(b-a,.32,.74),C);box('shell','RepairedParapetCap',((a+b)/2,Y0+.07,Z+.79),(b-a+.04,.48,.11),RIB)
for a,b in [(-9.1,-8.5),(-3.2,-2.6),(3.9,4.7)]:
 for j in range(4):beam('shell','ExposedRoofRebar',(a+.08+j*.13,Y0+.10,Z+.08),(a+.12+j*.12,Y0+.08,Z+.56),.030,.03,M)
# Grounded rooftop draping growth deliberately clustered, not green paint on facade.
for qx,qy,qz in [(-11.8,Y0-.35,Z+.06),(-6.9,Y0-.41,H+.08),(5.75,Y0-.48,2*H+.08),(10.6,Y0-.37,Z+.05)]:
 box('shell','RootedPlanter',(qx,qy,qz+.14),(1.34,.50,.28),M);box('shell','PlanterWetSoil',(qx,qy,qz+.29),(1.19,.39,.06),ROOTMAT)
 for i in range(8):
  p=Vector((qx+R.uniform(-.53,.53),qy-.21,qz+.32))
  for j in range(R.randint(7,14)):
   v=p+Vector((R.uniform(-.15,.15),-.04+R.uniform(-.025,.045),-R.uniform(.10,.24)))
   tube('shell','LivingIvyStem',[p,v],.012,ROOTMAT,6)
   for sign in (-1,1):
    leaf=v+Vector((sign*.09,-.045,-.04));mesh('shell','IvyLeaf',[tuple(v),tuple(leaf+Vector((0,.025,.044))),tuple(leaf+Vector((sign*.06,-.01,-.005))),tuple(leaf+Vector((0,-.022,-.065)))],[(0,1,2),(0,2,3)],MOSS)
   p=v
# Furniture designed for a civic public office: service counter bays with glazing, real desk/jaw/detail and queue lane.
def monitor(x,y,z):
 box('interior','TerminalFoot',(x,y,z+.035),(.27,.25,.07),M);box('interior','TerminalColumn',(x,y,z+.16),(.08,.10,.25),M)
 box('interior','DeadTerminalHousing',(x,y,z+.36),(.45,.105,.31),PAT);box('interior','DarkLCD',(x,y-.06,z+.36),(.405,.021,.26),GLASS)
 for j in range(4):box('interior','TerminalVent',(x+.17,y+.061,z+.29+j*.047),(.05,.018,.020),DARK)
 tube('interior','TerminalCable',[(x,y+.05,z+.23),(x+.1,y+.20,z+.075),(x+.16,y+.31,z+.01)],.013,DARK,8)
def chair(x,y,z):
 box('interior','ChairSeat',(x,y,z+.467),(.51,.50,.12),PAT)
 box('interior','ChairBack',(x,y+.221,z+.80),(.50,.12,.5),DARK)
 for xx in (x-.20,x+.20):
  for yy in (y-.17,y+.17):
   beam('interior','ChairLeg',(xx,yy,z+.035),(xx,yy,z+.415),.038,.042,M)
   support_sites.append({'kind':'ChairLeg','xyz':[xx,yy,z],'gap_tol':.055})
 for xx in (x-.18,x+.18):beam('interior','ChairBackSupport',(xx,y+.18,z+.41),(xx,y+.22,z+1.03),.04,.04,M)
def desk(x,y,z,w=1.7):
 box('interior','DeskTop',(x,y,z+.79),(w,.77,.09),WOOD)
 for xx in (x-w*.42,x+w*.42):
  for yy in (y-.28,y+.28):
   box('interior','DeskFrameLeg',(xx,yy,z+.35),(.075,.075,.70),M)
   support_sites.append({'kind':'DeskFrameLeg','xyz':[xx,yy,z],'gap_tol':.035})
 box('interior','DrawerCabinet',(x+w*.32,y+.055,z+.39),(.43,.58,.68),PAT)
 for j in range(3):
  zz=z+.18+j*.21;box('interior','FileDrawerFace',(x+w*.32,y-.249,zz),(.39,.031,.17),PAT);beam('interior','DrawerPull',(x+w*.32-.13,y-.276,zz),(x+w*.32+.13,y-.276,zz),.027,.028,M)
 monitor(x-.20,y+.16,z+.835);box('interior','DeadKeyboard',(x-.13,y-.15,z+.85),(.39,.15,.03),DARK)
 for j in range(12):box('interior','KeyboardKey',(x-.31+j*.032,y-.15,z+.872),(.021,.09,.013),PAT,.001)
 box('interior','StampedPaperStack',(x-.53,y-.12,z+.855),(.19,.29,.042),LIME);chair(x,y+.93,z)
def fileshelf(x,y,z):
 for xx in (x-.55,x+.55):
  for yy in (y-.23,y+.23):
   box('interior','RecordsRackLeg',(xx,yy,z+.96),(.058,.058,1.92),M)
   support_sites.append({'kind':'RecordsRackLeg','xyz':[xx,yy,z],'gap_tol':.035})
 for i in range(4):
  zz=z+.15+i*.47;box('interior','RecordsRackShelf',(x,y,zz),(1.19,.54,.068),M)
  for j in range(5):
   if (j+i)%4==2:continue
   xx=x-.45+j*.22;box('interior','FileArchiveBox',(xx,y,zz+.17),(.18,.40,.27),PAT if j%2 else WOOD)
   box('interior','FadedArchiveLabel',(xx,y-.209,zz+.17),(.12,.018,.085),LIME)
# Public registration counters align to the wall and leave a real front walk strip from entrance to stair.
for i,x in enumerate((-10.0,-7.1,-4.2)):
 y=-4.7
 box('interior','RegistrationCounterPanel',(x,y,.52),(2.58,.72,1.04),COM)
 # Lower kickplate, access cover seams, bolt heads and scuffed dark panel, not one solid rectangular block.
 box('interior','CounterRemovableKickplate',(x,y-.39,.115),(2.62,.073,.18),M)
 for dx in (-.87,-.29,.29,.87):
  box('interior','CounterFrontAccessPanel',(x+dx,y-.38,.52),(.49,.036,.66),PAT)
  for xx in (-.16,.16):box('interior','CounterPanelBolt',(x+dx+xx,y-.409,.77),(.036,.023,.036),M)
 box('interior','RegistrationCounterWorktop',(x,y,1.08),(2.78,.92,.12),RIB)
 box('interior','CounterFootChannel',(x,y-.19,.075),(2.62,.50,.15),M)
 for u in (x-1.19,x+1.19):
  box('interior','CounterScreenStanchion',(u,y-.05,1.69),(.087,.16,1.24),M)
 box('interior','CounterUpperScreen',(x,y-.07,2.23),(2.46,.11,.17),M)
 for k in range(2):box('interior','CounterGlassWing',(x+(-1 if k==0 else 1)*.80,y-.05,1.79),(.64,.047,.73),GLASS)
 box('interior','DocumentPassTray',(x,y-.31,1.17),(.47,.31,.052),M)
 monitor(x-.51,y+.23,1.14);chair(x,y+.99,0)
 # Thin paperwork rather than toy cubes, offset imperfectly as hurried evacuation.
 for j in range(4):
  o=box('interior','ScatteredPaperFolio',(x+.43+j*.065,y-.19+j*.026,1.148+j*.012),(.22,.31,.009),LIME,.002)
  o.rotation_euler.z=0.0
 for dx in (-.27,.27):
  box('interior','DocumentTraySide',(x+dx,y-.31,1.206),(.038,.32,.075),M)
 box('interior','CardReaderSeat',(x+.91,y-.28,1.18),(.18,.23,.08),PAT)
 box('interior','CardReaderScreen',(x+.91,y-.29,1.225),(.125,.10,.012),GLASS)
 for j in range(3):box('interior','ReaderDeadButton',(x+.86+j*.05,y-.32,1.238),(.027,.037,.014),M,.001)
 # Hanging ticket numbers from actual overhead support bar with hand-painted glyph shapes.
 box('interior','Sign_CounterTicket',(x,y-.19,2.35),(.72,.10,.22),PAT)
 for j in range(3):beam('interior','Sign_CounterGlyph',(x-.24+j*.22,y-.25,2.29),(x-.11+j*.22,y-.25,2.42),.026,.028,GLYPH)
# Queue rails create segregated admission lanes strictly behind the front room entry axis.
for x in (-11.8,-8.5,-5.5):
 for yy in (-10.9,-8.7):
  tube('interior','QueueStanchion',[(x,yy,.09),(x,yy,1.05)],.040,M,12);tube('interior','StanchionFoot',[(x,yy,.018),(x,yy,.07)],.16,M,20)
 beam('interior','QueueRail',(x,-10.9,.93),(x,-8.7,.93),.045,.045,PAT)
# Seating against left wall, not within office route center y=-7 or admissions corridor.
for y in (-12.05,-11.27):chair(-11.26,y,0)
lantern('interior','Lantern_PublicCounter',(-6.7,-6.2,3.22),(-6.7,-4.7,1.13),H-.24)
# Public admissions ticket dispenser grounded near the left entry-side wall, well clear of all declared paths.
tx=-3.10;ty=-11.5
box('interior','TicketKioskGroundFoot',(tx,ty,.09),(.62,.54,.18),M)
box('interior','TicketKioskColumn',(tx,ty,.68),(.36,.37,1.18),COM)
box('interior','TicketKioskConsole',(tx,ty-.05,1.36),(.50,.50,.28),PAT)
box('interior','TicketKioskRecessedDeadScreen',(tx,ty-.20,1.43),(.34,.07,.13),GLASS)
box('interior','TicketDispenserSlot',(tx,ty-.314,1.30),(.23,.025,.038),DARK)
for j in range(4):box('interior','TicketKioskButton',(tx-.12+j*.08,ty-.312,1.38),(.036,.024,.033),M)
# Wall-seated public archive directory and physical scuffed frame visible behind service counters.
for q,x in enumerate((-10.75,-7.85,-4.95)):
 y=-1.28
 box('interior','PublicNoticeBacking',(x,y,2.0),(2.16,.12,1.14),COM)
 for xx in (x-.97,x+.97):box('interior','NoticeFrameSide',(xx,y-.083,2.0),(.07,.06,1.12),M)
 for j in range(3):
  xx=x-.72+j*.69;box('interior','NoticeWornPage',(xx,y-.073,2.02),(.52,.012,.79),LIME)
  for k in range(4):beam('interior','NoticeFadedGlyphLine',(xx-.18,y-.085,2.27-k*.14),(xx+.15,y-.085,2.27-k*.14),.018,.016,DARK)
# Deliberately one mounted office and one archival aisle bulb; their otherwise sealed rooms are no longer black.
lantern('interior','Lantern_RecordsRoom',(-7.7,-8.8,-H+3.22),(-8.2,-10.0,-H+1.1),-.24)
lantern('interior','Lantern_UpperOffice',(-7.2,8.0,H+3.22),(-8.0,8.8,H+1.1),2*H-.24)
for k in (1,2):
 z=k*H
 for y in (-10.35,8.55):
  desk(-7.8,y,z);desk(-10.75,y+.38,z,1.6)
  fileshelf(-11.95,y+1.85,z)
 for y in (2.3,10.9):fileshelf(-5.05,y,z)
 # Secondary physical office storage/meeting furniture in the actual smaller banks.
 for y in (-12.0,11.95):
  fileshelf(-5.4,y-.30,z);fileshelf(-7.05,y-.30,z)
 for y in (-3.1,3.1):
  box('interior','MeetingTableTop',(-6.05,y,z+.78),(1.44,1.28,.085),WOOD)
  for x in (-6.60,-5.50):
   for yy in (y-.45,y+.45):
    box('interior','MeetingTableLeg',(x,yy,z+.35),(.09,.09,.70),M)
    support_sites.append({'kind':'MeetingTableLeg','xyz':[x,yy,z],'gap_tol':.035})
  for yy in (y-.91,y+.91):chair(-6.05,yy,z)
# Archival basement is a recognisably different records storage use, not another office desk set.
z=-H
def archive_bank(cx,cy,z,n=3):
 # Low footprint on left room wall, long double-depth shelf, authentic structural uprights and file dividers.
 L=n*1.02
 for x in (cx-.43,cx+.43):
  for j in range(n+1):
   y=cy-L/2+j*1.02;box('interior','ArchiveRackFoot',(x,y,z+.06),(.19,.21,.12),M);box('interior','ArchiveRackUpright',(x,y,z+1.11),(.09,.09,2.10),COM)
   support_sites.append({'kind':'ArchiveRackFoot','xyz':[x,y,z],'gap_tol':.035})
 for k in range(4):
  zz=z+.21+k*.48
  box('interior','ArchiveBankShelf',(cx,cy,zz),(.94,L+.10,.065),M)
  for j in range(n):
   yy=cy-L/2+.51+j*1.02
   # Distinct bound folders, leaning dividers and file labels on actual seated volumes, no ungrounded boxes.
   for d in (0,1):
    xx=cx-.22+d*.42
    for i in range(7):
     if (i+2*j+k+d)%7==1:continue
     q=yy-.39+i*.115;h=.29+.035*((i+j)%3)
     box('interior','ArchiveBoundFolder',(xx,q,zz+.035+h*.5),(.34,.085,h),PAT if (i+k)%3 else WOOD,.005)
     if i==3 and d==0:file_seats.append({'xyz':[xx,q,zz+.035],'height':h})
     box('interior','ArchiveFolderSpineLabel',(xx+.178,q,zz+.17),(.015,.066,.12),LIME,.001)
     if i in (2,5):box('interior','ArchiveFolderFingerPull',(xx+.189,q,zz+.26),(.024,.055,.038),DARK,.001)
   box('interior','ArchiveShelfDivision',(cx,yy+.49,zz+.22),(.87,.035,.37),COM)
 for y in (cy-L/2,cy+L/2):box('interior','RackEndBearingPanel',(cx,y,z+.88),(.76,.045,1.43),PAT)
for x,y in [(-11.6,-10.4),(-8.5,-10.2),(-11.6,-3.6),(-8.5,-3.6),(-11.6,3.4),(-8.5,3.3),(-11.6,10.3),(-8.5,10.3)]:archive_bank(x,y,z,3)
# Full-height lockable filing bank near service spine; drawers slide only visually static.
for y in (-11.2,-3.0,3.0,11.4):
 box('interior','ArchiveVerticalCabinet',(-3.4,y,z+.96),(.60,.84,1.92),COM)
 for j in range(6):
  zz=z+.20+j*.29;box('interior','ArchiveDrawerFace',(-3.075,y,zz),(.048,.76,.25),PAT)
  beam('interior','ArchiveDrawerHandle',(-3.04,y-.17,zz),(-3.04,y+.16,zz),.040,.040,M)
  box('interior','ArchiveDrawerLabel',(-3.041,y+.24,zz+.04),(.016,.15,.075),LIME)
 # Footprint kept around declared aisle y=-7 / +6.1; no drawer crossing path.
 for yy in (y-.29,y+.29):box('interior','ArchiveCabinetFoot',(-3.4,yy,z+.065),(.48,.12,.13),M)
# Actual grounded sidewalk and deep canopied threshold.
slab('shell','RegistrySidewalk',X0,X1,Y0-2.25,Y0,0,.23,C)
# Localised rooted sidewalk pockets, one dense corner then a smaller counterpart; no random row of cloned junk.
for cx,cy,rx,ry,num in [(-11.5,Y0-1.52,.68,.35,11),(10.65,Y0-1.49,.44,.26,6)]:
 box('shell','BuriedDrainTrough',(cx,cy,.065),(2*rx+.14,2*ry+.12,.13),M)
 box('shell','DrainTroughSoil',(cx,cy,.143),(2*rx,2*ry,.042),ROOTMAT)
 for j in range(num):
  bx=cx+R.uniform(-rx*.84,rx*.84);by=cy+R.uniform(-ry*.78,ry*.78)
  a=Vector((bx,by,.16));b=a+Vector((R.uniform(-.24,.24),R.uniform(-.12,.12),R.uniform(.13,.48)))
  tube('shell','DrainTroughRootStem',[a,b],.012,ROOTMAT,6)
  for sig in (-1,1):
   c=b+Vector((sig*.105,-.04,.06));mesh('shell','DrainTroughLeaf',[tuple(b),tuple(c+Vector((0,.07,.055))),tuple(c+Vector((sig*.07,-.01,.035))),tuple(c+Vector((0,-.065,-.055)))],[(0,1,2),(0,2,3)],MOSS)
for i in range(21):
 x=-12.7+i*1.26
 if abs(x-.55)<1.4:continue
 box('shell','BrokenCurbBlock',(x,Y0-2.29,-.025),(1.18,.22,.23),C)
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
  d=d0.copy();d.transform(Matrix.Translation(Vector(target))@q);tag='CC0_'+n+'_I%03d'%len(donor_used);o=bpy.data.objects.new(tag,d);sc.collection.objects.link(o)
  if role!='review':groups.setdefault((role,tag),[]).append(o)
  donor_used.append({'mesh':n,'tag':tag,'role':role,'at':list(target),'rotation_z':rot,'local_bounds':atlas[n]['local_bounds_m'],'from':'caretaker_camp_kit.fbx'})

# Keep authentic approved kit props in sparse anchored groups, not repeated hero meshes everywhere.
for k in (1,2):
 z=k*H
 donor('interior','Supply_Crates',(-11.7,-11.55,z),math.pi/2)
 donor('interior','Junk_Bags',(-11.8,11.6,z))
# Exact CC0 wooden storage crates, clustered in genuine archive staging corners out of the declared crossing.
for x,y,a in [(-12.05,-6.15,.10),(-11.70,7.14,math.pi/2),(-7.0,-12.18,.31),(-6.80,11.75,-.32)]:donor('interior','Supply_Crates',(x,y,-H),a)
donor('interior','Junk_Bags',(-7.0,-1.85,-H))
# Main queue waiting cluster on left, one auth kit crate under directory, not an evenly cloned row.
donor('interior','Supply_Crates',(-11.80,-2.10,0),math.pi/2)
donor('shell','Junk_Bags',(-11.8,Y0-1.05,0))
donor('shell','Supply_Crates',(9.7,Y0-.92,0))

# Exact package export. Preserve actual source pins, material links, UV loops and physical geometry.
import shutil
def pieces(d,maxtris=15000):
 d.calc_loop_triangles();ts=list(d.loop_triangles)
 if len(ts)<=maxtris:return [d]
 out=[]
 for j0 in range(0,len(ts),maxtris):
  vs=[];fs=[];lut={};loops=[];mats=[];smooth=[]
  for t in ts[j0:j0+maxtris]:
   f=[]
   for i in t.vertices:
    if i not in lut:lut[i]=len(vs);vs.append(tuple(d.vertices[i].co))
    f.append(lut[i])
   fs.append(tuple(f));loops.append(t.loops);mats.append(d.polygons[t.polygon_index].material_index);smooth.append(d.polygons[t.polygon_index].use_smooth)
  n=bpy.data.meshes.new(d.name+'_chunk');n.from_pydata(vs,[],fs);n.update()
  for ma in d.materials:n.materials.append(ma)
  for i,f in enumerate(n.polygons):f.material_index=mats[i];f.use_smooth=smooth[i]
  for u in d.uv_layers:
   nu=n.uv_layers.new(name=u.name)
   for i,f in enumerate(n.polygons):
    for a,b in zip(f.loop_indices,loops[i]):nu.data[a].uv=u.data[b].uv
  out.append(n)
 return out
def export_exact():
 dg=bpy.context.evaluated_depsgraph_get();byrole={'shell':[],'interior':[]};counts={}
 for (role,name),obs in groups.items():
  chunk=[];tris=0;part=0
  def flush():
   nonlocal chunk,tris,part
   if not chunk:return
   bpy.ops.object.select_all(action='DESELECT')
   for o in chunk:o.select_set(True)
   bpy.context.view_layer.objects.active=chunk[0]
   if len(chunk)>1:bpy.ops.object.join()
   o=chunk[0];o.name=f'{name}_Chunk{part:02d}' if len(obs)>1 or part else name;o.data.calc_loop_triangles()
   assert 0<len(o.data.loop_triangles)<=17000
   counts[o.name]=len(o.data.loop_triangles);byrole[role].append(o);chunk=[];tris=0;part+=1
  for old in obs:
   d=bpy.data.meshes.new_from_object(old.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);d.transform(old.matrix_world)
   for piece in pieces(d):
    piece.calc_loop_triangles();nt=len(piece.loop_triangles);assert 0<nt<=15000
    if tris+nt>15000 or len(chunk)>=72:flush()
    ob=bpy.data.objects.new('TmpExact',piece);sc.collection.objects.link(ob);chunk.append(ob);tris+=nt
  flush()
  for old in obs:
   if old.name in bpy.data.objects:bpy.data.objects.remove(old,do_unlink=True)
 bound={};native_bindings={};source_paths={}
 for role,obs in byrole.items():
  mats={ss.material for o in obs for ss in o.material_slots if ss.material}
  for ma in mats:
   entries=[]
   for node in ma.node_tree.nodes if ma.use_nodes else []:
    if node.type!='TEX_IMAGE' or not node.image or not any(x.is_linked for x in node.outputs):continue
    im=node.image;src=Path(im.filepath);key=src.relative_to(ROOT).as_posix() if src.is_relative_to(ROOT) else None
    if key is None or key not in PINNED_SOURCE_MAPS:
     # Material may have been visited in the other export role, same already copied image path.
     assert im.name in source_paths,(ma.name,im.filepath)
     src=source_paths[im.name];key=src.relative_to(ROOT).as_posix()
    assert hashlib.sha256(src.read_bytes()).hexdigest()==PINNED_SOURCE_MAPS[key]
    h=PINNED_SOURCE_MAPS[key]
    if h not in bound:
     target=P/src.name;assert not target.exists(),target
     with src.open('rb') as fi,target.open('xb') as fo:shutil.copyfileobj(fi,fo,1024*1024)
     assert hashlib.sha256(target.read_bytes()).hexdigest()==h
     bound[h]={'file':target.name,'sha256':h,'size':[2048,2048],'source_relative':key,'colorspace':im.colorspace_settings.name}
    target=P/bound[h]['file'];source_paths[im.name]=src;im.filepath=str(target)
    entries.append({'file':target.name,'sha256':h,'targets':[l.to_socket.name for l in ma.node_tree.links if l.from_node==node]})
   if entries:native_bindings[ma.name]=entries
 for role,obs in byrole.items():
  out=P/f'civic_registry_{role}.fbx';assert not out.exists()
  bpy.ops.object.select_all(action='DESELECT')
  for o in obs:o.select_set(True)
  bpy.context.view_layer.objects.active=obs[0]
  bpy.ops.export_scene.fbx(filepath=str(out),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',path_mode='RELATIVE',embed_textures=False,object_types={'MESH'},add_leaf_bones=False)
 meta={'title':'Civic Registry Exchange','meters_per_unit':1,'Z_up':True,'plot_m':[48,48],'occupied_above_grade':3,'basement':True,'floors_m':[-3.65,0,3.65,7.30],'floor_height_m':H,'not_walkable':['service balconies','roof structures','scenic utility gantry'],'lights':lights,'doors':doors,'chest_slots':slots,'walking_paths':routes,'tread_samples':treads,'triangle_chunks':counts,'maps':list(bound.values()),'native_bindings':native_bindings,'donor_mesh_placements':donor_used,'support_sites':support_sites,'file_folder_seats':file_seats,'review_context_excluded':True}
 out=P/'manifest.json';assert not out.exists();out.write_text(json.dumps(meta,indent=2))
 for im in bpy.data.images:
  if im.name in source_paths:im.filepath='//'+Path(im.filepath).name
 out=P/'civic_registry.blend';assert not out.exists();bpy.ops.wm.save_as_mainfile(filepath=str(out),relative_remap=False)
 print('ASSET_PACKAGE_WRITTEN',len(bound),'actual linked maps',len(counts),'chunks',flush=True)
export_exact()
# Stage-only dense narrow canyon, deliberately irregular widths and heights, no reference pixels.
def district(a,b,y,levels,seed):
 W=b-a
 for k in range(levels):
  z=k*3.45
  cnt=max(2,int(W/(2.3+(seed%3)*.17)));sp=W/cnt;holes=[]
  for j in range(cnt):
   x=a+(j+.5)*sp;w=sp*(.58+.08*((j+seed)%3));lo=z+.79;hi=z+2.60
   holes.append((x-w/2,x+w/2,lo,hi))
  opened('review','DistrictCastWall','X',y,a,b,z,z+3.45,holes,C,.30)
  for j,(aa,bb,lo,hi) in enumerate(holes):
   x=(aa+bb)/2;box('review','DistrictDarkPane',(x,y+.10,(lo+hi)/2),(bb-aa-.06,.08,hi-lo-.10),GLASS)
   for xx in (aa,bb):box('review','DistrictDeepJamb',(xx,y-.07,(lo+hi)/2),(.15,.44,hi-lo),RIB)
   box('review','DistrictSill',(x,y-.19,lo-.08),(bb-aa+.17,.54,.14),C)
   if (j+k+seed)%4==0:
    for i in range(6):box('review','DistrictShutterLath',(x,y-.12,lo+.16+i*.25),(bb-aa-.07,.14,.19),CORR)
   if (j+k+seed)%5==1:
    box('review','DistrictAC',(x+.30,y-.43,lo+.35),(.54,.50,.47),PAT)
    for xx in (x+.12,x+.47):beam('review','DistrictACBracket',(xx,y-.13,lo-.04),(xx,y-.60,lo+.17),.05,.05,M)
  box('review','DistrictTransferBand',((a+b)/2,y-.24,z+3.27),(W,.49,.22),RIB)
  if (k+seed)%3==1:
   edge=y-.95;slab('review','DistrictServiceGallery',a+.30,b-.24,edge,y+.08,z,.16,M);rail('review','DistrictRail',(a+.30,edge),(b-.24,edge),z)
   for x in (a+.46,b-.39):beam('review','DistrictBalconyTie',(x,y-.12,z-.71),(x,edge+.08,z-.14),.10,.10,M)
 for x in (a+.14,b-.15):
  box('review','DistrictReturns',(x,y+2.65,levels*1.725),(.28,5.3,levels*3.45),C)
  tube('review','DistrictRiser',[(x,y-.36,.2),(x,y-.36,levels*3.45)],.045,M,8)
 z=levels*3.45;slab('review','DistrictRoof',a,b,y,y+5.3,z,.24,C)
 for j in range(2):
  x=a+(j+.5)*W/2;box('review','DistrictRoofPad',(x,y+1.48,z+.11),(2.02,1.8,.22),C);box('review','DistrictRoofMachine',(x,y+1.48,z+.63),(1.71,1.40,.82),PAT)
  for i in range(4):box('review','DistrictVentLath',(x,y+.74,z+.35+i*.15),(1.42,.08,.065),M)
# Ground lane actual calibrated asphalt plus backed physical grade and specular rain basins.
basins=[(-7.1,-16.5,1.27,.36),(7.8,-16.6,1.55,.38),(15.8,-25.2,1.8,.39),(-18.4,-16.2,1.87,.34)]
def grade(x,y):
 ans=0
 for cx,cy,rx,ry in basins:
  d=((x-cx)/rx)**2+((y-cy)/ry)**2
  if d<1:ans=min(ans,-.093*(1-d))
 return ans
nx=216;ny=38;verts=[(-54+i*.5,-33+j*.5,grade(-54+i*.5,-33+j*.5)-.045) for j in range(ny+1) for i in range(nx+1)];faces=[]
for j in range(ny):
 for i in range(nx):
  a=j*(nx+1)+i;faces.append((a,a+1,a+nx+2,a+nx+1))
mesh('review','ActualAsphaltTerrain',verts,faces,ROAD)
for x,y,rx,ry in basins:
 pts=[(x,y,-.085)]
 for j in range(43):
  a=j*math.tau/43;v=.65+.11*math.sin(5*a)+.06*math.sin(9*a);pts.append((x+math.cos(a)*rx*v,y+math.sin(a)*ry*v,-.085))
 mesh('review','PhysicalRainBasin',pts,[(0,j+1,1+(j+1)%43) for j in range(43)],WET)
for a,b,y,h,k in [(-34,-23,-12.6,6,1),(-22.9,-13.7,-12.7,5,2),(13.8,21.3,-12.3,6,3),(21.5,31.8,-11.9,8,4),(32,43,-11.2,5,5),(-26,-12,17.9,7,6),(-11,2,18.3,8,7),(2.2,15,18.5,6,8),(15.2,28,19.2,9,9)]:district(a,b,y,h,k)
# Actual narrow alley terminal, stage-only but physically supported layers. Closes the visual canyon instead of horizon void.
for a,b,h,k,x in [(12.3,20.5,7,10,41.3),(20.7,29.55,6,11,40.5),(11.6,28.9,9,12,46.8)]:
 pre=set(sc.objects);district(a,b,0,h,k);q=Matrix.Translation((x,0,0))@Matrix.Rotation(-math.pi/2,4,'Z')
 for ob in [ob for ob in sc.objects if ob not in pre]:ob.matrix_world=q
# High supported terminal plant crossover above lane, no traversal claim.
for y in (-13.4,-26.7):
 box('review','TerminalBridgeAbutment',(27.3,y,7.82),(1.12,.91,2.36),C)
 beam('review','TerminalBridgeSeatingKnee',(27.3,y,6.83),(27.3,y+(-.61 if y>-20 else .61),8.04),.19,.20,M)
slab('review','TerminalServiceBridge',25.9,28.9,-26.7,-13.4,8.46,.42,RIB)
for x in (26.01,28.82):rail('review','TerminalBridgeRail',(x,-26.45),(x,-13.62),8.46)
for y in (-24.6,-22.2,-19.8,-17.4,-15.0):box('review','TerminalBridgeSideScreen',(28.95,y,8.98),(.11,1.76,.85),COM)
# Opposite close facade, staged only; hide from wide roof review, not street eye.
for a,b,h,k in [(-35,-25,5,2),(-24.7,-13,6,3),(-12.7,-2,7,4),(-1.8,8.6,6,5),(8.8,20,5,6),(20.2,32,7,7)]:
 pre=set(sc.objects);district(a,b,0,h,k);q=Matrix.Translation((0,-26.9,0))@Matrix.Rotation(math.pi,4,'Z')
 for o in [o for o in sc.objects if o not in pre]:o.matrix_world=q;o['review_opposite']=True
for x in (-10.4,-3.8,5.4,12.7,18.1):
 pre=set(sc.objects)
 for j in range(3):
  a=(x,Y0-.63,8.78+j*.20);b=(x+R.uniform(-.55,.65),-26.65,8.12+j*.17);cable('review','CanyonSagWire',a,b,.80+j*.20,.018)
 for yy in (Y0-.36,-26.75):box('review','CableEndSocket',(x,yy,8.97),(.28,.20,.46),M)
 for ob in [ob for ob in sc.objects if ob not in pre]:ob['review_opposite']=True
# Context authentic crates/junk clusters, no arbitrary blocks.
for p in [(-15.2,-14.15,0),(15.5,-13.95,0),(-19.1,-14.15,0),(22.8,-13.1,0)]:donor('review','Junk_Bags',p)
def area(p,t,E,size,c,name):
 d=bpy.data.lights.new(name,'AREA');d.energy=E;d.shape='DISK';d.size=size;d.color=c;o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
area((1,-19,31),(1,-9,3),13000,12.2,(.79,.90,.97),'OvercastSkyOpening')
area((23,-17,30),(16,-11,4),7700,13,(.86,.93,.90),'DistantSkyOpening')
for l in lights:
 x,y,z=l['xyz'];area((x,y,z-.035),l['aim'],470 if 'Counter' in l['mesh'] else 480 if 'StairLanding' in l['mesh'] else 390 if ('RecordsRoom' in l['mesh'] or 'UpperOffice' in l['mesh']) else 255,.42,(1,.88,.62),'Preview_'+l['mesh'])
sc.world.use_nodes=True;bg=sc.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.17,.23,.23,1);bg.inputs[1].default_value=.18
fog=bpy.data.materials.new('Review humidity');fog.use_nodes=True;nd=fog.node_tree.nodes;lk=fog.node_tree.links
for n in list(nd):nd.remove(n)
o=nd.new('ShaderNodeOutputMaterial');v=nd.new('ShaderNodeVolumeScatter');v.inputs['Color'].default_value=(.61,.72,.70,1);v.inputs['Density'].default_value=.0029;v.inputs['Anisotropy'].default_value=.15;lk.new(v.outputs[0],o.inputs['Volume'])
haze_obj=box('review','BoundedReviewHaze',(0,-9.6,13.5),(105,54,42),fog,0)
cam=bpy.data.objects.new('ReviewCamera',bpy.data.cameras.new('ReviewCamera'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.clip_end=150
sc.render.engine='BLENDER_EEVEE';sc.eevee.taa_render_samples=16
sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.resolution_x=640;sc.render.resolution_y=360;sc.render.resolution_percentage=100
sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.eevee.taa_render_samples=24
out=P/'civic_registry_review_only.blend';assert not out.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(out),relative_remap=False)
print('REVIEW_ONLY_NATIVE_WRITTEN',out,flush=True)
