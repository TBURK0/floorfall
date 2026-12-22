"""Siltline Fabrication. Static ruined factory set. Candidate source only."""
import bpy, bmesh, math, random, json, sys, hashlib, shutil
from pathlib import Path
from mathutils import Vector,Matrix
from collections import defaultdict
D=Path(__file__).resolve().parent; R=D.parents[1]
A=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
FINAL="--final" in A; EXPORT="--export" in A
rng=random.Random(24731)
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
S.unit_settings.system="METRIC";S.unit_settings.scale_length=1
S.render.engine="CYCLES" if FINAL else "BLENDER_EEVEE";S.render.threads_mode="FIXED";S.render.threads=2
if not FINAL:S.eevee.taa_render_samples=16
S.cycles.samples=16 if FINAL else 6;S.cycles.use_denoising=True
S.cycles.max_bounces=5;S.cycles.diffuse_bounces=3;S.cycles.glossy_bounces=3
S.render.resolution_x=1920 if FINAL else 640;S.render.resolution_y=1080 if FINAL else 360
S.render.resolution_percentage=100;S.view_settings.view_transform="AgX";S.view_settings.exposure=.5
groups=defaultdict(list);roles={"shell":[],"interior":[],"context":[]};images={};sources={};lights=[];markers=[]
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
def F(n,a,b,z0,z1,y,m=con,d=.32):box("shell",n,m,((a+b)/2,y,(z0+z1)/2),(b-a,d,z1-z0),.013)
def W(n,a,b,z0,z1,x,m=con):box("shell",n,m,(x,(a+b)/2,(z0+z1)/2),(.32,b-a,z1-z0),.013)
def window(a,b,y,z0,z1,k):
 x=(a+b)/2;z=(z0+z1)/2
 for xx in (a+.05,b-.05,x):box("shell","Clerestory_frame",steel,(xx,y-.05,z),(.08,.22,z1-z0),.008)
 for zz in (z0+.05,z1-.05):box("shell","Clerestory_frame",steel,(x,y-.05,zz),(b-a,.23,.09),.007)
 box("shell","Drip_sill",con,(x,y-.25,z0-.05),(b-a+.26,.45,.14),.02)
 if k==2:box("shell","Clerestory_glass_remnant",glass,(a+(b-a)*.25,y+.1,z+.15),((b-a)*.42,.025,.64))
 else:box("shell","Clerestory_infill",panel if k==1 else glass,(x,y+.08,z),(b-a-.14,.025,z1-z0-.13))
# Grade and real main/annex floors. Fixed 48x48m plot centered 0.
box("shell","Loading_apron",road,(0,-19.15,-.13),(38,8.3,.26))
box("interior","Process_floor",con,(-.5,-3,-.14),(27,24,.28))
box("interior","Annex_floor",con,(2,14,-.14),(14,10,.28))
for x in (-13.5,12.9):box("shell","Curb_flanks",con,(x,-16.2,.065),(8,1.2,.13),.025)
for a,b in [(-14,-10.2),(-2.6,-1.5),(1.15,6.2),(9.1,13)]:F("Front_pier",a,b,0,4.,-15)
for a,b,h in [(-10.2,-2.6,3.45),(-1.5,1.15,2.55),(6.2,9.1,2.9)]:
 F("Portal_spandrel",a,b,h,4.,-15,rib)
 for x in (a+.08,b-.08):box("shell","Portal_jamb",steel,(x,-15.09,h/2),(.16,.4,h),.019)
 box("shell","Portal_header",steel,((a+b)/2,-15.12,h-.07),(b-a,.38,.14),.019)
for i in range(14):box("shell","Failed_east_shutter",paint,(7.65,-15.03,1.25+i*.115),(2.68,.16,.1),.01)
for a,b in [(-14,-12.7),(-9.7,-8.8),(-6,-5.4),(-2.5,-1.7),(1.2,2.1),(4.8,5.8),(8.7,9.7),(12.2,13)]:F("Clerestory_pier",a,b,4.,5.75,-15,rib)
for a,b,k in [(-12.7,-9.7,1),(-8.8,-6,2),(-5.4,-2.5,0),(-1.7,1.2,2),(2.1,4.8,0),(5.8,8.7,1),(9.7,12.2,0)]:
 F("Clerestory_plinth",a,b,4,4.18,-15)
 F("Clerestory_upper",a,b,5.30,5.75,-15,panel);window(a,b,-15,4.18,5.30,k)
F("Front_roof_cap",-14,13,5.75,6,-15,steel,.43)
W("West_party_wall",-15,9,0,5.78,-14);W("East_party_wall",-15,9,0,5.78,13)
for a,b in [(-14,-3.25),(1.15,5),(7.2,13)]:F("Rear_bearing_wall",a,b,0,5.78,9)
for a,b in [(-3.25,1.15),(5,7.2)]:
 F("Rear_access_header",a,b,2.6,5.78,9)
 for x in (a+.08,b-.08):box("shell","Annex_join_jamb",steel,(x,9,1.3),(.16,.37,2.6),.009)
