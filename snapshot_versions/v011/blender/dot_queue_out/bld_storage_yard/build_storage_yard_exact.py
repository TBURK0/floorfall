"""Silt Exchange Yard / original outdoor job. Default 640 native review only; export gated --full."""
import bpy, math, random, shutil, hashlib, json, sys
from pathlib import Path
from mathutils import Vector, Matrix
P=Path(__file__).resolve().parent;ROOT=P.parents[1];R=random.Random(329);FULL=True
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
S=bpy.context.scene;S.unit_settings.system='METRIC';S.unit_settings.scale_length=1
groups={};maps={};lights=[];placed=[];props={}
def sidecar(src,name,colorspace):
 dst=P/name
 if not dst.exists():shutil.copyfile(src,dst)
 assert hashlib.sha256(src.read_bytes()).digest()==hashlib.sha256(dst.read_bytes()).digest()
 im=bpy.data.images.load(str(dst),check_existing=True);assert tuple(im.size)==(2048,2048),(src,tuple(im.size))
 im.colorspace_settings.name=colorspace;maps[name]={'file':name,'dimensions':[2048,2048],'sha256':hashlib.sha256(dst.read_bytes()).hexdigest(),'colorspace':colorspace};return im
def mat(n,c,rough=.76,metal=0,folder=None,stem=None,repeat=2.3,emission=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;nd=m.node_tree.nodes;ln=m.node_tree.links;p=nd.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=emission
 if folder:
  for k,d in [('albedo','Base Color'),('normal_gl','Normal'),('roughness','Roughness')]:
   src=ROOT/folder/f'{stem}_{k}.png';q=nd.new('ShaderNodeTexImage');q.image=sidecar(src,src.name,'sRGB' if k=='albedo' else 'Non-Color')
   if k=='normal_gl':
    normal=nd.new('ShaderNodeNormalMap');normal.inputs['Strength'].default_value=.37;ln.new(q.outputs['Color'],normal.inputs['Color']);ln.new(normal.outputs[0],p.inputs[d])
   else:ln.new(q.outputs['Color'],p.inputs[d])
 m['repeat_m']=repeat;return m
C=mat('Weathered cast concrete',(.25,.28,.23),folder='mat_mossy_concrete_wall',stem='mossy_concrete',repeat=2.8)
RIB=mat('Ribbed cement liner',(.25,.26,.23),folder='mat_ribbed_precast_cement_cladding',stem='ribbed_precast',repeat=2.1)
M=mat('Grounded oxidized steel',(.14,.12,.09),.68,.65,'mat_corroded_steel_plate','corroded_steel_plate',1.2)
PAT=mat('Patch painted metal',(.16,.23,.19),.72,.45,'mat_painted_metal_panel_worn','worn_painted',1.8)
CORR=mat('Worn folded freight panels',(.20,.17,.13),.75,.4,'mat_rusted_corrugated_metal','rusted_corrugated_metal',1.8)
AS=mat('Original scan calibrated wet asphalt',(.055,.070,.063),.71,.04,repeat=3.3)
raw=ROOT/'mat_wet_cracked_asphalt'
cal=ROOT/'bld_rail_siding/candidate_dead_rail_canyon_r2/asphalt02_calibrated_albedo.png'
for src,sha in [(raw/'input_diff.png','0f33cc1f8142bc1c19858b95f694dbf3a7be99a3c385462b1729cf65804af1d3'),(raw/'input_nor_gl.png','f96c0a1664e556d233b3f76e8f70ab08af5b1c342786efb99b72b8854563440e'),(raw/'input_rough.png','778fc203e68ddeee5fd42214f199a3d43498f46cda75a60dc9286074d81c9fff'),(cal,'9c8fe4b643f81dbbda8fb584a9eb8c76ce721dd812b0cfb1beb588b5fdd78b1a')]:
 assert hashlib.sha256(src.read_bytes()).hexdigest()==sha
nd=AS.node_tree.nodes;ln=AS.node_tree.links;pr=nd.get('Principled BSDF')
for src,nm,dest,cs in [(cal,'asphalt02_calibrated_albedo.png','Base Color','sRGB'),(raw/'input_nor_gl.png','asphalt02_original_normal.png','Normal','Non-Color'),(raw/'input_rough.png','asphalt02_original_roughness.png','Roughness','Non-Color')]:
 tex=nd.new('ShaderNodeTexImage');tex.image=sidecar(src,nm,cs)
 if dest=='Normal':
  nm=nd.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.7;ln.new(tex.outputs['Color'],nm.inputs['Color']);ln.new(nm.outputs['Normal'],pr.inputs['Normal'])
 else:ln.new(tex.outputs['Color'],pr.inputs[dest])
DIRT=mat('Crushed wet sediment',(.16,.16,.12),.86,0,'mat_rubble_gravel_dirt_ground','rubble_gravel_dirt_ground',1.4)
DARK=mat('Rubber and deep seams',(.034,.043,.038),.92)
WET=mat('Standing rainwater',(.035,.048,.041),.055,.20)
GLASS=mat('Deep dead glazed windows',(.039,.052,.050),.46,.3)
GLYPH=mat('Faded warm ochre glyph paint',(.43,.33,.16),.91)
LAMP=mat('glow_a_Pale-yellow survivor lens',(.84,.72,.44),.34,0,emission=4)
V=[(-1,-1,-1),(-1,-1,1),(-1,1,-1),(-1,1,1),(1,-1,-1),(1,-1,1),(1,1,-1),(1,1,1)]
F=[(1,3,2,0),(6,7,5,4),(4,5,1,0),(3,7,6,2),(2,6,4,0),(5,7,3,1)]
def mesh(role,n,verts,faces,material,b=.0):
 d=bpy.data.meshes.new(n);d.from_pydata(verts,[],faces);d.update();o=bpy.data.objects.new(n,d);S.collection.objects.link(o);d.materials.append(material)
 uv=d.uv_layers.new(name='UVMap');rep=float(material.get('repeat_m',2.5))
 for f in d.polygons:
  ax=[i for i in range(3) if i!=max(range(3),key=lambda j:abs(f.normal[j]))]
  for li in f.loop_indices:
   p=d.vertices[d.loops[li].vertex_index].co;uv.data[li].uv=(p[ax[0]]/rep+.17,p[ax[1]]/rep+.31)
 if b:
  mo=o.modifiers.new('Worn edge','BEVEL');mo.width=b;mo.segments=2;mo.limit_method='ANGLE'
 if role!='review':groups.setdefault(n,[]).append(o)
 return o
def box(role,n,p,s,m,b=.014):
 return mesh(role,n,[(p[0]+a*s[0]/2,p[1]+c*s[1]/2,p[2]+d*s[2]/2) for a,c,d in V],F,m,min(b,min(s)*.16))
def beam(role,n,a,b,w,d,m):
 a,b=Vector(a),Vector(b);v=b-a;q=v.to_track_quat('Z','Y');p=(a+b)/2
 return mesh(role,n,[tuple(p+q@Vector((i*w/2,j*d/2,k*v.length/2))) for i,j,k in V],F,m,min(.004,w*.16,d*.16))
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
 for f in o.data.polygons:
  if len(f.vertices)==4:f.use_smooth=True
 return o
def cable(role,n,a,b,sag,r=.023):
 a,b=Vector(a),Vector(b);tube(role,n,[a.lerp(b,j/22)+Vector((0,0,-sag*math.sin(math.pi*j/22))) for j in range(23)],r,M,8)
def slab(role,n,x0,x1,y0,y1,z,th=.20,m=C):
 if x1>x0 and y1>y0:return box(role,n,((x0+x1)/2,(y0+y1)/2,z-th/2),(x1-x0,y1-y0,th),m)
def rail(role,n,a,b,z,h=1.06):
 a,b=Vector((*a,z)),Vector((*b,z));N=max(1,math.ceil((a-b).length/1.0))
 for j in range(N+1):
  p=a.lerp(b,j/N);beam(role,n+'Post',p,p+Vector((0,0,h)),.065,.065,M)
 for k in (.12,.51,1.0):beam(role,n+'Rails',a+Vector((0,0,k*h)),b+Vector((0,0,k*h)),.049,.053,M)
# Exact approved source copies. Donor image nodes repoint to uniquely prefixed, size/hash verified sidecars.
donors={
 'container':('prop_crane_hook_and_cargo_container','B_half_open_damaged_freight_container','45fc62f652add4005c5710bd811fb2ebe7a4895e8500de93bb08ef315786169d',([-1.315,-4.2365,.01],[1.315,3.145,2.635])),
 'winch':('prop_crane_hook_and_cargo_container','A_decommissioned_salvage_winch','e14ced198d55c40cbe81661edbd281bcd8fd9c05d09574d40e5c0aee94adbf27',([-2.97,-1.185,0],[2.97,1.185,5.7776])),
 'gate':('prop_fence_gate_and_barrier_set','A_open_service_mesh_gate','6a053a95291a12211d590a11b586fcabdb7f95488184fe85f0141a6fa2e77262',([-.0428,-.1598,-.002],[2.0458,.9637,2.5229])),
 'rubble':('prop_fallen_ceiling_tiles_and_rubble_pile','A_ceiling_debris_low_spill','f51b9527283f252f5e22072b2aed99e8f0c45434eece7943dc3e5ffe7902e5d7',([-1.117,-.7107,-.0488],[1.1735,.6968,.225])),
 'root':('prop_overgrown_vines_hanging_and_roots','B_root_intrusion_and_ivy_clumps','ddc62b4c8a6878557344db797d623bdcaa26ccf3d8eda59b820b3084837e06a6',([-1.1001,-1.268,-.0913],[.9164,1.1902,.3838])),
 'ivy':('prop_overgrown_vines_hanging_and_roots','A_ivy_curtain_for_concrete_ledge','2890e222853a83698cfa46070b768cdcd5cdaa74645ba052fbfb27627417d775',([-1.1592,-.5214,.1487],[1.2404,-.0086,3.0601])),
 'dumpster':('prop_dumpster_and_bins','A_half_open_sector_dumpster','5dd7470f76bdc406d41d1a445a59a01b8ea73aa09e41931f66e52769949969ac',([-.8575,-.5485,-.0067],[1.3365,.534,1.7977]))}
def load_donor(key):
 folder,stem,sha,bounds=donors[key];base=ROOT/folder;f=base/(stem+'.fbx');assert hashlib.sha256(f.read_bytes()).hexdigest()==sha
 pre=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=str(f));imported=[o for o in bpy.data.objects if o not in pre]
 out=[];remap={}
 for o in imported:
  if o.type!='MESH':continue
  d=o.data.copy();d.transform(o.matrix_world);d.calc_loop_triangles()
  for i,m in enumerate(d.materials):
   if not m:continue
   if m not in remap:
    n=m.copy();n.name='Donor_'+key+'_'+m.name;remap[m]=n
    for node in n.node_tree.nodes if n.use_nodes else []:
     if node.type=='TEX_IMAGE' and node.image:
      nm=Path(node.image.filepath).name;source=base/nm;assert source.is_file(),(key,nm)
      cs='sRGB' if ('albedo' in nm.lower() or 'diff' in nm.lower() or 'color' in nm.lower()) else 'Non-Color'
      node.image=sidecar(source,folder+'__'+nm,cs)
   d.materials[i]=remap[m]
  out.append((o.name,d))
 assert out
 mn=[min(v.co[i] for n,d in out for v in d.vertices) for i in range(3)];mx=[max(v.co[i] for n,d in out for v in d.vertices) for i in range(3)]
 assert max(abs(mn[i]-bounds[0][i]) for i in range(3))<.13 and max(abs(mx[i]-bounds[1][i]) for i in range(3))<.13,(key,mn,mx,bounds)
 for o in imported:
  if o.name in bpy.data.objects:bpy.data.objects.remove(o,do_unlink=True)
 props[key]=out
