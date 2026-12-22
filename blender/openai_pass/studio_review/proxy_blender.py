import math,sys,random,importlib.util
from pathlib import Path
import bpy
from mathutils import Vector,Matrix
ROOT=Path(__file__).resolve().parent
OV=ROOT.parent/"overgrown"
sys.dont_write_bytecode=True
spec=importlib.util.spec_from_file_location("floorfall_overgrown",OV/"generate_overgrown.py")
o=importlib.util.module_from_spec(spec);spec.loader.exec_module(o)
bpy.ops.wm.read_factory_settings(use_empty=True)
o.materials()
s=bpy.context.scene
s.unit_settings.system="METRIC"; s.unit_settings.scale_length=1
s.render.engine="CYCLES"; s.cycles.samples=12; s.cycles.device="CPU"; s.cycles.use_denoising=True
s.cycles.max_bounces=7; s.cycles.volume_bounces=1
s.render.resolution_x=1120;s.render.resolution_y=672;s.render.resolution_percentage=100
s.render.image_settings.file_format="PNG"
s.view_settings.view_transform="AgX"
layout=[
 ("Tenement_SiltCourt",-22,-32,90),("MarketArcade_RootArcade",22,-32,-90),
 ("FabPlant_RailWreck",-22,8,90),("Tenement_ShearedWing",22,8,-90),
 ("CorpTower_RivenCrown",-22,48,90),("MarketArcade_BrokenWalk",22,48,-90)]
count=0
for name,x,y,yaw in layout:
 prev=set(bpy.data.objects)
 assert "FINISHED" in bpy.ops.import_scene.fbx(filepath=str(OV/f"{name}.fbx"),use_custom_normals=True)
 objs=[a for a in bpy.data.objects if a not in prev and a.type=="MESH"]
 assert objs,name
 xf=Matrix.Translation((x,y,.30))@Matrix.Rotation(math.radians(yaw),4,"Z")
 bpy.context.view_layer.update()
 for a in objs:
  a.matrix_world=xf@a.matrix_world
  for j,m in enumerate(a.data.materials):
   n=m.name.split(".")[0] if m else ""
   if n in o.M: a.data.materials[j]=o.M[n]
 count+=len(objs)
print("STREET FBX PROXY",len(layout),"plots",count,"imported mesh chunks",flush=True)
def mat(name,col,rough,metal=0):
 m=bpy.data.materials.new(name);m.use_nodes=True
 p=m.node_tree.nodes.get("Principled BSDF")
 p.inputs["Base Color"].default_value=(*col,1);p.inputs["Roughness"].default_value=rough;p.inputs["Metallic"].default_value=metal
 o.M[name]=m
mat("asphalt",(.065,.076,.061),.43)
mat("curb",(.22,.225,.171),.83)
mat("paintedRoute",(.44,.36,.21),.85)
mat("patch",(.053,.072,.057),.21)
p=o.Ruin("ReviewDressing",9517)
p.o("Ground","asphalt",0,7,-1,118,171,1)
for x in (-31,31):
 p.o("Sidewalk","curb",x,7,0,50,157,.30)
 p.o("Curb","curb",6.3 if x>0 else -6.3,7,0,.56,157,.36)
 for y in range(-64,82,4):
  p.o("Pavement seams","asphalt",8.5 if x>0 else -8.5,y,.3001,4,.066,.015)
for i in range(32):
 x=(1 if i%2 else -1)*p.r.uniform(2.9,6)
 p.o("Wet patches","patch",x,p.r.uniform(-59,78),.012,p.r.uniform(.7,1.5),p.r.uniform(1,4.2),.014,p.r.uniform(-.23,.23))
for y in (-54,-41,-15,2,15,28,55,65):
 for x in (-8.7,8.7):
  p.rubble(x,y,.30,.95,8); p.clump(x,y,.31,.73,19)
for k in range(1,17):p.o("Scaffold stairs","curb",11,-9+k*1.02,0,4.75,1.04,k*.48)
p.o("Scaffold deck","iron",11,12.3,7.25,5,10,.42); p.rail(11,12.3,7.67,4.8,9.6)
for x in (-7.3,7.3):
 p.o("Transfer gantry","concrete",x,22,0,1.25,1.25,7.8)
 p.o("Transit box","iron",x,21.2,6,.44,.55,.95)
p.o("Transfer gantry","concrete",0,22,6.85,15.8,2.4,1.30)
p.derelict_sign(0,0,20.68,6.47,"TRANSFER / 04",5.9)
for j in range(2):
 p.cable((-8,-13+j*17,11),(8,-12+j*17,12),2.6,"iron")
p.build()
r=o.Ruin("Revision_PathMarkers",661)
r.derelict_sign(0,6.6,-5.2,1.95,"STAIRS >",4.4)
r.derelict_sign(0,0,68.8,2.45,"BLOCK 05 / EXIT",7.4)
for y in (-10,-6,3,21,32,54,66):
 r.o("Faded route markers","paintedRoute",4.8 if y<15 else 0,y,.028,.13,1.94,.014)
rules=r.build()
for b in rules:b.hide_render=True
d=bpy.data.cameras.new("Camera"); c=bpy.data.objects.new("Camera",d);s.collection.objects.link(c);s.camera=c
w=bpy.data.worlds.new("Cold green overcast");w.use_nodes=True;s.world=w
w.node_tree.nodes.get("Background").inputs["Color"].default_value=(.34,.43,.34,1)
o.base.light("Diffuse street sky",(-4,-18,74),160000,(.84,.89,.78),106,(0,12,0))
o.base.light("Overcast reflection",(0,84,46),90000,(.76,.84,.75),70,(0,5,0))
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,12,40))
fog=bpy.context.object;fog.scale=(190,225,90)
m=bpy.data.materials.new("Smog");m.use_nodes=True
n=m.node_tree.nodes;n.clear()
out=n.new("ShaderNodeOutputMaterial");v=n.new("ShaderNodeVolumePrincipled")
v.inputs["Color"].default_value=(.48,.59,.46,1);v.inputs["Anisotropy"].default_value=.21
m.node_tree.links.new(v.outputs["Volume"],out.inputs["Volume"]);fog.data.materials.append(m)
def shot(name,at,to,lens,i):
 for b in rules:b.hide_render=i==1
 v.inputs["Density"].default_value=.0072 if i==1 else .0042
 w.node_tree.nodes.get("Background").inputs["Strength"].default_value=.52 if i==1 else .77
 s.view_settings.exposure=-.12 if i==1 else .28
 c.location=at;c.rotation_euler=(Vector(to)-c.location).to_track_quat("-Z","Y").to_euler()
 d.lens=lens;d.clip_end=300
 s.render.filepath=str(ROOT/(name+".png"));bpy.ops.render.render(write_still=True)
shot("BLENDER_A_median",(0,-62,5.4),(0,28,7),29,1)
shot("BLENDER_B_median",(0,-62,5.4),(0,28,7),29,2)
shot("BLENDER_B_rail_yard",(3,9,5.4),(-19,8,8),27,2)
shot("BLENDER_B_scaffold",(11,12.2,12.85),(0,37,8),29,2)