# Physical bearing threshold plates bridge the true coplanar slab joints (raised 12.5 mm).
box("interior","Personnel_threshold_bridge",steel,(-.175,-15,-.025),(2.20,.72,.075),.008)
box("interior","Annex_threshold_bridge",steel,(-1.05,9,-.025),(3.10,.72,.075),.008)
# Supported roof, physical gaps over line. Corrugated patchwork layer.
for x in [-13.6,-9.9,-5.7,-1.6,2.6,6.8,12.65]:
 for y in (-14.75,8.65):
  box("shell","Portal_column",steel,(x,y,2.88),(.27,.34,5.76),.025);box("shell","Column_foot",con,(x,y,.12),(.38 if x==-1.6 and y==8.65 else .53,.58,.24),.02)
 rod("shell","Portal_long_beam",steel,(x,-14.75,5.52),(x,8.65,5.52),.115)
 rod("shell","Ridge_chord",steel,(x,-14.75,5.78),(x,-3.15,6.9),.11);rod("shell","Ridge_chord",steel,(x,-3.15,6.9),(x,8.65,5.78),.11)
 for y in (-11,-6.5,-2,2.5,6.5):
  rod("shell","Truss_web",steel,(x,y,5.52),(x,y+1.8,6.9-abs(y+1.8+3.15)*.095),.053)
for i,(a,b) in enumerate(zip([-14,-9.9,-5.7,-1.6,2.6,6.8],[-9.9,-5.7,-1.6,2.6,6.8,13])):
 for y0,y1,h in [(-15,-9,6.05),(-9,-3.15,6.64),(-3.15,2.6,6.63),(2.6,9,6.01)]:
  if i in (1,2) and y0 in (-9,-3.15):continue
  N=1+int((b-a)/.55)
  for j in range(N):
   x=a+(j+.5)*(b-a)/N;box("shell","Roof_patch_panels",paint if i%2 else panel,(x,(y0+y1)/2,h),((b-a)/N-.015,y1-y0,.10),.007)
# Roof plant attached to true columns, silhouette not an extra playable floor.
box("shell","Roof_plant_deck",con,(9.5,5.55,7.45),(6.4,5.8,.28),.02)
for x in (6.6,12.4):
 for y in (2.95,8.05):box("shell","Plant_deck_pier",steel,(x,y,3.66),(.38,.37,7.32),.02)
for x in (7,10.9):
 box("shell","Roof_extract_body",panel,(x,6.2,8.5),(2.05,2.4,1.90),.038)
 for j in range(8):box("shell","Roof_extract_louvers",steel,(x,4.95,7.79+j*.175),(1.76,.14,.082),.01)
rod("shell","Tall_stack",steel,(11.6,7.1,9.45),(11.6,7.1,13.05),.43,24)
rod("shell","Stack_collar",steel,(11.6,7.1,12.7),(11.6,7.1,12.95),.55,24)
for i in (0,1):rod("shell","Tall_secondary_duct",steel,(8.5+i*.55,7,9),(8.5+i*.55,7,11.4-i*.7),.19,18)
rail("shell","Plant_guard",(6.3,2.75),(12.7,2.75),7.6);rail("shell","Plant_guard",(12.7,2.75),(12.7,8.35),7.6)
# Two-level service annex and physical stair opening.
for x in (-5,9):W("Annex_side",9,19,0,7.35,x,rib)
F("Annex_rear",-5,9,0,7.35,19,panel);F("Annex_front_upper",-5,9,5.8,7.35,9,paint)
for x0,x1,y0,y1 in [(-4.82,-2.45,9.17,18.82),(-.6,8.82,9.17,18.82),(-2.45,-.6,17.1,18.82),(-2.45,-.6,9.17,10.6)]:
 box("interior","Mezzanine_deck",con,((x0+x1)/2,(y0+y1)/2,3.45),(x1-x0,y1-y0,.30),.012)
for x in (-4.55,8.5,3.15):
 for y in (9.65,18.25):box("interior","Mezzanine_column",steel,(x,y,1.65),(.26,.28,3.30),.02)
sx=-1.52;fy=10.85
for i in range(20):
 y=fy+i*.30;z=(i+1)*.18;box("interior","Treads",steel,(sx,y,z-.06),(1.37,.315,.12),.009)
 if i%4==0:
  for x in (sx-.68,sx+.68):rod("interior","Tread_guard",steel,(x,y,z),(x,y,z+.99),.027)
for x in (sx-.68,sx+.68):
 rod("interior","Stair_stringer",steel,(x,10.68,.04),(x,16.70,3.48),.078);rod("interior","Stair_handrail",steel,(x,10.7,1.05),(x,16.71,4.54),.04)
box("interior","Landing_bridge",steel,(sx,16.91,3.52),(1.39,.415,.16),.007)
for x in (-2.45,-.6):rail("interior","Mezz_opening_guard",(x,10.7),(x,16.70),3.60)
rail("interior","Mezz_front_guard",(-2.45,10.68),(-.6,10.68),3.60)
box("shell","Annex_roof",panel,(2,14,7.4),(14.25,10.25,.26),.018)
for x in (-3,3.8,6.8):
 box("shell","HVAC_plinth",con,(x,14.8,7.68),(1.3,1.07,.29),.025);box("shell","HVAC_body",paint,(x,14.8,8.18),(1.2,.9,.72),.038)
 for j in range(6):box("shell","HVAC_vents",steel,(x,14.31,7.95+j*.093),(1.03,.07,.052),.006)
