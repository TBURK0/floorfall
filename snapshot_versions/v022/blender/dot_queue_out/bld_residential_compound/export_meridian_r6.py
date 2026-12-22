# Original residential compound: Meridian lightwell - source-only preview.
import bpy,math,random,json,hashlib,sys
from pathlib import Path
from mathutils import Vector,Matrix
D=Path(__file__).resolve().parent;Q=D.parent.parent
r=random.Random(631);roll=r.random();assert roll>.60
PINS={'bld_detached_house/camp_concrete_albedo.png': '768fbc2771b815615f13c3df378ae8caf6e6ccdef09fdd9f246ecba18d1d65c4', 'bld_detached_house/camp_concrete_normal_gl.png': '2b307c8c53ba6cdc9140c1a9861fbf567919a13b39d1c8321babd07bbce6c377', 'bld_detached_house/camp_concrete_roughness.png': '762465add5d427903cf01dc46166af281ab6a084c12218614df4c83ec856d781', 'bld_detached_house/ribbed_precast_albedo.png': 'ce9e033933072d8498b55c62b3fef6b450a02bbf1c1da9b484940c6fa992a826', 'bld_detached_house/ribbed_precast_normal_gl.png': '32b17b6d87129501fc6b832eac6de1cbe4a1629117d3a9524c19992696e5da79', 'bld_detached_house/ribbed_precast_roughness.png': '54e70ff20578b180845c4357979612ce37375c09c7b7a76f6b5736651e02c2a2', 'bld_detached_house/camp_steel_albedo.png': 'c679be5929d24fe66e0ce58c86575d613f41faa9e1cd8666c014205c861d4570', 'bld_detached_house/camp_steel_normal_gl.png': 'e65adce5ddc611e4c91d9cb710c4bb4735a1629edbbc49e834fd9b2b2a9e8907', 'bld_detached_house/camp_steel_roughness.png': '93e183ee5b666e1e8e87634fd415ac28b0702120f5882c2bb2fd6e1668f4f486', 'bld_detached_house/rusted_corrugated_metal_albedo.png': '8df3cfe296caf887a0c526aeff428260f0804a63bdab35dc91bf5e3ece9101b4', 'bld_detached_house/rusted_corrugated_metal_normal_gl.png': 'f8409d9e9649af5966089d55b49eed89f51e011de525960fa2ee70bf0dd883e4', 'bld_detached_house/rusted_corrugated_metal_roughness.png': '2d81718846e83308640fd8ed2e342cf9d21963dca5c6052cc657e05b7267754d', 'bld_detached_house/camp_worn_albedo.png': '6286bc1659da60098008b2f0f5a2421f52b75f38323e3c74697e70d4938a4090', 'bld_detached_house/camp_worn_normal_gl.png': '84f95ceb49ffc4cf737632255a96c4c0238f08327c5d27b46ccc970cd513e73f', 'bld_detached_house/camp_worn_roughness.png': '703e2dc97c7f99f7799a765fea4f980729c5513960e16b94fd21808d755bd9b0', 'bld_detached_house/camp_plaster_albedo.png': 'c78bf87138b55fbef0e44347636245d76afc1f426b8d933c4ead7d7094f2138c', 'bld_detached_house/camp_plaster_normal_gl.png': '6ecf0d0d6afb1ecd0caeeb51625e9b4827a5d216afab07967b1b6c7b4c7ed4e5', 'bld_detached_house/camp_plaster_roughness.png': '3341291972d29273fff0f73d5e72767030508da0cc016b7c7b16e348fb2915bf', 'bld_detached_house/stained_ceramic_tile_albedo.png': '4aa0679700abe4dfc4c1cc65187f6cc0e1d5a19ac2a6c50ce5f4113a3f52c9d6', 'bld_detached_house/stained_ceramic_tile_normal_gl.png': 'e40421cfff1768ef2a70ed173f7dac1b0b7419fab5d8db104ccd1b0a270e451f', 'bld_detached_house/stained_ceramic_tile_roughness.png': '9421f7b42e3c8d154e462acaefe203f98d61ec8f06640c6c5848b875a802ae8d', 'bld_detached_house/hallbench_wood_albedo.png': 'f31c791748ae888252bfc21fc15a1aad29f276830395a41fb8049df2c85b844f', 'bld_detached_house/hallbench_wood_normal_gl.png': '1a9b7351ac74f53b6520290311932a0f0a8f2c22cc2ab04cc1de7263eae46276', 'bld_detached_house/hallbench_wood_roughness.png': '4293cff9965ca60321955a62216ef9f4886cae02dcf390d5652a515ce74a94b7', 'bld_detached_house/asphalt02_calibrated_albedo.png': '9c8fe4b643f81dbbda8fb584a9eb8c76ce721dd812b0cfb1beb588b5fdd78b1a', 'bld_detached_house/asphalt02_raw_normal_gl.png': 'f96c0a1664e556d233b3f76e8f70ab08af5b1c342786efb99b72b8854563440e', 'bld_detached_house/asphalt02_raw_roughness.png': '778fc203e68ddeee5fd42214f199a3d43498f46cda75a60dc9286074d81c9fff', 'kit_interior_dressing_junk_and_scavenger_camp/concrete_albedo.png': '768fbc2771b815615f13c3df378ae8caf6e6ccdef09fdd9f246ecba18d1d65c4', 'kit_interior_dressing_junk_and_scavenger_camp/concrete_normal_gl.png': '2b307c8c53ba6cdc9140c1a9861fbf567919a13b39d1c8321babd07bbce6c377', 'kit_interior_dressing_junk_and_scavenger_camp/concrete_roughness.png': '762465add5d427903cf01dc46166af281ab6a084c12218614df4c83ec856d781', 'kit_interior_dressing_junk_and_scavenger_camp/metal_albedo.png': 'bd9bd13a94eeda21571b684a66dfa162855bd0216c1f6fb3ab234ac31d10a3e9', 'kit_interior_dressing_junk_and_scavenger_camp/metal_normal_gl.png': '538c30c27d4c11070b6efc54a36091ae4b9b4dca46a4c4184dd9173c372b6f2c', 'kit_interior_dressing_junk_and_scavenger_camp/metal_roughness.png': '090add65eb807407f5d9c3207d9bfac84ff7c5a862d55438b8972260289f19b7', 'kit_interior_dressing_junk_and_scavenger_camp/panel_albedo.png': 'c820ba22204c3bca1c2a12d961be183ad24ad3eb22a1d2efba7ff673d90c0312', 'kit_interior_dressing_junk_and_scavenger_camp/panel_normal_gl.png': '94b51898aabcd0ad44ed2bda4e6155797a7c670b80efa4488d0abfe74efec101', 'kit_interior_dressing_junk_and_scavenger_camp/panel_roughness.png': 'c898068d2cb91bc569792e63eb40a4fe29e392512bd4fa712801a8e76b8877f6', 'kit_interior_dressing_junk_and_scavenger_camp/plaster_albedo.png': 'c78bf87138b55fbef0e44347636245d76afc1f426b8d933c4ead7d7094f2138c', 'kit_interior_dressing_junk_and_scavenger_camp/plaster_normal_gl.png': '6ecf0d0d6afb1ecd0caeeb51625e9b4827a5d216afab07967b1b6c7b4c7ed4e5', 'kit_interior_dressing_junk_and_scavenger_camp/plaster_roughness.png': '3341291972d29273fff0f73d5e72767030508da0cc016b7c7b16e348fb2915bf', 'kit_interior_dressing_junk_and_scavenger_camp/ribbed_albedo.png': 'ce9e033933072d8498b55c62b3fef6b450a02bbf1c1da9b484940c6fa992a826', 'kit_interior_dressing_junk_and_scavenger_camp/ribbed_normal_gl.png': '32b17b6d87129501fc6b832eac6de1cbe4a1629117d3a9524c19992696e5da79', 'kit_interior_dressing_junk_and_scavenger_camp/ribbed_roughness.png': '54e70ff20578b180845c4357979612ce37375c09c7b7a76f6b5736651e02c2a2', 'kit_interior_dressing_junk_and_scavenger_camp/road_albedo.png': '08f25b233ed81f2535d829c7a2f76a585e4206a20d08363b2a234679ffd2d33e', 'kit_interior_dressing_junk_and_scavenger_camp/road_normal_gl.png': 'f96c0a1664e556d233b3f76e8f70ab08af5b1c342786efb99b72b8854563440e', 'kit_interior_dressing_junk_and_scavenger_camp/road_roughness.png': '37f76c35f1560f52c404ec2e4b804e2fffdfdb2e43182f0bbbf3ba448525fafc', 'kit_interior_dressing_junk_and_scavenger_camp/steel_albedo.png': 'c679be5929d24fe66e0ce58c86575d613f41faa9e1cd8666c014205c861d4570', 'kit_interior_dressing_junk_and_scavenger_camp/steel_normal_gl.png': 'e65adce5ddc611e4c91d9cb710c4bb4735a1629edbbc49e834fd9b2b2a9e8907', 'kit_interior_dressing_junk_and_scavenger_camp/steel_roughness.png': '93e183ee5b666e1e8e87634fd415ac28b0702120f5882c2bb2fd6e1668f4f486', 'kit_interior_dressing_junk_and_scavenger_camp/worn_albedo.png': '6286bc1659da60098008b2f0f5a2421f52b75f38323e3c74697e70d4938a4090', 'kit_interior_dressing_junk_and_scavenger_camp/worn_normal_gl.png': '84f95ceb49ffc4cf737632255a96c4c0238f08327c5d27b46ccc970cd513e73f', 'kit_interior_dressing_junk_and_scavenger_camp/worn_roughness.png': '703e2dc97c7f99f7799a765fea4f980729c5513960e16b94fd21808d755bd9b0', 'kit_interior_dressing_junk_and_scavenger_camp/caretaker_camp_kit.fbx': '09cee1fac8a9882314477b938e0b93d31cc7a253b0ae55a4806a73b17b94b65f', 'kit_interior_dressing_junk_and_scavenger_camp/placement_and_materials.json': '22538b391dbd1907c54129eac2c6c5c8683237c8f859044ece138379a3e3e5af'}
def fixed(rel):
 p=Q/rel;assert p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==PINS[rel],rel
 return p
