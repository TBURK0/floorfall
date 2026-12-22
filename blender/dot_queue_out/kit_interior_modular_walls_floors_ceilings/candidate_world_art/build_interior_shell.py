"""Source geometry only: no saving or render/export."""
import bpy, math
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[2]
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def mat(n,folder,stem,tile):
 m=bpy.data.materials.new(n);m.use_nodes=True;m['repeat_m']=tile;ns=m.node_tree.nodes;ll=m.node_tree.links;p=ns.get('Principled BSDF')
 for k,d in (('albedo','Base Color'),('normal_gl','Normal'),('roughness','Roughness')):
  t=ns.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(R/folder/f'{stem}_{k}.png'),check_existing=True);t.image.colorspace_settings.name='sRGB' if k=='albedo' else 'Non-Color'
  if k=='normal_gl':
   q=ns.new('ShaderNodeNormalMap');q.inputs['Strength'].default_value=.70;ll.new(t.outputs['Color'],q.inputs['Color']);ll.new(q.outputs[0],p.inputs[d])
  else:ll.new(t.outputs['Color'],p.inputs[d])
 return m
con=mat('Wet cast concrete','mat_mossy_concrete_wall','mossy_concrete',3)
steel=mat('Corroded structural steel','mat_corroded_steel_plate','corroded_steel_plate',2)
tile=mat('Worn ceramic','mat_stained_ceramic_tile','stained_ceramic_tile',1.2)
panel=mat('Removable composite panel','mat_futuristic_composite_wall_panels','futuristic_composite',2.4)
def finish(o,n,m):
 o.name=n;o.data.materials.append(m); tilem=m['repeat_m'];uv=o.data.uv_layers.active or o.data.uv_layers.new()
 for f in o.data.polygons:
  axis=max(range(3),key=lambda i:abs(f.normal[i]));a,b=[i for i in range(3) if i!=axis]
  for j in f.loop_indices:
   q=o.data.vertices[o.data.loops[j].vertex_index].co;uv.data[j].uv=(q[a]/tilem+.41,q[b]/tilem+.39)
 return o
def box(n,xyz,size,m,be=.009):
 bpy.ops.mesh.primitive_cube_add(size=1,location=xyz);o=bpy.context.object;o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);finish(o,n,m);q=o.modifiers.new('Edge wear radius','BEVEL');q.width=be;q.segments=3;return o
def rod(n,a,b,r,m):
 a,b=Vector(a),Vector(b);bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=r,depth=(b-a).length,location=(a+b)*.5);o=finish(bpy.context.object,n,m);o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o
def marker(n,p):
 o=bpy.data.objects.new(n,None);bpy.context.collection.objects.link(o);o.location=p;o.empty_display_type='CUBE';o.empty_display_size=.07;o['design_marker_only']=True
def slab(n,coords,z,thick,m):
 v=[(x,y,z+zz) for zz in (0,-thick) for x,y in coords];l=len(coords)
 f=[tuple(range(l)),tuple(range(2*l-1,l-1,-1))]+[(i,(i+1)%l,(i+1)%l+l,i+l) for i in range(l)]
 d=bpy.data.meshes.new(n);d.from_pydata(v,[],f);d.update();o=bpy.data.objects.new(n,d);bpy.context.collection.objects.link(o);finish(o,n,m);return o
# 0.25m snap; 3m wall span, 3m height, 0.2m thickness; y=0 wall axis.
for x in (0,3,6,9):
 marker(f'ModuleAnchor_{x}',(x-1.5,0,0))
 for xx in (x-1.45,x+1.45):box('Wall_End_Insert',(xx,0,1.5),(.078,.23,2.96),steel)
