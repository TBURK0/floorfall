"""Fresh exact shell/interior FBX independent geometry, route and contact verification."""
import bpy,math,json,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from functools import lru_cache
D=Path(__file__).resolve().parent;M=json.loads((D/'manifest_native_pathfix.json').read_text())
@lru_cache(None)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(D/'ironleaf_polish_master_native_pathfix.blend')==M['native_sha256']
NP=json.loads((D/'QA_NATIVE_PATHFIX_REOPEN.json').read_text());assert NP['state']=='PASS' and NP['native_sha256']==M['native_sha256'] and NP['manifest_sha256']==sha(D/'manifest_native_pathfix.json') and NP['geometry_and_material_links_unchanged'] and NP['actual_new_local_image_reload_pass']

import struct
import numpy as np
OLD=D.parent/'candidate_ironleaf_dockworks_r2_lod_exact_toolfix'
PINS={'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/manifest.json': '5f5413f899f16f3cd68d059e8ce923518a8849bd5213fd4c6cda08c316c346e9', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/QA_INDEPENDENT.json': 'c54011596f38ef534fb31243bb3aee074d240d6cdb77b803879315ed9f7c8085', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/LOD_EXACT_PREFLIGHT.json': 'b1447dd515e9cbfaa25249c4565e9cf2a411970e90526a211f8b15b721f534dc', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/SOURCE.md': '8ba2d5374e8815e6f7fbd5adf7b13f67537be50c1d9f2d2df1b972baf11a7c2d', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/ironleaf_polish_master.blend': 'c2fb8220ec98b07cf8f6b1ba98797db885bdde26baea0bcc398ad6d9b2c9456a', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/ironleaf_polish_shell.fbx': '89f0b5012956baa7ea1ff5ec93cb2dda61332087da292bd2a7cd1ff961aeb8af', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/ironleaf_polish_interior.fbx': '4a87a36d699b33360c172bba00e8dd55ebcaf545d11b0446632d227a5d5e87ab', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/070090aafb_rusted_corrugated_metal_metalness.png': '070090aafbc05c7ac0413eada73176277cd0455625ac397f42315275a099bee4', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/090add65eb_metal_roughness.png': '090add65eb807407f5d9c3207d9bfac84ff7c5a862d55438b8972260289f19b7', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/16653f4aba_wooden_crate_01_diff_1k.jpg': '16653f4abaf4c1d9bca94bde3bd8c54d0ea9a5298d1648abcf57de1f7ecc34cc', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/1a2922fa64_wooden_hammer_01_albedo.jpg': '1a2922fa64ff014dbfb91264c806aa4744bec9f04dfb429694164986565c366d', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/1a9b7351ac_wood_normal_gl.png': '1a9b7351ac74f53b6520290311932a0f0a8f2c22cc2ab04cc1de7263eae46276', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/1aa1de7a60_flathead_screwdriver_normal_gl.exr': '1aa1de7a6006734711d29b2f8b3e2751be905e93c88a5ec4d287cfdaf91cf930', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/1f02e3e77e_metal_office_desk_diff_1k.jpg': '1f02e3e77e8f82a3600664c991bd45c1c187452d61e9ede4336c6f90f7fa3139', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/27301c3ac6_painted_wooden_chair_01_nor_gl_1k.jpg': '27301c3ac6a7daf9e0ba418ec85feaa44cc898e61d048211bca57133f22e1807', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/298f9dab38_concrete_wall_005_nor_gl_2k.jpg': '298f9dab38c06bc7d2124db5996b43798baf19cf82055a10e49ad7b6b4363bb7', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/2a67ed7dd4_steel_frame_shelves_01_nor_gl_1k.jpg': '2a67ed7dd4f53c3e225396e6381992b768fe58b5261be703d540678e366e46ed', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/2b307c8c53_mossy_concrete_normal_gl.png': '2b307c8c53ba6cdc9140c1a9861fbf567919a13b39d1c8321babd07bbce6c377', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/2cec2338b3_barrel_03_arm_1k_metalness.exr': 'e0c096852be6fc759584d7f3ff6de0caa722030036a9c6c45708d506bb80cdfe', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/2cec2338b3_barrel_03_arm_1k_roughness.exr': 'c40cc54988aaa9e022f5193b393be00bcc4b1ec08fa5fa0088dadcf60fc2a298', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/2d81718846_rusted_corrugated_metal_roughness.png': '2d81718846e83308640fd8ed2e342cf9d21963dca5c6052cc657e05b7267754d', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/30ceadb1fa_hand_truck_arm_1k_metalness.exr': 'c7d1484711682ec7dab68286f53761c0867e65feab45c1d02389f0be9b53c05d', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/30ceadb1fa_hand_truck_arm_1k_roughness.exr': '105d4b210999e81c78d03b9b464e1d5b1214f155be6ac4c51947d5c0957be5e4', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/32b17b6d87_ribbed_normal_gl.png': '32b17b6d87129501fc6b832eac6de1cbe4a1629117d3a9524c19992696e5da79', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/3341291972_water_stained_plaster_roughness.png': '3341291972d29273fff0f73d5e72767030508da0cc016b7c7b16e348fb2915bf', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/33ddb9711b_trashbag_nor_gl_1k.jpg': '33ddb9711bb3ab2ff1ed19fa361a4251909643fada7e5579a28f6346a58b4daf', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/4293cff996_wood_roughness.png': '4293cff9965ca60321955a62216ef9f4886cae02dcf390d5652a515ce74a94b7', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/488b1a114a_bench_vice_01_roughness.exr': '488b1a114ac40203331c91a435390da4e14d1646a8b4428af3bb50433b73559b', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/489a07c500_vines_moss_atlas_normal_gl.png': '489a07c500974dcbc18ac36f7ecc1688cba13710045a40e01f1291f7c55a90e8', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/492b4cb03b_plastic_crate_02_nor_gl_1k.jpg': '492b4cb03b043fb30a21b5de1cdf91dfbcd9bb7d080957af69a333d622050f30', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/5329e73ac8_concrete_wall_005_diff_2k.jpg': '5329e73ac835b448ddea3682c78122354ff9050d5726cc36fd312d282e3fe0d5', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/538c30c27d_metal_normal_gl.png': '538c30c27d4c11070b6efc54a36091ae4b9b4dca46a4c4184dd9173c372b6f2c', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/543227c390_bench_vice_01_albedo.jpg': '543227c390f657d5bf9f014a7e9b74f3bbc46b41ce6b4370f445513af419d483', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/54e70ff205_ribbed_roughness.png': '54e70ff20578b180845c4357979612ce37375c09c7b7a76f6b5736651e02c2a2', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/59342f730c_wooden_crate_02_nor_gl_1k.jpg': '59342f730c9f336950f796ef5e4c3b8c794ce5adbd54d98a2ecb679a7e4ae5e8', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/5ac45b016b_concrete_wall_007_nor_gl_2k.jpg': '5ac45b016bcb9bac58c82b5c81bd4b2d49e14cb704795e6cc6b0e82a2db42969', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/6286bc1659_worn_albedo.png': '6286bc1659da60098008b2f0f5a2421f52b75f38323e3c74697e70d4938a4090', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/62feb27dfa_barrel_03_diff_1k.jpg': '62feb27dfa9a0daf3f323fdc1ddc2d8e4a5996cf2c72fe50197b55c2b9cba7f3', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/6399f39d49_concrete_wall_007_diff_2k.jpg': '6399f39d4937d07b41a10f592eef5b4c955810545b889c0ba808fae77e394de4', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/644cb13b9a_root_roughness.png': '644cb13b9a26054177dab378c8aead9a40be7b86eaf0538466124b00d1729999', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/64c646e7b2_bench_vice_01_normal_gl.exr': '64c646e7b2ee3b6a94e01750f627669eecfbff4a9845fa0e2834fe1477f33aaf', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/6596dc7f19_rollershutter_window_01_arm_2k_metalness.exr': 'f2bf80f1c8104995abbf41fb2ce2c0210ff8c73f39fcae5a7dc050cdae308d67', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/6596dc7f19_rollershutter_window_01_arm_2k_roughness.exr': 'bc3f7bab8bef2145871a65335129884034e305b1461bc9f425cd5dff3cbf6282', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/676e01cbee_trashbag_diff_1k.jpg': '676e01cbeef39b51c9ecd67315c952a605c8db9c11544fbe11e14dcbd00be27f', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/6c96bbfcfd_flathead_screwdriver_albedo.jpg': '6c96bbfcfd30830ba1027e588dfea08a200d809d68f3cfa8c3011fb434d05e0f', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/6ecf0d0d6a_water_stained_plaster_normal_gl.png': '6ecf0d0d6afb1ecd0caeeb51625e9b4827a5d216afab07967b1b6c7b4c7ed4e5', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/6f0c447782_plastic_crate_01_nor_gl_1k.jpg': '6f0c44778216d50672d6a23660b22dec8b96bb6e71518d699c24630c34cf9217', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/703e2dc97c_worn_roughness.png': '703e2dc97c7f99f7799a765fea4f980729c5513960e16b94fd21808d755bd9b0', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/752916dd9b_metal_office_desk_arm_1k_metalness.exr': '68f8fbe50dc7d7e4e1d218d8ea87f240bf5fbc0ee11afa882e9180d441a6c827', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/752916dd9b_metal_office_desk_arm_1k_roughness.exr': '6d0e7578c57fbc733027a95e456159c8d52480e7a00a49d8f330bd4f48c802a0', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/762465add5_mossy_concrete_roughness.png': '762465add5d427903cf01dc46166af281ab6a084c12218614df4c83ec856d781', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/768fbc2771_mossy_concrete_albedo.png': '768fbc2771b815615f13c3df378ae8caf6e6ccdef09fdd9f246ecba18d1d65c4', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/778fc203e6_asphalt02_raw_roughness.png': '778fc203e68ddeee5fd42214f199a3d43498f46cda75a60dc9286074d81c9fff', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/78a0c93b1d_utility_box_02_diff_1k.jpg': '78a0c93b1d8d394beee5989c0d3470a9c8c4e902f708acf3c11cd4edafbe08b1', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/7b3a94f18f_old_military_crate_arm_1k_metalness.exr': '5498cbe7091915cbe44eacf4a0f0c485d9705f6ee444f5cf967ad5f05e89f738', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/7b3a94f18f_old_military_crate_arm_1k_roughness.exr': '54d7c485565414d9f04b892df8df3a45288192c0d163e02fcf7fff23d1d2c0e2', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/7e779d7f73_industrial_storage_cart_diff_1k_muted_albedo.exr': 'ede75a512fb621ee8bdfa8b86d786aba03cf3de7f5212334e2b3dd7ed5d2cc91', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/84f95ceb49_worn_normal_gl.png': '84f95ceb49ffc4cf737632255a96c4c0238f08327c5d27b46ccc970cd513e73f', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/858629eeaa_steel_frame_shelves_01_arm_1k_metalness.exr': 'e20a2380cccae1bcf5087c5cf8edcabdfc77749c3ed3b5c6056b438b79dc7bc1', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/858629eeaa_steel_frame_shelves_01_arm_1k_roughness.exr': '3fb84fc14bfe4ca56da7625070ba2e1b02d9b6817f7e3522e4e8a6b393a013a2', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/85e205b334_steel_frame_shelves_01_diff_1k.jpg': '85e205b334e15e05bec9b02be1258da6ab949ae908aa57e0bee6b94ba45b4415', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/8674bbaa55_hand_truck_nor_gl_1k.jpg': '8674bbaa5562c24efceef0ab77f374ffe32fa583ef5dc2a44846305aa0fd8f79', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/88874fdf2c_corroded_steel_plate_metalness.png': '88874fdf2c8fdedcd7d8914ca886f05ebe86e9e2b96d8c8176eba8adba60a37b', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/8893517162_old_military_crate_nor_gl_1k.jpg': '88935171626be79c4a44d0c52a33bc8d88b7b232ae48157d639a9ada0ab6e92b', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/8df3cfe296_rusted_corrugated_metal_albedo.png': '8df3cfe296caf887a0c526aeff428260f0804a63bdab35dc91bf5e3ece9101b4', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/93e183ee5b_steel_roughness.png': '93e183ee5b666e1e8e87634fd415ac28b0702120f5882c2bb2fd6e1668f4f486', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/94b51898aa_futuristic_composite_normal_gl.png': '94b51898aabcd0ad44ed2bda4e6155797a7c670b80efa4488d0abfe74efec101', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/956ee8d020_industrial_storage_cart_arm_1k_metalness.exr': '6ca260e1ad76db764e2e9dad3f773baec6c36ccf1b83c770a6a0a361ac3c1bb0', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/956ee8d020_industrial_storage_cart_arm_1k_roughness.exr': '9ef83c54de605ea242172f49e82fa70df120aa5dddbdca8901feb1583bea29bd', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/95e69ba47b_trashbag_arm_1k.jpg': '95e69ba47bc7b84f342cdbe4385cfab670295827740fb09407b967ea2114c0aa', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/95e69ba47b_trashbag_arm_1k_roughness.exr': '89360e9d22fc710f4a8b55a5534de9e4f6b4749e00eee0b4bd9b8d43403848a7', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/978c243fb8_worn_painted_metalness.png': '978c243fb80312efa49128581d6b9c1d58e565acc0c68f1cb4d7d2b379602a6a', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/9a4af28d6f_plastic_crate_01_arm_1k_metalness.exr': 'd301cf62eb5ee2259fb167def647b4c92bcd65edf02e06d1ce937486864a692c', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/9a4af28d6f_plastic_crate_01_arm_1k_roughness.exr': '7a11524f3f5c723cc7beee49515194d4e1544ef097da1608e880b44daa3802f3', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/9c8fe4b643_asphalt02_calibrated_albedo.png': '9c8fe4b643f81dbbda8fb584a9eb8c76ce721dd812b0cfb1beb588b5fdd78b1a', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/9d2de0ea0d_painted_wooden_chair_01_arm_1k_metalness.exr': 'b1ef96a9225adbe73a37dfb2b13d5998ab493cc8c13a9810c836e0dbd614c05e', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/9d2de0ea0d_painted_wooden_chair_01_arm_1k_roughness.exr': '8917f934dc432a46dde62d82dbb5a58f9e5fbd8d14b7356b17893abb2c74dd07', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/9db824a282_rollershutter_window_01_nor_gl_2k.jpg': '9db824a282945e6367bd6e2669c5f46c0f07722d5eed9673cf81d23c8b7bd488', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/9e74a72787_old_military_crate_diff_1k.jpg': '9e74a72787364fee09a450e442db97a687d237051e98f8ed709af516434e895d', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/a1c0f6bec0_concrete_wall_005_rough_2k.jpg': 'a1c0f6bec0e592479c42af82896b69944445d200a1c29cb42fc2f34ea49943a9', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/a1c528e0c8_hand_truck_diff_1k_muted_albedo.exr': 'cd7add2e46e688a295819196348e95e648807b47c88bd0caad158d7141bd42ef', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/a4fcd43095_industrial_storage_cart_nor_gl_1k.jpg': 'a4fcd4309516e6005b5f3636399bd801df72fc75986831fad9cc5c31b737070a', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/a6e5712311_wooden_crate_02_diff_1k.jpg': 'a6e57123110d2899af9493c22b1918174f1c96c707e7126ac67738d98ee10c07', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/a76af97005_wooden_crate_02_arm_1k_metalness.exr': 'c89c6d0b9fc98dcd2be07735bd131b5cfa253677b596582a39e8693934f35b41', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/a76af97005_wooden_crate_02_arm_1k_roughness.exr': 'd5d500994d5f12e93fce96508768f1e43936c1ff25a4438d8bda288c298bbfe1', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/ade97c5298_barrel_03_nor_gl_1k.jpg': 'ade97c52985047858a4f38226a9b8a888e3a766ba0434700b4618fb25424c4b6', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/aff239da66_rubble_gravel_dirt_ground_roughness.png': 'aff239da66cef51b29321aa5e5018a9d842b84f66250972c654cb59c7b1f4b6f', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/b097e9557a_root_normal_gl.png': 'b097e9557acb69cc6f5ec1fcf4928b25522a108cbf97b0ba55a82639179add6d', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/bc5a4009a5_metal_tool_chest_nor_gl_1k.jpg': 'bc5a4009a544a9504849b951afd984d6ac7c5adb0d43c5a08c0a834f8e811a01', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/bc96ecea84_rubble_gravel_dirt_ground_albedo.png': 'bc96ecea8478c30c07fcf0e49354eadd8af3a8498321b7f9c4fec211d468dcc9', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/bd9bd13a94_metal_albedo.png': 'bd9bd13a94eeda21571b684a66dfa162855bd0216c1f6fb3ab234ac31d10a3e9', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/be1f42159a_concrete_wall_007_rough_2k.jpg': 'be1f42159a6ee3bb061404580b568cf3ae1fb336ec045529eb181e14ae406379', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/c13204c933_flathead_screwdriver_roughness.exr': 'c13204c933f29f25c451b710ffd3f9ec705f3a125c5cb8eddc83734bd0fce367', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/c679be5929_steel_albedo.png': 'c679be5929d24fe66e0ce58c86575d613f41faa9e1cd8666c014205c861d4570', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/c78bf87138_water_stained_plaster_albedo.png': 'c78bf87138b55fbef0e44347636245d76afc1f426b8d933c4ead7d7094f2138c', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/c820ba2220_futuristic_composite_albedo.png': 'c820ba22204c3bca1c2a12d961be183ad24ad3eb22a1d2efba7ff673d90c0312', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/c898068d2c_futuristic_composite_roughness.png': 'c898068d2cb91bc569792e63eb40a4fe29e392512bd4fa712801a8e76b8877f6', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/cbe75719e0_vines_moss_atlas_roughness.png': 'cbe75719e0197ac8484509f0b846c3ed8e8592c7aa5fa2a453654b9380ed986f', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/cd0b031c39_wooden_crate_01_arm_1k_metalness.exr': 'ebcd014c493c1d7108a798c71bca4734c9eae98f91115fdde519b28b2d4d5d19', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/cd0b031c39_wooden_crate_01_arm_1k_roughness.exr': '78de8895cb09bf99204295f47810492042556df4589011108340c8414f607b9f', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/ce9e033933_ribbed_albedo.png': 'ce9e033933072d8498b55c62b3fef6b450a02bbf1c1da9b484940c6fa992a826', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/d5552ee63a_metal_tool_chest_arm_1k_metalness.exr': '68f4b206b784a2fe114976d9b9ce0994c8dfc463c344d0f77272d12299548e37', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/d5552ee63a_metal_tool_chest_arm_1k_roughness.exr': 'd098389976063600594bf275b73e4e2acef7dc83cc460b280835fee36016bf8e', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/d5bcb4a579_rubble_gravel_dirt_ground_normal_gl.png': 'd5bcb4a579dbc488b19a6f0c8d9b3d7bb467e5950dbadf8f8eafcce2abc1f135', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/d9109a42e3_plastic_crate_01_diff_1k_muted_albedo.exr': '7384f4648db3d25b4f644b7d1f45cc5d29ff2368427e185bf69b9466354f7822', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/da37ba2a8d_metal_tool_chest_diff_1k_muted_albedo.exr': '671a30e6fdf310744601f01cadbf6906b36faf7182c42c0a9a373297e310a3f2', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/dc69923d08_vines_moss_atlas_opacity.png': 'dc69923d0884f44bc33a0529f120992ee3dc0c7eafac2cb03f42d6aafb7b47f8', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/de67d1f8a0_painted_wooden_chair_01_diff_1k.jpg': 'de67d1f8a0318616a7ee769cbe5c513301c2b25056542d011bb4359498f9e25d', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/deccb0d8ca_futuristic_composite_metalness.png': 'deccb0d8ca4769a1dabd8a98dd9c188b7e96808e5a0dce3bbc9dee10ce882201', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/e0596bfaa4_wooden_hammer_01_roughness.exr': 'e0596bfaa4c0e932ecdec5704736d7d6b44e39cd002102cfcb7b229b8f6276af', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/e1a0f266e0_vines_moss_atlas_albedo.png': 'e1a0f266e0348563e26fbf6024d3a57f130dad86795c7a8c44ad24d594da8dd2', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/e233f50ed4_rollershutter_window_01_diff_2k.jpg': 'e233f50ed4687a0b245016261ae76f20240e4c7928598a4a0f9ca9e33db5f4e1', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/e65adce5dd_steel_normal_gl.png': 'e65adce5ddc611e4c91d9cb710c4bb4735a1629edbbc49e834fd9b2b2a9e8907', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/e7c85b37fa_utility_box_02_nor_gl_1k.jpg': 'e7c85b37fa5420591b6fa5dcef7875c927c8dc51f38c39c5844d53284ef37c74', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/eba467cdeb_wooden_hammer_01_normal_gl.exr': 'eba467cdebcc0dc4f062cd26581b6f4d5d14935fd6e100761614cb4b7127074f', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/f0c667358c_plastic_crate_02_arm_1k.jpg': 'f0c667358c7afd46be37b40c30435b63ae3dba8432b45c507f3298fc6f163418', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/f0c667358c_plastic_crate_02_arm_1k_roughness.exr': 'f945c924e2d48b095ecfcd6a4af2aac2d617b64eebf4a36c714fd8e439e9eb3a', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/f153478d5f_plastic_crate_02_diff_1k.jpg': 'f153478d5f44f39ab27a967850caac27b35ee8f04185d0d4eaf7ad501742fb15', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/f274d89881_root_albedo.png': 'f274d89881edbe823e09d279a343e0e79da06c9d93bad47339193d31fd17dfcc', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/f31c791748_wood_albedo.png': 'f31c791748ae888252bfc21fc15a1aad29f276830395a41fb8049df2c85b844f', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/f4ea44c7dc_wooden_crate_01_nor_gl_1k.jpg': 'f4ea44c7dc1686123d337039cb713d74e8a2dbc6d1bd2beeac276d06f5df3fab', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/f57eb00493_metal_office_desk_nor_gl_1k.jpg': 'f57eb004937e46392151b803e0cb1d88983958d01ad11d93df78a82cfcc6c407', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/f8409d9e96_rusted_corrugated_metal_normal_gl.png': 'f8409d9e9649af5966089d55b49eed89f51e011de525960fa2ee70bf0dd883e4', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/f85575f891_utility_box_02_arm_1k_metalness.exr': '0ae66631a0258658b9bbd6a6a43707f3ca50288448a5fc29ce640bd0ba841751', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/f85575f891_utility_box_02_arm_1k_roughness.exr': '02517660feb6ee85b66bde63d32225528400c74fe8dd335eebb00d8fe9861c7d', 'dot_queue_out/bld_warehouse_hub_polish/candidate_ironleaf_dockworks_r2_lod_exact_toolfix/f96c0a1664_asphalt02_raw_normal_gl.png': 'f96c0a1664e556d233b3f76e8f70ab08af5b1c342786efb99b72b8854563440e', 'interiors/raw/plastic_crate_02/alpha.png': 'baf9e32f262722aa2d2c0e8c7ea79ca8ef4fdcf25feb929c78082ab11651de62', 'interiors/raw/plastic_crate_02/meta.json': '9b6d3888ea5df213639449aac620021d6a9380422be3b7b00531dbc0cca8f555', 'interiors/raw/plastic_crate_02/plastic_crate_02.bin': 'f51696aa04643b5c1948da88be8ce1d4e92596ae4908b0132cd690f8fb8e0b63', 'interiors/raw/plastic_crate_02/plastic_crate_02_1k.gltf': '531f7ba7d4b501759b04fb704db1948bcaab34d8342e71e3f5877d9f0340dba7', 'interiors/raw/plastic_crate_02/textures/plastic_crate_02_arm_1k.jpg': 'f0c667358c7afd46be37b40c30435b63ae3dba8432b45c507f3298fc6f163418', 'interiors/raw/plastic_crate_02/textures/plastic_crate_02_diff_1k.jpg': 'f153478d5f44f39ab27a967850caac27b35ee8f04185d0d4eaf7ad501742fb15', 'interiors/raw/plastic_crate_02/textures/plastic_crate_02_nor_gl_1k.jpg': '492b4cb03b043fb30a21b5de1cdf91dfbcd9bb7d080957af69a333d622050f30', 'interiors/raw/trashbag/meta.json': '59467667b2bcc21a5751a8b23ecb2c97834d7c426eeee1706d68ecde8eed71dc', 'interiors/raw/trashbag/trashbag.bin': '7bfac5b9c39a058af347944b437f712718ec129ec883c16339179862cc155fe2', 'interiors/raw/trashbag/trashbag_1k.gltf': '22202e1ec48d924577584dce6751d5ab198fd7c0aee44602e9a7317b5b60a4a7', 'interiors/raw/trashbag/textures/trashbag_arm_1k.jpg': '95e69ba47bc7b84f342cdbe4385cfab670295827740fb09407b967ea2114c0aa', 'interiors/raw/trashbag/textures/trashbag_diff_1k.jpg': '676e01cbeef39b51c9ecd67315c952a605c8db9c11544fbe11e14dcbd00be27f', 'interiors/raw/trashbag/textures/trashbag_nor_gl_1k.jpg': '33ddb9711bb3ab2ff1ed19fa361a4251909643fada7e5579a28f6346a58b4daf'}
ROOT=D.parents[2]
def old_pin(p):
 assert sha(p)==PINS[p.relative_to(ROOT).as_posix()];return p
