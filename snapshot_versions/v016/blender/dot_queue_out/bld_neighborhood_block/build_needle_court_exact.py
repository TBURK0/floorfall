"""Needle Court / original neighborhood block. Default renders low-res review; --full is gated."""
import bpy, math, random, json, hashlib, sys
from pathlib import Path
from mathutils import Vector, Matrix
P=Path(__file__).resolve().parent; ROOT=P.parents[1]; R=random.Random(902); FULL=False
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1
groups={};maps={};lights=[];doors=[];slots=[];routes={};treads=[];donor_used=[]
PINNED_SOURCE_MAPS={'mat_mossy_concrete_wall/mossy_concrete_albedo.png': '768fbc2771b815615f13c3df378ae8caf6e6ccdef09fdd9f246ecba18d1d65c4', 'mat_mossy_concrete_wall/mossy_concrete_normal_gl.png': '2b307c8c53ba6cdc9140c1a9861fbf567919a13b39d1c8321babd07bbce6c377', 'mat_mossy_concrete_wall/mossy_concrete_roughness.png': '762465add5d427903cf01dc46166af281ab6a084c12218614df4c83ec856d781', 'mat_ribbed_precast_cement_cladding/ribbed_precast_albedo.png': 'ce9e033933072d8498b55c62b3fef6b450a02bbf1c1da9b484940c6fa992a826', 'mat_ribbed_precast_cement_cladding/ribbed_precast_normal_gl.png': '32b17b6d87129501fc6b832eac6de1cbe4a1629117d3a9524c19992696e5da79', 'mat_ribbed_precast_cement_cladding/ribbed_precast_roughness.png': '54e70ff20578b180845c4357979612ce37375c09c7b7a76f6b5736651e02c2a2', 'mat_corroded_steel_plate/corroded_steel_plate_albedo.png': 'c679be5929d24fe66e0ce58c86575d613f41faa9e1cd8666c014205c861d4570', 'mat_corroded_steel_plate/corroded_steel_plate_normal_gl.png': 'e65adce5ddc611e4c91d9cb710c4bb4735a1629edbbc49e834fd9b2b2a9e8907', 'mat_corroded_steel_plate/corroded_steel_plate_roughness.png': '93e183ee5b666e1e8e87634fd415ac28b0702120f5882c2bb2fd6e1668f4f486', 'mat_rusted_corrugated_metal/rusted_corrugated_metal_albedo.png': '8df3cfe296caf887a0c526aeff428260f0804a63bdab35dc91bf5e3ece9101b4', 'mat_rusted_corrugated_metal/rusted_corrugated_metal_normal_gl.png': 'f8409d9e9649af5966089d55b49eed89f51e011de525960fa2ee70bf0dd883e4', 'mat_rusted_corrugated_metal/rusted_corrugated_metal_roughness.png': '2d81718846e83308640fd8ed2e342cf9d21963dca5c6052cc657e05b7267754d', 'mat_painted_metal_panel_worn/worn_painted_albedo.png': '6286bc1659da60098008b2f0f5a2421f52b75f38323e3c74697e70d4938a4090', 'mat_painted_metal_panel_worn/worn_painted_normal_gl.png': '84f95ceb49ffc4cf737632255a96c4c0238f08327c5d27b46ccc970cd513e73f', 'mat_painted_metal_panel_worn/worn_painted_roughness.png': '703e2dc97c7f99f7799a765fea4f980729c5513960e16b94fd21808d755bd9b0', 'mat_rotted_wood_planks/rotted_wood_planks_albedo.png': 'f31c791748ae888252bfc21fc15a1aad29f276830395a41fb8049df2c85b844f', 'mat_rotted_wood_planks/rotted_wood_planks_normal_gl.png': '1a9b7351ac74f53b6520290311932a0f0a8f2c22cc2ab04cc1de7263eae46276', 'mat_rotted_wood_planks/rotted_wood_planks_roughness.png': '4293cff9965ca60321955a62216ef9f4886cae02dcf390d5652a515ce74a94b7', 'bld_rail_siding/candidate_dead_rail_canyon_r2/asphalt02_calibrated_albedo.png': '9c8fe4b643f81dbbda8fb584a9eb8c76ce721dd812b0cfb1beb588b5fdd78b1a', 'mat_wet_cracked_asphalt/input_nor_gl.png': 'f96c0a1664e556d233b3f76e8f70ab08af5b1c342786efb99b72b8854563440e', 'mat_wet_cracked_asphalt/input_rough.png': '778fc203e68ddeee5fd42214f199a3d43498f46cda75a60dc9286074d81c9fff', 'mat_water_stained_plaster/water_stained_plaster_albedo.png': 'c78bf87138b55fbef0e44347636245d76afc1f426b8d933c4ead7d7094f2138c', 'mat_water_stained_plaster/water_stained_plaster_normal_gl.png': '6ecf0d0d6afb1ecd0caeeb51625e9b4827a5d216afab07967b1b6c7b4c7ed4e5', 'mat_water_stained_plaster/water_stained_plaster_roughness.png': '3341291972d29273fff0f73d5e72767030508da0cc016b7c7b16e348fb2915bf', 'mat_broken_terrazzo_floor/broken_terrazzo_floor_albedo.png': 'faefb98445e7b86e3d9ffa6363d9cb89e873b6cd774e1c61e58220c8834f13e6', 'mat_broken_terrazzo_floor/broken_terrazzo_floor_normal_gl.png': 'caf3df2c6a67b863a182df30d91212dc86bd7f6438bfac1dc08844771deb1216', 'mat_broken_terrazzo_floor/broken_terrazzo_floor_roughness.png': 'd54d3e9860253f6a1e5daf6dae650fd27483dd20dbd91ee5d6b66cbdb0f3fc4b', 'mat_futuristic_composite_wall_panels/futuristic_composite_albedo.png': 'c820ba22204c3bca1c2a12d961be183ad24ad3eb22a1d2efba7ff673d90c0312', 'mat_futuristic_composite_wall_panels/futuristic_composite_normal_gl.png': '94b51898aabcd0ad44ed2bda4e6155797a7c670b80efa4488d0abfe74efec101', 'mat_futuristic_composite_wall_panels/futuristic_composite_roughness.png': 'c898068d2cb91bc569792e63eb40a4fe29e392512bd4fa712801a8e76b8877f6', 'mat_dirty_glass_cracked/dirty_glass_cracked_albedo.png': '33b11e841236c94641b97692d220609ad67adfeb851aed10b135184c25dcc5b0', 'mat_dirty_glass_cracked/dirty_glass_cracked_normal_gl.png': '4cc875b5d0c5526756da72da9465d5240c8d8767c67b979d9bc4a38b6792e178', 'mat_dirty_glass_cracked/dirty_glass_cracked_roughness.png': '5bf7ec8162ada2ae865980337eaebb59e099c6b46fa7c7715903e855ade9a2e7'}
PINNED_SOURCE_MAPS.update({'mat_fabric_mold_carpet/fabric_mold_carpet_albedo.png': '152cdc7276df01fb514338d456f3363026ac0f8aafcbdd0a078f522353fe8973', 'mat_fabric_mold_carpet/fabric_mold_carpet_normal_gl.png': 'd8a5589659e189254304016f775053e6dad29b24fc727dc53054ce85f027c13f', 'mat_fabric_mold_carpet/fabric_mold_carpet_roughness.png': '5c066a7e56967b57436c6440254ba4dddb7e801ee384c97e03498448f8f36868', 'mat_stained_ceramic_tile/stained_ceramic_tile_albedo.png': '4aa0679700abe4dfc4c1cc65187f6cc0e1d5a19ac2a6c50ce5f4113a3f52c9d6', 'mat_stained_ceramic_tile/stained_ceramic_tile_normal_gl.png': 'e40421cfff1768ef2a70ed173f7dac1b0b7419fab5d8db104ccd1b0a270e451f', 'mat_stained_ceramic_tile/stained_ceramic_tile_roughness.png': '9421f7b42e3c8d154e462acaefe203f98d61ec8f06640c6c5848b875a802ae8d', 'prop_workshop_bench_and_tools/bench_vice_01_albedo.jpg': '543227c390f657d5bf9f014a7e9b74f3bbc46b41ce6b4370f445513af419d483', 'prop_workshop_bench_and_tools/bench_vice_01_normal_gl.exr': '64c646e7b2ee3b6a94e01750f627669eecfbff4a9845fa0e2834fe1477f33aaf', 'prop_workshop_bench_and_tools/bench_vice_01_roughness.exr': '488b1a114ac40203331c91a435390da4e14d1646a8b4428af3bb50433b73559b', 'prop_workshop_bench_and_tools/diamond_albedo.png': '495d2d0e01ed31a142bdde0c09bcc498b860a0e35ac832feaba43260869273e0', 'prop_workshop_bench_and_tools/diamond_normal_gl.png': '7be2645b99e43f77cfee4a4f8089910d4035df65be8c8c3e9ad03f409cb49eb4', 'prop_workshop_bench_and_tools/diamond_roughness.png': 'a372ae82c614807d9b110fef0011f6026b4363b88a9b94816e22062c103d33dc', 'prop_workshop_bench_and_tools/flathead_screwdriver_albedo.jpg': '6c96bbfcfd30830ba1027e588dfea08a200d809d68f3cfa8c3011fb434d05e0f', 'prop_workshop_bench_and_tools/flathead_screwdriver_normal_gl.exr': '1aa1de7a6006734711d29b2f8b3e2751be905e93c88a5ec4d287cfdaf91cf930', 'prop_workshop_bench_and_tools/flathead_screwdriver_roughness.exr': 'c13204c933f29f25c451b710ffd3f9ec705f3a125c5cb8eddc83734bd0fce367', 'prop_workshop_bench_and_tools/masonry_albedo.png': '768fbc2771b815615f13c3df378ae8caf6e6ccdef09fdd9f246ecba18d1d65c4', 'prop_workshop_bench_and_tools/masonry_normal_gl.png': '2b307c8c53ba6cdc9140c1a9861fbf567919a13b39d1c8321babd07bbce6c377', 'prop_workshop_bench_and_tools/masonry_roughness.png': '762465add5d427903cf01dc46166af281ab6a084c12218614df4c83ec856d781', 'prop_workshop_bench_and_tools/steel_albedo.png': 'c679be5929d24fe66e0ce58c86575d613f41faa9e1cd8666c014205c861d4570', 'prop_workshop_bench_and_tools/steel_normal_gl.png': 'e65adce5ddc611e4c91d9cb710c4bb4735a1629edbbc49e834fd9b2b2a9e8907', 'prop_workshop_bench_and_tools/steel_roughness.png': '93e183ee5b666e1e8e87634fd415ac28b0702120f5882c2bb2fd6e1668f4f486', 'prop_workshop_bench_and_tools/wooden_hammer_01_albedo.jpg': '1a2922fa64ff014dbfb91264c806aa4744bec9f04dfb429694164986565c366d', 'prop_workshop_bench_and_tools/wooden_hammer_01_normal_gl.exr': 'eba467cdebcc0dc4f062cd26581b6f4d5d14935fd6e100761614cb4b7127074f', 'prop_workshop_bench_and_tools/wooden_hammer_01_roughness.exr': 'e0596bfaa4c0e932ecdec5704736d7d6b44e39cd002102cfcb7b229b8f6276af', 'prop_workshop_bench_and_tools/wood_albedo.png': 'f31c791748ae888252bfc21fc15a1aad29f276830395a41fb8049df2c85b844f', 'prop_workshop_bench_and_tools/wood_normal_gl.png': '1a9b7351ac74f53b6520290311932a0f0a8f2c22cc2ab04cc1de7263eae46276', 'prop_workshop_bench_and_tools/wood_roughness.png': '4293cff9965ca60321955a62216ef9f4886cae02dcf390d5652a515ce74a94b7', 'prop_workshop_bench_and_tools/worn_albedo.png': '6286bc1659da60098008b2f0f5a2421f52b75f38323e3c74697e70d4938a4090', 'prop_workshop_bench_and_tools/worn_normal_gl.png': '84f95ceb49ffc4cf737632255a96c4c0238f08327c5d27b46ccc970cd513e73f', 'prop_workshop_bench_and_tools/worn_roughness.png': '703e2dc97c7f99f7799a765fea4f980729c5513960e16b94fd21808d755bd9b0'})
def mat(name,c,rough=.72,metal=0,folder=None,stem=None,repeat=2.2,emit=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=emit
 if folder:
  for k,s in [('albedo','Base Color'),('normal_gl','Normal'),('roughness','Roughness')]:
   if stem=='RAW_ASPHALT':
    src=ROOT/folder/('input_'+{'albedo':'diff','normal_gl':'nor_gl','roughness':'rough'}[k]+'.png');dst=P/('asphalt02_original_'+k+'.png')
    pins={'albedo':'0f33cc1f8142bc1c19858b95f694dbf3a7be99a3c385462b1729cf65804af1d3','normal_gl':'f96c0a1664e556d233b3f76e8f70ab08af5b1c342786efb99b72b8854563440e','roughness':'778fc203e68ddeee5fd42214f199a3d43498f46cda75a60dc9286074d81c9fff'}
    assert hashlib.sha256(src.read_bytes()).hexdigest()==pins[k]
    if k=='albedo':
     src=ROOT/'bld_rail_siding/candidate_dead_rail_canyon_r2/asphalt02_calibrated_albedo.png';dst=P/'asphalt02_calibrated_albedo.png'
     assert hashlib.sha256(src.read_bytes()).hexdigest()=='9c8fe4b643f81dbbda8fb584a9eb8c76ce721dd812b0cfb1beb588b5fdd78b1a'
   else:src=ROOT/folder/f'{stem}_{k}.png';dst=P/src.name
   key=src.relative_to(ROOT).as_posix();assert key in PINNED_SOURCE_MAPS and hashlib.sha256(src.read_bytes()).hexdigest()==PINNED_SOURCE_MAPS[key],key
   dst=src
   o=n.new('ShaderNodeTexImage');o.image=bpy.data.images.load(str(src),check_existing=True);assert tuple(o.image.size)==(2048,2048)
   o.image.colorspace_settings.name='sRGB' if k=='albedo' else 'Non-Color';maps[o.image.name]={'file':dst.name,'size':[2048,2048],'color_space':o.image.colorspace_settings.name,'sha256':hashlib.sha256(dst.read_bytes()).hexdigest()}
   if k=='normal_gl':
    q=n.new('ShaderNodeNormalMap');q.inputs['Strength'].default_value=.28;l.new(o.outputs['Color'],q.inputs['Color']);l.new(q.outputs[0],p.inputs[s])
   else:l.new(o.outputs['Color'],p.inputs[s])
 m['repeat_m']=repeat;return m
C=mat('Damp cast concrete',(.21,.25,.22),folder='mat_mossy_concrete_wall',stem='mossy_concrete')
RIB=mat('Ribbed precast cement',(.30,.32,.27),folder='mat_ribbed_precast_cement_cladding',stem='ribbed_precast')
M=mat('Oxidized steel',(.16,.14,.11),.69,.54,'mat_corroded_steel_plate','corroded_steel_plate',1.3)
CORR=mat('Rusted corrugation',(.22,.16,.11),.77,.31,'mat_rusted_corrugated_metal','rusted_corrugated_metal',2)
PAT=mat('Reclaimed painted panel',(.13,.20,.19),.76,.30,'mat_painted_metal_panel_worn','worn_painted',1.7)
WOOD=mat('Retrieved shutter boards',(.23,.16,.10),.82,0,'mat_rotted_wood_planks','rotted_wood_planks',1.5)
ROAD=mat('Cracked original Asphalt02',(.073,.083,.073),.69,0,'mat_wet_cracked_asphalt','RAW_ASPHALT',3.0)
LIME=mat('Water-stained plaster',(.36,.39,.31),.82,0,'mat_water_stained_plaster','water_stained_plaster',2.5)
TER=mat('Broken civic aggregate terrazzo',(.25,.27,.23),.65,0,'mat_broken_terrazzo_floor','broken_terrazzo_floor',2.0)
COM=mat('Institutional charcoal service composite',(.14,.18,.17),.64,.32,'mat_futuristic_composite_wall_panels','futuristic_composite',2.4)
SCRATCH=mat('Opaque damaged service window backed pane',(.046,.054,.052),.52,.18,'mat_dirty_glass_cracked','dirty_glass_cracked',1.25)
FAB=mat('Damp reclaimed textile',(.15,.18,.13),.93,0,'mat_fabric_mold_carpet','fabric_mold_carpet',.60)
TILE=mat('Stained sanitary ceramic',(.30,.31,.26),.72,0,'mat_stained_ceramic_tile','stained_ceramic_tile',1.4)
GLASS=mat('Dead glass',(.024,.039,.038),.40,.28)
LIT=mat('glow_a_Pale-yellow tube',(.82,.70,.45),.52,0,emit=3.3)
DARK=mat('Depth and gaskets',(.027,.033,.03),.92)
MOSS=mat('Muted leaves',(.10,.19,.07),.82)
ROOTMAT=mat('Wet roots',(.12,.093,.052),.83)
GLYPH=mat('Faded ochre stencil',(.44,.34,.18),.86)
WET=mat('Shallow rainwater basin',(.047,.058,.049),.18,0)
wp=WET.node_tree.nodes.get('Principled BSDF');wp.inputs['IOR'].default_value=1.333;wp.inputs['Transmission Weight'].default_value=.18;wp.inputs['Coat Weight'].default_value=.40
def tint(m,name,gain,rough=None):
 q=m.copy();q.name=name;nd=q.node_tree.nodes;lk=q.node_tree.links;bs=nd.get('Principled BSDF');orig=bs.inputs['Base Color'].links[0].from_socket
 mix=nd.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(gain,gain,gain,1);lk.new(orig,mix.inputs[1]);lk.new(mix.outputs[0],bs.inputs['Base Color'])
 if rough is not None:
  for link in list(bs.inputs['Roughness'].links):lk.remove(link)
  bs.inputs['Roughness'].default_value=rough
 return q
ROAD=tint(ROAD,'Court Asphalt02 dark damp aggregate',.52,.48)
DAMP=tint(C,'Lower saturated cast concrete',.47,.69)
V=[(-1,-1,-1),(-1,-1,1),(-1,1,-1),(-1,1,1),(1,-1,-1),(1,-1,1),(1,1,-1),(1,1,1)]
F=[(1,3,2,0),(6,7,5,4),(4,5,1,0),(3,7,6,2),(2,6,4,0),(5,7,3,1)]
def mesh(role,n,verts,faces,m,bevel=0):
 d=bpy.data.meshes.new(n);d.from_pydata(verts,[],faces);d.update();o=bpy.data.objects.new(n,d);sc.collection.objects.link(o);d.materials.append(m)
 uv=d.uv_layers.new(name='UVMap');rep=float(m.get('repeat_m',2.5))
 for f in d.polygons:
  axes=[i for i in range(3) if i!=max(range(3),key=lambda j:abs(f.normal[j]))]
  for li in f.loop_indices:
   v=d.vertices[d.loops[li].vertex_index].co;uv.data[li].uv=(v[axes[0]]/rep+.147,v[axes[1]]/rep+.312)
 if bevel:
  b=o.modifiers.new('Worn bevel','BEVEL');b.width=bevel;b.segments=2;b.limit_method='ANGLE'
 if role!='review':groups.setdefault((role,n),[]).append(o)
 return o
def box(role,n,p,size,m,b=.014):
 assert min(size)>0
 return mesh(role,n,[(p[0]+a*size[0]/2,p[1]+c*size[1]/2,p[2]+d*size[2]/2) for a,c,d in V],F,m,min(b,min(size)*.18))
def beam(role,n,a,b,w,d,m):
 a,b=Vector(a),Vector(b);v=b-a;q=v.to_track_quat('Z','Y');p=(a+b)*.5
 return mesh(role,n,[tuple(p+q@Vector((i*w/2,j*d/2,k*v.length/2))) for i,j,k in V],F,m,min(.005,w*.18,d*.18))
def tube(role,n,pts,r,m,sides=10):
 pts=[Vector(p) for p in pts];vs=[];fs=[]
 for i,p in enumerate(pts):
  q=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized().to_track_quat('Z','Y')
  for j in range(sides):
   a=j*math.tau/sides;vs.append(tuple(p+q@Vector((r*math.cos(a),r*math.sin(a),0))))
 for i in range(len(pts)-1):
  for j in range(sides):fs.append((i*sides+j,i*sides+(j+1)%sides,(i+1)*sides+(j+1)%sides,(i+1)*sides+j))
 fs.extend([tuple(range(sides-1,-1,-1)),tuple((len(pts)-1)*sides+j for j in range(sides))])
 o=mesh(role,n,vs,fs,m)
 if True:
  uv=o.data.uv_layers.active
  arc=[0.]
  for a,b in zip(pts,pts[1:]):arc.append(arc[-1]+(b-a).length)
  for f in o.data.polygons:
   if f.index<(len(pts)-1)*sides:
    i=f.index//sides;j=f.index%sides
    coords=[(j/sides,arc[i]),((j+1)/sides,arc[i]),((j+1)/sides,arc[i+1]),(j/sides,arc[i+1])]
    for li,value in zip(f.loop_indices,coords):uv.data[li].uv=value
   else:
    for li in f.loop_indices:
     j=o.data.loops[li].vertex_index%sides;a=j*math.tau/sides
     uv.data[li].uv=(.5+.45*math.cos(a),.5+.45*math.sin(a))
 for f in o.data.polygons:
  if len(f.vertices)==4:f.use_smooth=True
 return o
def cable(role,n,a,b,sag,r,m=M):
 a,b=Vector(a),Vector(b);tube(role,n,[a.lerp(b,j/20)+Vector((0,0,-sag*math.sin(math.pi*j/20))) for j in range(21)],r,m,8)
def slab(role,n,x0,x1,y0,y1,z,th=.23,m=C):
 if x1-x0>.03 and y1-y0>.03:box(role,n,((x0+x1)/2,(y0+y1)/2,z-th/2),(x1-x0,y1-y0,th),m)
def seg(role,n,axis,dep,a,b,lo,hi,m,t=.23):
 if b-a<.025 or hi-lo<.025:return
 box(role,n,((a+b)/2,dep,(lo+hi)/2) if axis=='X' else (dep,(a+b)/2,(lo+hi)/2),(b-a,t,hi-lo) if axis=='X' else (t,b-a,hi-lo),m)
def opened(role,n,axis,dep,a,b,lo,hi,holes,m,t=.28):
 cursor=a
 for u,v,l,h in sorted(holes):
  assert a-.01<=u<v<=b+.01 and lo-.01<=l<h<=hi+.01 and u>=cursor-.01
  seg(role,n,axis,dep,cursor,u,lo,hi,m,t);seg(role,n,axis,dep,u,v,lo,l,m,t);seg(role,n,axis,dep,u,v,h,hi,m,t);cursor=v
 seg(role,n,axis,dep,cursor,b,lo,hi,m,t)
def rail(role,n,a,b,z):
 a,b=Vector((*a,z)),Vector((*b,z));N=max(1,math.ceil((a-b).length/.72))
 for j in range(N+1):
  p=a.lerp(b,j/N);beam(role,n+'Post',p,p+Vector((0,0,1.02)),.043,.043,M)
 for h in (.15,.55,1.02):beam(role,n+'Rail',a+Vector((0,0,h)),b+Vector((0,0,h)),.042,.045,M)
def lantern(role,n,p,aim,ceiling):
 x,y,z=p;box(role,'Housing_'+n,(x,y,z+.075),(.55,.23,.15),M)
 for dx in (-.18,.18):
  assert ceiling-z>.17;box(role,'LampMount',(x+dx,y,(z+.14+ceiling)/2),(.034,.034,ceiling-z-.14+.002),M,0)
 box(role,n,p,(.47,.15,.019),LIT);lights.append({'mesh':n,'xyz':list(p),'aim':list(aim),'color_rgb':[.82,.70,.45]})


# Distinct original Needle Court, 48m tile, three occupied floors. Roll902 .985>.45 no basement.
H=3.52;Y0=-11.8;Y1=11.8;LEFT=(-14.3,-3.2);RIGHT=(3.2,14.0);CX=-4.42;W0=-5.54;W1=-3.32;S=-2.05;N=5.50;RET=-6.75;RRET=5.48
ROOMS=[(Y0+.20,-4.45,-8.15),(-4.45,3.28,-.42),(3.28,Y1-.20,8.20)]
def floorpanel(n,x0,x1,y0,y1,z):
 o=box('interior',n,((x0+x1)/2,(y0+y1)/2,z-.115),(x1-x0,y1-y0,.23),C);o.data.materials.append(TER)
 for f in o.data.polygons:
  if f.normal.z>.9:f.material_index=1
def facade(role,n,axis,dep,a,b,lo,hi,bays,sgn):
 opened(role,n,axis,dep,a,b,lo,hi,[(u,v,l,h) for u,v,l,h,sty in bays],C,.29)
 for i,(u,v,l,h,sty) in enumerate(bays):
  mid=(u+v)/2;w=v-u
  def pl(tag,x,z,width,depth,height,mat,off=0):
   pos=(x,dep+sgn*off,z) if axis=='X' else (dep+sgn*off,x,z);size=(width,depth,height) if axis=='X' else (depth,width,height)
   box(role,f'{n}_{i}_'+tag,pos,size,mat)
  for q in (u,v):pl('DeepJamb',q,(l+h)/2,.15,.46,h-l+.09,RIB)
  pl('Head',mid,h+.065,w+.17,.47,.15,M,.04)
  if sty=='door':continue
  pl('Sill',mid,l-.065,w+.18,.54,.14,C,.10)
  if sty=='glass':
   for j in range(2):pl('Pane',u+(j+.5)*w/2,(l+h)/2,w/2-.045,.07,h-l-.11,SCRATCH if i%4==1 and j==0 else GLASS,-.06)
   pl('Mullion',mid,(l+h)/2,.045,.15,h-l-.09,M,.06)
  elif sty=='shutter':
   pl('SealedRecess',mid,(l+h)/2,w-.09,.07,h-l-.12,DARK,-.06)
   for j in range(int((h-l)/.135)):pl('ShutterLath',mid,l+.065+j*.135,w-.09,.16,.10,CORR,.07)
   pl('RollHousing',mid,h+.13,w+.15,.35,.25,PAT,.16)
  else:
   pl('DarkBacking',mid,(l+h)/2,w-.08,.09,h-l-.09,GLASS,-.05)
   for j in range(5):
    if j%4!=2:pl('ScavengedPanel',mid,l+.13+j*(h-l-.27)/5,w-.11,.09,.25,PAT if (j+i)%2 else M,.105)
   for q in (u+.14,v-.14):pl('Bars',q,(l+h)/2,.055,.11,h-l,M,.19)
for k in range(3):
 z=k*H
 if k==0:floorpanel('LeftGroundSlab',*LEFT,Y0,Y1,z)
 else:
  floorpanel('LeftSouthSlab',*LEFT,Y0,S,z);floorpanel('LeftNorthSlab',*LEFT,N-.30,Y1,z)
  floorpanel('LeftWestSlab',LEFT[0],W0,S,N,z);floorpanel('LeftEastSlab',W1,LEFT[1],S,N,z)
  for x in (W0,W1):rail('interior','StairWellSide',(x,S+.07),(x,N-.41),z)
  if k==2:rail('interior','WellTopGuard',(W0,S),(W1,S),z)
 floorpanel('RightFloorSlab',*RIGHT,Y0,Y1,z)
 for side,ab,dep,part,ret,sgn in [('L',LEFT,-3.2,-8.15,RET,1),('R',RIGHT,3.2,7.45,RRET,-1)]:
  outer=ab[0] if side=='L' else ab[1];outsign=-1 if side=='L' else 1;ob=[]
  for j,(a,b,y) in enumerate(ROOMS):
   ob.append((y-(.97+.12*((j+k)%2)),y+(.82+.13*((j+2*k)%2)),z+.87,z+2.67,'glass' if (j+k+(side=='R'))%3 else 'board'))
  facade('shell',side+'OuterFacade','Y',outer,Y0,Y1,z,z+H,ob,outsign)
  if k==0:
   bays=[(-9.24,-7.04,z,z+2.43,'door'),(-5.61,-3.78,z+.88,z+2.61,'board' if side=='R' else 'shutter'),(-.72,1.18,z+.81,z+2.66,'glass'),(3.2,5.03,z+.89,z+2.61,'board'),(7.70,9.60,z,z+2.50,'door')]
   for yy in (-8.14,8.65):doors.append({'name':f'{side}_AlleyEntry_{yy}','xyz':[dep,yy,z],'width':2.2 if yy<0 else 1.90,'height':2.43 if yy<0 else 2.50,'axis':'X'})
  else:
   bays=[(-10.44,-8.40,z+.81,z+2.75,'glass'),(-5.81,-3.63,z+.76,z+2.66,'board' if (k+(side=='R'))%2 else 'glass'),(-.82,1.21,z+.78,z+2.67,'glass'),(3.12,5.06,z+.94,z+2.65,'glass' if side=='R' else 'shutter'),(7.7,9.6,z,z+2.50,'door')]
   doors.append({'name':f'{side}_BridgeDoor_{k}','xyz':[dep,8.65,z],'width':1.90,'height':2.50,'axis':'X'})
  facade('shell',side+'CourtFacade','Y',dep,Y0,Y1,z,z+H,bays,sgn)
  for y,ysign in ((Y0,-1),(Y1,1)):
   a,b=ab;xx=a+2.1;xx2=b-2.1
   facade('shell',side+'EndFacade','X',y,a,b,z,z+H,[(xx-.88,xx+.93,z+.77,z+2.56,'board' if (k+(side=='R'))%2 else 'glass'),(xx2-.86,xx2+.93,z+.91,z+2.72,'shutter' if y==Y0 and k==0 else 'glass')],ysign)
  for j,(a,b,dy) in enumerate(ROOMS):
   opened('interior',side+'RoomSpine','Y',part,a,b,z,z+H-.23,[(dy-.65,dy+.65,z,z+2.31)],LIME,.19)
   doors.append({'name':f'{side}_Unit_{k}_{j}','xyz':[part,dy,z],'width':1.30,'height':2.31,'axis':'X'})
   for yy in (dy-.69,dy+.69):box('interior','DoorJamb',(part,yy,z+1.14),(.27,.10,2.28),M)
   box('interior','DoorHead',(part,dy,z+2.36),(.29,1.45,.10),M)
   ex=part+(-1.68 if side=='L' else 1.68);routes[f'{side}_unit_{k}_{j}']=[[ret,dy,z],[part,dy,z],[ex,dy,z]]
   cx=ab[0]+.80 if side=='L' else ab[1]-.80;cy=dy+2.05;box('interior','CacheSupport',(cx,cy,z+.043),(.65,.54,.086),M);slots.append({'name':f'{side}_Cache_{k}_{j}','xyz':[cx,cy,z+.086]})
  for y in (-4.45,3.28):seg('interior',side+'UnitDivider','X',y,min(part,outer)+.16,max(part,outer)-.16,z,z+H-.23,C,.20)
  routes[f'{side}_corridor_{k}']=[[ret,-8.14,z],[ret,-.42,z],[ret,8.65,z]]
  routes[f'{side}_rear_link_{k}']=[[ret,8.65,z],[dep,8.65,z]]
  if k==0:routes[f'{side}_entry_ground']=[[0,-8.14,0],[dep,-8.14,0],[ret,-8.14,0]]
  for x in (outer+(.40 if side=='L' else -.40),part+(-.42 if side=='L' else .42)):
   for y in (Y0+.38,Y1-.38):box('interior','BearingPier',(x,y,z+H*.5),(.42,.49,H),C)
  lantern('interior',f'Lantern_{side}_Shared{k}',(ret,6.88,z+3.03),(ret,4.70,z+1.32),z+H-(.27 if k==2 else .23))
 if k<2:
  step=(N-S)/22;pts=[]
  for i in range(22):
   y=S+(i+.5)*step;h=z+(i+1)*H/22;pts.append([CX,y,h]);treads.append([CX,y,h]);box('interior','StairTread',(CX,y,h-.08),(1.94,step+.006,.16),M)
   if i%4==0 and i<20:
    for x in (CX-.93,CX+.93):beam('interior','StairGuardPost',(x,y,h),(x,y,h+.97),.046,.046,M)
  for x in (CX-.93,CX+.93):
   beam('interior','BearingStringer',(x,S-.05,z-.047),(x,N+.05,z+H-.13),.13,.16,M);beam('interior','StairHandrail',(x,S,z+.97),(x,N-.40,z+H+.97-.40*H/(N-S)),.045,.045,M)
  routes[f'flight_{k}']=[[CX,S-.30,z]]+pts+[[CX,N+.38,z+H]]
 routes[f'left_return_{k}']=[[CX,N+.38,z],[RET,N+.38,z],[RET,S-.62,z],[CX,S-.62,z],[CX,S-.30,z]]
 if k:
  slab('interior','PlayableBridgeDeck',-3.30,3.30,7.70,9.60,z,.21,M)
  for y in (7.74,9.56):
   rail('interior','BridgeSafeRail',(-3.19,y),(3.19,y),z);beam('shell','BridgeBearingGirder',(-3.34,y,z-.26),(3.34,y,z-.26),.18,.24,M)
  for x in (-3.17,3.17):
   for y in (7.85,9.45):
    box('shell','BridgeWallLedger',(x,y,z-.19),(.29,.31,.34),M);beam('shell','BridgeCompressionKnee',(x,y,z-.91),(x+(-.68 if x>0 else .68),y,z-.30),.11,.12,M)
  routes[f'crossbridge_{k}']=[[RET,8.65,z],[-3.2,8.65,z],[0,8.65,z],[3.2,8.65,z],[RRET,8.65,z]]
routes['central_ground_alley']=[[0,Y0-1.20,0],[0,-8.14,0],[0,0,0],[0,8.65,0],[0,Y1,0]]
routes['cross_ground']=[[RET,8.65,0],[-3.2,8.65,0],[0,8.65,0],[3.2,8.65,0],[RRET,8.65,0]]
# True recessed court paving rather than a flat puddle decal.
basins=[(-2.35,-3.45,.42,1.25),(2.35,3.8,.40,1.0),(-2.30,10.2,.36,.68)]
def gz(x,y):
 z=0.
 for cx,cy,rx,ry in basins:
  d=((x-cx)/rx)**2+((y-cy)/ry)**2
  if d<1:z=min(z,-.075*(1-d))
 return z
NX=40;NY=140
verts=[(-3.2+i*6.4/NX,Y0-1.45+j*(Y1-Y0+1.57)/NY,gz(-3.2+i*6.4/NX,Y0-1.45+j*(Y1-Y0+1.57)/NY)) for j in range(NY+1) for i in range(NX+1)];faces=[]
for j in range(NY):
 for i in range(NX):
  a=j*(NX+1)+i;faces.append((a,a+1,a+NX+2,a+NX+1))
mesh('shell','CourtPavedAsphalt',verts,faces,ROAD);slab('shell','CourtSubgrade',-3.2,3.2,Y0-1.45,Y1+.12,-.10,.16,C)
for cx,cy,rx,ry in basins:
 v=[(cx,cy,-.033)]
 for j in range(31):
  a=j*math.tau/31;f=.64+.11*math.sin(5*a)+.05*math.sin(9*a);v.append((cx+math.cos(a)*rx*f,cy+math.sin(a)*ry*f,-.033))
 mesh('shell','ActualShallowPool',v,[(0,j+1,1+(j+1)%31) for j in range(31)],WET)
for x in (-2.75,2.75):
 for j in range(25):
  y=Y0+.4+j*.92
  if -9.35<y<-6.95 or 7.6<y<9.68:continue
  box('shell','BrokenGutterCurb',(x,y,.032),(.19,.73,.064),C)
  if j%5==1:
   box('shell','DrainFrame',(x,y,.043),(.31,.36,.086),M)
   for k in range(4):box('shell','DrainSlot',(x,y-.13+k*.087,.089),(.24,.032,.009),DARK,0)
for x0,x1 in (LEFT,RIGHT):slab('shell','StreetSidewalk',x0,x1,Y0-1.45,Y0,0,.20,C)

# Real side cages, structural seats, anchored utilities and irregular overlapping lines through tight court.
for side,dep,sgn,levels in [('L',-3.2,1,[(1,-10.65,-8.0),(2,-5.82,-3.15)]),('R',3.2,-1,[(1,-3.55,-.91),(2,-10.45,-7.78)])]:
 for k,a,b in levels:
  z=k*H+.055;edge=dep+sgn*.70
  slab('shell','ScenicCageBalcony',min(dep,edge),max(dep,edge),a,b,z,.17,M);box('shell','CageBearingLedger',(dep+sgn*.09,(a+b)/2,z-.16),(.24,b-a+.08,.21),M)
  for y in (a+.16,b-.16,(a+b)/2):
   beam('shell','CageWallSeat',(dep+sgn*.11,y,z-.76),(edge-sgn*.06,y,z-.12),.09,.09,M);beam('shell','CageTie',(dep+sgn*.10,y,z+1.42),(edge,y,z+.10),.040,.039,M)
  rail('shell','CageFrontGuard',(edge,a),(edge,b),z)
  for y in (a,b):rail('shell','CageReturn',(dep,y),(edge,y),z)
  for j in range(int((b-a)/.46)):
   if j%3:box('shell','CagePatchedMetal',(edge+sgn*.025,a+.23+j*.46,z+.47),(.052,.41,.72),PAT if j%2 else CORR)
 for y in (-11.05,-6.46,2.48,6.78):
  tube('shell','CourtServiceRiser',[(dep+sgn*.21,y,.20),(dep+sgn*.21,y,5.50),(dep+sgn*.27,y+.14,5.70),(dep+sgn*.27,y+.14,10.47)],.058,M,12)
  for z in (1.2,2.8,4.3,6.2,8.1,10.1):box('shell','PipeWallClamp',(dep+sgn*.14,y,z),(.18,.22,.13),M)
 for y,z in ([(-9.8,4.16),(-3.8,4.12),(1.9,7.85),(5.7,7.82)] if side=='L' else [(-6.40,4.45),(-.12,4.06),(-.14,7.80),(6.85,7.91),(5.35,7.89)]):
  box('shell','SalvagedAC',(dep+sgn*.40,y,z),(.53,.68,.55),PAT);box('shell','ACFanRecess',(dep+sgn*.695,y,z),(.047,.48,.43),DARK)
  for j in range(6):box('shell','ACVentBars',(dep+sgn*.73,y,z-.18+j*.075),(.036,.47,.025),M)
  for yy in (y-.23,y+.23):beam('shell','ACLoadMount',(dep+sgn*.11,yy,z-.51),(dep+sgn*.61,yy,z-.27),.06,.06,M)
 for k in range(3):
  z=k*H
  for a,b in [(Y0,-5.80),(-5.27,2.69),(3.22,Y1)]:box('shell','CourtTransferBand',(dep+sgn*.17,(a+b)/2,z+H-.18),(.39,b-a,.23),RIB)
# Distinct half canopies shelter the frontage, leaving 3m center opening.
for x0,x1,cy in [(-3.18,-1.55,-11.32),(1.50,3.18,-10.58)]:
 slab('shell','ShelterHalfCanopy',x0,x1,cy-.65,cy+.69,2.78,.13,M);xwall=-3.2 if x0<0 else 3.2;outer=x1 if x0<0 else x0
 for y in (cy-.52,cy+.53):beam('shell','CanopyWallBrace',(xwall,y,2.02),(outer,y,2.67),.08,.08,M)
for x,y,z in [(-3.18,-10.97,4.76),(3.18,-8.93,6.63)]:
 sign=1 if x<0 else -1
 box('shell','Blade_CourtDirectory',(x+sign*.58,y,z),(1.08,.13,1.86),COM)
 for zz in (z-.62,z+.62):beam('shell','BladeWallSocket',(x,y,zz),(x+sign*.65,y,zz),.09,.09,M)
 for i in range(3):
  zz=z+.53-i*.53;yy=y-.081
  for a,b in [((x+sign*.26,yy,zz+.13),(x+sign*.91,yy,zz+.13)),((x+sign*.91,yy,zz+.13),(x+sign*.40,yy,zz-.13)),((x+sign*.40,yy,zz-.13),(x+sign*.87,yy,zz-.13)) if i%2 else ((x+sign*.26,yy,zz+.13),(x+sign*.26,yy,zz-.13))]:beam('shell','Blade_CourtGlyph',a,b,.027,.024,GLYPH)
lantern('shell','Lantern_WestAdmission',(-2.25,-11.32,2.39),(-2.0,-10.2,.84),2.65)
# East shelter is abandoned/unpowered; mount a dead vandalized fixture only.
box('shell','DeadLampHousing',(2.20,-10.58,2.53),(.37,.16,.14),M)
for x in (2.10,2.30):box('shell','DeadLampMount',(x,-10.58,2.60),(.04,.04,.10),M,0)
for i,y in enumerate((-10.49,-7.04,-3.1,1.6,5.9)):
 for j in range(3 if i%2 else 5):
  a=(-3.07,y+j*.09,7.68+.16*j+(i%2)*.30);b=(3.07,y+.41+j*.09,7.92+.11*j)
  cable('shell','CrossCourtServiceWire',a,b,.40+.12*j,.016+.001*j)
  for p in (a,b):box('shell','WireSocket',(p[0]+(-.11 if p[0]<0 else .11),p[1],p[2]),(.16,.18,.19),M)
# Torn cloth attached to a real line, no simulated floating drapes.
a=(-3.07,-1.45,5.66);b=(3.07,-.84,5.92);cable('shell','LaundryLine',a,b,.34,.012)
for t in (.17,.34,.55,.72):
 q=Vector(a).lerp(Vector(b),t)+Vector((0,0,-.34*math.sin(math.pi*t)));w=.47 if t<.5 else .63;h=.47 if t>.5 else .65
 v=[tuple(q+Vector((-w/2,0,0))),tuple(q+Vector((w/2,.02,0))),tuple(q+Vector((w*.47,.045,-h))),tuple(q+Vector((-.03,.11,-h+.06))),tuple(q+Vector((-w*.45,.04,-h)))]
 mesh('shell','TornLaundryCloth',v,[(0,1,3),(1,2,3),(0,3,4)],FAB)
 for x in (-w*.40,w*.40):box('shell','LaundryClip',tuple(q+Vector((x,0,.017))),(.045,.04,.085),PAT)
Z=3*H
for ab in (LEFT,RIGHT):
 slab('shell','StructuralRoof',*ab,Y0,Y1,Z,.27,C)
 for y in (Y0,Y1):
  a,b=ab;box('shell','RaggedParapet',((a+b)/2,y,Z+.32),(b-a,.27,.64),C)
 for x in ab:
  for a,b in [(Y0,-5.4),(-4.82,3.6),(4.22,Y1)]:box('shell','BrokenSideParapet',(x,(a+b)/2,Z+.32),(.27,b-a,.64),C)
# Two different crooked roof workshop profiles and tanks, actually seated on roof.
for side,x0,x1,y0,y1,height in [('L',-13.7,-8.6,-10.9,-4.2,2.50),('R',7.20,13.4,3.6,10.8,3.05)]:
 for x in (x0+.18,x1-.18):
  for y in (y0+.17,y1-.17):box('shell','RoofExtensionPost',(x,y,Z+height*.5),(.19,.20,height),M)
 for x in (x0,x1):seg('shell','RoofPatchWall','Y',x,y0,y1,Z,Z+height*.85,CORR,.14)
 for y in (y0,y1):
  for j in range(int((x1-x0)/.62)):
   if (j+(side=='R'))%4:box('shell','RoofMismatchedPanel',(x0+.31+j*.62,y,Z+height*.43),(.58,.14,height*.86),PAT if j%2 else CORR)
 for j in range(int((x1-x0)/.28)):
  if j==5 and side=='L':continue
  x=x0+.14+j*.28;beam('shell','SlopingRoofSheet',(x,y0-.16,Z+height+.14),(x,y1+.18,Z+height-.17),.29,.068,CORR if j%5 else PAT)
 for y in (y0+.12,y1-.12):beam('shell','RoofSheetBearing',(x0-.1,y,Z+height-.09),(x1+.10,y,Z+height-.09),.13,.13,M)
for cx,cy,rad in [(-10.2,5.8,1.13),(10.2,-5.8,.82)]:
 for x in (cx-rad*.61,cx+rad*.61):
  for y in (cy-rad*.61,cy+rad*.61):
   box('shell','WaterTankBearing',(x,y,Z+.12),(.43,.43,.24),C);beam('shell','TankLeg',(x,y,Z+.24),(x,y,Z+1.38),.11,.115,M);beam('shell','TankKnee',(x,y,Z+.24),(cx,cy,Z+1.33),.075,.075,M)
 tube('shell','SteelWaterTank',[(cx,cy,Z+1.38),(cx,cy,Z+3.0)],rad,M,36);tube('shell','TankCap',[(cx,cy,Z+2.97),(cx,cy,Z+3.10)],rad+.04,PAT,36)
 for zz in (Z+1.48,Z+2.05,Z+2.92):tube('shell','TankSteelBand',[(cx,cy,zz-.04),(cx,cy,zz+.04)],rad+.025,PAT,36)
 tube('shell','TankDownpipe',[(cx+rad,cy,Z+1.70),(cx+rad+.17,cy,Z+1.60),(cx+rad+.17,cy,Z+.32),(cx+rad+.65,cy,Z+.32)],.047,M,10)
for x,y in [(-4.52,1.45),(4.55,-1.4),(5.2,-3.0)]:
 box('shell','RoofUtilityFoot',(x,y,Z+.12),(1.18,1.08,.24),C);box('shell','RoofHVACCase',(x,y,Z+.64),(1.01,.88,.79),PAT)
 for j in range(5):box('shell','RoofHVACLouver',(x,y-.47,Z+.37+j*.13),(.88,.07,.055),M)
for x,y in [(-12.95,10.70),(12.91,-10.69)]:
 box('shell','AntennaPad',(x,y,Z+.11),(.55,.55,.22),C);tube('shell','DeadAntenna',[(x,y,Z+.21),(x,y,Z+4.18)],.045,M,10)
 for zz in (Z+2.62,Z+3.44,Z+3.92):beam('shell','AntennaReceiver',(x-.63,y,zz),(x+.62,y,zz),.03,.031,M)
 for dx,dy in [(-.65,-.92),(.65,.78)]:cable('shell','AntennaGuy',(x,y,Z+3.37),(x+dx,y+dy,Z+.16),.10,.010)
# Local rooted utility troughs and irregular creeping growth; anchor plants to actual projections.
for x,y,z,sgn in [(-2.77,-9.4,H+.08,1),(2.81,-2.10,H+.08,-1),(-2.95,5.6,Z+.09,1),(2.94,-8.9,2*H+.09,-1)]:
 box('shell','RootedTrough',(x,y,z+.11),(.48,1.16,.22),M);box('shell','TroughSoil',(x,y,z+.235),(.40,1.04,.06),ROOTMAT)
 for i in range(7):
  pos=Vector((x+sgn*.19,y+R.uniform(-.45,.45),z+.28))
  for j in range(R.randint(7,12)):
   q=pos+Vector((sgn*R.uniform(-.015,.055),R.uniform(-.105,.11),-R.uniform(.11,.24)));tube('shell','IvyRootStem',[pos,q],.011,ROOTMAT,6)
   for sig in (-1,1):
    w=q+Vector((sgn*.034,sig*.075,-.03));mesh('shell','IvyLeaf',[tuple(q),tuple(w+Vector((.035,0,.05))),tuple(w+Vector((0,sig*.07,-.014))),tuple(w+Vector((-.035,0,-.063)))],[(0,1,2),(0,2,3)],MOSS)
   pos=q
# Human-scale focal furniture, lower complexity than civic archive; every unit has a real purposeful grouped set.
def bench_table(x,y,z,w=1.42):
 box('interior','TableTop',(x,y,z+.80),(w,.70,.085),WOOD)
 for xx in (x-w*.39,x+w*.39):
  for yy in (y-.26,y+.26):beam('interior','TableLeg',(xx,yy,z+.015),(xx,yy,z+.76),.061,.06,M)
 for j in range(3):box('interior','ThinPaperStack',(x-.35+j*.19,y-.12+j*.05,z+.854+j*.008),(.15,.21,.012),LIME,.001)
 for j in range(2):tube('interior','TableCup',[(x+.25+j*.19,y-.16,z+.844),(x+.25+j*.19,y-.16,z+.97)],.056,M,16)
def shelf(x,y,z,w=1.30):
 for xx in (x-w*.45,x+w*.45):
  for yy in (y-.22,y+.22):box('interior','StorageRackLeg',(xx,yy,z+.95),(.06,.06,1.9),M)
 for j in range(4):
  zz=z+.16+j*.45;box('interior','StainedShelf',(x,y,zz),(w,.52,.065),M)
  for i in range(4):
   if (i+j)%4==1:continue
   xx=x-w*.39+i*w*.26
   if (i+j)%2:
    tube('interior','FoodTin',[(xx,y-.05,zz+.035),(xx,y-.05,zz+.245)],.068,M,14);tube('interior','TinCap',[(xx,y-.05,zz+.24),(xx,y-.05,zz+.257)],.074,PAT,14)
   else:
    box('interior','Parcel',(xx,y-.025,zz+.14),(.19,.32,.21),WOOD);box('interior','ParcelBand',(xx,y-.195,zz+.14),(.17,.018,.048),LIME)
def stool(x,y,z):
 tube('interior','StoolSeat',[(x,y,z+.42),(x,y,z+.47)],.24,WOOD,24)
 for a in (0,math.tau/3,math.tau*2/3):
  xx=x+math.cos(a)*.17;yy=y+math.sin(a)*.17;beam('interior','StoolLeg',(xx,yy,z+.02),(x+math.cos(a)*.13,y+math.sin(a)*.13,z+.415),.042,.042,M)
def kitchen(x,y,z):
 box('interior','GalleyBase',(x,y,z+.44),(2.60,.66,.88),PAT)
 for dx in (-.85,0,.84):
  box('interior','GalleyDrawer',(x+dx,y-.349,z+.42),(.76,.04,.70),COM);beam('interior','GalleyPull',(x+dx-.14,y-.385,z+.67),(x+dx+.15,y-.385,z+.67),.027,.027,M)
 # Actual countertop cutout from four physical surrounding surfaces and basin metal walls.
 a=x-1.22;b=x+1.22;u=x-.91;v=x-.28;front=y-.38;back=y+.39
 for x0,x1,y0,y1 in [(a,u,front,back),(v,b,front,back),(u,v,front,y-.22),(u,v,y+.21,back)]:slab('interior','KitchenWorktop',x0,x1,y0,y1,z+.95,.065,TILE)
 xx=(u+v)/2;box('interior','SinkBottom',(xx,y,z+.78),(v-u,.43,.055),M)
 for q in (u,v):box('interior','SinkWall',(q,y,z+.85),(.045,.43,.15),M)
 for yy in (y-.21,y+.21):box('interior','SinkWall',(xx,yy,z+.85),(v-u,.045,.15),M)
 tube('interior','SinkTap',[(xx,y+.28,z+.95),(xx,y+.28,z+1.23),(xx,y+.07,z+1.23),(xx,y+.07,z+1.17)],.027,M,10)
 for xx in (x+.18,x+.80):
  tube('interior','ColdHotplateRing',[(xx,y,z+.952),(xx,y,z+.986)],.19,M,24)
  for j in range(4):
   a=j*math.pi/2;beam('interior','ColdPotSupport',(xx+math.cos(a)*.11,y+math.sin(a)*.11,z+.99),(xx+math.cos(a)*.22,y+math.sin(a)*.22,z+.99),.035,.035,M)
 tube('interior','AbandonedCookingPot',[(x+.80,y,z+1.01),(x+.80,y,z+1.22)],.135,M,28);tube('interior','PotLid',[(x+.80,y,z+1.215),(x+.80,y,z+1.24)],.145,PAT,28);box('interior','PotLidHandle',(x+.80,y,z+1.27),(.073,.061,.05),DARK)
 shelf(x-1.25,y+2.45,z,1.6)
 # Functional utensils with anchored wall rail above sink, distinct table and dish stack.
 beam('interior','UtensilRail',(x-1.10,y-.48,z+1.48),(x-.10,y-.48,z+1.48),.035,.03,M)
 for xx in (x-1.10,x-.10):
  beam('interior','UtensilSupportPost',(xx,y-.34,z+.95),(xx,y-.34,z+1.48),.034,.034,M)
  beam('interior','UtensilSupportReach',(xx,y-.34,z+1.48),(xx,y-.48,z+1.48),.034,.034,M)
 for j in range(3):
  xx=x-.98+j*.29;beam('interior','UtensilRailAnchor',(xx,y-.50,z+1.48),(xx,y-.38,z+1.48),.03,.035,M)
  tube('interior','HookedUtensil',[(xx,y-.49,z+1.49),(xx,y-.53,z+1.40),(xx,y-.54,z+1.20)],.013,M,8)
  tube('interior','UtensilHead',[(xx,y-.54,z+1.17),(xx,y-.54,z+1.22)],.055,M,12)
 for j in range(3):tube('interior','StackedCeramicPlate',[(x-.03,y+.10,z+.958+j*.027),(x-.03,y+.10,z+.983+j*.027)],.105,TILE,24)
for k in range(3):
 z=k*H
 for side,x in [('L',-11.2),('R',10.8)]:
  for j,(_,_,dy) in enumerate(ROOMS):
   if k==0 and j==0 and side=='L':
    kitchen(x,-10.35,z);bench_table(x,-6.25,z);stool(x+.34,-5.65,z);lantern('interior','Lantern_CourtKitchen',(x,-8.2,z+3.03),(x,-10.1,z+.95),z+H-.23)
   elif k==0 and j==0 and side=='R':
    shelf(x,-6.62,z);bench_table(x,-10.62,z);stool(x-.38,-5.55,z);lantern('interior','Lantern_RepairRoom',(x,-8.0,z+3.03),(x,-10.0,z+.85),z+H-.23)
   elif (j+k+(side=='R'))%3==1:
    shelf(x,dy+2.45,z);bench_table(x,dy-2.05,z);stool(x,dy-1.30,z)
   else:
    shelf(x,dy+2.44,z,1.1);bench_table(x,dy-2.13,z,1.07)
 if k:
  lantern('interior',f'Lantern_UpperFlat{k}',(-11.25,-.72,z+3.03),(-11.2,-.52,z+.68),z+H-(.27 if k==2 else .23))
  box('interior','FlatNightstand',(-12.65,.93,z+.31),(.48,.42,.62),WOOD)
  box('interior','NightstandTop',(-12.65,.93,z+.645),(.54,.47,.07),M)
  tube('interior','NightstandCup',[(-12.60,.93,z+.68),(-12.60,.93,z+.81)],.068,M,16)
# Mounted stair landing fixtures under real floor slabs, not in central stair opening.
for k in (0,1):
 z=k*H;lantern('interior',f'Lantern_StairLanding{k}',(RET,N+.64,z+3.04),(CX,N+.38,z+.20),z+H-.23)
kit=ROOT/'kit_interior_dressing_junk_and_scavenger_camp';fbx=kit/'caretaker_camp_kit.fbx';place=kit/'placement_and_materials.json'
assert hashlib.sha256(fbx.read_bytes()).hexdigest()=='09cee1fac8a9882314477b938e0b93d31cc7a253b0ae55a4806a73b17b94b65f'
assert hashlib.sha256(place.read_bytes()).hexdigest()=='22538b391dbd1907c54129eac2c6c5c8683237c8f859044ece138379a3e3e5af'
atlas=json.loads(place.read_text())['objects'];pre=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=str(fbx));imported=[o for o in bpy.data.objects if o not in pre];templates={}
for o in imported:
 n=o.name.split('.')[0]
 if o.type=='MESH' and n in atlas and atlas[n]['group'] in ('Bedroll_Bunk','Supply_Crates','Junk_Bags'):
  d=o.data.copy();d.transform(o.matrix_world);d.transform(Matrix.Translation(-Vector(atlas[n]['anchor_atlas_m'])))
  bounds=atlas[n]['local_bounds_m'];mins=[min(v.co[i] for v in d.vertices) for i in range(3)];maxs=[max(v.co[i] for v in d.vertices) for i in range(3)]
  assert max(abs(mins[i]-bounds[0][i]) for i in range(3))<.12 and max(abs(maxs[i]-bounds[1][i]) for i in range(3))<.12,(n,mins,maxs,bounds)
  for i,old in enumerate(d.materials):
   nold=old.name.lower() if old else '';d.materials[i]=FAB if atlas[n]['group'] in ('Bedroll_Bunk','Junk_Bags') else WOOD if 'wood' in nold else PAT
  templates[n]=d
