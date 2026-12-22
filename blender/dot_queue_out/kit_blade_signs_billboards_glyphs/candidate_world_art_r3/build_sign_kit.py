import bpy, math, random
from mathutils import Vector
random.seed(41)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
def mat(name,col,metal=0,em=0):
 m=bpy.data.materials.new(name); m.diffuse_color=(*col,1); m.use_nodes=True
 n=m.node_tree.nodes; p=n.get('Principled BSDF'); p.inputs['Metallic'].default_value=metal; p.inputs['Roughness'].default_value=.61; p.inputs['Emission Color'].default_value=(*col,1); p.inputs['Emission Strength'].default_value=em
 a=n.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value=55; a.inputs['Detail'].default_value=4
 ramp=n.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position=.27; ramp.color_ramp.elements[0].color=(*(v*.4 for v in col),1); ramp.color_ramp.elements[1].position=.78; ramp.color_ramp.elements[1].color=(*col,1)
 l=m.node_tree.links; l.new(a.outputs['Fac'],ramp.inputs[0]); l.new(ramp.outputs[0],p.inputs['Base Color']); b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.27; b.inputs['Distance'].default_value=.009; l.new(a.outputs['Fac'],b.inputs['Height']); l.new(b.outputs[0],p.inputs['Normal']); return m
steel=mat('Dark oxidized folded steel',(.125,.133,.113),.73); oxide=mat('Old oxide',(.21,.105,.065),.38); paint=mat('Faded tin over grime',(.26,.29,.231),.26); glass=mat('Dead frosted polymer',(.25,.223,.155),.05); glow=mat('PALE_YELLOW deliberate',(.62,.50,.27),.05,2.2); black=mat('Failed cell graphite',(.023,.031,.027),.4)
def finish(o,name,m):
 o.name=name; o.data.materials.append(m); return o
def box(name,x,y,z,dx,dy,dz,m,b=.01):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z));o=bpy.context.object; o.dimensions=(dx,dy,dz); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); finish(o,name,m); e=o.modifiers.new('Rolled/chipped edges','BEVEL');e.width=b;e.segments=3; return o
def line(name,a,b,r,m):
 a,b=Vector(a),Vector(b); bpy.ops.mesh.primitive_cylinder_add(vertices=10,radius=r,depth=(b-a).length,location=(a+b)*.5);o=bpy.context.object;o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return finish(o,name,m)
def glyph(prefix,x,y,z,s,m,index):
 proto=[[(0,3),(3,3),(2,2),(2,0)],[(0,1),(1,2),(3,2),(3,0)],[(0,0),(0,2),(2,2),(3,3)],[(0,3),(1,1),(3,1),(3,3)],[(0,1),(3,1),(2,2),(0,3)]][index%5]
 alt=[(0,0),(1,0),(2,1)] if index%2 else [(0,2),(1,1),(1,0)]
 for k,path in enumerate((proto,alt)):
  for i,(a,b) in enumerate(zip(path,path[1:])):
   q=line(prefix+f'_Glyph_{k}_{i}',(x+a[0]*s,y,z+a[1]*s),(x+b[0]*s,y,z+b[1]*s),s*.18,m)
for idx,x in enumerate((-2.3,-.98)):
 tag=['Blade_FullyDark','Blade_PaleYellow'][idx]; h=2.6
 box(tag+'_FoldedCase',x,0,1.82,.57,.16,h,steel,.028)
 for sy in [-1,1]:
  box(tag+'_StampedFace',x,sy*.084,1.82,.48,.023,h-.12,paint,.008)
  for i in range(5):
   glyph(tag,x-.163,sy*.104,.66+i*.445,.095,glow if idx and i in (1,2,4) else glass,i)
  for ax in [-1,1]:
   for zz in (.64,1.18,1.79,2.4,3):
    line(tag+'_FaceRivet',(x+ax*.246,sy*.09,zz),(x+ax*.246,sy*.116,zz),.014,oxide)
 for z in (1.04,2.92):
  box(tag+'_WallPad',x-.50,.17,z,.10,.17,.24,oxide)
  line(tag+'_Arm',(x-.51,.16,z),(x+.14,.07,z),.036,steel)
 line(tag+'_Brace',(x-.52,.16,.83),(x-.10,.047,1.04),.024,oxide)
for x,h in [(1.13,3.01)]:
 T='Sign_Billboard_Dead'
 box(T+'_RearCabinet',x,.2,h/2+.15,1.37,.24,h,steel,.05)
 for i in range(6):
  row=i//2;xx=x+(i%2-.5)*.61;zz=2.6-row*.83
  box(T+'_PanelModule',xx,.058,zz,.561,.075,.78,paint if i==4 else black,.018)
  if i==3:
   for k in range(6):box(T+'_RippedLED',xx,.008,zz+.11*k-.30,.48,.024,.045,oxide,.009)
  if i in (0,2,4): glyph(T,xx-.20,.002,zz-.21,.119,glass,i)
 for xx in (x-.685,x+.685):
  box(T+'_VerticalRail',xx,.056,1.65,.077,.16,3.2,oxide,.016)
for i,x in enumerate((2.56,3.30,4)):
 tag=['Lantern_FullyDark','Lantern_PaleYellow','Lantern_FullyDarkDamaged'][i]
 z=2.45-.2*(i%2)
 line(tag+'_DropHanger',(x,0,z+.22),(x,.07,3.12),.018,steel)
 for zz in (z-.19,z+.19):
  line(tag+'_StampedCollar',(x,0,zz-.02),(x,0,zz+.02),.137,oxide)
 line(tag+'_FrostedSleeve',(x,0,z-.16),(x,0,z+.162),.111,glow if i==1 else glass)
 for k in range(8):
  if i==2 and k in (1,2,3):continue
  a=k*math.tau/8
  line(tag+'_WireGuard',(x+.13*math.cos(a),.13*math.sin(a),z-.2),(x+.13*math.cos(a+.07),.13*math.sin(a+.07),z+.2),.009,steel)
# Build a separate glyph-study plate mesh as a nonemissive sampler.
for i in range(5):
 x=-2.45+i*.31
 box('Glyph_AtlasSampler_Plate',x+.09,.09,.285,.28,.047,.42,paint)
 glyph('Glyph_AtlasSampler',x,-.002,.148,.061,glass,i)


# Mounts are part of export and align against wall plane y=0.32.
for x in (-2.3,-.98):
 for z in (1.04,2.92):
  xx=x-.50
  box('Blade_Bracket_seated_wall_shoe',xx,.298,z,.155,.061,.246,oxide,.012)
  line('Blade_Bracket_shoe_link',(xx,.17,z),(xx,.295,z),.039,steel)
  for zz in (z-.077,z+.077):line('Blade_Anchor_Bolt',(xx,.263,zz),(xx,.319,zz),.024,steel)
for z in (.60,2.76):
 for x in (.66,1.60):
  box('Sign_Billboard_WallFoot',x,.33,z,.114,.093,.176,oxide,.013)
  line('Sign_Billboard_AchorPin',(x,.262,z),(x,.381,z),.027,steel)
for j,x in enumerate((2.56,3.30,4.0)):
 box('Lantern_OverheadMount',x,.07,3.13,.17,.143,.045,steel)
 for xx in (x-.048,x+.048):line('Lantern_OverheadMountBolt',(xx,.07,3.103),(xx,.07,3.164),.015,oxide)
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sign_maps import apply_sign_bindings
apply_sign_bindings(bpy,steel,oxide,paint,black)
