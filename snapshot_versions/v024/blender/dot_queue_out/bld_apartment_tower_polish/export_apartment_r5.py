# Apartment Tower POLISH R1 - authored donor-based isolated preview. NOT a new canonical or export.
import bpy,math,random,json,hashlib,sys
assert "--execute-r5" in sys.argv
from pathlib import Path
from mathutils import Vector,Matrix
D=Path(__file__).resolve().parent
ROOT=D.parents[3]
PINS={'blender/dot_queue_out/bld_apartment_tower/apartment_tower_interior.fbx': 'e6bd997331df2b9968957b76a31506e1e6b55b5e28d622b8670816c826270821', 'blender/dot_queue_out/bld_apartment_tower/apartment_tower_master.blend': '36423618f8580d34031fda5f571e47720d49150eb962a48ce577c91ea7cc4900', 'blender/dot_queue_out/bld_apartment_tower/apartment_tower_shell.fbx': 'cfbada19746cea573594aaa2801559a83afd00ba3957a66b59d7eed4fdd8e5f6', 'blender/dot_queue_out/bld_apartment_tower/corroded_steel_plate_albedo.png': 'c679be5929d24fe66e0ce58c86575d613f41faa9e1cd8666c014205c861d4570', 'blender/dot_queue_out/bld_apartment_tower/corroded_steel_plate_metalness.png': '88874fdf2c8fdedcd7d8914ca886f05ebe86e9e2b96d8c8176eba8adba60a37b', 'blender/dot_queue_out/bld_apartment_tower/corroded_steel_plate_normal_gl.png': 'e65adce5ddc611e4c91d9cb710c4bb4735a1629edbbc49e834fd9b2b2a9e8907', 'blender/dot_queue_out/bld_apartment_tower/corroded_steel_plate_roughness.png': '93e183ee5b666e1e8e87634fd415ac28b0702120f5882c2bb2fd6e1668f4f486', 'blender/dot_queue_out/bld_apartment_tower/dining_table_1k_metalness.png': '333d70c86f0039c1f3b52e2bf324f05d15e50e4566310efd77d5b6cffb3f3ccd', 'blender/dot_queue_out/bld_apartment_tower/dining_table_1k_roughness.png': '240973830ecfac6d22253295a92724cfb383211839522e99ede154e40135b77e', 'blender/dot_queue_out/bld_apartment_tower/dining_table_arm_1k.jpg': 'f50a5105bb4c25985c726b1fa65b04bbfc5972794d08a970bd1a97c435159ad4', 'blender/dot_queue_out/bld_apartment_tower/dining_table_diff_1k.jpg': 'af239dc33b8444c5d9ca653d502ee1a1f0bac1845a7a522a00eae6c3a0d62b97', 'blender/dot_queue_out/bld_apartment_tower/dining_table_nor_gl_1k.jpg': '156d4bd665864b806973290c1c702dda3fc80736c91623311992f2ca2e773d84', 'blender/dot_queue_out/bld_apartment_tower/electric_stove_1k_metalness.png': '013a24a9e7ff6f4ea5e2ae80612da0c6e0c05f58908e2c6a4c54158e01b2a126', 'blender/dot_queue_out/bld_apartment_tower/electric_stove_1k_roughness.png': '1ab99d8016a3ed584fcf101bb6065109e005ba3fe8242c87ddcff06b342542f3', 'blender/dot_queue_out/bld_apartment_tower/electric_stove_arm_1k.jpg': '8ca9f3f56a8e4ba6f67b6748af09aed2b02bf76c451a71ee962374e52e0b4aa2', 'blender/dot_queue_out/bld_apartment_tower/electric_stove_diff_1k.jpg': '61bc269714bf37f2bf057c113c17664e224c998c78ea50f1ed85b5d2e6f2e938', 'blender/dot_queue_out/bld_apartment_tower/electric_stove_nor_gl_1k.jpg': '66a2f47cd0f218dc4650927e11c169b438251521b4efc556f031aa3a3b57c4f6', 'blender/dot_queue_out/bld_apartment_tower/futuristic_composite_albedo.png': 'c820ba22204c3bca1c2a12d961be183ad24ad3eb22a1d2efba7ff673d90c0312', 'blender/dot_queue_out/bld_apartment_tower/futuristic_composite_metalness.png': 'deccb0d8ca4769a1dabd8a98dd9c188b7e96808e5a0dce3bbc9dee10ce882201', 'blender/dot_queue_out/bld_apartment_tower/futuristic_composite_normal_gl.png': '94b51898aabcd0ad44ed2bda4e6155797a7c670b80efa4488d0abfe74efec101', 'blender/dot_queue_out/bld_apartment_tower/futuristic_composite_roughness.png': 'c898068d2cb91bc569792e63eb40a4fe29e392512bd4fa712801a8e76b8877f6', 'blender/dot_queue_out/bld_apartment_tower/manifest.json': '8c7fb9f2090e378ffb939245f221da740be9f7fbdd22d5824c8f066c0a3c7b6c', 'blender/dot_queue_out/bld_apartment_tower/mossy_concrete_albedo.png': '768fbc2771b815615f13c3df378ae8caf6e6ccdef09fdd9f246ecba18d1d65c4', 'blender/dot_queue_out/bld_apartment_tower/mossy_concrete_normal_gl.png': '2b307c8c53ba6cdc9140c1a9861fbf567919a13b39d1c8321babd07bbce6c377', 'blender/dot_queue_out/bld_apartment_tower/mossy_concrete_roughness.png': '762465add5d427903cf01dc46166af281ab6a084c12218614df4c83ec856d781', 'blender/dot_queue_out/bld_apartment_tower/plastic_crate_01_1k_metalness.png': '6d2ab142d407fc84c58ee5e8370291377d9c3412f67ea4e1b01a91f512b705c3', 'blender/dot_queue_out/bld_apartment_tower/plastic_crate_01_1k_roughness.png': '62da183c3064777f26ea3c4373537081a6f57326322979e214cdb0ef79f13c64', 'blender/dot_queue_out/bld_apartment_tower/plastic_crate_01_arm_1k.jpg': '9a4af28d6fe8d5459a3c1a8706c0f8877221873ac9b83de580e6cfa63c3ecaa0', 'blender/dot_queue_out/bld_apartment_tower/plastic_crate_01_diff_1k.jpg': 'd9109a42e397e39bbd7f42976d93122dbd5ccdef8ff64bce353571e1c1b994f6', 'blender/dot_queue_out/bld_apartment_tower/plastic_crate_01_nor_gl_1k.jpg': '6f0c44778216d50672d6a23660b22dec8b96bb6e71518d699c24630c34cf9217', 'blender/dot_queue_out/bld_apartment_tower/QA_INDEPENDENT.json': 'ea128474d25310ba0a6ee54f34c97469036dc7c7a08d96657f1a1f86141c934d', 'blender/dot_queue_out/bld_apartment_tower/ribbed_precast_albedo.png': 'ce9e033933072d8498b55c62b3fef6b450a02bbf1c1da9b484940c6fa992a826', 'blender/dot_queue_out/bld_apartment_tower/ribbed_precast_normal_gl.png': '32b17b6d87129501fc6b832eac6de1cbe4a1629117d3a9524c19992696e5da79', 'blender/dot_queue_out/bld_apartment_tower/ribbed_precast_roughness.png': '54e70ff20578b180845c4357979612ce37375c09c7b7a76f6b5736651e02c2a2', 'blender/dot_queue_out/bld_apartment_tower/sofa_02_1k_metalness.png': 'd3c9b70f6a109f46942b7645e0e7d28f4d4a48b276eb39d2fb54f90719c65467', 'blender/dot_queue_out/bld_apartment_tower/sofa_02_1k_roughness.png': '0f8242f3cd6657c146a7e6b2f33d2de151ffc4c9a3e284f8de4b34e07cb307f6', 'blender/dot_queue_out/bld_apartment_tower/sofa_02_arm_1k.jpg': 'f2813f32cd9ec42a9080590d0953ac9e272d9baa0b22fdb5910bf325157393c6', 'blender/dot_queue_out/bld_apartment_tower/sofa_02_diff_1k.jpg': '4ff65c782578b52eee89cb96cc4e258ce1b6848e1a7655019af1f7207c749840', 'blender/dot_queue_out/bld_apartment_tower/sofa_02_nor_gl_1k.jpg': 'c97a359703a8ce1cee62cbd9dc4013b611d821afb7769810983b464ebc5d0cfe', 'blender/dot_queue_out/bld_apartment_tower/trashbag_1k_metalness.png': '27b78cd881e75b295c32c338e91c25a2ffc8ae5ea2a0c8a8b1fb6ccab1577c92', 'blender/dot_queue_out/bld_apartment_tower/trashbag_1k_roughness.png': '2bd57cdcd6266435eefd312de90629a56afb6fd4439c2ce69999bd7aa3f0f25d', 'blender/dot_queue_out/bld_apartment_tower/trashbag_arm_1k.jpg': '95e69ba47bc7b84f342cdbe4385cfab670295827740fb09407b967ea2114c0aa', 'blender/dot_queue_out/bld_apartment_tower/trashbag_diff_1k.jpg': '676e01cbeef39b51c9ecd67315c952a605c8db9c11544fbe11e14dcbd00be27f', 'blender/dot_queue_out/bld_apartment_tower/trashbag_nor_gl_1k.jpg': '33ddb9711bb3ab2ff1ed19fa361a4251909643fada7e5579a28f6346a58b4daf', 'blender/dot_queue_out/bld_apartment_tower/water_stained_plaster_albedo.png': 'c78bf87138b55fbef0e44347636245d76afc1f426b8d933c4ead7d7094f2138c', 'blender/dot_queue_out/bld_apartment_tower/water_stained_plaster_normal_gl.png': '6ecf0d0d6afb1ecd0caeeb51625e9b4827a5d216afab07967b1b6c7b4c7ed4e5', 'blender/dot_queue_out/bld_apartment_tower/water_stained_plaster_roughness.png': '3341291972d29273fff0f73d5e72767030508da0cc016b7c7b16e348fb2915bf', 'blender/dot_queue_out/bld_apartment_tower/wet_cracked_asphalt_albedo.png': '08f25b233ed81f2535d829c7a2f76a585e4206a20d08363b2a234679ffd2d33e', 'blender/dot_queue_out/bld_apartment_tower/wet_cracked_asphalt_normal_gl.png': 'f96c0a1664e556d233b3f76e8f70ab08af5b1c342786efb99b72b8854563440e', 'blender/dot_queue_out/bld_apartment_tower/wet_cracked_asphalt_roughness.png': '37f76c35f1560f52c404ec2e4b804e2fffdfdb2e43182f0bbbf3ba448525fafc', 'blender/dot_queue_out/bld_apartment_tower/wooden_bookshelf_worn_1k_metalness.png': 'f3f3ecaaee8be6ea5f6417e74b7babad83d7742568f7d3d787a04c8ebd19ecc1', 'blender/dot_queue_out/bld_apartment_tower/wooden_bookshelf_worn_1k_roughness.png': '8473411b85c2bd5e059a31e02e731564c15c477466842c5782631eb5e231fc94', 'blender/dot_queue_out/bld_apartment_tower/wooden_bookshelf_worn_arm_1k.jpg': '41b3aca38fb55cb300d971016a597c80425da3744a6d33d82fe78f9dbe609eaa', 'blender/dot_queue_out/bld_apartment_tower/wooden_bookshelf_worn_diff_1k.jpg': '970f60178decadd0d8fb1e5872f718350a49b027fd69469210c41ead350cba56', 'blender/dot_queue_out/bld_apartment_tower/wooden_bookshelf_worn_nor_gl_1k.jpg': '90ffb1b3f7bb638d5a7e1a2b244a260d623e314a6010a6b8c23c57203e510ac9', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/SOURCE_RECEIPT.json': '9324dbdaf99b880eac0c2e57e2a14bb22393a51eca4dd96cbaa22899145f89d1', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/modular_urban_apartments_facade_2k.gltf': 'ce1ef4af29b37ca558ca05c29f0b1cc65d5a51dd66627f9d979b5ffc948b5333', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_trim_01_arm_2k.jpg': 'c34c3eb081a60a8d5daacc217bdca889c945225be79b272135abd08fb6b8aa85', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_trim_02_diff_2k.jpg': '9fa34f2f5c1c421f700b16bd21e143d34c0b5e65423b8d7b5203d2b8761594e4', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_plaster_diff_2k.jpg': '56189b59a07675924e8c82d2aa963f861c60191fef337e29cca8f09b47767f72', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_trim_02_nor_gl_2k.jpg': 'eef1cf6efafd3cb92a23d382d09db5817f51dd3f1c09b5785e192bf4561e70c5', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_trim_01_diff_2k.jpg': '6446a76c4b45a88101f2ba14723ca53f5f2269721249461fcff4c666914b626a', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_plaster_nor_gl_2k.jpg': '582ac0de84d07e45d467ac898d2c14492db2258d06fbeba65644c25a346564ec', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_plaster_arm_2k.jpg': '0658b150074321691cdd81e04d0c42966034f45f4c74b501ec497a29c4144375', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_trim_02_arm_2k.jpg': 'bab306cc2a40a9f699e5c33fd97e0f3a4ac1817e71afa47518861fb452011e86', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_objects_diff_2k.jpg': '0fe0a7ef75c49a7f4f16699b6bfe99f8455f384aefe256d5d0f568fd730c4a26', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_trim_01_nor_gl_2k.jpg': 'cecff1160db9801e7c7d7eb2be4cae63cc883f8e1af9e496a0025a0776610813', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_objects_nor_gl_2k.jpg': '8c3cfb763c1343eed3082ba5f256f9d9c80775f6199aca9dc6434843e7b7a9dd', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_objects_arm_2k.jpg': '8573bb7a15e809f635aa71fb0348355f93195394f1788bf05ea68ca4daa2e887', 'blender/licensed_facade_donors/polyhaven_2k/modular_urban_apartments_facade/modular_urban_apartments_facade.bin': 'f041e71b6bd31864f20dd64d3a82519454a603c300686161e0349ff44f838bf2', 'blender/licensed_facade_donors/polyhaven_2k/rollershutter_window_01/SOURCE_RECEIPT.json': '4151fcf26fea6d02b42175efd6f3dbe0168c47834145fed34d327e05bf67e505', 'blender/licensed_facade_donors/polyhaven_2k/rollershutter_window_01/rollershutter_window_01_2k.gltf': '8a00239f2677a600d707a6002c04eb3ecb66a0b441287863d6eaabc4cf9525ef', 'blender/licensed_facade_donors/polyhaven_2k/rollershutter_window_01/textures/rollershutter_window_01_graffiti_diff_2k.jpg': '9e04dc701a7ea76ed2a2c19f679373bf248e3ae53641e45b2c231444639d42e2', 'blender/licensed_facade_donors/polyhaven_2k/rollershutter_window_01/textures/rollershutter_window_01_nor_gl_2k.jpg': '9db824a282945e6367bd6e2669c5f46c0f07722d5eed9673cf81d23c8b7bd488', 'blender/licensed_facade_donors/polyhaven_2k/rollershutter_window_01/rollershutter_window_01.bin': 'a866c874c77c0f7600cd79b0af502d5f6333257e6ee86a2f00c4752ef50e2fbb', 'blender/licensed_facade_donors/polyhaven_2k/rollershutter_window_01/textures/rollershutter_window_01_diff_2k.jpg': 'e233f50ed4687a0b245016261ae76f20240e4c7928598a4a0f9ca9e33db5f4e1', 'blender/licensed_facade_donors/polyhaven_2k/rollershutter_window_01/textures/rollershutter_window_01_arm_2k.jpg': '6596dc7f190e8720bbc65a598da09128837261c28aba77daf965368e32c0c8a1', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_007/SOURCE_RECEIPT.json': '14e5f7fbcf4d6553d7a6534c7e5c31c5a98b4a92354ca8fe471d3e59bff462e8', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_007/concrete_wall_007_2k.gltf': '2d1ff3578cff66ebefbc4dd94332cba9ab36a389c50f7dbdd3a972a30114baf0', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_007/concrete_wall_007.bin': '8f1f80cb4be9890b969eafdb3ce139382d243f8508f5ca5ce1484c71f962cd33', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_007/textures/concrete_wall_007_nor_gl_2k.jpg': '5ac45b016bcb9bac58c82b5c81bd4b2d49e14cb704795e6cc6b0e82a2db42969', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_007/textures/concrete_wall_007_diff_2k.jpg': '6399f39d4937d07b41a10f592eef5b4c955810545b889c0ba808fae77e394de4', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_007/textures/concrete_wall_007_rough_2k.jpg': 'be1f42159a6ee3bb061404580b568cf3ae1fb336ec045529eb181e14ae406379', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_005/SOURCE_RECEIPT.json': '8b2bfc0d4d3fe2783a77f0565fd12630e6644941e44f39e7e758d079868005a0', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_005/concrete_wall_005_2k.gltf': '1623da549df671d8ad8de5f29f8407a450b0ed5713abed3ecdd3f18ca914d1fc', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_005/textures/concrete_wall_005_diff_2k.jpg': '5329e73ac835b448ddea3682c78122354ff9050d5726cc36fd312d282e3fe0d5', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_005/textures/concrete_wall_005_nor_gl_2k.jpg': '298f9dab38c06bc7d2124db5996b43798baf19cf82055a10e49ad7b6b4363bb7', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_005/concrete_wall_005.bin': 'a8d5e682a42a0b3d22481a5bdac512e3c90b89692dca34b6c6b659e78365d968', 'blender/licensed_facade_donors/polyhaven_2k/concrete_wall_005/textures/concrete_wall_005_rough_2k.jpg': 'a1c0f6bec0e592479c42af82896b69944445d200a1c29cb42fc2f34ea49943a9', 'blender/dot_queue_out/bld_rail_siding/asphalt02_calibrated_albedo.png': '9c8fe4b643f81dbbda8fb584a9eb8c76ce721dd812b0cfb1beb588b5fdd78b1a', 'blender/dot_queue_out/bld_rail_siding/asphalt02_raw_normal_gl.png': 'f96c0a1664e556d233b3f76e8f70ab08af5b1c342786efb99b72b8854563440e', 'blender/dot_queue_out/bld_rail_siding/asphalt02_raw_roughness.png': '778fc203e68ddeee5fd42214f199a3d43498f46cda75a60dc9286074d81c9fff'}
SELECTED={'wall_window_centered_large_01': {'gltf_mesh': 73, 'source_bounds_y_up': [[-3.000000476837158, 0, 0], [0, 3.000000476837158, 0]], 'tris': 2944, 'translation': [11, 4, 0], 'material_indices': [4]}, 'wall_window_centered_large_02': {'gltf_mesh': 74, 'source_bounds_y_up': [[-3.000000476837158, 0, 0], [0, 3.000000476837158, 0]], 'tris': 2944, 'translation': [11, 8, 0], 'material_indices': [4]}, 'wall_window_centered_large_03': {'gltf_mesh': 77, 'source_bounds_y_up': [[-3.000000476837158, 0, -0.18000012636184692], [0, 3.000000476837158, 0]], 'tris': 4608, 'translation': [11, 12, 0], 'material_indices': [4]}, 'wall_window_centered_double_03': {'gltf_mesh': 78, 'source_bounds_y_up': [[-3.000000476837158, 0, -0.1800001561641693], [0, 3.000000476837158, 0]], 'tris': 5504, 'translation': [19, 12, 0], 'material_indices': [4]}, 'wall_window_centered_double_02': {'gltf_mesh': 79, 'source_bounds_y_up': [[-3.000000476837158, 0, 0], [0, 3.000000476837158, 0]], 'tris': 2944, 'translation': [19, 8, 0], 'material_indices': [4]}, 'wall_window_centered_small_02': {'gltf_mesh': 83, 'source_bounds_y_up': [[-3.000000476837158, 0, 0], [0, 3.000000476837158, 0]], 'tris': 3776, 'translation': [15, 8, 0], 'material_indices': [4]}, 'wall_window_offset_small_03': {'gltf_mesh': 87, 'source_bounds_y_up': [[-3.000000476837158, 0, 0], [0, 3.000000476837158, 0]], 'tris': 3776, 'translation': [23, 8, 0], 'material_indices': [4]}, 'wall_window_offset_small_04': {'gltf_mesh': 90, 'source_bounds_y_up': [[-3.000000476837158, 0, 0], [0, 3.000000476837158, 0]], 'tris': 3776, 'translation': [23, 8, -2], 'material_indices': [4]}, 'window_centered_large_02': {'gltf_mesh': 128, 'source_bounds_y_up': [[-2.560009479522705, 0.29999980330467224, -0.24000000953674316], [-0.4399905204772949, 2.299999475479126, 0.1500074714422226]], 'tris': 1264, 'translation': [11, 8, 0], 'material_indices': [0, 1]}, 'window_centered_large_01': {'gltf_mesh': 131, 'source_bounds_y_up': [[-2.560009479522705, -3.427267074584961e-07, -0.24000000953674316], [-0.4399905204772949, 2.299999475479126, 0.1500074714422226]], 'tris': 1408, 'translation': [11, 4, 0], 'material_indices': [0, 1]}, 'window_centered_large_03': {'gltf_mesh': 134, 'source_bounds_y_up': [[-2.370000123977661, 0.453000009059906, -0.164400115609169], [-0.630000114440918, 2.1376383304595947, 0.040474262088537216]], 'tris': 730, 'translation': [11, 12, 0], 'material_indices': [0, 1, 2]}, 'window_centered_double_02': {'gltf_mesh': 135, 'source_bounds_y_up': [[-2.810009479522705, 0.29999980330467224, -0.24000000953674316], [-0.18999040126800537, 2.299999475479126, 0.1500074714422226]], 'tris': 1614, 'translation': [19, 8, 0], 'material_indices': [0, 1]}, 'window_centered_double_03': {'gltf_mesh': 137, 'source_bounds_y_up': [[-2.6700000762939453, 0.453000009059906, -0.21440011262893677], [-0.33000004291534424, 2.1376383304595947, 0.040474262088537216]], 'tris': 810, 'translation': [19, 12, 0], 'material_indices': [2, 0, 1]}, 'window_offset_small_03': {'gltf_mesh': 138, 'source_bounds_y_up': [[-1.3100095987319946, 0.29999980330467224, -0.24000000953674316], [-0.18999040126800537, 2.299999475479126, 0.1500074714422226]], 'tris': 807, 'translation': [23, 8, 0], 'material_indices': [0, 1]}, 'window_offset_small_04': {'gltf_mesh': 141, 'source_bounds_y_up': [[-2.810009479522705, 0.29999980330467224, -0.24000000953674316], [-1.6899904012680054, 2.299999475479126, 0.1500074714422226]], 'tris': 807, 'translation': [23, 8, -2], 'material_indices': [0, 1]}, 'window_centered_small_02': {'gltf_mesh': 144, 'source_bounds_y_up': [[-2.060009479522705, 0.29999980330467224, -0.24000000953674316], [-0.9399904012680054, 2.299999475479126, 0.1500074714422226]], 'tris': 807, 'translation': [15, 8, 0], 'material_indices': [0, 1]}}
def checked(rel):
 p=ROOT/rel;assert p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==PINS[rel],rel
 return p
def load(rel):
 return bpy.data.images.load(str(checked(rel)),check_existing=True)
BASE='blender/dot_queue_out/bld_apartment_tower/'
DONOR='blender/licensed_facade_donors/polyhaven_2k/'
PINS.update({'blender/interiors/raw/dining_table/dining_table_1k.gltf': '6af2b850b0524d364b4c89869c6c70112b8d340317a256cf35fbe739040654c7', 'blender/interiors/raw/dining_table/textures/dining_table_nor_gl_1k.jpg': '156d4bd665864b806973290c1c702dda3fc80736c91623311992f2ca2e773d84', 'blender/interiors/raw/dining_table/textures/dining_table_diff_1k.jpg': 'af239dc33b8444c5d9ca653d502ee1a1f0bac1845a7a522a00eae6c3a0d62b97', 'blender/interiors/raw/dining_table/textures/dining_table_arm_1k.jpg': 'f50a5105bb4c25985c726b1fa65b04bbfc5972794d08a970bd1a97c435159ad4', 'blender/interiors/raw/electric_stove/electric_stove_1k.gltf': '3be4d1b9ec0ead3c41ea8ef09d61e3b7611b69cbeea26a40ea87355acb0b3c55', 'blender/interiors/raw/electric_stove/textures/electric_stove_nor_gl_1k.jpg': '66a2f47cd0f218dc4650927e11c169b438251521b4efc556f031aa3a3b57c4f6', 'blender/interiors/raw/electric_stove/textures/electric_stove_diff_1k.jpg': '61bc269714bf37f2bf057c113c17664e224c998c78ea50f1ed85b5d2e6f2e938', 'blender/interiors/raw/electric_stove/textures/electric_stove_arm_1k.jpg': '8ca9f3f56a8e4ba6f67b6748af09aed2b02bf76c451a71ee962374e52e0b4aa2', 'blender/interiors/raw/plastic_crate_01/plastic_crate_01_1k.gltf': '42556fc8e39e5834ebf474dff79d4c0524fd3074be6c86c0c6704a10be8b3756', 'blender/interiors/raw/plastic_crate_01/textures/plastic_crate_01_nor_gl_1k.jpg': '6f0c44778216d50672d6a23660b22dec8b96bb6e71518d699c24630c34cf9217', 'blender/interiors/raw/plastic_crate_01/textures/plastic_crate_01_diff_1k.jpg': 'd9109a42e397e39bbd7f42976d93122dbd5ccdef8ff64bce353571e1c1b994f6', 'blender/interiors/raw/plastic_crate_01/textures/plastic_crate_01_arm_1k.jpg': '9a4af28d6fe8d5459a3c1a8706c0f8877221873ac9b83de580e6cfa63c3ecaa0', 'blender/interiors/raw/sofa_02/sofa_02_1k.gltf': '5df114209f9b956ccd4831eaeef469a81339ab371d0056eb6d5d29eee08eb431', 'blender/interiors/raw/sofa_02/textures/sofa_02_nor_gl_1k.jpg': 'c97a359703a8ce1cee62cbd9dc4013b611d821afb7769810983b464ebc5d0cfe', 'blender/interiors/raw/sofa_02/textures/sofa_02_diff_1k.jpg': '4ff65c782578b52eee89cb96cc4e258ce1b6848e1a7655019af1f7207c749840', 'blender/interiors/raw/sofa_02/textures/sofa_02_arm_1k.jpg': 'f2813f32cd9ec42a9080590d0953ac9e272d9baa0b22fdb5910bf325157393c6', 'blender/interiors/raw/trashbag/trashbag_1k.gltf': '22202e1ec48d924577584dce6751d5ab198fd7c0aee44602e9a7317b5b60a4a7', 'blender/interiors/raw/trashbag/textures/trashbag_nor_gl_1k.jpg': '33ddb9711bb3ab2ff1ed19fa361a4251909643fada7e5579a28f6346a58b4daf', 'blender/interiors/raw/trashbag/textures/trashbag_diff_1k.jpg': '676e01cbeef39b51c9ecd67315c952a605c8db9c11544fbe11e14dcbd00be27f', 'blender/interiors/raw/trashbag/textures/trashbag_arm_1k.jpg': '95e69ba47bc7b84f342cdbe4385cfab670295827740fb09407b967ea2114c0aa', 'blender/interiors/raw/wooden_bookshelf_worn/wooden_bookshelf_worn_1k.gltf': 'a1c5b3f1e71ae0b5eb73047e8097bceaa5f17e5d2d0d7ae1b8053d5ec0878fc6', 'blender/interiors/raw/wooden_bookshelf_worn/textures/wooden_bookshelf_worn_nor_gl_1k.jpg': '90ffb1b3f7bb638d5a7e1a2b244a260d623e314a6010a6b8c23c57203e510ac9', 'blender/interiors/raw/wooden_bookshelf_worn/textures/wooden_bookshelf_worn_diff_1k.jpg': '970f60178decadd0d8fb1e5872f718350a49b027fd69469210c41ead350cba56', 'blender/interiors/raw/wooden_bookshelf_worn/textures/wooden_bookshelf_worn_arm_1k.jpg': '41b3aca38fb55cb300d971016a597c80425da3744a6d33d82fe78f9dbe609eaa'})
PINS.update({'blender/interiors/raw/wooden_crate_01/meta.json': '13b1411c8bd9660149939d8a8377e2b6bc4a2c06340518850b3b08dfe1583b06', 'blender/interiors/raw/wooden_crate_01/wooden_crate_01.bin': '85f381f8035f7a6f2f3b848640894c6d3333b261946dd8a338c0fe19e0bea21e', 'blender/interiors/raw/wooden_crate_01/wooden_crate_01_1k.gltf': 'fd9c6073acfc671e12b64666053f2805ae33aff5d3dbbcfe5c97c08c06644927', 'blender/interiors/raw/wooden_crate_01/textures/wooden_crate_01_arm_1k.jpg': 'cd0b031c3924905e16ffd78ead062c2cc274148c4104d09635310097738b4679', 'blender/interiors/raw/wooden_crate_01/textures/wooden_crate_01_diff_1k.jpg': '16653f4abaf4c1d9bca94bde3bd8c54d0ea9a5298d1648abcf57de1f7ecc34cc', 'blender/interiors/raw/wooden_crate_01/textures/wooden_crate_01_nor_gl_1k.jpg': 'f4ea44c7dc1686123d337039cb713d74e8a2dbc6d1bd2beeac276d06f5df3fab'})
for rel in PINS:checked(rel)
native=checked(BASE+'apartment_tower_master.blend')
bpy.ops.wm.open_mainfile(filepath=str(native),load_ui=False)
assert Path(bpy.data.filepath).resolve()==native
s=bpy.context.scene
manifest=json.loads(checked(BASE+'manifest.json').read_text())
qa=json.loads(checked(BASE+'QA_INDEPENDENT.json').read_text())
shell=bpy.data.collections['EXPORT_SHELL'];interior=bpy.data.collections['EXPORT_INTERIOR'];context=bpy.data.collections['REVIEW_CONTEXT_NOT_EXPORTED']
# Ensure actual baseline maps remain direct, verified from original canonical path, not source aliases elsewhere.
for im in bpy.data.images:
 if not im.filepath:continue
 fn=Path(im.filepath.replace(chr(92),'/')).name
 if BASE+fn in PINS:im.filepath=str(checked(BASE+fn));im.reload()
# Source node materials only, no colored emissions. Build physically coherent concrete PBR with raw provider maps.
def material(n,files,rep,metal=0,roughfactor=1):
 m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;p=nt.nodes.get('Principled BSDF');p.inputs['Metallic'].default_value=metal
 for rel,role in zip(files,('Base Color','Normal','Roughness')):
  tx=nt.nodes.new('ShaderNodeTexImage');tx.image=load(rel);tx.image.colorspace_settings.name='sRGB' if role=='Base Color' else 'Non-Color'
  if role=='Normal':
   no=nt.nodes.new('ShaderNodeNormalMap');no.inputs['Strength'].default_value=.72;nt.links.new(tx.outputs[0],no.inputs['Color']);nt.links.new(no.outputs[0],p.inputs[role])
  elif role=='Roughness' and roughfactor!=1:
   mathnode=nt.nodes.new('ShaderNodeMath');mathnode.operation='MULTIPLY';mathnode.inputs[1].default_value=roughfactor;nt.links.new(tx.outputs[0],mathnode.inputs[0]);nt.links.new(mathnode.outputs[0],p.inputs[role])
  else:nt.links.new(tx.outputs[0],p.inputs[role])
 return m
def concrete(id):
 return material('Neutral photographed '+id,[DONOR+id+'/textures/'+id+'_'+s+'_2k.jpg' for s in ('diff','nor_gl','rough')],2.2 if id.endswith('007') else 1.2)
C7=concrete('concrete_wall_007');C5=concrete('concrete_wall_005')
ROAD=material('Actual dark Asphalt02 damp aggregate',[BASE.replace('bld_apartment_tower','bld_rail_siding')+f for f in ('asphalt02_calibrated_albedo.png','asphalt02_raw_normal_gl.png','asphalt02_raw_roughness.png')],3,roughfactor=.56)
# Keep all old structural/room geometry; remap photographed surface only on actual named exterior structural panels and street.
for ob in list(shell.objects)+list(interior.objects)+list(context.objects):
 if ob.type!='MESH':continue
 if ob.name.startswith(('Party wall structural spine','Precast load jamb','Precast sill below opening','Facade blocked return/header','Rear structural jamb','Rear endpoint pier','Rear radiator sill','Layered adjacent metal shop return','Near lane retaining pier')):
  ob.data=ob.data.copy();ob.data.materials.clear();ob.data.materials.append(C7 if int(abs(ob.location.z)*10)%3 else C5)
 if ob.name.startswith('Single asphalt review road'):
  ob.data=ob.data.copy();ob.data.materials.clear();ob.data.materials.append(ROAD)
 if ob.name.startswith('Localized low runoff puddle'):
  for ma in ob.data.materials:
   p=ma.node_tree.nodes.get('Principled BSDF')
   if p:
    p.inputs['Base Color'].default_value=(.025,.034,.030,1);p.inputs['Roughness'].default_value=.035;p.inputs['IOR'].default_value=1.333
# Actual donor import, source name and local bounds checked. No entire atlas replicated.
def ingest(id):
 rel=DONOR+id+'/'+id+'_2k.gltf';prev=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(checked(rel)))
 obs=[o for o in bpy.data.objects if o not in prev];bpy.context.view_layer.update()
 for o in obs:
  if o.type!='MESH':continue
  for m in o.data.materials:
   if not m or not m.node_tree:continue
   for nd in m.node_tree.nodes:
    if nd.type=='TEX_IMAGE' and nd.image:
     fn=Path(nd.image.filepath.replace(chr(92),'/')).name;rp=DONOR+id+'/textures/'+fn
     if rp in PINS:nd.image.filepath=str(checked(rp));nd.image.reload()
   for pn in [v for v in m.node_tree.nodes if v.type=='BSDF_PRINCIPLED']:
    for l in list(pn.inputs['Emission Strength'].links):m.node_tree.links.remove(l)
    pn.inputs['Emission Strength'].default_value=0
 return obs