for x,y in [(-2,18),(7.6,18.1)]:
 rod("shell","Antenna",steel,(x,y,7.55),(x,y,10.35),.036);rod("shell","Antenna_cross",steel,(x-.5,y,9.9),(x+.5,y,9.9),.022)

# Roof-panel bearing purlins on each stepped edge. Original trusses carry these via short stools.
for y,h in [(-14.8,6.00),(-9.08,6.00),(-8.94,6.59),(-3.23,6.59),(-3.08,6.58),(2.52,6.58),(2.67,5.96),(8.91,5.96)]:
 rod("shell","Roof_longitudinal_bearing",steel,(-13.8,y,h),(12.8,y,h),.09)
 for x in (-13.6,-9.9,-5.7,-1.6,2.6,6.8,12.65):
  rod("shell","Roof_purlin_stool",steel,(x,y,5.52),(x,y,h),.058)
# Supported loading canopy, side wall industrial layered cladding, attached signage and harness.
for x in (-10.7,-2.1):
 box("shell","Canopy_foot",con,(x,-17.70,.16),(.52,.56,.32),.025)
 box("shell","Canopy_post",steel,(x,-17.7,1.86),(.2,.23,3.72),.019)
 rod("shell","Canopy_wall_brace",steel,(x,-15.15,3.40),(x,-17.7,3.72),.066)
for x in [-10.75+i*.50 for i in range(18)]:box("shell","Awning_patch_fold",paint,(x,-16.43,3.79),(.485,2.72,.11),.012)
box("shell","Awning_edge",steel,(-6.6,-17.78,3.74),(8.9,.22,.18),.019)
for x in (-12,3.7,11):
 for dx in (-.19,.13,.42):
  rod("shell","Front_conduit",steel,(x+dx,-15.31,.5),(x+dx,-15.31,4.06),.042)
  for z in (1.18,2.7,3.8):box("shell","Conduit_anchor",steel,(x+dx,-15.24,z),(.10,.17,.09),.006)
 box("shell","Damaged_cabinet",paint,(x,-15.47,1.66),(1.03,.45,1.35),.038)
 for j in range(4):box("shell","Cabinet_slots",dark,(x,-15.71,1.88+j*.13),(.66,.025,.047))
for x in (-11.4,3.6,10.9):
 box("shell","Vent_balcony_deck",con,(x,-15.68,4.02),(2.4,1.15,.19),.018)
 for dx in (-.91,.91):
  rod("shell","Vent_deck_strut",steel,(x+dx,-15.15,3.18),(x+dx,-16.17,3.93),.066)
 rail("shell","Vent_deck_guard",(x-1.14,-16.17),(x+1.14,-16.17),4.13)
 box("shell","Wall_AC",paint,(x,-15.55,4.62),(1.12,.64,.62),.029)
 for j in range(8):box("shell","Wall_AC_louvers",dark,(x,-15.90,4.38+j*.061),(.92,.03,.032))
# Separate invented glyph signs. No recognizable text, no emissive neon.
def blade(n,x,y,z,w,h):
 box("shell","Blade_"+n+"_frame",steel,(x,y,z),(.18,w,h),.023)
 for side in (-1,1):
  box("shell","Blade_"+n+"_panel",paint,(x+side*.102,y,z),(.025,w-.13,h-.14),.008)
  for k in range(3):
   zz=z+h*.28-k*h*.28
   # invented connected strokes: pairs differ per row
   for a,b in [((-.22,-.13),(.21,.13)),((-.21,.13),(.22,.13)),((.03,-.16),(.03,.17)),((-.18,-.17),(-.06,-.17))]:
    rod("shell","Blade_"+n+"_glyph",glyph,(x+side*.13,y+a[0],zz+a[1]),(x+side*.13,y+b[0],zz+b[1]),.018,8)
 for dz in (-h*.32,h*.32):rod("shell","Blade_"+n+"_bracket",steel,(x,y+w/2,z+dz),(x,-15.13,z+dz),.05)
blade("freight",-10.9,-16.12,5.62,1.55,2.03);blade("service",3.9,-16.10,4.8,1.18,1.68)
box("shell","Sign_main_frame",steel,(-6.5,-15.42,5.48),(4.1,.19,.83),.025)
box("shell","Sign_main_face",paint,(-6.5,-15.53,5.48),(3.96,.035,.69),.01)
for k in range(5):
 x=-8.1+k*.80
 for a,b in [((-.17,-.18),(-.17,.16)),((-.17,.16),(.17,.16)),((-.10,-.04),(.15,-.04)),((.15,-.04),(.06,-.18))]:
  rod("shell","Sign_main_original_glyph",glyph,(x+a[0],-15.563,5.48+a[1]),(x+b[0],-15.563,5.48+b[1]),.026,8)
for i in range(5):
 pts=[(-13.5+j*26/29,-15.36-.33*math.sin(j*math.pi/29),4.13+i*.18-.64*math.sin(j*math.pi/29)) for j in range(30)]
 for a,b in zip(pts,pts[1:]):rod("shell","Front_cable_bundle",steel,a,b,.015+i*.002,9)
 for x in (-13.5,12.5):rod("shell","Cable_anchor_saddles",steel,(x,-15.11,4.13+i*.18),(x,-15.43,4.13+i*.18),.035)