for o in imported:
 if o.name in bpy.data.objects:bpy.data.objects.remove(o,do_unlink=True)
assert len(templates)==6,sorted(templates)
# Remove unused import-side data so native contains only asset-bound or explicitly retained stage maps.
for m in list(bpy.data.materials):
 if not m.users and m not in (ROAD,WET,C,RIB,M,CORR,PAT,WOOD,LIME,GLASS,LIT,DARK,MOSS,ROOTMAT,GLYPH,DAMP):bpy.data.materials.remove(m)
for im in list(bpy.data.images):
 if not im.users and im.name not in maps:bpy.data.images.remove(im)
def donor(role,group,target,rot=0):
 q=Matrix.Rotation(rot,4,'Z');tag=f'Donor_{group}_{len(donor_used):03d}';allv=[]
 for n,d0 in sorted(templates.items()):
  if atlas[n]['group']!=group:continue
  d=d0.copy();d.transform(Matrix.Translation(Vector(target))@q);o=bpy.data.objects.new('CC0_'+n,d);sc.collection.objects.link(o)
  if role!='review':groups.setdefault((role,tag+'_'+n),[]).append(o)
  allv.extend(v.co.copy() for v in d.vertices)
 if role!='review':donor_used.append({'tag':tag,'role':role,'at':list(target),'from':'caretaker_camp_kit.fbx','expected_world_bounds':[[min(v[i] for v in allv) for i in range(3)],[max(v[i] for v in allv) for i in range(3)]]})


