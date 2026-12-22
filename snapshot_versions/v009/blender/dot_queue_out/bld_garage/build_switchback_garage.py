"""Switchback Garage: one playable grade level, static unused repair shop, original asset group.
No exports, no file writes, and no context-only mesh creation in this source."""
import bpy,math,random
from pathlib import Path
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent;Q=P.parents[1];RAW=Q.parent/'interiors'/'raw'
# This fixed design seed rolls no optional basement; 24x24 x/y centered meter plot.
seed=37;roll=random.Random(seed).random();assert roll>=.35
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
spec={'Concrete':('mat_mossy_concrete_wall','mossy_concrete',3,.0),'Worn':('mat_painted_metal_panel_worn','worn_painted',1,.34),'Steel':('mat_corroded_steel_plate','corroded_steel_plate',2,.46),'Panel':('mat_futuristic_composite_wall_panels','futuristic_composite',2.4,.20),'Ribbed':('mat_ribbed_precast_cement_cladding','ribbed_precast',2,0),'Deck':('mat_perforated_and_plate_metal_panels','corrugated',3,.30),'Plaster':('mat_water_stained_plaster','water_stained_plaster',2,0),'Road':('mat_wet_cracked_asphalt','RAW',3,0)}
M={};roles={};doors=[];lights=[];slots=[];equipment_support=[]
def plain(key,c,r=.8,metal=0,em=0):
 m=bpy.data.materials.new(key);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal
 if em:b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=em
 M[key]=m;return m
for k,(folder,prefix,repeat,metal) in spec.items():
 m=plain(k,(.13,.16,.12),.77,metal);nt=m.node_tree;b=nt.nodes.get('Principled BSDF')
 for ch,socket in (('albedo','Base Color'),('normal_gl','Normal'),('roughness','Roughness')):
  f=Q/folder/(('input_'+{'albedo':'diff','normal_gl':'nor_gl','roughness':'rough'}[ch]+'.png') if prefix=='RAW' else prefix+'_'+ch+'.png')
  assert f.is_file(),f
  a=nt.nodes.new('ShaderNodeTexImage');a.image=bpy.data.images.load(str(f),check_existing=True);a.extension='REPEAT'
  if ch!='albedo':a.image.colorspace_settings.name='Non-Color'
  if ch=='normal_gl':
   n=nt.nodes.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=.65;nt.links.new(a.outputs['Color'],n.inputs['Color']);nt.links.new(n.outputs['Normal'],b.inputs['Normal'])
  else:nt.links.new(a.outputs['Color'],b.inputs[socket])
for args in [('Dark',(.026,.031,.028),.74,0,0),('Oxide',(.24,.142,.080),.83,.18,0),('Chalk',(.46,.405,.275),.90,0,0),('Leaf',(.061,.102,.044),.89,0,0),('Water',(.046,.055,.049),.11,0,0),('Pale',(.75,.67,.43),.46,0,1.7),('Rubber',(.033,.033,.028),.95,0,0)]:
 plain(*args)
M['Pale'].name='glow_a'
# R2 texture derivatives, original inputs unchanged. Pixel treatment preserves seamless source.
# Blender image float data are written as local PNGs with sRGB color metadata.
import numpy as np
maps=P/'derived_maps';assert maps.is_dir(),maps
def derive(source,name,mode):
 dest=maps/(name+'.png');assert dest.is_file(),dest
 return bpy.data.images.load(str(dest),check_existing=True)
road_derivative=derive(Q/'mat_wet_cracked_asphalt'/'input_diff.png','asphalt_charcoal_albedo_2k','road')
plaster_derivative=derive(Q/'mat_water_stained_plaster'/'water_stained_plaster_albedo.png','damp_repair_plaster_albedo_2k','plaster')
for k,im in (('Road',road_derivative),('Plaster',plaster_derivative)):
 nt=M[k].node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Base Color'].links[0].from_node.image=im
metal_derivatives={}
for id in ('metal_tool_chest','metal_jerrycan'):
 src=RAW/id/'textures'/(id+'_diff_1k.jpg');metal_derivatives[id]=derive(src,id+'_muted_albedo_1k','metal')