assert sha(old_pin(OLD/'QA_INDEPENDENT.json'))==M['prior_frozen_reference']['qa_sha256']
def geometry_fp(ob):
 me=ob.data;me.calc_loop_triangles();uv=me.uv_layers.active;assert uv
 h=hashlib.sha256()
 for t in me.loop_triangles:
  h.update(struct.pack('<I',t.material_index))
  for i,li in zip(t.vertices,t.loops):
   v=ob.matrix_world@me.vertices[i].co;u=uv.data[li].uv
   h.update(struct.pack('<5q',*(round(x*1e6) for x in v),*(round(x*1e7) for x in u)))
 return [len(me.loop_triangles),h.hexdigest()]
bpy.ops.wm.read_factory_settings(use_empty=True)
old_geom={}
for r in ('shell','interior'):
 before=set(bpy.context.scene.objects);bpy.ops.import_scene.fbx(filepath=str(old_pin(OLD/('ironleaf_polish_'+r+'.fbx'))))
 for o in bpy.context.scene.objects:
  if o not in before and o.type=='MESH':old_geom[o.name]=geometry_fp(o)
assert sum(v[0] for v in old_geom.values())==311290
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;roles={}
for r in ('shell','interior'):
 p=D/('ironleaf_polish_'+r+'.fbx');assert sha(p)==M[r+'_sha256']
 old=set(S.objects);bpy.ops.import_scene.fbx(filepath=str(p));roles[r]=[o for o in S.objects if o.type=='MESH' and o not in old];assert roles[r]