for k in donors:load_donor(k)
def spawn(key,p,rz=0,scale=1,role='yard',name=None):
 # Exact object-local donor transforms; static scene geometry only.
 tr=Matrix.Translation(Vector(p))@Matrix.Rotation(rz,4,'Z')@Matrix.Scale(scale,4)
 for n,d0 in props[key]:
  d=d0.copy();d.transform(tr);tag=(name or key)+'__'+n.split('.')[0];o=bpy.data.objects.new(tag,d);S.collection.objects.link(o)
  if role!='review':groups.setdefault(tag,[]).append(o)
 if role!='review':placed.append({'placement_name':name or key,'donor':key,'translation':list(p),'rotation_z_rad':rz,'scale':scale,'source_sha256':donors[key][2],'source_extent':donors[key][3]})

# 48m tile. Ground plane has Z=0; every intended clear grade route remains supported.
basins=[(-3.85,-19,1.17,.78),(3.82,-13.4,1.03,.55),(-4.72,-8.0,1.55,.71),(6.4,-2.4,1.87,.77),(-3.8,3.9,1.34,.65),(4.3,9.4,1.46,.59),(-8.9,16.8,1.96,1.17),(7.9,19.4,1.87,.80),(19.3,2.24,1.1,1.75)]
def grade_z(x,y):
 z=0
 for cx,cy,rx,ry in basins:
  q=((x-cx)/rx)**2+((y-cy)/ry)**2
  if q<1:z=min(z,-.095*(1-q))
 return z