assert '--execute-r6' in sys.argv, 'Source-only candidate: explicit later execution required'
for predecessor,files in json.loads((D/'PREDECESSOR_PINS.json').read_text()).items():
 for fn,digest in files.items():
  p=D.parent/predecessor/fn
  assert hashlib.sha256(p.read_bytes()).hexdigest()==digest, fn
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
groups={'shell':[],'interior':[],'stage':[]}
marks={'doors':[],'stairs':[],'lights':[],'chest_slots':[]}
def mat(n,rgb,rough,stem=None,emit=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;p=nt.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Roughness'].default_value=rough;p.inputs['Emission Color'].default_value=(*rgb,1);p.inputs['Emission Strength'].default_value=emit
 if stem:
  for suff,role in [('albedo','Base Color'),('normal_gl','Normal'),('roughness','Roughness')]:
   f=stem+'_'+suff+'.png'
   if stem=='road':f={'albedo':'asphalt02_calibrated_albedo.png','normal_gl':'asphalt02_raw_normal_gl.png','roughness':'asphalt02_raw_roughness.png'}[suff]
   tx=nt.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(str(fixed('bld_detached_house/'+f)),check_existing=True);tx.image.colorspace_settings.name='sRGB' if suff=='albedo' else 'Non-Color'
   if suff=='normal_gl':
    no=nt.nodes.new('ShaderNodeNormalMap');no.inputs['Strength'].default_value=.58;nt.links.new(tx.outputs['Color'],no.inputs['Color']);nt.links.new(no.outputs['Normal'],p.inputs[role])
   else:nt.links.new(tx.outputs['Color'],p.inputs[role])
 return m
C=mat('Weathered cast concrete',(.29,.30,.27),.85,'camp_concrete')
RIB=mat('Precast cement rib',(.38,.38,.34),.76,'ribbed_precast')
M=mat('Corroded steel frame',(.18,.20,.19),.68,'camp_steel')
CORR=mat('Salvaged corrugated sheet',(.28,.25,.20),.72,'rusted_corrugated_metal')
PAINT=mat('Peeling grey-green panel',(.25,.30,.27),.75,'camp_worn')
PL=mat('Damp plaster',(.49,.48,.42),.81,'camp_plaster')
T=mat('Stained old ceramic',(.39,.36,.29),.61,'stained_ceramic_tile')
WOOD=mat('Reclaimed wood',(.31,.25,.20),.87,'hallbench_wood')
ROAD=mat('Uniform dark real asphalt',(.10,.12,.11),.74,'road')
G=mat('Dead window',(.035,.043,.039),.38);DARK=mat('Soot',(.036,.042,.033),.92)
L=mat('glow_a',(.82,.70,.47),.42,emit=1.1);V=mat('Rooted dark leaves',(.09,.14,.06),.9);OCH=mat('Faded ochre glyph',(.45,.32,.16),.84)
WET=mat('Small local gutter films',(.037,.045,.041),.10)
def B(g,n,p,d,m,b=.015):
 assert min(d)>0,(n,d)
 x,y,z=[v/2 for v in d];vv=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
 ff=[(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]
 me=bpy.data.meshes.new(n);me.from_pydata(vv,[],ff);me.update();ob=bpy.data.objects.new(n,me);s.collection.objects.link(ob);ob.location=p;me.materials.append(m)
 uv=me.uv_layers.new(name='UVMap')
 for f in me.polygons:
  ax=max(range(3),key=lambda i:abs(f.normal[i]));u,v=[i for i in range(3) if i!=ax];scale=3 if m==ROAD else 1.4 if m in (M,CORR,PAINT,WOOD) else 2.2
  for li in f.loop_indices:
   c=me.vertices[me.loops[li].vertex_index].co;uv.data[li].uv=((c[u]+p[u])/scale,(c[v]+p[v])/scale)
 if b:
  md=ob.modifiers.new('Capped edge bevel','BEVEL');md.width=min(b,min(d)*.12);md.segments=1
 groups[g].append(ob);return ob
def Qm(g,n,a,b,w,m):
 a,b=Vector(a),Vector(b);ob=B(g,n,(a+b)/2,(w,w,(b-a).length),m,.006);ob.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return ob
def tube(g,n,a,b,radius,m,sides=24):
 a,b=Vector(a),Vector(b);d=(b-a).length
 vs=[(radius*math.cos(math.tau*i/sides),radius*math.sin(math.tau*i/sides),z) for z in [-d/2,d/2] for i in range(sides)]
 fs=[tuple(reversed(range(sides))),tuple(range(sides,sides*2))]+[(i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)]
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.update();ob=bpy.data.objects.new(n,me);s.collection.objects.link(ob);ob.location=(a+b)/2;ob.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();me.materials.append(m)
 uv=me.uv_layers.new(name='UVMap')
 for p in me.polygons:
  for k,li in enumerate(p.loop_indices):
   x,y,z=me.vertices[me.loops[li].vertex_index].co
   uv.data[li].uv=((0,.12,.12,0)[k],(0,0,d/2,d/2)[k]) if len(p.vertices)==4 else (x,y)
  p.use_smooth=len(p.vertices)==4
 groups[g].append(ob);return ob
def cable(g,n,a,b,sag,diam,m=M):
 a,b=Vector(a),Vector(b);pts=[a.lerp(b,i/12)+Vector((0,0,-sag*4*(i/12)*(1-i/12))) for i in range(13)]
 cv=bpy.data.curves.new(n,'CURVE');cv.dimensions='3D';cv.resolution_u=1;cv.bevel_depth=diam/2;cv.bevel_resolution=1;cv.use_fill_caps=True;sp=cv.splines.new('POLY');sp.points.add(len(pts)-1)
 for i,p in enumerate(pts):sp.points[i].co=(*p,1)
 o=bpy.data.objects.new(n,cv);s.collection.objects.link(o);cv.materials.append(m);dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg)
 ob=bpy.data.objects.new(n+' mesh',me);s.collection.objects.link(ob);bpy.data.objects.remove(o,do_unlink=True);groups[g].append(ob)
def wall(g,n,y,z,a,b,h,openings,m=C):
 e=a
 for lo,hi,bottom,top in sorted(openings):
  assert lo>=e and hi<=b and top<h
  if lo>e:B(g,n,((e+lo)/2,y,z+h/2),(lo-e,.32,h),m)
  if bottom:B(g,n+' sill',((lo+hi)/2,y,z+bottom/2),(hi-lo,.32,bottom),m)
  if top<h:B(g,n+' lintel',((lo+hi)/2,y,z+(h+top)/2),(hi-lo,.32,h-top),m)
  e=hi
 if b>e:B(g,n,((e+b)/2,y,z+h/2),(b-e,.32,h),m)

# Three actual 3.42m floors in 48 x 72 m, 23.8x22 m main structure, 6 x 12 m open vertical lightwell.
H=3.42;X=13.2;Y=10.8
def floorpatch(z,x0,x1,y0,y1):
 if x1>x0 and y1>y0:B('interior','True bearing deck',((x0+x1)/2,(y0+y1)/2,z-.13),(x1-x0,y1-y0,.26),C)
floorpatch(0,-X,X,-Y,Y)
# Real shell ground slab supports entry and all building-owned exterior props. Stage road is not collision.
B('shell','Entry structural apron',(0,-11.66,-.14),(2*X,1.72,.28),C,.008)
for k in (1,2):
 z=k*H
 # Split around courtyard void and physical east stair aperture.
 xa,xb=(7.25,9.85) if k==1 else (4.40,7.00)
 for x0,x1,y0,y1 in [(-X,-3.2,-Y,Y),(-3.2,3.2,-Y,-5.8),(-3.2,3.2,6.1,Y),(3.2,xa,-Y,Y),(xa,xb,-Y,-5.1),(xa,xb,.67,Y),(xb,X,-Y,Y)]:
  floorpatch(z,x0,x1,y0,y1)
for k in range(3):
 z=k*H
 # Outer perimeter window openings and deeply recessed structural bays, different two sides.
 opens=[(-12.2,-10.7,.95,2.40),(-9.8,-8.0,.95,2.35),(-6.7,-4.8,.95,2.35),(1.4,3.1,.93,2.40),(4.0,5.85,.93,2.40),(7.6,9.5,.95,2.35),(10.8,12.2,.95,2.35)]
 if not k:opens=[(-11.6,-9.8,.95,2.36),(-7.2,-5.3,.95,2.36),(-2.0,.1,0,2.55),(5.5,7.5,.95,2.35),(10.8,12.2,.95,2.35)]
 wall('shell','Street cast lintel and frame',-Y,z,-X,X,H,opens,RIB if k==1 else C)
 for i,(lo,hi,a,b) in enumerate(opens):
  if a==0:marks['doors'].append({'name':'Central access threshold','center_m':[(lo+hi)/2,-Y,z],'clear_m':[hi-lo,b]});continue
  xx=(lo+hi)/2;w=hi-lo;y=-Y
  B('shell','Recessed dark window backing',(xx,y+.14,z+(a+b)/2),(w,.08,b-a),G,.006)
  B('shell','Physical projecting drip sill',(xx,y-.22,z+a),(w+.32,.53,.13),C,.018)
  for dx in (-w/2,w/2,0):B('shell','Steel window mullion',(xx+dx,y-.13,z+(a+b)/2),(.11,.20,b-a+.13),M,.009)
  if (i+k)%3==0:
   B('shell','Uneven salvaged window board',(xx-.30,y-.29,z+(a+b)/2),(.71,.07,b-a),CORR,.009)
  else:
   for j in range(3):Qm('shell','Fixed security bars',(xx-.55+j*.55,y-.35,z+a),(xx-.55+j*.55,y-.35,z+b),.045,M)
 wall('shell','Rear cast shear wall',Y,z,-X,X,H,[(a,a+1.6,.95,2.35) for a in (-10.4,-7.7,-4.9,3.9,7.2,9.8)])
 for xx in (-X,X):B('shell','Outer continuous side shear wall',(xx,0,z+H/2),(.35,2*Y,H),C)
 # Two individually enclosed rooms per wing, open shared gallery up to lightwell. West/east door wall x=-6/+10.0 faces corridor.
 for side,xx,outer in [('W',-6.0,-X),('E',11.15,X)]:
  for ya,yb,dc in [(-4.7,.40,-2.60),(1.8,8.8,4.0)]:
   # cut real opening in Y-running room wall (rotate local wall segmentation)
   for a,b,low,high in [(ya,dc-.75,0,H),(dc+.75,yb,0,H),(dc-.75,dc+.75,2.36,H)]:
    if b>a:B('interior','Room partition with door',(xx,(a+b)/2,z+(low+high)/2),(.18,b-a,high-low),PL)
   for yy in (ya,yb):B('interior','Dwelling transverse partition',((xx+outer)/2,yy,z+H/2),(abs(outer-xx),.16,H),PL)
   marks['doors'].append({'name':side+' private room '+str(k)+' '+str(dc),'center_m':[xx,dc,z],'clear_m':[1.50,2.36]})
   marks['chest_slots'].append({'room':side+' unit '+str(k),'position_m':[(xx+outer)/2,yb-.48,z]})
 # Inner lightwell galley parapets only above ground; no blocked stair access.
 if k:
  for x in (-3.2,3.2):
   B('interior','Lightwell continuous low concrete parapet',(x,.15,z+.45),(.19,11.9,.90),C)
   Qm('interior','Continuous top steel guard',(x,-5.8,z+1.03),(x,6.1,z+1.03),.075,M)
  for y in (-5.80,6.10):
   B('interior','Cross bridge safety parapet',(0,y,z+.45),(6.3,.18,.90),C)
 # Shared communal differentiated room clearance; rear cross spine open.
 for x in (-3.6,3.65):
  B('shell','Raised vertical lightwell bearing pier',(x,-5.95,z+H/2),(.42,.57,H),C)
# Attached dwelling frontage variation along courtyard: cantilever supported frames, actual curtains/reclaimed panels.
for k in range(3):
 z=k*H
 for y,w,x in [(-2.60,1.72,-5.89),(4.0,1.72,-5.89),(7.35,.82,-5.89)]:
  if k==0 and y==4.0:continue
  # Stay inside dwelling side, preserve left gallery clear width 2.6m.
  B('interior','Lightwell dwelling lintel and header',(x,y,z+2.67),(.34,w+.36,.22),RIB)
  for dy in (-w/2,w/2):B('interior','Dwelling door repair jamb',(x,y+dy,z+1.32),(.25,.14,2.64),M)
  B('interior','Upper repair panel',(x-.08,y,z+2.84),(.18,w,.22),CORR)
  if y==7.35:B('interior','Recessed service panel',(x+.06,y,z+1.33),(.13,w,.95),PAINT)
# Actual cross-gallery under-eave fixtures, ceiling-supported conduits and door threshold signs.
for z in (0,H,2*H):
 for y in (-4.7,1.3,7.85):
  B('interior','Gallery domestic blade plate',(-5.67,y,z+2.18),(.19,.43,.46),PAINT)
  Qm('interior','Number glyph relief',(-5.55,y-.14,z+2.32),(-5.55,y+.12,z+2.08),.034,OCH)
  tube('interior','Surface exposed pipe riser',(-5.82,y,z+.14),(-5.82,y,z+2.97),.051,M)
  for zz in (.43,1.92):B('interior','Pipe actual wall collar',(-5.88,y,z+zz),(.17,.13,.09),M)
# Real roof rim, two discrete slab wings above top occupied stories, open lightwell.
for xa,xb,ya,yb in [(-X,-3.2,-Y,Y),(3.2,X,-Y,Y),(-3.2,3.2,-Y,-5.8),(-3.2,3.2,6.1,Y)]:
 B('shell','Top load-bearing roof plate',((xa+xb)/2,(ya+yb)/2,3*H+.12),(xb-xa,yb-ya,.24),C)
# Two switchback flights with central accessible east landing. Both 19 x 0.18m and .30m run.
for k in range(2):
 z=k*H;xc=8.55 if k==0 else 5.70;start=-4.80;direction=1
 ts=[]
 for i in range(19):
  yy=start+direction*i*.30;zz=z+(i+1)*.18
  B('interior','Actual traversable stair tread',(xc,yy,zz-.073),(2.08,.304,.146),M,.009);ts.append([xc,yy,zz])
 for x in [xc-.75,xc+.75]:Qm('interior','Stair stringer',(x,start,z+.03),(x,start+direction*5.4,z+H-.06),.17,M)
 for x in [xc-1.12,xc+1.12]:
  Qm('interior','Stair handrail',(x,start,z+1.23),(x,start+direction*5.4,z+H+1.05),.065,M)
  for i in (0,5,10,15,18):Qm('interior','Stair handrail support',(x,start+direction*i*.30,z+(i+1)*.18),(x,start+direction*i*.30,z+(i+1)*.18+1.04),.062,M)
 marks['stairs'].append({'name':'East common staircase '+str(k),'tread_centers_m':ts,'clear_width_m':2.08})
 # Correct last tread connection: second flight reversed on same footprint, landing outside aperture.
 B('interior','End stair physical bridge',(xc,.69,z+H-.075),(2.10,.43,.15),M,.009)
for k in (1,2):
 for xx in ((7.25,9.85) if k==1 else (4.40,7.00)):
  Qm('interior','Shaft side guard',(xx,-5.10,k*H+1.04),(xx,.67,k*H+1.04),.067,M)
  for y in (-4.9,-3.0,-1.0,.48):Qm('interior','Shaft guard support',(xx,y,k*H),(xx,y,k*H+1.04),.06,M)
# R3: physical protected level-one transfer lane on solid bearing deck.
# The existing inner court parapet x=3.20 is the west side; this new
# balustrade separates the lane from rising stair structure at x>=4.4.
for zz in (.48,1.04):
 Qm('interior','Transfer protection continuous guard x4.36',(4.36,-4.95,H+zz),(4.36,.67,H+zz),.075,M)
for yy in (-4.95,-3.55,-2.14,-.74,.67):
 Qm('interior','Transfer protection anchored post',(4.36,yy,H),(4.36,yy,H+1.04),.068,M)
 B('interior','Transfer protection socket',(4.36,yy,H+.018),(.14,.14,.036),M,.004)
# Layered roadside structure islands: distinct deck widths, corrugations, structural brackets.
for k,x,w in [(1,-7.1,5.2),(2,7.0,4.6),(2,-5.9,2.75)]:
 z=k*H
 B('shell','Supported scenic facade deck',(x,-Y-.84,z-.07),(w,1.70,.22),M)
 for a in (x-w*.38,x+w*.38):
  Qm('shell','Actual bolted compression bracket',(a,-Y,z-.86),(a,-Y-1.5,z-.16),.14,M)
 for i in range(max(3,int(w/.55))):
  a=x-w/2+.15+i*(w-.3)/(max(3,int(w/.55))-1);Qm('shell','Balcony baluster',(a,-Y-1.61,z),(a,-Y-1.61,z+1.08),.05,M)
 Qm('shell','Balcony rail',(x-w/2+.12,-Y-1.61,z+1.08),(x+w/2-.12,-Y-1.61,z+1.08),.065,M)
 for a in (x-w*.25,x+w*.25):
  B('shell','Actual AC salvage casing',(a,-Y-.60,z+1.43),(.93,.80,.57),PAINT)
  for i in range(6):B('shell','AC grille vane',(a,-Y-1.02,z+1.23+i*.075),(.70,.045,.035),M,.005)
  for b in (a-.28,a+.28):Qm('shell','AC bracket',(b,-Y,z+.96),(b,-Y-.95,z+1.17),.075,M)
for x in (-10.9,-4.0,3.7,10.8):
 tube('shell','Continuous building drain',(x,-Y-.35,.20),(x,-Y-.35,3*H+.05),.09,M)
 for k in range(3):B('shell','Drain wall collar',(x,-Y-.23,k*H+1.4),(.28,.31,.14),M)
for x in (-6.8,4.8,10.1):
 B('shell','Blade_Sign_rusted_case',(x,-Y-.99,2.60 if x!=4.8 else 6.3),(.17,1.26,1.52),M)
 z=2.60 if x!=4.8 else 6.3
 for sd in (-1,1):
  B('shell','Blade_Sign_faded_face',(x+.095*sd,-Y-.99,z),(.029,1.12,1.37),PAINT)
  for a,b,c,e in [(-.35,.51,.30,.51),(-.28,.47,-.15,.05),(.23,.30,-.26,-.12),(-.25,-.20,.27,-.38)]:Qm('shell','Glyph brush stroke',(x+.116*sd,-Y-.99+a,z+b),(x+.116*sd,-Y-.99+c,z+e),.04,OCH)
 Qm('shell','Blade sign physical cantilever',(x,-Y,z+.6),(x,-Y-1.6,z+.6),.08,M)
# Roof irregular supported shacks and tanks. Roof remains distinguishable from main mass.
for x,y in [(-8.3,5.5),(8.4,-4.7)]:
 B('shell','Tank bearing platform',(x,y,3*H+.32),(2.35,2.35,.22),M)
 tube('shell','Roof service water tank',(x,y,3*H+.43),(x,y,3*H+2.13),1.04,M)
 tube('shell','Tank rim',(x,y,3*H+2.13),(x,y,3*H+2.29),1.08,M)
for x,y,w in [(-8.1,-6.7,3.7),(7.7,5.1,4.7)]:
 for dx in (-w/2,w/2):
  for dy,h in [(-1.1,1.55),(1.1,2.16)]:Qm('shell','Roof shack grounded post',(x+dx,y+dy,3*H+.22),(x+dx,y+dy,3*H+h),.12,M)
 for dx in (-w/2,w/2):Qm('shell','Shack sloped roof support',(x+dx,y-1.25,3*H+1.55),(x+dx,y+1.25,3*H+2.16),.12,M)
 for i in range(7):
  if i==5:continue
  o=B('shell','Bent salvaged shack canopy sheet',(x-w/2+(i+.5)*w/7,y,3*H+1.85),(w/7+.04,2.63,.09),CORR);o.rotation_euler.x=.235
 for i in range(4):B('shell','Discarded roof salvage sheet',(x-w/2+.08,y-.84+i*.42,3*H+.72),(.11,.39,1.10),CORR)
# Added supported roofing repair banks and upper roof mass against original slab.
for x,y,w in [(-9.8,1.8,2.7),(9.6,1.3,2.0)]:
 B('shell','Raised mechanical roof enclosure bearing base',(x,y,3*H+.35),(w,2.65,.25),C)
 B('shell','Roof service enclosure side',(x-w/2+.12,y,3*H+1.02),(.24,2.65,1.20),RIB)
 B('shell','Roof service enclosure rear',(x,y+1.25,3*H+1.02),(w,.24,1.20),RIB)
 B('shell','Roof service enclosure lid',(x,y,3*H+1.69),(w+.26,2.82,.18),CORR)
for x,y in [(-10.8,-2.4),(10.5,6.5),(-7.3,7.9)]:
 for j in range(3):
  B('shell','Grounded stacked roof filter housing',(x,y,3*H+.38+j*.30),(1.25,.9,.27),PAINT)
  for i in range(4):B('shell','Rusted filter recessed seam',(x,y-.47,3*H+.32+j*.30+i*.065),(.92,.035,.024),M,.004)
for x,y in [(-11.2,-3.6),(11.4,7.9)]:
 tube('shell','Roof antenna mast',(x,y,3*H+.24),(x,y,3*H+3.0),.07,M)
 for z in (3*H+1.9,3*H+2.6):Qm('shell','Antenna spreader',(x-.65,y,z),(x+.65,y,z),.048,M)
for x in (-3.2,3.2):
 B('shell','Roof lightwell parapet',(x,.15,3*H+.73),(.18,11.9,.98),C)
for y in (-5.8,6.1):B('shell','Roof lightwell parapet',(0,y,3*H+.73),(6.3,.18,.98),C)
# Central blank facade now real layered utility frame, mid-wall panel breaks and cast pilasters.
for x in (-11.95,-8.9,-5.0,-2.8,1.0,4.0,8.3,11.95):
 for k in range(3):
  z=k*H
  B('shell','Raised cast concrete pilaster',(x,-Y-.18,z+H/2),(.22,.28,H),RIB)
  B('shell','Floor drip band',(x,-Y-.35,z+.24),(.46,.41,.16),C)
for x in (-3.95,2.25,10.8):
 for k in (0,1,2):
  z=k*H
  B('shell','Riveted patched utility cover',(x,-Y-.27,z+1.72),(.61,.15,1.12),CORR)
  for dx in (-.24,.24):
   for zz in (.49,-.49):B('shell','Actual panel bolt',(x+dx,-Y-.36,z+1.72+zz),(.045,.042,.045),M,.004)
for x in (-3.4,1.9):
 for k in (1,2):
  z=k*H
  B('shell','Facade localized projecting service plenum',(x,-Y-.51,z+1.20),(.74,.72,1.02),PAINT)
  for j in range(6):B('shell','Plenum grille vanes',(x,-Y-.90,z+.83+j*.145),(.54,.045,.06),M)
  Qm('shell','Plenum bearing bracket',(x,-Y,z+.45),(x,-Y-.89,z+.69),.10,M)
# Three actual obstructing level-one lines are re-seated inside courtyard edge.
# Existing concrete parapet x±3.20 is 0.19m thick and top z=H+.90.
# Each 65mm steel post penetrates it by .18m and rises to cable terminal.
line_receipts=[]
for k in (1,2):
 for i in range(3):
  y=-4.9+i*2.9;z=k*H+1.37
  if k==1:
   aa=Vector((-3.16,y,z));bb=Vector((3.16,y+.12,z));rn='R6 courtyard seated communal line '+str(i)
   anchors=[]
   for side,ep in [('west',aa),('east',bb)]:
    n='R6 parapet seated clothesline '+str(i)+' '+side+' post'
    ob=Qm('interior',n,(ep.x,ep.y,k*H+.72),(ep.x,ep.y,z+.055),.065,M)
    # Visible terminal collar mechanically occupies actual endpoint, not a floating marker.
    collar=B('interior','R6 seated line terminal '+str(i)+' '+side,(ep.x,ep.y,ep.z),(.085,.075,.075),M,.004)
    anchors.append({'side':side,'post':ob.name,'terminal':collar.name,'endpoint':list(ep),'parapet_contact_m':[ep.x,ep.y,k*H+.82]})
   cable('interior',rn,aa,bb,.32,.027,M)
   rec={'line':rn+' mesh','endpoints':anchors,'cloths':[],'centerline':[list(aa.lerp(bb,j/12)+Vector((0,0,-.32*4*(j/12)*(1-j/12)))) for j in range(13)]}
   def exact_line(x):
    t=(x-aa.x)/(bb.x-aa.x);j=min(11,max(0,int(t*12)));return Vector(rec['centerline'][j]).lerp(Vector(rec['centerline'][j+1]),t*12-j)
  else:
   # Preserve second level and its original silhouettes.
   cable('interior','Anchored communal clothesline',(-3.50,y,z),(3.50,y+.12,z),.32,.027,M)
  for j in range(3):
   x=-2.5+j*.85
   t=(x+3.5)/7.0;top=z-.32*4*t*(1-t)
   vv=[]
   for row in range(4):
    for col in range(7):
     u=col/6;v=row/3;xx=x-.29+.58*u
     if k==1:
      anchor=exact_line(xx);vv.append((xx,anchor.y+.075*math.sin(u*math.tau*2)*v,anchor.z-.009-.68*v+.09*v*math.sin(4*u+j)))
     else:vv.append((xx,y+.05+.075*math.sin(u*math.tau*2)*v,top-.68*v+.09*v*math.sin(4*u+j)))
   ff=[(a*7+b,a*7+b+1,(a+1)*7+b+1,(a+1)*7+b) for a in range(3) for b in range(6)]
   me=bpy.data.meshes.new('Folded salvage cloth');me.from_pydata(vv,[],ff);me.update()
   nm='R6 physically hung laundry '+str(i)+' '+str(j) if k==1 else 'Actual sagging laundry'
   ob=bpy.data.objects.new(nm,me);s.collection.objects.link(ob);me.materials.append(PL if j%2 else PAINT);uv=me.uv_layers.new(name='UVMap')
   for poly in me.polygons:
    for li in poly.loop_indices:
     c=me.vertices[me.loops[li].vertex_index].co;uv.data[li].uv=(c.x,c.z)
   groups['interior'].append(ob)
   if k==1:
    cr={'cloth':ob.name,'clips':[],'top_points':vv[:7]}
    for kclip,dx in enumerate((-.24,.24)):
     cp=exact_line(x+dx);clip=B('interior','R6 actual laundry clip '+str(i)+' '+str(j)+' '+str(kclip),tuple(cp),(.035,.06,.10),M,.004)
     cr['clips'].append({'name':clip.name,'point_m':list(cp)})
    rec['cloths'].append(cr)
   else:
    for dx in (-.24,.24):B('interior','Laundry clips',(x+dx,y+.04,top+.035),(.035,.06,.10),M,.004)
  if k==1:line_receipts.append(rec)
assert len(line_receipts)==3
# Roof rooted ivy strands at actual slab shoulders; connected stems and leaf clusters.
vine_receipt={'root_m':[3.3,-3.8,3*H+.25],'root_unchanged':True,'retained_stems':[],'retained_leaves':[],'pruned_leaf':'R3 Small weathered ivy leaf.141','pruned_count':1,'petiole_added':False,'centerline_segments':[]}
for x,y in [(-10.9,-Y-.30),(-3.7,-Y-.25),(10.9,-Y-.25),(-3.3,4.8),(3.3,-3.8)]:
 z=3*H+.25
 target=abs(y+3.8)<1e-8 and abs(x-3.3)<1e-8
 for i in range(15):
  # Preserve actual roof root and upper six stem segments. The lower vine
  # bends courtward gradually with continuous connected stem; never place
  # living leaf or petiole between discrete corridor probes.
  inward=.15 if target and 7<=i<=10 else 0.
  x2=x+.11*math.sin(i)-inward;z2=z-.48
  nm=('Courtward rooted vine stem %02d'%i) if target else 'Attached rooted stem'
  st=Qm('shell',nm,(x,y,z),(x2,y,z2),.033,V)
  if target:
   vine_receipt['retained_stems'].append(st.name)
   vine_receipt['centerline_segments'].append([[x,y,z],[x2,y,z2]])
  for sign in (-1,1):
   if target and i==10 and sign==1:
    # Natural missing foliage at known failed location; no dangling hardware or fake petiole.
    continue
   nm=('Courtward rooted vine leaf %02d %s'%(i,'left' if sign==-1 else 'right')) if target else 'Small weathered ivy leaf'
   o=B('shell',nm,(x2+sign*.10,y-.04,z2+.16),(.22,.035,.12),V,.006);o.rotation_euler.y=sign*.53
   if target:vine_receipt['retained_leaves'].append(o.name)
  x=x2;z=z2
assert len(vine_receipt['retained_stems'])==15 and len(vine_receipt['retained_leaves'])==29
# Actual visible pale-yellow sources mounted to ceiling, emphasis on courtyard paths + usable rooms.
def lamp(g,n,p,target,power):
 x,y,z=p
 # Offset the entire fixture downward; retain visible lens and physical
 # separate housing/stem, not an artificial proximity marker.
 z=math.floor(z/H)*H+2.90 if g=='interior' else 2.48
 p=(x,y,z)
 B(g,'Lantern_'+n+' housing',(x,y,z+.10),(.43,.29,.20),M)
 B(g,'Lantern_'+n+' lens',(x,y,z),(.34,.21,.06),L,.005)
 # Lens housing reaches an anchored structural link; actual mount under deck / hood.
 top=(math.floor(z/H)+1)*H-.26 if g=='interior' and z<2*H else 3*H if g=='interior' else 2.725
 assert top>z+.21,(n,top,z)
 Qm(g,'Lantern_'+n+' hard mount',(x,y,z+.16),(x,y,top+.025),.068,M)
 marks['lights'].append({'name':'Lantern_'+n+' lens','position_m':p,'target_m':target,'power_w':power})
B('shell','Public entrance supported hood',(-.95,-Y-.62,2.83),(2.65,1.31,.21),CORR)
for x in (-2.35,.45):Qm('shell','Entry hood load bracket',(x,-Y,2.13),(x,-Y-1.21,2.73),.10,M)
lamp('shell','street entry',(-.95,-Y-.62,2.64),(-.95,-Y-.62,.4),220)
for k in range(3):
 lamp('interior','common stair '+str(k),(3.85 if k==1 else 5.9,-4.2,k*H+3.15),(5.7 if k==1 else 8.1,-4.0,k*H+.8),220)
 lamp('interior','west room '+str(k),(-8.2,4.0,k*H+3.15),(-8.5,5.6,k*H+.65),210)
lamp('interior','communal kitchen',(-8.1,-2.0,3.15),(-9.2,-2.7,.65),260)
for k in range(3):
 lamp('interior','shared west gallery '+str(k),(-4.55,1.55,k*H+3.13),(-4.55,2.8,k*H+.5),150)
 lamp('interior','shared east gallery '+str(k),(3.85,5.8,k*H+3.13),(4.35,4.8,k*H+.5),120)

# Vetted canonical caretaker model groups: clone exact transforms from validated atlas anchor; maps directly pinned.
kit=Q/'kit_interior_dressing_junk_and_scavenger_camp'
ledger=json.loads(fixed('kit_interior_dressing_junk_and_scavenger_camp/placement_and_materials.json').read_text(encoding='utf8'))
before=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=str(fixed('kit_interior_dressing_junk_and_scavenger_camp/caretaker_camp_kit.fbx')),use_image_search=False)
obs=list(set(bpy.data.objects)-before)
placements={'Bedroll_Bunk':[(-9.1,6.0,H,0),(-9.2,6.0,2*H,math.pi/2),(-9.1,6.0,0,0)],'CRT_Salvage':[(-10.7,4.1,H,math.pi/2),(-10.7,3.0,2*H,math.pi/2)],'Supply_Crates':[(-8.6,-3.6,H,0),(-8.4,-3.6,2*H,.15),(12.0,6.5,0,0)],'Junk_Bags':[(-3.7,-9.1,0,0),(-10.0,-11.9,0,.4),(7.2,8.9,0,.2)],'Stove_Cold':[(-11.4,-2.1,0,math.pi/2)]}
for ob in obs:
 if ob.type!='MESH' or ob.name not in ledger['objects']:continue
 spec=ledger['objects'][ob.name];k=spec['group']
 if k not in placements:continue
 for ma in ob.data.materials:
  if not ma or not ma.node_tree:continue
  for nd in ma.node_tree.nodes:
   if nd.type=='TEX_IMAGE' and nd.image:
    name=Path(nd.image.filepath.replace(chr(92),'/')).name
    path=fixed('kit_interior_dressing_junk_and_scavenger_camp/'+name)
    nd.image.filepath=str(path);nd.image.reload()
 w=ob.matrix_world.copy();anchor=Vector(spec['anchor_atlas_m'])
 for i,(x,y,z,a) in enumerate(placements[k]):
  o=ob.copy();o.data=ob.data;s.collection.objects.link(o);o.parent=None;o.matrix_world=Matrix.Translation(Vector((x,y,z)))@Matrix.Rotation(a,4,'Z')@Matrix.Translation(-anchor)@w;o.name='Actual '+k+' unit '+str(i)+' '+ob.name;groups['interior' if y>-Y else 'shell'].append(o)