# Exact original CC0 beds, crates, grounded refuse in coherent room clusters; no flagged source.
for k in (1,2):
 z=k*H
 for x,dy,rot in [(-12.25,-8.0,math.pi/2),(-12.12,-.42,math.pi/2),(12.78,8.1,-math.pi/2)]:donor('interior','Bedroll_Bunk',(x,dy,z),rot)
 for x,y,rot in [(-12.25,9.65,.09),(12.65,-9.8,math.pi/2),(11.8,1.85,0)]:donor('interior','Supply_Crates',(x,y,z),rot)
for x,y,a in [(-12.45,8.95,0),(12.60,7.23,-.15),(12.4,-1.91,math.pi/2),(-12.3,1.76,0)]:donor('interior','Supply_Crates',(x,y,0),a)
for x,y,a in [(-2.26,-10.3,.20),(2.25,-5.84,-.35),(2.30,6.18,.18),(-2.35,9.82,0)]:donor('shell','Junk_Bags',(x,y,0),a)
# Existing verified bench B exact original/local CC0 tool art; verified actual map paths, no copies.
bf=ROOT/'prop_workshop_bench_and_tools/B_corner_salvage_table_with_ajar_catch_tray.fbx'
assert hashlib.sha256(bf.read_bytes()).hexdigest()=='b63a0509628171fd30abbd113091d9c478bce28abeb4704bc6b16f8cfa75e307'
pre=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=str(bf));obs=[o for o in bpy.data.objects if o not in pre];templates_b=[]
for o in obs:
 if o.type!='MESH':continue
 d=o.data.copy();d.transform(o.matrix_world);templates_b.append((o.name,d))
 for ma in d.materials:
  for n in ma.node_tree.nodes if ma and ma.use_nodes else []:
   if n.type!='TEX_IMAGE' or not n.image:continue
   src=bf.parent/Path(n.image.filepath).name;key=src.relative_to(ROOT).as_posix()
   assert key in PINNED_SOURCE_MAPS and hashlib.sha256(src.read_bytes()).hexdigest()==PINNED_SOURCE_MAPS[key],key
   im=bpy.data.images.load(str(src),check_existing=True);assert tuple(im.size)==(2048,2048)
   im.colorspace_settings.name='sRGB' if 'albedo' in src.name else 'Non-Color';n.image=im
