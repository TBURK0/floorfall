"""Ashgate Scrap Cut: 48x24m static ruined outdoor service lot, source-only."""
import bpy, math, random, json, sys, hashlib, shutil
from pathlib import Path
from mathutils import Vector,Matrix
from collections import defaultdict
from functools import lru_cache
D=Path(__file__).resolve().parent; R=D.parents[1]
A=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
FINAL="--final" in A; EXPORT="--export" in A
rng=random.Random(24731)
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
S.unit_settings.system="METRIC";S.unit_settings.scale_length=1
S.render.engine="BLENDER_EEVEE";S.render.threads_mode="FIXED";S.render.threads=2
if not FINAL:S.eevee.taa_render_samples=16
S.cycles.samples=16 if FINAL else 6;S.cycles.use_denoising=True
S.cycles.max_bounces=5;S.cycles.diffuse_bounces=3;S.cycles.glossy_bounces=3
S.render.resolution_x=1920 if FINAL else 640;S.render.resolution_y=1080 if FINAL else 360
S.render.resolution_percentage=100;S.view_settings.view_transform="AgX";S.view_settings.exposure=.5
groups=defaultdict(list);roles={"site":[],"context":[]};images={};sources={};lights=[];markers=[]
@lru_cache(None)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def mat(name,rgb,rough=.7,metal=0,donor=None,scale=2.,em=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*rgb,1);m["repeat_m"]=scale
 n=m.node_tree.nodes;q=n.get("Principled BSDF");lk=m.node_tree.links
 q.inputs["Base Color"].default_value=(*rgb,1);q.inputs["Roughness"].default_value=rough;q.inputs["Metallic"].default_value=metal
 if em:q.inputs["Emission Color"].default_value=(*rgb,1);q.inputs["Emission Strength"].default_value=em
 if donor:
  folder,base=donor
  for suf,target in (("albedo","Base Color"),("normal_gl","Normal"),("roughness","Roughness")):
   p=R/folder/(base+"_"+suf+".png");assert p.is_file() and p.stat().st_size
   im=bpy.data.images.load(str(p),check_existing=True);assert tuple(im.size)==(2048,2048)
   im.colorspace_settings.name="sRGB" if suf=="albedo" else "Non-Color";images[im.name]=p
   a=n.new("ShaderNodeTexImage");a.image=im
   if suf=="normal_gl":
    b=n.new("ShaderNodeNormalMap");b.inputs["Strength"].default_value=.62;lk.new(a.outputs[0],b.inputs["Color"]);lk.new(b.outputs["Normal"],q.inputs[target])
   else:lk.new(a.outputs[0],q.inputs[target])
 return m
con=mat("Damp precast",(.22,.23,.2),donor=("mat_mossy_concrete_wall","mossy_concrete"),scale=3.)
steel=mat("Corroded steel",(.24,.16,.11),metal=.62,donor=("mat_corroded_steel_plate","corroded_steel_plate"))
panel=mat("Composite cladding",(.17,.19,.17),metal=.38,donor=("mat_futuristic_composite_wall_panels","futuristic_composite"),scale=2.4)
rib=mat("Cement ribs",(.3,.3,.29),donor=("mat_ribbed_precast_cement_cladding","ribbed_precast"))
paint=mat("Old olive steel",(.20,.25,.19),metal=.48,donor=("mat_painted_metal_panel_worn","worn_painted"),scale=1.)
road=mat("Wet asphalt",(.1,.12,.11),donor=("mat_wet_cracked_asphalt","wet_cracked_asphalt"),scale=3.)
dark=mat("Tarred seams",(.026,.03,.025));glass=mat("Dead dark glazing",(.07,.095,.093),.33,.20)
wet=mat("Shallow puddles",(.008,.012,.009),.23,0.0);wet.node_tree.nodes.get("Principled BSDF").inputs["Specular IOR Level"].default_value=.16;olive=mat("Root stem",(.092,.14,.074));leaf=mat("Rooted leaves",(.13,.20,.082))
glyph=mat("Bone-yellow old stencil",(.58,.51,.35));amber=mat("Pale fixture glow",(.98,.84,.55),.35,0,em=2.9)
def add(r,n,m,v,f):groups[(r,n,m.name)].append((v,f))
def box(r,n,m,p,size,ch=0):
 x,y,z=p;a,b,c=[s/2 for s in size];q=min(ch,a*.22,b*.22,c*.22)
 if not q:
  v=[(x+i*a,y+j*b,z+k*c) for i,j,k in ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1))]
  f=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 else:
  v=[];f=[];idx={};half=(a,b,c);center=Vector(p)
  for signs in ((i,j,k) for i in (-1,1) for j in (-1,1) for k in (-1,1)):
   for ax in range(3):
    idx[(signs,ax)]=len(v);v.append(tuple(p[t]+signs[t]*(half[t] if t==ax else half[t]-q) for t in range(3)))
  def face(ids):
   cen=sum((Vector(v[h]) for h in ids),Vector((0,0,0)))/len(ids)
   if (Vector(v[ids[1]])-Vector(v[ids[0]])).cross(Vector(v[ids[2]])-Vector(v[ids[0]])).dot(cen-center)<0:ids.reverse()
   f.append(tuple(ids))
  for ax in range(3):
   u,w=[i for i in range(3) if i!=ax]
   for s in (-1,1):
    ids=[]
    for j,k in ((-1,-1),(1,-1),(1,1),(-1,1)):
     t=[0,0,0];t[ax]=s;t[u]=j;t[w]=k;ids.append(idx[(tuple(t),ax)])
    face(ids)
  for free in range(3):
   u,w=[i for i in range(3) if i!=free]
   for i in (-1,1):
    for j in (-1,1):
     ids=[]
     for s,ax in ((-1,u),(1,u),(1,w),(-1,w)):
      t=[0,0,0];t[free]=s;t[u]=i;t[w]=j;ids.append(idx[(tuple(t),ax)])
     face(ids)
  for signs in ((i,j,k) for i in (-1,1) for j in (-1,1) for k in (-1,1)):face([idx[(signs,ax)] for ax in range(3)])
 add(r,n,m,v,f)
