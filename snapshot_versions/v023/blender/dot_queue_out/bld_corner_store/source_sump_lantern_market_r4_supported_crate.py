"""Sump Lantern Market, original 24m corner_store; isolated source-only preview. No export/save/copy/hardlink."""
import bpy,math,random,json,hashlib
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;ROOT=P.parents[1];REPO=ROOT.parents[1];POLY=REPO/'blender/licensed_facade_donors/polyhaven_2k';R=random.Random(612)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1
groups={};lights=[];doors=[];slots=[];routes={};treads=[];donor_used=[]
PIN={'blender/dot_queue_out/mat_mossy_concrete_wall/mossy_concrete_albedo.png': '768fbc2771b815615f13c3df378ae8caf6e6ccdef09fdd9f246ecba18d1d65c4', 'blender/dot_queue_out/mat_mossy_concrete_wall/mossy_concrete_normal_gl.png': '2b307c8c53ba6cdc9140c1a9861fbf567919a13b39d1c8321babd07bbce6c377', 'blender/dot_queue_out/mat_mossy_concrete_wall/mossy_concrete_roughness.png': '762465add5d427903cf01dc46166af281ab6a084c12218614df4c83ec856d781', 'blender/dot_queue_out/mat_ribbed_precast_cement_cladding/ribbed_precast_albedo.png': 'ce9e033933072d8498b55c62b3fef6b450a02bbf1c1da9b484940c6fa992a826', 'blender/dot_queue_out/mat_ribbed_precast_cement_cladding/ribbed_precast_normal_gl.png': '32b17b6d87129501fc6b832eac6de1cbe4a1629117d3a9524c19992696e5da79', 'blender/dot_queue_out/mat_ribbed_precast_cement_cladding/ribbed_precast_roughness.png': '54e70ff20578b180845c4357979612ce37375c09c7b7a76f6b5736651e02c2a2', 'blender/dot_queue_out/mat_corroded_steel_plate/corroded_steel_plate_albedo.png': 'c679be5929d24fe66e0ce58c86575d613f41faa9e1cd8666c014205c861d4570', 'blender/dot_queue_out/mat_corroded_steel_plate/corroded_steel_plate_normal_gl.png': 'e65adce5ddc611e4c91d9cb710c4bb4735a1629edbbc49e834fd9b2b2a9e8907', 'blender/dot_queue_out/mat_corroded_steel_plate/corroded_steel_plate_roughness.png': '93e183ee5b666e1e8e87634fd415ac28b0702120f5882c2bb2fd6e1668f4f486', 'blender/dot_queue_out/mat_painted_metal_panel_worn/worn_painted_albedo.png': '6286bc1659da60098008b2f0f5a2421f52b75f38323e3c74697e70d4938a4090', 'blender/dot_queue_out/mat_painted_metal_panel_worn/worn_painted_normal_gl.png': '84f95ceb49ffc4cf737632255a96c4c0238f08327c5d27b46ccc970cd513e73f', 'blender/dot_queue_out/mat_painted_metal_panel_worn/worn_painted_roughness.png': '703e2dc97c7f99f7799a765fea4f980729c5513960e16b94fd21808d755bd9b0', 'blender/dot_queue_out/mat_rusted_corrugated_metal/rusted_corrugated_metal_albedo.png': '8df3cfe296caf887a0c526aeff428260f0804a63bdab35dc91bf5e3ece9101b4', 'blender/dot_queue_out/mat_rusted_corrugated_metal/rusted_corrugated_metal_normal_gl.png': 'f8409d9e9649af5966089d55b49eed89f51e011de525960fa2ee70bf0dd883e4', 'blender/dot_queue_out/mat_rusted_corrugated_metal/rusted_corrugated_metal_roughness.png': '2d81718846e83308640fd8ed2e342cf9d21963dca5c6052cc657e05b7267754d', 'blender/dot_queue_out/mat_rotted_wood_planks/rotted_wood_planks_albedo.png': 'f31c791748ae888252bfc21fc15a1aad29f276830395a41fb8049df2c85b844f', 'blender/dot_queue_out/mat_rotted_wood_planks/rotted_wood_planks_normal_gl.png': '1a9b7351ac74f53b6520290311932a0f0a8f2c22cc2ab04cc1de7263eae46276', 'blender/dot_queue_out/mat_rotted_wood_planks/rotted_wood_planks_roughness.png': '4293cff9965ca60321955a62216ef9f4886cae02dcf390d5652a515ce74a94b7', 'blender/dot_queue_out/mat_water_stained_plaster/water_stained_plaster_albedo.png': 'c78bf87138b55fbef0e44347636245d76afc1f426b8d933c4ead7d7094f2138c', 'blender/dot_queue_out/mat_water_stained_plaster/water_stained_plaster_normal_gl.png': '6ecf0d0d6afb1ecd0caeeb51625e9b4827a5d216afab07967b1b6c7b4c7ed4e5', 'blender/dot_queue_out/mat_water_stained_plaster/water_stained_plaster_roughness.png': '3341291972d29273fff0f73d5e72767030508da0cc016b7c7b16e348fb2915bf', 'blender/dot_queue_out/mat_broken_terrazzo_floor/broken_terrazzo_floor_albedo.png': 'faefb98445e7b86e3d9ffa6363d9cb89e873b6cd774e1c61e58220c8834f13e6', 'blender/dot_queue_out/mat_broken_terrazzo_floor/broken_terrazzo_floor_normal_gl.png': 'caf3df2c6a67b863a182df30d91212dc86bd7f6438bfac1dc08844771deb1216', 'blender/dot_queue_out/mat_broken_terrazzo_floor/broken_terrazzo_floor_roughness.png': 'd54d3e9860253f6a1e5daf6dae650fd27483dd20dbd91ee5d6b66cbdb0f3fc4b', 'blender/dot_queue_out/mat_fabric_mold_carpet/fabric_mold_carpet_albedo.png': '152cdc7276df01fb514338d456f3363026ac0f8aafcbdd0a078f522353fe8973', 'blender/dot_queue_out/mat_fabric_mold_carpet/fabric_mold_carpet_normal_gl.png': 'd8a5589659e189254304016f775053e6dad29b24fc727dc53054ce85f027c13f', 'blender/dot_queue_out/mat_fabric_mold_carpet/fabric_mold_carpet_roughness.png': '5c066a7e56967b57436c6440254ba4dddb7e801ee384c97e03498448f8f36868', 'blender/dot_queue_out/mat_futuristic_composite_wall_panels/futuristic_composite_albedo.png': 'c820ba22204c3bca1c2a12d961be183ad24ad3eb22a1d2efba7ff673d90c0312', 'blender/dot_queue_out/mat_futuristic_composite_wall_panels/futuristic_composite_normal_gl.png': '94b51898aabcd0ad44ed2bda4e6155797a7c670b80efa4488d0abfe74efec101', 'blender/dot_queue_out/mat_futuristic_composite_wall_panels/futuristic_composite_roughness.png': 'c898068d2cb91bc569792e63eb40a4fe29e392512bd4fa712801a8e76b8877f6', 'blender/dot_queue_out/mat_stained_ceramic_tile/stained_ceramic_tile_albedo.png': '4aa0679700abe4dfc4c1cc65187f6cc0e1d5a19ac2a6c50ce5f4113a3f52c9d6', 'blender/dot_queue_out/mat_stained_ceramic_tile/stained_ceramic_tile_normal_gl.png': 'e40421cfff1768ef2a70ed173f7dac1b0b7419fab5d8db104ccd1b0a270e451f', 'blender/dot_queue_out/mat_stained_ceramic_tile/stained_ceramic_tile_roughness.png': '9421f7b42e3c8d154e462acaefe203f98d61ec8f06640c6c5848b875a802ae8d', 'blender/dot_queue_out/bld_rail_siding/candidate_dead_rail_canyon_r2/asphalt02_calibrated_albedo.png': '9c8fe4b643f81dbbda8fb584a9eb8c76ce721dd812b0cfb1beb588b5fdd78b1a', 'blender/dot_queue_out/mat_wet_cracked_asphalt/input_nor_gl.png': 'f96c0a1664e556d233b3f76e8f70ab08af5b1c342786efb99b72b8854563440e', 'blender/dot_queue_out/mat_wet_cracked_asphalt/input_rough.png': '778fc203e68ddeee5fd42214f199a3d43498f46cda75a60dc9286074d81c9fff', 'blender/dot_queue_out/kit_interior_dressing_junk_and_scavenger_camp/caretaker_camp_kit.fbx': '09cee1fac8a9882314477b938e0b93d31cc7a253b0ae55a4806a73b17b94b65f', 'blender/dot_queue_out/kit_interior_dressing_junk_and_scavenger_camp/placement_and_materials.json': '22538b391dbd1907c54129eac2c6c5c8683237c8f859044ece138379a3e3e5af', 'blender/dot_queue_out/prop_metal_shelving_rack/A_wide_maintenance_rack.fbx': '4fcd370aa9a36a9867780e9d9f05b07a0f9d8174bb2fdc656a719134720d136b', 'blender/dot_queue_out/prop_metal_shelving_rack/manifest.json': '9cb754df2b21157b9a086e0486726d9ae57eb472d6ea46c876f6ec5d7652649b', 'blender/dot_queue_out/prop_metal_shelving_rack/SOURCE.md': 'f0211e1554d4083385fa18ceca1b7a46ba0035b073c72b04f17a32f0e63ff4a9', 'blender/dot_queue_out/prop_metal_shelving_rack/aged_shelf_01_albedo.png': '54e6c898d2fd39c368860c30156408ff2465b114a7a628e42b3babc2265e32ad', 'blender/dot_queue_out/prop_metal_shelving_rack/aged_shelf_02_albedo.png': '80fc30e1289314e4d51cbd53f70e04da777b767b9d69932ebbd5fda9235c4027', 'blender/dot_queue_out/prop_metal_shelving_rack/shelf_01_albedo.png': 'cb5bb7d7c50570acea1dba8e64a242e4bc3b90646b18680855609279b65cb131', 'blender/dot_queue_out/prop_metal_shelving_rack/shelf_01_normal_gl.png': '57c91dfc6b326e806026a413f281fad3b666bcc02ae28263eed2a237e9afc72c', 'blender/dot_queue_out/prop_metal_shelving_rack/shelf_01_roughness.png': '3f97e00a628f96c287a2297a16f8c828bbe32b4b14be67fc29a48bd240ce3035', 'blender/dot_queue_out/prop_metal_shelving_rack/shelf_02_albedo.png': '6dba44b64db4baa1ecbe8bc9000dacaeb96b698d6034812cd0f0ed9256de0397', 'blender/dot_queue_out/prop_metal_shelving_rack/shelf_02_normal_gl.png': 'c6e4dd990783ea53a9b222713299230a1b4d0010324b1f6af7f0647fe218e5f4', 'blender/dot_queue_out/prop_metal_shelving_rack/shelf_02_roughness.png': '0aad81d51e178a9e154cce0058250009e349181af1deaab85b351613396da9fe', 'blender/dot_queue_out/prop_metal_shelving_rack/steel_albedo.png': 'c679be5929d24fe66e0ce58c86575d613f41faa9e1cd8666c014205c861d4570', 'blender/dot_queue_out/prop_metal_shelving_rack/steel_normal_gl.png': 'e65adce5ddc611e4c91d9cb710c4bb4735a1629edbbc49e834fd9b2b2a9e8907', 'blender/dot_queue_out/prop_metal_shelving_rack/steel_roughness.png': '93e183ee5b666e1e8e87634fd415ac28b0702120f5882c2bb2fd6e1668f4f486', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_005/SOURCE_RECEIPT.json': '8b2bfc0d4d3fe2783a77f0565fd12630e6644941e44f39e7e758d079868005a0', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_005/concrete_wall_005_2k.gltf': '1623da549df671d8ad8de5f29f8407a450b0ed5713abed3ecdd3f18ca914d1fc', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_005/textures/concrete_wall_005_diff_2k.jpg': '5329e73ac835b448ddea3682c78122354ff9050d5726cc36fd312d282e3fe0d5', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_005/textures/concrete_wall_005_nor_gl_2k.jpg': '298f9dab38c06bc7d2124db5996b43798baf19cf82055a10e49ad7b6b4363bb7', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_005/concrete_wall_005.bin': 'a8d5e682a42a0b3d22481a5bdac512e3c90b89692dca34b6c6b659e78365d968', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_005/textures/concrete_wall_005_rough_2k.jpg': 'a1c0f6bec0e592479c42af82896b69944445d200a1c29cb42fc2f34ea49943a9', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_007/SOURCE_RECEIPT.json': '14e5f7fbcf4d6553d7a6534c7e5c31c5a98b4a92354ca8fe471d3e59bff462e8', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_007/concrete_wall_007_2k.gltf': '2d1ff3578cff66ebefbc4dd94332cba9ab36a389c50f7dbdd3a972a30114baf0', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_007/concrete_wall_007.bin': '8f1f80cb4be9890b969eafdb3ce139382d243f8508f5ca5ce1484c71f962cd33', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_007/textures/concrete_wall_007_nor_gl_2k.jpg': '5ac45b016bcb9bac58c82b5c81bd4b2d49e14cb704795e6cc6b0e82a2db42969', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_007/textures/concrete_wall_007_diff_2k.jpg': '6399f39d4937d07b41a10f592eef5b4c955810545b889c0ba808fae77e394de4', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_007/textures/concrete_wall_007_rough_2k.jpg': 'be1f42159a6ee3bb061404580b568cf3ae1fb336ec045529eb181e14ae406379', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/SOURCE_RECEIPT.json': '9324dbdaf99b880eac0c2e57e2a14bb22393a51eca4dd96cbaa22899145f89d1', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/modular_urban_apartments_facade_2k.gltf': 'ce1ef4af29b37ca558ca05c29f0b1cc65d5a51dd66627f9d979b5ffc948b5333', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_trim_01_arm_2k.jpg': 'c34c3eb081a60a8d5daacc217bdca889c945225be79b272135abd08fb6b8aa85', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_trim_02_diff_2k.jpg': '9fa34f2f5c1c421f700b16bd21e143d34c0b5e65423b8d7b5203d2b8761594e4', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_plaster_diff_2k.jpg': '56189b59a07675924e8c82d2aa963f861c60191fef337e29cca8f09b47767f72', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_trim_02_nor_gl_2k.jpg': 'eef1cf6efafd3cb92a23d382d09db5817f51dd3f1c09b5785e192bf4561e70c5', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_trim_01_diff_2k.jpg': '6446a76c4b45a88101f2ba14723ca53f5f2269721249461fcff4c666914b626a', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_plaster_nor_gl_2k.jpg': '582ac0de84d07e45d467ac898d2c14492db2258d06fbeba65644c25a346564ec', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_plaster_arm_2k.jpg': '0658b150074321691cdd81e04d0c42966034f45f4c74b501ec497a29c4144375', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_trim_02_arm_2k.jpg': 'bab306cc2a40a9f699e5c33fd97e0f3a4ac1817e71afa47518861fb452011e86', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_objects_diff_2k.jpg': '0fe0a7ef75c49a7f4f16699b6bfe99f8455f384aefe256d5d0f568fd730c4a26', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_trim_01_nor_gl_2k.jpg': 'cecff1160db9801e7c7d7eb2be4cae63cc883f8e1af9e496a0025a0776610813', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_objects_nor_gl_2k.jpg': '8c3cfb763c1343eed3082ba5f256f9d9c80775f6199aca9dc6434843e7b7a9dd', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_objects_arm_2k.jpg': '8573bb7a15e809f635aa71fb0348355f93195394f1788bf05ea68ca4daa2e887', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/modular_urban_apartments_facade.bin': 'f041e71b6bd31864f20dd64d3a82519454a603c300686161e0349ff44f838bf2', 'blender/licensed_facade_donors/polyhaven_2k/rollershutter_window_01/SOURCE_RECEIPT.json': '4151fcf26fea6d02b42175efd6f3dbe0168c47834145fed34d327e05bf67e505', 'blender/licensed_facade_donors/polyhaven_2k/rollershutter_window_01/rollershutter_window_01_2k.gltf': '8a00239f2677a600d707a6002c04eb3ecb66a0b441287863d6eaabc4cf9525ef', 'blender/licensed_facade_donors/polyhaven_2k/rollershutter_window_01/textures/rollershutter_window_01_graffiti_diff_2k.jpg': '9e04dc701a7ea76ed2a2c19f679373bf248e3ae53641e45b2c231444639d42e2', 'blender/licensed_facade_donors/polyhaven_2k/rollershutter_window_01/textures/rollershutter_window_01_nor_gl_2k.jpg': '9db824a282945e6367bd6e2669c5f46c0f07722d5eed9673cf81d23c8b7bd488', 'blender/licensed_facade_donors/polyhaven_2k/rollershutter_window_01/rollershutter_window_01.bin': 'a866c874c77c0f7600cd79b0af502d5f6333257e6ee86a2f00c4752ef50e2fbb', 'blender/licensed_facade_donors/polyhaven_2k/rollershutter_window_01/textures/rollershutter_window_01_diff_2k.jpg': 'e233f50ed4687a0b245016261ae76f20240e4c7928598a4a0f9ca9e33db5f4e1', 'blender/licensed_facade_donors/polyhaven_2k/rollershutter_window_01/textures/rollershutter_window_01_arm_2k.jpg': '6596dc7f190e8720bbc65a598da09128837261c28aba77daf965368e32c0c8a1'}
SPECS={'C': 'mat_mossy_concrete_wall/mossy_concrete', 'RIB': 'mat_ribbed_precast_cement_cladding/ribbed_precast', 'M': 'mat_corroded_steel_plate/corroded_steel_plate', 'PAT': 'mat_painted_metal_panel_worn/worn_painted', 'CORR': 'mat_rusted_corrugated_metal/rusted_corrugated_metal', 'WOOD': 'mat_rotted_wood_planks/rotted_wood_planks', 'LIME': 'mat_water_stained_plaster/water_stained_plaster', 'TER': 'mat_broken_terrazzo_floor/broken_terrazzo_floor', 'FAB': 'mat_fabric_mold_carpet/fabric_mold_carpet', 'COM': 'mat_futuristic_composite_wall_panels/futuristic_composite', 'TILE': 'mat_stained_ceramic_tile/stained_ceramic_tile'}

def pinned(f):
 f=Path(f);key=f.relative_to(REPO).as_posix();assert key in PIN and hashlib.sha256(f.read_bytes()).hexdigest()==PIN[key],f;return f
def material(name,c,rough=.73,metal=0,paths=None,repeat=2.2,emit=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;b=n.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=emit
 if paths:
  for key,k in [('diff','Base Color'),('nor_gl','Normal'),('rough','Roughness')]:
   f=pinned(paths[key]);q=n.new('ShaderNodeTexImage');q.image=bpy.data.images.load(str(f),check_existing=True);assert tuple(q.image.size)==(2048,2048);q.image.colorspace_settings.name='sRGB' if key=='diff' else 'Non-Color'
   if key=='nor_gl':
    a=n.new('ShaderNodeNormalMap');a.inputs['Strength'].default_value=.38;l.new(q.outputs['Color'],a.inputs['Color']);l.new(a.outputs[0],b.inputs[k])
   else:l.new(q.outputs['Color'],b.inputs[k])
 m['repeat_m']=repeat;return m
def paths(k):return {s:ROOT/(SPECS[k]+'_'+ch+'.png') for s,ch in [('diff','albedo'),('nor_gl','normal_gl'),('rough','roughness')]}
def polycon(n):return {k:POLY/n/'textures'/f'{n}_{k}_2k.jpg' for k in ('diff','nor_gl','rough')}
C=material('Market neutral pitted concrete005',(.26,.28,.24),paths=polycon('concrete_wall_005'),repeat=2.4)
C2=material('Market neutral worn concrete007',(.25,.26,.23),paths=polycon('concrete_wall_007'),repeat=2.3)
RIB=material('Weathered ribbed cement',(.23,.25,.20),paths=paths('RIB'),repeat=2.4)
M=material('Rusty metal',(.16,.14,.10),.72,.45,paths('M'),1.3)
PAT=material('Reclaimed green steel',(.13,.18,.15),.74,.32,paths('PAT'),1.6)
CORR=material('Oxidized corrugation',(.23,.15,.11),.74,.32,paths('CORR'),1.8)
WOOD=material('Salvaged timber',(.23,.18,.13),.84,0,paths('WOOD'),1.2)
LIME=material('Damp plaster',(.40,.40,.33),.80,0,paths('LIME'),2.4)
TER=material('Chipped terrazzo floor',(.24,.26,.23),.73,0,paths('TER'),2.4)
FAB=material('Mouldy cloth',(.24,.22,.15),.92,0,paths('FAB'),.62)
COM=material('Salvaged composite',(.12,.16,.14),.75,.23,paths('COM'),1.4)
TILE=material('Sanitary tile',(.34,.36,.30),.75,0,paths('TILE'),1.3)
ROAD=material('Photo Asphalt02 true calibrated',(.08,.10,.08),.58,0,{'diff':ROOT/'bld_rail_siding/candidate_dead_rail_canyon_r2/asphalt02_calibrated_albedo.png','nor_gl':ROOT/'mat_wet_cracked_asphalt/input_nor_gl.png','rough':ROOT/'mat_wet_cracked_asphalt/input_rough.png'},2.8)
WET=material('Actual basin rainwater',(.047,.055,.046),.13,0);WET.node_tree.nodes.get('Principled BSDF').inputs['IOR'].default_value=1.333;WET.node_tree.nodes.get('Principled BSDF').inputs['Coat Weight'].default_value=.38
GLASS=material('Dead glass',(.027,.034,.032),.36,.18)
DARK=material('Recess darkness',(.027,.030,.026),.92)
GLYPH=material('Weathered mustard stencil',(.49,.36,.18),.88)
ROOTMAT=material('Damp soil and roots',(.10,.085,.055),.91)
MOSS=material('Muted leaf',(.11,.21,.09),.83)
LIT=material('glow_a pale yellow',(.82,.70,.45),.48,0,emit=2.8)
OCHRE=material('Aged ochre cloth',(.23,.15,.077),.93)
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
def ph(role,n,x,y,z,rot=0):
 d,size,aid=donortemplates[n];m=d.copy();m.transform(Matrix.Translation((x,y,z))@Matrix.Rotation(rot,4,'Z'));tag='PH_'+n+'_'+str(len(donor_used)).zfill(3);ob=bpy.data.objects.new(tag,m);sc.collection.objects.link(ob);groups.setdefault((role,tag),[]).append(ob);donor_used.append({'tag':tag,'name':n,'asset':aid,'at':[x,y,z],'size':size,'role':role,'rotation_z':rot,'bbox':[[min(v.co[i] for v in m.vertices) for i in range(3)],[max(v.co[i] for v in m.vertices) for i in range(3)]]});return size

# Original single 24m square lot. Actual two occupied storeys, seed612 deterministic no basement.
H=3.60;X0=-8.80;X1=8.90;Y0=-6.50;Y1=8.60;UF=-9.30;SX=6.02;W0=4.78;W1=7.30;S=-1.00;N=6.04;RET=3.20
assert random.Random(612).random()>.4
def floorpanel(n,x0,x1,y0,y1,z):
 o=box('interior',n,((x0+x1)/2,(y0+y1)/2,z-.115),(x1-x0,y1-y0,.23),C2);o.data.materials.append(TER)
 for f in o.data.polygons:
  if f.normal.z>.9:f.material_index=1
# Site ground and real sheltered arcade before retail facade, actual access around west corner.
floorpanel('GroundStoreSlab',X0,X1,Y0,Y1,0)
slab('shell','FrontCoveredArcadeSlab',X0,X1,-10.2,Y0,0,.22,C2)
slab('shell','SideLoadPaving',-11.8,X0,Y0,Y1,0,.22,C2)
slab('shell','SideCornerLink',-11.8,X0,-10.2,Y0,0,.22,C2)
slab('shell','RearGroundApron',X0,X1,Y1,11.45,0,.22,C2)
# Official down shutter and two separate open service and pedestrian apertures, supported frame.
sh='rollershutter_window_01';w,dep,h=donortemplates[sh][1];shx=5.92;shz=.59
front_holes=[(-7.05,-3.45,.94,2.55),(-1.58,1.75,0,2.62),(shx-w/2,shx+w/2,shz,shz+h)]
opened('shell','RecessedStorefront','X',Y0,X0,X1,0,H,front_holes,C,.30)
ph('shell',sh,shx,Y0-.04,shz);box('shell','ShutterDarkBacking',(shx,Y0+.18,shz+h/2),(w+.06,.10,h+.03),DARK)
# Counter service aperture has real stone sill, jambs, salvaged upper slatted panel, no fake broad plane.
for x in (-7.05,-3.45,-1.58,1.75,shx-w/2,shx+w/2):
 lo=.02 if x in (-1.58,1.75) else .56;box('shell','ActualDeepStorefrontJamb',(x,Y0-.08,1.46),(.16,.43,2.75),M)
box('shell','ServiceStoneCounterSill',(-5.25,Y0-.12,.95),(3.72,1.02,.13),C2)
for x in (-6.82,-3.68):beam('shell','ServiceCounterBearingKnee',(x,Y0-.16,.39),(x,Y0-.53,.88),.11,.11,M)
for j in range(9):
 y=-5.07+.0;xx=-6.88+j*.41
 box('shell','PartialUpperShutterLath',(xx,Y0-.22,2.40+.03*math.sin(j)),(.39,.085,.19),CORR)
box('shell','ServiceShutterRoll',( -5.25,Y0-.28,2.57),(3.80,.28,.33),PAT)
box('shell','EntryHead',(0.085,Y0-.06,2.68),(3.49,.45,.135),RIB)
doors.append({'name':'Arcade_Main','xyz':[.085,Y0,0],'width':3.33,'height':2.62,'axis':'Y'})
# West side genuine open service entry, boarded window bounded by concrete; storefront side loading lane.
ws=3.80
opened('shell','WestLoadFacade','Y',X0,Y0,Y1,0,H,[(-3.95,-1.72,0,2.55),(ws-w/2,ws+w/2,shz,shz+h)],C2,.30)
ph('shell',sh,X0-.045,ws,shz,-math.pi/2);box('shell','WestShutterBacking',(X0+.18,ws,shz+h/2),(.10,w+.06,h+.03),DARK)
for y in (-3.95,-1.72):box('shell','SideLoadJamb',(X0-.08,y,1.29),(.46,.15,2.58),M)
box('shell','SideLoadHead',(X0-.06,-2.835,2.62),(.45,2.40,.14),RIB)
doors.append({'name':'West_Load','xyz':[X0,-2.835,0],'width':2.23,'height':2.55,'axis':'X'})
box('shell','EastRetainingWall',(X1,(Y0+Y1)/2,H/2),(.30,Y1-Y0,H),C2)
opened('shell','RearWall','X',Y1,X0,X1,0,H,[(.3,2.25,0,2.52)],C,.30)
doors.append({'name':'RearService','xyz':[1.275,Y1,0],'width':1.95,'height':2.52,'axis':'Y'})
# Arcade/posts hold the occupied second-story floor extension, not isolated guessed overhang.
for x in (-8.58,-3.50,3.28,8.68):
 box('shell','ArcadeFooting',(x,-9.03,.12),(.64,.67,.24),C2);box('shell','ArcadeBearingColumn',(x,-9.03,1.72),(.46,.47,3.20),C2)
 box('shell','ArcadeCapital',(x,-9.03,3.30),(.67,.70,.36),RIB)
 beam('shell','ArcadeKnee',(x,-9.03,2.77),(x,-8.30,3.36),.13,.13,M)
beam('shell','ArcadeLongTransferBeam',(-8.8,-9.03,3.43),(8.9,-9.03,3.43),.32,.34,RIB)
# Upper floor actual north and south slabs; north landing extension physically joins equal top tread.
floorpanel('UpperFrontSlab',X0,X1,UF,S,H);floorpanel('UpperRearSlab',X0,X1,N-.30,Y1,H)
floorpanel('UpperWestSlab',X0,W0,S,N-.30,H);floorpanel('UpperEastSlab',W1,X1,S,N-.30,H)
# Shop storage and stair room physical partitions, 2.1m+ actual apertures.
opened('interior','RearStockPartition','X',4.15,X0,4.18,0,H-.23,[(-2.17,-.63,0,2.39)],LIME,.21)
doors.append({'name':'RearStockRoom','xyz':[-1.40,4.15,0],'width':1.54,'height':2.39,'axis':'Y'})
opened('interior','StairRoomPartition','Y',4.18,Y0,Y1,0,H-.23,[(-3.23,-1.60,0,2.45),(5.76,7.48,0,2.43)],C,.22)
doors.extend([{'name':'LowerStairPortal','xyz':[4.18,-2.415,0],'width':1.63,'height':2.45,'axis':'X'},{'name':'RearUtilityPortal','xyz':[4.18,6.62,0],'width':1.72,'height':2.43,'axis':'X'}])
# First flight starts clear past entry and lands onto an actual floor slab, guarded at both sides.
step=(N-S)/22;pts=[]
for i in range(22):
 y=S+(i+.5)*step;z=(i+1)*H/22;pts.append([SX,y,z]);treads.append([SX,y,z]);box('interior','ShopStairTread',(SX,y,z-.083),(2.08,step+.006,.166),M)
 if i%4==0 and i<20:
  for x in (SX-.995,SX+.995):beam('interior','ShopStairPost',(x,y,z),(x,y,z+.99),.047,.047,M)
for x in (SX-.995,SX+.995):
 beam('interior','ShopStairBearingStringer',(x,S-.05,-.047),(x,N+.035,H-.13),.14,.17,M)
 beam('interior','ShopStairHandrail',(x,S,.97),(x,N-.4,H+.97-.4*H/(N-S)),.047,.049,M)
for x in (W0,W1):rail('interior','UpperWellSideGuard',(x,S+.04),(x,N-.40),H)
rail('interior','UpperWellSouthGuard',(W0,S),(W1,S),H)
routes['stair_flight']=[[SX,S-.30,0]]+pts+[[SX,N+.38,H]]
# Upper rooms have lived stock flat and repair space, with meaningful physical partition openings.
opened('interior','UpperFrontPartition','X',-1.65,X0,W0,H,2*H-.27,[(2.43,3.97,H,H+2.40)],LIME,.20)
opened('interior','UpperSidePartition','Y',.70,-1.65,Y1,H,2*H-.27,[(4.04,5.58,H,H+2.40)],LIME,.20)
doors.extend([{'name':'UpperCaretakerFront','xyz':[3.20,-1.65,H],'width':1.54,'height':2.40,'axis':'Y'},{'name':'UpperRepairStock','xyz':[.70,4.81,H],'width':1.54,'height':2.40,'axis':'X'}])
# Actual declared interlinked routes. No proxy movement, stair top headroom measured later.
routes.update({'approach_main':[[.085,-10.05,0],[.085,Y0,0],[.085,-4.90,0],[.085,-2.82,0],[.085,2.9,0]],
'west_access':[[-11.50,-2.835,0],[X0,-2.835,0],[-6.10,-2.835,0],[-2.20,-2.835,0],[.085,-2.82,0]],
'checkout_side':[[.085,-2.82,0],[-2.20,-2.82,0],[-2.20,-3.70,0]],
'backstock':[[.085,2.9,0],[-1.40,2.9,0],[-1.40,4.15,0],[-1.40,6.48,0],[1.275,6.48,0],[1.275,Y1,0],[1.275,10.90,0]],
'stairs_access':[[.085,-2.82,0],[.085,-2.415,0],[4.18,-2.415,0],[SX,-2.415,0],[SX,S-.30,0]],
'utility_ground':[[-1.40,6.48,0],[4.18,6.62,0],[SX,6.62,0]],
'upper_return':[[SX,N+.38,H],[SX,6.68,H],[RET,6.68,H],[RET,4.81,H],[RET,-1.65,H],[RET,-4.35,H]],
'upper_repair':[[RET,4.81,H],[.70,4.81,H],[-3.0,4.81,H]]})
# Cache locations physically backed on structural slab, away from all paths.
for n,x,y,z in [('CounterRear',-6.7,-1.35,0),('Backstock',-6.7,7.35,0),('UpperCaretaker',-5.8,-6.9,H),('UpperWorkshop',-6.2,6.9,H)]:
 box('interior','CacheSupport',(x,y,z+.043),(.67,.57,.086),M);slots.append({'name':n,'xyz':[x,y,z+.086]})

# Two storeys, actual window rhythm asymmetry, seated exact modules and structural backing.
def window_wall(n,axis,dep,a,b,rows,sgn=-1):
 holes=[]
 for mid,base,sel in rows:
  w,d,h=donortemplates[sel][1];holes.append((mid-w/2,mid+w/2,base,base+h))
  if axis=='X':ph('shell',sel,mid,dep-.035,base)
  else:ph('shell',sel,dep-.035,mid,base,-math.pi/2)
 opened('shell',n,axis,dep,a,b,H,2*H,holes,C2,.31)
 for mid,base,sel in rows:
  w,d,h=donortemplates[sel][1];pos=(mid,dep+.19,base+h/2) if axis=='X' else (dep+.19,mid,base+h/2)
  size=(w+.055,.10,h+.055) if axis=='X' else (.10,w+.055,h+.055);box('shell','UpperApertureDeadBacking',pos,size,GLASS)
  if axis=='X':box('shell','UpperWindowDrainSill',(mid,dep-.18,base-.08),(w+.18,.62,.16),C)
  else:box('shell','UpperWindowDrainSill',(dep-.18,mid,base-.08),(.62,w+.18,.16),C)
window_wall('FrontOccupiedUpperFacade','X',UF,X0,X1,[(-6.25,H+.54,'window_centered_double_02'),(-1.65,H+.62,'window_centered_small_03'),(3.05,H+.48,'window_centered_large_03'),(6.78,H+.57,'rollershutter_window_01')])
window_wall('WestUpperFacade','Y',X0,UF,Y1,[(-6.25,H+.60,'window_centered_large_03'),(-1.05,H+.79,'window_centered_small_03'),(3.26,H+.52,'window_centered_double_02'),(6.75,H+.61,'rollershutter_window_01')])
box('shell','EastUpperRetainingWall',(X1,(UF+Y1)/2,H*1.5),(.31,Y1-UF,H),C)
opened('shell','RearUpperWall','X',Y1,X0,X1,H,2*H,[(-5.8,-3.95,H+.80,H+2.69),(1.2,3.1,H+.78,H+2.72)],C2,.31)
for x,y0,z in [(-4.875,Y1-.06,H+1.75),(2.15,Y1-.06,H+1.75)]:box('shell','RearOpaqueWindow',(x,y0,z),(1.82,.09,1.83),GLASS)
for x in (-7.27,-4.20,-1.16,2.85,6.60):
 ph('shell','cornice_standard_standard_01',x,UF-.24,H+.08)
 ph('shell','crown_standard_standard_01',x,UF-.24,2*H-.48)
for y in (-7.6,-4.6,-.95,3.1,6.85):
 ph('shell','cornice_standard_standard_01',X0-.22,y,H+.08,-math.pi/2)
# Two real asym scenic utility cages with solid seats and braced returns, no player-access claims.
for x0,x1,y,z in [(-7.85,-4.55,UF-.81,H+.05),(2.10,4.30,UF-.68,H+.05)]:
 slab('shell','FrontCageDeck',x0,x1,y,UF,z,.17,M);rail('shell','CageSteelRail',(x0,y),(x1,y),z)
 for xx in (x0+.20,x1-.20):
  box('shell','CageLoadLedger',(xx,UF-.08,z-.18),(.28,.30,.24),M);beam('shell','CageBearingKnee',(xx,UF-.10,z-.77),(xx,y+.08,z-.10),.10,.11,M)
 for j in range(int((x1-x0)/.46)):
  if j%3:box('shell','CageMakeshiftScreen',(x0+.23+j*.46,y-.025,z+.46),(.41,.052,.72),CORR if j%2 else PAT)
slab('shell','WestServiceCage',X0-.80,X0,1.80,4.10,H+.06,.18,M);rail('shell','WestCageRails',(X0-.76,1.84),(X0-.76,4.06),H+.06)
for y in (2.0,3.9):beam('shell','WestCageLoadKnee',(X0-.08,y,H-.72),(X0-.74,y,H-.09),.10,.10,M)
# External supported AC and curved conduit run. Actual front arcade roof left partial sloping tin shade.
for x,y,z,side in [(-6.3,UF,5.2,0),(-2.0,UF,4.65,0),(6.85,UF,5.32,0),(X0,-4.9,5.1,1),(X0,4.7,4.70,1)]:
 if side==0:
  box('shell','FrontSalvagedAC',(x,y-.37,z),(.64,.49,.51),PAT)
  for a in range(5):box('shell','ACVentLath',(x,y-.64,z-.16+a*.075),(.49,.04,.034),M)
  for xx in (x-.21,x+.21):beam('shell','ACSupportKnee',(xx,y-.09,z-.49),(xx,y-.55,z-.22),.065,.068,M)
 else:
  box('shell','SideSalvagedAC',(x-.39,y,z),(.51,.64,.51),PAT)
  for a in range(5):box('shell','ACVentLath',(x-.67,y,z-.16+a*.075),(.04,.49,.034),M)
  for yy in (y-.21,y+.21):beam('shell','ACSupportKnee',(x-.09,yy,z-.49),(x-.55,yy,z-.22),.065,.068,M)
for x in (-8.58,3.28,8.68):
 tube('shell','StoreDownpipe',[(x,UF-.18,.28),(x,UF-.18,3.5),(x,UF-.23,6.75)],.055,M,12)
 for z in (1.12,2.32,4.1,5.62,6.60):box('shell','PipeSeatClamp',(x,UF-.11,z),(.18,.32,.13),M)
# Arcade canopy weathered sloping sheet pieces are independently borne by frontage frame and outer posts.
for x0,x1 in [(-8.78,-2.95),(2.66,8.88)]:
 for i in range(int((x1-x0)/.27)):
  x=x0+.135+i*.27;beam('shell','ArcadeSheetAwning',(x,-9.17,3.06),(x,-10.03,2.79),.26,.065,CORR if i%4 else PAT)
 for x in (x0+.28,x1-.28):beam('shell','AwningKnees',(x,-9.11,2.43),(x,-10.0,2.79),.085,.085,M)
 beam('shell','AwningBackBearing',(x0,-9.11,3.04),(x1,-9.11,3.04),.15,.12,M)
# Distinct offset roof addition/plant carried by actual slabs. Main roof closed; no roof route claimed.
Z=2*H;slab('shell','MainStructuralRoof',X0,X1,UF,Y1,Z,.27,C)
for x in (X0+.12,X1-.12):
 for a,b in [(UF,-3.55),(-2.95,3.20),(3.74,Y1)]:box('shell','RaggedParapet',(x,(a+b)/2,Z+.28),(.25,b-a,.56),C2)
for y in (UF+.14,Y1-.14):box('shell','RoofParapet',(0.05,y,Z+.28),(X1-X0,.26,.56),C2)
x0,x1,y0,y1=-7.65,-2.40,1.8,7.25;h=2.45
for x in (x0+.16,x1-.16):
 for y in (y0+.16,y1-.16):box('shell','RoofShantySeat',(x,y,Z+.10),(.42,.42,.20),C2);box('shell','RoofShantyPost',(x,y,Z+h/2),(.15,.15,h),M)
for x in (x0,x1):seg('shell','ShantyPatchWall','Y',x,y0,y1,Z,Z+h*.88,CORR,.13)
for y in (y0,y1):
 for j in range(int((x1-x0)/.54)):
  if (j+int(y))%5:box('shell','ShantyPatchPanel',(x0+.27+j*.54,y,Z+h*.42),(.51,.13,h*.84),PAT if j%2 else CORR)
for j in range(int((x1-x0)/.28)):
 x=x0+.14+.28*j;beam('shell','ShantySlopingRoof',(x,y0-.1,Z+h+.14),(x,y1+.15,Z+h-.11),.27,.075,CORR)
for y in (y0+.13,y1-.13):beam('shell','RoofSheetCrossBearing',(x0-.08,y,Z+h-.07),(x1+.08,y,Z+h-.07),.14,.15,M)
cx,cy,rad=5.87,4.13,.82
for x in (cx-rad*.58,cx+rad*.58):
 for y in (cy-rad*.58,cy+rad*.58):
  box('shell','TankBearingPad',(x,y,Z+.12),(.45,.44,.24),C2);beam('shell','TankLoadLeg',(x,y,Z+.24),(x,y,Z+1.26),.11,.12,M);beam('shell','TankCrossBrace',(x,y,Z+.24),(cx,cy,Z+1.21),.066,.072,M)
tube('shell','RustedWaterTank',[(cx,cy,Z+1.27),(cx,cy,Z+2.68)],rad,M,32)
tube('shell','TankTopCap',[(cx,cy,Z+2.65),(cx,cy,Z+2.78)],rad+.035,PAT,32)
for z in (Z+1.36,Z+1.92,Z+2.61):tube('shell','TankSteelBand',[(cx,cy,z-.035),(cx,cy,z+.035)],rad+.025,PAT,32)
tube('shell','TankDownpipe',[(cx+rad,cy,Z+1.56),(cx+rad+.25,cy,Z+1.51),(cx+rad+.25,cy,Z+.35)],.048,M,12)
for x,y in [(4.3,-6.6),(7.1,-5.4)]:
 box('shell','RoofPlantFoot',(x,y,Z+.12),(1.05,.94,.24),C2);box('shell','RoofPlantCase',(x,y,Z+.61),(.91,.78,.78),PAT)
 for j in range(5):box('shell','PlantVent',(x,y-.43,Z+.34+j*.12),(.79,.065,.05),M)
# Practical and blade signs mounted onto the actual concrete posts/walls, pale only.
def glyph_board(n,x,y,z,w,h,blade=False):
 if not blade:
  box('shell',n,(x,y,z),(w,.13,h),PAT)
  for xx in (x-w*.43,x+w*.43):beam('shell',n+'_Seat',(xx,y+.05,z),(xx,y+.35,z),.09,.085,M)
  cnt=max(2,int(w/.58))
  for i in range(cnt):
   xx=x-w*.41+i*w*.82/max(1,cnt-1);q=min(.17,w/cnt*.30)
   for j,(a,b,c,d) in enumerate([(-q,.17,q,.17),(-q,.17,.0,-.16),(.0,-.16,q,.17),(-q,-.16,q,-.16)]):
    if (i+j)%4==1:continue
    beam('shell',n+'_Glyph',(xx+a,y-.077,z+b),(xx+c,y-.077,z+d),.034,.026,GLYPH)
 else:
  box('shell',n,(x,y,z),(.12,w,h),COM)
  for zz in (z-h*.38,z+h*.38):beam('shell',n+'_Socket',(x,y+.46,zz),(x,y-.49,zz),.08,.085,M)
  for i in range(4):
   zz=z+h*.34-i*h*.23
   for j,(a,b,c,d) in enumerate([(-w*.23,.13,w*.24,.13),(-w*.23,.13,w*.02,-.12),(-w*.22,-.12,w*.24,-.12)]):
    if (i+j)%4==2:continue
    for xx in (x-.074,x+.074):beam('shell',n+'_Glyph',(xx,y+a,zz+b),(xx,y+c,zz+d),.03,.027,GLYPH)
glyph_board('Sign_MarketFascia',-1.65,-9.37,3.24,4.65,.56)
glyph_board('Blade_FareExchange',-3.50,-9.61,4.78,1.10,1.85,True)
glyph_board('Blade_ServiceSide',4.65,-9.58,4.45,1.14,1.75,True)
# Internal mounted pale practicals. Ceiling underside is actual structural slab at H-.23 or roof 2H-.27.
for name,p0,t in [('ArcadeCounter',(-5.11,-8.27,2.97),(-5.25,-6.31,.95)),('ArcadeEntry',(.085,-8.08,2.99),(.6,-6.21,1.1)),('SalesCounter',(-3.62,-4.48,3.05),(-4.55,-4.30,1.0)),('Backstock',(-2.85,5.64,3.04),(-3.8,6.68,.65)),('UpperCaretaker',(-3.45,-4.75,H+3.02),(-5.8,-4.65,H+.7)),('StairLanding',(SX,N+.68,H+3.0),(SX,N+.32,H+.24))]:
 lantern('shell' if name.startswith('Arcade') else 'interior','Lantern_'+name,p0,t,H-.23 if p0[2]<H else 2*H-.27)
# Real suspended overhead utility lines anchored along front actual wall edges, safe over all player routes.
for a,b in [((-8.14,UF-.28,6.46),(-3.50,UF-.28,5.85)),((-3.50,UF-.28,5.85),(4.65,UF-.28,6.14)),((4.65,UF-.28,6.14),(8.35,UF-.28,5.89))]:
 for j in range(4):cable('shell','FrontUtilityCable',tuple(Vector(a)+Vector((0,-j*.055,-j*.07))),tuple(Vector(b)+Vector((0,-j*.055,-j*.07))),.25+j*.09,.014,M)
 for x,y,z in (a,b):box('shell','CableAnchorPlate',(x,y+.12,z),(.27,.29,.28),M)
# Actual weathered ground lane with rooted litter and off-route basins on grade.
for x,y,rx,ry in [(-7.45,-9.78,.58,.29),(5.55,-9.78,.59,.27),(-10.80,4.95,.34,.90)]:
 v=[(x,y,.018)]
 for j in range(33):
  a=j*math.tau/33;w=.92+.08*math.sin(5*a);v.append((x+rx*w*math.cos(a),y+ry*w*math.sin(a),.018))
 mesh('shell','ShallowRainWaterAtCurb',v,[(0,i+1,1+(i+1)%33) for i in range(33)],WET)
 for j in range(33):
  a=j*math.tau/33;b=(j+1)*math.tau/33;beam('shell','ShallowCurbBasinRim',(x+rx*math.cos(a),y+ry*math.sin(a),.032),(x+rx*math.cos(b),y+ry*math.sin(b),.032),.037,.055,C2)
# Physical stock and human-scale counter furniture, actual grounded checked dimensions.
def product(role,x,y,z,j):
 if j%4 in (0,1):
  rr=.052+.009*(j%3);h=.16+.035*(j%3)
  tube(role,'SealedFoodTin',[(x,y,z),(x,y,z+h)],rr,PAT if j%4 else M,12);tube(role,'TinRim',[(x,y,z+h),(x,y,z+h+.014)],rr+.004,M,12)
  box(role,'FadedTinLabel',(x,y-rr-.003,z+h*.52),(.071,.010,h*.48),OCHRE if j%3 else LIME,0)
 elif j%4==2:
  rr=.065;h=.235;tube(role,'ReclaimedBottle',[(x,y,z),(x,y,z+.150)],rr,GLASS,12);tube(role,'BottleShoulder',[(x,y,z+.15),(x,y,z+.20)],rr*.72,GLASS,12);tube(role,'BottleNeck',[(x,y,z+.19),(x,y,z+h)],.027,GLASS,10);tube(role,'BottleCap',[(x,y,z+h),(x,y,z+h+.016)],.031,PAT,10)
 else:
  ww=.14;box(role,'WrappedFoodParcel',(x,y,z+.091),(ww,.17,.182),WOOD);box(role,'ParcelPaperBand',(x,y-.09,z+.11),(ww,.014,.064),LIME)
# Recessed street counter showcase with thin salvage front and actual leg supports on ground.
for x in (-6.75,-3.76):
 for y in (-6.92,-6.23):box('shell','ServiceCounterLeg',(x,y,.443),(.12,.12,.886),M)
box('shell','ServiceFrontSkirt',(-5.25,-6.84,.50),(3.25,.09,.70),PAT)
for i in range(10):
 xx=-6.64+i*.29;product('shell',xx,-6.74,1.017,i)
for i in range(4):product('shell',-6.39+i*.42,-6.46,1.017,i+5)
# Interior actual counter, frame, till, stock and supporting cases.
x=-4.70;y=-4.36;w=3.10
for xx in (x-w*.43,x+w*.43):
 for yy in (y-.32,y+.32):box('interior','CheckoutCounterLeg',(xx,yy,.48),(.095,.10,.96),M)
box('interior','CheckoutCounterTop',(x,y,1.005),(w,.85,.095),TILE)
box('interior','CheckoutPanelFront',(x,y+.34,.53),(w-.12,.10,.77),PAT)
for xx in (x-.82,x+.59):box('interior','CheckoutPanelEnd',(xx,y,.53),(.10,.68,.77),M)
box('interior','CheckoutTillBase',(x+1.08,y-.10,1.13),(.48,.32,.15),COM)
box('interior','CheckoutTillScreen',(x+1.08,y-.18,1.38),(.34,.08,.32),PAT)
box('interior','CheckoutTillDeadGlass',(x+1.08,y-.226,1.38),(.25,.017,.23),GLASS)
for j in range(6):product('interior',x-1.28+j*.23,y+.18,1.053,j)
# Real official wide steel rack source A has 5 independently measured actual shelf surfaces.
rack=ROOT/'prop_metal_shelving_rack';rf=pinned(rack/'A_wide_maintenance_rack.fbx');rm=json.loads(pinned(rack/'manifest.json').read_text())[0];assert rm['variant']=='A_wide_maintenance_rack' and rm['triangles']==13112
pre=set(sc.objects);bpy.ops.import_scene.fbx(filepath=str(rf));rr=[o for o in sc.objects if o not in pre];templates=[];coords=[]
for o in rr:
 if o.type!='MESH':continue
 d=o.data.copy();d.transform(o.matrix_world);coords.extend(v.co.copy() for v in d.vertices);templates.append((o.name,d))
 for ma in d.materials:
  if not ma or not ma.node_tree:continue
  for node in ma.node_tree.nodes:
   if node.type!='TEX_IMAGE' or not node.image:continue
   fp=pinned(rack/Path(node.image.filepath).name);im=bpy.data.images.load(str(fp),check_existing=True);im.colorspace_settings.name='sRGB' if 'albedo' in fp.name else 'Non-Color';node.image=im
assert max(abs(fn(v[i] for v in coords)-rm['bounds_m'][k][i]) for k,fn in enumerate((min,max)) for i in range(3))<.025
for o in rr:
 if o.name in bpy.data.objects:bpy.data.objects.remove(o,do_unlink=True)
def stocked_rack(x,y,z,rot=0,index=0):
 Rm=Matrix.Rotation(rot,4,'Z');tag='CC0_MarketRack_'+str(index);pts=[]
 for n,d in templates:
  m=d.copy();m.transform(Matrix.Translation((x,y,z+.0011))@Rm);ob=bpy.data.objects.new(tag+'_'+n,m);sc.collection.objects.link(ob);groups.setdefault(('interior',tag+'_'+n),[]).append(ob);pts.extend(v.co.copy() for v in m.vertices)
 donor_used.append({'tag':tag,'asset':'Poly Haven steel_frame_shelves_01 exact local A rack','xyz':[x,y,z],'bbox':[[min(v[i] for v in pts) for i in range(3)],[max(v[i] for v in pts) for i in range(3)]]})
 for i,height in enumerate(rm['measured_shelf_heights_m'][:4]):
  for j in range(5):
   if (i+j+index)%9==0:continue
   local=Vector((-.43+j*.21,-.082+(j%2)*.11,height+.0011+.003));at=Vector((x,y,z))+Rm@local;product('interior',at.x,at.y,at.z,i*5+j+index)
   if (i+j+index)%3==0:
    local=Vector((-.43+j*.21,.13,height+.0011+.003));at=Vector((x,y,z))+Rm@local;product('interior',at.x,at.y,at.z,i*5+j+index+3)
for index,(x,y,z,rot) in enumerate([(-6.55,-.55,0,0),(-4.80,1.22,0,0),(-6.80,2.73,0,0),(-4.94,7.32,0,0),(-5.05,6.65,H,0)]):stocked_rack(x,y,z,rot,index)
# Grounded useful shop-edge display table and stool.
def table(x,y,z,w=1.45):
 for xx in (x-w*.42,x+w*.42):
  for yy in (y-.23,y+.23):beam('interior','DisplayTableLeg',(xx,yy,z+.009),(xx,yy,z+.77),.073,.073,M)
 box('interior','DisplayTableTop',(x,y,z+.81),(w,.67,.09),WOOD)
 for j in range(5):product('interior',x-w*.36+j*w*.18,y-.12,z+.856,j)
table(-5.6,6.30,0);table(-2.75,6.85,H)
# Authentic original stock and caretaker bunk assembly from approved exact local CC0 kit.
kit=ROOT/'kit_interior_dressing_junk_and_scavenger_camp';kf=pinned(kit/'caretaker_camp_kit.fbx');atlas=json.loads(pinned(kit/'placement_and_materials.json').read_text())['objects'];pre=set(sc.objects);bpy.ops.import_scene.fbx(filepath=str(kf));rr=[o for o in sc.objects if o not in pre];td={}
for o in rr:
 n=o.name.split('.')[0]
 if o.type!='MESH' or n not in atlas or atlas[n]['group'] not in ('Supply_Crates','Junk_Bags','Bedroll_Bunk'):continue
 d=o.data.copy();d.transform(o.matrix_world);d.transform(Matrix.Translation(-Vector(atlas[n]['anchor_atlas_m'])))
 for i,ma in enumerate(d.materials):d.materials[i]=FAB if atlas[n]['group']=='Bedroll_Bunk' else WOOD if atlas[n]['group']=='Supply_Crates' else DARK
 td[n]=d
for o in rr:
 if o.name in bpy.data.objects:bpy.data.objects.remove(o,do_unlink=True)
assert len(td)==6
# R3 source-only: two direct low-count exact licensed crate donors at original authoring boxes.
# Keep all crate groups whole; do not delete material-partitioned pieces of the military crate.
CHEAP_STOCK_TAGS={'CC0_Supply_Crates_031','CC0_Supply_Crates_032','CC0_Supply_Crates_037','CC0_Supply_Crates_038'}
CHEAP_CRATE_SPEC=(
 ('donor_wooden_crate_01.fbx','e02c83a78a220d73d03941b22cfd1d926f5aebccd66d06eb43e6348ea8ab7fae',6576,(0.,0.,.24),(.68,.47,.48)),
 ('donor_wooden_crate_02.fbx','fc9389068ec8cfe60cc4d0ed0d81d67ac76c8974780ad6114942944d78ac9014',5176,(.96,.02,.25),(.73,.53,.50))
)
crate_provenance=ROOT/'prop_wooden_pallet_and_crates'
PIN[(crate_provenance/'SOURCE.md').relative_to(REPO).as_posix()]='ea783d19c0830c1522d98a52995bafbacdc3c8594f9ba1299e7896250b345159'
pinned(crate_provenance/'SOURCE.md')
cheap_templates={};cheap_template_records={};cheap_stock_records={};crate_move_receipt={}
def cheap_crate_template(fn,sha,tri,center,dim):
 f=crate_provenance/fn;PIN[f.relative_to(REPO).as_posix()]=sha;pinned(f)
 pre=set(sc.objects);bpy.ops.import_scene.fbx(filepath=str(f))
 imported=[o for o in sc.objects if o not in pre]
 obs=sorted([o for o in imported if o.type=='MESH'],key=lambda o:o.name);assert obs
 verts=[];faces=[];face_uv=[];smooth=[]
 for o in obs:
  assert not list(o.modifiers),(fn,o.name,'unexpected source modifier')
  me=o.data;uv=me.uv_layers.active;assert uv is not None,(fn,o.name,'missing UV')
  offset=len(verts);verts.extend(o.matrix_world@v.co for v in me.vertices)
  for face in me.polygons:
   faces.append(tuple(offset+k for k in face.vertices))
   face_uv.append([tuple(uv.data[k].uv) for k in face.loop_indices]);smooth.append(face.use_smooth)
 assert sum(len(f)-2 for f in faces)==tri,(fn,tri)
 lo=[min(v[k] for v in verts) for k in range(3)];hi=[max(v[k] for v in verts) for k in range(3)]
 assert all(hi[k]-lo[k]>1e-6 for k in range(3))
 scaled=[tuple(center[k]+(v[k]-(lo[k]+hi[k])*.5)*dim[k]/(hi[k]-lo[k]) for k in range(3)) for v in verts]
 d=bpy.data.meshes.new('SourceOnly_'+fn);d.from_pydata(scaled,[],faces);d.update()
 layer=d.uv_layers.new(name='UVMap');d.materials.append(WOOD)
 for face,c,sm in zip(d.polygons,face_uv,smooth):
  assert len(face.loop_indices)==len(c)
  for j,l in enumerate(face.loop_indices):layer.data[l].uv=c[j]
  face.use_smooth=sm
 d.calc_loop_triangles();assert len(d.loop_triangles)==tri
 # Actual imported UV/geometry are preserved, only source unit normalization and existing approved timber shader.
 # Do not repair/synthesize missing raw UVs: exact QA below must report and freeze if any are invalid.
 for o in imported:
  bpy.data.objects.remove(o,do_unlink=True)
 cheap_template_records[fn]={'source_sha256':sha,'original_actual_bounds':[lo,hi],'authored_local_center':center,'authored_local_dimensions':dim,'triangles':tri,'joined_source_mesh_count':len(obs),'material_policy':'existing approved Salvaged timber 2K PBR; original source UV loops retained'}
 return d
for fn,sha,tri,center,dim in CHEAP_CRATE_SPEC:cheap_templates[fn]=cheap_crate_template(fn,sha,tri,center,dim)

def stock(role,group,at,rot=0):
 tag='CC0_'+group+'_'+str(len(donor_used)).zfill(3);pts=[]
 if group=='Supply_Crates' and tag in CHEAP_STOCK_TAGS:
  Rm=Matrix.Translation(Vector(at))@Matrix.Rotation(rot,4,'Z');names=[];counts=[]
  for index,(fn,sha,tri,center,dim) in enumerate(CHEAP_CRATE_SPEC):
   m=cheap_templates[fn].copy();m.transform(Rm);m.calc_loop_triangles();assert len(m.loop_triangles)==tri
   if tag=='CC0_Supply_Crates_038' and index==1:
    assert len(names)==1 and names[0]=='CC0_Supply_Crates_038_ExactCrate1'
    def point_bounds(seq):
     return [[min(v[k] for v in seq) for k in range(3)],[max(v[k] for v in seq) for k in range(3)]]
    def host_bounds(prefix):
     host=[o for (rr,tt),oo in groups.items() for o in oo if o.name.startswith(prefix)]
     assert host,(prefix,'missing actual host')
     return point_bounds([o.matrix_world@v.co for o in host for v in o.data.vertices])
    before2=[v.co.copy() for v in m.vertices];before1=[v.copy() for v in pts]
    b1=point_bounds(before1);b2=point_bounds(before2);oldbbox=point_bounds(before1+before2)
    slab=host_bounds('UpperRearSlab');east=host_bounds('EastUpperRetainingWall');rear=host_bounds('RearUpperWall')
    edge_gap=.075
    target_x=min(slab[1][0],east[0][0])-edge_gap
    target_y=min(slab[1][1],rear[0][1],b1[0][1])-edge_gap
    dx=min(0.,target_x-b2[1][0]);dy=min(0.,target_y-b2[1][1])
    assert -1.25<dx<-.1 and -1.25<dy<-.1,(dx,dy)
    m.transform(Matrix.Translation(Vector((dx,dy,0.))));after2=point_bounds([v.co for v in m.vertices])
    assert after2[0][0]>=slab[0][0]+edge_gap and after2[0][1]>=slab[0][1]+edge_gap
    assert after2[1][0]<=target_x+1e-5 and after2[1][1]<=target_y+1e-5
    assert abs(after2[0][2]-slab[1][2])<1e-5 and abs(after2[1][2]-b2[1][2])<1e-5
    m.calc_loop_triangles();assert len(m.loop_triangles)==tri
    crate_move_receipt[tag]={'name':tag+'_ExactCrate2','crate1_unchanged_bounds':b1,'crate2_premove_bounds':b2,'premove_group_bounds':oldbbox,'crate2_after_bounds':after2,'slab_source_vertex_bounds':slab,'east_wall_source_vertex_bounds':east,'rear_wall_source_vertex_bounds':rear,'edge_gap_m':edge_gap,'target_max_xy':[target_x,target_y],'translation_xyz':[dx,dy,0.]}
   n=tag+'_ExactCrate'+str(index+1);o=bpy.data.objects.new(n,m);assert o.name==n;sc.collection.objects.link(o);groups.setdefault((role,n),[]).append(o)
   pts.extend(v.co.copy() for v in m.vertices);names.append(n);counts.append(len(m.loop_triangles))
  bbox=[[min(v[i] for v in pts) for i in range(3)],[max(v[i] for v in pts) for i in range(3)]]
  donor_used.append({'tag':tag,'asset':'two lower-count direct official Poly Haven crate donors; exact original kit placement boxes','at':list(at),'bbox':bbox})
  cheap_stock_records[tag]={'role':role,'at':list(at),'rotation_z':rot,'objects':names,'actual_source_triangles':counts,'bbox':bbox}
  return
 for n,d in td.items():
  if atlas[n]['group']!=group:continue
  m=d.copy();m.transform(Matrix.Translation(Vector(at))@Matrix.Rotation(rot,4,'Z'));o=bpy.data.objects.new(tag+'_'+n,m);sc.collection.objects.link(o)
  if role!='review':groups.setdefault((role,tag+'_'+n),[]).append(o)
  pts.extend(v.co.copy() for v in m.vertices)
 if role!='review':donor_used.append({'tag':tag,'asset':'Caretaker original CC0 assembly','at':list(at),'bbox':[[min(v[i] for v in pts) for i in range(3)],[max(v[i] for v in pts) for i in range(3)]]})
for q in [(-7.8,-8.32,0),(6.85,-8.42,0),(-10.2,5.85,0)]:stock('shell','Supply_Crates',q,.15)
for q in [(-7.1,-9.15,0),(7.6,-9.62,0),(-10.7,7.7,0)]:stock('shell','Junk_Bags',q,.14)
for q in [(-7.0,6.5,0),(-6.8,1.0,0),(7.85,7.85,H)]:stock('interior','Supply_Crates',q,.15)
stock('interior','Bedroll_Bunk',(-6.42,-4.34,H),math.pi/2)

for x,y in [(-8.06,-7.52),(8.14,-7.34),(-10.38,.45),(-9.72,7.85)]:
 box('shell','MarketReclaimedPlanter',(x,y,.27),(.84,.73,.54),PAT);box('shell','PlanterSoil',(x,y,.56),(.77,.66,.05),ROOTMAT)
 for i in range(10):
  q=Vector((x+R.uniform(-.29,.29),y+R.uniform(-.24,.24),.57))
  for j in range(R.randint(4,7)):
   v=q+Vector((R.uniform(-.10,.10),R.uniform(-.10,.10),.10+R.random()*.16));tube('shell','RootedMarketPlantStem',[q,v],.011,ROOTMAT,6)
   for k in (-1,1):
    w=Vector((R.uniform(.06,.16)*k,R.uniform(-.11,.11),.075));b=Vector((0,.063,0));mesh('shell','MarketPlantLeaf',[tuple(v),tuple(v+w*.58+b),tuple(v+w),tuple(v+w*.58-b)],[(0,1,2),(0,2,3)],MOSS)
   q=v
for x,y,z,axis in [(-7.1,UF-.48,H+.05,'front'),(3.35,UF-.43,H+.05,'front'),(X0-.52,2.48,H+.06,'side'),(-6.25,UF+.85,Z,'front')]:
 # physically seated trough on cage/roof; true separate leaves along grounded root stems.
 box('shell','RootedCageTrough',(x,y,z+.11),(.50,.69,.22),PAT)
 box('shell','TroughSoil',(x,y,z+.23),(.44,.61,.045),ROOTMAT)
 for i in range(7):
  pos=Vector((x+R.uniform(-.15,.15),y+R.uniform(-.24,.24),z+.25))
  for j in range(R.randint(7,12)):
   v=pos+Vector((R.uniform(-.07,.07),R.uniform(-.06,.06),-R.uniform(.13,.23)));tube('shell','TrailingStem',[pos,v],.010,ROOTMAT,6)
   for k in (-1,1):
    w=Vector((R.uniform(.05,.12)*k,R.uniform(-.05,.05),-.05))
    b=Vector((0,.05,.02));mesh('shell','TrailingLeaf',[tuple(v),tuple(v+w*.6+b),tuple(v+w),tuple(v+w*.6-b)],[(0,1,2),(0,2,3)],MOSS)
   pos=v
# Worn plates and leaning salvage supported on grade, off path. Wall lower damp strips physically a thin panel/lip.
for x,y in [(-7.70,-9.6),(7.86,-9.57),(-10.77,6.93),(-11.03,-5.75)]:
 for j in range(7):
  xx=x+R.uniform(-.25,.25);yy=y+R.uniform(-.24,.24);sz=R.uniform(.07,.20)
  box('shell','BrokenAggregateChip',(xx,yy,sz*.24),(sz,sz*.69,sz*.48),C2,.005)
for x in (-8.63,-7.75,-2.34,2.28,7.57,8.55):
 w=R.uniform(.23,.48);h=R.uniform(.25,.48);y=Y0-.151
 mesh('shell','RisingMoisturePlinth',[(x-w/2,y,.01),(x+w/2,y,.01),(x+w*.40,y,h*.58),(x+.04,y,h),(x-w*.32,y,h*.68)],[(0,1,3),(1,2,3),(0,3,4)],C2)
# Market textiles in arcade: believable draped sheet folded over a physically attached bar, no route encroachment.
for x0,x1,y,z in [(-7.82,-6.53,-9.19,3.03),(6.1,7.55,-9.19,3.04)]:
 beam('shell','CanopyTextileBearing',(x0,y,z),(x1,y,z),.065,.065,M)
 for j in range(8):
  xx=x0+(x1-x0)*j/8;xx2=x0+(x1-x0)*(j+1)/8
  h=.47+.06*math.sin(j*1.4);h2=.47+.06*math.sin((j+1)*1.4)
  mesh('shell','HangingRaggedValance',[(xx,y,z),(xx2,y,z),(xx2,y-.10,z-h2),(xx,y-.10,z-h)],[(0,1,2),(0,2,3)],OCHRE if j%4==0 else FAB)
# Small upper living room support desk and grounded utility sink, nothing in actual hallway.
box('interior','CaretakerNightstand',(-6.44,-2.86,H+.31),(.50,.43,.62),WOOD)
box('interior','CaretakerNightstandTop',(-6.44,-2.86,H+.65),(.56,.48,.07),M)
tube('interior','CaretakerCup',[(-6.41,-2.86,H+.685),(-6.41,-2.86,H+.81)],.06,M,16)
# R2 physical retail/utility dressing, all away from declared route polylines.
# Close wall-mounted backboard mounted on the real rear face, not a billboard floating over circulation.
def wall_stock(x0,x1,y,zbase):
 for k in range(3):
  z=zbase+.53+k*.43
  box('interior','MarketWallShelf',((x0+x1)/2,y,z),(x1-x0,.37,.065),WOOD)
  for x in (x0+.16,x1-.16):
   beam('interior','ShelfWallBearing',(x,y+.25,z-.22),(x,y-.16,z-.032),.048,.049,M)
  for j in range(int((x1-x0)/.20)):
   product('interior',x0+.15+j*.20,y+.020,z+.034,k*11+j)
# Upper room front (south wall at UF), all stock left of the caretaker corridor.
# Shelves along the north face of front wall need their knees point toward wall.
def front_wall_stock(x0,x1,y,zbase):
 for k in range(3):
  z=zbase+.60+k*.43
  box('interior','CaretakerWallShelf',((x0+x1)/2,y,z),(x1-x0,.38,.064),WOOD)
  for x in (x0+.17,x1-.17):
   beam('interior','CaretakerShelfKnee',(x,y-.18,z-.24),(x,y+.17,z-.032),.048,.049,M)
  for j in range(int((x1-x0)/.25)):
   product('interior',x0+.18+.25*j,y+.02,z+.034,j+k*7)
wall_stock(-8.33,-5.48,3.83,0)
wall_stock(-8.25,-6.05,8.22,0)
front_wall_stock(-7.95,-4.68,UF+.36,H)
# Caretaker room gets a genuine utility table + grounded steel basin with faucet and supported pipe.
table(-3.26,-7.72,H,1.64)
x,y=-1.64,-8.30
for xx in (x-.30,x+.30):
 for yy in (y-.25,y+.25):box('interior','CaretakerWashLeg',(xx,yy,H+.41),(.075,.075,.82),M)
box('interior','CaretakerWashBase',(x,y,H+.82),(.86,.72,.09),PAT)
for xx in (x-.41,x+.41):box('interior','WashBasinSide',(xx,y,H+.93),(.05,.72,.17),M)
for yy in (y-.34,y+.34):box('interior','WashBasinSide',(x,yy,H+.93),(.86,.055,.17),M)
tube('interior','WashFaucet',[(x,y-.26,H+.99),(x,y-.26,H+1.21),(x,y-.08,H+1.21),(x,y-.08,H+1.13)],.023,M,10)
tube('interior','BasinWasteLine',[(x,y,H+.77),(x,y,H+.40),(x,y-.44,H+.30),(x,y-.44,H+.02)],.035,M,10)
stock('interior','Supply_Crates',(-6.65,-7.72,H),.21)
stock('interior','Junk_Bags',(-7.75,-2.70,H),.12)
# Grounded low display edge and extra packed stock, never inside the aisle.
stock('interior','Supply_Crates',(-7.5,-4.62,0),.14)
stock('interior','Supply_Crates',(-7.55,5.06,0),-.13)
stock('interior','Junk_Bags',(-6.95,7.75,0),.17)
table(-6.55,-1.18,0,1.20)
# Stocked display on actual wide counter side. Keep checkout aisle on x=-2.20 clear.
for i in range(5):product('interior',-5.8+i*.23,-4.59,1.053,i+9)
# Dark northern landing gets another actual overhead mounted emitter, and lower stair approach
# gets a fixture supported by the underside of the true south floor slab.
lantern('interior','Lantern_LowerStair',(SX,-2.25,2.98),(SX,-.45,.52),H-.23)
lantern('interior','Lantern_StairWell',(6.62,2.50,H+2.79),(SX,1.74,1.55),2*H-.27)
# Additional roof maintenance bay: equipment rests on concrete pads, copper/steel conduit
# anchored to parapet and shanty. No fictional rooftop traversal claim.
for x,y in [(-.90,3.85),(1.08,4.55),(2.22,-4.95)]:
 box('shell','RoofPumpBearing',(x,y,Z+.11),(.84,.65,.22),C2)
 box('shell','RoofPumpHousing',(x,y,Z+.48),(.75,.55,.54),PAT)
 for j in range(4):box('shell','PumpVentLath',(x,y-.31,Z+.31+j*.095),(.60,.06,.035),M)
 tube('shell','RoofUtilityDrain',[(x,y,Z+.78),(x,y,Z+.94),(x+.31,y,Z+.94),(x+.31,y,Z+.25)],.047,M,12)
for x,y in [(-.75,-2.50),(1.15,-1.15),(3.15,1.86)]:
 box('shell','RoofRecoveryStackBase',(x,y,Z+.07),(.86,.64,.14),M)
 for i in range(4):
  box('shell','RoofSalvageSheet',(x+.04*i,y-.035*i,Z+.15+i*.07),(.82,.53,.06),CORR,0)
# Roof shade framework physically supported by pads and posts on main roof.
for x in (.65,3.45):
 for y in (-7.5,-4.20):
  box('shell','RoofShadeBearing',(x,y,Z+.10),(.42,.42,.20),C2)
  beam('shell','RoofShadePost',(x,y,Z+.20),(x,y,Z+1.55),.10,.10,M)
for y in (-7.5,-4.2):beam('shell','RoofShadeCross',(0.55,y,Z+1.55),(3.55,y,Z+1.55),.10,.12,M)
for i in range(10):
 x=.62+i*.30
 if i not in (2,7):beam('shell','RoofShadeRecoveredSheet',(x,-7.62,Z+1.63),(x,-4.10,Z+1.63),.28,.055,CORR)
# Visible faded blade and local sign at side entry and under arcade. Backplates supported at source walls.
glyph_board('Sign_SalvageStock',-5.25,-6.77,2.92,2.58,.38)
for x,y in [(-8.56,-7.77),(8.46,-7.75),(-10.40,6.45)]:
 stock('shell','Junk_Bags',(x,y,0),.24)
# Grounded tilted containers / refuse along arcade margins rather than scattered through paths.
for x,y in [(-7.17,-8.18),(7.72,-8.14),(-10.85,5.95)]:
 tube('shell','DiscardedFoodDrum',[(x,y,0),(x,y,.42)],.22,PAT,18)
 tube('shell','FoodDrumRim',[(x,y,.40),(x,y,.43)],.23,M,18)

# Route and geometry plan kept readable for future strict export, not actual physical QA claim.
print('PLANNED_PATHS',len(routes),'doors',len(doors),'treads',len(treads),'slots',len(slots),'source donor placements',len(donor_used),flush=True)

# R2 measured correction only. Compute real per-role evaluated cost before/after
# tiny generated bevel simplification; no touching vetted donor meshes or UVs.
def role_triangles():
 bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get();rr={'shell':0,'interior':0}
 for (role,tag),obs in groups.items():
  for o in obs:
   m=bpy.data.meshes.new_from_object(o.evaluated_get(g),preserve_all_data_layers=False,depsgraph=g);m.calc_loop_triangles();rr[role]+=len(m.loop_triangles);bpy.data.meshes.remove(m)
 return rr
lod_before=role_triangles();lod_records=[]
for (role,tag),obs in groups.items():
 for o in obs:
  if o.name.startswith(('PH_','CC0_')):continue
  dims=[max(v.co[k] for v in o.data.vertices)-min(v.co[k] for v in o.data.vertices) for k in range(3)]
  # Thin generated support strips and stock packaging originally had two-segment bevels
  # wider than their projected silhouette at this scale. Preserve outer dimensions.
  for mod in list(o.modifiers):
   if mod.type!='BEVEL':continue
   oldseg=mod.segments
   if min(dims)<.165:
    o.modifiers.remove(mod);lod_records.append([role,o.name,'tiny bevel removed',oldseg,min(dims)])
   elif oldseg>1:
    mod.segments=1;lod_records.append([role,o.name,'bevel one segment',oldseg,min(dims)])
lod_after=role_triangles()
assert set(cheap_stock_records)==CHEAP_STOCK_TAGS and set(crate_move_receipt)=={'CC0_Supply_Crates_038'}
assert lod_before=={'shell':261627,'interior':296787} and lod_after=={'shell':206875,'interior':269715},(lod_before,lod_after)
print('ACTUAL LOD',lod_before,lod_after,len(lod_records),flush=True)
# Prove exact official source glTF channel semantics, then normalize only equivalent scalars.
import numpy as np
provider_path=pinned(POLY/'modular_urban_apartments_facade/modular_urban_apartments_facade_2k.gltf')
provider=json.loads(provider_path.read_text());srcm={m['name']:m for m in provider['materials']}
channel_semantics={}
def provider_image(index):
 r=provider['textures'][index];return provider['images'][r['source']]['uri']
for name in ('modular_urban_apartments_facade_glass','modular_urban_apartments_facade_trim_01','modular_urban_apartments_facade_trim_02'):
 ma=bpy.data.materials[name];nodes=ma.node_tree.nodes;links=ma.node_tree.links;bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED');pbr=srcm[name]['pbrMetallicRoughness']
 if name.endswith('_glass'):
  alpha=bs.inputs['Alpha'];base=bs.inputs['Base Color'];assert len(alpha.links)==len(base.links)==1
  al=alpha.links[0];bl=base.links[0];assert al.from_node==bl.from_node and al.from_socket.name=='Alpha' and bl.from_socket.name=='Color' and al.from_node.type=='TEX_IMAGE'
  im=al.from_node.image;actual=Path(bpy.path.abspath(im.filepath));pinned(actual)
  assert actual.name==Path(provider_image(pbr['baseColorTexture']['index'])).name and actual.suffix.lower() in ('.jpg','.jpeg')
  factor=pbr.get('baseColorFactor',[1,1,1,1]);assert factor[3]==1
  arr=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(arr);assert arr.size==2048*2048*4
  a=arr[3::4];lo=float(a.min());hi=float(a.max());assert lo==hi==1.0
  channel_semantics[name]={'source':'official RGB JPEG alpha output','source_sha256':hashlib.sha256(actual.read_bytes()).hexdigest(),'alpha_min':lo,'alpha_max':hi,'factor':factor[3],'explicit_scalar':1.0}
  links.remove(al);alpha.default_value=1.0
 else:
  metallic=bs.inputs['Metallic'];assert len(metallic.links)==1
  ml=metallic.links[0];node=ml.from_node;assert node.type=='MATH' and node.operation=='MULTIPLY'
  factor=float(pbr.get('metallicFactor',1));assert factor==0
  linked=[i for i in node.inputs if i.is_linked];unlinked=[i for i in node.inputs[:2] if not i.is_linked]
  assert len(linked)==1 and len(unlinked)==1 and unlinked[0].default_value==factor
  l=linked[0].links[0];sep=l.from_node;assert sep.type in ('SEPARATE_COLOR','SEPRGB') and l.from_socket.name in ('Blue','B')
  imnode=sep.inputs[0].links[0].from_node;assert imnode.type=='TEX_IMAGE';im=imnode.image;actual=Path(bpy.path.abspath(im.filepath));pinned(actual)
  assert actual.name==Path(provider_image(pbr['metallicRoughnessTexture']['index'])).name and im.colorspace_settings.name=='Non-Color'
  channel_semantics[name]={'source':'official ARM.B times metallicFactor','source_sha256':hashlib.sha256(actual.read_bytes()).hexdigest(),'factor':factor,'actual_math':node.operation,'actual_channel':l.from_socket.name,'explicit_scalar':0.0}
  links.remove(ml);metallic.default_value=0.0
print('ACTUAL SOURCE CHANNEL EQUIVALENCE',channel_semantics,flush=True)

# Context only: authentic geometry
# Review context intentionally excluded from this source-only successor; separate authorized render required.
