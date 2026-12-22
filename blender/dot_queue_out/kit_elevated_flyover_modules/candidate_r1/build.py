import bpy as b, math as m, random as r, json, os
from mathutils import Vector
r.seed(8); d=os.path.dirname(__file__)
b.ops.object.select_all(action='SELECT'); b.ops.object.delete(use_global=False)
def mat(n,c,rough,metal=0):
 a=b.data.materials.new(n);a.diffuse_color=(*c,1);a.use_nodes=True
 p=a.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 return a
c=mat('Concrete',(.21,.225,.18),.81); s=mat('Rusted_Steel',(.17,.087,.047),.68,.66); a=mat('Wet_Asphalt',(.046,.053,.051),.32); g=mat('Seam_Rubber',(.023,.027,.025),.74); h=mat('Moss',(.054,.093,.028),.89); p=mat('Faded_Road_Paint',(.38,.33,.19),.83)
def box(n,l,z,ma,be=.035):
 b.ops.mesh.primitive_cube_add(size=1,location=l);o=b.context.object;o.name=n;o.dimensions=z;b.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(ma)
 if be:
  mod=o.modifiers.new('Worn arris','BEVEL');mod.width=be;mod.segments=2;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return o
def line(n,A,B,w,t,ma):
 A,B=Vector(A),Vector(B);o=box(n,(A+B)/2,(w,t,(B-A).length),ma,min(w,t)*.16);o.rotation_euler=(B-A).to_track_quat('Z','Y').to_euler();return o
def module(ramp=False):
 dz=2.4 if ramp else 0
 def z(x):return 8+(x/24)*dz
 for i in range(6):
  x=2+4*i
  line('Precast_section',(x-1.98,0,z(x-1.98)-.56),(x+1.98,0,z(x+1.98)-.56),10,1,c)
  line('Wearing_course',(x-1.98,0,z(x-1.98)-.061),(x+1.98,0,z(x+1.98)-.061),9,.122,a)
  for y in [-4.7,4.7]:
   line('Jersey_foot',(x-1.97,y,z(x-1.97)+.17),(x+1.97,y,z(x+1.97)+.17),.55,.34,c)
   line('Jersey_crest',(x-1.96,y,z(x-1.96)+.51),(x+1.96,y,z(x+1.96)+.51),.31,.43,c)
   box('Rail_socket',(x,y,z(x)+.78),(.13,.13,.27),s)
   line('Rail',(x-1.97,y,z(x-1.97)+.92),(x+1.97,y,z(x+1.97)+.92),.095,.095,s)
  line('Faded_lane_mark',(x-.6,0,z(x-.6)+.007),(x+.6,0,z(x+.6)+.007),.08,.015,p)
  for y in [-3.3,-1.1,1.1,3.3]:
   line('Longitudinal_girder',(x-1.995,y,z(x-1.995)-1.27),(x+1.995,y,z(x+1.995)-1.27),.32,.49,s)
   line('Girder_flange',(x-1.995,y,z(x-1.995)-1.55),(x+1.995,y,z(x+1.995)-1.55),.78,.14,s)
 for x in [5,19]:
  box('Pier_cap',(x,0,z(x)-2.12),(2.25,8.5,.78),c,.12)
  for y in [-2.55,2.55]:
   box('Spread_footing',(x,y,.32),(2.8,2.5,.64),c,.10)
   box('Pier_shaft',(x,y,(z(x)-2.5)/2),(1.52,1.57,z(x)-2.5),c,.12)
  for y in [-3.3,-1.1,1.1,3.3]:box('Bearing',(x,y,z(x)-1.67),(.65,.95,.21),g)
 for y in [-3.85,-3.58,3.88]:
  for i in range(12):
   x=i*2; line('Service_run',(x,y,z(x)-1.26),(x+2,y,z(x+2)-1.26),.17,.19,s)
   if not i%2:box('Service_hanger',(x,y,z(x)-1.05),(.19,.30,.52),s)
 for k in range(12):
  x=r.choice([5,19])+r.uniform(-.7,.7);y=r.choice([-4.95,4.95]);l=r.uniform(.55,2.0)
  for j in range(7):
   t=j/7;A=(x+m.sin(t*7+k)*.13,y,z(x)-t*l);B=(x+m.sin((t+1/7)*7+k)*.13,y,z(x)-(t+1/7)*l);line('Root',A,B,.033,.031,h)
 x=10
 for y in [-4.45,4.45]:box('Gantry_stanchion',(x,y,z(x)+2.05),(.23,.23,4.1),s)
 for hh in [4.0,4.65]:line('Gantry_chord',(x,-4.45,z(x)+hh),(x,4.45,z(x)+hh),.17,.17,s)
 for i in range(9):
  y=-4.45+i*.99;line('Gantry_web',(x,y,z(x)+4),(x,y+.99,z(x)+4.65),.095,.095,s)
 box('Sign_Dead_panel',(x-.21,-1.0,z(x)+3.95),(.15,3.5,1.15),g)
 for y in [-2.3,-1.35,-.4,.5]:
  line('Sign_Faded_glyph',(x-.30,y,z(x)+3.7),(x-.30,y+.19,z(x)+4.18),.065,.066,p)
  line('Sign_Faded_branch',(x-.30,y-.12,z(x)+3.90),(x-.30,y+.19,z(x)+3.90),.065,.066,p)
 for x in [3,17]:
  line('Lamp_pole',(x,4.45,z(x)),(x,4.45,z(x)+3.4),.135,.135,s);line('Lamp_arm',(x,4.45,z(x)+3.4),(x,3.55,z(x)+3.75),.105,.105,s);box('Lantern_Unlit_fixture',(x,3.46,z(x)+3.72),(.35,.53,.17),s)