fa=ingest('modular_urban_apartments_facade');fo={o.name:o for o in fa if o.type=='MESH'}
for name,rec in SELECTED.items():
 assert name in fo,name
 o=fo[name];o.data.calc_loop_triangles();assert len(o.data.loop_triangles)==rec['tris'],(name,len(o.data.loop_triangles),rec['tris'])
 # Actual imported local-oriented world vectors relative atlas origin, after glTF coordinate conversion (x,z,-y).
 pts=[o.matrix_world@v.co-o.matrix_world.translation for v in o.data.vertices]
 lo,hi=rec['source_bounds_y_up'];target=[(lo[0],hi[0]),(-hi[2],-lo[2]),(lo[1],hi[1])]
 for i,(a,b) in enumerate(target):assert abs(min(p[i] for p in pts)-a)<.004 and abs(max(p[i] for p in pts)-b)<.004,(name,i,target)
# Native dark authored frame textures retained; trim01 may be orange cast patch, desaturate only material graph.
for m in {slot.material for o in fa if o.type=='MESH' for slot in o.material_slots if slot.material}:
 if not m.use_nodes:continue
 if m.name.endswith('_trim_01'):
  nt=m.node_tree;p=nt.nodes.get('Principled BSDF')
  if p and p.inputs['Base Color'].links:
   src=p.inputs['Base Color'].links[0].from_socket;nd=nt.nodes.new('ShaderNodeHueSaturation');nd.inputs['Saturation'].default_value=.15;nd.inputs['Value'].default_value=.80;nt.links.new(src,nd.inputs['Color']);nt.links.new(nd.outputs['Color'],p.inputs['Base Color'])