def rod(r,n,m,a,b,rad,N=12):
 a,b=Vector(a),Vector(b);d=b-a
 if d.length<1e-7:return
 d.normalize();u=d.cross(Vector((0,0,1)))
 if u.length<.001:u=d.cross(Vector((0,1,0)))
 u.normalize();w=d.cross(u)
 v=[tuple(p+rad*(u*math.cos(k*math.tau/N)+w*math.sin(k*math.tau/N))) for p in (a,b) for k in range(N)]
 f=[tuple(range(N-1,-1,-1)),tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
 add(r,n,m,v,f)
def rail(r,n,a,b,z):
 for zz in (.15,.96):rod(r,n,steel,(*a,z+zz),(*b,z+zz),.026)
 N=max(1,round(math.dist(a,b)/.85))
 for i in range(N+1):
  x=a[0]+(b[0]-a[0])*i/N;y=a[1]+(b[1]-a[1])*i/N
  rod(r,n,steel,(x,y,z),(x,y,z+.99),.026)
# Ashgate Scrap Cut: actual 2x1 outdoor service lot, 48m x24m. The route is a narrow crooked slot, not an empty plaza.
import numpy as np
rng=random.Random(21764);soil=mat("Compacted dirty aggregate",(.11,.095,.075),donor=("mat_rubble_gravel_dirt_ground","rubble_gravel_dirt_ground"),scale=2.8)
rawdir=R/"mat_wet_cracked_asphalt"
# Direct actual raw Asphalt02 PBR and a restrained dark diffuse derivative. Source original verified by adjacent SOURCE.md.
raw=rawdir/"input_diff.png";assert raw.is_file()
orig=bpy.data.images.load(str(raw),check_existing=True);assert tuple(orig.size)==(2048,2048);orig.colorspace_settings.name="sRGB"
buf=np.empty(len(orig.pixels),dtype=np.float32);orig.pixels.foreach_get(buf)
rgba=buf.reshape((-1,4));rgb=rgba[:,:3];lum=rgb[:,0]*.2126+rgb[:,1]*.7152+rgb[:,2]*.0722
# Real measured grain unchanged in spatial pattern; desaturate gently and darken photo-derived color, not synthetic checker.
rgb[:]=(.85*rgb+.15*lum[:,None])*.64
raw_dark_img=bpy.data.images.new("ashgate_asphalt02_dark_albedo.png",width=2048,height=2048,alpha=False)
raw_dark_img.colorspace_settings.name="sRGB";raw_dark_img.pixels.foreach_set(buf);raw_dark_img.update();bpy.data.images.remove(orig)
darkroad=mat("Ashgate dark Asphalt02",(.10,.10,.09),rough=.67);darkroad["repeat_m"]=3.
n=darkroad.node_tree.nodes.new("ShaderNodeTexImage");n.image=raw_dark_img;q=darkroad.node_tree.nodes.get("Principled BSDF");lk=darkroad.node_tree.links;lk.new(n.outputs["Color"],q.inputs["Base Color"])
for file,target in [("input_nor_gl.png","Normal"),("input_rough.png","Roughness")]:
 p=rawdir/file;im=bpy.data.images.load(str(p),check_existing=True);im.colorspace_settings.name="Non-Color";assert tuple(im.size)==(2048,2048);images[im.name]=p
 a=darkroad.node_tree.nodes.new("ShaderNodeTexImage");a.image=im
 if target=="Normal":
  b=darkroad.node_tree.nodes.new("ShaderNodeNormalMap");b.inputs["Strength"].default_value=.66;lk.new(a.outputs[0],b.inputs["Color"]);lk.new(b.outputs["Normal"],q.inputs[target])
 else:lk.new(a.outputs[0],q.inputs[target])
sources["raw_asphalt02_diff_input_sha256"]=sha(raw)
water=mat("Contained stagnant runoff",(.011,.016,.013),.12,0.0);water.node_tree.nodes.get("Principled BSDF").inputs["Specular IOR Level"].default_value=.22
# True contiguous ground, no hole. Route from west to east bends gradually along negative y.
box("site","Lot_continuous_grade",darkroad,(0,0,-.18),(48,24,.36))
# A worn raised edge apron each side, with intentional breaks and no blocking the designated route.
for x,y,w,d in [(-15.0,6.0,15.6,10.8),(8.8,6.0,23.6,11.2),(-13.9,-9.0,18.8,5.65),(10.5,-9.05,20.7,5.50)]:
 box("site","Contaminated_edge_apron",con,(x,y,.018),(w,d,.036),.004)
# Irregular fractured geometry from stone aggregate, not random boxes. All bases seated on actual grade.
def rubble(x,y,r,h,m,label):
 N=7;v=[]
 for j in range(N):
  a=j*math.tau/N;rr=r*(.67+.30*rng.random());v.append((x+rr*math.cos(a),y+rr*.69*math.sin(a),.0))
 for b in list(v):v.append((x+(b[0]-x)*(.68+.22*rng.random()),y+(b[1]-y)*(.61+.25*rng.random()),h*(.60+.36*rng.random())))
 v.append((x,y,h))
 f=[tuple(range(N-1,-1,-1))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]+[(2*N,N+i,N+(i+1)%N) for i in range(N)]
 add("site",label,m,v,f)
for cx,cy,rx,ry,N in [(-18,-7.5,3,1.7,43),(-7.7,-8.5,2.4,2.0,48),(2.5,-8.5,2.5,1.7,40),(13.0,-8.2,2.6,2.0,42),(-20.5,2.3,1.8,1.3,28),(0.8,8.9,2.2,1.3,37),(20.4,4.9,1.65,3.0,40)]:
 for j in range(N):
  a=j*2.39996;rr=(j/N)**.5;x=cx+rx*rr*math.cos(a);y=cy+ry*rr*math.sin(a);h=.04+rng.random()*.24
  rubble(x,y,.10+rng.random()*.42,h,con if j%4 else soil,"True_angular_concrete_spalls")
# Pitched broken concrete panels actually resting on grade blocks and north/south remaining wall members.
def tilted_panel(n,a,b,width,thick,m):
 A=Vector(a);B=Vector(b);axis=(B-A).normalized();u=Vector((-axis.y,axis.x,0))
 if u.length<.001:u=Vector((1,0,0))
 u.normalize();normal=axis.cross(u).normalized()
 # Jagged actual thickness and missing terminal chunks; not a smooth rectangular plane.
 outline=[(0,-.46),(.10,-.50),(.24,-.42),(.43,-.49),(.61,-.43),(.73,-.50),(.90,-.42),(1,-.32),(.88,-.18),(1,-.08),(.91,.08),(1,.24),(.87,.40),(.76,.37),(.64,.50),(.43,.43),(.28,.50),(.13,.40),(0,.46),(.05,.18),(0,-.12)]
 N=len(outline);v=[]
 for s in (-1,1):
  for t,ww in outline:v.append(tuple(A+(B-A)*t+u*(ww*width)+normal*s*thick/2))
  v.append(tuple((A+B)*.50+normal*s*thick/2))
 M=N+1;f=[]
 for j in range(N):
  k=(j+1)%N;f.append((N,k,j));f.append((M+N,M+j,M+k));f.append((j,k,M+k,M+j))
 cen=(A+B)*.5;fs=[]
 for p in f:
  q=list(p);c=sum((Vector(v[k]) for k in q),Vector((0,0,0)))/len(q)
  if (Vector(v[q[1]])-Vector(v[q[0]])).cross(Vector(v[q[2]])-Vector(v[q[0]])).dot(c-cen)<0:q.reverse()
  fs.append(tuple(q))
 add("site",n,m,v,fs)
 for i in range(6):
  ww=(i-2.5)*width*.15
  p=A+(B-A)*.82+u*ww+normal*.035;q=B+u*ww+Vector((0,-.30,.28+.06*(i%2)))
  rod("site","Embedded_panel_rebar",steel,p,q,.022,10)
 for i in range(12):
  t=.66+.23*rng.random();ww=(rng.random()-.5)*width*.72
  O=A+(B-A)*t+u*ww+normal*(thick/2+.018)
  rad=.045+.065*rng.random();p=[O+u*rad,O-u*rad,O+axis*rad,O-axis*rad,O+normal*.065,O-normal*.03]
  add("site","Exposed_surface_aggregate",soil,[tuple(k) for k in p],[(0,2,4),(2,1,4),(1,3,4),(3,0,4),(0,5,2),(2,5,1),(1,5,3),(3,5,0)])
 return u,normal
def lean(x,y,z,yrise,width):
 # lower edge physically seated on concrete shoe; upper edge bears actual surviving support wall.
 a=(x,y,.17);b=(x,yrise,z);u,n=tilted_panel("Collapsed_precast_panel",a,b,width,.23,con)
 box("site","Panel_ground_bearing_shoe",con,(x,y,.10),(width+.12,.54,.20),.02)
# South perimeter remains damaged stepped segments, some lower openings/scalloped edges and actual support rails.
for a,b,h in [(-23,-17.7,3.8),(-17.7,-12.1,3.2),(-11.7,-5.6,2.7),(-5.1,-.7,4.25),(-.7,4.1,3.65),(4.5,10.5,2.8),(10.5,16.4,3.4),(16.8,23,4.2)]:
 box("site","Broken_south_party_wall",rib if h>3.2 else con,((a+b)/2,-11.0,h*.5),(b-a,.62,h),.03)
 box("site","Residual_wall_capping",con,((a+b)/2,-11,h+.07),(b-a,.79,.14),.015)
 for x in (a+.2,b-.18):
  rod("site","Exposed_wall_rebar",steel,(x,-11,h-.18),(x+.07,-10.8,h+.35),.029)
# leaning outward ruin shards kept south of dry central passage.
for x,y,z,w in [(-15.1,-7.7,2.8,3.1),(-7.8,-8.4,2.2,2.2),(1.35,-7.75,3.2,2.9),(13.2,-8.0,2.9,3.4)]:
 lean(x,y,z,-10.69,w)
# Partly standing frame with exposed beams and broken floor above the south storage pockets.
for x in (-3.8,0.1,3.8,16.4,20.5):
 box("site","Remaining_structural_column",con,(x,-9.8,1.94),(.51,.54,3.88),.025)
 box("site","Column_base_shoe",con,(x,-9.8,.12),(.76,.71,.24),.021)
for a,b in [(-3.8,.1),(.1,3.8),(16.4,20.5)]:
 box("site","Remaining_frame_beam",con,((a+b)/2,-9.8,3.78),(b-a+.50,.55,.43),.025)
 for x in (a+.12,b-.12):
  for j in range(3):
   rod("site","Beam_end_exposed_rebar",steel,(x,-9.54+j*.055,3.77),(x+.25,-9.22+j*.075,3.68+.03*j),.017,9)
for x in (-2.8,-1.6,1.9,17.5,19.1):
 box("site","Broken_cantilever_floor_remnant",con,(x,-10.16,4.09),(1.08,1.1,.25),.026)
 for j in range(3):rod("site","Cantilever_snapped_steel",steel,(x-.36+j*.36,-9.62,4.08),(x-.32+j*.36,-9.23,3.92),.023,10)
# Broken grounded metal stack and scaffold remnants. Structural feet, actual slats and bent pipes.
for x,y in [(-20.5,-9.2),(-10.2,-9.4),(4.0,-9.2),(15.2,-10.0),(20.5,7.9)]:
 for dx in (-.63,.63):
  box("site","Scrap_rack_concrete_foot",con,(x+dx,y,.12),(.27,.46,.24),.02)
  box("site","Scrap_rack_upright",steel,(x+dx,y,.84),(.13,.15,1.45),.013)
 for z in (.29,.90,1.44):
  box("site","Salvage_carrier_horizontal",steel,(x,y,z),(1.45,.52,.13),.014)
 for z in (.42,1.04):
  for i in range(3):box("site","Stacked_dented_plate",paint,(x-.42+i*.42,y,z),(.38,.48,.13),.02)
# Reclaimed pipes with real ground bearing sleepers, industrial salvage close to route not on it.
for x,y,w in [(-16.9,-6.25,3.1),(-4.7,-5.90,2.8),(13.4,-6.15,2.6),(19.6,.20,2.8)]:
 for xx in (x-w*.32,x+w*.32):box("site","Pipe_stack_concrete_sleepers",con,(xx,y,.115),(.32,1.06,.23),.018)
 for j in range(4):
  yy=y-.36+j*.24;rod("site","Dead_scavenged_pipe_stack",steel,(x-w*.5,yy,.385),(x+w*.5,yy,.385),.102,24)
 for j in range(3):
  yy=y-.24+j*.24;rod("site","Dead_scavenged_pipe_stack",steel,(x-w*.46,yy,.58),(x+w*.46,yy,.58),.102,24)
# North retaining/service front irregular transitions with actual exposed wall frames and open container approach.
for a,b,h in [(-23,-18.0,4.8),(-18.0,-10.7,5.3),(-10.7,-4.5,3.7),(-4.5,1.0,5.7),(1.0,6.8,4.2),(6.8,12.5,5.0),(12.5,18.8,3.95),(18.8,23,4.7)]:
 box("site","North_battered_service_wall",con if h<4.6 else rib,((a+b)/2,11.0,h*.5),(b-a,.60,h),.025)
 box("site","North_cap_and_patch",steel,((a+b)/2,10.96,h+.08),(b-a,.74,.16),.018)
 for xx in (a+.44,b-.44):
  box("site","North_utility_buttress",con,(xx,10.57,1.62),(.62,.60,3.24),.02)
  rod("site","North_wall_runoff_conduit",steel,(xx,10.18,.4),(xx,10.18,h-.3),.063,18)
 for j in range(2):
  xx=a+(j+1)*(b-a)/3
  box("site","North_service_documented_panel",panel,(xx,10.61,1.72),(1.37,.28,2.5),.035)
  for z in (.83,2.68):box("site","North_panel_frame",steel,(xx,10.44,z),(1.59,.15,.14),.014)
  for z in (.99,1.21,1.43):box("site","North_real_louvers",steel,(xx,10.38,z),(1.05,.16,.06),.008)
# North awning / repair station is compact and truly supported. Avoid empty central void.
for x in (-2.5,3.3):
 for y in (7.65,10.45):
  box("site","North_repair_column_foot",con,(x,y,.13),(.48,.5,.26),.025)
  box("site","North_repair_column",steel,(x,y,1.7),(.2,.2,3.40),.021)
  rod("site","North_repair_brace",steel,(x,y,2.7),(x+(.7 if x<0 else -.7),y,3.29),.05)
for x in [-2.58+i*.63 for i in range(10)]:
 box("site","North_awning_repaired_panels",paint,(x,9.03,3.46),(.62,3.15,.12),.016)
for x,y in [(-1.3,9.0),(2.0,9.6)]:
 box("site","Salvaged_sorting_bench",steel,(x,y,.99),(2.0,.86,.14),.028)
 for dx in (-.83,.83):
  for dy in (-.29,.29):box("site","Bench_leg",steel,(x+dx,y+dy,.47),(.11,.11,.94),.011)
 box("site","Bench_low_storage_shelf",paint,(x,y,.35),(1.77,.72,.09),.012)
 for j in range(3):box("site","Real_sorting_tray",steel,(x-.59+j*.58,y,1.10),(.48,.52,.11),.024)
# Uneven wet drain trench raised curb to contain runoff, not painted black puddle polygons.
for x,y,w,d in [(-17.4,8.8,4.0,1.45),(12.9,8.85,3.0,1.4),(18.9,-8.4,2.7,1.45)]:
 box("site","Drain_trough_bottom",soil,(x,y,.045),(w,d,.09),.014)
 for yy in (-d*.5+.10,d*.5-.10):box("site","Drain_trough_long_lip",con,(x,y+yy,.15),(w,.20,.30),.017)
 for xx in (-w*.5+.10,w*.5-.10):box("site","Drain_trough_end_lip",con,(x+xx,y,.15),(.20,d-.4,.30),.017)
 box("site","Drain_contained_water_surface",water,(x,y,.135),(w-.42,d-.42,.009))
# West/East gates: true clear opening along y -3 with bent fences attached and actual head beam.
for x in (-23.0,23.0):
 for y in (-6.2,.30):
  box("site","Salvage_gate_pier",con,(x,y,1.78),(.60,.64,3.56),.028)
  box("site","Gate_structural_foot",con,(x,y,.13),(.83,.87,.26),.022)
 box("site","Gate_supported_header",steel,(x,-2.95,3.61),(.64,7.02,.31),.02)
 for y0,y1 in [(-11.0,-6.45),(.52,11.0)]:
  # physical fences broken sections; every rail end bounds on posts.
  for z in (.15,1.62):rod("site","Gate_fence_rail",steel,(x,y0,z),(x,y1,z),.032,12)
  for j in range(int((y1-y0)/.36)+1):
   y=y0+j*.36
   if j%7==3:continue
   rod("site","Bent_fence_vertical",steel,(x,y,.03),(x+.12*math.sin(j*.4),y+.06*math.cos(j),1.64),.026,9)
  for y in (y0,y1):
   box("site","Fence_end_post_foot",con,(x,y,.12),(.36,.41,.24),.020);box("site","Fence_end_post",steel,(x,y,.86),(.12,.12,1.72),.013)
# Close blade glyph sign and bolted worn information plate at west entry. No neon.
for x in (-23.2,23.2):
 box("site","Blade_service_frame",steel,(x,.52,2.70),(.15,.68,1.36),.022)
 for dx in (-.085,.085):
  box("site","Blade_service_panel",paint,(x+dx,.52,2.70),(.025,.57,1.22),.01)
  for k in range(3):
   z=3.01-k*.30
   for a,b in [((-.21,.06),(.15,.06)),((-.06,.11),(.13,-.12)),((-.14,-.12),(.02,-.12))]:
    rod("site","Blade_service_glyph",glyph,(x+dx*1.3,.52+a[0],z+a[1]),(x+dx*1.3,.52+b[0],z+b[1]),.016,8)
 for z in (2.31,3.05):rod("site","Blade_service_bracket",steel,(x,.24,z),(x-.16,.24,z),.035)
# Actual supported overhead ducts and utility cable arcs spanning narrow alley.
for x in (-19.3,-7.2,4.8,16.9):
 for y in (-10.0,9.9):
  box("site","Utility_mast_foot",con,(x,y,.16),(.53,.54,.32),.022)
  rod("site","Utility_mast",steel,(x,y,.32),(x,y,6.90),.084,16)
  rod("site","Utility_crossarm",steel,(x-.43,y,6.78),(x+.43,y,6.78),.043,12)
 for j in range(4):
  pts=[(x+(j-1.5)*.17,-10+19.9*k/25,6.55+j*.09-1.30*math.sin(k*math.pi/25)) for k in range(26)]
  for a,b in zip(pts,pts[1:]):rod("site","Supported_utility_sag_cable",steel,a,b,.020+j*.002,9)
  for y in (-10,9.9):rod("site","Cable_mast_saddle",steel,(x,y,6.78),(x+(j-1.5)*.17,y,6.55+j*.09),.030)
for j in range(3):
 for a,b in [(-22.5,-17),(-16.8,-10.1),(-9.9,-4.8),(-4.6,2.0),(2.3,9.0),(9.3,16.2),(16.5,22.5)]:
  pts=[(a+(b-a)*k/15,10.42-.08*math.sin(k*math.pi/15),3.10+j*.15-.35*math.sin(k*math.pi/15)) for k in range(16)]
  for p,q in zip(pts,pts[1:]):rod("site","North_wall_cable_bundle",steel,p,q,.018,9)
  for x in (a,b):rod("site","Wall_cable_anchor",steel,(x,10.70,3.10+j*.15),(x,10.42,3.10+j*.15),.040,9)
# Grounded roots and real plant growth along cracks. No manicured grass.
for x,y,h in [(-22,-9.9,1.1),(-17.1,-10.65,1.8),(-11.9,-10.7,2.6),(-2.5,-10.5,1.4),(16,-10.7,2.4),(20.5,9.8,1.7),(-21.4,10.4,1.3)]:
 for j in range(5):
  pts=[(x+(j-2)*.11+.16*math.sin(k*.6),y-.07*math.cos(k*.4),h*k/17) for k in range(18)]
  for a,b in zip(pts,pts[1:]):rod("site","Rooted_plant_stems",olive,a,b,.016,7)
  for k,p in enumerate(pts[2:]):
   if k%3:continue
   s=-1 if k%2 else 1;px,py,pz=p;a=(px+s*.10,py-.05,pz+.034);rod("site","Attached_petiole",olive,p,a,.005,6)
   v=[a,(a[0]+s*.05,a[1]-.015,a[2]+.025),(a[0]+s*.105,a[1]-.033,a[2]-.025),(a[0]+s*.17,a[1]-.019,a[2]-.085),(a[0]+s*.09,a[1]-.025,a[2]-.095),(a[0]+s*.04,a[1]-.02,a[2]-.04),(a[0]+s*.07,a[1]-.04,a[2]-.035)]
   add("site","Rooted_curved_leaf",leaf,v,[(6,0,1),(6,1,2),(6,2,3),(6,3,4),(6,4,5),(6,5,0)])
# Practical lights attached to actual structural bracket and north repair canopy.
def lamp(n,p,aim,e):
 x,y,z=p
 box("site",n+"_housing",steel,(x,y,z+.075),(.46,.3,.15),.018);box("site",n+"_glow",amber,(x,y,z),(.33,.22,.045),.008)
 markers.append({"name":n+"_glow","kind":"pale-yellow practical","position_m":[x,y,z]});lights.append((n,(x,y,z-.035),aim,e))
rod("site","Gate_lamp_attached_arm",steel,(-23,.30,2.91),(-22.55,.30,2.76),.038,12)
lamp("Lantern_west_gate",(-22.55,.30,2.67),(-20.4,-2.7,.05),150)
rod("site","Repair_lamp_overhead_beam",steel,(-2.5,9.0,3.37),(3.3,9.0,3.37),.075,12)
rod("site","Repair_lamp_drop",steel,(.2,9.0,3.37),(.2,9.0,3.14),.035)
lamp("Lantern_salvage_nook",(.2,9.0,3.05),(.2,8.8,1),270)

# R2 physically occupied asymmetric apron islands, preserving 2.5m dry route between y>=-1.55 north and y<=-5.3 south.
def salvage_island(cx,cy,rx,ry,k):
 N=11;v=[(cx,cy,.12)];outline=[]
 for j in range(N):
  a=j*math.tau/N;f=.83+.13*math.sin(j*1.55+k);x=cx+rx*f*math.cos(a);y=cy+ry*f*math.sin(a)
  outline.append((x,y));v.append((x,y,.045+.065*math.sin(j*.63+k)**2))
 for x,y in outline:v.append((x,y,0))
 faces=[(0,j+1,(j+1)%N+1) for j in range(N)]+[(j+1,N+j+1,N+(j+1)%N+1,(j+1)%N+1) for j in range(N)]
 add("site","Raised_salvage_island",soil,v,faces)
 for j in range(14):
  a=j*2.39996;r=(j/14)**.5;x=cx+rx*.8*r*math.cos(a);y=cy+ry*.8*r*math.sin(a)
  rubble(x,y,.14+rng.random()*.34,.08+rng.random()*.22,con if j%3 else soil,"Ragged_aggregate_cluster")
for data in [(-18.1,-.25,1.8,1.1,1),(-10.8,-.1,1.8,1.2,2),(1.6,-.1,2,1.2,3),(9.8,-.1,2.3,1.2,4),(18.3,-.2,1.9,1.05,5),(-17.3,-6.55,2.4,1.25,6),(-7.2,-6.65,2.1,1.15,7),(3.5,-6.75,2.0,1.2,8),(13.1,-6.6,2.0,1.17,9),(20.5,-6.5,1.5,1,10)]:salvage_island(*data)
# Identifiable close repair corner. Grounded canopy and actual source A bench seated on a continuous apron.
box("site","Repair_bench_bearing_apron",con,(-15.1,.36,.0185),(2.20,1.02,.037),.006)
for x in (-17.3,-12.7):
 for y in (-.60,3.10):
  box("site","Foreground_repair_foot",con,(x,y,.13),(.50,.52,.26),.023)
  box("site","Foreground_repair_portal",steel,(x,y,1.68),(.19,.21,3.14),.023)
  rod("site","Foreground_repair_brace",steel,(x,y,2.58),(x+(.69 if x<-15 else -.69),y,3.07),.052,12)
for y in (-.6,3.1):rod("site","Foreground_repair_beam",steel,(-17.55,y,3.18),(-12.45,y,3.18),.09)
for j in range(9):
 x=-17.3+j*.57
 if j!=4:box("site","Foreground_patch_awning",paint if j%2==0 else panel,(x,1.2,3.29),(.55,4.08,.12),.012)
for x,y in [(-12.8,2.40),(-17.1,2.55),(2.4,1.55),(11.4,1.50)]:
 for dx in (-.57,.57):
  for dy in (-.35,.35):
   box("site","Recovered_stand_foot",con,(x+dx,y+dy,.055),(.19,.19,.11),.018);box("site","Recovered_stand_leg",steel,(x+dx,y+dy,.48),(.1,.10,.85),.010)
 box("site","Recovered_work_surface",steel,(x,y,.94),(1.36,.86,.14),.024);box("site","Recovered_under_shelf",paint,(x,y,.31),(1.28,.77,.07),.01)
 for j in range(3):
  xx=x-.41+j*.41
  box("site","Actual_open_tray_bottom",steel,(xx,y,1.03),(.36,.55,.05),.01)
  for yy in (-.255,.255):box("site","Actual_open_tray_end",paint,(xx,y+yy,1.12),(.36,.05,.17),.01)
  for dx in (-.155,.155):box("site","Actual_open_tray_side",paint,(xx+dx,y,1.12),(.05,.48,.17),.009)
# Asymmetric stacked stock bins and grounded feet, right to route edge, no blocking walkway.
for x,y,N in [(-10.3,-.4,2),(2.3,-.25,3),(10.1,-.4,2),(19.,-.25,2),(-6.7,-6.07,2),(3.4,-6.1,1),(13.8,-6.25,2)]:
 for dx in (-.43,.43):box("site","Pallet_contact_feet",steel,(x+dx,y,.065),(.16,.79,.13),.011)
 for j in range(5):box("site","Pallet_slats",steel,(x,y-.32+j*.16,.15),(.98,.14,.06),.009)
 for j in range(N):
  z=.19+j*.305;box("site","Stock_bin_floor",steel,(x,y,z),(.86,.69,.06),.012)
  for dx in (-.39,.39):box("site","Stock_bin_side",paint,(x+dx,y,z+.14),(.065,.69,.28),.013)
  for dy in (-.31,.31):box("site","Stock_bin_end",paint,(x,y+dy,z+.14),(.86,.065,.28),.013)
  for j2 in range(3):box("site","Oxidized_stock_parts",steel,(x-.24+j2*.24,y,z+.10),(.18,.43,.10),.016)
for x,y in [(5.8,-.15),(12.2,-.20),(-13.1,-6.13),(19.4,-6.15)]:
 for j in range(4):
  z=.08+j*.11;box("site","Grounded_scavenged_plate_stack",steel if j%2 else panel,(x+.07*math.sin(j*1.4),y+.04*math.cos(j),z),(.86+.17*j,.77-.05*j,.10),.012)
 for j in range(2):rod("site","Plate_stack_resting_pipe",steel,(x-.45,y-.2+j*.4,.10),(x+.55,y-.2+j*.4,.15),.065,18)
# Interrupted shallow crumbling drain curb delineates physical pedestrian corridor instead of huge uninterrupted apron.
for x0,x1,y in [(-19,-15,-1.5),(-12.9,-9,-1.45),(-2.1,3.9,-1.45),(7,12,-1.45),(15,19.5,-1.38),(-19.6,-16.2,-5.28),(-9.1,-6,-5.4),(2.5,6.8,-5.45),(11.3,15.6,-5.34)]:
 N=max(1,round((x1-x0)/.7))
 for j in range(N):
  x=x0+(j+.5)*(x1-x0)/N
  if j%5!=4:box("site","Broken_route_edge_strip",con,(x,y,.065),(.61,.18,.13),.017)
# Focal south collapse practical borne by actual south wall anchor and physical bracket.
rod("site","Collapse_lamp_arm",steel,(-13.85,-10.65,3.04),(-13.85,-10.12,2.86),.04,12)
box("site","Collapse_lamp_anchor_plate",steel,(-13.85,-10.66,3.04),(.19,.21,.20),.013)
lamp("Lantern_collapse",(-13.85,-10.12,2.77),(-15.0,-7.8,.75),210)
for x,y,r,h in [(-15.2,-7.45,.62,.37),(-14.1,-7.53,.51,.26),(-16.2,-7.55,.46,.23),(-7.3,-8.13,.49,.30),(2.1,-7.6,.55,.33),(13.9,-7.8,.53,.25)]:
 rubble(x,y,r,h,con,"Visible_broken_panel_aggregate")
 for j in range(3):rod("site","Embedded_fragment_rebar",steel,(x-.19+j*.15,y+.10,h*.55),(x-.21+j*.13,y-.25,h*.75+.08),.018,9)

# Vetted donor separation and per-face UV preservation.

donor_rows=defaultdict(list);donor_receipts=[]
pinned_materials=set()
def pin_images(material,folder):
 if not material or not material.use_nodes:return
 key=(material.name,str(folder))
 if key in pinned_materials:return
 pinned_materials.add(key)
 for n in material.node_tree.nodes:
  if n.type!="TEX_IMAGE" or not n.image:continue
  im=n.image;raw=Path(bpy.path.abspath(im.filepath)).resolve()
  name=raw.name or im.name
  p=folder/name
  if not p.is_file() and name=="vines_moss_atlas_opacity.png":
   p=R/"mat_vines_and_moss_leaves_atlas"/name
   assert sha(p)=="dc69923d0884f44bc33a0529f120992ee3dc0c7eafac2cb03f42d6aafb7b47f8"
  if not p.is_file():raise RuntimeError(("approved_local_missing",name,folder))
  # If the FBX still points to an existing previous stage, only exact identical local alias is permitted.
  if raw.is_file():assert sha(raw)==sha(p),(raw,p)
  color=im.colorspace_settings.name
  q=bpy.data.images.load(str(p),check_existing=True);q.colorspace_settings.name=color
  assert tuple(q.size)==(2048,2048),(p,tuple(q.size))
  n.image=q;images[q.name]=p
  sources["texture_"+name]=sha(p)
def place_obj(o,T,label,folder):
 mesh=o.data;mesh.calc_loop_triangles();uv=mesh.uv_layers.active
 world=T@o.matrix_world;kept=0;zero=0
 for m in o.data.materials:pin_images(m,folder)
 for tri in mesh.loop_triangles:
  poly=mesh.polygons[tri.polygon_index];slot=poly.material_index;assert slot<len(mesh.materials)
  m=mesh.materials[slot];assert m is not None
  vv=[world@mesh.vertices[i].co for i in tri.vertices]
  if (vv[1]-vv[0]).cross(vv[2]-vv[0]).length<1e-10:zero+=1;continue
  if uv:
   cc=[tuple(uv.data[li].uv) for li in tri.loops]
   u=Vector(cc[1])-Vector(cc[0]);v=Vector(cc[2])-Vector(cc[0])
   if abs(u.x*v.y-u.y*v.x)<1e-12:
    # only untextured flat material faces may receive direct nondegenerate projected UV fallback
    textured=any(n.type=="TEX_IMAGE" and n.image for n in m.node_tree.nodes) if m.use_nodes else False
    if textured:raise RuntimeError(("donor_textured_uv_degenerate",o.name,m.name))
    uv=None
  if uv is None:
   nor=(vv[1]-vv[0]).cross(vv[2]-vv[0]);axis=max(range(3),key=lambda i:abs(nor[i]));b,c=[i for i in range(3) if i!=axis]
   cc=[(p[b],p[c]) for p in vv]
  keys=[(o.name,i) for i in tri.vertices]
  donor_rows[(label,m.name)].append((keys,[tuple(x) for x in vv],cc,poly.use_smooth));kept+=1
 return kept,zero
def import_pack(folder,file,pinhash,placements):
 p=folder/file;assert sha(p)==pinhash,(p,sha(p));sources[file]=pinhash
 before=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=str(p));obs=[o for o in bpy.data.objects if o not in before]
 bpy.context.view_layer.update()
 for anchor,label,loc,rot,expected in placements:
  if anchor is None:
   selected=[o for o in obs if o.type=="MESH"];center=Vector((0,0,0))
  else:
   e=next((o for o in obs if o.name==anchor),None);assert e is not None,anchor
   def descendant(o):
    p=o.parent
    while p:
     if p==e:return True
     p=p.parent
    return False
   selected=[o for o in obs if o.type=="MESH" and descendant(o)];center=e.matrix_world.translation.copy()
  assert len(selected)==expected,(file,anchor,len(selected),expected)
  T=Matrix.Translation(loc)@Matrix.Rotation(rot,4,"Z")@Matrix.Translation(-center)
  kept=zero=0;mesh_count=len(selected)
  for o in selected:
   k,z=place_obj(o,T,label,folder);kept+=k;zero+=z
  donor_receipts.append({"file":file,"anchor":anchor,"label":label,"location_m":loc,"rotation_rad":rot,"source_meshes":mesh_count,"kept_triangles":kept,"discarded_near_zero_triangles":zero})
 # imported original data never saved; only emitted grouped shapes remain in candidate.
 for o in obs:
  if o.name in bpy.data.objects:bpy.data.objects.remove(o,do_unlink=True)