bpy.context.view_layer.update();obs=roles['shell']+roles['interior'];fail=[];rows={};bound={};coords=[[],[],[]];supports={};route_rows={};maps={x['file']:x for x in M['maps']}
def bad(*a):fail.append(a)
for o in obs:
 me=o.data;me.calc_loop_triangles();u=me.uv_layers.active;ng=nu=0
 if not u:bad('missing_uv',o.name);continue
 for t in me.loop_triangles:
  a,b,c=[o.matrix_world@me.vertices[i].co for i in t.vertices]
  if (b-a).cross(c-a).length<1e-11:ng+=1
  v,w,x=[u.data[li].uv for li in t.loops];d=w-v;e=x-v
  if abs(d.x*e.y-d.y*e.x)<1e-12 or not all(math.isfinite(i) for vv in (v,w,x) for i in vv):nu+=1
  for p in (a,b,c):
   for j in range(3):coords[j].append(p[j])
 n=len(me.loop_triangles);rows[o.name]={'triangles':n,'geometry_zero':ng,'uv_zero':nu}
 if n<1 or n>17000 or ng or nu:bad('geometry',o.name,n,ng,nu)
 for m in me.materials:
  if not m or not m.use_nodes:continue
  rr=bound.setdefault(m.name,{})
  for nd in m.node_tree.nodes:
   if nd.type!='TEX_IMAGE' or not nd.image:continue
   im=nd.image;p=Path(bpy.path.abspath(im.filepath)).resolve()
   if p.parent!=D.resolve() or not p.is_file() or tuple(im.size) not in ((1024,1024),(2048,2048)):bad('map_path_size',m.name,im.name,str(p),list(im.size));continue
   if p.name not in maps or sha(p)!=maps[p.name]['sha256'] or list(im.size)!=maps[p.name]['dimensions']:bad('map_hash_size',m.name,p.name)
   links=[[l.to_node.type,l.to_socket.name] for sk in nd.outputs for l in sk.links]
   if not links:bad('unlinked_map',m.name,p.name)
   rr[p.name]={'sha256':sha(p),'size':list(im.size),'links':links,'colorspace':im.colorspace_settings.name}
