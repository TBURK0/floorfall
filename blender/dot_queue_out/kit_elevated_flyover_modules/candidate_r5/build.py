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
def module(ramp=False,bearing_alt=False,high=False):
 dz=2.4 if ramp else 0
 def z(x):
  if not ramp:return 10.4 if high else 8
  u=max(0,min(23.5,x-.25));q=2.4/21.5
  if u<2:return 8+q*u*u/4
  if u>21.5:return 10.4-q*(23.5-u)*(23.5-u)/4
  return 8+q*(u-1)
 def deck(n,lo,hi,w,offset,depth,ma,cy=0):
  xs=[lo]+sorted(x for x in set([.25,2.25,21.75,23.75]+[j/2 for j in range(1,48)]) if lo<x<hi)+[hi]
  V=[(x,y+cy,z(x)+offset+v) for x in xs for y,v in [(-w/2,0),(w/2,0),(w/2,-depth),(-w/2,-depth)]]
  F=[(3,2,1,0)]+[tuple([4*i+j,4*i+(j+1)%4,4*(i+1)+(j+1)%4,4*(i+1)+j]) for i in range(len(xs)-1) for j in range(4)]+[tuple(4*(len(xs)-1)+j for j in range(4))]
  F=[tuple(reversed(k)) for k in F]
  me=b.data.meshes.new(n);me.from_pydata(V,[],F);me.update()
  ob=b.data.objects.new(n,me);b.context.collection.objects.link(ob);ob.data.materials.append(ma)
  uv=me.uv_layers.new()
  for poly in me.polygons:
   for li in poly.loop_indices:
    v=me.vertices[me.loops[li].vertex_index].co
    uv.data[li].uv=(v.x/4,(v.y if abs(poly.normal.z)>.5 else v.z)/4)
 for i in range(6):
  x=2+4*i
  lo=0 if i==0 else x-1.98;hi=24 if i==5 else x+1.98
  deck('Precast_section',lo,hi,10,-.122,.94,c)
  deck('Wearing_course',.05 if i==0 else lo,23.95 if i==5 else hi,9,0,.122,a)
  if i<5:
   deck('Flush_expansion_joint',hi,hi+.04,9,0,.122,g)
   deck('Expansion_joint_backer',hi,hi+.04,10,-.122,.15,s)
  for y in [-4.7,4.7]:
   deck('Jersey_foot',lo,hi,.55,.34,.34,c,y)
   deck('Jersey_crest',lo,hi,.31,.725,.43,c,y)
   deck('Rail',lo,hi,.095,.9675,.095,s,y)
   box('Rail_socket',(x,y,z(x)+.78),(.13,.13,.27),s)
  line('Faded_lane_mark',(x-.6,0,z(x-.6)+.007),(x+.6,0,z(x+.6)+.007),.08,.015,p)
  for y in [-3.3,-1.1,1.1,3.3]:
   deck('Longitudinal_girder',i*4,(i+1)*4,.32,-1.025,.49,s,y)
   deck('Girder_flange',i*4,(i+1)*4,.78,-1.48,.14,s,y)
 for x in [5,19]:
  box('Pier_cap',(x,0,z(x)-2.12),(2.25,8.5,.78),c,.12)
  for y in [-2.55,2.55]:
   box('Spread_footing',(x,y,.32),(2.8,2.5,.64),c,.10)
   box('Pier_shaft',(x,y,(z(x)-2.5)/2),(1.52,1.57,z(x)-2.5),c,.12)
  for y in [-3.3,-1.1,1.1,3.3]:
   if bearing_alt and x==5:
    box('Alternate_Bearing_Lower_Plate',(x,y,z(x)-1.745),(.65,.95,.060),s)
    box('Alternate_Bearing_Elastomer',(x,y,z(x)-1.67),(.56,.86,.090),g)
    box('Alternate_Bearing_Upper_Plate',(x,y,z(x)-1.595),(.65,.95,.060),s)
   else:box('Bearing',(x,y,z(x)-1.67),(.65,.95,.21),g)
 for y in [-3.85,-3.58,3.88]:
  for i in range(12):
   x=i*2
   if (y < -3.8 and i>=9) or (y>0 and i<3): continue
   line('Service_run',(x,y,z(x)-1.26),(x+2,y,z(x+2)-1.26),.17,.19,s)
   if not i%2:box('Service_hanger',(x,y,z(x)-1.05),(.19,.30,.52),s)
 for k in range(12):
  x=r.choice([5,19])+r.uniform(-.7,.7);y=r.choice([-4.95,4.95]);l=r.uniform(.55,2.0)
  for j in range(7):
   t=j/7;A=(x+m.sin(t*7+k)*.13,y,z(x)-t*l);B=(x+m.sin((t+1/7)*7+k)*.13,y,z(x)-(t+1/7)*l);line('Root',A,B,.033,.031,h)
 wet=mat('Joint_Runoff',(.078,.095,.061),.5)
 for k,(x,y,L) in enumerate([(4.13,-4.96,2.3),(18.8,-4.96,1.8),(8.04,4.96,.65)]):
  sg=1 if y>0 else -1
  line('Drain_outfall',(x,y,z(x)-.16),(x,y+sg*.28,z(x)-.38),.14,.14,s)
  for w in range(5):
   xx=x+(w-2)*.055;line('Drain_runoff',(xx,y,z(x)-.38),(xx+.04,y,z(x)-.4-r.uniform(.14,.55)),r.uniform(.018,.052),.015,wet)
  for j in range(5 if k<2 else 2):
   sx=x+r.uniform(-.27,.27);zz=z(x)-.34
   for i in range(8):
    t=i/8;q=(i+1)/8;A=(sx+m.sin(j+t*4)*.19,y+sg*.11,zz-L*t);B=(sx+m.sin(j+q*4)*.19,y+sg*.11,zz-L*q);line('Rooted_stem',A,B,.036,.032,h)
    if r.random()<.86:
     o=box('Rooted_leaf',B,(r.uniform(.12,.29),.022,r.uniform(.13,.27)),h,.009);o.rotation_euler.y=r.uniform(-1,1)
 for x,y in [(4,-3.85),(8,3.88),(16,-3.58),(20,-3.85)]:
  box('Service_splice',(x,y,z(x)-1.28),(.23,.29,.31),s)
  for i in [-.16,.16]:box('Crosshead_clamp',(x+i,y,z(x)-1.26),(.075,.33,.34),g)
 for x in [5,19]:
  for y in [-2.55,2.55]:
   for i in range(6 if x==5 else 3):
    xx=x+r.uniform(-.65,.65);yy=y-.791
    line('Pier_cap_runoff',(xx,yy,z(x)-2.51),(xx+r.uniform(-.07,.07),yy,z(x)-2.56-r.uniform(.7,2.7)),r.uniform(.024,.078),.013,wet)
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
for name,ramp in [('straight',False),('straight_bearing_alt',False),('high_landing',False),('ramp',True)]:
 r.seed(8);module(ramp,name=='straight_bearing_alt',name=='high_landing')
 b.ops.export_scene.fbx(filepath=os.path.join(d,'flyover_'+name+'.fbx'),object_types={'MESH'}, axis_forward='-Y',axis_up='Z',apply_unit_scale=True)
 if ramp:break
 if name=='straight':
  bpy_sel=list(b.context.selected_objects)
  ins=box('Portal_Seam_Insert',(0,0,-.061),(.10,9,.122),g,0)
  b.ops.export_scene.fbx(filepath=os.path.join(d,'flyover_portal_seam_insert.fbx'),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',apply_unit_scale=True)
 b.ops.object.select_all(action='SELECT');b.ops.object.delete(use_global=False)
sc=b.context.scene; sc.render.engine='CYCLES';sc.cycles.samples=20;sc.cycles.use_denoising=True
sc.world.color=(.23,.26,.23)
box('Preview_ground',(12,0,-.16),(95,75,.3),a)
b.ops.object.light_add(type='AREA',location=(0,-13,21));b.context.object.data.energy=2900;b.context.object.data.shape='DISK';b.context.object.data.size=14
b.ops.object.light_add(type='AREA',location=(18,10,16));b.context.object.data.energy=1800;b.context.object.data.size=12
bg=mat('Context_concrete',(.105,.125,.116),.81)
for side in [-1,1]:
 for j in range(5):
  x=-5+8.5*j;y=side*(10.3+.6*(j%2));H=11+(j*3+side)%8
  box('Preview_Canyon_building',(x,y+side*2,H/2),(8.45,4,H),bg,.12)
  for level in range(1,int(H/2.5)):
   zz=level*2.5
   box('Preview_Canyon_seam',(x,y-side*.14,zz),(8.35,.3,.27),c)
   for k in range(4):
    xx=x-3+k*2;box('Preview_Canyon_recess',(xx,y-side*.04,zz+1.03),(1.24,.08,1.28),g)
  box('Preview_Canyon_walk',(x,y-side*.88,.17),(8.44,1.75,.34),c)
b.ops.object.light_add(type='AREA',location=(8,-8,5));fill=b.context.object;fill.data.energy=1150;fill.data.size=8;fill.rotation_euler=(Vector((13,1,6))-fill.location).to_track_quat('-Z','Y').to_euler()
b.ops.object.camera_add();cam=b.context.object;sc.camera=cam;cam.data.lens=42
sc.render.resolution_x=1000;sc.render.resolution_y=625;sc.render.resolution_percentage=100
for tag,eye,focus in [('overview',(-9,-25,19),(11,0,5.7)),('street',(-11,-7.8,2.2),(15,0,4.7))]:
 for o in sc.objects:
  if o.name.startswith('Preview_Canyon'):o.hide_render=(tag=='overview')
 cam.location=eye;cam.rotation_euler=(Vector(focus)-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=os.path.join(d,'preview_'+tag+'.png');b.ops.render.render(write_still=True)
with open(os.path.join(d,'manifest.json'),'w') as f:
 json.dump({'status':'staged_unreviewed','unit':'meter','axis':'Z up, X travel','modules':[{'file':'flyover_straight.fbx','entry':[0,0,8],'exit':[24,0,8],'entry_normal':[-1,0,0],'exit_normal':[1,0,0]},{'file':'flyover_straight_bearing_alt.fbx','entry':[0,0,8],'exit':[24,0,8],'entry_normal':[-1,0,0],'exit_normal':[1,0,0]},{'file':'flyover_high_landing.fbx','entry':[0,0,10.4],'exit':[24,0,10.4],'entry_normal':[-1,0,0],'exit_normal':[1,0,0],'footing_z_m':0},{'file':'flyover_ramp.fbx','entry':[0,0,8],'exit':[24,0,10.4],'entry_normal':[-1,0,0],'exit_normal':[1,0,0],'grade_at_portals':0.0,'max_grade':2.4/21.5,'rise_m':2.4,'transition_m_each':2.0,'horizontal_landing_m_each':0.25,'closed_portals_x_m':[0,24],'join_test':'not run'}],'width_m':10,'portal_seam_insert':{'file':'flyover_portal_seam_insert.fbx','width_m':9,'length_m':.10,'align_top_to_portal':True,'one_per_join':True,'skin_recess_each_m':.05},'runtime_lights':[],'preview_lighting':'Blender only'},f,indent=2)
with open(os.path.join(d,'SOURCE.md'),'w') as f:
 f.write('Original mesh geometry. Material derivatives copied unmodified from mat_mossy_concrete_wall, mat_wet_cracked_asphalt, mat_corroded_steel_plate; provenance inherited below.\n')
 for folder in ['mat_mossy_concrete_wall','mat_wet_cracked_asphalt','mat_corroded_steel_plate']:
  f.write('\n### '+folder+'\n'+open(os.path.join(d,'..','..',folder,'SOURCE.md'),encoding='utf-8-sig').read())
b.ops.wm.save_as_mainfile(filepath=os.path.join(d,'flyover_ramp.blend'))