# Pinned, allowed local inert scenery, never a functioning machine. Source maps and face materials preserve original.
cargo=R/"prop_crane_hook_and_cargo_container"
import_pack(cargo,"B_half_open_damaged_freight_container.fbx","45fc62f652add4005c5710bd811fb2ebe7a4895e8500de93bb08ef315786169d",[
 (None,"West_cargo_shell",(-10.9,5.35,-.008),-math.pi/2+.36,2),
 (None,"East_cargo_shell",(9.2,5.95,-.008),-math.pi/2+.11,2)])
debris=R/"prop_fallen_ceiling_tiles_and_rubble_pile"
import_pack(debris,"A_ceiling_debris_low_spill.fbx","f51b9527283f252f5e22072b2aed99e8f0c45434eece7943dc3e5ffe7902e5d7",[
 (None,"West_entry_scanned_rubble",(-20,-6.8,.026),.23,3),(None,"South_debris_cluster",(-7,-7.3,.026),1.31,3)])
import_pack(debris,"B_ceiling_debris_grid_and_stack.fbx","2b65db0a321a775370abebe75d46c7d3886598116c0d9c028cfe31a771c4794b",[
 (None,"South_mid_failure_debris",(3.4,-8.05,.025),-.36,3),(None,"East_failure_debris",(14.8,-6.9,.025),.65,3)])