bounds=[[min(v) for v in coords],[max(v) for v in coords]];total=sum(v['triangles'] for v in rows.values())
if bounds[0][0]<-36.0001 or bounds[0][1]<-24.0001 or bounds[0][2]<-4.2 or bounds[1][0]>36.0001 or bounds[1][1]>24.0001:bad('bounds',bounds)
if len(obs)!=len(M['mesh_audit']) or total!=sum(v['triangles'] for v in M['mesh_audit'].values()) or total>500000:bad('mesh_totals',len(obs),total)
if S.unit_settings.system!='METRIC' or abs(S.unit_settings.scale_length-1)>.001:bad('units',S.unit_settings.system,S.unit_settings.scale_length)
actualmaps={k for rr in bound.values() for k in rr};expected={k for k,v in maps.items() if 'production' in v['roles']}
if actualmaps!=expected:bad('map_set_difference',sorted(expected-actualmaps),sorted(actualmaps-expected))
for prefix in ('Asphalt02 physically','Photo measured rough cast','Photo repaired weathered','rollershutter_window_01'):
 mm=[rr for k,rr in bound.items() if k.startswith(prefix) and 'graffiti' not in k]
 if not mm:bad('missing_pbr',prefix);continue
 for rr in mm:
  targets={j[1] for v in rr.values() for j in v['links']}
  if not {'Base Color','Color','Roughness'}<=targets:bad('pbr_links',prefix,sorted(targets))