box('Full_Wall_Concrete',(0,0,1.5),(3,.20,3),con)
for j in range(3):box('Full_Wall_ServiceFaces',(0,-.122,.52+j*.95),(2.83,.048,.87),panel)
# Door: 1.0 m minimum clear x/z void, no clear opening over 2.2m claimed.
for s in (-1,1):box('Door_Return_Wall',(3+s*.995,0,1.5),(1.01,.20,3),con);box('Door_Steel_Jamb',(3+s*.528,0,1.10),(.056,.256,2.20),steel)
box('Door_Lintel_Concrete',(3,0,2.628),(1,.20,.744),con);box('Door_Steel_Header',(3,0,2.229),(1.112,.256,.058),steel)
marker('ClearDoor_Center_1m_x2p2m',(3,0,1.1))
for s in (-1,1):box('Window_Wall_Return',(6+s*1.13,0,1.5),(.74,.20,3),con);box('Window_Upright',(6+s*.73,0,1.71),(.058,.20,1.35),steel)
box('Window_Real_Sill',(6,-.014,1.013),(1.52,.29,.097),steel)
box('Window_Concrete_Below',(6,0,.481),(1.52,.20,.962),con)
box('Window_Concrete_Above',(6,0,2.705),(1.52,.20,.59),con)
rod('Window_Bent_Mullion',(5.89,0,1.06),(6.02,-.024,2.42),.022,steel)
marker('ClearWindow_Center',(6,0,1.73))
for x,y in ((0,3),(3,3),(6,3)):
 marker('Floor_LowerLeft_GridAnchor',(x-1.5,y-1.5,0))
 slab('Deck_Floor_200mm',[(x-1.5,y-1.5),(x+1.5,y-1.5),(x+1.5,y+1.5),(x-1.5,y+1.5)],0,.20,con)
 for i in range(4):
  for j in range(4):
   if x==3 and (i,j) in ((2,2),(2,3),(3,3)):continue
   box('Ceramic_Inset',(x-1.125+.75*i,y-1.125+.75*j,.018),(.725,.725,.035),tile,.007)
# Fail edge: genuine vertical through opening rather than painted black hole.
edge=[(7.5,1.5),(10.5,1.5),(10.5,2.38),(9.86,2.51),(9.54,3.08),(9.05,2.92),(8.73,3.59),(7.96,3.24),(7.5,3.52)]
slab('CollapsedDeck_ExposedSection',edge,0,.21,con)
for i,(x,y) in enumerate(edge[3:-1]):
 rod('Collapse_Bent_RebarA',(x,y-.09,-.115),(x+.08,y+.24,-.228),.013,steel)
 rod('Collapse_Bent_RebarB',(x+.08,y+.24,-.228),(x+.18,y+.35,-.34),.013,steel)
# Ceiling grid, into structural ceiling above, with unattached faces omitted.
for x in (-1.25,-.625,0,.625,1.25):
 box('Ceiling_Suspended_Tee',(x,5.8,2.69),(.035,2.5,.055),steel)
 for y in (4.96,6.59):
  box('Ceiling_StructuralAnchor',(x,y,3.02),(.118,.118,.032),steel);rod('Ceiling_ThreadedDrop',(x,y,3.02),(x,y,2.71),.008,steel)
for i in range(4):
 for j in range(4):
  if (i,j) in ((1,1),(1,2),(2,2)):continue
  o=box('Ceiling_600mm_Panel',(-.9375+i*.625,4.8625+j*.625,2.702),(.594,.592,.026),panel)
  if (i,j)==(2,1):o.rotation_euler.y=.11
# 3m split-level stair module: 18 rises, 0.27m going, separate removable rails.
for i in range(18):
 y=4.9+.27*i; z=(i+1)/6
 box('Stair_Tread',(4.60,y,z-.05),(1.16,.286,.10),con,.009)
 for s in (-1,1):box('Stair_Tread_Seat',(4.60+s*.48,y,z-.096),(.11,.172,.049),steel)
for s in(-1,1):
 x=4.6+s*.49;rod('Stair_Flight_Stringer',(x,4.76,-.045),(x,9.55,2.93),.084,steel)
 x=4.6+s*.59;rod('Stair_Rail_Handrail',(x,4.76,1.10),(x,9.55,4.04),.036,steel)
 for i in (0,4,8,12,17):rod('Stair_Rail_Stanchion',(x,4.9+.27*i,(i+1)/6),(x,4.9+.27*i,(i+1)/6+.98),.019,steel)
marker('StairBottom_GridAnchor',(4.6,4.75,0));marker('StairTop_GridAnchor',(4.6,9.5,3))