# Actual terrain depression; no flat road surface lying underneath the water.
N=144;step=48/N
for j0 in range(0,N,12):
 j1=min(N,j0+12);verts=[(-24+i*step,-24+j*step,grade_z(-24+i*step,-24+j*step)) for j in range(j0,j1+1) for i in range(N+1)]
 faces=[]
 for j in range(j1-j0):
  for i in range(N):
   a=j*(N+1)+i;faces.append((a,a+1,a+N+2,a+N+1))
 mesh('yard','GradeBasinSegment',verts,faces,AS)
# Real grade containment skin under terrain, below max basin depth.
slab('yard','GradeFoundation',-24,24,-24,24,-.125,.19,C)
# Strip poured slab repairs and broken shoulders without coplanar overlays or raised trip hazards.
for x0,x1,y0,y1 in [(-23.5,-4.3,-22.8,-18.3),(4.3,23.5,-22.4,-18.5),(-23.5,-4.6,17.7,22.8),(4.6,23.5,17.7,22.8)]:
 slab('yard','RecoveredHardstanding',x0,x1,y0,y1,.025,.16,C)
for x in (-3.25,3.25):
 for j in range(39):
  y=-22.8+j*1.17
  if j%5!=3:box('yard','InterruptedDrainSlot',(x,y,.006),(.23,.25,.012),DARK,0)
  if j%7==0:box('yard','DrainGrateSeat',(x,y,.013),(.35,.43,.026),M)
# Deliberately non-uniform fractured grade chips at yard shoulders, not central dry path.
for j in range(70):
 x=R.choice([-1,1])*R.uniform(3.9,22.4);y=R.uniform(-22,22);a=.10+R.random()*.27;b=.10+R.random()*.32
 if abs(y-13)<2.5 and abs(x)<7:continue
 mesh('yard','EmbeddedAggregate',[(x-a,y-b,.012),(x+a,y-b*.5,.012),(x+a*.6,y+b,.015),(x-a*.83,y+b*.70,.013),(x,y,.027+R.random()*.034)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],DIRT)