# Grounded, layered rear mechanical sidecar; roof and person-scale steel feet, no access claimed.
W("Lean_to_outer",-12,-3,0,3.4,16.8,paint)
box("shell","Lean_to_floor",con,(14.9,-7.5,-.09),(3.8,9,.18));box("shell","Lean_to_roof",panel,(14.9,-7.5,3.47),(3.9,9.2,.18),.015)
for y in (-12,-7.5,-3):
 for x in (13.25,16.6):box("shell","Lean_to_column",steel,(x,y,1.72),(.22,.25,3.44),.02)
 rod("shell","Lean_to_brace",steel,(13.25,y,2.9),(14.5,y,3.37),.055)
for z in (1.0,2.2):
 rod("shell","Lean_to_dead_pipe",steel,(16.60,-11.8,z),(16.60,-3.2,z),.084)
# Verified original static props, no actual machinery logic; preserve source mesh data, transform instances.
donor=R/"prop_conveyor_and_factory_machine"
desc=[("A_dead_roll_conveyor_and_peeled_belt","f6acb7205cd5c8910c601e33f9af2d2a47e77b279d2d8abbb7b7ad385f3578aa",
       [(-6.2,-9.3,0,math.pi/2),(-6.2,-4.8,0,math.pi/2),(-6.2,-.3,0,math.pi/2)]),
      ("B_dead_sorting_machine_with_exposed_throat","3b2692298bbc3a25a426a5e143c7f4d6e21e3327c2cefa92fd2a33451bd527a6",
       [(-6.2,3.0,.01,0)])]
for name,h,locs in desc:
 p=donor/(name+".fbx");assert sha(p)==h,p;sources[name]=h
 prev=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=str(p));obs=[o for o in bpy.data.objects if o not in prev and o.type=="MESH"];assert len(obs)==2
 bpy.context.view_layer.update()
 # Repair only actual zero-area roller triangles from verified dead model, preserving UV/material layers.
 if name.startswith("A"):
  for o in obs:
   if not o.name.startswith("Conveyor rounded"):continue
   bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces))
   bad=[]
   for f in bm.faces:
    a0,b0,c0=[o.matrix_world@v.co for v in f.verts]
    if (b0-a0).cross(c0-a0).length<1e-10:bad.append(f)
   print("DONOR_ZERO_AREA_FACE_REMOVAL",o.name,len(bad),flush=True)
   if bad:bmesh.ops.delete(bm,geom=bad,context="FACES_ONLY")
   bm.normal_update();bm.to_mesh(o.data);bm.free();o.data.update()
 base={o:o.matrix_world.copy() for o in obs}
 for i,(x,y,z,a) in enumerate(locs):
  T=Matrix.Translation((x,y,z))@Matrix.Rotation(a,4,"Z")
  for o in obs:
   q=o if i==0 else o.copy()
   if q is not o:S.collection.objects.link(q);q.data=o.data.copy()
   q.name=("Conveyor" if name.startswith("A") else "Sorter")+"_%02d_"%i+o.name
   q.parent=None;q.matrix_world=T@base[o];roles["interior"].append(q)
# Donor sidecars: exact committed maps; no external absolute dependencies.
for o in roles["interior"]:
 for m in o.data.materials:
  if m and m.use_nodes:
   for node in m.node_tree.nodes:
    if node.type=="TEX_IMAGE" and node.image:
     im=node.image;p=donor/Path(im.filepath).name
     if not p.is_file():p=donor/im.name
     assert p.is_file() and tuple(im.size)==(2048,2048),(im.name,im.filepath)
     images[im.name]=p
# Receiving stock, actual pallet legs, packing benches and racks, route x=-2.3 stays legible.
for x,y in [(-11.7,-12.3),(-9.7,-12.3),(-11.4,-8.4),(-9.9,3.7),(5.,-8.3),(8.2,-8.3)]:
 for i in range(4):box("interior","Pallet_board",steel,(x-.38+i*.25,y,.095),(.20,.94,.18),.014)
 for dx in (-.39,.39):box("interior","Pallet_feet",steel,(x+dx,y,.045),(.15,.95,.09),.012)
 for j in range(1+(int(abs(x*2))%3)):
  z=.19+.37*j;box("interior","Stock_crate",paint,(x,y,z+.185),(.99,.83,.37),.032)
  for dx in (-.39,.39):box("interior","Crate_rail",steel,(x+dx,y-.435,z+.185),(.072,.09,.37),.009)
  box("interior","Crate_pull",dark,(x,y-.43,z+.25),(.30,.035,.095),.008)
for x,y in [(5.55,-3.4),(8.75,2.3),(5.3,5.8),(-10.7,1.3)]:
 box("interior","Inspection_worktop",steel,(x,y,1.02),(2.6,.88,.16),.03)
 for dx in (-1.15,1.15):
  for dy in (-.33,.33):box("interior","Bench_legs",steel,(x+dx,y+dy,.47),(.115,.11,.94),.012)
 box("interior","Bench_undershelf",paint,(x,y,.31),(2.44,.73,.085),.01)
 box("interior","Dead_inspection_casing",panel,(x-.65,y+.11,1.37),(.81,.52,.56),.035)
 box("interior","Dead_screen",glass,(x-.65,y-.16,1.41),(.60,.027,.32),.01)
 for j in range(3):box("interior","Sorting_tray",steel,(x+.25+j*.25,y-.08,1.13),(.19,.43,.075),.009)