# Neutral shutter object only, source mesh 552 triangles. Never use graffiti variant.
sh=ingest('rollershutter_window_01');so=next(o for o in sh if o.type=='MESH' and o.name=='rollershutter_window_01');so.data.calc_loop_triangles();assert len(so.data.loop_triangles)==552
for m in so.data.materials:
 if m and m.use_nodes:
  nt=m.node_tree;p=nt.nodes.get('Principled BSDF')
  if p and p.inputs['Base Color'].links:
   src=p.inputs['Base Color'].links[0].from_socket;nd=nt.nodes.new('ShaderNodeHueSaturation');nd.inputs['Saturation'].default_value=.35;nd.inputs['Value'].default_value=.52;nt.links.new(src,nd.inputs['Color']);nt.links.new(nd.outputs['Color'],p.inputs['Base Color'])
# Rebase exact donor local atlas origin and retain authored world orientation. Wall neutral surface UV at true scale, native frame UV unchanged.
placed=[];pair_specs=[];shutter_specs=[];anchor_checks=[]
def clone(o,name,anchor,scale,ang,col,wall=None):
 n=o.copy();n.data=o.data.copy();n.parent=None;col.objects.link(n)
 mw=o.matrix_world.copy();mw.translation=Vector((0,0,0))
 n.matrix_world=Matrix.Translation(Vector(anchor))@Matrix.Rotation(ang,4,'Z')@Matrix.Diagonal((*scale,1))@mw
 n.name=name
 if wall:
  n.data.materials.clear();n.data.materials.append(wall);uv=n.data.uv_layers.active or n.data.uv_layers.new(name='MetricUV')
  rep=2.2 if wall==C7 else 1.2
  for poly in n.data.polygons:
   for li in poly.loop_indices:
    pt=n.matrix_world@n.data.vertices[n.data.loops[li].vertex_index].co
    # wall facing south/north or directly along side; separate consistent metric basis.
    u=pt.x if abs(math.cos(ang))>.5 else pt.y
    uv.data[li].uv=(u/rep,pt.z/rep)
 placed.append(n);return n