def puddle(role,x,y,rx,ry,z=-.038):
 pts=[(x,y,z)]
 for j in range(35):
  a=j*math.tau/35;f=.72+.035*math.sin(5*a);pts.append((x+math.cos(a)*rx*f,y+math.sin(a)*ry*f,z))
 mesh(role,'PhysicalRainPuddle',pts,[(0,j+1,1+(j+1)%35) for j in range(35)],WET)
for x,y,a,b in basins:
 puddle('yard',x,y,a,b)
# Container stacking is intentionally localized around lane. Signed cargo front remains open and scenic.
# Every upper assembly is on same-transform base supports plus corner shoe contact. Door swing not playable.
for i,(x,y,rz,count) in enumerate([(-9.8,-15.0,math.pi/2+.11,1),(-8.7,-9.6,math.pi/2-.08,2),(-12.7,-3.45,math.pi/2+.21,1),(-8.8,7.7,math.pi/2+.10,2),(-10.7,14.7,math.pi/2-.16,1),(10.7,-16.0,-math.pi/2+.17,2),(8.6,-8.7,-math.pi/2-.12,1),(11.4,.3,-math.pi/2+.14,2),(8.7,7.9,-math.pi/2-.08,1),(18.6,15.0,math.pi+.13,1),(18.6,6.75,-.19,1)]):
 spawn('container',(x,y,-.01),rz,name=f'Container_{i}_base')
 q=Matrix.Rotation(rz,3,'Z')
 # Different worn salvage plates mechanically attached to container fronts; donor mesh unaltered.
 for j in range(3 if i%3==0 else 1):
  local=Vector((1.33,-1.30+j*.67,1.48+.16*(i%2)))
  p=Vector((x,y,0))+q@local;v=q@Vector((0,.51,0))
  beam('yard','ContainerSalvageSkin',p-v,p+v,.68,.075,CORR if i%2 else PAT)
  for k in range(2):
   a=p+q@Vector((.045,-.20+.44*k,-.22));b=a+Vector((0,0,.43))
   beam('yard','SalvagePlateRivetRail',a,b,.035,.035,M)
 if count==2:
  for sx in (-1,1):
   for sy in (-1,1):
    p=Vector((x,y,2.635))+q@Vector((sx*1.23,sy*2.98,0));box('yard','StackBearingShoe',tuple(p+Vector((0,0,.068))),(.32,.32,.136),M)
  spawn('container',(x,y,2.77),rz,name=f'Container_{i}_upper')
# Grounded condemned hoist on thick, visible concrete pads. No game route under its hanging hook.
for x,y,rz in [(-12.4,1.63,math.pi/2),(12.3,12.2,0)]:
 q=Matrix.Rotation(rz,3,'Z')
 for a in (-2.6,2.6):
  for b in (-.94,.94):
   p=Vector((x,y,0))+q@Vector((a,b,0));box('yard','HoistGroundFooting',tuple(p+Vector((0,0,.055))),(.76,.70,.11),C)
 spawn('winch',(x,y,.110),rz,name='DeadSalvagePortal')
# Perimeter reinforced retained wall and actual recurring steel/cement relief, with weathered staggered geometry.
for x,s in [(-23.15,-1),(23.15,1)]:
 for j in range(9):
  y=-20+j*4.75;h=3.7+.52*(j%3)
  box('yard','PerimeterCastPanel',(x,y,h/2),(.42,4.62,h),C)
  box('yard','CastRib',(x-s*.18,y-2.12,h/2),(.48,.34,h),RIB)
  box('yard','OxidePatchPanel',(x-s*.235,y+.72,1.46),(.06,1.26,1.65),CORR)
  box('yard','Coping',(x,y,h+.05),(.67,4.64,.18),M)
  if j%3==2:
   for k in range(4):beam('yard','WallCrackStub',(x-s*.24,y-1.2+k*.24,h-.36),(x-s*.29,y-1.12+k*.24,h+.34),.025,.024,M)
# Rear has a jagged raised bulkhead and two side-return masses instead of enclosing playable route.
for i,(a,b,h) in enumerate([(-23.3,-8.4,6.0),(-8.2,-3.0,4.5),(3.0,9.1,4.5),(9.3,23.3,6.8)]):
 box('yard','RearCastBulkhead',((a+b)/2,23.25,h/2),(b-a,.50,h),C)
 for x in (a+.21,b-.19):box('yard','RearBulkheadPillar',(x,22.97,h/2),(.45,.64,h),RIB)
 for k in range(int((b-a)/1.52)):box('yard','PanelPatch',(a+.76+k*1.52,22.94,1.7),(1.38,.065,2.44),CORR if k%4 else PAT)
# Side pedestrian gate and main entry lane split with separate anchored posts.
spawn('gate',(-8.1,-22.35,.002),0,name='PedestrianSideGate')
for x0,x1 in [(-23,-8.22),(-5.96,-3.5),(3.5,23)]:
 y=-22.67
 for j in range(max(1,math.ceil((x1-x0)/2.2))+1):
  x=x0+(x1-x0)*j/max(1,math.ceil((x1-x0)/2.2));box('yard','GatePostBase',(x,y,.11),(.47,.48,.22),C);box('yard','GatePost',(x,y,1.3),(.108,.108,2.60),M)
 for z in (.40,1.95):beam('yard','GateRail',(x0,y,z),(x1,y,z),.061,.065,M)
 N=max(1,math.floor((x1-x0)/.3))
 for j in range(N+1):
  x=x0+(x1-x0)*j/N;beam('yard','ServiceFencePicket',(x,y,.26),(x,y,2.38),.039,.041,M)
