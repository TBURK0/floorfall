"""Geometry source. No saving, export, rendering, or project import here."""
import bpy, math
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
def mat(name,col,metal=0,maps=None):
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=.68;p.inputs['Metallic'].default_value=metal
 if maps:
  folder,prefix,tile=maps;m['tile_m']=tile
  for k in ('albedo','normal_gl','roughness'):
   path=ROOT/folder/f'{prefix}_{k}.png'
   t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(path),check_existing=True);t.image.colorspace_settings.name='sRGB' if k=='albedo' else 'Non-Color'
   if k=='normal_gl':
    nm=n.new('ShaderNodeNormalMap');l.new(t.outputs['Color'],nm.inputs['Color']);l.new(nm.outputs['Normal'],p.inputs['Normal'])
   else:l.new(t.outputs['Color'],p.inputs['Base Color' if k=='albedo' else 'Roughness'])
 return m
steel=mat('Wet pitted steel',(.18,.19,.16),.62,('mat_corroded_steel_plate','corroded_steel_plate',2))
paint=mat('Neutral painted utility sheet',(.20,.23,.20),.28,('mat_painted_metal_panel_worn','worn_painted',1))
rubber=mat('Cracked charcoal jacket',(.028,.032,.027));iron=mat('Oxide scale and grime',(.12,.071,.048),.28)
ceramic=mat('Dull gray ceramic',(.27,.29,.25)); dark=mat('Dead interiors',(.014,.016,.013))
def apply(o,n,m):
 o.name=n;o.data.materials.append(m)
 tile=m.get('tile_m')
 if tile:
  u=o.data.uv_layers.active or o.data.uv_layers.new(name='MetricUV')
  for f in o.data.polygons:
   axis=max(range(3),key=lambda i:abs(f.normal[i]));a,b=[i for i in range(3) if i!=axis]
   for j in f.loop_indices:
    v=o.data.vertices[o.data.loops[j].vertex_index].co;u.data[j].uv=(v[a]/tile+.32,v[b]/tile+.39)
 return o
def box(n,xyz,size,m,bevel=.012):
 bpy.ops.mesh.primitive_cube_add(size=1,location=xyz);o=bpy.context.object;o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);apply(o,n,m);mod=o.modifiers.new('Fold radius','BEVEL');mod.width=bevel;mod.segments=3;return o
def tube(n,pts,r,m):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;s=cu.splines.new('POLY');s.points.add(len(pts)-1)
 for p,v in zip(s.points,pts):p.co=(*v,1)
 o=bpy.data.objects.new(n,cu);bpy.context.collection.objects.link(o);o.data.materials.append(m);return o
def cyl(n,xyz,r,d,m):
 bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=r, depth=d,location=xyz);return apply(bpy.context.object,n,m)
# Pole modules with physical concrete-foot seat, bolted crossarm and dark insulators.
for i,x in enumerate((-3,3)):
 p=f'Pole_{i}'
 cyl(p+'_GalvMast',(x,0,2.75),.103,5.5,steel);box(p+'_Socket',(x,0,.095),(.38,.38,.19),paint)
 box(p+'_Crossarm',(x,0,4.85),(.23,.91,.11),steel)
 for j in range(4):
  y=(j-1.5)*.167
  for k in range(3):cyl(f'{p}_Insulator{j}_{k}',(x,y,4.936+k*.057),.054-k*.006,.048,ceramic)
  tube(p+'_ArmBrace',[(x,0,4.57),(x,y,4.81)],.018,steel)
for i in range(4):
 y=(i-1.5)*.167; sag=(.58,.72,.77,.65)[i]
 pts=[(-3+6*t/32,y+.08*math.sin(math.pi*t/32+i*.2),5.088-sag*4*t/32*(1-t/32)) for t in range(33)]
 # Restore perfect pole attachment even when the span wanders in plan.
 pts[0]=(-3,y,5.088);pts[-1]=(3,y,5.088)
 tube(f'CableSpan_CatenaryLike_{i}',pts,.021 if i<2 else .013,rubber)
for i in range(3):
 x=2.28+i*.16
 tube(f'HangingServiceConduit_{i}',[(x,.91,1.4),(x,.91,3.01),(x-.05,.91,3.13),(x-.18,.91,3.21),(x-.86,.91,3.21)],.028-i*.003,steel)
 for z in (1.78,2.33,2.85):box(f'ConduitClamp_{i}_{z}',(x,.97,z),(.095,.14,.044),iron)
box('Transformer_BoltedCabinet',(2.45,1,1.3),(.79,.56,.89),steel)
box('Transformer_Door',(2.45,.701,1.3),(.73,.07,.81),paint)
for k in range(12):box(f'Transformer_CoolingFin_{k}',(2.03,.98,.93+k*.065),(.18,.45,.039),steel)
for center in ((.28,1.07,2.03),(.28,1.07,2.74)):
 x,y,z=center
 box('AC_Unit',center,(.93,.45,.56),paint);box('AC_Grille_Interior',(x,y-.24,z),(.83,.041,.45),dark)
 for j in range(16):box(f'AC_Louvre_{j}',(x,y-.272,z-.198+j*.0255),(.84,.03,.018),steel,.006)
 for a in (-1,1):
  xx=x+a*.33;box('AC_Bracket',(xx,y+.17,z-.322),(.08,.68,.095),steel)
  tube('AC_Bracket_Gusset',[(xx,y+.39,z-.46),(xx,y-.11,z-.334)],.022,steel)
 tube('AC_Drain',[(x+.40,y+.12,z-.27),(x+.56,y+.07,z-.30),(x+.57,y+.06,z-.57)],.018,rubber)
# Independent tank/roof module on a seated brace stand; its base starts at z=0.
x,y=-1.81,1.83
for dx in (-.41,.41):
 for dy in (-.36,.36):
  box('Tank_Stand_Foot',(x+dx,y+dy,.43),(.075,.075,.86),steel)
  tube('Tank_Stand_Diagonal',[(x+dx,y+dy,.1),(x-dx,y+dy,.81)],.018,iron)
cyl('Tank_Rust_BandedBody',(x,y,1.49),.58,1.30,paint)
for z in (.85,1.11,1.64,2.04):cyl('Tank_Rolled_Band',(x,y,z),.606,.065,steel)
cyl('Tank_Gasket_Lid',(x,y,2.17),.31,.065,steel)
tube('Tank_Overflow',[(x+.48,y,1.85),(x+.72,y,1.85),(x+.75,y,1.74),(x+.75,y,.42)],.045,steel)
cyl('RoofAntenna_SteelMast',(x-1.19,y,1.78),.041,3.56,steel)
for j in range(6):
 z=2.85+j*.113;d=.81-j*.09
 tube(f'RoofAntenna_Element_{j}',[(x-1.19-d,y,z),(x-1.19+d,y,z)],.010,steel)
for xx,yy in ((x-1.76,y+.37),(x-1.52,y-.43),(x-.67,y-.29)):
 tube('RoofAntenna_GuyWire',[(x-1.19,y,2.4),(xx,yy,.09)],.008,rubber);box('Roof_GuyAnchor',(xx,yy,.05),(.16,.14,.10),steel)