dumpster=R/"prop_dumpster_and_bins"
import_pack(dumpster,"A_half_open_sector_dumpster.fbx","5dd7470f76bdc406d41d1a445a59a01b8ea73aa09e41931f66e52769949969ac",[
 (None,"West_open_waste_hopper",(-19.2,.48,.014),.12,3),(None,"East_open_waste_hopper",(15.0,.65,.014),-.6,3)])
import_pack(dumpster,"B_fluted_bin_pair.fbx","1054b2e71a27d54133799946ece914c1fb99b33a350155b3d0871a7dec bff173".replace(" ",""),[
 (None,"Dead_metal_bins",(18.6,.32,.012),.8,3)])
veg=R/"kit_vegetation_overgrowth"
import_pack(veg,"vegetation_r4.fbx","6e5f84a2316b5525dd3ddea2c6e085265db87ecb539e2b98d8c37ab58fa8738d",[
 ("Slab_RootIntrusion_Module_Origin","Intrusive_dead_tree",(21.0,4.45,.025),.45,14),
 ("Flooded_Planter_Module_Origin","North_fern_from_salvage",(5.3,8.65,.036),-.28,112),
 ("Ledge_Ivy_Module_Origin","North_service_ivy",(-20.1,10.72,3.6),0,381)])

tools=R/"prop_workshop_bench_and_tools"
import_pack(tools,"A_corner_repair_bench_vice_and_hand_tools.fbx","c13ae129c33390c15f7f5d734eefa05eadd42b5b898bcaba327e26e4b5c55148",[(None,"Foreground_authentic_vice_bench",(-15.1,.36,.037),.08,5)])
# Chunk mesh assembly below exact cap.