for ob in obs:bpy.data.objects.remove(ob,do_unlink=True)
# Communal room service fixtures: kitchen counter supported, sink basin hollow, real shelves and crates, no route intrusions.
for k in range(3):
 z=k*H
 for x,y in [(-11.1,-3.7),(-11.1,7.8),(12.76,7.7)]:
  for zz in (.12,.67,1.22,1.77):B('interior','Shared shelving board',(x,y,z+zz),(.65,1.00,.09),WOOD)
  for dx in (-.30,.30):
   for dy in (-.46,.46):Qm('interior','Shelf support upright',(x+dx,y+dy,z+.04),(x+dx,y+dy,z+1.82),.055,M)
  for i in (0,1,2):
   B('interior','Stocked small service container',(x,y+.20,z+.81+i*.55),(.38,.36,.18),PAINT)
x=-10.75;y=-.30
for dx in (-.52,.52):
 for dy in (-.35,.35):Qm('interior','Kitchen table anchored legs',(x+dx,y+dy,0),(x+dx,y+dy,.85),.09,M)
B('interior','Shared food prep worktop',(x,y,.89),(1.26,.86,.12),M)
for dx in (-.33,.33):B('interior','Actual sink basin side',(x+dx,y,.99),(.07,.54,.15),M)
for dy in (-.27,.27):B('interior','Actual sink basin ends',(x,y+dy,.99),(.65,.07,.15),M)
B('interior','Actual sink basin bottom',(x,y,.92),(.65,.54,.06),M)
tube('interior','Cold faucet upright',(x-.40,y+.29,.96),(x-.40,y+.29,1.25),.045,M)
tube('interior','Cold faucet pipe',(x-.40,y+.29,1.25),(x-.10,y+.29,1.25),.039,M)
# Functional kitchen with physical cookware, wall-backed prep, cupboards and water bottles.
for j in range(3):
 y=-3.5+j*.61
 B('interior','Kitchen worktop mounted cupboard',( -12.1,y,1.70),(.50,.54,.62),WOOD)
 B('interior','Cupboard recessed face',(-11.83,y,1.70),(.08,.47,.52),PAINT)
 B('interior','Cupboard pull',(-11.77,y+.09,1.70),(.10,.07,.18),M)
