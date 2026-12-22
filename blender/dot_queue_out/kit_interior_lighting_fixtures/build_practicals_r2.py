"""Blender geometry and material source only; no saving, export or renders."""
import math, bpy
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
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

import json, shutil
out=Path(__file__).resolve().parent/'candidate_review_r2';out.mkdir(exist_ok=True)
for n in ('steel_albedo.png','steel_normal_gl.png','steel_roughness.png'):
 shutil.copyfile(DONOR/n,out/n)
 for im in bpy.data.images:
  if Path(im.filepath).name==n:im.filepath=str(out/n)
s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
def box(n,p,d,m,bev=.006):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.dimensions=d
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);finish(o,n,m)
 md=o.modifiers.new('Small rounded pressed edge','BEVEL');md.width=bev;md.segments=2
 return o
def fuse(obs,name,anchor):
 bpy.ops.object.select_all(action='DESELECT')
 for ob in obs:
  ob.select_set(True)
 bpy.context.view_layer.objects.active=obs[0]
 bpy.ops.object.join();o=bpy.context.object;o.name=name
 old=o.matrix_world.copy();o.matrix_world.translation=anchor;inv=o.matrix_world.inverted()
 for v in o.data.vertices:v.co=inv@(old@v.co)
 return o
entries=[];outputs=[]
for t,x,z,live in [('RailFluor',-1.64,2.55,True),('BareBulb',-.50,2.53,False),('WallSconce',.43,1.82,True),('WorkLamp',1.10,.26,False),('Lantern',1.80,.26,False)]:
 old=set(s.objects);e=pale if live else frost
 if t=='RailFluor':
  box(t+' folded backpan',(x,0,z+.115),(1.17,.28,.102),steel,.012)
  for ax in (-.34,.34):
   box(t+' stepped saddle', (x+ax,0,z+.195),(.112,.211,.076),steel)
   for y in (-.094,.094):cyl(t+' bolt',x+ax,y,z+.227,.013,.012,steel)
  for y in (-.101,.101):
   box(t+' dark deep reflector flange',(x,y,z+.039),(1.142,.047,.108),dark)
  for dx in (-.539,.539):
   box(t+' backed ceramic socket',(x+dx,0,z+.02),(.102,.18,.112),porcelain)
  for y in (-.052,.052):
   beam(t+' tube',(x-.496,y,z),(x+.496,y,z),.020,e if y<0 else frost)
  for i in range(7):
   xx=x-.41+i*.129;beam(t+' spaced protective crossbar',(xx,-.119,z-.051),(xx,.119,z-.051),.008,steel)
 elif t=='WallSconce':
  plate=box(t+' real wall backing',(x,.208,z+.051),(.267,.041,.271),steel)
  for u in (-.091,.091):
   beam(t+' mounting bolt',(x+u,.178,z+.124),(x+u,.232,z+.124),.010,steel)
  beam(t+' angled wall bracket',(x,.188,z+.057),(x,.001,z+.078),.032,steel)
  ball(t+' half globe',x,0,z,(.079,.073,.065),e)
  for off in (-.062,0,.062):beam(t+' guard',(x+off,-.068,z-.060),(x+off,-.068,z+.049),.008,steel)
  box(t+' shallow fitted brow',(x,-.010,z+.062),(.192,.152,.036),steel)
 elif t=='BareBulb':bare(t,x,z,e)
 else:
  guarded(t,x,z,e,False)
  box(t+' seated foot',(x,-.126,.017),(.32,.255,.034),steel)
  if t=='Lantern':
   for xx in (-.087,.087):
    beam(t+' carry link',(x+xx,0,z+.074),(x+xx,0,z+.204),.009,steel)
   beam(t+' original cross handle',(x-.087,0,z+.204),(x+.087,0,z+.204),.011,steel)
  if t=='WorkLamp':
   for dx,dy in [(-.224,-.131),(.19,-.118),(.041,.16)]:
    beam(t+' separately positioned tripod rail',(x,-.04,.19),(x+dx,dy,.025),.012,steel)
   for i in range(5):
    beam(t+' tilted reflector fin',(x-.10,0,z+.032+i*.022),(x+.08,-.071,z+.041+i*.022),.012,steel)
  if t=='Lantern':
   cyl(t+' broad old removable domed cover rim',x,0,z+.123,.123,.039,steel)
   for off in (-.107,.107):beam(t+' thick outer hanging cheek',(x+off,0,z-.06),(x+off,0,z+.169),.015,steel)
 obs=[o for o in s.objects if o not in old and o.type=='MESH']
 lens=[o for o in obs if len(o.data.materials)==1 and o.data.materials[0] in (pale,frost)]
 anchor=Vector((x,.231,z+.051) if t=='WallSconce' else (x,0,z+.229) if t=='RailFluor' else (x,0,z+.354) if t=='BareBulb' else (x,0,0))
 emitter=fuse([o for o in lens if o.data.materials[0]==pale],'Lantern_'+t+'_Emitter',anchor) if live else None
 body=fuse([o for o in obs if not live or o not in lens or (o.name in bpy.data.objects and o.data.materials[0]==frost)],t+'_Housing',anchor)
 outputs.extend([body]+([emitter] if emitter else []))
 entries.append({'id':t,'housing':body.name,'emitter':emitter.name if emitter else None,'enabled':live,'pivot_world_m':list(anchor),'source_world_m':[x,0,z],'source_local_m':list(Vector((x,0,z))-anchor),'pale_rgb_linear':[.71,.59,.34],
 'mount':'wall y-positive' if t=='WallSconce' else 'ceiling plane' if t in ('RailFluor','BareBulb') else 'floor'})