for (label,mname),tris in donor_rows.items():
 for page,start in enumerate(range(0,len(tris),10900)):
  batch=tris[start:start+10900];verts=[];faces=[];loops=[];smoothing=[];lookup={}
  for keys,pts,uvs,smooth in batch:
   ids=[]
   for k,p in zip(keys,pts):
    if k not in lookup:lookup[k]=len(verts);verts.append(p)
    ids.append(lookup[k])
   faces.append(tuple(ids));loops.append(uvs);smoothing.append(smooth)
  name=f"{label}_{mname}_{page:02d}";m=bpy.data.meshes.new(name);m.from_pydata(verts,[],faces);m.update()
  o=bpy.data.objects.new(name,m);S.collection.objects.link(o);m.materials.append(bpy.data.materials[mname]);roles["site"].append(o)
  u=m.uv_layers.new(name="DonorUV")
  for p,uvs,sm in zip(m.polygons,loops,smoothing):
   p.use_smooth=sm
   for li,cc in zip(p.loop_indices,uvs):u.data[li].uv=cc
print("DONOR_RECEIPTS",json.dumps(donor_receipts),flush=True)
# Context outside lot: narrow physically grounded urban canyon, layered concrete and steel, not bare white void.
box("context","Urban_context_ground",darkroad,(0,0,-.30),(80,60,.55))
def facade(x,y,w,d,h,s,k):
 box("context","Neighbour_primary_mass",con if k%2 else rib,(x,y,h*.42),(w,d,h*.84),.02)
 box("context","Neighbour_roof_setback",panel,(x+.35,y+s*.65,h*.92),(w*.78,d*.70,h*.16),.018)
 face=y-s*d/2
 for f in range(int(h*.80/3.24)):
  z=2.75+f*3.2;N=max(3,int(w/2.0))
  for j in range(N):
   xx=x-w*.39+j*w*.78/max(1,N-1);variation=(j*7+f*3+k)%8
   if variation==5:
    box("context","Opaque_repair_facade_bay",panel,(xx,face-s*.07,z),(1.45,.15,1.45),.018)
   else:
    box("context","Context_dark_glazing",glass,(xx,face-s*.07,z),(1.35,.13,1.25),.01)
    for dx in (-.72,.72):box("context","Window_frame_rebate",steel,(xx+dx,face-s*.14,z),(.095,.22,1.38),.008)
    box("context","Context_drip_sill",con,(xx,face-s*.23,z-.75),(1.58,.45,.14),.016)
    if variation in (1,4):box("context","Repaired_window_shutter",paint,(xx+.22,face-s*.16,z),(.75,.12,1.22),.012)
   if variation in (0,2,6):
    box("context","External_AC_casing",paint,(xx,face-s*.43,z-.2),(1.02,.70,.55),.028)
    for k1 in range(5):box("context","External_AC_slots",steel,(xx,face-s*.80,z-.40+k1*.075),(.84,.045,.035),.004)
  if (f+k)%3==0 or f==0:
   x0=x-w*.37;x1=x+w*.37;bb=face-s*.72
   box("context","Neighbour_balcony_platform",con,((x0+x1)/2,bb,z-.94),(x1-x0,1.65,.19),.017)
   rail("context","Neighbour_balcony_guard",(x0,face-s*1.46),(x1,face-s*1.46),z-.83)
   for xx in (x0+.33,x1-.33):rod("context","Neighbour_balcony_brace",steel,(xx,face,z-1.76),(xx,face-s*1.43,z-1.02),.056)
  if f%2==1:
   xx=x+w*.37
   box("context","Attached_service_riser_shroud",panel,(xx,face-s*.15,z),(1.21,.32,2.17),.027)
   for z1 in (z-.63,z+.37):box("context","Service_shroud_vent_frame",steel,(xx,face-s*.35,z1),(1.05,.11,.13),.012)
 for xx in (x-w*.43,x+w*.43):
  for i in range(2):
   rod("context","External_vertical_conduit",steel,(xx+i*.17,face-s*.19,.3),(xx+i*.17,face-s*.19,h*.80),.041+i*.013)
   for z in range(2,int(h*.8),3):box("context","Conduit_wall_collar",steel,(xx+i*.17,face-s*.11,z),(.14,.22,.12),.009)
 for xx in (x-w*.18,x+w*.16):
  for dx in (-.37,.37):rod("context","Roof_tank_real_legs",steel,(xx+dx,y,h),(xx+dx,y,h+.58),.054)
  rod("context","Roof_water_tank",steel,(xx,y,h+.55),(xx,y,h+1.71),.54,24)
  rod("context","Roof_antenna",steel,(xx,y+.75,h),(xx,y+.75,h+2.9),.025)