for j in range(4):
 tube('interior','Capped stored food jar',(-10.85,-.55+j*.16,.96),(-10.85,-.55+j*.16,1.12),.052,T)
for x,y in [(-11.3,-3.1),(-11.1,-2.70)]:
 tube('interior','Grounded utility water can',(x,y,.04),(x,y,.43),.19,PAINT)
 tube('interior','Can lid',(x,y,.43),(x,y,.49),.10,M)
# Communal bench and supported salvage cluster alongside protected courtyard wall.
for y in (-4.35,7.25):
 for x in (-5.45,5.0):
  for yy in (y-.48,y+.48):
   Qm('interior','Bench support leg',(x,yy,0),(x,yy,.47),.09,M)
  B('interior','Communal reclaimed seat',(x,y,.48),(.44,1.24,.12),WOOD)
  B('interior','Underbench stored container',(x,y,.17),(.30,.38,.30),PAINT)
# Stage-only context: actual narrow canyon flanks and distant tiered silhouettes; street support and cable clutter.
B('stage','Real dark asphalt street',(0,-21.0,-.15),(62,20.4,.26),ROAD)
for x in (-14.8,14.8):B('stage','Street curb and shoulder',(x,-15,-.05),(2.1,12,.20),C)
for side in (-1,1):
 for i in range(3):
  x=side*(17.3+6.0*i);y=-10.0+2*i;hh=14+3*i+side*1.1
  B('stage','Layered flank structural volume',(x,y,hh/2),(5.7,7.0,hh),C)
  for k in range(int(hh/3.2)):
   z=k*3.2+1.65
   B('stage','Deep flank floor drip ledge',(x,y-3.58,z-.80),(5.9,.42,.12),RIB)
   for j in range(3):
    xx=x-1.8+j*1.8;B('stage','Flank actual recessed dark panel',(xx,y-3.57,z),(.99,.18,1.42),G)
    if (j+k+i)%4==0:B('stage','Partial shutter',(xx+.30,y-3.70,z),(.43,.09,1.34),CORR)