for x,y in [(-12.9,-2.4),(-12.9,5.4),(11.8,-1.8),(11.8,5.8),(6.6,15)]:
 for dx in (-.47,.47):
  for dy in (-1,1):box("interior","Rack_post",steel,(x+dx,y+dy,1.18),(.10,.10,2.36),.009)
 for z in (.22,.83,1.42,2.13):
  box("interior","Rack_shelf",steel,(x,y,z),(.99,2.12,.075),.009)
  for dy in (-.6,0,.57):
   if rng.random()<.8:box("interior","Stock_bin",paint,(x,y+dy,z+.16),(.65,.48,.24),.028)
for x in (4.2,5.1,6.0):
 box("interior","Repair_cabinet",paint,(x,11.1,1.03),(.79,.66,2.06),.033)
 for j in range(5):box("interior","Repair_cabinet_vent",steel,(x,10.75,1.58+j*.063),(.49,.04,.032))
for x in (3.4,6.6,-3.6):
 box("interior","Mezz_workbench",steel,(x,13.7,4.54),(1.78,.74,.13),.025)
 for dx in (-.75,.75):box("interior","Mezz_bench_legs",steel,(x+dx,13.7,4.04),(.11,.56,.88))
 box("interior","Mezz_crate",panel,(x,13.73,4.82),(.72,.56,.45),.034)
# Fixture housing, rare separate emissive mesh, actual rod bracket attachment; lights review only.
def lamp(n,x,y,z,top,aim,e,r="interior"):
 box(r,n+"_housing",steel,(x,y,z),(.95,.23,.13),.015);box(r,n+"_glow",amber,(x,y,z-.080),(.76,.15,.035),.007)
 for dx in (-.3,.3):rod(r,n+"_hangers",steel,(x+dx,y,z+.05),(x+dx,y,top),.022)
 lights.append((n,(x,y,z-.105),aim,e));markers.append({"name":n+"_glow","kind":"pale-yellow practical","position_m":[x,y,z-.09]})
lamp("Lantern_receiving",-6.5,-16.5,3.58,3.73,(-5.9,-12.2,1.2),240,"shell")
lamp("Lantern_line",-5.4,-5.6,4.05,5.52,(-6.2,-2.,.80),520)
lamp("Lantern_sorter",-5.6,2.05,3.92,5.52,(-6.2,3,1.38),500)
lamp("Lantern_maintenance",.9,11.65,3.10,3.30,(-1.2,13,1.22),310)
lamp("Lantern_upper",3.4,13.7,6.96,7.27,(3.4,13.7,4.50),290)
for y in (-5.6,2.05):rod("interior","Lamp_cross_support",steel,(-9.9,y,5.52),(-1.6,y,5.52),.084)
# Rooted growth, not hanging without a supporting substrate.
for k,(x,y,h) in enumerate([(-12.8,-15.4,3.25),(-10.87,-17.72,2.7),(10.05,-15.39,2.6)]):
 pts=[(x+.2*math.sin(i*.6+k),y-.06*math.sin(i*.39),h*i/22) for i in range(23)]
 for a,b in zip(pts,pts[1:]):rod("shell","Vine_rooted_stem",olive,a,b,.022,7)
 for i,p in enumerate(pts[2:]):
  if i%3==0:
   x0,y0,z0=p;sgn=-1 if i%2==0 else 1;end=(x0+sgn*.14,y0-.08,z0-.08)
   rod("shell","Vine_petiole",olive,p,end,.009,6)
   # flat double-sided leaf material; single actual nondegenerate surface.
   v=[end,(end[0]+sgn*.055,end[1]-.02,end[2]+.025),(end[0]+sgn*.102,end[1]-.048,end[2]-.018),(end[0]+sgn*.15,end[1]-.022,end[2]-.09),(end[0]+sgn*.09,end[1]-.025,end[2]-.095),(end[0]+sgn*.04,end[1]-.019,end[2]-.04),(end[0]+sgn*.075,end[1]-.038,end[2]-.035)]
   add("shell","Rooted_leaf_planes",leaf,v,[(6,0,1),(6,1,2),(6,2,3),(6,3,4),(6,4,5),(6,5,0)])
# Irregular puddles on actual apron ground, curb litter held clear of route.
for x,y,rx,ry in [(-7.4,-20.7,1.95,.72),(1.1,-18.3,1.50,.62),(10.2,-21.1,2.28,.79),(-11.7,-18.1,.91,.48)]:
 v=[(x,y,.004)]
 for k in range(26):
  f=.83+.15*math.sin(k*1.76)+rng.uniform(-.06,.06);a=k*math.tau/26;v.append((x+rx*f*math.cos(a),y+ry*f*math.sin(a),.004))
 add("shell","Wet_puddles",wet,v,[(0,k+1,(k+1)%26+1) for k in range(26)])