def tree(objects):
 vs=[];fs=[]
 for o in objects:
  m=o.data;m.calc_loop_triangles();off=len(vs);vs.extend(o.matrix_world@v.co for v in m.vertices);fs.extend(tuple(off+j for j in t.vertices) for t in m.loop_triangles)
 assert fs
 return BVHTree.FromPolygons(vs,fs,all_triangles=True)
ALL=tree(obs)
def ray(p,di,dist):return ALL.ray_cast(Vector(p),Vector(di),dist)[0]

def route(n,points):
 count=0; low=80; last_center=None; zz=[]
 for a0,b0 in zip(points,points[1:]):
  a=Vector(a0);b=Vector(b0);f=b-a;H=math.hypot(f.x,f.y);assert H>.05
  t=Vector((-f.y/H,f.x/H,0));s={};J=math.ceil(H/.13)
  for j in range(J+1):
   c=a.lerp(b,j/J)
   for off in (-.39,-.195,0,.195,.39):
    x,y,z=c+t*off;floor=ray((x,y,z+.30),(0,0,-1),.61)
    assert floor is not None,(n,'no support',x,y,z)
    assert abs(floor.z-z)<.265,(n,'wrong walking surface',x,y,z,floor.z)
    top=ray((x,y,floor.z+.034),(0,0,1),4.1);Hc=top.z-floor.z if top else 10
    assert Hc>=2.1,(n,'headroom',x,y,z,floor.z,Hc)
    for h in (.43,1.02,1.71):
     pt=Vector((x,y,floor.z+h)); k=(off,h)
     if k in s:
      old=s[k];dv=pt-old;bl=ray(old,dv.normalized(),dv.length-.002) if dv.length>.003 else None
      assert bl is None,(n,'lateral 3-height sweep',off,h,pt,bl)
     s[k]=pt
    if off==0:
     if last_center and math.hypot(last_center.x-x,last_center.y-y)<.16:
      assert abs(last_center.z-floor.z)<.195,(n,'discontinuity/too high riser',last_center,floor)
     last_center=floor
    count+=1;zz.append(floor.z);low=min(low,Hc)
 route_rows[n]={'probes':count,'minimum_grade':min(zz),'maximum_grade':max(zz),'min_headroom':low,'three_height_sweeps_passed':True};print('IRONLEAF_ROUTE',n,count,low,flush=True)
