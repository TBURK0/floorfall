"""Original street salvage geometry source; no Blender output/export actions."""
import bpy, math, random
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[2];rng=random.Random(608)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def mat(n,c,metal=0,folder=None,stem=None,quiet=False):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;ns=m.node_tree.nodes;link=m.node_tree.links;p=ns.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=.59
 if folder:
  for k,dest in (('albedo','Base Color'),('normal_gl','Normal'),('roughness','Roughness')):
   path=R/folder/(f'{stem}_{k}.png' if not(quiet and k=='albedo') else 'unmarked_painted_albedo.png')
   t=ns.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(path),check_existing=True); t.image.colorspace_settings.name='sRGB' if k=='albedo' else 'Non-Color'
   if k=='normal_gl':
    z=ns.new('ShaderNodeNormalMap');z.inputs['Strength'].default_value=.63;link.new(t.outputs['Color'],z.inputs['Color']);link.new(z.outputs[0],p.inputs[dest])
   else:link.new(t.outputs['Color'],p.inputs[dest])
 return m
paint=mat('Dead coating',(.17,.18,.146),.33,'mat_painted_metal_panel_worn','worn_painted',True)
metal=mat('Rusted structural steel',(.18,.115,.071),.52,'mat_corroded_steel_plate','corroded_steel_plate')
cement=mat('Damp cracked cement',(.19,.20,.165),0,'mat_mossy_concrete_wall','mossy_concrete')
rub=mat('Flat black worn rubber',(.032,.037,.034)); dark=mat('Interior matte charcoal',(.045,.047,.039)); trash=mat('Soiled refuse sack',(.061,.069,.054)); clear=mat('Dead smoky glazing',(.119,.14,.12),.18); cloth=mat('Faded stall cloth',(.17,.15,.107))
def finish(o,n,m):o.name=n;o.data.materials.append(m);return o
def box(n,xyz,size,m,b=.025):
 bpy.ops.mesh.primitive_cube_add(size=1,location=xyz);o=bpy.context.object;o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);finish(o,n,m);mod=o.modifiers.new('Rolled or knocked edge','BEVEL');mod.width=b;mod.segments=3;return o
def mesh(n,v,f,m,thick=0):
 d=bpy.data.meshes.new(n);d.from_pydata(v,[],f);d.update();o=bpy.data.objects.new(n,d);bpy.context.collection.objects.link(o);finish(o,n,m)
 uv=d.uv_layers.new()
 for face in d.polygons:
  ax=max(range(3),key=lambda i:abs(face.normal[i]));a,b=[i for i in range(3) if i!=ax]
  for j in face.loop_indices:
   q=d.vertices[d.loops[j].vertex_index].co;uv.data[j].uv=(.3+q[a]*.5,.37+q[b]*.5)
 if thick:o.modifiers.new('Real return depth','SOLIDIFY').thickness=thick
 return o
def rod(n,p,q,r,m):
 p,q=Vector(p),Vector(q);bpy.ops.mesh.primitive_cylinder_add(vertices=18,depth=(p-q).length,radius=r,location=(p+q)*.5);o=finish(bpy.context.object,n,m);o.rotation_euler=(q-p).to_track_quat('Z','Y').to_euler();return o
def sphere(n,p,scale,m,seed=.03):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,location=p);o=finish(bpy.context.object,n,m)
 for v in o.data.vertices:
  x,y,z=v.co;f=1+seed*math.sin(12*x+2*z)*math.cos(8*y+4*z);v.co=(x*scale[0]*f,y*scale[1]*f,max(-.77,z)*scale[2]*f)
 return o
def vehicle(n,x,y,L,W,H,axles,bed=False):
 wf=W/2
 hs=[(-.50,.76),(-.455,.94),(-.33,1),(-.01,1),(.29,1),(.45,.94),(.50,.75)]
 for s in (-1,1):
  path=[(x+s*wf*w,y+yy*L,.73-.08*abs(yy)*2) for yy,w in hs]
  bottom=[(px,py,.34+(.135 if i in (1,5) else 0)) for i,(px,py,pz) in enumerate(path)]
  mesh(n+'_StampedRockerOpenShell',path+bottom,[(i,i+1,len(path)+i+1,len(path)+i) for i in range(len(path)-1)],paint,.04)
 for i,yy in enumerate(axles):
  for s in (-1,1):
   xx=x+s*(wf-.045);yy2=y+yy*L; rad=.32 if not bed else .40
   rod(n+'_PneumaticTire',(xx-.11,yy2,rad),(xx+.11,yy2,rad),rad,rub)
   rod(n+'_Hub',(xx+s*.113,yy2,rad),(xx+s*.136,yy2,rad),rad*.61,metal)
   for k in range(5):
    a=k*math.tau/5;px=yy2+.10*math.sin(a);pz=rad+.10*math.cos(a);rod(n+'_Lug',(xx+s*.132,px,pz),(xx+s*.157,px,pz),.018,metal)
 box(n+'_DeadUndertray',(x,y,.43),(W*.83,L*.88,.12),dark)
 roof_back=.10 if bed else .30
 for s in (-1,1):
  for a,b in ((-.26,-.14),(.015,.015),(roof_back,roof_back-.058)):
   rod(n+'_PinnedCabPillar',(x+s*wf*.94,y+a*L,.73),(x+s*wf*.84,y+b*L,H-.12),.034,metal)
 mesh(n+'_PressedRoof',[(x+sx*wf*.88,y+yy*L,H-.08+z) for sx,yy,z in [(-1,-.155,0),(1,-.155,0),(1,roof_back-.040,-.039),(-1,roof_back-.055,.03)]],[(0,1,2,3)],paint,.05)
 box(n+'_LoosenedHood',(x,y-.36*L,.73),(W*.91,L*.195,.086),paint).rotation_euler[0]=.045
 for s in (-1,1):
  box(n+'_DeadHollowLamp',(x+s*W*.31,y-.48*L,.592),(.29,.097,.16),dark,.025)
  box(n+'_TornSeat',(x+s*.34,y-.036*L,.64),(.50,.55,.20),cloth)
  box(n+'_SeatBack',(x+s*.34,y+.033*L,.91),(.46,.13,.61),cloth).rotation_euler[0]=s*.08
 if H>1.75:
  for s in (-1,1):box(n+'_RearAreaWall',(x+s*wf*.95,y+.28*L,.75+(H-.75)*.46),(.09,L*.45,(H-.75)*.9),paint)
 elif not bed:box(n+'_BentTrunk',(x,y+.38*L,.73),(W*.90,L*.205,.102),paint).rotation_euler[1]=.09
 if bed:
  box(n+'_CargoBed',(x,y+.29*L,1.01),(W*.94,L*.41,.18),metal)
  for k in range(5):
   for s in(-1,1):box(n+'_CargoBedRail',(x+s*wf,y+.16*L+k*.32,1.27),(.10,.085,.53),metal)