def pair(tag,var,anchor,w,h,ang,col,wall):
 scale=(w/3,1,h/3)
 a=clone(fo['wall_window_'+var],'CC0_ApartmentWall_'+tag,anchor,scale,ang,col,wall)
 b=clone(fo['window_'+var],'CC0_ApartmentWindow_'+tag,anchor,scale,ang,col)
 # Original actual shell behind stays load-bearing. No new walkable holes created.
 if col==shell:pair_specs.append((tag,anchor,w,h,ang,a.name,b.name))
 return a,b
def shutter(tag,x,y,z,w,h,ang,col):
 # Actual neutral mesh centered x, ground min z; depth remains original 0.3m.
 n=clone(so,'CC0_NeutralShutter_'+tag,(x,y,z),(w/2.1,.75,h/1.8507268),ang,col)
 if col==shell:shutter_specs.append((tag,(x,y,z),w,h,ang,n.name))
 return n
# Front actual authored bay stack. Retain deep existing back walls, structural lintels, floor slabs, and entrance.
variants=['centered_large_01','centered_double_02','centered_large_03','centered_small_02','offset_small_03','offset_small_04','centered_large_02','centered_double_03']
olddecor=('Glazing mullion','Scavenged shutter patch','Folded steel patch backing','Horizontal shutter slat with shadow groove','Bolted shutter side channel')
for o in list(shell.objects):
 if o.name.startswith(olddecor):bpy.data.objects.remove(o,do_unlink=True)
for k in range(6):
 z=k*3.54
 for i,(x,y,w) in enumerate([(-5.75,-15.45,4.7),(-.5,-15.04,4.0),(5.05,-14.35,4.55)]):
  if k==0 and i==1:continue
  v=variants[(k*3+i*2)%len(variants)]
  pair('front_%d_%d'%(k,i),v,(x+w/2-.018,y-.28,z+.07),w-.036,3.39,0,shell,C7 if (k+i)%3 else C5)
  if (k+i*2)%4==1:
   sx=x+w*.22 if i!=1 else x-.18*w
   shutter('front_%d_%d'%(k,i),sx,y-.48,z+.82,w*.42,1.67,0,shell)
# Physical supplemental architecture helpers with actual metric UV, narrow rolled edges.
def block(col,n,p,dim,mat,b=.012):
 x,y,z=[v/2 for v in dim]
 vs=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
 fs=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.update();ob=bpy.data.objects.new(n,me);col.objects.link(ob);ob.location=p;me.materials.append(mat);uv=me.uv_layers.new(name='MetricUV')
 for f in me.polygons:
  u,v=[i for i in range(3) if i!=max(range(3),key=lambda j:abs(f.normal[j]))]
  for li in f.loop_indices:
   c=me.vertices[me.loops[li].vertex_index].co;uv.data[li].uv=((c[u]+p[u])/2.2,(c[v]+p[v])/2.2)
 if b:
  md=ob.modifiers.new('Rolled worn edge','BEVEL');md.width=min(b,min(dim)*.12);md.segments=1
 return ob
def beam(col,n,a,b,w,m):
 a,b=Vector(a),Vector(b);o=block(col,n,(a+b)/2,(w,w,(b-a).length),m,.005);o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o