mins=[min(v.co[i] for n,d in templates_b for v in d.vertices) for i in range(3)];maxs=[max(v.co[i] for n,d in templates_b for v in d.vertices) for i in range(3)]
assert max(abs(a-b) for a,b in zip(mins,[-.83,-.392,-.003]))<.025 and max(abs(a-b) for a,b in zip(maxs,[.83,.392,1.1695]))<.025,(mins,maxs)
for o in obs:
 if o.name in bpy.data.objects:bpy.data.objects.remove(o,do_unlink=True)
for x,y,z,rot in [(12.88,-10.20,.003,-math.pi/2),(12.86,8.95,H+.003,-math.pi/2)]:
 tag=f'Donor_Bench_{len(donor_used):03d}';allv=[]
 for nm,d0 in templates_b:
  d=d0.copy();d.transform(Matrix.Translation(Vector((x,y,z)))@Matrix.Rotation(rot,4,'Z'));nm1=tag+'_'+nm;o=bpy.data.objects.new(nm1,d);sc.collection.objects.link(o);groups.setdefault(('interior',nm1),[]).append(o);allv.extend(v.co.copy() for v in d.vertices)
 donor_used.append({'tag':tag,'role':'interior','at':[x,y,z],'from':bf.name,'expected_world_bounds':[[min(v[i] for v in allv) for i in range(3)],[max(v[i] for v in allv) for i in range(3)]]})