bpy.ops.object.select_all(action='DESELECT')
for o in outputs:o.select_set(True)
bpy.context.view_layer.objects.active=outputs[0]
dg=bpy.context.evaluated_depsgraph_get();counts={}
for o in outputs:
 mm=o.evaluated_get(dg).to_mesh();mm.calc_loop_triangles();counts[o.name]=len(mm.loop_triangles);o.evaluated_get(dg).to_mesh_clear()
assert max(counts.values())<17000
bpy.ops.export_scene.fbx(filepath=str(out/'interior_practicals.fbx'),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',path_mode='RELATIVE',embed_textures=False,add_leaf_bones=False)
(out/'manifest.json').write_text(json.dumps({'units':'meters','axis_up':'Z','modules':entries,'triangles_authored':counts,'runtime_lights':'not exported; place restrained pale light at enabled marker only, no engine setup'},indent=2))
# Review staging starts after export: the only light energy comes from the two visible enabled emitters.
con=mat('Review only concrete',(.12,.133,.119))
box('Review wall',(.12,.285,1.47),(5,.104,3.0),con)
box('Review ceiling',(-1.12,-.16,2.93),(2.46,1.2,.11),con)
box('Review floor',(.08,-.62,-.072),(5,4,.14),con)
s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=True
s.world=bpy.data.worlds.new('No ambient review');s.world.color=(0,0,0)
s.render.resolution_x=980;s.render.resolution_y=662;s.render.resolution_percentage=100
# Useful emitted falloff only from the two visible enabled elements, with no world fill.
for name,p,q,e,size in [('Rail visible tube',(-1.64,0,2.505),(-1.64,-.22,1.1),13,.65),('Sconce visible globe',(.43,-.079,1.815),(.39,.067,.59),11,.19)]:
 l=bpy.data.lights.new(name,'AREA');l.energy=e;l.size=size;l.color=(1,.89,.64)
 o=bpy.data.objects.new(name,l);s.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(q)-o.location).to_track_quat('-Z','Y').to_euler()
# Review supports continue actual mounting planes, not part of export.
box('Review only old overhead rail',(-1.47,.008,2.792),(1.68,.29,.026),con)
for x in (-1.98,-1.30):box('Review only mounting bridge',(x,0,2.83),(.105,.21,.081),con)
box('Review only bare-bulb ceiling anchor',(-.50,0,2.905),(.22,.23,.040),con)
c=bpy.data.cameras.new('Review camera');o=bpy.data.objects.new('Review camera',c);s.collection.objects.link(o);s.camera=o
def view(n,p,q,l):
 o.location=p;o.rotation_euler=(Vector(q)-o.location).to_track_quat('-Z','Y').to_euler();c.lens=l;s.render.filepath=str(out/n);bpy.ops.render.render(write_still=True)
view('preview_01_practical_use.png',(2.00,-3.82,1.36),(-.37,.12,1.43),29)
view('preview_02_wall_mount.png',(-.14,-1.01,1.61),(.43,.05,1.88),43)
view('preview_03_ceiling_socket.png',(-1.56,-1.16,2.08),(-1.55,.02,2.59),34)
print('PRACTICALS',counts,flush=True)