def tube(col,n,a,b,r,m,sides=16):
 a,b=Vector(a),Vector(b);length=(b-a).length
 vs=[(r*math.cos(math.tau*i/sides),r*math.sin(math.tau*i/sides),z) for z in (-length/2,length/2) for i in range(sides)]
 fs=[tuple(reversed(range(sides))),tuple(range(sides,sides*2))]+[(i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)]
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.update();ob=bpy.data.objects.new(n,me);col.objects.link(ob);ob.location=(a+b)/2;ob.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();me.materials.append(m)
 uv=me.uv_layers.new(name='MetricUV')
 for poly in me.polygons:
  for j,li in enumerate(poly.loop_indices):
   p=me.vertices[me.loops[li].vertex_index].co;uv.data[li].uv=(j%2*.12,(p.z+length/2)/1.5) if len(poly.vertices)==4 else (p.x,p.y)
  poly.use_smooth=len(poly.vertices)==4
 return ob
M=bpy.data.materials['Corroded plate metal'] if 'Corroded plate metal' in bpy.data.materials else next(m for m in bpy.data.materials if 'steel' in m.name.lower() or 'metal' in m.name.lower())
I=bpy.data.materials['Blackened angle iron'];V=bpy.data.materials['Rooted dull foliage']
# Retain actual side party wall behind; scenic layered closed infill window bays and supported utilities.
# New glazed faces remain closed behind solid bearing wall: no invented playable aperture.
for o in list(shell.objects):
 if o.name.startswith(('Side utility plate row','Side panel relief vents')):bpy.data.objects.remove(o,do_unlink=True)
for side in (-1,1):
 ang=side*math.pi/2
 for k in range(6):
  z=k*3.54
  for j,(y,w) in enumerate([(-12.2,3.65),(-7.45,4.00),(-2.05,3.35),(3.45,4.12),(9.20,3.45)]):
   # 5 varied bank positions separated by service support pier strips, no blind small rectangle repetition.
   if side<0 and (j+k)%5==0:continue
   anchor=(side*8.47,y+side*w/2,z+.07)
   v=variants[(k*3+j*2+side)%len(variants)]
   pair('side_%d_%d_%d'%(side,k,j),v,anchor,w,3.39,ang,shell,C7 if (j+k)%3 else C5)
   if (j*2+k)%5==1:shutter('side_%d_%d_%d'%(side,k,j),side*8.67,y+.32,z+.98,w*.57,1.54,ang,shell)
   if k>0 and (j+k*2+side)%5==0:
    # Scenic utility balcony physically cantilever-supported by existing party wall; no new access claims.
    x=side*8.97;block(shell,'Side scenic utility balcony supported deck',(x,y,z+.16),(1.23,w-.25,.19),M)
    for yy in (y-w*.31,y+w*.31):
     beam(shell,'Side deck real compression knee',(side*8.44,yy,z-.55),(side*9.55,yy,z+.10),.10,M)
     beam(shell,'Side deck upper guard post',(side*9.52,yy,z+.24),(side*9.52,yy,z+1.19),.055,I)
    beam(shell,'Scenic side deck top rail',(side*9.52,y-w*.43,z+1.19),(side*9.52,y+w*.43,z+1.19),.065,I)
    for yy in (y-w*.40,y+w*.40):beam(shell,'Side deck end rail',(side*8.48,yy,z+1.19),(side*9.50,yy,z+1.19),.065,I)
    for ii in range(6):
     yy=y-w*.40+ii*w*.16;beam(shell,'Side deck actual baluster',(side*9.52,yy,z+.25),(side*9.52,yy,z+1.19),.039,I)
   if (k+j*3)%4==2:
    x=side*8.84;yy=y-w*.28
    block(shell,'Mounted side utility condenser',(x,yy,z+1.62),(.72,.88,.62),M)
    for jj in range(7):block(shell,'Side condenser grille vane',(side*9.23,yy,z+1.39+jj*.068),(.045,.66,.036),I,.003)
    for yy2 in (yy-.27,yy+.27):beam(shell,'Side condenser load bracket',(side*8.44,yy2,z+.96),(side*9.20,yy2,z+1.36),.085,M)
 for y in (-14.65,-9.66,-4.65,.70,6.20,11.92):
  tube(shell,'Tall attached side rain service riser',(side*8.58,y,.20),(side*8.58,y,21.38),.061,M)
  for k in range(6):block(shell,'Side riser wall fixed clamp',(side*8.45,y,k*3.54+1.15),(.30,.21,.11),M)
 for k in range(1,6):
  block(shell,'Long actual side floor drip ledge',(side*8.51,-1.04,k*3.54+.02),(.30,28.4,.13),C7)
# Replace stage near-neighbor primitive visual window treatment with actual individual window bays,
# while retaining all real stage supports and shell route geometry. No template atlas left visible.
for o in list(context.objects):
 if o.name.startswith(('Neighbor inset dark glass strip','Physical neighbor jamb','Shutter recessed physical fins')):bpy.data.objects.remove(o,do_unlink=True)
for side,x,h,start in [(-1,-5.5,18.8,-35.5),(1,5.9,23.4,-33.5)]:
 ang=-side*math.pi/2
 for j in range(5):
  y=start+j*3.26
  for k in range(1,int(h/3.2)):
   z=k*3.2
   v=variants[(j+k+side)%len(variants)]
   # donor's local x right edge after rotation into alley.
   yy=y+(-side)*1.55;xx=x-side*.28
   pair('neighbor_%d_%d_%d'%(side,j,k),v,(xx,yy,z+.04),3.10,3.11,ang,context,C5 if (j+k)%4 else C7)
  shutter('neighbor_shop_%d_%d'%(side,j),x-side*.37,y,.58,2.76,2.27,ang,context)
# Replace existing oversized stage looms by physically attached thinner bundled curves with different natural sag.
for ob in list(context.objects):
 if ob.name.startswith('Sagging anchored overhead loom'):bpy.data.objects.remove(ob,do_unlink=True)
def droop(n,a,b,sag,r):
 a,b=Vector(a),Vector(b);pts=[a.lerp(b,i/24)-Vector((0,0,sag*4*(i/24)*(1-i/24))) for i in range(25)]
 cv=bpy.data.curves.new(n,'CURVE');cv.dimensions='3D';cv.resolution_u=1;cv.bevel_depth=r;cv.bevel_resolution=0;cv.use_fill_caps=True;sp=cv.splines.new('POLY');sp.points.add(len(pts)-1)
 for i,p in enumerate(pts):sp.points[i].co=(*p,1)
 o=bpy.data.objects.new(n,cv);context.objects.link(o);cv.materials.append(I)
for idx,(y,zz) in enumerate([(-32.2,4.75),(-27.4,6.45),(-22.5,8.5)]):
 for i in range(3 if idx<2 else 4):droop('Thin anchored cable bundle',(-5.10,y-.21+i*.13,zz+i*.045),(5.50,y+.28-i*.038,zz+.24+i*.061),.45+i*.21+idx*.12,.010+i*.002)
 for side,x in [(-1,-5.10),(1,5.50)]:
  for j in range(2):beam(context,'Actual cable anchor support arm',(x+side*.14,y-.18+j*.35,zz),(x,y-.15+j*.33,zz+.08),.058,M)
# Rooftop safety edge actual parapet on bearing rooftop slab, protect prior egress route inside southern margin.
roof=21.24
for side in (-1,1):
 block(shell,'Actual roof side perimeter parapet',(side*8.05,-1.04,roof+.46),(.23,27.8,.92),C7)
 beam(shell,'Roof side coping guard',(side*8.05,-14.90,roof+1.02),(side*8.05,12.82,roof+1.02),.07,M)
block(shell,'Actual rear roof perimeter parapet',(0,12.84,roof+.46),(16.04,.23,.92),C7)
beam(shell,'Rear roof coping guard',(-8.04,12.84,roof+1.02),(8.04,12.84,roof+1.02),.07,M)
for x in [-7.85,-5.8,-3.8,-1.8,.2,2.2,4.2,6.2,7.85]:beam(shell,'Actual south roof guard post',(x,-15.04,roof),(x,-15.04,roof+1.11),.065,M)
for z in [roof+.52,roof+1.10]:beam(shell,'South roof guard continuous rail',(-7.9,-15.04,z),(7.9,-15.04,z),.075,M)

# Real asymmetric roof plant: supported taller underdeck at north-west corner and connected corrugated shade.
for x,y in [(-6.45,3.15),(-6.45,6.05),(-2.95,3.15),(-2.95,6.05)]:
 # avoid baseline reservoir footprint at -4.2,5.5 by use post outside its radius.
 block(shell,'Plant shade bolted post shoe',(x,y,roof+.055),(.28,.28,.11),M)
 beam(shell,'Plant shade physical main post',(x,y,roof+.10),(x,y,roof+2.92),.12,M)
for x in (-6.45,-2.95):beam(shell,'Plant shade roof bearer',(x,3.05,roof+2.92),(x,6.15,roof+3.16),.14,M)
for yy,zz in ((3.05,roof+2.92),(6.15,roof+3.16)):beam(shell,'Shade actual cross bearer',(-6.45,yy,zz),(-2.95,yy,zz),.14,M)
for i in range(7):
 x=-6.45+i*.5
 if i==5:continue
 o=block(shell,'Mismatched salvaged roof shade panel',(x,4.62,roof+3.03),(.53,3.32,.105),M);o.rotation_euler.x=.075
# Actual raised pipe manifold and rusted duct goes around existing plant, physically clipped and footed.
for x in (5.75,6.31):
 tube(shell,'Actual rooftop manifold pipe',(x,1.05,roof+.45),(x,5.10,roof+.45),.17,M)
 for yy in (1.6,3.5,4.75):
  block(shell,'Manifold anchored bearing sleeper',(x,yy,roof+.14),(.50,.23,.28),C7)
  tube(shell,'Manifold visible flange',(x,yy-.055,roof+.45),(x,yy+.055,roof+.45),.22,M)
 tube(shell,'Manifold vertical return',(x,5.10,roof+.45),(x,5.10,roof+1.74),.17,M)
 tube(shell,'Vertical return cap',(x,5.10,roof+1.74),(x,5.10,roof+1.81),.21,M)
for x,y in [(6.4,10.4),(-5.7,11.8)]:
 for j in range(3):block(shell,'Supported stacked damaged rooftop service filter',(x+(j-1)*.44,y,roof+.18),(.39,.66,.36),M)