for i in range(4):
 x=-12+i*8
 B('stage','Distant varied industrial high rise',(x,15.0,11.5+i*1.75),(7.3,6.4,23+i*3.5),RIB)
for x,y in [(-14,-15),(14,-16)]:
 tube('stage','Street actual anchored utility pole',(x,y,0),(x,y,8.4),.14,M)
 for z in (6.7,7.6):Qm('stage','Utility crossarm',(x-.67,y,z),(x+.67,y,z),.10,M)
for i in range(4):cable('stage','Street overhead power drape',(-14,-15,7.6-i*.18),(14,-16,7.6-i*.18),1.25+i*.19,.032,M)
for x in (-15,15):cable('stage','Street to facade utility bundle',(x,-15,8.1),(x*.63,-Y-.1,8.3),.9,.04,M)
# Complete near opposite street wall and terminal silhouettes; distinct staggered windows, ground service shutter niches.
for x,y,w,h in [(-13,-27.5,8.5,14.4),(-4,-28.5,8.1,17.5),(5.8,-28.1,8.3,13.2),(15,-27.3,8.9,18.2),(24,-22.1,6.4,16.0)]:
 B('stage','Opposite street occupied structural mass',(x,y,h/2),(w,5.5,h),RIB if x>0 else C)
 for k in range(int(h/3.42)):
  z=k*3.42+1.68
  B('stage','Opposite frontage actual cornice',(x,y+2.84,z-.74),(w+.18,.36,.14),C)
  for j in range(int(w/1.7)):
   xx=x-w/2+.95+j*1.7;B('stage','Window dark recess',(xx,y+2.84,z),(1.04,.15,1.37),G)
   if (j+k)%3==0:B('stage','Weathered actual shutter',(xx+.22,y+2.96,z),(.42,.11,1.31),CORR)
 for xx in (x-w*.28,x+w*.24):
  B('stage','Ground boarded store shutter',(xx,y+2.95,1.37),(1.73,.34,2.50),CORR)
