"""Source geometry only: no saving or render/export."""
import bpy, math, json, shutil
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent;R=D.parents[1]
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def mat(n,folder,stem,tile):
 m=bpy.data.materials.new(n);m.use_nodes=True;m['repeat_m']=tile;ns=m.node_tree.nodes;ll=m.node_tree.links;p=ns.get('Principled BSDF')
 for k,d in (('albedo','Base Color'),('normal_gl','Normal'),('roughness','Roughness')):
  t=ns.new('ShaderNodeTexImage');f=f'{stem}_{k}.png';shutil.copyfile(R/folder/f,D/f);t.image=bpy.data.images.load(str(D/f),check_existing=True);t.image.colorspace_settings.name='sRGB' if k=='albedo' else 'Non-Color'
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
box('Full_Wall_Concrete',(0,0,1.5),(2.98,.20,3),con,0)
for j in range(3):box('Full_Wall_ServiceFaces',(0,-.122,.52+j*.95),(2.83,.048,.87),panel)
# Door: 1.0 m minimum clear x/z void, no clear opening over 2.2m claimed.
for s in (-1,1):box('Door_Return_Wall',(3+s*.995,0,1.5),(.99,.20,3),con,0);box('Door_Steel_Jamb',(3+s*.528,0,1.10),(.056,.256,2.20),steel)
box('Door_Lintel_Concrete',(3,0,2.628),(1,.20,.744),con);box('Door_Steel_Header',(3,0,2.229),(1.112,.256,.058),steel)
marker('ClearDoor_Center_1m_x2p2m',(3,0,1.1))
for s in (-1,1):box('Window_Wall_Return',(6+s*1.125,0,1.5),(.73,.20,3),con,0);box('Window_Upright',(6+s*.73,0,1.71),(.058,.20,1.35),steel)
box('Window_Real_Sill',(6,-.014,1.013),(1.52,.29,.097),steel)
box('Window_Concrete_Below',(6,0,.481),(1.52,.20,.962),con)
box('Window_Concrete_Above',(6,0,2.705),(1.52,.20,.59),con)
rod('Window_Bent_Mullion',(5.89,0,1.035),(6.02,-.024,2.416),.022,steel)
marker('ClearWindow_Center',(6,0,1.73))
for x,y in ((0,3),(3,3),(6,3)):
 marker('Floor_LowerLeft_GridAnchor',(x-1.5,y-1.5,0))
 slab(('Deck_Floor_200mm' if x==0 else 'Deck_Floor_Stripped' if x==3 else 'Deck_Floor_Display'),[(x-1.5,y-1.5),(x+1.5,y-1.5),(x+1.5,y+1.5),(x-1.5,y+1.5)],0,.20,con)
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
marker('StairBottom_GridAnchor',(4.6,4.75,0));marker('StairTop_GridAnchor',(4.6,9.633,3))


# Ceiling hangs from included structural deck and supported span beams.
box('Ceiling_True_Deck',(0,5.75,3.11),(3,3,.2),con,.006)
for y in [4.96,6.59]:
 box('Ceiling_Cross_Bearing_Beam',(0,y,2.952),(3,.14,.115),steel)
for x in [-1.40,1.40]:
 for y in [4.42,7.08]:
  box('Ceiling_Load_Column',(x,y,1.465),(.19,.19,2.93),steel)
  box('Ceiling_Column_Foot',(x,y,.026),(.198,.22,.052),steel)
 box('Ceiling_Perimeter_Girder',(x,5.75,2.935),(.18,2.98,.15),steel)
for x in [-1.31,1.31]:
 box('Ceiling_Edge_Tee',(x,5.8,2.695),(.04,2.5,.065),steel)
for y in [4.53,5.15,5.775,6.4,7.08]:
 box('Ceiling_Transverse_Tee',(0,y,2.688),(2.66,.052,.046),steel)
# Clipped metal cover on a real side of the portal, out of the required opening.
box('Door_Service_Box',(2.14,-.16,1.41),(.18,.13,.29),steel)
rod('Door_Clipped_Conduit',(2.14,-.167,1.55),(2.14,-.167,2.84),.018,steel)
for z in [1.67,2.18,2.71]:box('Door_Conduit_Clip',(2.14,-.133,z),(.062,.06,.046),steel)
for x in [3.72,3.86,4.06]:
 box('Door_Weld_Patch',(x,.107,.28),(.105,.018,.115),steel)
# Panel variant: existing supported wall on the 9m slot, with damaged infill only.
box('Damage_Shared_Wall',(9,0,1.5),(2.98,.20,3),con,0)
for x,z,w,h in [(8.1,.54,.95,.88),(8.24,1.55,1.12,.90),(9.74,.56,.97,.84),(9.82,2.55,.83,.72)]:
 box('Damage_Salvaged_Plate',(x,-.127,z),(w,.051,h),panel)