# Differing widths/sets and elevation on both sides; no mirrored suburb or identical rhythm.
for s in (-1,1):
 for k,(x,w,d,h) in enumerate([(-20.8,9.0,7.5,17.8),(-10.3,11.0,8.5,24.0),(2.0,11.6,7.8,19.2),(13.9,10.8,8.6,27.0),(23.0,7.1,7.8,15.3)]):
  facade(x,s*(16.3+(k%2)*.55),w,d,h+(2.5 if s>0 and k%2 else 0),s,k)
# R2 east terminal real cement facade and legible varied glazing, no blue panel checker.
for y,h in [(-6.7,8.4),(4.65,12.8)]:
 box("context","East_terminal_context_mass",con,(30.2,y,h*.5),(8.8,8.5,h),.025)
 box("context","East_terminal_setback_cap",rib,(30.7,y,h+.22),(7.9,8.65,.44),.024)
 for zz in (2.72,6.0,9.2):
  if zz<h-.5:box("context","Terminal_concrete_band",rib,(25.71,y,zz),(.31,8.6,.31),.016)
 for yy in (y-4.0,y-1.45,y+1.52,y+4.0):box("context","Terminal_pilaster",rib,(25.7,yy,h*.5),(.45,.34,h),.025)
 for z in range(4,int(h)-1,3):
  for j,yy in enumerate((y-2.65,y,y+2.65)):
   if (z+j)%4==0:box("context","Terminal_failed_window_patch",paint,(25.43,yy,z),(.16,1.35,1.58),.016);continue
   box("context","Terminal_deep_dark_window",glass,(25.69,yy,z),(.12,1.4,1.42),.01)
   for dy in (-.74,.74):box("context","Terminal_jamb",steel,(25.58,yy+dy,z),(.22,.12,1.55),.01)
   for dz in (-.74,.74):box("context","Terminal_window_frame",steel,(25.58,yy,z+dz),(.22,1.64,.11),.01)
   box("context","Terminal_window_sill",con,(25.38,yy,z-.81),(.6,1.77,.14),.016)
   if (z+j)%3==1:
    box("context","Terminal_AC",paint,(25.33,yy,z-.16),(.68,.78,.55),.03)
    for ii in range(5):box("context","Terminal_AC_louver",steel,(24.99,yy,z-.38+ii*.083),(.05,.68,.037),.005)
 for yy in (y-2.5,y+2.5):
  box("context","Terminal_shutter_frame",steel,(25.58,yy,1.13),(.2,2.1,2.3),.016)
  for j in range(16):box("context","Terminal_shutter_slats",paint,(25.44,yy,.16+j*.128),(.12,1.95,.115),.008)