# Irregular wet lower-wall patches within solid piers, no cover over doors.
for x,sgn,ys in [(-3.2,1,[-11.0,-6.10,2.35,10.65]),(3.2,-1,[-11.1,-6.25,-2.20,5.94,10.75])]:
 for y in ys:
  w=.48+R.random()*.32;h=.33+R.random()*.27;xx=x+sgn*.151
  mesh('shell','RisingDampPlinth',[(xx,y-w/2,.012),(xx,y+w/2,.012),(xx,y+w*.38,h*.64),(xx,y+.05,h),(xx,y-w*.32,h*.64)],[(0,1,3),(1,2,3),(0,3,4)],DAMP)
# One real sheltered communal salvage shrine in an off-route alcove.
x=-2.41;y=-1.82
box('shell','SalvageCabinet',(x,y,.58),(1.02,1.34,1.16),PAT)
box('shell','SalvageCabinetTop',(x,y,1.19),(1.08,1.42,.08),M)
for yy in (y-.34,y+.34):
 box('shell','CabinetInsetDoor',(x+.525,yy,.62),(.037,.62,.92),COM)
 beam('shell','CabinetReclaimedPull',(x+.56,yy-.15,.74),(x+.56,yy+.13,.74),.025,.025,M)
for yy in (y-.40,y+.15):
 tube('shell','DentedCommunalWaterCan',[(x,yy,1.23),(x,yy,1.51)],.15,M,20)
 tube('shell','CommunalCanLid',[(x,yy,1.51),(x,yy,1.55)],.157,PAT,20)