import shutil
def maps(mat,folder,prefix):
 nd=mat.node_tree.nodes; ln=mat.node_tree.links; sh=nd.get('Principled BSDF'); tx=nd.new('ShaderNodeTexCoord')
 for suffix,slot in [('albedo','Base Color'),('roughness','Roughness'),('normal_gl','Normal')]:
  f=prefix+'_'+suffix+'.png';shutil.copyfile(os.path.join(d,'..','..',folder,f),os.path.join(d,f))
  im=nd.new('ShaderNodeTexImage');im.image=b.data.images.load(os.path.join(d,f));ln.new(tx.outputs['UV'],im.inputs['Vector'])
  if suffix!='albedo':im.image.colorspace_settings.name='Non-Color'
  if suffix=='normal_gl':
   n=nd.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=.39;ln.new(im.outputs['Color'],n.inputs['Color']);ln.new(n.outputs[0],sh.inputs[slot])
  else:ln.new(im.outputs['Color'],sh.inputs[slot])
maps(c,'mat_mossy_concrete_wall','mossy_concrete')
maps(a,'mat_wet_cracked_asphalt','wet_cracked_asphalt')
maps(s,'mat_corroded_steel_plate','corroded_steel_plate')
for name,ramp in [('straight',False),('ramp',True)]:
 module(ramp)
 b.ops.export_scene.fbx(filepath=os.path.join(d,'flyover_'+name+'.fbx'),object_types={'MESH'}, axis_forward='-Y',axis_up='Z',apply_unit_scale=True)
 if ramp:break
 b.ops.object.select_all(action='SELECT');b.ops.object.delete(use_global=False)
sc=b.context.scene; sc.render.engine='CYCLES';sc.cycles.samples=20;sc.cycles.use_denoising=True
sc.world.color=(.23,.26,.23)
box('Preview_ground',(12,0,-.16),(95,75,.3),a)
b.ops.object.light_add(type='AREA',location=(0,-13,21));b.context.object.data.energy=2900;b.context.object.data.shape='DISK';b.context.object.data.size=14
b.ops.object.light_add(type='AREA',location=(18,10,16));b.context.object.data.energy=1800;b.context.object.data.size=12
b.ops.object.camera_add();cam=b.context.object;sc.camera=cam;cam.data.lens=42
sc.render.resolution_x=1000;sc.render.resolution_y=625;sc.render.resolution_percentage=100
for tag,eye,focus in [('overview',(-9,-25,19),(11,0,5.7)),('street',(-7,-12,2.2),(13,.8,6.2))]:
 cam.location=eye;cam.rotation_euler=(Vector(focus)-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=os.path.join(d,'preview_'+tag+'.png');b.ops.render.render(write_still=True)
with open(os.path.join(d,'manifest.json'),'w') as f:
 json.dump({'status':'staged_unreviewed','unit':'meter','axis':'Z up, X travel','modules':[{'file':'flyover_straight.fbx','entry':[0,0,8],'exit':[24,0,8]},{'file':'flyover_ramp.fbx','entry':[0,0,8],'exit':[24,0,10.4]}],'width_m':10,'runtime_lights':[],'preview_lighting':'Blender only'},f,indent=2)
with open(os.path.join(d,'SOURCE.md'),'w') as f:
 f.write('Original mesh geometry. Material derivatives copied unmodified from mat_mossy_concrete_wall, mat_wet_cracked_asphalt, mat_corroded_steel_plate; provenance inherited below.\n')
 for folder in ['mat_mossy_concrete_wall','mat_wet_cracked_asphalt','mat_corroded_steel_plate']:
  f.write('\n### '+folder+'\n'+open(os.path.join(d,'..','..',folder,'SOURCE.md'),encoding='utf-8-sig').read())
b.ops.wm.save_as_mainfile(filepath=os.path.join(d,'flyover_ramp.blend'))