# Existing ground room layout: move only exact bed cluster away from stove. Original route stops x-4.5 y-4.1, preserve it.
for ob in interior.objects:
 if ob.name.startswith(('Salvaged steel bed base','Bed grounded angle feet','Worn sleeping pad','Individual patched domestic mattress cover','Off-axis worn pillow')) and abs(ob.location.x+6.57)<.75 and abs(ob.location.y+3.0)<1.10 and ob.location.z<1.0:
  ob.location.x+=1.67;ob.location.y+=1.30
# Actual open top raised scavenged wash basin on existing west ground kitchen worktop centered(-7.31,-1.0) top .995;
# open bowl is separate, no simulation or plumbing function. Supported on original counter, door/cache clearance maintained.
x,y,z=-7.31,-1.0,1.0
# tapered basin shell front/back/side and actual bottom cap, real open volume, no solid fake top.
vs=[]
for sx,sy,zz in [(.33,.22,z+.20),(.27,.17,z-.004),(.31,.20,z+.20),(.25,.15,z+.025)]:
 vs.extend([(x-sx,y-sy,zz),(x+sx,y-sy,zz),(x+sx,y+sy,zz),(x-sx,y+sy,zz)])
fs=[]
for i in range(4):
 j=(i+1)%4;fs.extend([(i,j,4+j,4+i),(8+i,12+i,12+j,8+j),(i,8+i,8+j,j),(4+i,4+j,12+j,12+i)])
fs.extend([(4,5,6,7),(15,14,13,12)])
me=bpy.data.meshes.new('Open scavenged sink bowl actual geometry');me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new('Open scavenged sink bowl actual geometry',me);interior.objects.link(o);me.materials.append(M)
uv=me.uv_layers.new(name='MetricUV')
for f in me.polygons:
 dims=[i for i in range(3) if i!=max(range(3),key=lambda k:abs(f.normal[k]))]
 for li in f.loop_indices:
  v=me.vertices[me.loops[li].vertex_index].co;uv.data[li].uv=(v[dims[0]],v[dims[1]])
tube(interior,'Raised basin detached salvage faucet stem',(x-.38,y+.18,z),(x-.38,y+.18,z+.38),.032,M)
tube(interior,'Raised basin old faucet arc',(x-.38,y+.18,z+.38),(x-.10,y+.18,z+.38),.029,M)
tube(interior,'Raised basin outlet',(x-.10,y+.18,z+.38),(x-.10,y+.18,z+.28),.028,M)
# Reuse actual original validated CC0 crate geometry from stage (no extra imports) in off-route interior corner and street edge.
def clone_crate_unit(srcx,srcy,target,col):
 obs=[]
 for ob in context.objects:
  if ob.type!='MESH' or not ob.name.startswith('CC0_plastic_crate_01'):continue
  pts=[ob.matrix_world@v.co for v in ob.data.vertices]
  lo=[min(v[i] for v in pts) for i in range(3)];hi=[max(v[i] for v in pts) for i in range(3)]
  mid=[(lo[i]+hi[i])/2 for i in range(3)]
  if abs(mid[0]-srcx)<.46 and abs(mid[1]-srcy)<.46 and lo[2]<.20:obs.append((ob,lo))
 if not obs:return
 bottom=min(l[2] for _,l in obs)
 for ob,lo in obs:
  oo=ob.copy();oo.data=ob.data.copy();col.objects.link(oo);oo.parent=None;oo.matrix_world=Matrix.Translation(Vector((target[0]-srcx,target[1]-srcy,target[2]-bottom)))@ob.matrix_world;oo.name='CC0_Reused actual crate grounded '+ob.name
# Purposefully replace ONLY the extra R2 interior crate, not existing stage/canonical.
# Measure the exact original reused pose and actual bounding size, then place
# authentic smaller-topology wooden stock within same footprint and height.
orig=[]
for ob in context.objects:
 if ob.type!='MESH' or not ob.name.startswith('CC0_plastic_crate_01'):continue
 pts=[ob.matrix_world@v.co for v in ob.data.vertices]
 lo=Vector(tuple(min(v[i] for v in pts) for i in range(3)));hi=Vector(tuple(max(v[i] for v in pts) for i in range(3)))
 mid=(lo+hi)/2
 if abs(mid.x+3.67)<.46 and abs(mid.y+29.92)<.46 and lo.z<.20:orig.append((ob,pts))
assert len(orig)==1,('reference source crate selector',[(o.name,len(x)) for o,x in orig])
orig[0][0].data.calc_loop_triangles();assert len(orig[0][0].data.loop_triangles)==18320
oldpts=orig[0][1];oldlo=Vector(tuple(min(v[i] for v in oldpts) for i in range(3)));oldhi=Vector(tuple(max(v[i] for v in oldpts) for i in range(3)));dim=oldhi-oldlo
# Same prior translated center, not guessed substitute coordinates.
target=Vector(((oldlo.x+oldhi.x)/2-3.67*-1-6.55,(oldlo.y+oldhi.y)/2-29.92*-1-12.05,0))
# Equivalent explicit old R2 translation: x=target_x-source_x, y=target_y-source_y.
assert abs(target.x+6.55)<.46 and abs(target.y+12.05)<.46
gpath=checked('blender/interiors/raw/wooden_crate_01/wooden_crate_01_1k.gltf')
meta=json.loads(checked('blender/interiors/raw/wooden_crate_01/meta.json').read_text());assert meta['license']=='CC0 1.0'
prev=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(gpath));bpy.context.view_layer.update()
sub=[o for o in bpy.data.objects if o not in prev and o.type=='MESH'];assert len(sub)==3
for ob in sub:ob.data.calc_loop_triangles()
assert sorted(len(o.data.loop_triangles) for o in sub)==[376,692,5508]
world=[o.matrix_world@v.co for o in sub for v in o.data.vertices]
# Choose 0 or 90-degree orientation maximizing uniform scale in the measured
# predecessor box. Preserve exact original source triangle normals and UVs.
def orient(ang):
 rot=Matrix.Rotation(ang,4,'Z');vv=[rot@v for v in world];lo=Vector(tuple(min(v[i] for v in vv) for i in range(3)));hi=Vector(tuple(max(v[i] for v in vv) for i in range(3)));size=hi-lo;factor=.985*min(dim[i]/size[i] for i in range(3))
 return factor,rot,lo,hi
factor,rot,lo,hi=max((orient(0),orient(math.pi/2)),key=lambda x:x[0]);assert factor>0
center=Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z));xf=Matrix.Translation(target)@Matrix.Scale(factor,4)@Matrix.Translation(-center)@rot
subnames=[]
for j,ob in enumerate(sorted(sub,key=lambda o:o.name)):
 oldworld=ob.matrix_world.copy();ob.parent=None
 for col in list(ob.users_collection):col.objects.unlink(ob)
 interior.objects.link(ob);ob.matrix_world=xf@oldworld;ob.name='R4_ActualCC0_stock_crate_'+str(j);subnames.append(ob.name)
bpy.context.view_layer.update()
actualpts=[ob.matrix_world@v.co for ob in sub for v in ob.data.vertices]
alo=[min(v[i] for v in actualpts) for i in range(3)];ahi=[max(v[i] for v in actualpts) for i in range(3)]
assert abs(alo[2])<.005 and all(ahi[i]-alo[i]<=dim[i]+.001 for i in range(3))
# Explicit actual bearing deck footprint rays: source fixture rests on real ground.
from mathutils.bvhtree import BVHTree as _SupportBVH
support=[o for o in interior.objects if o.type=='MESH' and o not in sub];sv=[];sf=[]
for ob in support:
 off=len(sv);sv.extend(ob.matrix_world@v.co for v in ob.data.vertices);sf.extend(tuple(off+i for i in f.vertices) for f in ob.data.polygons)
st=_SupportBVH.FromPolygons(sv,sf);probes=[]
for fx,fy in [(0.5,0.5),(.2,.2),(.2,.8),(.8,.2),(.8,.8)]:
 xx=alo[0]+fx*(ahi[0]-alo[0]);yy=alo[1]+fy*(ahi[1]-alo[1]);a=st.ray_cast(Vector((xx,yy,.10)),Vector((0,0,-1)),.20)[0];assert a is not None and abs(a.z)<.04,('substitute actual ground support',xx,yy,a)
 probes.append([xx,yy,a.z])
substitution={'old_source':orig[0][0].name,'old_source_triangles':18320,'old_measured_dimensions':list(dim),'old_translated_target':list(target),'new_source_gltf':str(gpath.relative_to(ROOT).as_posix()),'new_source_counts':[376,692,5508],'actual_new_total':6576,'uniform_fit_factor':factor,'objects':subnames,'bounds':[alo,ahi],'bearing_samples':probes}
print('R4 ACTUAL GROUNDED SUBSTITUTE',substitution,flush=True)
clone_crate_unit(-3.67,-29.92,(3.68,-32.2,.08),context)
clone_crate_unit(-3.67,-29.92,(-3.80,-20.4,.075),context)
# Actual grounded near-field stock and broken sheet grouped on sidewalk shoulders, center lane open.
for side in (-1,1):
 for j in range(3):
  x=side*(4.45+.12*(j%2));y=-25.1-j*.47
  o=block(context,'Grounded dented loose salvage plate',(x,y,.095),(.54,.69,.06),M);o.rotation_euler.z=.18*(j-1)
# Actual wet edge: additional narrow puddle sheets where blocked gutters accumulate; avoid broad matte flat pools.
pool=bpy.data.materials.get('Shallow standing runoff')
if pool:
 for side in (-1,1):
  for i in range(5):
   x=side*(3.95-.06*(i%2));y=-34.2+2.55*i;rr=random.Random(991+i+side)
   vv=[(x,y,-.016)]+[(x+(.18+.08*(i%2))*math.cos(j*math.tau/18)*rr.uniform(.8,1.1),y+.78*math.sin(j*math.tau/18)*rr.uniform(.8,1.15),-.016) for j in range(18)]
   me=bpy.data.meshes.new('Small actual gutter runoff film');me.from_pydata(vv,[],[(0,j+1,(j+1)%18+1) for j in range(18)]);me.update()
   ob=bpy.data.objects.new('Small actual gutter runoff film',me);context.objects.link(ob);me.materials.append(pool)