# Rooted clusters at the back and right courtyard: planters physically seated, non-route.
for x,y in [(2.38,-2.55),(-2.39,5.32),(2.34,10.45)]:
 box('shell','ReclaimedPlanterShell',(x,y,.24),(1.02,.85,.48),PAT)
 box('shell','WetPlanterSoil',(x,y,.49),(.93,.75,.07),ROOTMAT)
 for j in range(12):
  a=R.uniform(0,math.tau);q=Vector((x+R.uniform(-.38,.38),y+R.uniform(-.28,.28),.52));root=q.copy()
  for k in range(R.randint(3,6)):
   v=q+Vector((R.uniform(-.12,.12),R.uniform(-.13,.13),.10+R.random()*.17));tube('shell','RootedPlantStem',[q,v],.012,ROOTMAT,6)
   for sign in (-1,1):
    w=Vector((math.cos(a)*sign*.17,math.sin(a)*sign*.17,.10));b=Vector((-math.sin(a)*.07,math.cos(a)*.07,0));mesh('shell','PlanterLeaf',[tuple(v),tuple(v+w*.62+b),tuple(v+w),tuple(v+w*.62-b)],[(0,1,2),(0,2,3)],MOSS)
   q=v
# Additional exact donor stock in separate court-side groups, not centered in path.
for x,y,r in [(2.25,1.95,1.57),(-2.30,-5.95,1.57),(2.31,5.90,.35)]:donor('shell','Supply_Crates',(x,y,0),r)
# One crooked supported corrugated eave on east wall, plus physically seated utility plenum.
for j in range(6):
 yy=3.37+j*.24;beam('shell','PatchEaveSheet',(3.15,yy,3.08),(2.23,yy,2.78),.23,.055,CORR)