for y in (-9.0,7.1):
 rod("context","Terminal_downpipe",steel,(25.21,y,.1),(25.21,y,7.5),.056,14)
 for z in (1.2,3.5,5.8):box("context","Terminal_pipe_anchor",steel,(25.42,y,z),(.32,.16,.13),.012)
box("context","Far_east_terminal_end",rib,(39.0,-2.9,5.1),(7.2,10.7,10.2),.03)
for z in (.88,2.4,4.0):box("context","Far_east_terminal_repair_panel",paint,(35.35,-2.9,z),(.18,5.3,.82),.024)

# Actual continuous dry route declared at grade, optional spur to the surviving cargo bay. Independent probes pending.
routes={"west_to_east":[(-23.7,-3.15,0),(-21.8,-3.15,0),(-16,-3.15,0),(-8.2,-3.35,0),(-1,-3.8,0),(8,-3.35,0),(16,-3.04,0),(23.7,-3.04,0)],
 "salvage_spur":[(-4.5,-3.6,0),(-4.5,-.4,0),(-4.5,3.5,.036),(-4.5,5.5,.036),(0.0,5.5,.036)]}
for n,p in [("West_entry",(-23.,-3.15,0)),("East_exit",(23.,-3.04,0)),("Salvage_spur",(-4.5,-.4,0))]:
 markers.append({"name":n,"kind":"outdoor_access","position_m":p})