# Real physical support of each shell authored bay: short stain-resistant galvanized steel attachment shoe
# into the retained bearing masonry-free substrate at near-edge low solid wall regions. No new door claims.
for tag,anchor,w,h,ang,wallname,winname in pair_specs:
 R=Matrix.Rotation(ang,3,'Z');A=Vector(anchor);out=R@Vector((0,-1,0))
 for j,lx in enumerate((-w+.13,-.13)):
  # Side substrate sits x=+/-8.445; front original jamb exterior y=bay.y-.245.
  pos=A+R@Vector((lx,0,.22));a=pos-out*.095;b=pos+out*.012
  n='BayAttachment_'+tag+'_'+str(j);beam(shell,n,a,b,.12,M)
  anchor_checks.append({'kind':'bay','attachment':n,'surface':wallname,'window':winname,'point':list(pos),'out':list(out),'substrate_depth':.12})
for tag,anchor,w,h,ang,name in shutter_specs:
 R=Matrix.Rotation(ang,3,'Z');A=Vector(anchor);out=R@Vector((0,-1,0))
 for j,lx in enumerate((-w*.34,w*.34)):
  # Original front shutter starts z+.82; bottom standoffs sit at z+.88 (original sill extends z+.92).
  pos=A+R@Vector((lx,0,.06));a=pos-out*.32;b=pos+out*.018
  n='ShutterAttachment_'+tag+'_'+str(j);beam(shell,n,a,b,.085,M)
  anchor_checks.append({'kind':'shutter','attachment':n,'surface':name,'point':list(pos),'out':list(out),'substrate_depth':.37})
# Remove imported source atlas objects only; cloned data remains. No filesystem alterations.
for o in fa+sh:bpy.data.objects.remove(o,do_unlink=True)
# Render-only lighting: physical overcast and actual baseline practical markers. No newly invisible local fill.
s.world=bpy.data.worlds.new('Damped overcast cyan-grey sky');s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.27,.34,.36,1);bg.inputs[1].default_value=.46
def area(n,l,t,e,w,c):
 d=bpy.data.lights.new(n,'AREA');d.energy=e;d.size=w;d.color=c;o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=l;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
area('Outdoor overcast daylight',(-11,-28,33),(0,-13,10),14000,14,(.81,.92,1))
for a in manifest['lights']:
 x,y,z=a['position_m'];area(a['name'],(x,y,z-.06),a['aim_m'],230,.42,(1,.88,.60))
# Real preview isolated wide on simple datum; this review-only pad is never export content.
mesh=bpy.data.meshes.new('REVIEW display pad');mesh.from_pydata([(-36,-43,-.245),(36,-43,-.245),(36,30,-.245),(-36,30,-.245)],[],[(0,1,2,3)]);mesh.update()
pad=bpy.data.objects.new('REVIEW isolation pad',mesh);s.collection.objects.link(pad);mesh.materials.append(C7)
uv=mesh.uv_layers.new(name='MetricUV')
for p in mesh.polygons:
 for k in p.loop_indices:
  v=mesh.vertices[mesh.loops[k].vertex_index].co;uv.data[k].uv=(v.x/2.2,v.y/2.2)
# Actual limited stage distant haze away from protected dwelling routes.
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,22,14));fog=bpy.context.object;fog.name='REVIEW terminal depth haze';fog.scale=(42,16,31)
fm=bpy.data.materials.new('Far exterior neutral haze');fm.use_nodes=True;nt=fm.node_tree;nt.nodes.clear();out=nt.nodes.new('ShaderNodeOutputMaterial');v=nt.nodes.new('ShaderNodeVolumePrincipled');v.inputs['Density'].default_value=.005;v.inputs['Color'].default_value=(.50,.58,.58,1);nt.links.new(v.outputs['Volume'],out.inputs['Volume']);fog.data.materials.append(fm)
# Camera eye height, actual authored close frame, and known unobstructed baseline whole-building angles.
camd=bpy.data.cameras.new('Polish review');cam=bpy.data.objects.new('Polish review',camd);s.collection.objects.link(cam);s.camera=cam;camd.clip_end=180
s.render.engine='BLENDER_EEVEE';s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.view_settings.exposure=.30
if hasattr(s,'eevee') and hasattr(s.eevee,'use_raytracing'):s.eevee.use_raytracing=True


# R3 actual complete native pass before any texture or FBX output.
import numpy as np,os,shutil,bmesh,importlib.util,struct,zlib,re
# Only use immutable helper for material-contract inspection, never partition this successor.
hp=D.parent/'candidate_authored_canyon_r3_partition_plan'/'partition_and_channel_preflight.py'
assert hashlib.sha256(hp.read_bytes()).hexdigest()=='8ce5653b16f96ad595b8779bf1041487b65fee92187970ab95cbaaf1179f3f03'
sys.dont_write_bytecode=True;sp=importlib.util.spec_from_file_location('partition_helper',hp);ph=importlib.util.module_from_spec(sp);sp.loader.exec_module(ph)
assert shutil.disk_usage('C:/').free>10*2**30
stats={};tri={};part_receipts=[]
for role,col in [('shell',shell),('interior',interior)]:
 dg=bpy.context.evaluated_depsgraph_get();st={'geo_removed':0,'uv_repaired':0};ns=[]
 for ob in list(col.objects):
  if ob.type!='MESH':continue
  me=bpy.data.meshes.new_from_object(ob.evaluated_get(dg),depsgraph=dg,preserve_all_data_layers=True);me.calc_loop_triangles()
  assert len(me.loop_triangles)<17000,(role,ob.name,len(me.loop_triangles))
  if ob.name in subnames:
   # Source already clean; do not weld or recalculate verified custom normals.
   uv=me.uv_layers.active;assert uv
   for tr in me.loop_triangles:
    xyz=[me.vertices[i].co for i in tr.vertices];a,b,c=[uv.data[i].uv for i in tr.loops]
    assert (xyz[1]-xyz[0]).cross(xyz[2]-xyz[0]).length>1e-12 and abs((b-a).cross(c-a))>1e-12,(ob.name,tr.index)
   ob.data=me;ob.modifiers.clear();ns.append(len(me.loop_triangles));continue
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-5);bmesh.ops.triangulate(bm,faces=list(bm.faces))
  dead=[f for f in bm.faces if f.calc_area()<1e-10]
  if dead:st['geo_removed']+=len(dead);bmesh.ops.delete(bm,geom=dead,context='FACES_ONLY')
  bm.normal_update();uv=bm.loops.layers.uv.verify()
  for f in bm.faces:
   a,b,c=[l[uv].uv.copy() for l in f.loops]
   if abs((b-a).cross(c-a))<=1e-11:
    k=max(range(3),key=lambda i:abs(f.normal[i]));u,v=[i for i in range(3) if i!=k]
    for l in f.loops:l[uv].uv=(l.vert.co[u],l.vert.co[v])
    st['uv_repaired']+=1
  bm.to_mesh(me);bm.free();me.update();ob.data=me;ob.modifiers.clear();me.calc_loop_triangles();ns.append(len(me.loop_triangles))
 assert ns and max(ns)<17000,(role,max(ns));stats[role]=st;tri[role]={'objects':len(ns),'total':sum(ns),'max':max(ns)}
assert sum(x['total'] for x in tri.values())<=500000 and all(x['max']<17000 for x in tri.values()),tri
assert sum(len(bpy.data.objects[n].data.loop_triangles) for n in subnames)==6576
print('R4 NATIVE SUBSTITUTION budget',tri,flush=True)
# Record actual per-triangle world geometry, UV and source corner normal parity for later fresh reimport.
def part_signature(ob):
 me=ob.data;me.calc_loop_triangles();m=ob.matrix_world.to_3x3().inverted().transposed();uv=me.uv_layers.active;out=[]
 for t in me.loop_triangles:
  c=[]
  for vi,li in zip(t.vertices,t.loops):
   p=ob.matrix_world@me.vertices[vi].co;u=uv.data[li].uv;n=(m@me.corner_normals[li].vector).normalized();c.append([*p,*u,*n])
  out.append({'mat':me.materials[t.material_index].name,'corners':c})
 return out
part_geometry={n:part_signature(bpy.data.objects[n]) for n in subnames}
# Exact provider source color math, independent raw PNG encoder avoids Blender EXR transforms.
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def raw(f):
 im=bpy.data.images.load(str(f),check_existing=False);im.colorspace_settings.name='Non-Color';a=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(a);a=a.reshape(im.size[1],im.size[0],4);bpy.data.images.remove(im);return a

def png16(path,rgb_bottom,cs):
 assert cs in ('Non-Color','sRGB') and np.isfinite(rgb_bottom).all() and rgb_bottom.min()>=0 and rgb_bottom.max()<=1
 # Blender Image.pixels is bottom-first; PNG physical rows MUST be top-first.
 q=np.rint(np.clip(rgb_bottom[::-1].astype(np.float64),0,1)*65535).astype('>u2');h,w,c=q.shape;assert c==3
 def chunk(k,p):return struct.pack('>I',len(p))+k+p+struct.pack('>I',zlib.crc32(k+p)&0xffffffff)
 profile=chunk(b'sRGB',b'\0') if cs=='sRGB' else b''
 data=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,16,2,0,0,0))+profile+chunk(b'IDAT',zlib.compress(b''.join(b'\0'+row.tobytes() for row in q),6))+chunk(b'IEND',b'')
 assert not path.exists() and shutil.disk_usage('C:/').free>10*2**30+len(data)
 with path.open('xb') as f:f.write(data)
def decode_png16(path,cs):
 # Physical decoded rows remain top-first for explicit source-coordinate verification.
 a=path.read_bytes();assert a[:8]==b'\x89PNG\r\n\x1a\n';i=8;blob=b'';chunks=[];dims=None
 while i<len(a):
  n=int.from_bytes(a[i:i+4],'big');k=a[i+4:i+8];v=a[i+8:i+8+n];assert zlib.crc32(k+v)&0xffffffff==int.from_bytes(a[i+8+n:i+12+n],'big');chunks.append(k)
  if k==b'IHDR':
   dims=struct.unpack('>IIBBBBB',v);assert dims[2:]==(16,2,0,0,0);w,h=dims[:2]
  elif k==b'sRGB':assert v==b'\0'
  elif k==b'IDAT':blob+=v
  elif k==b'IEND':assert not v
  i+=n+12
 assert i==len(a) and dims and chunks==([b'IHDR',b'sRGB',b'IDAT',b'IEND'] if cs=='sRGB' else [b'IHDR',b'IDAT',b'IEND'])
 raw=zlib.decompress(blob);stride=6*w+1;assert len(raw)==stride*h and all(raw[j*stride]==0 for j in range(h))
 return np.frombuffer(b''.join(raw[j*stride+1:(j+1)*stride] for j in range(h)),dtype='>u2').reshape(h,w,3).astype(np.float64)/65535