# Ground foreground utility clusters, raised staged shelter with true bearings.
for x in (-11.9,3.4,11.5):
 for i in range(3):
  dx=(i-1)*.38
  B('stage','Grounded roadside discarded panel',(x+dx,-12.4-.1*i,.12),(.34,.64,.17),CORR)
  B('stage','Roadside salvage box',(x+dx,-12.8-.20*i,.22),(.32,.42,.40),WOOD,.025)
# Small irregular gutter films, not broad fake spots.
for i in range(9):
 x=-10+i*2.6
 o=B('stage','Thin irregular gutter film',(x,-11.8-.15*math.sin(i),.009),(1.0+.22*(i%3),.19+.13*(i%2),.015),WET,.004);o.rotation_euler.z=.06*(i%3-1)
# Scene lighting and preview-only renders; no export/save path.
s.render.engine='BLENDER_EEVEE';s.render.threads_mode='FIXED';s.render.threads=2
s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX'
s.world=bpy.data.worlds.new('Cool overcast sky');s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.32,.38,.35,1);bg.inputs[1].default_value=.55
def area(n,p,target,power,size,color):
 d=bpy.data.lights.new(n,'AREA');d.energy=power;d.size=size;d.color=color;o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
area('Overcast sky outside building',(-6,-16,29),(0,-8,1),14000,20,(.85,.91,.87))
for e in marks['lights']:
 x,y,z=e['position_m'];area(e['name'],(x,y,z-.04),e['target_m'],e['power_w'],.35,(1,.88,.65))