for yy in (3.43,4.68):beam('shell','PatchEaveBracket',(3.15,yy,2.43),(2.28,yy,2.78),.075,.075,M)
for y in (3.35,4.60):box('shell','PlenumSocket',(3.02,y,5.19),(.29,.23,.28),M)
box('shell','SalvagedVentPlenum',(2.83,3.98,5.26),(.55,1.53,.73),PAT)
for j in range(7):box('shell','PlenumLouver',(2.535,3.98,5.03+j*.076),(.04,1.25,.04),M)
# Raised and physically supported roof ductwork and staggered parapet patches.
for x,y in [(-7.4,4.45),(-9.4,4.45),(-9.4,1.4)]:
 box('shell','DuctBearingPad',(x,y,Z+.16),(.66,.65,.32),C);box('shell','DuctFoot',(x,y,Z+.45),(.21,.22,.25),M)
box('shell','RoofServiceDuct',(-8.4,4.45,Z+.86),(2.66,.62,.62),PAT)
box('shell','RoofServiceDuctElbow',(-9.4,2.95,Z+.86),(.62,3.62,.62),PAT)
for x in (-7.55,-8.5,-9.2):box('shell','DuctJointFlange',(x,4.45,Z+.85),(.075,.73,.73),M)
for x,y,z0 in [(-12.3,-3.8,1.17),(12.6,1.3,.87),(6.5,8.4,.72)]:
 for yy in (y-.55,y+.55):box('shell','RoofPatchSupport',(x,yy,Z+z0/2),(.12,.12,z0),M)
 box('shell','AsymmetricRoofWindbreak',(x,y,Z+z0*.70),(.11,1.34,z0*.59),CORR)