derivatives=[];created={};records={};material_roles={}
for role,col in [('shell',shell),('interior',interior),('stage',context)]:
 for ob in col.objects:
  if ob.type=='MESH':
   for material in ob.data.materials:
    if material:material_roles.setdefault(material,set()).add(role)
official={}
for rel in PINS:
 if not rel.endswith('.gltf'):continue
 f=checked(rel);g=json.loads(f.read_text())
 for md in g['materials']:official[md['name']]=(f,g,md)
def official_map(f,g,rr):
 rel=(f.parent/g['images'][g['textures'][rr['index']]['source']]['uri']).relative_to(ROOT).as_posix()
 return checked(rel)
def derive(f,kind,grade=None,factor=1.):
 key=(sha(f),kind,grade,factor)
 if key in created:return created[key]
 arr=raw(f);rgb=arr[:,:,:3]
 if kind=='albedo':
  lin=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4);sat,val=grade;lin=val*(sat*lin+(1-sat)*lin.max(axis=-1,keepdims=True));data=np.where(lin<=.0031308,lin*12.92,1.055*lin**(1/2.4)-.055);cs='sRGB'
 elif kind in ('roughness','metalness'):
  data=np.repeat(arr[:,:,(1 if kind=='roughness' else 2),None]*factor,3,axis=2);cs='Non-Color'
 else:raise AssertionError(kind)

 name=hashlib.sha256(repr(key).encode()).hexdigest()[:12]+'_'+f.stem+'_'+kind+'_r5_oriented.png';dst=D/name
 png16(dst,data,cs);decoded_top=decode_png16(dst,cs)
 expected_top=data[::-1].astype(np.float64);exact_codes=np.rint(expected_top*65535)/65535
 assert np.array_equal(decoded_top,exact_codes),(name,'physical top-first codepoint mismatch')
 err=float(np.max(abs(decoded_top-expected_top)));assert err<.000016,(name,err)
 if kind=='albedo':
  act=np.where(decoded_top<=.04045,decoded_top/12.92,((decoded_top+.055)/1.055)**2.4);linerr=float(np.max(abs(act-lin[::-1])));assert linerr<.00004,(name,linerr)
 else:act=decoded_top;linerr=err
 # Actual Blender readback in final declared color space, bottom-first.
 im=bpy.data.images.load(str(dst),check_existing=False);im.colorspace_settings.name=cs;loading=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(loading);loading=loading.reshape(im.size[1],im.size[0],4)
 assert loading.shape==(*act.shape[:2],4) and np.max(abs(loading[:,:,3]-1))<=1e-7
 berr=float(np.max(abs(loading[:,:,:3]-act[::-1])));assert berr<.00004,(name,berr)
 r={'file':name,'source':f.relative_to(ROOT).as_posix(),'source_sha256':sha(f),'derivation':kind,'grade':grade,'factor':factor,'sha256':sha(dst),'bytes':dst.stat().st_size,'encoded_max_error':err,'scene_linear_max_error':linerr,'blender_raw_max_error':berr,'colorspace':cs,'physical_orientation':'PNG top-first, exact source coordinates verified','blender_pixel_orientation':'bottom-first','png_srgb_metadata':cs=='sRGB','implicit_alpha':1}
 derivatives.append(r);created[key]=im;return im

def bind(ma,pr,key,im,strength=1.):
 nt=ma.node_tree;tx=nt.nodes.new('ShaderNodeTexImage');tx.image=im
 if key=='Normal':
  nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=strength;nt.links.new(tx.outputs['Color'],nm.inputs['Color']);nt.links.new(nm.outputs['Normal'],pr.inputs[key])
 else:nt.links.new(tx.outputs['Color'],pr.inputs[key])
def load_map(path,cs):
 im=bpy.data.images.load(str(path),check_existing=True);im.colorspace_settings.name=cs;return im
for ma,roles in material_roles.items():
 if not ma.use_nodes:continue
 nt=ma.node_tree;p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');name=re.sub(r'\.\d{3}$','',ma.name)
 if name not in official:continue
 f,g,md=official[name];spec=md['pbrMetallicRoughness'];base=official_map(f,g,spec['baseColorTexture']);arm=official_map(f,g,spec['metallicRoughnessTexture']);nor=official_map(f,g,md['normalTexture'])
 assert spec.get('baseColorFactor',[1,1,1,1])==[1,1,1,1] and md.get('occlusionTexture') is None
 aa=raw(base);assert float(aa[:,:,3].min())==float(aa[:,:,3].max())==1.0
 grade=(.15,.80) if name.endswith('trim_01') else (.35,.52) if name=='rollershutter_window_01' else None
 color=derive(base,'albedo',grade) if grade else load_map(base,'sRGB')
 rf=spec.get('roughnessFactor',1);mf=spec.get('metallicFactor',1)
 rough=derive(arm,'roughness',factor=rf) if '_arm_' in arm.name else load_map(arm,'Non-Color')
 metal=derive(arm,'metalness',factor=mf) if mf and '_arm_' in arm.name else None
 nt.nodes.clear();p=nt.nodes.new('ShaderNodeBsdfPrincipled');out=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(p.outputs['BSDF'],out.inputs['Surface'])
 p.inputs['Alpha'].default_value=1;p.inputs['Metallic'].default_value=0;p.inputs['Emission Strength'].default_value=0
 bind(ma,p,'Base Color',color);bind(ma,p,'Roughness',rough);bind(ma,p,'Normal',load_map(nor,'Non-Color'),md['normalTexture'].get('scale',1))
 if metal:bind(ma,p,'Metallic',metal)
 if hasattr(ma,'surface_render_method'):ma.surface_render_method='DITHERED'
 records[ma.name]={'source_gltf':f.relative_to(ROOT).as_posix(),'gltf_sha':sha(f),'alpha_mode':md.get('alphaMode','OPAQUE'),'actual_RGB_alpha':[1,1],'metallic_factor':mf,'normal_source':nor.relative_to(ROOT).as_posix(),'normal_sha':sha(nor)}
# Strict actual channel contracts over selected shell/interior material, not names.
contracts=ph.contract_all_roles(shell,interior)
# Package only active image maps and not raw source-only ORM. Keep actual review context maps.
bound={}
for ma,roles in material_roles.items():
 if not ma.node_tree:continue
 for nd in list(ma.node_tree.nodes):
  if nd.type=='TEX_IMAGE' and nd.image:
   if not any(sk.is_linked for sk in nd.outputs):
    ma.node_tree.nodes.remove(nd);continue
   bound.setdefault(nd.image,set()).update(roles)
deriv={x['file']:x for x in derivatives};digestplan={};rows=[];relocation={}
for im in sorted(bound,key=lambda i:i.name):
 source=Path(bpy.path.abspath(im.filepath)).resolve()
 if source.parent==D and source.name in deriv:
  z=deriv[source.name];dig=sha(source);assert dig==z['sha256'];fn=source.name;origin=z['source'];method=z['derivation'];srcsha=z['source_sha256']
 else:
  origin=source.relative_to(ROOT).as_posix();dig=PINS[origin];assert sha(source)==dig;fn=source.name;method='exact byte copy';srcsha=dig
  if fn in [t[1] for t in digestplan.values()]:fn=dig[:10]+'_'+fn
 if dig not in digestplan:digestplan[dig]=(source,fn)
 source0,fn=digestplan[dig];relocation[str(im.filepath)]=fn
 rows.append({'image':im.name,'file':fn,'source':origin,'source_sha256':srcsha,'sha256':dig,'derivation':method,'bytes':source.stat().st_size,'bound_roles':sorted(bound[im])})
 im.filepath=str(D/fn)
required=sum(src.stat().st_size for src,fn in digestplan.values() if src.parent!=D)
assert shutil.disk_usage('C:/').free>8*2**30+required+500*2**20
for digest,(src,fn) in digestplan.items():
 dst=D/fn
 if src==dst:assert sha(dst)==digest;continue
 assert not dst.exists()
 with src.open('rb') as f,dst.open('xb') as g:shutil.copyfileobj(f,g)
 assert not src.samefile(dst) and sha(dst)==digest and dst.stat().st_nlink==1
for contract in contracts.values():
 for key,row in contract.items():
  if 'path' in row:row['file']=relocation[row.pop('path')]
(D/'BOUND_TEXTURES.json').write_text(json.dumps({'policy':'actual bound pinned maps; independent exact copies and verified raw RGB16 PNG scene-linear source derivatives','map_references':rows,'derived_maps':derivatives,'unique_copied_files':len(digestplan),'unique_bytes':sum((D/fn).stat().st_size for _,fn in digestplan.values())},indent=2))
(D/'SUBSTITUTED_TRIANGLES.json').write_text(json.dumps(part_geometry,separators=(',',':')))
for role,col in [('shell',shell),('interior',interior)]:
 f=D/('apartment_polish_'+role+'.fbx');assert not f.exists();bpy.ops.object.select_all(action='DESELECT')
 for ob in col.objects:
  if ob.type=='MESH':ob.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(f),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',path_mode='RELATIVE',bake_anim=False)
manifest.update({'id':'bld_apartment_tower_polish','status':'Exact R5 authentic stock substitution / top-first PNG orientation correction; independent technical QA required','original_baseline_sha256':PINS[BASE+'apartment_tower_master.blend'],'authored_blind_side_bays':True,'mount_anchors':anchor_checks,'new_guard_design':'side/rear parapets and south rail; enclosed original stairhead preserved','normalization':stats,'triangle_summary':tri,'bound_texture_receipt':'BOUND_TEXTURES.json','crate_substitution':substitution,'substituted_geometry_sha256':sha(D/'SUBSTITUTED_TRIANGLES.json'),'channel_contracts':contracts,'source_semantics':records})
(D/'manifest.json').write_text(json.dumps(manifest,indent=2))
for im in bound:im.filepath='//'+Path(im.filepath).name
assert sha(native)==PINS[BASE+'apartment_tower_master.blend']
bpy.ops.wm.save_as_mainfile(filepath=str(D/'apartment_polish_master.blend'),relative_remap=False)
print('Exact Apartment Polish R5 exported',tri,flush=True)