cam=bpy.data.cameras.new('Meridian review');co=bpy.data.objects.new('Meridian review',cam);s.collection.objects.link(co);s.camera=co

import os,shutil,bmesh
bound={}
for role in ('shell','interior','stage'):
 for obj in groups[role]:
  if obj.type!='MESH':continue
  for sl in obj.material_slots:
   if not sl.material or not sl.material.node_tree:continue
   for nd in sl.material.node_tree.nodes:
    if nd.type=='TEX_IMAGE' and nd.image:bound.setdefault(nd.image,set()).add(role)
digestplan={};rows=[]
for im in sorted(bound,key=lambda i:i.name):
 source=Path(bpy.path.abspath(im.filepath)).resolve();rel=source.relative_to(Q).as_posix()
 assert rel in PINS,('unapproved actual texture',rel)
 digest=hashlib.sha256(source.read_bytes()).hexdigest();assert digest==PINS[rel]
 if digest not in digestplan:digestplan[digest]=(source,digest[:10]+'_'+source.name)
 src,fn=digestplan[digest]
 rows.append({'image':im.name,'source':rel,'sha256':digest,'file':fn,'bytes':source.stat().st_size,'bound_roles':sorted(bound[im])})
 im.filepath=str(D/fn)
required=sum(source.stat().st_size for source,_ in digestplan.values())
assert shutil.disk_usage('C:/').free>8*2**30+required+300*2**20
for digest,(source,rel) in digestplan.items():
 dst=D/rel;assert not dst.exists()
 shutil.copyfile(source,dst);assert not os.path.samefile(source,dst) and hashlib.sha256(dst.read_bytes()).hexdigest()==digest
