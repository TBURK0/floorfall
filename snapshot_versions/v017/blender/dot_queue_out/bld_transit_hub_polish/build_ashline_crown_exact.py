"""Ashline Crown polish, original transit hub only. Preview-only: no FBX export/native save/texture copy."""
import bpy,math,random,json,hashlib
from pathlib import Path
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;ROOT=P.parents[1];REPO=ROOT.parents[1];R=random.Random(61042)
B=ROOT/'bld_transit_hub';POLY=REPO/'blender/licensed_facade_donors/polyhaven_2k'
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1
groups={};lights=[];donor_used=[];supports=[]
PIN={'blender/dot_queue_out/bld_transit_hub/ashline_interchange_shell.fbx': '0845c478c25f96852d4b0dd3fcc9cea4bdd46273374aa879eaf0810f10c4254f', 'blender/dot_queue_out/bld_transit_hub/ashline_interchange_interior.fbx': '7ceea9f798298bdab0b9372984e558bd63bbcd8bbb1233a52523dc192e229b9b', 'blender/dot_queue_out/bld_transit_hub/manifest.json': 'abf006376cf56b268e7441410761e0e996293de83a81f550a52d2a867204aa23', 'blender/dot_queue_out/bld_transit_hub/concrete_albedo.png': '768fbc2771b815615f13c3df378ae8caf6e6ccdef09fdd9f246ecba18d1d65c4', 'blender/dot_queue_out/bld_transit_hub/concrete_normal_gl.png': '2b307c8c53ba6cdc9140c1a9861fbf567919a13b39d1c8321babd07bbce6c377', 'blender/dot_queue_out/bld_transit_hub/concrete_roughness.png': '762465add5d427903cf01dc46166af281ab6a084c12218614df4c83ec856d781', 'blender/dot_queue_out/bld_transit_hub/metal_albedo.png': 'bd9bd13a94eeda21571b684a66dfa162855bd0216c1f6fb3ab234ac31d10a3e9', 'blender/dot_queue_out/bld_transit_hub/metal_normal_gl.png': '538c30c27d4c11070b6efc54a36091ae4b9b4dca46a4c4184dd9173c372b6f2c', 'blender/dot_queue_out/bld_transit_hub/metal_roughness.png': '090add65eb807407f5d9c3207d9bfac84ff7c5a862d55438b8972260289f19b7', 'blender/dot_queue_out/bld_transit_hub/panel_albedo.png': 'c820ba22204c3bca1c2a12d961be183ad24ad3eb22a1d2efba7ff673d90c0312', 'blender/dot_queue_out/bld_transit_hub/panel_normal_gl.png': '94b51898aabcd0ad44ed2bda4e6155797a7c670b80efa4488d0abfe74efec101', 'blender/dot_queue_out/bld_transit_hub/panel_roughness.png': 'c898068d2cb91bc569792e63eb40a4fe29e392512bd4fa712801a8e76b8877f6', 'blender/dot_queue_out/bld_transit_hub/plaster_albedo.png': 'c78bf87138b55fbef0e44347636245d76afc1f426b8d933c4ead7d7094f2138c', 'blender/dot_queue_out/bld_transit_hub/plaster_normal_gl.png': '6ecf0d0d6afb1ecd0caeeb51625e9b4827a5d216afab07967b1b6c7b4c7ed4e5', 'blender/dot_queue_out/bld_transit_hub/plaster_roughness.png': '3341291972d29273fff0f73d5e72767030508da0cc016b7c7b16e348fb2915bf', 'blender/dot_queue_out/bld_transit_hub/ribbed_albedo.png': 'ce9e033933072d8498b55c62b3fef6b450a02bbf1c1da9b484940c6fa992a826', 'blender/dot_queue_out/bld_transit_hub/ribbed_normal_gl.png': '32b17b6d87129501fc6b832eac6de1cbe4a1629117d3a9524c19992696e5da79', 'blender/dot_queue_out/bld_transit_hub/ribbed_roughness.png': '54e70ff20578b180845c4357979612ce37375c09c7b7a76f6b5736651e02c2a2', 'blender/dot_queue_out/bld_transit_hub/road_albedo.png': '08f25b233ed81f2535d829c7a2f76a585e4206a20d08363b2a234679ffd2d33e', 'blender/dot_queue_out/bld_transit_hub/road_normal_gl.png': 'f96c0a1664e556d233b3f76e8f70ab08af5b1c342786efb99b72b8854563440e', 'blender/dot_queue_out/bld_transit_hub/road_roughness.png': '37f76c35f1560f52c404ec2e4b804e2fffdfdb2e43182f0bbbf3ba448525fafc', 'blender/dot_queue_out/bld_transit_hub/steel_albedo.png': 'c679be5929d24fe66e0ce58c86575d613f41faa9e1cd8666c014205c861d4570', 'blender/dot_queue_out/bld_transit_hub/steel_normal_gl.png': 'e65adce5ddc611e4c91d9cb710c4bb4735a1629edbbc49e834fd9b2b2a9e8907', 'blender/dot_queue_out/bld_transit_hub/steel_roughness.png': '93e183ee5b666e1e8e87634fd415ac28b0702120f5882c2bb2fd6e1668f4f486', 'blender/dot_queue_out/bld_transit_hub/worn_albedo.png': '6286bc1659da60098008b2f0f5a2421f52b75f38323e3c74697e70d4938a4090', 'blender/dot_queue_out/bld_transit_hub/worn_normal_gl.png': '84f95ceb49ffc4cf737632255a96c4c0238f08327c5d27b46ccc970cd513e73f', 'blender/dot_queue_out/bld_transit_hub/worn_roughness.png': '703e2dc97c7f99f7799a765fea4f980729c5513960e16b94fd21808d755bd9b0', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_005/SOURCE_RECEIPT.json': '8b2bfc0d4d3fe2783a77f0565fd12630e6644941e44f39e7e758d079868005a0', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_005/concrete_wall_005_2k.gltf': '1623da549df671d8ad8de5f29f8407a450b0ed5713abed3ecdd3f18ca914d1fc', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_005/textures/concrete_wall_005_diff_2k.jpg': '5329e73ac835b448ddea3682c78122354ff9050d5726cc36fd312d282e3fe0d5', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_005/textures/concrete_wall_005_nor_gl_2k.jpg': '298f9dab38c06bc7d2124db5996b43798baf19cf82055a10e49ad7b6b4363bb7', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_005/concrete_wall_005.bin': 'a8d5e682a42a0b3d22481a5bdac512e3c90b89692dca34b6c6b659e78365d968', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_005/textures/concrete_wall_005_rough_2k.jpg': 'a1c0f6bec0e592479c42af82896b69944445d200a1c29cb42fc2f34ea49943a9', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_007/SOURCE_RECEIPT.json': '14e5f7fbcf4d6553d7a6534c7e5c31c5a98b4a92354ca8fe471d3e59bff462e8', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_007/concrete_wall_007_2k.gltf': '2d1ff3578cff66ebefbc4dd94332cba9ab36a389c50f7dbdd3a972a30114baf0', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_007/concrete_wall_007.bin': '8f1f80cb4be9890b969eafdb3ce139382d243f8508f5ca5ce1484c71f962cd33', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_007/textures/concrete_wall_007_nor_gl_2k.jpg': '5ac45b016bcb9bac58c82b5c81bd4b2d49e14cb704795e6cc6b0e82a2db42969', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_007/textures/concrete_wall_007_diff_2k.jpg': '6399f39d4937d07b41a10f592eef5b4c955810545b889c0ba808fae77e394de4', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_007/textures/concrete_wall_007_rough_2k.jpg': 'be1f42159a6ee3bb061404580b568cf3ae1fb336ec045529eb181e14ae406379', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/SOURCE_RECEIPT.json': '9324dbdaf99b880eac0c2e57e2a14bb22393a51eca4dd96cbaa22899145f89d1', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/modular_urban_apartments_facade_2k.gltf': 'ce1ef4af29b37ca558ca05c29f0b1cc65d5a51dd66627f9d979b5ffc948b5333', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_trim_01_arm_2k.jpg': 'c34c3eb081a60a8d5daacc217bdca889c945225be79b272135abd08fb6b8aa85', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_trim_02_diff_2k.jpg': '9fa34f2f5c1c421f700b16bd21e143d34c0b5e65423b8d7b5203d2b8761594e4', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_plaster_diff_2k.jpg': '56189b59a07675924e8c82d2aa963f861c60191fef337e29cca8f09b47767f72', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_trim_02_nor_gl_2k.jpg': 'eef1cf6efafd3cb92a23d382d09db5817f51dd3f1c09b5785e192bf4561e70c5', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_trim_01_diff_2k.jpg': '6446a76c4b45a88101f2ba14723ca53f5f2269721249461fcff4c666914b626a', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_plaster_nor_gl_2k.jpg': '582ac0de84d07e45d467ac898d2c14492db2258d06fbeba65644c25a346564ec', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_plaster_arm_2k.jpg': '0658b150074321691cdd81e04d0c42966034f45f4c74b501ec497a29c4144375', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_trim_02_arm_2k.jpg': 'bab306cc2a40a9f699e5c33fd97e0f3a4ac1817e71afa47518861fb452011e86', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_objects_diff_2k.jpg': '0fe0a7ef75c49a7f4f16699b6bfe99f8455f384aefe256d5d0f568fd730c4a26', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_trim_01_nor_gl_2k.jpg': 'cecff1160db9801e7c7d7eb2be4cae63cc883f8e1af9e496a0025a0776610813', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_objects_nor_gl_2k.jpg': '8c3cfb763c1343eed3082ba5f256f9d9c80775f6199aca9dc6434843e7b7a9dd', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_objects_arm_2k.jpg': '8573bb7a15e809f635aa71fb0348355f93195394f1788bf05ea68ca4daa2e887', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/modular_urban_apartments_facade.bin': 'f041e71b6bd31864f20dd64d3a82519454a603c300686161e0349ff44f838bf2', 'blender/licensed_facade_donors/polyhaven_2k/rollershutter_window_01/SOURCE_RECEIPT.json': '4151fcf26fea6d02b42175efd6f3dbe0168c47834145fed34d327e05bf67e505', 'blender/licensed_facade_donors/polyhaven_2k/rollershutter_window_01/rollershutter_window_01_2k.gltf': '8a00239f2677a600d707a6002c04eb3ecb66a0b441287863d6eaabc4cf9525ef', 'blender/licensed_facade_donors/polyhaven_2k/rollershutter_window_01/textures/rollershutter_window_01_graffiti_diff_2k.jpg': '9e04dc701a7ea76ed2a2c19f679373bf248e3ae53641e45b2c231444639d42e2', 'blender/licensed_facade_donors/polyhaven_2k/rollershutter_window_01/textures/rollershutter_window_01_nor_gl_2k.jpg': '9db824a282945e6367bd6e2669c5f46c0f07722d5eed9673cf81d23c8b7bd488', 'blender/licensed_facade_donors/polyhaven_2k/rollershutter_window_01/rollershutter_window_01.bin': 'a866c874c77c0f7600cd79b0af502d5f6333257e6ee86a2f00c4752ef50e2fbb', 'blender/licensed_facade_donors/polyhaven_2k/rollershutter_window_01/textures/rollershutter_window_01_diff_2k.jpg': 'e233f50ed4687a0b245016261ae76f20240e4c7928598a4a0f9ca9e33db5f4e1', 'blender/licensed_facade_donors/polyhaven_2k/rollershutter_window_01/textures/rollershutter_window_01_arm_2k.jpg': '6596dc7f190e8720bbc65a598da09128837261c28aba77daf965368e32c0c8a1', 'blender/dot_queue_out/bld_rail_siding/candidate_dead_rail_canyon_r2/asphalt02_calibrated_albedo.png': '9c8fe4b643f81dbbda8fb584a9eb8c76ce721dd812b0cfb1beb588b5fdd78b1a', 'blender/dot_queue_out/mat_wet_cracked_asphalt/input_nor_gl.png': 'f96c0a1664e556d233b3f76e8f70ab08af5b1c342786efb99b72b8854563440e', 'blender/dot_queue_out/mat_wet_cracked_asphalt/input_rough.png': '778fc203e68ddeee5fd42214f199a3d43498f46cda75a60dc9286074d81c9fff', 'blender/dot_queue_out/kit_interior_dressing_junk_and_scavenger_camp/caretaker_camp_kit.fbx': '09cee1fac8a9882314477b938e0b93d31cc7a253b0ae55a4806a73b17b94b65f', 'blender/dot_queue_out/kit_interior_dressing_junk_and_scavenger_camp/placement_and_materials.json': '22538b391dbd1907c54129eac2c6c5c8683237c8f859044ece138379a3e3e5af'}

def pinned(f):
 f=Path(f);key=f.relative_to(REPO).as_posix();assert key in PIN and hashlib.sha256(f.read_bytes()).hexdigest()==PIN[key],f;return f
meta=json.loads(pinned(B/'manifest.json').read_text())
assert meta['plot_m']==[72,48] and meta['floor_elevations_m']==[-3.84,0,3.84] and len(meta['doors'])==8 and len(meta['tread_samples'])==44
# Exact unchanged imported source geometry, both roles. Existing UV and material geometry preserved.
baseobs=[]
for role in ('shell','interior'):
 pre=set(sc.objects);bpy.ops.import_scene.fbx(filepath=str(pinned(B/f'ashline_interchange_{role}.fbx')),global_scale=1)
 for o in [o for o in sc.objects if o not in pre and o.type=='MESH']:
  o['asset_role']=role;baseobs.append(o);groups.setdefault((role,'Base_'+o.name),[]).append(o)
assert len(baseobs)==35,len(baseobs)
# Normalize only actual image path references, verify exact sidecars (no texture copies).
for ma in {s.material for o in baseobs for s in o.material_slots if s.material}:
 if not ma.node_tree:continue
 for n in ma.node_tree.nodes:
  if n.type!='TEX_IMAGE' or n.image is None or not any(x.is_linked for x in n.outputs):continue
  f=pinned(B/Path(n.image.filepath).name);im=bpy.data.images.load(str(f),check_existing=True);im.colorspace_settings.name='sRGB' if 'albedo' in f.name else 'Non-Color';assert tuple(im.size)==(2048,2048);n.image=im
for l in meta['lights']:lights.append(dict(l,aim=[l['xyz'][0],l['xyz'][1]+.75,l['xyz'][2]-.9]))
def material(name,c,rough=.73,metal=0,paths=None,repeat=2.2,emit=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;b=n.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=emit
 if paths:
  for key,s in [('diff','Base Color'),('nor_gl','Normal'),('rough','Roughness')]:
   f=pinned(paths[key]);q=n.new('ShaderNodeTexImage');q.image=bpy.data.images.load(str(f),check_existing=True);assert tuple(q.image.size)==(2048,2048);q.image.colorspace_settings.name='sRGB' if key=='diff' else 'Non-Color'
   if key=='nor_gl':
    a=n.new('ShaderNodeNormalMap');a.inputs['Strength'].default_value=.38;l.new(q.outputs['Color'],a.inputs['Color']);l.new(a.outputs[0],b.inputs[s])
   else:l.new(q.outputs['Color'],b.inputs[s])
 m['repeat_m']=repeat;return m
def base_map(n):return {s:B/f'{n}_{c}.png' for s,c in [('diff','albedo'),('nor_gl','normal_gl'),('rough','roughness')]}
def concrete_asset(n):
 p=POLY/n/'textures';return {s:p/f'{n}_{s}_2k.jpg' for s in ('diff','nor_gl','rough')}
C=material('Concrete005 neutral pitted',(.25,.25,.21),paths=concrete_asset('concrete_wall_005'),repeat=2.4)
C2=material('Concrete007 neutral worn',(.22,.25,.24),paths=concrete_asset('concrete_wall_007'),repeat=2.2)
RIB=material('Transit rubbed ribbed concrete',(.22,.24,.21),paths=base_map('ribbed'),repeat=2.5)
M=material('Transit structural rust steel',(.13,.15,.11),.72,.44,base_map('steel'),1.5)
PAT=material('Transit reclaimed green panel',(.13,.19,.16),.77,.32,base_map('worn'),1.7)
CORR=material('Transit old ribbed sheet',(.20,.18,.13),.78,.30,base_map('metal'),1.7)
COM=material('Transit signal black composite',(.13,.17,.15),.76,.31,base_map('panel'),1.4)
ROAD=material('Actual photo Asphalt02 calibrated',(.08,.10,.09),.62,0,{'diff':ROOT/'bld_rail_siding/candidate_dead_rail_canyon_r2/asphalt02_calibrated_albedo.png','nor_gl':ROOT/'mat_wet_cracked_asphalt/input_nor_gl.png','rough':ROOT/'mat_wet_cracked_asphalt/input_rough.png'},3.0)
GLASS=material('Dark disused station glass',(.027,.04,.037),.35,.18)
DARK=material('Depth',(.026,.030,.027),.92)
GLYPH=material('Old ochre wayfinding paint',(.48,.36,.20),.76)
LIME=material('Transit damp plaster',(.26,.29,.23),paths=base_map('plaster'))
MOSS=material('Faded ivy leaves',(.11,.19,.07),.82)
ROOTMAT=material('Dark root and soil',(.085,.080,.057),.94)
WET=material('Actual recessed rain basin',(.039,.051,.045),.13,.0);WET.node_tree.nodes.get('Principled BSDF').inputs['IOR'].default_value=1.333
LIT=material('glow_a pale yellow',(.82,.70,.45),.46,0,emit=2.7)
# Retained unchanged grade geometry receives real calibrated asphalt, not prior blotchy road.
for ob in baseobs:
 if ob.name.startswith('s_grade'):
  ob.data.materials.clear();ob.data.materials.append(ROAD)
  for face in ob.data.polygons:face.material_index=0
 if ob.name.startswith('Lantern_'):
  for slot in ob.material_slots:
   if slot.material and 'glow' in slot.material.name.lower():
    bs=slot.material.node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=(.82,.70,.45,1);bs.inputs['Emission Strength'].default_value=2.7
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



# Exact original Poly Haven selected neutral geometry, not complete atlas placement, no graffiti or sphere.
select={
 'modular_urban_apartments_facade':{'cornice_standard_standard_01','crown_standard_standard_01','window_centered_large_03','window_centered_double_02','window_centered_small_03'},
 'rollershutter_window_01':{'rollershutter_window_01'}}
donortemplates={}
for aid,chosen in select.items():
 d=POLY/aid;rec=json.loads(pinned(d/'SOURCE_RECEIPT.json').read_text());assert rec['asset_id']==aid and rec['license']=='CC0 1.0 Universal'
 for e in rec['files']:pinned(d/e['file'])
 pre=set(sc.objects);bpy.ops.import_scene.gltf(filepath=str(pinned(d/f'{aid}_2k.gltf')))
 imported=[o for o in sc.objects if o not in pre];got=set()
 for o in imported:
  if o.type!='MESH' or o.name not in chosen:continue
  n=o.name;got.add(n);d0=o.data.copy();d0.transform(o.matrix_world);coords=[v.co for v in d0.vertices];lo=Vector([min(v[i] for v in coords) for i in range(3)]);hi=Vector([max(v[i] for v in coords) for i in range(3)])
  assert hi.z-lo.z>.14 and hi.x-lo.x>.45 and hi.y-lo.y<.85,(n,lo,hi)
  # Normalize by center x, back face y max and base z; actual imported orientation and measured dimensions stay intact.
  d0.transform(Matrix.Translation((-((lo.x+hi.x)/2),-hi.y,-lo.z)))
  for mat in d0.materials:
   assert mat and 'graffiti' not in mat.name.lower() and 'brick' not in mat.name.lower()
   for node in mat.node_tree.nodes if mat.node_tree else []:
    if node.type=='TEX_IMAGE' and node.image:
     f=d/'textures'/Path(node.image.filepath).name;pinned(f);assert 'graffiti' not in f.name.lower()
     im=bpy.data.images.load(str(f),check_existing=True);im.colorspace_settings.name='sRGB' if '_diff_' in f.name else 'Non-Color';node.image=im
    if node.type=='BSDF_PRINCIPLED':node.inputs['Emission Strength'].default_value=0
  d0.calc_loop_triangles();assert len(d0.loop_triangles)<=17000
  donortemplates[n]=(d0,tuple(hi-lo),aid)
 assert got==chosen,(aid,got,chosen)
 for o in imported:
  if o.name in bpy.data.objects:bpy.data.objects.remove(o,do_unlink=True)
def ph(role,n,x,y,z):
 d,size,aid=donortemplates[n];m=d.copy();m.transform(Matrix.Translation((x,y,z)));obtag='PH_'+n+'_'+str(len(donor_used)).zfill(3);ob=bpy.data.objects.new(obtag,m);sc.collection.objects.link(ob);groups.setdefault((role,obtag),[]).append(ob);donor_used.append({'tag':obtag,'name':n,'asset':aid,'at':[x,y,z],'size':size,'role':role,'bbox':[[min(v.co[i] for v in m.vertices) for i in range(3)],[max(v.co[i] for v in m.vertices) for i in range(3)]]});return size
# Grounded masonry exoskeleton additions in the original 72x48 envelope, beyond existing wall y=-16.
# Towers are sealed scenic substations; no added playable floor claim. Their independent foundations bear on actual grade.
def tower(x0,x1,y0,y1,Ht,kind):
 width=x1-x0;zbase=0
 for x in (x0+.36,x1-.36):
  for y in (y0+.34,y1-.34):
   box('shell','SignalTowerGradeFoot',(x,y,.16),(1.18,1.14,.32),C2);box('shell','SignalTowerLoadPier',(x,y,Ht/2+.16),(.62,.62,Ht-.32),C2)
 # Rear and returns full physical structural walls, deliberately unlike occupied room corridor.
 slab('shell','SignalTowerTopPlate',x0,x1,y0,y1,Ht,.31,C2)
 for x in (x0+.17,x1-.17):box('shell','SignalTowerReturn',(x,(y0+y1)/2,Ht/2),(.34,y1-y0,Ht),C)
 box('shell','SignalTowerRear',((x0+x1)/2,y1-.15,Ht/2),(width,.30,Ht),C2)
 n=int(Ht/3.25)
 for k in range(n):
  z=k*3.25
  # Front structural piers and sills around a genuinely inset backed aperture, each pattern shifted.
  holes=[]
  if k>0:
   for x,sel in [(x0+width*.32,'window_centered_large_03'),(x0+width*.72,'window_centered_small_03' if k%2 else 'window_centered_double_02')]:
    w,d,h=donortemplates[sel][1];lo=z+.48;hi=lo+h;holes.append((x-w/2,x+w/2,lo,hi));ph('shell',sel,x,y0-.035,lo)
    box('shell','DeadRecessBack',(x,y0+.20,(lo+hi)/2),(w+.06,.08,h+.06),GLASS)
  elif kind=='west':
   sel='rollershutter_window_01';w,d,h=donortemplates[sel][1];x=x0+width*.42;lo=.45;hi=lo+h;holes.append((x-w/2,x+w/2,lo,hi));ph('shell',sel,x,y0-.045,lo);box('shell','DeadShutterBack',(x,y0+.20,(lo+hi)/2),(w+.06,.08,h+.06),DARK)
  opened('shell','SignalTowerFront','X',y0,x0,x1,z,min(Ht,z+3.25),holes,C,.30)
  if k:
   box('shell','SignalTowerTransferBeam',((x0+x1)/2,y0+.18,z+.12),(width,.60,.30),RIB)
   for x in (x0+1.50,x1-1.50):ph('shell','cornice_standard_standard_01',x,y0-.20,z+.06)
 for x in (x0+1.50,x1-1.50):ph('shell','crown_standard_standard_01',x,y0-.20,Ht-.46)
 box('shell','CrownParapet',((x0+x1)/2,y1-.14,Ht+.30),(width,.23,.60),C2)
 for x in (x0+.13,x1-.13):box('shell','CrownReturnParapet',(x,(y0+y1)/2,Ht+.30),(.23,y1-y0,.60),C2)
 for x in (x0+1.1,x1-1.0):
  box('shell','CrownMechanicalFoot',(x,y1-1.44,Ht+.13),(.93,.92,.26),C2);box('shell','CrownMechanicalCase',(x,y1-1.44,Ht+.67),(.79,.77,.82),PAT)
  for k in range(5):box('shell','CrownMechanicalLouver',(x,y1-1.87,Ht+.41+k*.12),(.65,.06,.052),M)
 for x in (x0+.62,x1-.62):
  tube('shell','CrownDownpipe',[(x,y0-.26,.20),(x,y0-.26,Ht-.38),(x,y0+.12,Ht-.38)],.052,M,10)
  for z in range(1,int(Ht),2):box('shell','DownpipeBracket',(x,y0-.14,z),(.18,.22,.14),M)
 return Ht
WEST=tower(-29.65,-21.25,-21.4,-16.85,13.0,'west')
EAST=tower(19.1,25.35,-20.95,-16.85,9.75,'east')
# Irregular clock signal frame physically borne on western roof slab.
cx=-25.5;cy=-19.30
for x in (cx-1.1,cx+1.1):
 for y in (cy-.75,cy+.75):box('shell','SignalMastBearingPad',(x,y,WEST+.13),(.68,.68,.26),C2);beam('shell','SignalMastLeg',(x,y,WEST+.26),(x,cy+(y-cy)*.72,WEST+4.50),.15,.15,M)
for z in (WEST+.85,WEST+2.55,WEST+4.25):
 beam('shell','SignalMastCrossbar',(cx-1.1,cy-.65,z),(cx+1.1,cy-.65,z),.13,.14,M)
tube('shell','StationClockRustedRim',[(cx,cy-.81,WEST+3.50),(cx,cy-1.01,WEST+3.50)],1.02,M,48)
tube('shell','StationClockFace',[(cx,cy-1.015,WEST+3.50),(cx,cy-1.047,WEST+3.50)],.91,COM,48)
for i in range(12):
 a=math.tau*i/12;beam('shell','ClockTick',(cx+.73*math.cos(a),cy-1.055,WEST+3.50+.73*math.sin(a)),(cx+.85*math.cos(a),cy-1.055,WEST+3.50+.85*math.sin(a)),.037,.026,GLYPH)
for a,r in [(2.22,.57),(.19,.78)]:beam('shell','DeadClockHand',(cx,cy-1.06,WEST+3.50),(cx+r*math.cos(a),cy-1.06,WEST+3.50+r*math.sin(a)),.055,.035,GLYPH)

# Supported elevated scenic service viaduct; original protected rail platform underneath remains untouched.
xa,xb=-21.25,19.1;ya,yb=-21.15,-18.25;deck=7.55
for x in (-20.2,-11.6,9.2,18.1):
 for y in (ya+.22,yb-.24):
  box('shell','ViaductPierFoot',(x,y,.21),(1.21,1.10,.42),C2)
  box('shell','ViaductTaperPier',(x,y,3.67),(.84,.78,6.51),C2)
  box('shell','ViaductPierCapital',(x,y,6.90),(1.32,1.26,.42),RIB)
  beam('shell','ViaductSteelKnee',(x,y,6.25),(x+(.64 if x<0 else -.64),y,7.31),.18,.19,M)
slab('shell','ViaductActualDeck',xa,xb,ya,yb,deck,.26,RIB)
for y in (ya+.20,yb-.20):
 beam('shell','ViaductContinuousBearingGirder',(xa,y,deck-.39),(xb,y,deck-.39),.27,.36,M)
 rail('shell','ViaductGuard',(xa+.08,y),(xb-.08,y),deck)
for x in (-17.5,-14.2,-8.8,-5.2,-1.8,2.0,5.8,12.1,15.4):
 beam('shell','ViaductCrossTie',(x,ya+.1,deck-.27),(x,yb-.1,deck-.27),.20,.26,M)
for x in (-20.8,18.7):
 box('shell','ViaductMasonrySocket',(x,(ya+yb)/2,deck-.32),(.76,2.8,.58),C2)
# Broken old outer panel signage and perpendicular blade sign clusters.
def glyph_board(name,x,y,z,w,h,rot=0):
 # xz plane, y faces street; physical frame, glyph segments as separate Sign names.
 if not rot:
  box('shell',name,(x,y,z),(w,.13,h),PAT)
  for xx in (x-w*.44,x+w*.44):beam('shell',name+'_Mount',(xx,y+.09,z-h*.38),(xx,y+.5,z-h*.38),.07,.075,M)
  N=max(2,int(w/.63))
  for i in range(N):
   xx=x-w*.40+i*w*.8/max(1,N-1);a=h*.20;b=min(.22,w/N*.31)
   for j,(dx0,dz0,dx1,dz1) in enumerate([(-b,a,b,a),(0,a,-b,-a),(0,a,b,-a),(-b,-a,b,-a)]):
    if (i+j)%4==1:continue
    beam('shell',name+'_Glyph',(xx+dx0,y-.085,z+dz0),(xx+dx1,y-.085,z+dz1),.046,.035,GLYPH)
 else:
  box('shell',name,(x,y,z),(.13,w,h),COM)
  for zz in (z-h*.39,z+h*.39):beam('shell',name+'_WallSocket',(x,y+.55,zz),(x,y-.5,zz),.10,.11,M)
  for i in range(4):
   zz=z+h*.34-i*h*.22
   for j,(dy0,dz0,dy1,dz1) in enumerate([(-w*.26,.15,w*.26,.15),(-w*.26,.15,w*.15,-.15),(w*.15,-.15,w*.26,.15),(-w*.20,-.15,w*.20,-.15)]):
    if (i+j)%4==2:continue
    for xx in (x-.081,x+.081):beam('shell',name+'_Glyph',(xx,y+dy0,zz+dz0),(xx,y+dy1,zz+dz1),.035,.035,GLYPH)
glyph_board('Sign_AshlineMainDirectory',0,-21.43,7.83,5.4,1.14)
glyph_board('Sign_WestSignalTower',-25.55,-21.57,10.7,3.7,1.32)
glyph_board('Sign_EastDispatch',22.10,-21.12,6.34,2.7,.86)
glyph_board('Blade_WestTransfer',-11.45,-21.28,5.82,1.12,2.32,1)
glyph_board('Blade_EastService',9.21,-21.31,5.90,1.18,2.30,1)
# Cables are mounted on real towers and viaduct columns; no crossing player route at head level.
for a,b in [((-21.40,-21.52,11.31),(-11.59,-21.35,6.78)),((-11.59,-21.35,6.78),(9.20,-21.35,6.78)),((9.20,-21.35,6.78),(19.28,-21.12,8.55))]:
 for j in range(4):
  aa=(a[0],a[1]-.08*j,a[2]-.065*j);bb=(b[0],b[1]-.08*j,b[2]-.065*j);cable('shell','StationOverheadUtilityCable',aa,bb,.35+.11*j,.016,M)
 for q in (a,b):box('shell','CableBundleMount',(q[0],q[1]+.15,q[2]),(.28,.33,.42),M)
# Actual spare parts and abandoned ticket register clustered on original route-inaccessible counters.
def machine(x,y,z,variant=0):
 box('interior','TicketMachineBase',(x,y,z+.13),(.62,.53,.26),M)
 box('interior','TicketMachineUpright',(x,y,z+.84),(.54,.49,1.43),PAT)
 box('interior','TicketMachineScreenHousing',(x,y+.275,z+1.18),(.44,.09,.42),COM)
 box('interior','TicketMachineScreenDead',(x,y+.328,z+1.18),(.33,.021,.29),GLASS)
 box('interior','TicketMachineCoinReturn',(x,y+.298,z+.76),(.23,.055,.13),DARK)
 for xx in (x-.22,x+.22):box('interior','TicketMachineBolt',(xx,y-.19,z+.268),(.075,.068,.025),M)
 # Small pale-yellow status slit only one working machine, separately named.
 if variant==1:box('interior','Sign_TicketMachineDyingAmber',(x,y+.337,z+1.42),(.14,.017,.029),LIT);lights.append({'mesh':'Sign_TicketMachineDyingAmber','xyz':[x,y+.337,z+1.42],'aim':[x,y+.79,z+.8],'rgb_linear':[.82,.70,.45]})
for x,y,z,variant in [(-8.95,-11.47,0,1),(-10.08,-11.47,0,0),(-18.85,-10.08,3.84,0),(15.95,-10.30,3.84,0)]:machine(x,y,z,variant)
# Return-side platform equipment and leaned trolley, away from near rail route y=-1.34.
for x,y,z in [(-22.9,-6.2,3.84),(-7.6,-7.5,3.84),(20.2,13.52,3.84)]:
 box('interior','LuggageTrolleyDeck',(x,y,z+.27),(1.19,.69,.15),M)
 for xx in (x-.44,x+.44):
  for yy in (y-.27,y+.27):tube('interior','TrolleyWheel',[(xx-.055,yy,z+.135),(xx+.055,yy,z+.135)],.135,M,16);beam('interior','WheelAxleFork',(xx,yy,z+.135),(xx,yy,z+.20),.052,.052,M)
 for xx in (x-.51,x+.51):beam('interior','TrolleyHandle',(xx,y-.26,z+.34),(xx,y-.26,z+.99),.045,.045,M)
 beam('interior','TrolleyCrossHandle',(x-.51,y-.26,z+.99),(x+.51,y-.26,z+.99),.045,.043,M)
 for j in range(2):box('interior','TrolleySalvageFootedCase',(x-.29+j*.48,y,z+.51),(.41,.49,.32),COM)
# Original exact caretaker donor bags/crates, no flagged historical prop use. Preserve group local transforms and UV.
kit=ROOT/'kit_interior_dressing_junk_and_scavenger_camp';kf=pinned(kit/'caretaker_camp_kit.fbx');atlas=json.loads(pinned(kit/'placement_and_materials.json').read_text())['objects'];pre=set(sc.objects);bpy.ops.import_scene.fbx(filepath=str(kf));obs=[o for o in sc.objects if o not in pre];td={}
for o in obs:
 n=o.name.split('.')[0]
 if o.type!='MESH' or n not in atlas or atlas[n]['group'] not in ('Supply_Crates','Junk_Bags'):continue
 d=o.data.copy();d.transform(o.matrix_world);d.transform(Matrix.Translation(-Vector(atlas[n]['anchor_atlas_m'])))
 for i,ma in enumerate(d.materials):d.materials[i]=PAT if atlas[n]['group']=='Supply_Crates' else DARK
 td[n]=d
for o in obs:
 if o.name in bpy.data.objects:bpy.data.objects.remove(o,do_unlink=True)
assert td
def stock(role,group,at,rot=0):
 tag='CC0_'+group+'_'+str(len(donor_used)).zfill(3);allv=[]
 for n,d0 in td.items():
  if atlas[n]['group']!=group:continue
  d=d0.copy();d.transform(Matrix.Translation(Vector(at))@Matrix.Rotation(rot,4,'Z'));o=bpy.data.objects.new('CC0_'+n,d);sc.collection.objects.link(o)
  if role!='review':groups.setdefault((role,tag+'_'+n),[]).append(o)
  allv.extend(v.co.copy() for v in d.vertices)
 if role!='review':donor_used.append({'tag':tag,'name':group,'asset':'Caretaker exact original CC0 kit','at':list(at),'role':role,'bbox':[[min(v[i] for v in allv) for i in range(3)],[max(v[i] for v in allv) for i in range(3)]]})
for at in [(-19.7,-20.75,0),(-17.8,-18.7,0),(16.3,-22.00,0),(29.4,-20.6,0)]:stock('shell','Junk_Bags',at,.20)
for at in [(-18.6,-10.1,0),(-23.0,-8.0,3.84),(21.1,13.3,3.84),(12.8,-7.8,-3.84)]:stock('interior','Supply_Crates',at,.12)
# True raised curb basins on retained grade, only off-route. Context road separately recessed geometry.
for x,y,rx,ry in [(-17.7,-21.75,.94,.35),(16.9,-21.8,.78,.32)]:
 v=[(x,y,.021)]+[(x+rx*math.cos(a*math.tau/29),y+ry*math.sin(a*math.tau/29),.021) for a in range(29)]
 mesh('shell','CurbRainBasinWater',v,[(0,i+1,1+(i+1)%29) for i in range(29)],WET)
 for j in range(29):
  a=j*math.tau/29;b=(j+1)*math.tau/29
  beam('shell','CurbRainBasinLip',(x+rx*math.cos(a),y+ry*math.sin(a),.035),(x+rx*math.cos(b),y+ry*math.sin(b),.035),.045,.065,C2)
# Actual roots into moist material and rooted shrubs adjacent to tower bases, kept off all original routes.
for x,y in [(-30.8,-21.40),(-19.65,-17.85),(26.11,-19.58),(30.2,-21.6)]:
 box('shell','RootedSalvagePlanter',(x,y,.29),(1.01,.84,.58),PAT);box('shell','PlanterSoil',(x,y,.60),(.91,.74,.045),ROOTMAT)
 for i in range(10):
  q=Vector((x+R.uniform(-.35,.35),y+R.uniform(-.28,.28),.62))
  for j in range(R.randint(4,7)):
   v=q+Vector((R.uniform(-.11,.11),R.uniform(-.11,.11),.10+R.random()*.14));tube('shell','RootedShrubStem',[q,v],.013,ROOTMAT,6)
   for k in (-1,1):
    w=Vector((R.uniform(.07,.18)*k,R.uniform(-.11,.11),.08));b=Vector((0,.062,0));mesh('shell','ShrubLeaf',[tuple(v),tuple(v+w*.55+b),tuple(v+w),tuple(v+w*.55-b)],[(0,1,2),(0,2,3)],MOSS)
   q=v
# New actual mounted lamps under the actual scenic viaduct slab, positions away from route head clearance.
for x,y,z,aim in [(-4.75,-19.50,7.04,(-4.75,-18.0,0)),(4.75,-19.50,7.04,(4.75,-18.0,0))]:
 lantern('shell','Lantern_NewViaduct_'+str(abs(x))+('_L' if x<0 else '_R'),(x,y,z),aim,deck-.26)
# Actual existing interior ceiling over y=-13.36..-10.95 at z7.38 underside; lamp hangs on structural rods.
for x,y,z,target in [(-9.7,-12.04,3.39,(-9.7,-11.25,.9)),(15.95,-12.10,7.01,(16.0,-10.3,4.4))]:
 # Ground lamp hangs from actual upper platform underside z3.60; upper lamp from known canopy plate z7.38.
 lantern('interior','Lantern_NewTicket_'+str(x),(x,y,z),target,3.60 if z<4 else 7.38)


# Arrival portal: asymmetric old information/service booth, visible sign on actual wall beside aperture.
for x in (-3.35,3.42):
 box('shell','ArrivalPortalWallBracket',(x,-16.38,2.88),(.27,.38,.31),M)
 box('shell','ArrivalPortalLampHousing',(x,-16.60,2.84),(.39,.20,.14),PAT)
 box('shell','Lantern_Arrival_'+str(x),(x,-16.71,2.78),(.33,.052,.10),LIT)
 lights.append({'mesh':'Lantern_Arrival_'+str(x),'xyz':[x,-16.72,2.78],'aim':[x*.28,-15.3,1.0],'rgb_linear':[.82,.70,.45]})
glyph_board('Sign_EntryLeftDirection',-4.15,-16.40,1.85,1.55,.58)
glyph_board('Sign_RightFareDirection',4.15,-16.40,1.85,1.47,.58)
# Real off-route benches next to actual arrival wall; broken metal and grounded legs.
def bench(role,x,y,z,w):
 box(role,'WaitBenchSeat',(x,y,z+.47),(w,.48,.09),PAT)
 for xx in (x-w*.37,x+w*.37):
  for yy in (y-.17,y+.17):box(role,'WaitBenchLeg',(xx,yy,z+.22),(.10,.10,.44),M)
 box(role,'WaitBenchBack',(x,y-.235,z+.77),(w,.085,.44),COM)
 for xx in (x-w*.37,x+w*.37):beam(role,'WaitBenchBackPost',(xx,y-.20,z+.10),(xx,y-.25,z+.96),.07,.07,M)
bench('shell',-6.80,-17.81,0,2.06)
bench('interior',-4.62,-15.37,0,1.65)
bench('interior',-8.25,-4.91,0,1.73)
# Original ground counter at x=-12,y=-12.72 (actual supported). Faded route map on wall y=-12.94 near its face.
box('interior','Sign_TicketCounterInformation',(-12.1,-12.70,2.12),(2.85,.12,.74),PAT)
for x in (-13.25,-10.95):box('interior','TicketInformationWallSocket',(x,-12.80,2.13),(.15,.20,.22),M)
for i in range(4):
 x=-13.10+i*.68
 for j in range(3):
  z=1.89+j*.18;beam('interior','Sign_TicketMapGlyph',(x-.16,-12.625,z),(x+.17,-12.625,z+.075*((i+j)%2)),.035,.026,GLYPH)
# Actual tall board above platform arrival, freestanding mounted to physical base off original route y=-1.34.
for x,y in [(-17.65,-5.8),(15.75,-3.18)]:
 box('interior','PlatformDirectionBearing',(x,y,4.02),(.65,.65,.36),C2)
 tube('interior','PlatformDirectionPost',[(x,y,4.19),(x,y,6.08)],.055,M,12)
 box('interior','Sign_PlatformDirectionBoard',(x,y,5.78),(1.33,.12,.58),PAT)
 for j in range(3):beam('interior','Sign_PlatformDirectionGlyph',(x-.48+j*.35,y-.075,5.89),(x-.48+j*.35+.19,y-.075,5.68 if j%2 else 5.89),.036,.027,GLYPH)
# Distinct physical platform truss drop assemblies from actual source truss positions (x=-19,-12.18,-4.15,10.68; y=-1, real lower chord z10.04).
for x,y,z,aim in [(-19.0,-1.0,6.65,(-20.0,3.9,4.8)),(-12.18,-1.0,6.65,(-13.0,3.7,4.7)),(-4.15,-1.0,6.65,(-6.3,3.3,4.8)),(10.68,-1.0,6.78,(8.7,-1.34,4.1))]:
 tube('interior','TrussActualDropRod',[(x,y,z+.16),(x,y,10.04)],.042,M,12)
 beam('interior','TrussLampCrossbar',(x-.26,y,z+.15),(x+.26,y,z+.15),.045,.045,M)
 box('interior','TrussLampHousing',(x,y,z+.075),(.56,.25,.15),M)
 name='Lantern_TrussPlatform_'+str(x);box('interior',name,(x,y,z),(.49,.17,.025),LIT)
 lights.append({'mesh':name,'xyz':[x,y,z],'aim':aim,'rgb_linear':[.82,.70,.45]})
# Upper stair landing practical on a real floor-bearing freestanding pedestal clear of actual stair width.
x=9.15;y=-4.35;z=3.84
box('interior','LandingLightPedestal',(x,y,z+.15),(.49,.49,.30),C2)
tube('interior','LandingLightPost',[(x,y,z+.29),(x,y,z+2.33)],.068,M,14)
beam('interior','LandingLightArm',(x,y,z+2.29),(x-.40,y,z+2.29),.071,.06,M)
box('interior','LandingLightHousing',(x-.40,y,z+2.24),(.34,.21,.11),M)
box('interior','Lantern_UpperTransferPedestal',(x-.40,y,z+2.177),(.27,.138,.025),LIT)
lights.append({'mesh':'Lantern_UpperTransferPedestal','xyz':[x-.40,y,z+2.177],'aim':[6.53,-5.4,2.9],'rgb_linear':[.82,.70,.45]})
# Basement actual ground slab underside z=-.23 over these off-path positions. Three rare service practicals illuminate pump and intact dry corridor.
for x,y,target in [(5.64,3.22,(4.43,5.23,-3.0)),(13.2,10.43,(13.0,11.68,-2.8)),(-19.70,6.13,(-18.93,6.13,-2.85))]:
 lantern('interior','Lantern_PumpService_'+str(x),(x,y,-.65),target,-.23)
# Grounded inert surplus air-compressor body on actual basement slab (not a weapon; static disconnected service machinery).
x=10.98;y=8.20;z=-3.84
for xx in (x-.62,x+.62):
 for yy in (y-.26,y+.26):box('interior','CompressorFoot',(xx,yy,z+.105),(.22,.21,.21),C2)
tube('interior','InertCompressorTank',[(x-.75,y,z+.51),(x+.75,y,z+.51)],.34,M,32)
for xx in (x-.58,x+.58):beam('interior','CompressorSaddle',(xx,y-.20,z+.20),(xx,y+.20,z+.29),.13,.13,M)
box('interior','CompressorMotorSeat',(x-.30,y,z+.89),(.54,.47,.10),M)
box('interior','CompressorUnpoweredMotor',(x-.30,y,z+1.08),(.47,.37,.29),PAT)
tube('interior','CompressorDeadPressurePipe',[(x+.32,y,z+.85),(x+.32,y,z+1.08),(x+.65,y,z+1.08),(x+.65,y,z+.80)],.044,M,12)
tube('interior','CompressorGaugeHousing',[(x+.60,y-.03,z+1.08),(x+.60,y-.13,z+1.08)],.083,M,20)
# Actual rooted debris near left and right sheltered entry, but no entrance centerline clutter.
for x,y in [(-5.6,-21.62),(5.7,-22.03)]:
 stock('shell','Junk_Bags',(x,y,0),-.28)
 for j in range(4):
  xx=x+R.uniform(-.37,.37);yy=y+R.uniform(-.38,.38);box('shell','GritBrokenCementOffcut',(xx,yy,.045),(.18+R.random()*.22,.17+R.random()*.19,.09),C2)



import shutil,numpy as np
# Direct packed source ARM -> true individual roughness and metallic grayscale data maps (actual original channel values).
allm={ss.material for obs in groups.values() for ob in obs for ss in ob.material_slots if ss.material};derived={}
for ma in allm:
 if not ma.node_tree:continue
 nd=ma.node_tree.nodes;lk=ma.node_tree.links;bs=next((n for n in nd if n.type=='BSDF_PRINCIPLED'),None)
 if not bs:continue
 for node in list(nd):
  if node.type!='TEX_IMAGE' or not node.image or not any(x.is_linked for x in node.outputs):continue
  src=Path(bpy.path.abspath(node.image.filepath));n=src.name.lower()
  # Actual imported glTF ARM data: split by documented ambient/roughness/metallic G/B. No synthesized estimates.
  if '_arm_' in n:
   src=pinned(src)
   for ch,idx,socket in [('roughness',1,'Roughness'),('metallic',2,'Metallic')]:
    label=src.stem.replace('_arm_','_'+ch+'_')+'.png';dest=P/label
    if label not in derived:
     raw=bpy.data.images.load(str(src),check_existing=False);raw.colorspace_settings.name='Non-Color';buf=np.empty(len(raw.pixels),dtype=np.float32);raw.pixels.foreach_get(buf);rgba=buf.reshape(-1,4)
     values=rgba[:,idx].copy();rgba[:,:3]=values[:,None];rgba[:,3]=1
     im=bpy.data.images.new(label,2048,2048,alpha=False,float_buffer=False);im.colorspace_settings.name='Non-Color';im.pixels.foreach_set(rgba.reshape(-1));assert not dest.exists();im.filepath_raw=str(dest);im.file_format='PNG';im.save()
     bpy.data.images.remove(raw);bpy.data.images.remove(im)
     derived[label]={'file':label,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'size':[2048,2048],'source_relative':src.relative_to(REPO).as_posix(),'source_sha256':PIN[src.relative_to(REPO).as_posix()],'colorspace':'Non-Color','packed_channel':ch,'source_channel_index':idx}
    q=nd.new('ShaderNodeTexImage');q.image=bpy.data.images.load(str(dest),check_existing=True);q.image.colorspace_settings.name='Non-Color'
    for old in list(bs.inputs[socket].links):lk.remove(old)
    lk.new(q.outputs['Color'],bs.inputs[socket])
   nd.remove(node)
  elif ('albedo' in n or '_diff_' in n):
   pinned(src);node.image.colorspace_settings.name='sRGB';lk.new(node.outputs['Color'],bs.inputs['Base Color'])
  elif ('normal_gl' in n or 'nor_gl' in n):
   pinned(src);node.image.colorspace_settings.name='Non-Color';q=next((l.to_node for l in node.outputs['Color'].links if l.to_node.type=='NORMAL_MAP'),None)
   if q is None:q=nd.new('ShaderNodeNormalMap');q.inputs['Strength'].default_value=.42;lk.new(node.outputs['Color'],q.inputs['Color'])
   lk.new(q.outputs[0],bs.inputs['Normal'])
  elif 'rough' in n:
   pinned(src);node.image.colorspace_settings.name='Non-Color';lk.new(node.outputs['Color'],bs.inputs['Roughness'])
  elif 'metallic' in n or 'metalness' in n:pinned(src);node.image.colorspace_settings.name='Non-Color';lk.new(node.outputs['Color'],bs.inputs['Metallic'])
# Build exact direct chunks. Preserve original model geometry; direct evaluated triangles, each chunk <=15000.
dg=bpy.context.evaluated_depsgraph_get();byrole={'shell':[],'interior':[]};counts={};repairs={'zero_area_bevel_triangles_removed':0,'degenerate_uv_triangles_reprojected':0}
for (role,name),obs in groups.items():
 verts=[];faces=[];uvs=[];mi=[];mats=[];smooth=[];part=0
 def flush():
  global verts,faces,uvs,mi,mats,smooth,part
  if not faces:return
  n=f'{name}_Chunk{part:02d}';d=bpy.data.meshes.new(n);d.from_pydata(verts,[],faces);d.update()
  for ma in mats:d.materials.append(ma)
  uv=d.uv_layers.new(name='UVMap')
  for f,idx,uvrow,sm in zip(d.polygons,mi,uvs,smooth):
   f.material_index=idx;f.use_smooth=sm
   for li,val in zip(f.loop_indices,uvrow):uv.data[li].uv=val
  o=bpy.data.objects.new(n,d);sc.collection.objects.link(o);byrole[role].append(o);counts[n]=len(faces);assert 0<len(faces)<=15000
  verts=[];faces=[];uvs=[];mi=[];mats=[];smooth=[];part+=1
 for old in obs:
  d=bpy.data.meshes.new_from_object(old.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);d.transform(old.matrix_world);d.calc_loop_triangles();u=d.uv_layers.active;assert u is not None,old.name
  for t in d.loop_triangles:
   pv=[d.vertices[i].co.copy() for i in t.vertices];cross=(pv[1]-pv[0]).cross(pv[2]-pv[0])
   if cross.length<=1e-10:repairs['zero_area_bevel_triangles_removed']+=1;continue
   if len(faces)>=15000:flush()
   uvrow=[u.data[i].uv.copy() for i in t.loops];a=uvrow[1]-uvrow[0];b=uvrow[2]-uvrow[0]
   if not all(math.isfinite(x) for q in uvrow for x in q) or abs(a.x*b.y-a.y*b.x)<=1e-11:
    axes=[i for i in range(3) if i!=max(range(3),key=lambda j:abs(cross[j]))];uvrow=[(v[axes[0]],v[axes[1]]) for v in pv];repairs['degenerate_uv_triangles_reprojected']+=1
   ma=d.materials[t.material_index];assert ma
   if ma not in mats:mats.append(ma)
   k=len(verts);verts.extend(pv);faces.append((k,k+1,k+2));uvs.append(uvrow);mi.append(mats.index(ma));smooth.append(d.polygons[t.polygon_index].use_smooth)
  bpy.data.meshes.remove(d)
 flush()
 for old in obs:
  if old.name in bpy.data.objects:bpy.data.objects.remove(old,do_unlink=True)
print('DIRECT_CHUNKS',len(counts),sum(counts.values()),repairs,flush=True)
def channel_records(ma):
 nd=ma.node_tree.nodes;bs=next((n for n in nd if n.type=='BSDF_PRINCIPLED'),None)
 if bs is None:return []
 entries=[]
 for channel in ('Base Color','Normal','Roughness','Metallic'):
  links=bs.inputs[channel].links
  if not links:continue
  node=links[0].from_node
  if channel=='Normal' and node.type=='NORMAL_MAP' and node.inputs['Color'].links:node=node.inputs['Color'].links[0].from_node
  if node.type=='TEX_IMAGE' and node.image:entries.append((channel,node.image))
 return entries
bound={};native_bindings={};source_paths={}
for role,obs in byrole.items():
 for ma in {ss.material for o in obs for ss in o.material_slots if ss.material}:
  if not ma.node_tree:continue
  reels=channel_records(ma);entries=[]
  if not reels:continue
  # Every textured surface requires real base, normal and roughness. Official ARM also metallic.
  assert {'Base Color','Normal','Roughness'}<=set(ch for ch,im in reels),(ma.name,[ch for ch,im in reels])
  for ch,im in reels:
   src=Path(bpy.path.abspath(im.filepath))
   if src.name in derived and src.parent==P:
    q=derived[src.name];h=q['sha256'];bound[h]=q
   else:
    key=src.relative_to(REPO).as_posix() if src.is_relative_to(REPO) else None
    if key not in PIN:
     assert im.name in source_paths,(ma.name,im.filepath);src=source_paths[im.name];key=src.relative_to(REPO).as_posix()
    h=PIN[key];assert hashlib.sha256(src.read_bytes()).hexdigest()==h
    if h not in bound:
     target=P/src.name;assert not target.exists(),target
     with src.open('rb') as fi,target.open('xb') as fo:shutil.copyfileobj(fi,fo,1024*1024)
     assert hashlib.sha256(target.read_bytes()).hexdigest()==h
     bound[h]={'file':target.name,'sha256':h,'size':[2048,2048],'source_relative':key,'colorspace':im.colorspace_settings.name}
    source_paths[im.name]=src
   target=P/bound[h]['file'];im.filepath=str(target);entries.append({'channel':ch,'file':target.name,'sha256':h})
  native_bindings[ma.name]=entries
# Prune unbound linked maps in actual used materials; glTF AO is not a runtime shader channel, original source preserved outside package.
for ma in {ss.material for obs in byrole.values() for o in obs for ss in o.material_slots if ss.material}:
 if not ma.node_tree:continue
 retained={im for ch,im in channel_records(ma)}
 for n in list(ma.node_tree.nodes):
  if n.type=='TEX_IMAGE' and n.image not in retained:ma.node_tree.nodes.remove(n)
for role,obs in byrole.items():
 out=P/f'ashline_crown_{role}.fbx';assert not out.exists()
 bpy.ops.object.select_all(action='DESELECT')
 for o in obs:o.select_set(True)
 bpy.context.view_layer.objects.active=obs[0]
 bpy.ops.export_scene.fbx(filepath=str(out),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',path_mode='RELATIVE',embed_textures=False,object_types={'MESH'},add_leaf_bones=False)
meta.update({'title':'Ashline Crown original Transit Hub polish','source_baseline_unchanged':True,'original_baseline_manifest_sha256':PIN[(B/'manifest.json').relative_to(REPO).as_posix()],'lights':lights,'triangle_chunks':counts,'maps':list(bound.values()),'native_bindings':native_bindings,'donor_mesh_placements':donor_used,'direct_packing_repairs':repairs,'preflight_sha':hashlib.sha256((P/'PRE_EXPORT_ROUTE_PREFLIGHT.json').read_bytes()).hexdigest(),'review_context_excluded':True,'not_walkable':['scenic exterior viaduct and signal towers','rooftops','static fenced track']})
out=P/'manifest.json';assert not out.exists();out.write_text(json.dumps(meta,indent=2))
out=P/'ashline_crown.blend';assert not out.exists()
for im in bpy.data.images:
 if Path(im.filepath).parent==P:im.filepath='//'+Path(im.filepath).name
bpy.ops.wm.save_as_mainfile(filepath=str(out),relative_remap=False)
print('ASHLINE_EXACT_EXPORT',len(bound),'actual bound maps',len(counts),'chunks',flush=True)