errors=[]
for n,pts in M['walking_paths'].items():
 for suff,items in [('_out',pts),('_back',list(reversed(pts)))]:
  try:route(n+suff,items)
  except AssertionError as e:errors.append((n+suff,e)); print('BLOCK',n+suff,e,flush=True)
for p in M['tread_samples']:
 x,y,z=p['p'];ft=ray((x,y,z+.192),(0,0,-1),.265)
 if not (ft and abs(ft.z-z)<.018):errors.append((p,ft));print('BLOCK TREAD',p,ft,flush=True)
print('IRONLEAF_66_TREADS',len(M['tread_samples']),flush=True)
for c in M['chest_slots']:
 x,y,z=c['xyz'];W,L=c['clear']
 if not all((f:=ray((x+dx,y+dy,z+.3),(0,0,-1),.61)) and abs(f.z-z)<.045 for dx in (-W*.45,0,W*.45) for dy in (-L*.45,0,L*.45)):errors.append(('cache',c))
for door in M['doors']:
 x,y,z=door['xyz'];h=door['height'];assert h>=2.1
 # Actual measured clearance from doorway center; handles both portal directions.
 ft=ray((x,y,z+.41),(0,0,-1),.75);hit=ray((x,y,z+.08),(0,0,1),4.0)
 if not (ft and abs(ft.z-z)<.05 and hit and hit.z-ft.z>=2.10):errors.append((door,ft,hit));print('BLOCK DOOR',door,ft,hit,flush=True)

for e in errors:bad('original_route_tread_door_cache',str(e))
def pref(*names):return [o for o in obs if o.name.startswith(names)]
def grep(*names):return [o for o in obs if all(n.lower() in o.name.lower() for n in names)]
def distance(o,T):
 B=tree([o])
 if B.overlap(T):return 0.
 return min((q[3] for v in o.data.vertices if (q:=T.find_nearest(o.matrix_world@v.co))[0] is not None),default=1e9)
def contacts(label,subjects,targets,tol):
 if not subjects or not targets:bad('contact_group_missing',label,len(subjects),len(targets));return
 T=tree(targets);out=[]
 for o in subjects:
  d=distance(o,T);out.append({'name':o.name,'nearest_m':d,'pass':d<=tol})
  if d>tol:bad('unsupported',label,o.name,d,tol)
 supports[label]=out
# Existing original building geometry reimported exact roof void and stair guard, no fake holes.
roof=pref('s_roofskin');assert roof;RT=tree(roof)
for x,y in [(3.5,-3.0),(6.0,3.2),(-17.1,11.5)]:
 h,*_=RT.ray_cast(Vector((x,y,13)),Vector((0,0,-1)),4.9)
 if h is not None:bad('known_roof_opening_blocked',x,y,list(h))
for x,y in [(-27.0,-12.2),(25.8,11.3),(0,13.0)]:
 h,*_=RT.ray_cast(Vector((x,y,13)),Vector((0,0,-1)),6.8)
 if h is None:bad('expected_roof_missing',x,y)
guard=pref('i_guard');assert guard;GT=tree(guard)
for x,y,z in [(-12.0,2.95,4.8),(0,2.95,4.8),(22.0,2.95,4.8),(0,5.1,.96),(0,9.6,.96)]:
 h,*_=GT.ray_cast(Vector((x,y-.20,z)),Vector((0,1,0)),.4)
 if h is None:bad('existing_guard_missing',x,y,z)