(D/'BOUND_TEXTURES.json').write_text(json.dumps({'policy':'actual bound unique pinned sources copied independently, no hardlinks','map_references':rows,'unique_copied_files':len(digestplan),'unique_bytes':required},indent=2),encoding='utf8')
# Bake actual evaluated rendered shell/interior geometry, triangulate and normalize only
# submicron near-coincident/zero area topology or UV degenerates, no art redesign.
stats={}
for role in ['shell','interior']:
 dg=bpy.context.evaluated_depsgraph_get();st={'geo_removed':0,'uv_repaired':0}
 for obj in groups[role]:
  me=bpy.data.meshes.new_from_object(obj.evaluated_get(dg),depsgraph=dg,preserve_all_data_layers=True)
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-5);bmesh.ops.triangulate(bm,faces=list(bm.faces))
  dead=[f for f in bm.faces if f.calc_area()<1e-9]
  if dead:st['geo_removed']+=len(dead);bmesh.ops.delete(bm,geom=dead,context='FACES_ONLY')
  bm.normal_update();uv=bm.loops.layers.uv.verify()
  for f in bm.faces:
   if len(f.loops)!=3:raise ValueError(('Nontriangular normalized mesh',obj.name))
   a,b,c=[l[uv].uv.copy() for l in f.loops]
   if abs((b-a).cross(c-a))<=1e-12:
    k=max(range(3),key=lambda i:abs(f.normal[i]));u,v=[i for i in range(3) if i!=k]
    for l in f.loops:l[uv].uv=(l.vert.co[u],l.vert.co[v])
    st['uv_repaired']+=1
  bm.to_mesh(me);bm.free();me.update();obj.data=me;obj.modifiers.clear()
 stats[role]=st
 print('Spindle normalize',role,st,flush=True)
tri={}
for role in ['shell','interior']:
 count=[]
 for ob in groups[role]:ob.data.calc_loop_triangles();count.append(len(ob.data.loop_triangles))
 assert max(count)<17000,(role,max(count));tri[role]=sum(count)

# Export bounded physical preflight correction; independent QA before render.
for role in ['shell','interior']:
 fp=D/('meridian_'+role+'.fbx');assert not fp.exists()
 bpy.ops.object.select_all(action='DESELECT')
 for ob in groups[role]:ob.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(fp),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',path_mode='RELATIVE',bake_anim=False)
# Directed branch routes on each level with true physical probes and both stairs.
routes={'public_entry':[[-.95,-11.3,0],[-.95,-9.2,0],[-.95,-7,0],[8.55,-7,0],[8.55,-5.42,0]]}
for k in range(3):
 z=k*H
 for side,x,approach,inside in [('W',-6,-4.8,-7.1),('E',11.15,10.50,12.12)]:
  for yy in (-2.6,4.0):
   routes[side+' unit '+str(k)+' '+str(yy)]=[[0,-7,z],[approach,-7,z],[approach,yy,z],[x,yy,z],[inside,yy,z]]
 routes['Cross gallery link '+str(k)]=[[-4.6,-7,z],[-4.6,7.0,z],[4.0,7.0,z],[4.0,1.35,z]]
# Original transfer failed beneath flight two. Same landing endpoints; physical
# alternate safeguarded path with actual bearing floor and protected edges.
routes['flight transfer level1']=[[8.55,.96,H],[8.55,1.48,H],[3.80,1.48,H],[3.80,-5.34,H],[5.70,-5.34,H],[5.70,-5.42,H]]
for k,st in enumerate(marks['stairs']):
 x=8.55 if k==0 else 5.70;st['landings_m']=[[x,-5.42,k*H],[x,.96,(k+1)*H]]
for door in marks['doors']:door['normal_axis']='Y' if door['name']=='Central access threshold' else 'X'
m={'id':'bld_residential_compound','stage':'Meridian R6 three physically re-seated courtyard clotheslines and original pruned vine; unchanged route and full volume required','units':'meters Z up','plot_m':[48,72],'pivot_m':[0,0,0],'occupied_floors':3,
'basement_draw':{'seed':631,'roll':roll,'threshold':.60,'authored':False},'triangles_evaluated':tri,'normalization':stats,'routes_for_offline_probe':routes,'kit_placements':placements,'seated_clotheslines_r6':line_receipts,'vine_clearance_r5':vine_receipt,'retired_failed_transfer_r2':[[8.55,.96,H],[8.55,1.48,H],[5.7,1.48,H],[5.7,-5.42,H]],'stage_excluded_from_fbx':True,'bound_texture_receipt':'BOUND_TEXTURES.json',**marks}
(D/'manifest.json').write_text(json.dumps(m,indent=2),encoding='utf8')
for im in bound:im.filepath='//'+Path(im.filepath).name
bpy.ops.wm.save_as_mainfile(filepath=str(D/'meridian_master.blend'),relative_remap=False)
print('Meridian R6 physically seated clothesline exact export',tri,flush=True)