# Lean repair station under cantilever corrugated canopy, genuinely braced, no fabricated enclosed interior.
for x in (-19.7,-14.9):
 for y in (16.0,20.4):
  box('yard','RepairStandFoot',(x,y,.1),(.56,.55,.20),C);box('yard','RepairStandPier',(x,y,1.65),(.17,.16,3.25),M)
  beam('yard','RepairKnee',(x,y,2.52),(x+(0.62 if x< -17 else -.62),y,3.14),.083,.079,M)
for y in (16.0,20.4):beam('yard','RepairLongSupport',(-20,y,3.21),(-14.60,y,3.44),.16,.16,M)
for j in range(18):
 y=15.72+j*.285;beam('yard','ShedCorrugatedRoof',(-20.1,y,3.34),(-14.50,y,3.66),.29,.085,CORR if j%5 else PAT)
for j in range(8):
 x=-19.65+j*.64;box('yard','ShedPartialBacking',(x,20.39,1.14),(.59,.12,2.27),CORR)
for x in (-19.10,-16.31):
 box('yard','RepairBenchWorktop',(x,18.98,.96),(1.96,.73,.10),M)
 for X in (x-.81,x+.81):
  for y in (18.73,19.23):box('yard','RepairBenchFoot',(X,y,.47),(.10,.10,.90),M)
 for j in range(3):tube('yard','BenchScrapPipe',[(x-.62+j*.25,18.73,1.05),(x-.56+j*.25,19.16,1.11)],.056,M,10)
 # Fixed bench vise, jaws and grouped stock in off-route workshop.
 bx=x+.61
 box('yard','BenchViseBase',(bx,18.98,1.045),(.31,.27,.08),CORR)
 box('yard','BenchViseFixedJaw',(bx-.09,18.98,1.18),(.13,.27,.19),M)
 box('yard','BenchViseMovingJaw',(bx+.12,18.98,1.18),(.13,.25,.19),M)
 tube('yard','BenchViseHandle',[(bx+.18,18.85,1.12),(bx+.26,19.16,1.12)],.024,M,8)
 for j in range(3):box('yard','UnderBenchSalvageBin',(x-.65+j*.61,19.06,.20),(.46,.45,.40),PAT if j%2 else CORR)
 for j in range(4):beam('yard','ToolRackBar',(x-.57+j*.29,20.24,1.68),(x-.57+j*.29,20.24,2.08),.045,.045,M)

# Three visibly mounted warm fixtures, dark signs as distinct glyph geometry.
def lamp(n,p,target,host):
 x,y,z=p;box('yard','Housing_'+n,(x,y,z+.085),(.58,.25,.16),M)
 for k in (-.19,.19):beam('yard','LampAnchor',(x+k,y,z+.13),(x+k,y,host),.040,.040,M)
 box('yard',n,p,(.49,.16,.025),LAMP);lights.append({'mesh':n,'xyz':list(p),'target':list(target),'color_rgb':[.84,.72,.44]})
lamp('Lantern_RepairShed',(-17.2,17.8,3.27),(-17.2,18.65,.98),3.51)
# Main entry portal frame across the clear walk lane; physical structural lintels with glyph facade.
for x in (-3.7,3.7):
 box('yard','PortalFoundation',(x,-21.1,.12),(.63,.64,.24),C);box('yard','PortalPost',(x,-21.1,2.4),(.27,.30,4.8),M)
 beam('yard','PortalTie',(x,-21.1,3.75),(x+(.92 if x<0 else -.92),-21.1,4.62),.12,.12,M)
box('yard','PortalHead',(0,-21.1,4.72),(7.65,.45,.36),M)
box('yard','Sign_MergedSectorPlate',(-.4,-21.42,4.40),(4.49,.16,.59),PAT)
for i in range(6):
 x=-2.30+i*.76;y=-21.515;z=4.39
 for a,b in [((x-.18,y,z+.13),(x+.18,y,z+.13)),((x+.18,y,z+.13),(x-.13,y,z-.14)),((x-.13,y,z-.14),(x+.14,y,z-.14)) if i%2 else ((x-.18,y,z+.13),(x-.18,y,z-.14))]:beam('yard','Sign_SectorGlyph',a,b,.025,.028,GLYPH)
lamp('Lantern_MainGate',(0,-21.13,4.45),(0,-19.3,.30),4.60)
# Actual grounded service pole with supported cable catenaries to other pole.
for j,(x,y,h) in enumerate([(-3.9,-12.5,7.4),(3.9,-12.5,7.0),(-3.9,12.5,7.9),(3.9,12.5,7.2)]):
 box('yard','UtilityPoleFoot',(x,y,.15),(.68,.68,.30),C);tube('yard','UtilityPole',[(x,y,.30),(x,y,h)],.11,M,16)
 for a in (-.29,.29):beam('yard','UtilityCrossarm',(x+a,y,h-.19),(x+a,y+.48,h-.19),.10,.10,M)
 for z in (1.4,1.76):box('yard','PoleJunctionPanel',(x+.14,y,z),(.20,.38,.29),PAT)
 if j==3:
  beam('yard','ServiceLampOutrigger',(x,y,4.2),(x-.69,y,4.2),.11,.11,M);lamp('Lantern_BackStaging',(x-.69,y,4.02),(x-.69,y-1.2,.6),4.20)