for x,y in [(-11.9,-17.7),(11.6,-17.9),(-14.1,-16.6),(7.2,-17.1)]:
 for i in range(11):
  a=x+rng.uniform(-.55,.55);b=y+rng.uniform(-.32,.32);h=rng.uniform(.05,.19)
  box("shell","Curb_rubble",con,(a,b,h*.5),(rng.uniform(.12,.38),rng.uniform(.14,.32),h),.021)

# R2 repair & transfer bay, actual contact geometry; clear access at x=2.2, no filler in main aisle.
# Structure of a static salvaged transfer table at x3.55, running along y. Eight legs visibly bear floor.
tx=3.55;ty=-4.95
box("interior","Transfer_bed_outerframe",steel,(tx,ty,.91),(1.1,3.12,.15),.025)
for x in (tx-.45,tx+.45):
 for yy in (ty-1.35,ty-.44,ty+.44,ty+1.35):
  box("interior","Transfer_leg_foot",con,(x,yy,.07),(.23,.24,.14),.015)
  box("interior","Transfer_leg",steel,(x,yy,.42),(.12,.11,.70),.012)
  rod("interior","Transfer_leg_brace",steel,(x,yy,.18),(tx,yy,.79),.045)
 for z in (.35,.82):rod("interior","Transfer_lengthwise_frame",steel,(x,ty-1.51,z),(x,ty+1.51,z),.044)
for k in range(12):
 yy=ty-1.38+k*.25
 rod("interior","Transfer_dead_roller",steel,(tx-.47,yy,1.02),(tx+.47,yy,1.02),.065,18)
for x in (tx-.53,tx+.53):
 box("interior","Transfer_side_guide",paint,(x,ty,1.09),(.09,3.18,.22),.015)
# Actual metal-sheet trays with four enclosing sidewalls, low centered on supported rollers.
for yy in (ty-.69,ty+.71):
 box("interior","Transfer_tray_floor",steel,(tx,yy,1.115),(.82,.83,.055),.012)
 for x in (tx-.38,tx+.38):box("interior","Transfer_tray_sides",paint,(x,yy,1.23),(.06,.83,.22),.012)
 for y in (yy-.39,yy+.39):box("interior","Transfer_tray_ends",paint,(tx,y,1.23),(.82,.07,.22),.011)
 for k in range(3):
  box("interior","Tray_machined_scrap",steel,(tx-.24+k*.22,yy,1.17),(.16,.42,.07),.011)
# Two loaded static pallets and an actual grounded service dolly near the east transfer station.
for y in (-.95,.56):
 x=3.65
 for dx in (-.39,.39):box("interior","Salvage_pallet_bearing",steel,(x+dx,y,.052),(.16,.91,.105),.012)
 for k in range(5):box("interior","Salvage_pallet_top",steel,(x,y-.36+k*.18,.134),(.98,.15,.06),.009)
 for h in (.19,.49):
  box("interior","Salvage_bin_bottom",steel,(x,y,h),(.82,.73,.075),.013)
  for dx in (-.37,.37):box("interior","Salvage_bin_side",paint,(x+dx,y,h+.13),(.06,.73,.26),.012)
  for dy in (-.33,.33):box("interior","Salvage_bin_end",paint,(x,y+dy,h+.13),(.82,.066,.26),.012)
 for k in range(3):box("interior","Salvage_scrap",panel,(x-.24+k*.20,y,.58),(.15,.43,.12),.014)
# Scavenged inspection surface to right of the aisle, sheet bins and dead casing physically on top.
x=3.85;y=3.10
box("interior","Scavenged_bench_surface",steel,(x,y,.93),(1.39,.78,.13),.022)
for dx in (-.59,.59):
 for dy in (-.28,.28):
  box("interior","Scavenged_bench_leg",steel,(x+dx,y+dy,.43),(.11,.11,.86),.012)
box("interior","Scavenged_bench_shelf",paint,(x,y,.29),(1.28,.64,.08),.012)
box("interior","Dead_sort_fixture_base",steel,(x+.25,y,1.06),(.5,.48,.14),.015)
rod("interior","Dead_sort_fixture_body",steel,(x+.07,y,1.17),(x+.44,y,1.17),.13,24)
for k in range(3):box("interior","Scavenged_bench_parts",panel,(x-.40+k*.16,y-.16,1.04),(.12,.24,.08),.01)
# Real visible hanging conduit from supported crossbeam to the transfer work area. No controls.
for yy in (-6.6,-3.4):
 rod("interior","Transfer_overhead_support",steel,(2.6,yy,5.52),(6.8,yy,5.52),.082)
rod("interior","Transfer_conduit_main",steel,(3.8,-6.65,4.7),(3.8,-3.35,4.7),.067,18)
for yy in (-6.6,-3.4):
 rod("interior","Transfer_conduit_bracket",steel,(3.8,yy,4.7),(3.8,yy,5.52),.032)
# Shallow U-shaped pipe and attached straps down the east loading wall, wall patches demonstrate layered repair.
for i,x in enumerate((3.2,4.2,11.5)):
 z=3.27+i*.13
 rod("shell","Front_patch_pipe",steel,(x,-15.39,1.1),(x,-15.39,z),.051,16)
 rod("shell","Front_patch_pipe_return",steel,(x,-15.39,z),(x+.55,-15.39,z),.051,16)
 for zz in (1.3,2.4,z-.1):
  box("shell","Patch_pipe_wall_anchor",steel,(x,-15.21,zz),(.16,.27,.14),.012)
 for j in range(2):
  box("shell","Wall_repair_sheet_patch",panel,(x+.62+j*.16,-15.19,.75+j*.92),(.43,.12,.63),.017)
