"""Geometry source. No saving, export, rendering, or project import here."""
import bpy, math
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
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
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=1;s=cu.splines.new('POLY');s.points.add(len(pts)-1)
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


import json,shutil
from mathutils import Matrix
out=Path(__file__).resolve().parent/'candidate_review_r2'
out.mkdir(exist_ok=False)
for im in bpy.data.images:
 p=Path(im.filepath)
 if p.is_file():
  dest=out/p.name;shutil.copyfile(p,dest);im.filepath=str(dest)
S=bpy.context.scene;S.unit_settings.system='METRIC';S.unit_settings.scale_length=1
ends=[]
for i,x0 in enumerate((-3,3)):
 for j in range(4):
  y0=(j-1.5)*.167;z0=5.088;u=1 if i==0 else -1
  tube(f'Pole_{i}_ActualStrainSeat',[(x0,y0,5.043),(x0,y0,z0),(x0+u*.098,y0,z0)],.028,steel)
  tube(f'Pole_{i}_TieLoop',[(x0-u*.05,y0,5.016),(x0-u*.077,y0,5.092),(x0,y0,5.123),(x0+u*.07,y0,5.085)],.010,iron)
  ends.append([x0,y0,z0])
 for dx in (-.131,.131):
  for dy in (-.127,.127):cyl(f'Pole_{i}_AnchorBolt',(x0+dx,dy,.197),.022,.033,steel)
for j in range(3):
 x=2.28+j*.16
 cyl('Service_ConduitCompressionSeal',(x,.91,1.75),.043,.082,ceramic)
 box('Service_ConduitBackRail',(x,1.234,2.31),(.092,.158,1.27),steel)
 for z in (1.86,2.68):box('Service_BackingBolt',(x,1.143,z),(.062,.038,.062),iron)
for x in (2.19,2.72):
 box('Transformer_FlangeToHost',(x,1.333,1.27),(.113,.18,.946),steel)
 for z in (.873,1.67):box('Transformer_CaptiveHostFastener',(x,1.224,z),(.074,.079,.065),iron)
for z in (2.03,2.74):
 box('AC_HostBoltRail',(.28,1.497,z-.192),(.87,.083,.095),steel)
 for x in (-.05,.61):box('AC_HostBoltHead',(x,1.445,z-.193),(.07,.038,.06),iron)
for xx,yy in [(-2.22,1.47),(-2.22,2.19),(-1.40,1.47),(-1.40,2.19)]:
 box('Tank_SeatWithTrimPlate',(xx,yy,.025),(.18,.17,.05),steel)
box('Roof_AntennaFootPlate',(-3.00,1.83,.029),(.30,.25,.058),steel)
# Service routing ends into a wall-seated pullbox, not bare cut pipe.
box('Service_FeedPullbox',(1.43,.976,3.218),(.69,.288,.344),paint)
box('Service_FeedBacking',(1.43,1.278,3.218),(.64,.355,.328),steel)
for x in (1.18,1.70):
 for z in (3.104,3.343):box('Service_SideFlangeFixing',(x,1.434,z),(.065,.147,.067),iron)
for i in range(3):
 x=1.42+i*.16
 box('Service_UsedGasketAndBulkhead',(x,.842,3.210),(.084,.061,.092),dark)
for z in (2.03,2.74):
 x=.85
 box('AC_DrainWallClamp',(x,1.29,z-.46),(.096,.33,.09),steel)
 tube('AC_DrainHoseTail',[(x,1.13,z-.57),(x,1.15,z-.61),(x-.08,1.34,z-.62),(x-.08,1.51,z-.62)],.016,rubber)
cyl('Tank_OverflowDrainReceiver',(-1.06,1.83,.080),.105,.16,steel)
tube('Tank_LastOverflowTail',[(-1.06,1.83,.43),(-1.06,1.83,.10)],.043,steel)

# Donor-first smaller junction housing from original local Poly Haven GLTF, original image maps not retained.
raw=ROOT.parent/'interiors'/'raw'/'power_box_01'/'power_box_01_1k.gltf'
before=set(S.objects);bpy.ops.import_scene.gltf(filepath=str(raw))
donor=[o for o in S.objects if o not in before and o.type=='MESH']
coords=[o.matrix_world@v.co for o in donor for v in o.data.vertices]
lo=[min(p[i] for p in coords) for i in range(3)];hi=[max(p[i] for p in coords) for i in range(3)]
for o in donor:
 old=o.matrix_world.copy();o.parent=None;o.matrix_world=Matrix.Identity(4)
 for v in o.data.vertices:
  p=old@v.co;v.co=[(-.61,1.33,1.46)[i]+(p[i]-(hi[i]+lo[i])/2)*(.43,.29,.47)[i]/(hi[i]-lo[i]) for i in range(3)]
 o.data.materials.clear();o.data.materials.append(paint)
 for f in o.data.polygons:f.material_index=0
 o.name='DonorJunction'
for o in list(S.objects):
 if o not in before and o not in donor:bpy.data.objects.remove(o,do_unlink=True)
