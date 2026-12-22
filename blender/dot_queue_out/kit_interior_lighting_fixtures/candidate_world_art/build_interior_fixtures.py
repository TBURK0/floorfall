"""Blender geometry and material source only; no saving, export or renders."""
import math, bpy
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
DONOR=ROOT/'prop_fluorescent_and_pendant_lamp_dead_and_dim'
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def mat(n,c,metal=0,e=0,steel=False):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;nodes=m.node_tree.nodes; p=nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=.59
 p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=e
 if steel:
  for k,fn in [('albedo','steel_albedo.png'),('normal','steel_normal_gl.png'),('roughness','steel_roughness.png')]:
   t=nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(DONOR/fn),check_existing=True);t.image.colorspace_settings.name='sRGB' if k=='albedo' else 'Non-Color'
   if k=='normal':
    bump=nodes.new('ShaderNodeNormalMap');m.node_tree.links.new(t.outputs['Color'],bump.inputs['Color']);m.node_tree.links.new(bump.outputs['Normal'],p.inputs['Normal'])
   else:m.node_tree.links.new(t.outputs['Color'],p.inputs['Base Color' if k=='albedo' else 'Roughness'])
  m['tile_m']=2.0
 return m
steel=mat('Flaked iron guard',(.19,.20,.16),.67,steel=True); dark=mat('Nonemitting soot and carbon',(.028,.027,.020)); porcelain=mat('Aged porcelain',(.28,.275,.221)); frost=mat('Dead frosted intact diffuser',(.245,.221,.15)); pale=mat('Fixture_PaleYellow_Switchable',(.71,.59,.34),e=.82)
def finish(o,n,m):
 o.name=n;o.data.materials.append(m)
 if m==steel:
  u=o.data.uv_layers.active or o.data.uv_layers.new(name='MetricUV')
  for f in o.data.polygons:
   axis=max(range(3),key=lambda i:abs(f.normal[i]));a,b=[i for i in range(3) if i!=axis]
   for j in f.loop_indices:
    v=o.data.vertices[o.data.loops[j].vertex_index].co;u.data[j].uv=(v[a]/2+.35,v[b]/2+.21)
 return o
def cyl(n,x,y,z,r,d,m):
 bpy.ops.mesh.primitive_cylinder_add(vertices=36,radius=r,depth=d,location=(x,y,z));return finish(bpy.context.object,n,m)
def ball(n,x,y,z,s,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=30,ring_count=16,location=(x,y,z));o=bpy.context.object;o.scale=s;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);return finish(o,n,m)
def beam(n,a,b,r,m):
 a,b=Vector(a),Vector(b);o=cyl(n,*((a+b)*.5),r,(b-a).length,m);o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o
def marker(n,at,e):
 o=bpy.data.objects.new(n+'_Marker',None);bpy.context.collection.objects.link(o);o.location=at;o.empty_display_type='ARROWS';o.empty_display_size=.065;o['logical_light_enabled']=e;o['default_color']='pale yellow only';o['metadata_only']=True
def bare(n,x,z,m):
 cyl(n+'_CeilingPlate',x,0,z+.34,.092,.027,steel)
 beam(n+'_Feed',(x,0,z+.32),(x,0,z+.137),.012,dark)
 cyl(n+'_PorcelainSocket',x,0,z+.097,.046,.081,porcelain)
 cyl(n+'_ThreadedSeat',x,0,z+.046,.028,.027,steel)
 ball(n+'_GlassEmitter',x,0,z,(.048,.048,.061),m)
def guarded(n,x,z,m,wall):
 bare(n,x,z,m)
 for zk in (z-.093,z+.061):
  for i in range(10):
   a=i*math.tau/10; b=(i+1)*math.tau/10
   beam(n+'_CageRing',(x+.092*math.cos(a),.092*math.sin(a),zk),(x+.092*math.cos(b),.092*math.sin(b),zk),.006,steel)
 for i in range(8):
  a=i*math.tau/8; cy=.091*math.sin(a);cx=x+.091*math.cos(a)
  beam(n+'_CageGuard',(cx,cy,z-.098),(cx,cy,z+.061),.006,steel)
 if wall:
  plate=cyl(n+'_WallBackplate',x,.217,z+.13,.091,.018,steel);plate.rotation_euler[0]=math.pi/2
  beam(n+'_WallSpigot',(x,.215,z+.13),(x,0,z+.13),.024,steel)
 else:
  beam(n+'_BentStand',(x,0,z+.095),(x,-.18,z-.265),.016,steel)
  beam(n+'_Foot',(x-.17,-.181,z-.266),(x+.17,-.181,z-.266),.017,steel)
for i,(tag,lit) in enumerate((('Dead',False),('WarmRare',True))):
 for j,typ in enumerate(('BareBulb','WorkLamp','Sconce','Lantern')):
  x=j*.82;z=1.23-i*.84;n=f'{typ}_{tag}'
  m=pale if lit and typ in ('BareBulb','WorkLamp') else frost
  if typ=='BareBulb':bare(n,x,z,m)
  else:guarded(n,x,z,m,typ=='Sconce')
  marker(n,(x,0,z),m==pale)
# Verified CC0 source-derived mature fixture variants, imported without editing their source files.
for i,filename in enumerate(('A_dead_pair.blend','B_dim_pale_yellow_pair.blend')):
 with bpy.data.libraries.load(str(DONOR/filename),link=False) as (src,dst): dst.objects=list(src.objects)
 group=bpy.data.collections.new(f'CC0_Fluorescent_Pendant_{i}');bpy.context.scene.collection.children.link(group)
 for o in dst.objects:
  if not o or o.type!='MESH':continue
  group.objects.link(o)
  if not o.parent:o.location.x+=4.0+i*2.4
  # Mark only donor-proven glow material—no mask-driven ghost lighting.
  if i and any('glow_a' in m.name.lower() for m in o.data.materials if m):
   mark=bpy.data.objects.new(o.name+'_EmitterMarker',None);group.objects.link(mark);mark.parent=o;mark['logical_light_enabled']=True;mark['default_color']='pale yellow only';mark['needs_emitter_center_review']=True