# Physical contacts for new pads, roof gear, canopy support and lamp mounts.
contacts('canopy_feet_on_apron',pref('CanopyFootSeatedOnApron'),pref('s_grade'),.03)
contacts('canopy_posts_on_feet',pref('CanopyOuterLoadPost'),pref('CanopyFootSeatedOnApron'),.035)
contacts('canopy_side_bearers',pref('CanopyTopSideBearer'),pref('CanopyOuterLoadPost'),.055)
contacts('canopy_face_bearers',pref('CanopyFaceGirder'),pref('CanopyOuterLoadPost'),.055)
contacts('canopy_wall_ledgers',pref('CanopyWallLedger'),pref('s_shell','s_dock_loft'),.055)
contacts('canopy_knee_braces',pref('CanopyKneeBrace'),pref('CanopyOuterLoadPost','CanopyTopSideBearer'),.055)
contacts('roof_legs_real_roof',pref('RoofExtractionActualSeat','BankActualRoofLeg','StaticCisternLeg'),roof,.045)
contacts('roof_plinth_actual_legs',pref('RoofExtractionPlinth','BankRailBase'),pref('RoofExtractionActualSeat','BankActualRoofLeg'),.05)
contacts('roof_cistern_leg_support',pref('StaticWeatheredRoofCistern'),pref('StaticCisternLeg'),.055)
contacts('shutter_actual_pads_wall',pref('ShutterActualMountPad'),pref('s_shell','s_dock_loft'),.045)
contacts('shutter_donor_frame_pads',grep('NeutralCC0ServiceShutter'),pref('ShutterActualMountPad','ShutterDeepConcreteRebate','ShutterSill'),.07)
contacts('backboard_ground_feet',pref('ServiceBackboardFoot'),pref('i_basement'),.04)
contacts('backboard_posts',pref('ServiceBackboardPost'),pref('ServiceBackboardFoot'),.04)
contacts('backboard_wall_anchors',pref('BackboardWallAnchor'),pref('s_shell'),.04)
# Donor contacts: every actual placed stock instance unique mesh tag and source metadata.
donor_rows=[]
def group_support(group,target,z):
 if not group or not target:return None,None,False
 T=tree(target);vs=[o.matrix_world@v.co for o in group for v in o.data.vertices];low=min(v.z for v in vs);foot=[v for v in vs if v.z-low<.035]
 if not foot:return low,None,False
 dist=min((q[3] for v in foot if (q:=T.find_nearest(v))[0] is not None),default=1e9)
 # ray from above actual lower surfaces tests support at claimed anchor height, not mere proximity to adjacent props.
 hits=0
 for v in foot[::max(1,len(foot)//70)]:
  h,*_=T.ray_cast(Vector((v.x,v.y,z+.10)),Vector((0,0,-1)),.21)
  if h is not None and abs(h.z-z)<.05:hits+=1
 return low,dist,hits>0 and abs(low-z)<.055 and dist<.060
stock=0
for d in M['donors']:
 tag=d.get('mesh_tag')
 if not tag:continue
 group=[o for o in obs if ('_'+tag+'_') in o.name]
 x,y,z=d['anchor_m'];role0=d['role']
 if role0=='shell':target=pref('s_grade','LoadingSkidOnApron')
 elif z<-3:target=pref('i_basement')
 elif abs(z-3.84)<.05:target=pref('i_mezz')
 elif z>.23:target=pref('i_racking');stock+=1
 else:target=pref('i_grade')
 low,dist,ok=group_support(group,target,z);donor_rows.append({'name':tag,'anchor_m':[x,y,z],'role':role0,'meshes':len(group),'actual_bottom_m':low,'support_distance_m':dist,'pass':ok})
 if not ok:bad('donor_support',tag,[x,y,z],low,dist,len(group))
for tag in ('ActualServiceWorkbench_0','ActualServiceWorkbench_1'):
 group=grep(tag);low,dist,ok=group_support(group,pref('i_basement'),-3.84);donor_rows.append({'name':tag,'actual_bottom_m':low,'support_distance_m':dist,'pass':ok})
 if not ok:bad('bench_support',tag,low,dist)
# All actual practical markers: original lens positions and actual newly mounted cases/rods.
for la in M['old_lights']:
 lens=pref(la['mesh']);assert lens
 T=tree(lens);q=T.find_nearest(Vector(la['xyz']))
 if q[0] is None or q[3]>.055:bad('old_lens_marker',la['mesh'],q[3])
 contacts('old_lamp_case_'+la['mesh'],lens,pref('i_fixture'),.075)
for la in M['new_lights']:
 name=la['name'];lens=pref('Lantern_'+name+'_Lens');case=pref('Lantern_'+name+'_Case');mount=pref('Lantern_'+name+'_Mount')
 contacts('new_lamp_lens_'+name,lens,case,.055);contacts('new_lamp_case_'+name,mount,case,.065)
 contacts('new_lamp_mount_'+name,mount,pref('s_roof','s_roofskin','i_room','i_grade','i_mezz'),.07)
 if lens:
  T=tree(lens);q=T.find_nearest(Vector(la['xyz']))
  if q[0] is None or q[3]>.055:bad('new_lens_marker',name,q[3])
 else:bad('new_lens_missing',name)

# Fresh actual FBX geometry and UV unchanged object-for-object from frozen exact baseline.
geom_new={o.name:geometry_fp(o) for o in obs}
if geom_new!=old_geom:bad('frozen_exact_geometry_uv_changed',sorted(set(geom_new)^set(old_geom)),[n for n in geom_new if n in old_geom and geom_new[n]!=old_geom[n]][:30])
if total!=311290:bad('prior_lod_triangle_change',total)
def px(im):
 a=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(a);return a.reshape(im.size[1],im.size[0],4)
def origpx(path):
 im=bpy.data.images.load(str(old_pin(ROOT/path)),check_existing=False);im.colorspace_settings.name='Non-Color'
 a=px(im);bpy.data.images.remove(im);return a

# Source color codec: independent explicit RGB16 PNG encoding; no Blender save color transforms.
import struct,zlib
def _srgb_decode(v):
 return np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)
def _srgb_encode(v):
 return np.where(v<=.0031308,12.92*v,1.055*np.maximum(v,0)**(1/2.4)-.055)
def _png_chunk(t,b):return struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b)&0xffffffff)
def _png_rgb16(path,lin_bottom):
 assert np.isfinite(lin_bottom).all() and lin_bottom.min()>=0 and lin_bottom.max()<=1
 h,w,c=lin_bottom.shape;assert c==3
 # Blender source pixel arrays bottom-first; PNG scanlines top-first.
 q=np.rint(_srgb_encode(lin_bottom[::-1].astype(np.float64))*65535).astype('>u2')
 raw=b''.join(b'\0'+row.tobytes() for row in q)
 data=b'\x89PNG\r\n\x1a\n'+_png_chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,16,2,0,0,0))+_png_chunk(b'sRGB',b'\0')+_png_chunk(b'IDAT',zlib.compress(raw,9))+_png_chunk(b'IEND',b'')
 with path.open('xb') as f:f.write(data)
def _read_png_rgb16(path):
 # Independent physical byte read, CRC checked, no alpha or arbitrary format inference.
 data=path.read_bytes();assert data[:8]==b'\x89PNG\r\n\x1a\n';i=8;ids=[];chunks=[];profile=None;dims=None
 while i<len(data):
  n,=struct.unpack('>I',data[i:i+4]); t=data[i+4:i+8]; b=data[i+8:i+8+n];crc,=struct.unpack('>I',data[i+8+n:i+12+n]);assert crc==zlib.crc32(t+b)&0xffffffff;i+=12+n;chunks.append(t)
  if t==b'IHDR':dims=struct.unpack('>IIBBBBB',b);assert dims[2:]==(16,2,0,0,0)
  elif t==b'sRGB':assert b==b'\0';profile=b
  elif t==b'IDAT':ids.append(b)
  elif t==b'IEND':assert not b;break
 assert i==len(data) and chunks==[b'IHDR',b'sRGB',b'IDAT',b'IEND'] and dims and profile==b'\0'
 w,h=dims[:2];raw=zlib.decompress(b''.join(ids));assert len(raw)==h*(1+6*w)
 rows=np.frombuffer(raw,np.uint8).reshape(h,1+6*w);assert np.all(rows[:,0]==0)
 return np.frombuffer(rows[:,1:].copy().tobytes(),'>u2').reshape(h,w,3)[::-1].astype(np.float64)/65535