import shutil,numpy as np
from mathutils.bvhtree import BVHTree
derivatives={}
for ma,label,gain in [(ROAD,'needle_asphalt02_damp_albedo.png',.52),(DAMP,'needle_concrete_damp_albedo.png',.47)]:
 nd=ma.node_tree.nodes;lk=ma.node_tree.links;bs=nd.get('Principled BSDF');mix=bs.inputs['Base Color'].links[0].from_node;tex=mix.inputs[1].links[0].from_node;source=Path(tex.image.filepath)
 key=source.relative_to(ROOT).as_posix();assert hashlib.sha256(source.read_bytes()).hexdigest()==PINNED_SOURCE_MAPS[key]
 raw=bpy.data.images.load(str(source),check_existing=False);raw.colorspace_settings.name='Non-Color';buf=np.empty(len(raw.pixels),dtype=np.float32);raw.pixels.foreach_get(buf);rgba=buf.reshape(-1,4);v=np.clip(rgba[:,:3],0,1);lin=np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)*gain
 rgba[:,:3]=np.clip(np.where(lin<=.0031308,lin*12.92,1.055*lin**(1/2.4)-.055),0,1);rgba[:,3]=1
 dest=P/label;assert not dest.exists();im=bpy.data.images.new(label,2048,2048,alpha=False,float_buffer=False);im.colorspace_settings.name='Non-Color';im.pixels.foreach_set(rgba.reshape(-1));im.filepath_raw=str(dest);im.file_format='PNG';im.save();bpy.data.images.remove(raw)
 im=bpy.data.images.load(str(dest),check_existing=False);im.colorspace_settings.name='sRGB';tex.image=im;lk.new(tex.outputs['Color'],bs.inputs['Base Color']);nd.remove(mix)
 # Roughness source remains actual bound map, direct FBX link; no hardcoded substitution.
 source_rough=next(n for n in nd if n.type=='TEX_IMAGE' and n.image and ('rough' in Path(n.image.filepath).name))
 lk.new(source_rough.outputs['Color'],bs.inputs['Roughness'])
 derivatives[label]={'file':label,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'size':[2048,2048],'source_relative':key,'source_sha256':PINNED_SOURCE_MAPS[key],'colorspace':'sRGB','linear_gain':gain}
# Distinct chunk direct triangle packing; preserve actual UV/materials and keep each chunk <=15000.
dg=bpy.context.evaluated_depsgraph_get();byrole={'shell':[],'interior':[]};counts={};repairs={'zero_area_bevel_triangles_removed':0,'degenerate_uv_triangles_reprojected':0}
for (role,name),obs in groups.items():
 verts=[];faces=[];uvs=[];mi=[];mats=[];part=0
 def flush():
  global verts,faces,uvs,mi,mats,part
  if not faces:return
  n=f'{name}_Chunk{part:02d}';d=bpy.data.meshes.new(n);d.from_pydata(verts,[],faces);d.update()
  for m in mats:d.materials.append(m)
  uv=d.uv_layers.new(name='UVMap')
  for f,idx,uvrow in zip(d.polygons,mi,uvs):
   f.material_index=idx
   for li,val in zip(f.loop_indices,uvrow):uv.data[li].uv=val
  o=bpy.data.objects.new(n,d);sc.collection.objects.link(o);byrole[role].append(o);counts[n]=len(faces);assert 0<len(faces)<=15000
  verts=[];faces=[];uvs=[];mi=[];mats=[];part+=1
 for old in obs:
  d=bpy.data.meshes.new_from_object(old.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);d.transform(old.matrix_world);d.calc_loop_triangles();u=d.uv_layers.active;assert u is not None
  for t in d.loop_triangles:
   pv=[d.vertices[i].co.copy() for i in t.vertices];cross=(pv[1]-pv[0]).cross(pv[2]-pv[0])
   if cross.length<=1e-10:repairs['zero_area_bevel_triangles_removed']+=1;continue
   if len(faces)>=15000:flush()
   uvrow=[u.data[i].uv.copy() for i in t.loops];a=uvrow[1]-uvrow[0];b=uvrow[2]-uvrow[0]
   if not all(math.isfinite(x) for q in uvrow for x in q) or abs(a.x*b.y-a.y*b.x)<=1e-11:
    axes=[i for i in range(3) if i!=max(range(3),key=lambda j:abs(cross[j]))];uvrow=[(v[axes[0]],v[axes[1]]) for v in pv];repairs['degenerate_uv_triangles_reprojected']+=1
   mat=d.materials[t.material_index];assert mat
   if mat not in mats:mats.append(mat)
   k=len(verts);verts.extend(pv);faces.append((k,k+1,k+2));uvs.append(uvrow);mi.append(mats.index(mat))
  bpy.data.meshes.remove(d)
 flush()
 for old in obs:
  if old.name in bpy.data.objects:bpy.data.objects.remove(old,do_unlink=True)
print('DIRECT_CHUNKS',len(counts),sum(counts.values()),repairs,flush=True)
bound={};native_bindings={};source_paths={}
for role,obs in byrole.items():
 for ma in {ss.material for o in obs for ss in o.material_slots if ss.material}:
  entries=[]
  for node in ma.node_tree.nodes if ma.use_nodes else []:
   if node.type!='TEX_IMAGE' or not node.image or not any(x.is_linked for x in node.outputs):continue
   im=node.image;src=Path(im.filepath)
   if src.name in derivatives and src.parent==P:
    q=derivatives[src.name];h=q['sha256'];bound[h]=q
   else:
    key=src.relative_to(ROOT).as_posix() if src.is_relative_to(ROOT) else None
    if key not in PINNED_SOURCE_MAPS:
     assert im.name in source_paths,(ma.name,im.filepath);src=source_paths[im.name];key=src.relative_to(ROOT).as_posix()
    h=PINNED_SOURCE_MAPS[key];assert hashlib.sha256(src.read_bytes()).hexdigest()==h
    if h not in bound:
     target=P/src.name;assert not target.exists(),target
     with src.open('rb') as fi,target.open('xb') as fo:shutil.copyfileobj(fi,fo,1024*1024)
     assert hashlib.sha256(target.read_bytes()).hexdigest()==h
     bound[h]={'file':target.name,'sha256':h,'size':[2048,2048],'source_relative':key,'colorspace':im.colorspace_settings.name}
    source_paths[im.name]=src
   target=P/bound[h]['file'];im.filepath=str(target);entries.append({'file':target.name,'sha256':h,'targets':[l.to_socket.name for l in ma.node_tree.links if l.from_node==node]})
  if entries:native_bindings[ma.name]=entries
for role,obs in byrole.items():
 out=P/f'needle_court_{role}.fbx';assert not out.exists()
 bpy.ops.object.select_all(action='DESELECT')
 for o in obs:o.select_set(True)
 bpy.context.view_layer.objects.active=obs[0]
 bpy.ops.export_scene.fbx(filepath=str(out),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',path_mode='RELATIVE',embed_textures=False,object_types={'MESH'},add_leaf_bones=False)
meta={'title':'Needle Court','meters_per_unit':1,'Z_up':True,'plot_m':[48,48],'occupied_above_grade':3,'basement':False,'floors_m':[0,H,2*H],'floor_height_m':H,'not_walkable':['scenic service cages','roof structures','review context'],'lights':lights,'doors':doors,'chest_slots':slots,'walking_paths':routes,'tread_samples':treads,'triangle_chunks':counts,'maps':list(bound.values()),'native_bindings':native_bindings,'donor_mesh_placements':donor_used,'direct_packing_repairs':repairs,'preflight_sha':hashlib.sha256((P/'PRE_EXPORT_ROUTE_CORRECTED.json').read_bytes()).hexdigest(),'review_context_excluded':True}
out=P/'manifest.json';assert not out.exists();out.write_text(json.dumps(meta,indent=2))
out=P/'needle_court.blend';assert not out.exists()
for im in bpy.data.images:
 if Path(im.filepath).parent==P:im.filepath='//'+Path(im.filepath).name
bpy.ops.wm.save_as_mainfile(filepath=str(out),relative_remap=False)
print('NEEDLE_EXACT_EXPORT',len(bound),'actual bound maps',len(counts),'chunks',flush=True)