vehicle('WreckSedan',0,0,4.38,1.76,1.43,(-.30,.31))
vehicle('WreckPanelVan',2.62,0,4.88,2.02,2.22,(-.33,.30))
vehicle('WreckServiceTruck',5.46,0,6.2,2.27,2.38,(-.34,.31),True)
# Converging fabricated props; intentionally no emissive/decorative graphics.
for i,x in enumerate((-.4,.46,1.18,1.83)):
 sphere('RefuseSack_Folds',(x,3.73,.22),(.31,.36,.28),trash,.13)
 rod('RefuseSack_TiedNeck',(x,3.74,.38),(x+.019,3.73,.50),.029,trash)
for i,x in enumerate((-.35,.85,2.0)):
 b=box('PouredStreetBlock',(x,4.55,.29),(1.08,.41,.58),cement,.046);b.rotation_euler[2]=.04*(-1)**i
 for s in (-1,1):rod('Barricade_HandlingLoop',(x+s*.30,4.57,.52),(x+s*.28,4.60,.68),.022,metal)
for i in range(3):
 x=4.20+.48*i
 for s in (-1,1):box('OpenCrateWall',(x,s*.17+3.85,.25),(.43,.033,.33),paint)
 for s in (-1,1):box('OpenCrateEnd',(x+s*.20,3.85,.25),(.033,.32,.33),paint)
 box('OpenCrateBase',(x,3.85,.09),(.43,.36,.048),metal)
 for j in range(3):
  xx=x+(j-1)*.094;rod('BottleBody',(xx,3.86,.108),(xx,3.86,.31),.041,clear);rod('BottleNeck',(xx,3.86,.302),(xx,3.86,.369),.018,clear)
# Shallow shell basket, connected small wheels beneath feet; not empty prop boxes only.
for s in (-1,1):
 rod('ShoppingCartHandleUpright',(3.14+s*.27,4.03,.27),(3.14+s*.31,4.10,1.04),.025,metal)
 for j in range(8):rod('ShoppingCartMeshRail',(3.14+s*.28,3.38,.52+.043*j),(3.14+s*.28,4.04,.52+.043*j),.009,metal)
 for yy in (3.39,4.01):rod('ShoppingCart_Wheel',(3.14+s*.27,yy,.107),(3.14+s*.33,yy,.107),.10,rub)
rod('ShoppingCartHandle',(2.83,4.10,1.04),(3.45,4.10,1.04),.024,metal)
for yy in (3.55,4.57):rod('KickedScooterTire',(6.87,yy,.182),(7.01,yy,.182),.181,rub)
box('KickedScooterFootDeck',(6.94,4.02,.179),(.19,.79,.084),metal)
rod('KickedScooterRake',(6.94,3.53,.22),(7.04,3.60,.99),.03,metal)
rod('KickedScooterGrips',(6.79,3.60,.99),(7.29,3.60,.99),.026,rub)
for x in (4.5,6.28):
 for y in (5.1,6.1):rod('StreetStallPipeUpright',(x,y,0),(x,y,2.15),.038,metal)
mesh('StreetStall_Awning',[(4.47,5.07,2.15),(6.32,5.07,2.12),(6.28,6.1,2.04),(5.62,6.1,1.82),(5.40,6.09,1.89),(4.48,6.10,2.07)],[(0,1,2,3,4,5)],cloth,.012)
box('StreetStall_LootedCounter',(5.41,5.32,.87),(1.77,.49,.10),paint)
DONOR=R/'prop_dumpster_and_bins'
paths=sorted(DONOR.glob('A*.fbx'))
if paths:
 before=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=str(paths[0]))
 for o in set(bpy.data.objects)-before:
  if not o.parent:o.location+=Vector((-.43,5.83,0))