rules=[('Pole_0',('Pole_0_',),(-3,0,0),'ground'),('Pole_1',('Pole_1_',),(3,0,0),'ground'),('SagCables',('CableSpan_',),(-3,0,5.088),'paired poles'),('WallConduits',('HangingService','ConduitClamp','Service_'),(2.28,1.31,1.4),'wall'),('TransformerCabinet',('Transformer_',),(2.45,1.42,1.3),'wall'),('TwinAircon',('AC_',),(.28,1.54,2.03),'wall'),('RoofTank',('Tank_',),(-1.81,1.83,0),'ground or roof'),('Antenna',('RoofAntenna','Roof_'),(-3,1.83,0),'ground or roof'),('JunctionDonor',('DonorJunction',),(-.61,1.475,1.46),'wall')]
parts=[]; ledger={}
for group,prefix,anchor,mount in rules:
 obs=[o for o in S.objects if o.name.startswith(prefix)]
 assert obs,group
 for o in obs:
  bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
  if o.type=='CURVE':bpy.ops.object.convert(target='MESH')
  else:
   for md in list(o.modifiers):bpy.ops.object.modifier_apply(modifier=md.name)
  o.data.calc_loop_triangles();nt=len(o.data.loop_triangles)
  if nt>11000:
   md=o.modifiers.new('Module budget','DECIMATE');md.ratio=10600/nt;bpy.ops.object.modifier_apply(modifier=md.name)
 # Preserve physical grouping; split dense modules without altering geometry.
 obs=[o for o in S.objects if o.name.startswith(prefix)]
 chunks=[]; cur=[]; nt=0
 for o in obs:
  o.data.calc_loop_triangles();n=len(o.data.loop_triangles)
  if cur and nt+n>14500:chunks.append(cur);cur=[];nt=0
  cur.append(o);nt+=n
 if cur:chunks.append(cur)
 for k,os in enumerate(chunks,1):
  bpy.ops.object.select_all(action='DESELECT')
  for o in os:o.select_set(True)
  bpy.context.view_layer.objects.active=os[0];bpy.ops.object.join()
  o=bpy.context.object;o.name=group if len(chunks)==1 else f'{group}_{k:02}'
  old=o.matrix_world.copy();o.matrix_world=Matrix.Translation(anchor);inv=o.matrix_world.inverted()
  for v in o.data.vertices:v.co=inv@(old@v.co)
  o.data.calc_loop_triangles();n=len(o.data.loop_triangles);assert n<17000
  bounds=[[fn(v.co[i] for v in o.data.vertices) for i in range(3)] for fn in (min,max)]
  ledger[o.name]={'module':group,'pivot_world_m':anchor,'local_bounds_m':bounds,'triangles':n,'mount':mount,'static_collision_policy':'Cables/conduit/antenna visual only. Author site-specific simplified hull for substantial solid bodies. No colliders supplied.'}
  parts.append(o)
bpy.ops.object.select_all(action='DESELECT')
for o in parts:o.select_set(True)
bpy.context.view_layer.objects.active=parts[0]
bpy.ops.export_scene.fbx(filepath=str(out/'utility_modules.fbx'),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',path_mode='RELATIVE',embed_textures=False)
(out/'manifest.json').write_text(json.dumps({'units':'meters','axis_up':'Z','parts':ledger,'visual_cable_support_centers_m':ends,'span_m':6,'placement':'retain grouped split meshes at common authored anchor and reposition complete group; spans depend on both independent poles; wall modules attach to review host y=1.54; no operational wiring'},indent=2))
# Preview geometry and lighting not exported.
con=mat('Review wet concrete',(.096,.117,.104))
box('Rear host wall',(1.39,1.60,2.41),(4.21,.145,4.82),con)
box('Wet assembly platform',(0,.68,-.11),(10,5,.22),con)
S.render.engine='CYCLES';S.cycles.samples=20;S.cycles.use_denoising=True
S.render.resolution_x=1000;S.render.resolution_y=670;S.render.resolution_percentage=100
w=bpy.data.worlds.new('Cool staging sky');S.world=w;w.use_nodes=True;w.node_tree.nodes.get('Background').inputs[0].default_value=(.29,.36,.33,1);w.node_tree.nodes.get('Background').inputs[1].default_value=.36
l=bpy.data.lights.new('Overcast skylight','AREA');l.energy=1230;l.size=7
o=bpy.data.objects.new('Overcast skylight',l);S.collection.objects.link(o);o.location=(.1,-4.4,8);o.rotation_euler=(Vector((0,0,2))-o.location).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.cameras.new('Review');o=bpy.data.objects.new('Review',cam);S.collection.objects.link(o);S.camera=o
def view(n,p,q,l):
 o.location=p;o.rotation_euler=(Vector(q)-o.location).to_track_quat('-Z','Y').to_euler();cam.lens=l;S.render.filepath=str(out/(n+'.png'));bpy.ops.render.render(write_still=True)
view('preview_01_supported_span',(4.93,-8.6,4.1),(0,.85,2.58),32)
view('preview_02_utility_wall',(3.72,-2.77,2.1),(1.24,1.19,2.10),40)
view('preview_03_strain_eye',(-1.32,-1.68,5.03),(-3,.02,4.99),48)
print('UTILITIES',len(ledger),sum(q['triangles'] for q in ledger.values()),max(q['triangles'] for q in ledger.values()),flush=True)