for x in [8.71,8.91,9.1]:
 rod('Damage_Capped_Conduit',(x,-.149,.38),(x,-.149,2.68),.014,steel)
# Reset each export to its documented local anchor; no preview lights or backdrop in FBX.
box('Wall_Closure_Grouted_Key',(10.9,0,1.5),(.02,.20,3),con,0)
all_mesh=[o for o in bpy.context.scene.objects if o.type=='MESH']
meta=[]
def export(name,org,rule,details):
 os=[o for o in all_mesh if rule(o)]
 assert os,name
 bpy.ops.object.select_all(action='DESELECT');v=Vector(org)
 for o in os:o.location-=v;o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(D/(name+'.fbx')),object_types={'MESH'},use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,path_mode='RELATIVE')
 for o in os:o.location+=v
 meta.append({'file':name+'.fbx','anchor_world_preview':org,**details})
for x,pref in [(0,'Full'),(3,'Door'),(6,'Window'),(9,'Damage')]:
 export(pref.lower()+'_wall',(x-1.5,0,0),lambda o:o.name.startswith(pref) or o.name.startswith('Wall_End_Insert') and abs(o.location.x-x)<1.49,{'end':[3,0,0],'height':3,'grid_m':.25,'structural_end_recess_m':.01,'close_with':'wall_seam_grouted_key.fbx',**({'clear_m':[1,2.20]} if x==3 else {})})
export('wall_seam_grouted_key',(10.9,0,0),lambda o:o.name.startswith('Wall_Closure'),{'width_m':.02,'align_center_to_shared_wall_anchor':True,'one_per_join':True,'fits_two_10mm_structural_recesses':True})
for x,n in [(0,'floor_tile'),(3,'floor_tile_stripped')]:
 export(n,(x-1.5,1.5,0),lambda o:(o.name.startswith('Deck_Floor_200mm' if x==0 else 'Deck_Floor_Stripped') or o.name.startswith('Ceramic_Inset') and abs(o.location.x-x)<1.5),{'footprint_m':[3,3],'structure_top_z':0,'finish_top_z':.0355})
export('collapsed_floor',(7.5,1.5,0),lambda o:o.name.startswith(('CollapsedDeck','Collapse_Bent')),{'footprint_m':[3,3],'warning':'through opening; place safety rail or block route where intended'})
export('supported_ceiling',(-1.5,4.25,0),lambda o:o.name.startswith('Ceiling_'),{'footprint_m':[3,3],'support_datum_z':0,'deck_top_z':3.21})
export('stair_with_rail',(4.6,4.75,0),lambda o:o.name.startswith('Stair_'),{'landing':[0,4.883,3],'going_m':.27,'rises':18,'top_edge_requires_external_landing':True})
# Native presentation gallery: do not export context or preview lights.
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=18;sc.cycles.use_denoising=True
sc.world.color=(.24,.27,.25)
for loc,focus,e in [((1,-4,8),(4,2,1),2000),((10,5,7),(2,4,1),1450)]:
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=e;o.data.size=6;o.rotation_euler=(Vector(focus)-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add();cam=bpy.context.object;sc.camera=cam;cam.data.type='ORTHO';sc.render.resolution_x=1000;sc.render.resolution_y=650;sc.render.resolution_percentage=100
for tag,eye,look,span in [('overview',(14,-15,12),(4.3,3.5,1),17),('close',(6,-9,3.4),(4.2,1,1.4),9)]:
 cam.location=eye;cam.rotation_euler=(Vector(look)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=span
 sc.render.filepath=str(D/('preview_'+tag+'.png'));bpy.ops.render.render(write_still=True)
(D/'manifest.json').write_text(json.dumps({'state':'candidate','scale':'m','axis':'Z up','grid_m':.25,'preview_lights_not_exported':True,'modules':meta},indent=2),encoding='utf-8')
(D/'SOURCE.md').write_text((D.parent/'candidate_world_art'/'SOURCE.md').read_text(encoding='utf-8-sig')+'\nR3 adds a grouted 20 mm wall closure key, one per join, centered at the shared wall anchor. R2 within-footprint footplates; column clearances and assembly checks in QA_REIMPORT.json. Candidate geometry revision: real supported ceiling, service details, worn infill variant, individual anchor-normalized exports with relative texture paths.\n',encoding='utf-8')
bpy.ops.wm.save_as_mainfile(filepath=str(D/'interior_gallery.blend'))