for y,h1,h2 in [(-12.5,7.4,7.0),(12.5,7.9,7.2)]:
 for j in range(3):cable('yard','SupportedSpanCable',(-3.9,y+.12+j*.12,h1-.19),(3.9,y+.12+j*.12,h2-.19),.65+j*.12,.019)
for x,h1,h2 in [(-3.9,7.4,7.9),(3.9,7.0,7.2)]:
 for j in range(2):cable('yard','LongitudinalServiceCable',(x,-12.5+.12+j*.12,h1-.18),(x,12.5+.12+j*.12,h2-.18),1.32+j*.19,.022)
# Ground-contact authentic donor clutter and rooted cover; intentionally outside walking strip x +/-1.4.
for i,(x,y,a) in enumerate([(-5.7,-17.5,.18),(5.9,-19.4,-.4),(-16.9,-6.2,1.0),(14.1,-2.5,1.8),(-4.9,16.8,.8),(19.1,18.4,-1.2),(-20.8,7.2,.2)]):spawn('rubble',(x,y,.025),a,name=f'Rubble_{i}')
for i,(x,y) in enumerate([(-18,-11.2),(17.5,-14.5),(-21.2,-.8),(21.5,-5.6),(-9.9,21),(17.9,21.1),(-22.1,14.2)]):spawn('root',(x,y,.0),R.uniform(-2,2),name=f'Root_{i}')
for i,(x,y,z,ang) in enumerate([(-22.93,-8.2,.64,math.pi/2),(22.94,4.6,.65,-math.pi/2),(-22.93,12.6,1.09,math.pi/2),(-8.9,-7.82,2.63,math.pi),(9.70,2.44,2.63,math.pi)]):spawn('ivy',(x,y,z),ang,name=f'AnchoredIvy_{i}')
for i,(x,y,a) in enumerate([(-6.5,-19.0,0),(17.5,-18.3,-1.1),(-16.2,15.10,.37)]):spawn('dumpster',(x,y,.0067),a,name=f'Dumpster_{i}')
# Extra real root/debris clusters pooled at the edge of the service lane, never within x +/-1.4.
for i,(x,y) in enumerate([(-5.4,-15.7),(5.4,-11.7),(-5.5,-3.0),(5.5,2.7),(-5.8,7.4),(6.2,16.3),(-10.2,19.7),(14.8,-20.4),(-20.2,-16.7)]):
 spawn('rubble',(x,y,.049),R.uniform(-2,2),name=f'R2EdgeDebris_{i}')
 spawn('root',(x+.33,y+.21,.0913),R.uniform(-2,2),name=f'R2RootPatch_{i}')
# Clusters of structural scrap, rusted panel sheets and grounded metal angle off the traversal path.
for i,(x,y) in enumerate([(-6.4,-15.0),(6.5,-5.9),(-6.2,4.5),(7.1,17.0)]):
 for j in range(4):beam('yard','BentSalvageAngle',(x+j*.14,y-.50,.038),(x+j*.16+.38,y+.59,.13),.075,.065,M)
 for j in range(2):box('yard','StackedPanelOffcut',(x-.25+j*.32,y,.075+j*.065),(.43,.85,.12),PAT if j else CORR)
# Explicit clear grade route, no hoist or cargo interior claimed playable.
paths={'main_gate_to_exit':[[0,-23,0],[0,-19,0],[0,-10,0],[0,0,0],[0,11,0],[0,18,0],[0,23.4,0]],'staging_cross':[[0,13,0],[-3.1,13,0],[-3.1,16.8,0],[0,16.8,0],[3.1,16.8,0],[3.1,13,0],[0,13,0]]}
# Outdoor manifest describes nominal grade routes only; actual runtime/clearance testing independent.


# Gated exact export. Split imported parts above 17k triangle limit without replacing original UV loops.
def split_mesh(d,limit=15000):
 d.calc_loop_triangles();ts=list(d.loop_triangles)
 if len(ts)<17000:return [d]
 out=[]
 for i in range(0,len(ts),limit):
  verts=[];faces=[];lut={};records=[];smooth=[];mats=[]
  for t in ts[i:i+limit]:
   f=[]
   for vi in t.vertices:
    if vi not in lut:lut[vi]=len(verts);verts.append(tuple(d.vertices[vi].co))
    f.append(lut[vi])
   faces.append(tuple(f));records.append(t.loops);smooth.append(d.polygons[t.polygon_index].use_smooth);mats.append(d.polygons[t.polygon_index].material_index)
  n=bpy.data.meshes.new(d.name+'_split');n.from_pydata(verts,[],faces);n.update()
  for m in d.materials:n.materials.append(m)
  for j,f in enumerate(n.polygons):f.material_index=mats[j];f.use_smooth=smooth[j]
  for uv0 in d.uv_layers:
   u=n.uv_layers.new(name=uv0.name)
   for j,f in enumerate(n.polygons):
    for ni,oi in zip(f.loop_indices,records[j]):u.data[ni].uv=uv0.data[oi].uv
  out.append(n)
 return out
