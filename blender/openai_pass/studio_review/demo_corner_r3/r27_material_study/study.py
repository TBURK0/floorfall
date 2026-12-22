from pathlib import Path
import bpy
from mathutils import Vector
p=Path(__file__).resolve().parent
q=next(x for x in p.parents if x.name=='blender')/'dot_queue_out'
bpy.ops.wm.read_factory_settings(use_empty=True)
def material(label,folder,stem,tile,metal=False,stain=False):
 m=bpy.data.materials.new(label);m.use_nodes=True
 tree=m.node_tree;n=tree.nodes;lk=tree.links.new;b=n.get('Principled BSDF')
 coord=n.new('ShaderNodeTexCoord');v=n.new('ShaderNodeVectorMath');v.operation='SCALE';v.inputs[3].default_value=1/tile;lk(coord.outputs['Object'],v.inputs[0])
 def tex(suffix,data=False):
  t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(q/folder/(stem+'_'+suffix+'.png')),check_existing=True)
  if data:t.image.colorspace_settings.name='Non-Color'
  t.projection='BOX';t.projection_blend=.13;lk(v.outputs[0],t.inputs['Vector'])
  return t.outputs['Color']
 col=tex('albedo');rough=tex('roughness',True);normal=tex('normal_gl',True)
 bump=n.new('ShaderNodeNormalMap');lk(normal,bump.inputs['Color']);bump.inputs['Strength'].default_value=.65;lk(bump.outputs['Normal'],b.inputs['Normal'])
 if stain:
  xyz=n.new('ShaderNodeSeparateXYZ');lk(coord.outputs['Object'],xyz.inputs[0]);r=n.new('ShaderNodeMapRange');r.inputs['From Min'].default_value=-.74;r.inputs['From Max'].default_value=.2;lk(xyz.outputs['Z'],r.inputs['Value'])
  noise=n.new('ShaderNodeTexNoise');scale=n.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=(4,1,.5);lk(coord.outputs['Object'],scale.inputs[0]);lk(scale.outputs[0],noise.inputs['Vector'])
  mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';lk(noise.outputs['Fac'],mix.inputs[0]);lk(col,mix.inputs[1]);lk(r.outputs[0],mix.inputs[2]);col=mix.outputs[0]
 lk(col,b.inputs['Base Color']);lk(rough,b.inputs['Roughness'])
 if metal:lk(tex('metalness',True),b.inputs['Metallic'])
 return m
def block(n,d,l,m,edge=.022):
 bpy.ops.mesh.primitive_cube_add(size=1,location=l);o=bpy.context.object;o.name=n;o.dimensions=d;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 v=o.modifiers.new('Rounded contact edges','BEVEL');v.width=edge;v.segments=3;o.modifiers.new('Face normals','WEIGHTED_NORMAL')
 return o
c=material('Mossed cast concrete','mat_mossy_concrete_wall','mossy_concrete',3,stain=True)
s=material('Oxidized sheet','mat_rusted_corrugated_metal','rusted_corrugated_metal',2,metal=True)
a=material('Broken wet asphalt','mat_wet_cracked_asphalt','wet_cracked_asphalt',3)
for n,w,x in [('Left precast',1.7,-1.23),('Right precast',.95,1.62)]:block(n,(w,.32,3.1),(x,0,1.55),c)
block('Recessed steel infill',(2.32,.12,2.52),(.22,.055,1.30),s)
block('Lower concrete sill',(2.38,.42,.16),(.22,-.03,.08),c)
block('Cast lintel',(2.44,.44,.3),(.22,-.02,2.83),c)
for x in [-.88,1.31]:block('Oxidized upright retainer',(.09,.16,2.54),(x,-.04,1.38),s)
block('Recessed drainage apron',(9,8,.2),(0,-1,-.10),a)
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def lamp(n,loc,power,col,size,target):
 d=bpy.data.lights.new(n,'AREA');d.energy=power;d.color=col;d.shape='DISK';d.size=size;o=bpy.data.objects.new(n,d);bpy.context.collection.objects.link(o);o.location=loc;aim(o,target)
lamp('Cool diffuse overcast',(-3,-3,5),650,(.73,.82,1),3,(0,0,1.4));lamp('Pale utility spill',(2,-1,3.1),65,(1,.87,.59),.48,(1,-.2,.7))
bpy.ops.object.camera_add(location=(3.9,-6,2.8));camera=bpy.context.object;aim(camera,(.12,-.02,1.30));camera.data.lens=42
scene=bpy.context.scene;scene.camera=camera;scene.render.engine='CYCLES';scene.cycles.samples=20;scene.cycles.use_denoising=True
scene.render.resolution_x=1000;scene.render.resolution_y=720;scene.render.resolution_percentage=100
scene.world=bpy.data.worlds.new('Muted sky');scene.world.color=(.065,.075,.08)
scene.render.filepath=str(p/'material_study.png')
if '--render-approved' in __import__('sys').argv:
 bpy.ops.render.render(write_still=True)