def _prove_png_rgb16(path,target_bottom,actual_blender,im):
 # Verify every decoded on-disk codepoint and linear source target; color management metadata is mandatory.
 enc=_read_png_rgb16(path);target=target_bottom.astype(np.float64)
 expected=np.rint(_srgb_encode(target)*65535)/65535
 assert enc.shape==target.shape and np.array_equal(enc,expected),(path,'RGB16 physical codepoints')
 rawerr=float(np.max(np.abs(_srgb_decode(enc)-target)));assert rawerr<=.000025,(path,'RGB16 physical source linear mismatch',rawerr)
 assert im.colorspace_settings.name=='sRGB' and actual_blender.shape==(*enc.shape[:2],4) and np.isfinite(actual_blender).all() and np.max(np.abs(actual_blender[:,:,3]-1))<=1e-7
 # Blender's pixel API may expose decoded linear float or normalized encoded storage, depending on image backing.
 # Prove either exact representation; never treat encoded readback as linear. Actual node link/colorspace independently checked by QA.
 linerr=float(np.max(np.abs(actual_blender[:,:,:3]-_srgb_decode(enc))))
 encerr=float(np.max(np.abs(actual_blender[:,:,:3]-enc)))
 representation='linear' if linerr<=.0008 else 'encoded_storage' if encerr<=.0008 else None
 assert representation is not None,(path,'Blender sampled pixels failed both exact representations',linerr,encerr)
 return {'physical_rgb16_to_linear_max_error':rawerr,'blender_storage_representation':representation,'blender_linear_readback_max_error':linerr,'blender_encoded_readback_max_error':encerr,'implicit_alpha':1,'colorspace':'sRGB'}

shader_rows={}
for a,rec in M['shader_semantics'].items():
 materials={m for o in obs for m in o.data.materials if m and m.name.split('.')[0]==a}
 if not materials:bad('missing_target_material',a);continue
 official=json.loads(old_pin(ROOT/rec['official_gltf']).read_text())['materials'][0]
 factor=official['pbrMetallicRoughness'].get('baseColorFactor',[1,1,1,1])
 if factor!=rec['official_factor_rgba'] or official['pbrMetallicRoughness']['metallicFactor']!=0 or 'occlusionTexture' in official:bad('official_semantics_mismatch',a)
 enc=origpx(rec['base_src']);arm=origpx(rec['arm_src']);v=enc[:,:,:3]
 lin=np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4).astype(np.float32)
 rgb=lin*np.array(factor[:3],np.float32);rgb=.72*(.14*rgb+.86*rgb.max(axis=-1,keepdims=True)) if a=='plastic_crate_02' else rgb
 alpha=enc[:,:,3]*factor[3]
 for mat in materials:
  pr=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
  def direct(name):
   ll=pr.inputs[name].links
   if len(ll)!=1 or ll[0].from_node.type!='TEX_IMAGE':bad('target_missing_direct_binding',mat.name,name);return None
   return ll[0].from_node.image
  b=direct('Base Color');rough=direct('Roughness')
  if b:
   if a=='plastic_crate_02':
    val=px(b);path=Path(bpy.path.abspath(b.filepath));assert path.suffix=='.png' and b.colorspace_settings.name=='sRGB';proof=_prove_png_rgb16(path,rgb,val,b);err=proof['physical_rgb16_to_linear_max_error']
    if err>.0008:bad('crate_factor_math',mat.name,err)
    if 'factor_then_muted_basecolor_rgb16.png' not in b.filepath:bad('crate_wrong_base_source',mat.name,b.filepath)
   else:
    err=0.;f=Path(bpy.path.abspath(b.filepath))
    if sha(f)!=rec['base_src_sha256']:bad('trashbag_original_base_wrong',mat.name,f.name)
  else:err=None
  # Both official JPEG sources have no stored alpha. Original crate BLEND and trashbag OPAQUE are visibly opaque at alpha1.
  ae=max(float(np.max(np.abs(alpha-1))),abs(float(pr.inputs['Alpha'].default_value)-1))
  if pr.inputs['Alpha'].links or ae>1e-7 or rec['represented_alpha']!='scalar_1_source_implicit':bad('implicit_alpha_scalar_mismatch',mat.name,ae,rec['represented_alpha'])
  if rough:
   re=float(np.max(np.abs(px(rough)[:,:,:3]-arm[:,:,1,None])))
   if re>.0008:bad('roughness_G_math',mat.name,re)
  else:re=None
  if pr.inputs['Metallic'].links or abs(pr.inputs['Metallic'].default_value)>1e-6:bad('actual_metallic_factor_zero',mat.name)
  nl=pr.inputs['Normal'].links
  if len(nl)!=1 or nl[0].from_node.type!='NORMAL_MAP':bad('actual_normal_missing',mat.name)
  else:
   normal=nl[0].from_node.inputs['Color'].links
   if len(normal)!=1 or normal[0].from_node.type!='TEX_IMAGE' or sha(Path(bpy.path.abspath(normal[0].from_node.image.filepath)))!=rec['normal_src_sha256']:bad('actual_original_normal_wrong',mat.name)
  shader_rows[mat.name]={'base_factor_and_grade_max_error':err,'alpha_max_error':ae,'roughness_actual_G_max_error':re,'metallic':pr.inputs['Metallic'].default_value,'normal_source_sha256':rec['normal_src_sha256']}
source_only=M['source_only_dependencies']
if len(source_only)!=3:bad('wrong_source_only_count',len(source_only))
for a in source_only:
 if sha(old_pin(ROOT/a['source']))!=a['sha256'] or a['sha256'] in {m['sha256'] for m in maps.values() if 'production' in m['roles']}:bad('source_only_wrong',a)
report={'state':'PASS' if not fail else 'FAIL','failures':fail,'mesh_count':len(obs),'triangles':total,'max_triangles':max(x['triangles'] for x in rows.values()),'geo_zero':sum(x['geometry_zero'] for x in rows.values()),'uv_zero':sum(x['uv_zero'] for x in rows.values()),'bounds_m':bounds,'mesh_audit':rows,'bound_map_count':len(actualmaps),'bindings':bound,'routes':route_rows,'original_tread_count':len(M['tread_samples']),'original_door_count':len(M['doors']),'original_cache_count':len(M['chest_slots']),'donor_supports':donor_rows,'actual_placed_shelf_stock_count':stock,'physical_contacts':supports,'shell_sha256':M['shell_sha256'],'interior_sha256':M['interior_sha256'],'native_sha256':M['native_sha256'],'runtime':'not tested; hero RETURN 46','shader_channel_verification':shader_rows,'frozen_exact_geometry_uv_match':geom_new==old_geom,'source_only_dependencies':source_only}
report['native_reopen_QA_sha256']=sha(D/'QA_NATIVE_PATHFIX_REOPEN.json')
qp=D/'QA_INDEPENDENT_NATIVE_PATHFIX.json';assert not qp.exists()
with qp.open('x',encoding='utf-8') as f:json.dump(report,f,indent=2);f.write('\n')
print('FRESH_WAREHOUSE_QA',report['state'],len(fail),fail[:25],flush=True)

if fail:raise RuntimeError('Strict native pathfix reimport QA FAIL')