# Physical geometry audit author-side only.
for (r,label,mname),parts in groups.items():
 v=[];f=[];count=0;page=0
 def make(v,f,page):
  if not v:return
  name=label if label.startswith("Lantern_") and label.endswith("_glow") else f"{label}_{mname}_{page:02d}"
  mesh=bpy.data.meshes.new(name);mesh.from_pydata(v,[],f);mesh.update()
  o=bpy.data.objects.new(name,mesh);S.collection.objects.link(o);m=bpy.data.materials[mname];mesh.materials.append(m);roles[r].append(o)
  uv=mesh.uv_layers.new(name="MetricUV");rep=m.get("repeat_m",2.)
  for face in mesh.polygons:
   ax=max(range(3),key=lambda j:abs(face.normal[j]));b,c=[j for j in range(3) if j!=ax]
   for li in face.loop_indices:
    co=mesh.vertices[mesh.loops[li].vertex_index].co;uv.data[li].uv=(co[b]/rep+.19,co[c]/rep+.37)
 for pv,pf in parts:
  nt=sum(len(t)-2 for t in pf)
  if count+nt>11800:make(v,f,page);v=[];f=[];count=0;page+=1
  j=len(v);v+=pv;f +=[tuple(i+j for i in t) for t in pf];count+=nt
 make(v,f,page)
bpy.context.view_layer.update();audit={};errors=[]
for o in roles["site"]:
 m=o.data;m.calc_loop_triangles();n=len(m.loop_triangles);assert 0<n<17000,(o.name,n);uv=m.uv_layers.active;assert uv,o.name
 badg=badu=0
 for t in m.loop_triangles:
  a,b,c=[m.vertices[i].co for i in t.vertices]
  if (b-a).cross(c-a).length<1e-11:badg+=1
  a,b,c=[uv.data[l].uv for l in t.loops];u=b-a;v=c-a
  if abs(u.x*v.y-u.y*v.x)<1e-12:badu+=1
 if badg or badu:errors.append((o.name,badg,badu))
 audit[o.name]={"triangles":n,"degenerate_geometry":badg,"degenerate_uv":badu}
print("AUTHOR_AUDIT",len(audit),sum(x["triangles"] for x in audit.values()),"max",max(x["triangles"] for x in audit.values()),"errors",errors,flush=True)
if EXPORT:
 assert not errors,errors
 target=D/"ashgate_asphalt02_dark_albedo.png";assert not target.exists()
 raw_dark_img.filepath_raw=str(target);raw_dark_img.file_format="PNG";raw_dark_img.save();assert target.is_file()
 images[raw_dark_img.name]=target;sources[target.name]=sha(target)
 for im in bpy.data.images:
  p=images.get(im.name)
  if p:
   target=D/p.name
   if target.exists():assert sha(target)==sha(p),(p,target)
   else:shutil.copy2(p,target)
   sources[target.name]=sha(target);im.filepath=str(target)
 bpy.ops.object.select_all(action="DESELECT")
 for o in roles["site"]:o.select_set(True)
 bpy.context.view_layer.objects.active=roles["site"][0]
 fp=D/"ashgate_scrap_site.fbx";assert not fp.exists()
 bpy.ops.export_scene.fbx(filepath=str(fp),use_selection=True,object_types={"MESH"},axis_forward="-Y",axis_up="Z",apply_unit_scale=True,path_mode="RELATIVE",embed_textures=False)
 for im in bpy.data.images:
  if im.name in images:im.filepath="//"+images[im.name].name
 assert not (D/"manifest.json").exists()
 (D/"manifest.json").write_text(json.dumps({"asset":"Ashgate Scrap Cut","kind":"outdoor","units":"m","up":"Z","origin_m":[0,0,0],"lot_m":[48,24],"state":"authored candidate; no fresh reimport/collision/visual final yet","markers":markers,"declared_routes":routes,"donor_receipts":donor_receipts,"mesh_audit":audit,"source_sha256":sources},indent=2),encoding="utf-8")
 for o in roles["context"]:o.hide_render=True;o.hide_viewport=True
 assert not (D/"ashgate_scrap_master.blend").exists();bpy.ops.wm.save_as_mainfile(filepath=str(D/"ashgate_scrap_master.blend"))
 for o in roles["context"]:o.hide_render=False;o.hide_viewport=False
if "--export-only" not in A:
 S.render.engine="BLENDER_EEVEE";S.eevee.taa_render_samples=24 if FINAL else 16
 S.render.threads_mode="FIXED";S.render.threads=2;S.render.resolution_x=1920 if FINAL else 640;S.render.resolution_y=1080 if FINAL else 360
 w=bpy.data.worlds.new("Cool alley smog");w.use_nodes=True;bg=w.node_tree.nodes.get("Background");bg.inputs["Color"].default_value=(.34,.41,.39,1);bg.inputs["Strength"].default_value=.52;S.world=w
 sun=bpy.data.lights.new("Broken-cloud side light","SUN");sun.energy=1.45;sun.angle=.30
 o=bpy.data.objects.new(sun.name,sun);S.collection.objects.link(o);o.rotation_euler=Vector((.30,.85,-1)).to_track_quat("-Z","Y").to_euler()
 for name,p,aim,e in lights:
  d=bpy.data.lights.new(name+"_review","AREA");d.energy=e;d.shape="RECTANGLE";d.size=.42;d.size_y=.22;d.color=(1,.86,.61)
  o=bpy.data.objects.new(d.name,d);S.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(aim)-o.location).to_track_quat("-Z","Y").to_euler()
 # haze only behind far east termination, low-cost near views with actual practical contrast.
 m=bpy.data.materials.new("Far_alley_haze");m.use_nodes=True;t=m.node_tree;t.nodes.clear();out=t.nodes.new("ShaderNodeOutputMaterial");vol=t.nodes.new("ShaderNodeVolumePrincipled");vol.inputs["Density"].default_value=.018;vol.inputs["Color"].default_value=(.58,.65,.60,1);t.links.new(vol.outputs["Volume"],out.inputs["Volume"])
 me=bpy.data.meshes.new("FarFog");me.from_pydata([(27,-24,0),(52,-24,0),(52,24,0),(27,24,0),(27,-24,35),(52,-24,35),(52,24,35),(27,24,35)],[],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);me.update();f=bpy.data.objects.new("FarFog",me);f.data.materials.append(m);S.collection.objects.link(f)
 ca=bpy.data.cameras.new("Ashgate_review");cam=bpy.data.objects.new("Ashgate_review",ca);S.collection.objects.link(cam);S.camera=cam;ca.clip_end=175
 views=[("gate_eye",(-23.9,-3.16,1.72),(-8.5,-.8,1.88),28),("wide_lot",(-4,-12,25.5),(0.0,.4,2.6),20),("alley_walk",(-14.8,-3.25,1.70),(5.4,-1.20,1.85),27),("collapse_detail",(-12.8,-4.1,1.67),(-15.0,-9.0,1.67),26),("cargo_detail",(-6.2,-.9,1.68),(-10.9,5.35,1.40),29),("north_repair_detail",(-4.5,4.9,1.65),(.2,9.0,1.32),32)]
 if not FINAL:views=views[:5]
 for n,p,t,lens in views:
  cam.location=p;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat("-Z","Y").to_euler();ca.lens=lens
  path=D/(("preview_r2_" if FINAL else "blockout_")+n+".png");assert not path.exists()
  S.render.filepath=str(path);bpy.ops.render.render(write_still=True)