def export_full():
 dg=bpy.context.evaluated_depsgraph_get();ready=[];counts={}
 for n,obs in groups.items():
  chunk=[];tris=0;k=0
  def flush():
   nonlocal chunk,tris,k
   if not chunk:return
   bpy.ops.object.select_all(action='DESELECT')
   for o in chunk:o.select_set(True)
   bpy.context.view_layer.objects.active=chunk[0]
   if len(chunk)>1:bpy.ops.object.join()
   o=chunk[0];o.name=n+f'_Chunk{k:02d}' if len(obs)>1 or k else n;o.data.calc_loop_triangles();assert 0<len(o.data.loop_triangles)<17000
   counts[o.name]=len(o.data.loop_triangles);ready.append(o);chunk=[];tris=0;k+=1
  for old in obs:
   d=bpy.data.meshes.new_from_object(old.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);d.transform(old.matrix_world)
   for piece in split_mesh(d):
    piece.calc_loop_triangles();nt=len(piece.loop_triangles);assert nt<17000
    if tris+nt>=17000 or len(chunk)>75:flush()
    o=bpy.data.objects.new('Tmp',piece);S.collection.objects.link(o);chunk.append(o);tris+=nt
  flush()
  for old in obs:
   if old.name in bpy.data.objects:bpy.data.objects.remove(old,do_unlink=True)
 assert ready
 bpy.ops.object.select_all(action='DESELECT')
 for o in ready:o.select_set(True)
 out=P/'silt_exchange_storage_yard.fbx';assert not out.exists()
 bpy.ops.export_scene.fbx(filepath=str(out),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',path_mode='RELATIVE',embed_textures=False,object_types={'MESH'},add_leaf_bones=False)
 meta={'title':'Silt Exchange Storage Yard','kind':'outdoor','meters_per_unit':1,'axis_up':'Z','plot_m':[48,48],'floor_datum_m':0,'walking_paths':paths,'nominal_route_width_m':2.6,'scenic_only':['suspended static hoist assemblies','stacked upper containers','container service interiors','perimeter wall coping','repair canopy roof'],'lights':lights,'donor_placements':placed,'triangle_chunks':counts,'local_2k_sidecars':list(maps.values()),'validation_status':'requires fresh exact FBX reimport/route acceptance; no studio or equipment function'}
 bindings={}
 mats={ss.material for o in ready for ss in o.material_slots if ss.material}
 for m in mats:
  rows=[]
  for node in m.node_tree.nodes if m.use_nodes else []:
   if node.type=='TEX_IMAGE' and node.image and any(q.is_linked for q in node.outputs):
    f=Path(node.image.filepath).name
    assert f in maps,(m.name,f)
    rows.append({'file':f,'targets':[l.to_socket.name for l in m.node_tree.links if l.from_node==node]})
  if rows:bindings[m.name]=rows
 meta['native_bindings']=bindings
 out=P/'manifest.json';assert not out.exists();out.write_text(json.dumps(meta,indent=2))
 for name,r in maps.items():
  for im in bpy.data.images:
   if Path(im.filepath).name==name:im.filepath='//'+name
 out=P/'silt_exchange_storage_yard.blend';assert not out.exists();bpy.ops.wm.save_as_mainfile(filepath=str(out),relative_remap=False)
if FULL:export_full()
# Real review-only city canyon. Layered wall apertures, bands, recessed shadow, AC conduit and roof masses.
def wallseg(x0,x1,y,z0,z1,m,t=.35):
 if x1-x0>.025 and z1-z0>.025:box('review','ContextCastWall',((x0+x1)/2,y,(z0+z1)/2),(x1-x0,t,z1-z0),m)
def context(a,b,y,levels,seed):
 w=b-a
 for k in range(levels):
  z=k*3.60;cnt=max(2,int(w/2.4));cur=a
  for j in range(cnt):
   xc=a+(j+.5)*w/cnt+.13*math.sin(k+j+seed);ww=(w/cnt)*(.60+.08*((j+k)%2));u=xc-ww/2;v=xc+ww/2;lo=z+.79;hi=z+2.59
   wallseg(cur,u,y,z,z+3.6,C);wallseg(u,v,y,z,lo,RIB if (k+seed)%3==0 else C);wallseg(u,v,y,hi,z+3.6,C);cur=v
   box('review','ContextRecessPane',(xc,y+.24,(lo+hi)/2),(ww-.08,.14,hi-lo-.12),GLASS)
   for x in (u,v):box('review','ContextReturnJamb',(x,y-.08,(lo+hi)/2),(.14,.48,hi-lo),M)
   box('review','ContextBearingSill',(xc,y-.25,lo-.08),(ww+.16,.61,.16),RIB)
   if (j+k+seed)%3==0:
    for jj in range(7):box('review','ContextShutterLath',(xc,y-.18,lo+.12+jj*.22),(ww-.09,.14,.15),CORR)
   if (j+seed)%4==0:box('review','ContextDeadAC',(xc+.42,y-.47,lo+.24),(.65,.53,.51),PAT)
  wallseg(cur,b,y,z,z+3.6,C)
  box('review','ContextTransferBand',((a+b)/2,y-.17,z+3.42),(w,.42,.25),RIB)
  if k%2==1:
   u=a+.34;v=b-.31;edge=y-1.07;slab('review','ContextGallery',u,v,edge,y+.09,z,.18,M);rail('review','ContextGalleryRail',(u,edge),(v,edge),z)
   for x in (u+.24,v-.23):beam('review','ContextKnee',(x,y-.10,z-.83),(x,edge+.11,z-.13),.11,.11,M)
 for x in (a+.16,b-.16):
  box('review','ContextReturn',(x,y+2.7,levels*1.8),(.31,5.40,levels*3.6),C)
  tube('review','ContextVerticalConduit',[(x,y-.30,.15),(x,y-.30,levels*3.6-.11)],.045,M,8)
 slab('review','ContextRoof',a,b,y,y+5.4,levels*3.6,.28)
 x=(a+b)/2;box('review','ContextRoofPlantFoot',(x,y+1.7,levels*3.6+.15),(3.42,2.46,.30),M)
 box('review','ContextRoofPlant',(x,y+1.7,levels*3.6+1.16),(3.05,2.16,1.81),CORR)
 for j in range(5):box('review','ContextLouvre',(x,y+.58,levels*3.6+.49+j*.24),(2.58,.17,.10),M)
# Preview grade extends beyond plot, far buildings in transformed side facades face actual yard.
slab('review','BeyondPlotStreet',-44,44,-42,-24,0,.22,AS)
slab('review','FarDistrictGrade',-42,42,24,42,0,.22,AS)
for i,(a,b,h) in enumerate([(-38,-24,7),(-23.8,-8,6),(-7.8,7.8,8),(8,23.8,7),(24,39,6)]):context(a,b,29.1,h,i)
for x,levels in [(-28.0,5),(28.0,6)]:
 for i,(a,b) in enumerate([(-22,-8),(-7.8,7.8),(8,23.7)]):
  pre=set(S.objects);context(a,b,0,levels+(i%2),i+2)
  # local frontage y=0 faces -Y. left facing +X: +90 deg; right facing -X: -90 deg.
  q=Matrix.Translation((x,0,0))@Matrix.Rotation(math.pi/2 if x<0 else -math.pi/2,4,'Z')
  for o in [o for o in S.objects if o not in pre]:o.matrix_world=q
# Distant structural layers and cross-canyon services with clips, not hanging unsupported object art.
for x,y,z in [(-18,27,16),(4,27,20),(20,27,18)]:
 cable('review','FarFacadeServiceCable',(x-5,y-.2,z),(x+4.5,y-.2,z+.52),1.1,.035)
 for u in (x-5,x+4.5):box('review','FarCableSocket',(u,y,z+.21),(.23,.33,.34),M)
def area(p,t,E,size,c,n):
 d=bpy.data.lights.new(n,'AREA');d.energy=E;d.color=c;d.shape='DISK';d.size=size;o=bpy.data.objects.new(n,d);S.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
area((-7,-6,40),(0,-3,0),18000,17,(.79,.90,.96),'Overcast sky aperture')
area((9,22,37),(4,7,1),9000,12,(.87,.93,.90),'Distant overcast aperture')
for r in lights:
 x,y,z=r['xyz'];area((x,y,z-.04),r['target'],290,.52,(1,.87,.60),'Practical_'+r['mesh'])
S.world.use_nodes=True;bg=S.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.18,.24,.24,1);bg.inputs[1].default_value=.24
fog=bpy.data.materials.new('Review-only humidity');fog.use_nodes=True;n=fog.node_tree.nodes;l=fog.node_tree.links
for x in list(n):n.remove(x)
out=n.new('ShaderNodeOutputMaterial');v=n.new('ShaderNodeVolumeScatter');v.inputs['Density'].default_value=.0035;v.inputs['Color'].default_value=(.68,.76,.72,1);v.inputs['Anisotropy'].default_value=.15;l.new(v.outputs[0],out.inputs['Volume'])
box('review','AirDepthVolume',(0,0,14),(100,100,42),fog,0)
cam=bpy.data.objects.new('ReviewCamera',bpy.data.cameras.new('ReviewCamera'));S.collection.objects.link(cam);S.camera=cam;cam.data.clip_end=200
S.render.engine='BLENDER_EEVEE';S.eevee.taa_render_samples=48 if FULL else 16;S.render.threads_mode='FIXED';S.render.threads=2
S.render.resolution_x=1920 if FULL else 640;S.render.resolution_y=1080 if FULL else 360;S.render.resolution_percentage=100
# Exact review native contains the exported chunks plus explicitly review-only geometry and lights.
S.render.resolution_x=1920;S.render.resolution_y=1080;S.eevee.taa_render_samples=24
out=P/'silt_exchange_review_only.blend';assert not out.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(out),relative_remap=False)
print('EXACT_OUTDOOR_STAGE_READY',out,flush=True)