# Rooftop shelter asymmetric and actually seated on annex roof. Deck plane z7.53 carries 4 posts; supported sheet top.
for dx in (-1.55,1.55):
 for dy in (-1.15,1.15):
  xx=2.0+dx;yy=11.5+dy
  box("shell","Roof_repair_hut_base",con,(xx,yy,7.67),(.44,.44,.28),.022)
  box("shell","Roof_repair_hut_post",steel,(xx,yy,8.77),(.18,.18,1.95),.018)
  rod("shell","Roof_repair_hut_brace",steel,(xx,yy,9.11),(2+dx*.45,yy,9.65),.055)
for y in (10.32,12.68):
 rod("shell","Roof_hut_bearing_beam",steel,(.2,y,9.70),(3.8,y,9.70),.083)
for i in range(8):
 box("shell","Roof_repair_hut_top",paint,(.22+i*.51,11.5,9.84),(.49,2.58,.11),.012)
box("shell","Roof_hut_back_patch",panel,(2,12.7,8.68),(3.13,.14,1.83),.017)
for x in (.45,1.15,2.3):
 box("shell","Roof_grounded_storage_foot",con,(x,11.82,7.60),(.55,.42,.14),.014)
 box("shell","Roof_grounded_storage",steel,(x,11.82,8.0),(.50,.39,.64),.031)
for x in (-.9,.1,1.1):
 box("shell","Roof_repair_stack_base",steel,(x,15.9,7.60),(.83,.70,.14),.016)
 for i in range(2):box("shell","Roof_scavenged_sheet_stack",panel,(x,15.9,7.72+i*.14),(.75,.64,.12),.01)
# Patch wall mast and grounded curb pole connected at mast head, visible cable travels across real supports.
box("shell","Street_cable_pole_foot",con,(-14.55,-19.50,.13),(.64,.63,.26),.024)
rod("shell","Street_grounded_utility_mast",steel,(-14.55,-19.50,.26),(-14.55,-19.50,7.65),.10,18)
rod("shell","Street_utility_crossarm",steel,(-15.15,-19.50,7.60),(-13.96,-19.50,7.60),.057)
for k in range(3):
 z0=7.45+k*.10;z1=5.35+k*.16;x1=11.5+k*.18
 box("shell","Wall_cable_anchorage",steel,(x1,-15.18,z1),(.15,.25,.13),.008)
 pts=[(-14.55+(x1+14.55)*i/26,-19.50+4.13*i/26,z0+(z1-z0)*i/26-.85*math.sin(i*math.pi/26)) for i in range(27)]
 for a,b in zip(pts,pts[1:]):rod("shell","Cross_apron_supported_cable",steel,a,b,.020,9)

# Intended connected routes, measured from the constructed layout, not a pass without fresh FBX probes.
routes={
 "arrival":[(-.1,-22.5,0),(-.1,-16,0),(-.1,-13,0),(-.1,5.3,0),(-.1,9.65,0),(-1.52,10.35,0)],
 "production_observe":[(-.1,-12.5,0),(-2.3,-10.8,0),(-2.3,3,0),(-.1,5.3,0)],
 "east_inspection":[(-.1,-7.2,0),(2.2,-7.2,0),(2.2,5.3,0),(-.1,5.3,0)],
 "maintenance_lower":[(-.1,9.65,0),(2.2,10,0),(2.2,17.7,0),(5.4,17.7,0)],
 "stair":[(-1.52,10.35,0)]+[(sx,fy+i*.30,(i+1)*.18) for i in range(20)]+[(-1.52,17.45,3.60)],
 "upper_service":[(-1.52,17.45,3.60),(2.1,17.55,3.60),(6.3,17.55,3.60),(6.3,15.15,3.60)]}
for n,p in [("Arrival_personnel",(-.175,-15,0)),("Freight_entrance",(-6.4,-15,0)),("Annex_join",(-1.05,9,0))]:
 markers.append({"name":n,"kind":"door","position_m":p})
markers += [{"name":"Annex_stair_grade","kind":"stair","position_m":(-1.52,10.35,0)},{"name":"Annex_stair_upper","kind":"stair","position_m":(-1.52,17.45,3.6)},{"name":"Upper_service_cache","kind":"chest-slot","position_m":(3.4,13.7,4.605)}]
# Preview-only context. Urban canyon neighboring blocks are outside the actual export footprint.
box("context","Road_beyond_plot",road,(0,-31,-.13),(58,16,.26))
box("context","Road_flank",con,(-22,-18,-.17),(6,30,.34))
for s in (-1,1):
 for i,y in enumerate([-15,-5,6,18]):
  x=s*(25+rng.uniform(-1.2,2));h=11+((i*7+s*2)%12)
  box("context","Neighbour_core",rib,(x,y,h/2),(8.8,8.8,h))
  for z in range(3,int(h)-1,3):
   for dy in (-2.4,0,2.4):
    xx=x-s*4.43
    box("context","Context_dark_window",glass,(xx,y+dy,z),(.085,1.55,1.42))
    box("context","Context_drip_sill",con,(xx-s*.21,y+dy,z-.77),(.49,1.82,.15))
   if (z+i)%2==0:
    box("context","Context_balcony",panel,(x-s*4.76,y,z-1.16),(1.32,7.1,.18))
    for dy in (-2.9,2.9):rod("context","Context_balcony_brace",steel,(x-s*4.39,y+dy,z-1.85),(x-s*5.05,y+dy,z-1.19),.057)
    rail("context","Context_balcony_guards",(x-s*5.33,y-3.5),(x-s*5.33,y+3.5),z-1.07)
  for dy in (-2,2):rod("context","Context_conduit",steel,(x-s*4.58,y+dy,.2),(x-s*4.58,y+dy,h-.3),.056)