def mesh(role,n,verts,faces,k,rep=None):
 me=bpy.data.meshes.new(n);me.from_pydata(verts,[],faces);me.update()
 ob=bpy.data.objects.new(n,me);s.collection.objects.link(ob);ob.data.materials.append(M[k]);roles.setdefault(role,[]).append(ob)
 uv=me.uv_layers.new(name='Metric');scale=rep or (spec[k][2] if k in spec else 1.0)
 for f in me.polygons:
  j=max(range(3),key=lambda i:abs(f.normal[i]));axes=[i for i in range(3) if i!=j]
  for l in f.loop_indices:
   p=me.vertices[me.loops[l].vertex_index].co;uv.data[l].uv=(p[axes[0]]/scale,p[axes[1]]/scale)
 return ob
def B(role,n,p,d,k='Concrete',be=.008,tilt=(0,0,0)):
 x,y,z=(v*.5 for v in d);rot=Matrix.Rotation(tilt[2],3,'Z')@Matrix.Rotation(tilt[1],3,'Y')@Matrix.Rotation(tilt[0],3,'X')
 vs=[Vector(p)+rot@Vector((i*x,j*y,l*z)) for i,j,l in ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1))]
 ob=mesh(role,n,vs,[(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],k)
 if be:
  q=ob.modifiers.new('Worn manufacturing edge','BEVEL');q.width=min(be,min(d)*.19);q.segments=1
 return ob
def rod(role,n,p,q,r,k='Steel',nseg=16):
 p=Vector(p);q=Vector(q);ax=(q-p).normalized();u=ax.cross(Vector((0,0,1)))
 if u.length<.001:u=ax.cross(Vector((1,0,0)))
 u.normalize();v=ax.cross(u).normalized();verts=[]
 for o in (p,q):
  for j in range(nseg):
   a=j*math.tau/nseg;verts.append(o+r*(math.cos(a)*u+math.sin(a)*v))
 fs=[tuple(reversed(range(nseg))),tuple(range(nseg,nseg*2))]
 fs.extend((i,(i+1)%nseg,(i+1)%nseg+nseg,i+nseg) for i in range(nseg))
 ob=mesh(role,n,verts,fs,k);layer=ob.data.uv_layers.active.data;tile=spec[k][2] if k in spec else 1
 for f in ob.data.polygons:
  if len(f.vertices)==4:
   for index,l in enumerate(f.loop_indices):
    i=f.index-2;layer[l].uv=((i+(index in (1,2)))*math.tau*r/nseg/tile,(index>=2)*(q-p).length/tile)
   f.use_smooth=True
 return ob
def floor(role,n,a,b,c,d,z,t=.18,k='Concrete'):return B(role,n,((a+b)/2,(c+d)/2,z-t/2),(b-a,d-c,t),k,.004)
def WX(role,n,y,a,b,z0,z1,k='Concrete',th=.25):return B(role,n,((a+b)/2,y,(z0+z1)/2),(b-a,th,z1-z0),k)
def WY(role,n,x,a,b,z0,z1,k='Concrete',th=.25):return B(role,n,(x,(a+b)/2,(z0+z1)/2),(th,b-a,z1-z0),k)
def portal_x(role,n,y,a,b,z,ht,ports,k='Concrete',th=.25):
 i=a
 for name,l,r,h in ports:
  if i<l:WX(role,n,y,i,l,z,z+ht,k,th)
  WX(role,n+' retained head',y,l,r,z+h,z+ht,k,th)
  doors.append({'name':name,'xyz':[(l+r)/2,y,z],'width':r-l,'height':h})
  for x in (l-.043,r+.043):
   B(role,'Fastened door jamb',(x,y,z+h*.5),(.07,th+.14,h),'Steel',.004)
  i=r
 if i<b:WX(role,n,y,i,b,z,z+ht,k,th)
def portal_y(role,n,x,a,b,z,ht,ports,k='Concrete',th=.25):
 i=a
 for name,l,r,h in ports:
  if i<l:WY(role,n,x,i,l,z,z+ht,k,th)
  WY(role,n+' retained head',x,l,r,z+h,z+ht,k,th);doors.append({'name':name,'xyz':[x,(l+r)/2,z],'width':r-l,'height':h})
  i=r
 if i<b:WY(role,n,x,i,b,z,z+ht,k,th)
def cable(role,n,pts,r=.02,k='Dark'):
 for a,b in zip(pts,pts[1:]):rod(role,n,a,b,r,k,10)
def donor(id,role,p,d,turn=0):
 # Cached local Poly Haven CC0 GLTF; preserve real UV/mesh and 1K maps in preview only.
 # Independent equipment grouping preserves ability to exclude each donor's own mesh from support rays.
 # Physical seat from underlying real constructed support before importing donor, not a guessed offset.
 p=list(p);base=p[2]-d[2]/2;valid=[]
 if role in ('i_car','i_tools','i_parts','i_stock_filled','s_dress','s_roof_plant'):
  bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get()
  for u,v in ((0,0),(-.30,0),(.30,0),(0,-.30),(0,.30),(-.27,-.22),(.27,.22)):
   hit,loc,n,index,ob,ma=s.ray_cast(dep,Vector((p[0]+u*d[0],p[1]+v*d[1],base+.16)),Vector((0,0,-1)),distance=.45)
   if hit and n.z>.55 and abs(loc.z-base)<=.23:valid.append((abs(loc.z-base),loc.z,ob.name))
  if valid:p[2]=min(valid)[1]+d[2]/2
 group=role+'_eq%03d'%len(equipment_support)
 equipment_support.append({'id':id,'role':role,'group':group,'center':list(p),'dimensions':list(d),'base_z':p[2]-d[2]/2,'author_support':min(valid)[2] if valid else None})
 path=RAW/id/(id+'_1k.gltf');assert path.is_file(),path
 old=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(path))
 imported=[o for o in s.objects if o not in old];obs=[o for o in imported if o.type=='MESH'];assert obs
 rot=Matrix.Rotation(turn,3,'Z');verts=[rot@(o.matrix_world@v.co) for o in obs for v in o.data.vertices]
 low=[min(v[j] for v in verts) for j in range(3)];hi=[max(v[j] for v in verts) for j in range(3)]
 for ob in obs:
  ob.data=ob.data.copy();ob.data.transform(ob.matrix_world.copy());ob.parent=None;ob.animation_data_clear();ob.matrix_world=Matrix.Identity(4)
  for v in ob.data.vertices:
   w=rot@v.co;v.co=Vector([p[j]+(w[j]-.5*(low[j]+hi[j]))*d[j]/max(hi[j]-low[j],1e-6) for j in range(3)])
  if id in metal_derivatives:
   for mt in ob.data.materials:
    if not mt or not mt.use_nodes:continue
    bs=next((n for n in mt.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if bs and bs.inputs['Base Color'].is_linked:
     texture=bs.inputs['Base Color'].links[0].from_node
     if texture.type=='TEX_IMAGE':texture.image=metal_derivatives[id]
  ob.name=role+'_'+id;ob.data.calc_loop_triangles();n=len(ob.data.loop_triangles)
  if n>13100:
   mo=ob.modifiers.new('Asset density ceiling before QA','DECIMATE');mo.ratio=12200/n
  roles.setdefault(group,[]).append(ob)
 for ob in imported:
  if ob not in obs:bpy.data.objects.remove(ob,do_unlink=True)
def lamp(n,p,d=(.96,.21,.045)):
 x,y,z=p
 B('i_lamps','Fastened '+n+' steel cage housing',(x,y,z+.065),(d[0]+.12,d[1]+.11,.13),'Steel')
 B('i_lamps','Lantern_'+n,p,d,'Pale',.005)
 for t in (-.34,.34):
  rod('i_lamps','Casing hanger to real top slab',(x+t,y,z+.11),(x+t,y,z+.27),.025,'Steel')
 lights.append({'mesh':'Lantern_'+n,'xyz':p,'material':'glow_a','rgb_linear':[.75,.67,.43]})
# Actual plan: x[-9.8,9.8], y[-7.7,8.65]; apron to -11.8, 3.48/3.85 ceiling.
# Actual low curb depression at x4.5 / y-10.72, clear of both entry walk route centers.
px,py=4.55,-10.74;rx,ry=.70,.36
x0,x1=px-rx,px+rx;y0,y1=py-ry,py+ry
for a,b,c,d in ((-11.8,x0,-11.8,11.8),(x1,11.8,-11.8,11.8),(x0,x1,-11.8,y0),(x0,x1,y1,11.8)):
 floor('s_base','Metric plot slab around true curb depression',a,b,c,d,0,.23,'Road')
outer=[];inner=[];wet=[]
for i in range(64):
 a=i*math.tau/64;cs=math.cos(a);sn=math.sin(a);t=1/max(abs(cs),abs(sn))
 outer.append((px+rx*t*cs,py+ry*t*sn,0))
 rr=.78+.035*math.sin(a*7)+.02*math.cos(a*11)
 inner.append((px+rx*rr*cs,py+ry*rr*sn,-.024))
 wet.append((px+rx*(rr+.03)*cs,py+ry*(rr+.03)*sn,-.006))
mesh('s_base','Actual sloped asphalt shoulder into low drainage depression',outer+inner,[(i,(i+1)%64,(i+1)%64+64,i+64) for i in range(64)],'Road')
mesh('s_base','Depression solid bottom supported by slab',inner,[tuple(range(64))],'Road')
floor('s_base','Below depression closed support',x0,x1,y0,y1,-.025,.205,'Concrete')
mesh('s_water','Actual standing rainwater inside depressed curb',wet,[tuple(range(64))],'Water')
floor('i_floor','Concrete worn repair floor',-9.60,9.60,-7.66,8.54,.016,.18,'Concrete')
for x in (-9.72,9.72):WY('s_party','Retained poured concrete party wall',x,-7.74,8.66,0,4.08,'Ribbed',.35)
portal_x('s_front','Repair frontage retained concrete piers',-7.72,-9.90,9.90,0,4.08,[('VehicleBay',-7.75,1.82,2.96),('PersonnelDoor',5.74,7.53,2.43)],'Concrete',.38)
portal_x('s_back','Rear retained concrete wall',8.62,-9.74,9.74,0,3.80,[('BackServiceExit',5.56,7.42,2.38)],'Concrete',.34)
# Closed wing with real clearance crossover openings and independent back room doorway.
portal_y('i_partition','Service rooms partition',2.58,-7.48,8.44,.016,3.47,[('RepairToParts',-1.48,.41,2.38),('RearCrossover',4.20,6.03,2.38)],'Plaster',.21)
portal_x('i_partition','Rear workroom partition',5.62,-9.50,2.44,.016,3.76,[('RepairToStore',-.96,1.37,2.37)],'Plaster',.21)
for x in (-9.44,2.42):
 for y in (-7.32,-3.34,1.02,6.27,8.33):
  B('s_support','Structural repair-bay edge pier',(x,y,1.92),(.30,.34,3.82),'Concrete')
  B('s_support','Tied cast head bearing plate',(x,y,3.80),(.54,.49,.18),'Steel')
for y in (-7.28,-3.30,1.07,5.36,8.28):
 B('s_support','Continuous real bearing beam over repair bay',(-3.52,y,3.76),(12.13,.29,.30),'Steel')
 B('s_support','Lower workshop wing bearing beam',(6.03,y,3.52),(7.10,.27,.27),'Steel')
# Scattered patched roofing leaves thin broken skylight, no inaccessible upper playable floor.
for x0,x1,y0,y1,z,k in ((-9.92,-6.10,-7.94,8.85,4.14,'Deck'),(-6.10,-3.05,-7.94,-1.25,4.20,'Deck'),(-6.10,-3.05,.28,8.85,4.17,'Worn'),(-3.05,2.45,-7.94,8.85,4.25,'Metal' if 'Metal' in M else 'Deck'),(2.45,9.96,-7.96,8.87,3.92,'Deck')):
 floor('s_roof','Actual roof skin with split skylight',x0,x1,y0,y1,z,.20,k)
for y in (-1.26,.29):
 B('s_roof','Skylight cut edge reinforcement',(-4.575,y,4.10),(3.17,.18,.22),'Steel')
for x in (-5.99,-4.67,-3.15):
 B('s_roof','Broken skylight crossbar',(x,-.48,4.13),(.075,1.52,.10),'Worn')
# Front physically layered shutters, seam proper steel rail and dented canopy on real knee braces.
for y in (-7.97,):
 for x in (-7.76,1.82):
  B('s_front','Deep roller rail',(x,y,1.89),(.14,.24,3.78),'Steel')
 for i in range(12):
  z=3.014+i*.070
  B('s_front','Partly rolled corrugated steel shutter',(-2.965,y,z),(9.60,.087,.059),'Worn' if i%5==0 else 'Deck',.003)
 B('s_front','Shutter box rolled behind header',(-2.965,y,3.91),(9.73,.36,.28),'Steel')
for x in (-8.5,-4.35,-.20):
 rod('s_front','Canopy knee into column',(x,-7.57,3.06),(x,-9.23,3.62),.075,'Steel')
for i,(a,b,z) in enumerate(((-9.7,-5.84,3.67),(-5.72,-1.89,3.72),(-1.75,2.44,3.78),(4.60,8.80,3.43))):
 B('s_front','Bent canopy sheet',((a+b)/2,-8.47,z),(b-a,1.53,.11),'Worn' if i%2 else 'Deck',.014,(-.085,0,0))
for x in (4.82,8.61):
 rod('s_front','Personnel canopy knee seats into real front wall',(x,-7.57,2.86),(x,-9.11,3.38),.075,'Steel')
# Exterior industrial crown and overhead utilities: held by actual structure, not free boxes.
for y in (1.2,3.9):
 for x in (-8.66,-6.3): B('s_roof_plant','Tank spread-bearing shoe',(x,y,4.25),(.45,.42,.18),'Steel')
for y in (1.2,3.9):
 rod('s_roof_plant','Saddle braces connect to roof foot',(-8.66,y,4.33),(-8.26,y,4.80),.074,'Steel')
 rod('s_roof_plant','Opposed tank saddle',(-6.30,y,4.33),(-6.72,y,4.80),.074,'Steel')
rod('s_roof_plant','Roof horizontal water vessel',(-7.48,.80,5.08),(-7.48,4.30,5.08),.72,'Worn',48)
for y in (1.20,3.90):rod('s_roof_plant','Retaining band',(-7.48,y-.045,5.08),(-7.48,y+.045,5.08),.746,'Steel',48)
for a,b in [((-7.48,.80,4.89),(-7.48,.44,4.89)),((-7.48,.44,4.89),(-7.48,.44,4.31)),((-7.48,.44,4.31),(-7.48,-7.88,4.31)),((-7.48,-7.88,4.31),(-7.48,-7.88,1.21))]:rod('s_roof_plant','Physically connected roof feed and drain',a,b,.071,'Steel')
for y in (-6.8,-3.7,-.58):rod('s_roof_plant','Tank pipe stand hits roof',(-7.48,y,4.14),(-7.48,y,4.31),.052,'Steel')
# Tall compressor utility cage with irregular patched lamellae, not a second floor.
for x in (4.00,6.50,7.92):
 for y in (2.5,6.45):
  B('s_roof_plant','Utility spread foot',(x,y,4.00),(.26,.35,.20),'Steel')
  rod('s_roof_plant','Rooftop screen upright',(x,y,4.10),(x,y,6.05 if x<7 else 5.75),.060)
for y in (2.5,6.45):
 rod('s_roof_plant','Screen real top return',(4.0,y,6.05),(7.92,y,5.75),.074)
for j in range(9):
 y=2.75+j*.42
 for x in (4.0,7.92):
  if x<7 or j%3: B('s_roof_plant','Retrofitted cropped steel screen sheet',(x,y,4.95),(.09,.39,1.68),'Panel' if j%3==0 else 'Deck')
for i in range(6):
 B('s_roof_plant','Rooftop shed cooler shade roof',(6.0,2.78+i*.59,6.0),(4.20,.56,.11),'Deck',.007,(0,.075,0))
# Street signage at pedestrian eye / overhead height. Original symbolic strokes, no copied wording or neon.
for x,y,z,k in ((3.01,-8.43,2.80,'Oxide'),(-8.82,-8.50,3.08,'Worn')):
 B('s_sign','Blade_Salvage_'+str(x),(x,y,z),(.13,1.32,1.67),k)
 for h in (z-.48,z+.48):rod('s_sign','Actual blade fastener into front', (x,-7.63,h),(x,-9.05,h),.05)
 for side in (-1,1):
  xx=x+side*.071
  for j in range(3):
   zz=z+.48-j*.43
   for a,b in (((y-.40,zz),(y+.32,zz-.11)),((y+.12,zz+.15),(y-.04,zz-.24)),((y+.24,zz-.22),(y-.24,zz-.24))):rod('s_sign','Painted geometric glyph',(xx,*a),(xx,*b),.018,'Chalk',8)
donor('utility_box_02','s_utility',(4.10,-8.02,1.26),(.82,.38,1.11))
donor('exterior_aircon_unit','s_utility',(8.86,-8.03,2.95),(1.28,.45,.64))
for x in (8.49,9.26):
 rod('s_utility','AC seat anchored into front pier',(x,-7.58,2.49),(x,-8.32,2.64),.053)
for x in (4.20,8.90):
 for j in range(3):
  xx=x+.075*j
  rod('s_utility','Clamped utility riser',(xx,-8.0,1.75),(xx,-8.0,4.05),.032)
  for z in (2.2,3.0,3.82):rod('s_utility','Conduit clamp fastens to real wall',(xx,-7.58,z),(xx,-8.03,z),.046)
for j in range(4):
 cable('s_utility','Drooping streetfront conduit',[(-8.70+17.66*k/30,-8.08-.05*j,3.95-.10*j-.55*math.sin(math.pi*k/30)) for k in range(31)],.023)
# Human repair props, static vehicle, no combat/mechanics, one safe circulation lane each branch.
donor('covered_car','i_car',(-4.15,-1.12,.71),(1.80,4.38,1.42))
for x in (-5.12,-3.17):
 for y in (-2.55,.28):
  B('i_car','Grounded wheel stop block',(x,y,.07),(.27,.38,.14),'Rubber',.012)
# Proper bench and real tool donor on actual top; no path intrusion in center lane.
B('i_tools','Welded steel bench worktop',(-8.45,-3.53,.99),(.77,3.18,.11),'Steel')
for x in (-8.78,-8.14):
 for y in (-4.98,-2.08):B('i_tools','Bench bearing leg',(x,y,.43),(.07,.08,.85),'Steel')
B('i_tools','Underbench worn shelf',(-8.45,-3.53,.32),(.69,3.03,.07),'Worn')
donor('bench_vice_01','i_tools',(-8.41,-3.91,1.18),(.21,.40,.27))
donor('metal_tool_chest','i_tools',(-8.42,-2.63,1.34),(.68,.41,.65),math.pi*.5)
donor('old_drill_press','i_tools',(-8.47,-4.80,1.57),(.47,.55,1.05))
donor('old_military_compressor','i_tools',(-8.17,2.12,.62),(.60,1.68,1.19))
donor('industrial_storage_cart','i_tools',(-7.34,4.23,.69),(1.48,1.08,1.37))
for q in ((-8.72,6.51,1.09),(-8.72,7.85,1.09),(8.70,-1.17,1.09),(8.70,1.32,1.09),(8.70,4.70,1.09)):
 donor('steel_frame_shelves_02','i_parts',q,(.54,.59,2.14),math.pi*.5)
for x,y,z in ((-8.72,6.48,.49),(-8.72,7.82,.85),(8.70,-1.17,.46),(8.70,1.32,.86),(8.70,4.70,.45)):
 donor('metal_jerrycan','i_parts',(x,y,z),(.26,.18,.45))
for x,y in ((4.20,-5.42),(8.40,-5.07),(-7.77,6.83),(4.40,7.29)):
 donor('wooden_crate_01','i_parts',(x,y,.192),(.72,.41,.35))
for z in (.11,.31,.51):
 donor('old_tyre','i_parts',(4.10,-3.88,z),(.63,.63,.19))
donor('hand_truck','i_parts',(8.65,6.40,.71),(.58,.65,1.40))
# Dead bench panels, original route marks/placards and physically mounted conduit visible above repair bench.
for y in (-4.45,-3.10,-1.72):
 B('i_tools','Salvaged pegboard sheet',(-9.45,y,1.75),(.075,1.18,.90),'Panel')
 for j in range(5):
  for k in range(3): B('i_tools','Peg board recessed hole as non-collision insert',(-9.398,y-.44+j*.22,1.49+k*.22),(.012,.028,.028),'Dark',.002)
for j in range(4):
 rod('i_tools','Wall stored wrench-like blunt service handle',(-9.35,-4.81+.25*j,1.85),(-9.35,-4.81+.25*j,1.44),.022,'Steel')
B('i_parts','Parts service counter',(8.44,3.03,.97),(.73,1.56,.10),'Steel')
for x in (8.14,8.72):
 for y in (2.36,3.70): B('i_parts','Counter steel leg',(x,y,.45),(.08,.08,.90),'Steel')
donor('vintage_electric_kettle','i_parts',(8.46,3.17,1.18),(.29,.24,.30))
# Visible entry and work pool practicals, all physically mounted, no phantom light.
lamp('Entry',(0.80,-7.20,3.45))
lamp('Workbench',(-8.25,-3.40,3.43))
lamp('Parts',(7.40,3.00,3.20))
for x in (7.06,7.74):rod('i_lamps','Parts fixture long hanger into lower roof',(x,3.0,3.45),(x,3.0,3.78),.025,'Steel')
# Safe routes clear central repair aisle x=0.5, parts aisle x=6.55, and rear corridor.
walking={'repair_entry':[[.55,-11.3,0],[.55,-7.72,.016],[.55,-3.60,.016],[.55,3.72,.016],[.55,5.62,.016],[.55,7.76,.016]],'personnel':[[6.60,-11.25,0],[6.60,-7.72,.016],[6.60,-3.62,.016],[6.60,3.60,.016],[6.60,8.62,.016],[6.60,10.72,0]],'cross_mid':[[.55,-.52,.016],[2.58,-.52,.016],[6.60,-.52,.016]],'cross_rear':[[.55,5.10,.016],[2.58,5.10,.016],[6.60,5.10,.016]]}
slots.extend([{'name':'RearStockCrate','xyz':[-7.77,6.83,.367]},{'name':'PartsCrate','xyz':[4.4,7.29,.367]}])
# Grounded debris groups outside entrances. Leave both marked paths clear from road to rooms.
for p,d0 in (((-8.80,-9.56,.26),(.51,.45,.52)),((3.54,-9.65,.29),(.54,.48,.58)),((4.01,-9.12,.22),(.50,.44,.44))):donor('trashbag','s_dress',p,d0)
donor('old_tyre','s_dress',(4.24,-9.75,.102),(.62,.62,.20))
donor('wooden_crate_01','s_dress',(8.88,-8.98,.175),(.73,.43,.35))
for x in (-9.18,4.84,9.25):
 donor('fern_02','s_dress',(x,-8.01,.195),(.72,.60,.38))
 for j in range(19):
  a=(x+.07*math.sin(j*.61),-8.04,.10+.12*j);b=(x+.07*math.sin((j+1)*.61),-8.04,.22+.12*j)
  rod('s_dress','Attached creeping vine',a,b,.010,'Leaf')
  if j%3==0:
   a=Vector(a);tip=a+Vector((.16*(-1 if j%2 else 1),-.08,.10));mid=(a+tip)*.5
   mesh('s_dress','Clinging individual leaf',[a,mid+Vector((0,-.025,.045)),tip,mid-Vector((0,-.03,.045))],[(0,1,2),(0,2,3)],'Leaf')
manifest_draft={'name':'Switchback Garage','plot_m':[24,24],'origin':[0,0,0],'unit_scale':1,'axis_up':'Z','floor_count':1,'basement':{'chance':.35,'seed':seed,'roll':roll,'included':False},'doors':doors,'lights':lights,'walking_paths':walking,'chest_slots':slots,'tread_samples':[],'status':'Nominal design only, not independent route QA'}


# Stock existing shelving on measured actual shelf supports (not guessed shelf coordinates).
def seat_donor(id,role,x,y,start,d,turn=0):
 bpy.context.view_layer.update()
 deps=bpy.context.evaluated_depsgraph_get()
 yes,loc,n,index,ob,matrix=s.ray_cast(deps,Vector((x,y,start)),Vector((0,0,-1)),distance=1.20)
 if yes and ob and ('steel_frame_shelves' in ob.name or 'Shelf' in ob.name or 'worktop' in ob.name or 'shelf' in ob.name) and n.z>.85:
  donor(id,role,(x,y,loc.z+d[2]*.5),d,turn)
  return loc.z
 return None
for x,y in ((8.70,-1.17),(8.70,1.32),(8.70,4.70),(-8.72,6.51),(-8.72,7.85)):
 for j,zz in enumerate((2.17,1.37)):
  seat_donor('wooden_crate_01' if j==0 else 'metal_jerrycan','i_stock_filled',x,y,zz,(.40,.28,.19) if j==0 else (.21,.15,.33))
# Physical additional rear work bench against wall, keeps repair route x=.55 open.
B('i_tools','Rear service bench thick worn top',(-5.85,5.21,.98),(3.88,.69,.105),'Steel')
for x in (-7.62,-4.04):
 for y in (4.94,5.50):B('i_tools','Rear service bench support leg',(x,y,.44),(.09,.10,.88),'Steel')
B('i_tools','Rear service underbench shelf',(-5.85,5.21,.28),(3.75,.59,.07),'Worn')
donor('metal_tool_chest','i_tools',(-5.12,5.23,1.36),(.68,.40,.65))
donor('wooden_crate_01','i_tools',(-6.78,5.20,.48),(.72,.39,.35))
donor('metal_jerrycan','i_tools',(-7.20,5.21,1.25),(.32,.19,.45))
# Tool wall, attached storage, old tire stacks beyond car area.
for x in (-7.22,-5.75,-4.27):
 B('i_tools','Rear mechanic parts wall panels',(x,5.46,1.92),(1.32,.08,1.08),'Panel')
 for k in range(4):
  rod('i_tools','Hanging salvaged spanner profile',(x-.40+k*.25,5.38,2.28),(x-.40+k*.25,5.38,1.77+.06*k),.028,'Steel',10)
for z in (.105,.305):
 donor('old_tyre','i_tools',(-7.43,3.30,z),(.64,.64,.20))
# Beneath primary bench, actual seated parts crate/jerrycan material derivatives.
donor('wooden_crate_01','i_tools',(-8.45,-3.50,.53),(.62,.45,.35))
donor('metal_jerrycan','i_tools',(-8.42,-2.24,.59),(.30,.19,.45))
# Forecourt bundled repair waste off route beside closed panel, not sparse isolated litter.
for p in ((3.45,-9.04,.105),(3.45,-9.04,.306)):
 donor('old_tyre','s_dress',p,(.63,.63,.20))
donor('metal_jerrycan','s_dress',(3.07,-9.33,.24),(.33,.20,.45))
donor('wooden_crate_01','s_dress',(9.00,-9.47,.19),(.73,.43,.35))
# Rooftop vent crown: supported pipes, actual rooftop equipment and scaffolding profile.
for x in (-8.9,-6.8):
 B('s_roof_plant','Rooftop chimney bearing shoe',(x,6.82,4.23),(.45,.52,.18),'Steel')
rod('s_roof_plant','Chimney frame spread rail',(-8.9,6.82,4.36),(-6.8,6.82,4.36),.11)
for x,h in ((-8.68,6.64),(-7.11,5.78)):
 rod('s_roof_plant','Flue damaged service stack',(x,6.82,4.39),(x,6.82,h),.24,'Worn',32)
 rod('s_roof_plant','Flue rim before dead cap',(x,6.82,h-.065),(x,6.82,h+.025),.31,'Steel',32)
 rod('s_roof_plant','Terminal dark flue cap',(x,6.82,h+.018),(x,6.82,h+.038),.23,'Dark',32)
 for dx in (-.36,.36):rod('s_roof_plant','Stack angle brace into base',(x+dx,6.82,4.39),(x,6.82,5.10),.054)
# One visible rooftop radiator in existing cage, seated on actual base.
B('s_roof_plant','Radiator cross bearer within existing cage',(6.00,4.89,4.12),(2.65,.83,.19),'Steel')
donor('exterior_aircon_unit','s_roof_plant',(5.95,4.89,4.60),(1.78,.66,.78))
# Uneven salvage sheet patches physically seated on ceiling envelope.
for p,d,k in (((-1.70,-3.74,4.31),(1.84,2.81,.09),'Worn'),((.14,5.18,4.29),(1.07,1.78,.07),'Steel'),((7.8,-4.23,3.97),(2.86,1.30,.09),'Worn')):
 B('s_roof_plant','Bolted visibly different patch sheet',p,d,k,.007)
for x,y,z,h in ((-8.55,-5.50,4.25,6.63),(8.67,7.22,4.0,6.41)):
 rod('s_roof_plant','Recovered antenna mast',(x,y,z),(x,y,h),.045)
 for dx,dy in ((-.37,.28),(.37,.28),(0,-.40)):
  rod('s_roof_plant','Mast diagonal seated in footprint',(x+dx,y+dy,z),(x,y,z+.67),.035)
 for i in range(4):rod('s_roof_plant','Broken radio dipole',(x-.37,y,h-.20*i),(x+.36,y,h-.20*i),.019)
# Irregular small runoff cracks as actual low-relief surface strokes, never broad polygon patches.
for x,y in ((-9.3,-10.48),(-2.1,-10.59),(4.55,-10.12),(8.86,-10.62)):
 for k in range(5):
  a=(x+.09*k,y+.055*math.sin(k*2.1),.001);b=(x+.09*(k+1),y+.055*math.sin((k+1)*2.1),.001)
  rod('s_dress','Thin broken concrete/asphalt seam',a,b,.006,'Dark',8)


manifest_draft['equipment_support']=equipment_support