# Additional distant stacked blocks behind annex provide aerial perspective, not export geometry.
box("context","Far_terrain",con,(0,37,-.2),(64,28,.4))
for i,(x,y,w,h) in enumerate([(-21,30,10,19),(-9,34,12,27),(4,31,9,15),(15,37,12,24),(25,32,10,20)]):
 box("context","Far_canyon_stepped_base",rib,(x,y,h*.35),(w,9,h*.70))
 box("context","Far_canyon_upper_setback",panel,(x+.5,y+.3,h*.85),(w*.74,7.4,h*.30))
 for z in range(4,int(h*.7)-1,3):
  for k in range(max(2,int(w/2.4))):
   xx=x-w*.35+k*w*.70/max(1,int(w/2.4)-1)
   box("context","Far_window",glass,(xx,y-4.55,z),(1.35,.07,1.35))
   box("context","Far_sill",con,(xx,y-4.64,z-.75),(1.48,.30,.13))
 for z in (h*.7,h*.98):box("context","Far_roof_cap",steel,(x,y,z),(w*.77,7.85,.19))
# Actual grounded street poles anchor overhead wet cable line crossing alley.
for i in range(4):
 pts=[(-16.7+j*33.4/30,-20.2,9.05+i*.21-2.2*math.sin(math.pi*j/30)) for j in range(31)]
 for a,b in zip(pts,pts[1:]):rod("context","Street_cable_swoops",steel,a,b,.021,8)
for x in (-16.7,16.7):
 rod("context","Street_pole",steel,(x,-20.2,0),(x,-20.2,9.9),.095)
 box("context","Street_pole_foot",con,(x,-20.2,.11),(.50,.49,.22))
# Efficient direct mesh minibatches by role/material, no primitive operator churn.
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
bpy.context.view_layer.update()
audit={};errors=[]
for r in ("shell","interior"):
 for o in roles[r]:
  m=o.data;m.calc_loop_triangles();n=len(m.loop_triangles);assert n<17000,(o.name,n)
  uv=m.uv_layers.active;assert uv,o.name
  bad=0
  for t in m.loop_triangles:
   a,b,c=[uv.data[l].uv for l in t.loops]
   u=b-a;v=c-a
   if abs(u.x*v.y-u.y*v.x)<1e-12:bad+=1
  if bad:errors.append((o.name,bad))
  audit[o.name]={"role":r,"triangles":n,"collapsed_uv":bad}
print("AUTHORED",len(audit),"triangles",sum(v["triangles"] for v in audit.values()),"max",max(v["triangles"] for v in audit.values()),"uv_errors",errors,flush=True)
# Author evidence only: source and final exact import recheck are disjoint.
if EXPORT:
 assert not errors,errors
 for im in bpy.data.images:
  p=images.get(im.name)
  if p:
   dest=D/p.name
   if dest.exists():assert sha(p)==sha(dest),(p,dest)
   else:shutil.copy2(p,dest)
   sources[dest.name]=sha(dest);im.filepath=str(dest)
 # No renderer context included in FBX.
 for r in ("shell","interior"):
  bpy.ops.object.select_all(action="DESELECT")
  for o in roles[r]:o.select_set(True)
  bpy.context.view_layer.objects.active=roles[r][0]
  fp=D/("siltline_"+r+".fbx");assert not fp.exists(),fp
  bpy.ops.export_scene.fbx(filepath=str(fp),use_selection=True,object_types={"MESH"},axis_forward="-Y",axis_up="Z",apply_unit_scale=True,path_mode="RELATIVE",embed_textures=False)
 for im in bpy.data.images:
  if im.name in images:im.filepath="//"+images[im.name].name
 manifest={"state":"author candidate; fresh reimport, path probes and visual acceptance pending","units":"m","up":"Z","origin_m":[0,0,0],"plot_m":[48,48],"floors":2,"floor_to_floor_m":3.6,"basement":{"chance":.4,"seed":0,"roll":random.Random(0).random(),"authored":False},"markers":markers,"declared_routes":routes,"triangle_audit":audit,"sources_sha256":sources}
 assert not (D/"manifest.json").exists()
 (D/"manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
 for o in roles["context"]:o.hide_render=True;o.hide_viewport=True
 assert not (D/"siltline_master.blend").exists()
 bpy.ops.wm.save_as_mainfile(filepath=str(D/"siltline_master.blend"))
 for o in roles["context"]:o.hide_render=False;o.hide_viewport=False
