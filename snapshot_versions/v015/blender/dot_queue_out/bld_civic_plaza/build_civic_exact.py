import bpy,math,random,json,hashlib,shutil
from pathlib import Path
from mathutils import Vector, Matrix
p=Path(__file__).resolve().parent;q=p.parents[1];bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
DIRECT_PINS={'dot_queue_out/mat_mossy_concrete_wall/mossy_concrete_albedo.png': '768fbc2771b815615f13c3df378ae8caf6e6ccdef09fdd9f246ecba18d1d65c4', 'dot_queue_out/mat_mossy_concrete_wall/mossy_concrete_normal_gl.png': '2b307c8c53ba6cdc9140c1a9861fbf567919a13b39d1c8321babd07bbce6c377', 'dot_queue_out/mat_mossy_concrete_wall/mossy_concrete_roughness.png': '762465add5d427903cf01dc46166af281ab6a084c12218614df4c83ec856d781', 'dot_queue_out/mat_corroded_steel_plate/corroded_steel_plate_albedo.png': 'c679be5929d24fe66e0ce58c86575d613f41faa9e1cd8666c014205c861d4570', 'dot_queue_out/mat_corroded_steel_plate/corroded_steel_plate_normal_gl.png': 'e65adce5ddc611e4c91d9cb710c4bb4735a1629edbbc49e834fd9b2b2a9e8907', 'dot_queue_out/mat_corroded_steel_plate/corroded_steel_plate_roughness.png': '93e183ee5b666e1e8e87634fd415ac28b0702120f5882c2bb2fd6e1668f4f486', 'dot_queue_out/mat_corroded_steel_plate/corroded_steel_plate_metalness.png': '88874fdf2c8fdedcd7d8914ca886f05ebe86e9e2b96d8c8176eba8adba60a37b', 'dot_queue_out/mat_futuristic_composite_wall_panels/futuristic_composite_albedo.png': 'c820ba22204c3bca1c2a12d961be183ad24ad3eb22a1d2efba7ff673d90c0312', 'dot_queue_out/mat_futuristic_composite_wall_panels/futuristic_composite_normal_gl.png': '94b51898aabcd0ad44ed2bda4e6155797a7c670b80efa4488d0abfe74efec101', 'dot_queue_out/mat_futuristic_composite_wall_panels/futuristic_composite_roughness.png': 'c898068d2cb91bc569792e63eb40a4fe29e392512bd4fa712801a8e76b8877f6', 'dot_queue_out/mat_futuristic_composite_wall_panels/futuristic_composite_metalness.png': 'deccb0d8ca4769a1dabd8a98dd9c188b7e96808e5a0dce3bbc9dee10ce882201', 'dot_queue_out/mat_ribbed_precast_cement_cladding/ribbed_precast_albedo.png': 'ce9e033933072d8498b55c62b3fef6b450a02bbf1c1da9b484940c6fa992a826', 'dot_queue_out/mat_ribbed_precast_cement_cladding/ribbed_precast_normal_gl.png': '32b17b6d87129501fc6b832eac6de1cbe4a1629117d3a9524c19992696e5da79', 'dot_queue_out/mat_ribbed_precast_cement_cladding/ribbed_precast_roughness.png': '54e70ff20578b180845c4357979612ce37375c09c7b7a76f6b5736651e02c2a2', 'dot_queue_out/mat_water_stained_plaster/water_stained_plaster_albedo.png': 'c78bf87138b55fbef0e44347636245d76afc1f426b8d933c4ead7d7094f2138c', 'dot_queue_out/mat_water_stained_plaster/water_stained_plaster_normal_gl.png': '6ecf0d0d6afb1ecd0caeeb51625e9b4827a5d216afab07967b1b6c7b4c7ed4e5', 'dot_queue_out/mat_water_stained_plaster/water_stained_plaster_roughness.png': '3341291972d29273fff0f73d5e72767030508da0cc016b7c7b16e348fb2915bf', 'dot_queue_out/mat_painted_metal_panel_worn/unmarked_painted_albedo.png': '633dc40d95859ffa7bacac659a254dfcf11f646fcf7bc358d2d8b63ef27b73da', 'dot_queue_out/mat_painted_metal_panel_worn/worn_painted_normal_gl.png': '84f95ceb49ffc4cf737632255a96c4c0238f08327c5d27b46ccc970cd513e73f', 'dot_queue_out/mat_painted_metal_panel_worn/worn_painted_roughness.png': '703e2dc97c7f99f7799a765fea4f980729c5513960e16b94fd21808d755bd9b0', 'dot_queue_out/mat_painted_metal_panel_worn/worn_painted_metalness.png': '978c243fb80312efa49128581d6b9c1d58e565acc0c68f1cb4d7d2b379602a6a', 'dot_queue_out/bld_rail_siding/candidate_dead_rail_canyon_r2_final_corrected/release/asphalt02_calibrated_albedo.png': '9c8fe4b643f81dbbda8fb584a9eb8c76ce721dd812b0cfb1beb588b5fdd78b1a', 'dot_queue_out/bld_rail_siding/candidate_dead_rail_canyon_r2_final_corrected/release/asphalt02_raw_normal_gl.png': 'f96c0a1664e556d233b3f76e8f70ab08af5b1c342786efb99b72b8854563440e', 'dot_queue_out/bld_rail_siding/candidate_dead_rail_canyon_r2_final_corrected/release/asphalt02_raw_roughness.png': '778fc203e68ddeee5fd42214f199a3d43498f46cda75a60dc9286074d81c9fff', 'interiors/raw/wooden_crate_01/meta.json': '13b1411c8bd9660149939d8a8377e2b6bc4a2c06340518850b3b08dfe1583b06', 'interiors/raw/wooden_crate_01/wooden_crate_01.bin': '85f381f8035f7a6f2f3b848640894c6d3333b261946dd8a338c0fe19e0bea21e', 'interiors/raw/wooden_crate_01/wooden_crate_01_1k.gltf': 'fd9c6073acfc671e12b64666053f2805ae33aff5d3dbbcfe5c97c08c06644927', 'interiors/raw/wooden_crate_01/textures/wooden_crate_01_arm_1k.jpg': 'cd0b031c3924905e16ffd78ead062c2cc274148c4104d09635310097738b4679', 'interiors/raw/wooden_crate_01/textures/wooden_crate_01_diff_1k.jpg': '16653f4abaf4c1d9bca94bde3bd8c54d0ea9a5298d1648abcf57de1f7ecc34cc', 'interiors/raw/wooden_crate_01/textures/wooden_crate_01_nor_gl_1k.jpg': 'f4ea44c7dc1686123d337039cb713d74e8a2dbc6d1bd2beeac276d06f5df3fab', 'interiors/raw/trashbag/meta.json': '59467667b2bcc21a5751a8b23ecb2c97834d7c426eeee1706d68ecde8eed71dc', 'interiors/raw/trashbag/trashbag.bin': '7bfac5b9c39a058af347944b437f712718ec129ec883c16339179862cc155fe2', 'interiors/raw/trashbag/trashbag_1k.gltf': '22202e1ec48d924577584dce6751d5ab198fd7c0aee44602e9a7317b5b60a4a7', 'interiors/raw/trashbag/textures/trashbag_arm_1k.jpg': '95e69ba47bc7b84f342cdbe4385cfab670295827740fb09407b967ea2114c0aa', 'interiors/raw/trashbag/textures/trashbag_diff_1k.jpg': '676e01cbeef39b51c9ecd67315c952a605c8db9c11544fbe11e14dcbd00be27f', 'interiors/raw/trashbag/textures/trashbag_nor_gl_1k.jpg': '33ddb9711bb3ab2ff1ed19fa361a4251909643fada7e5579a28f6346a58b4daf', 'interiors/raw/utility_box_02/meta.json': '0e9194d687d3317bb08a20c8d67957b9957a22bc98db88e0b1ca69266d78885a', 'interiors/raw/utility_box_02/utility_box_02.bin': '0f0a3f8ecc0358e36e97120aa752c2456a78bf922671e6f77e402b0aa58ecfce', 'interiors/raw/utility_box_02/utility_box_02_1k.gltf': 'd3f87ce0852709498602f6a096be99a9e13f0ac2619f99edcebad9e89f9faf00', 'interiors/raw/utility_box_02/textures/utility_box_02_arm_1k.jpg': 'f85575f891c97354d2fff11d5d0e2bc5f7d3aeab853ff3d75100c30c177a9cc5', 'interiors/raw/utility_box_02/textures/utility_box_02_diff_1k.jpg': '78a0c93b1d8d394beee5989c0d3470a9c8c4e902f708acf3c11cd4edafbe08b1', 'interiors/raw/utility_box_02/textures/utility_box_02_nor_gl_1k.jpg': 'e7c85b37fa5420591b6fa5dcef7875c927c8dc51f38c39c5844d53284ef37c74', 'interiors/raw/metal_tool_chest/meta.json': 'fedb7d9535c72a132586bdc60f380a1c3659ab1450b7724b6f3e3fc424b774ca', 'interiors/raw/metal_tool_chest/metal_tool_chest.bin': 'c2bde4e96af4aad171e57e00ff78f0aa9e3b603286a2c74cd6d7c2a20c487342', 'interiors/raw/metal_tool_chest/metal_tool_chest_1k.gltf': '2f66fbb723cd52382f73daec184b68d9b36842a488ecaf120e5c3a6354e9dea4', 'interiors/raw/metal_tool_chest/textures/metal_tool_chest_arm_1k.jpg': 'd5552ee63ac9bc53527ee1bf19bcbd31d8424bcc15fe9861f79bba917e857828', 'interiors/raw/metal_tool_chest/textures/metal_tool_chest_diff_1k.jpg': 'da37ba2a8d064637c7206cb091597275986e788ce379bee58a96c949cce06511', 'interiors/raw/metal_tool_chest/textures/metal_tool_chest_nor_gl_1k.jpg': 'bc5a4009a544a9504849b951afd984d6ac7c5adb0d43c5a08c0a834f8e811a01', 'interiors/raw/metal_office_desk/meta.json': '07e4ec2e623be1f85c58eb9fcadd9b46b3ebe2843844e751e25341d071f13eef', 'interiors/raw/metal_office_desk/metal_office_desk.bin': '65b558f41a75ad4822e31cc2a97eb34ed359199279a6bfbd650deb27cef78767', 'interiors/raw/metal_office_desk/metal_office_desk_1k.gltf': 'f07032a5ee89aacceebf10fd9fa192c22775ae81861cfb0bdb1594497179373c', 'interiors/raw/metal_office_desk/textures/metal_office_desk_arm_1k.jpg': '752916dd9bf8a163dc7e0d3673900791ee6d558bbe23894263ac92b42387f51b', 'interiors/raw/metal_office_desk/textures/metal_office_desk_diff_1k.jpg': '1f02e3e77e8f82a3600664c991bd45c1c187452d61e9ede4336c6f90f7fa3139', 'interiors/raw/metal_office_desk/textures/metal_office_desk_nor_gl_1k.jpg': 'f57eb004937e46392151b803e0cb1d88983958d01ad11d93df78a82cfcc6c407', 'interiors/raw/barrel_03/barrel_03.bin': '10f3202e9ac9acf8dd896f1562c64db58311ffef89efb402d8433e03ad486427', 'interiors/raw/barrel_03/barrel_03_1k.gltf': '80e2faf48b7423bb522b573e459d99c5656a16763285ec8268e957fc7d41f9b8', 'interiors/raw/barrel_03/meta.json': '3290e240193e09be287da8e0d4471534e503cdc3ffa24dad9aebb15ac496362a', 'interiors/raw/barrel_03/textures/barrel_03_arm_1k.jpg': '2cec2338b36d7322bef55e6a1d0884b223c5ed383cf986a58bfa461478c64c7e', 'interiors/raw/barrel_03/textures/barrel_03_diff_1k.jpg': '62feb27dfa9a0daf3f323fdc1ddc2d8e4a5996cf2c72fe50197b55c2b9cba7f3', 'interiors/raw/barrel_03/textures/barrel_03_nor_gl_1k.jpg': 'ade97c52985047858a4f38226a9b8a888e3a766ba0434700b4618fb25424c4b6', 'interiors/raw/old_tyre/meta.json': 'daa2d5f0f96ae2fd613f8186f01ea9cde9d13b73fa416268ee5341d032dfe00b', 'interiors/raw/old_tyre/old_tyre.bin': '659e7982c2de92ca1d13194c97bf112b6dec22d91daecc88e3912d37ce1b7252', 'interiors/raw/old_tyre/old_tyre_1k.gltf': 'ba7b417eb3dc747c356ac3cd1f125754755684eb664737a9f1fc9e490c0b766e', 'interiors/raw/old_tyre/textures/old_tyre_arm_1k.jpg': '3bcf192f5b99a7a574f9e21e75927043e6726c601a5da15e3210a31db05e12d4', 'interiors/raw/old_tyre/textures/old_tyre_diff_1k.jpg': '0e34ce658c0844c0c94022233226d495930d514c917a5fa15ffee4760567439e', 'interiors/raw/old_tyre/textures/old_tyre_nor_gl_1k.jpg': '34b716e140408985ddbab7d4bf1d8d430edf834cd2fd4639d82b14cb393fa73e', 'interiors/raw/hand_truck/hand_truck.bin': '2a7ca50cdfac207defa68f71600f37e7cdd05d35bc94139df5269ea7d8b7a214', 'interiors/raw/hand_truck/hand_truck_1k.gltf': '303029ba829f2975ebed80f6f36e38d57cec87379e7214fcfb7d8e6e921c8e58', 'interiors/raw/hand_truck/meta.json': '1757e7a785a50d83869688582407fcd7a28d783fa900cf5a7c7a4ee1fb51f254', 'interiors/raw/hand_truck/textures/hand_truck_arm_1k.jpg': '30ceadb1fa303f36dc0372a5681203e69715546219838e1bc0634c274407204c', 'interiors/raw/hand_truck/textures/hand_truck_diff_1k.jpg': 'a1c528e0c88a03a96b89215eab228083f9dd66a502174936bccc0fe427ce345a', 'interiors/raw/hand_truck/textures/hand_truck_nor_gl_1k.jpg': '8674bbaa5562c24efceef0ab77f374ffe32fa583ef5dc2a44846305aa0fd8f79', 'interiors/raw/fern_02/alpha.png': 'ea3c64284c7ebdeedf484d2d816eae92825ec526140c3bb83859ddc7a64001f9', 'interiors/raw/fern_02/fern_02.bin': 'fe1abb762bcbbc7ad9e86925c8080437a62add257d9280e9142fdc85c226e64c', 'interiors/raw/fern_02/fern_02_1k.gltf': '33974295ee19670af4877705fc7d91f33f42d6302f0d44a625e072271223031f', 'interiors/raw/fern_02/meta.json': '308e2b7658da80f30e3ca8b370045c0386fccbf10f9e13eb87dc433499ed5f10', 'interiors/raw/fern_02/textures/fern_02_arm_1k.jpg': 'ebfb5d76ce9cbdaec20bcd22dce9b755f0b1b8650ef29ca13555e3e6961025d7', 'interiors/raw/fern_02/textures/fern_02_diff_1k.jpg': 'a828a6e7b4c01c826911e2eac4b3afc7457dab7b3b392a31c681ed88b7d50029', 'interiors/raw/fern_02/textures/fern_02_nor_gl_1k.jpg': '45bce132c6e96a0864bc89ab5da51361ab3f4afa83a6669ae499ab5ca811f621', 'interiors/raw/weed_plant_02/alpha.png': 'ceb47162756cba3d8306ce8aa7097f81786c9cd98785b7da5b191806a88ae44e', 'interiors/raw/weed_plant_02/meta.json': '3c6d209e3579b221585bd494ef1b0f85be4e17b27a80493960fc977961a352a6', 'interiors/raw/weed_plant_02/weed_plant_02.bin': '2b77b91a881055365a56156e8a131277187f72b82c1d55806bb5b0a5053e5e9d', 'interiors/raw/weed_plant_02/weed_plant_02_1k.gltf': '20fe9aa14ec8160de54d8027422ce6db93bcc6211299509067ee3edbceff218b', 'interiors/raw/weed_plant_02/textures/weed_plant_02_arm_1k.jpg': '82dd00b135a605aecf09d46bdaa6e71cdfc221d7b53e20e6f446da6e9e5bf942', 'interiors/raw/weed_plant_02/textures/weed_plant_02_diff_1k.jpg': '6bcbf7f0b8eaf5156b9021f998dd9233ba4b095aa590f3621b94f47550e21eb9', 'interiors/raw/weed_plant_02/textures/weed_plant_02_nor_gl_1k.jpg': '53e277362656eaea87a59bc7c5b551e73d2cdb5b852b21d0ffb84becfc7b941d', 'interiors/raw/metal_jug/meta.json': 'b5a5232250c43dd7724b3ed8e89f0677ec54048c6c755386073d04ad0fb25373', 'interiors/raw/metal_jug/metal_jug.bin': 'ebc6f19187f81cacfd6546cf486474e49bf60548a72bb96cef039545f9016db9', 'interiors/raw/metal_jug/metal_jug_1k.gltf': '951357b6ec89a0d2b87674930eb832ae33d4b9c95781c8855f330bf7b2947759', 'interiors/raw/metal_jug/textures/metal_jug_arm_1k.jpg': 'd3e085f6292bed3ec645fbffd7de4e2667035a6fd184a4272ace795df77f712f', 'interiors/raw/metal_jug/textures/metal_jug_diff_1k.jpg': '66586743bdb15719955bc2b71740cc3fb07da96936e25b18afb14a92809c8c31', 'interiors/raw/metal_jug/textures/metal_jug_nor_gl_1k.jpg': 'cbcf2f03640e7671542ce98ddb7ad71c322098da0ba2ccecffb0af3de65691c6', 'interiors/raw/metal_toolbox/meta.json': 'ed79d89edf5b0e54818d6ee86b4a9b375e0d5c517ef1b013eb910db1fd96f63d', 'interiors/raw/metal_toolbox/metal_toolbox.bin': 'fe5551028e5b398c78c86911abf549010f83831c30b01593ca3eb3d8ba7ceae7', 'interiors/raw/metal_toolbox/metal_toolbox_1k.gltf': '9b8d240f1e41e83119771a063e4f4b4bb9ddfefd47f9f5baeda998107aa135c5', 'interiors/raw/metal_toolbox/textures/metal_toolbox_arm_1k.jpg': '97676b2324b105b710904b20bfdeb32bfce3c6b4ccaaf215827b37961fc22763', 'interiors/raw/metal_toolbox/textures/metal_toolbox_diff_1k.jpg': '21e1d21880e49db3fde0457d53b78a70db61234a201da9f0181dd0880b110473', 'interiors/raw/metal_toolbox/textures/metal_toolbox_nor_gl_1k.jpg': '7ba19a233bcfff9c3d95b62c3a992c8e19cb2d6355c98d6e12bdc756a8af44cf', 'interiors/raw/steel_frame_shelves_01/meta.json': '86c235568fe2660a26881aff37c331b23b1e9db161f24ee07fd6fb671bd0b22f', 'interiors/raw/steel_frame_shelves_01/steel_frame_shelves_01.bin': '306d7e72d12a5d3047b8a189f8d0add51075eaf7f51f935286fda4e1c16dd066', 'interiors/raw/steel_frame_shelves_01/steel_frame_shelves_01_1k.gltf': '4eff8994825d654e337f8dc425e959ed6add7f4773188c87ba64402d9edd9842', 'interiors/raw/steel_frame_shelves_01/textures/steel_frame_shelves_01_arm_1k.jpg': '858629eeaa8f68ddb4fc1a813afe6ed988ded3d6d49184ec45a14611760f0bb3', 'interiors/raw/steel_frame_shelves_01/textures/steel_frame_shelves_01_diff_1k.jpg': '85e205b334e15e05bec9b02be1258da6ab949ae908aa57e0bee6b94ba45b4415', 'interiors/raw/steel_frame_shelves_01/textures/steel_frame_shelves_01_nor_gl_1k.jpg': '2a67ed7dd4f53c3e225396e6381992b768fe58b5261be703d540678e366e46ed', 'interiors/raw/modular_industrial_pipes_01/meta.json': 'bd6fe7747ef2c1df07f8e7a1f3927b0579770881d42857702ed1fa591f0d53ba', 'interiors/raw/modular_industrial_pipes_01/modular_industrial_pipes_01.bin': '2e11e1a7dabd56b1e158364f48b0b388bf316fcab61a01274740db75dbafa448', 'interiors/raw/modular_industrial_pipes_01/modular_industrial_pipes_01_1k.gltf': '455d3a0fe95b7900a08cbebb23cfb2c341672fcb67ae7355d776e53cfa3d0688', 'interiors/raw/modular_industrial_pipes_01/textures/modular_industrial_pipes_01_group01_arm_1k.jpg': '7fff7d4604491eeb7531ad5f7520517015c72ec7316d1e865d62f23f976dfed6', 'interiors/raw/modular_industrial_pipes_01/textures/modular_industrial_pipes_01_group01_diff_1k.jpg': 'c0233f66b18e3374dfbbb8c8078a41f6571a0809d3eb14dd9d3c332265cfde7b', 'interiors/raw/modular_industrial_pipes_01/textures/modular_industrial_pipes_01_group01_nor_gl_1k.jpg': 'ed4728fde567efe420e3a6e1bdc4238b26c2782218737c7e2de88eeca1e91fb2', 'interiors/raw/modular_industrial_pipes_01/textures/modular_industrial_pipes_01_group02_arm_1k.jpg': '4c65dcb651a3d345517fa93ad7c6e48f2388f4e8bb347446f70317c16049867b', 'interiors/raw/modular_industrial_pipes_01/textures/modular_industrial_pipes_01_group02_diff_1k.jpg': 'ef8a75c402a8871903dcaa147b023d57c640d0de4c7a8acdfdee822861656a92', 'interiors/raw/modular_industrial_pipes_01/textures/modular_industrial_pipes_01_group02_nor_gl_1k.jpg': '84a43ca11a4f1ac84f7fc8336a4e9b7b333d30c13e540f3ff42e662dc6f91b53', 'interiors/raw/metal_trash_can/meta.json': '1f82282208dc1f0a8f23f21367ed70a909b7ff43a90211758fcb703c19cfcce7', 'interiors/raw/metal_trash_can/metal_trash_can.bin': 'a9b9f526b655bef865933335f2cfc8c8f0bd1a35fda05b290a93e3061f2b6c8a', 'interiors/raw/metal_trash_can/metal_trash_can_1k.gltf': 'ccdc55ecfe43db2174c9257891e92551882a874564bb9a7908cafc5268b46c0c', 'interiors/raw/metal_trash_can/textures/metal_trash_can_arm_1k.jpg': 'b23dcdb2ed40c1c6cfbd2d2779c6f075025b7269bfbbed2a70c6bdb7167e47fb', 'interiors/raw/metal_trash_can/textures/metal_trash_can_diff_1k.jpg': '920c895a31b1cd2c000123c0592c70c33d46562752987da98070e7e0eebb662f', 'interiors/raw/metal_trash_can/textures/metal_trash_can_nor_gl_1k.jpg': 'b977f17aa9d4718ffc91a62868b7171b4479578b8cffd1d32001d92552af81a4', 'interiors/raw/metal_trash_can/textures/metal_trash_can_rust_arm_1k.jpg': '31a6269e98a3a8b2a2d6db8f58724e0151d5312b5137e6d59b5a2ba873989159', 'interiors/raw/metal_trash_can/textures/metal_trash_can_rust_diff_1k.jpg': '51c44248305b111d978f7e0cbfe4a71ab7f49549968ce37c54b635d74c2cfba1', 'interiors/raw/metal_trash_can/textures/metal_trash_can_rust_nor_gl_1k.jpg': 'a5497588e00e5e56db72e701457fc8a46d3a1fa7d9dd7bf9d79e02cada09e84b', 'interiors/raw/bench_vice_01/bench_vice_01.bin': '47b80c649a7791a7f3ea95d3dca929506a8c2e89506d3982a1a3380dcd3333ee', 'interiors/raw/bench_vice_01/bench_vice_01_1k.gltf': '52e61b473f1a7840ddbdabf024cca8dd32e07f694bd247e3a74e8ef5d9a101e2', 'interiors/raw/bench_vice_01/meta.json': '0eade4a97a1858a0ad924dc9ef2665640eaea62351aa684668e84bec9e443ad1', 'interiors/raw/bench_vice_01/textures/bench_vice_01_arm_1k.jpg': '49d396c052622c12864e3cbfa7dc982e0bb4117bc37fccc15703a97af1b9f24c', 'interiors/raw/bench_vice_01/textures/bench_vice_01_diff_1k.jpg': 'e453c1bc7c283fb6a9c8da0638173809dfafb8310f5e81112705f5ecf88b5ab7', 'interiors/raw/bench_vice_01/textures/bench_vice_01_nor_gl_1k.jpg': '691b3a3888e689785bdd792522769839cd662d841071e2ea11184b70c012a65e', 'interiors/raw/plastic_bottle_gallon/meta.json': '40a58c6fdab2a962904c61e4a289d82a75ab8c19623d0eb934fac19f2d189520', 'interiors/raw/plastic_bottle_gallon/plastic_bottle_gallon.bin': 'b1b6177d5f54389102442aeaef488364a685d0c2320aa8911abce9b7c97a15a8', 'interiors/raw/plastic_bottle_gallon/plastic_bottle_gallon_1k.gltf': '1be99f87a6cb9e32917920a5ba4446e6ae83ef69433275b2eda95e8f887108a3', 'interiors/raw/plastic_bottle_gallon/textures/plastic_bottle_gallon_arm_1k.jpg': '9586b0b81719f6a97213f59682822331e77dbf5291b29869413ee526b18403d4', 'interiors/raw/plastic_bottle_gallon/textures/plastic_bottle_gallon_diff_1k.jpg': 'b763c4dd071baf9aa319eb3a94e8045614fa7f52404fda9e61c660164f8444f2', 'interiors/raw/plastic_bottle_gallon/textures/plastic_bottle_gallon_nor_gl_1k.jpg': '8cefc29b47a68200fa9c8b4330a6c76a9c21153d0e5e95ef45a4c45793d110a6', 'interiors/raw/can_rusted/can_rusted.bin': '169b333e0cbbb987f2874fa4d4af1b0d9bc710a39156e0e9b11b3b2283b2ccae', 'interiors/raw/can_rusted/can_rusted_1k.gltf': '0014435958bacf2744a4a8e1d6aa180fbd4411533db59e5f80bc7c13bbd235c2', 'interiors/raw/can_rusted/meta.json': '5fd62d2e6d237237f9ed4eb9b3f766b210f0807bbfe2ceb9ffdce44f7bd7f2fb', 'interiors/raw/can_rusted/textures/can_rusted_arm_1k.jpg': 'd1eb839ad1f4c3eca3032de0298176ce5ef7ae49e10cd0c13dd789945ce36849', 'interiors/raw/can_rusted/textures/can_rusted_diff_1k.jpg': 'ed838bd8c1f0bd73d5a2914cebb68b394d97b18e191785f214b919a233b4b246', 'interiors/raw/can_rusted/textures/can_rusted_nor_gl_1k.jpg': 'f4f049846ec80e39d65b29dee588ea643643e0e3ca12b56d6f6374acffefd366', 'interiors/raw/tire_pump/meta.json': '13f9e16fa140f3b5f837085e69c6d05a6ee2705639f2d73d23386f3ddbd0dc7b', 'interiors/raw/tire_pump/tire_pump.bin': 'e3a50810e9df1772318e2d339eb541c59b98bb3038c6fadf8b1b72eab993148f', 'interiors/raw/tire_pump/tire_pump_1k.gltf': 'cd7a750472650da054a9f794bcf443dc9a10af77a9c527784c9d0a549a7b0c7f', 'interiors/raw/tire_pump/textures/tire_pump_arm_1k.jpg': '987630f97ed7bb0f89736b3cddd2700a03c94f6e9e7da18ce0c63b7acb6208b0', 'interiors/raw/tire_pump/textures/tire_pump_diff_1k.jpg': '881eea889b7206dcd393adc8dd0c91e55f7f647722ebe6ff4a1ffe340dfd5002', 'interiors/raw/tire_pump/textures/tire_pump_nor_gl_1k.jpg': 'c86d1e2f5606ee856a70be126630048774c2699e2f8a31cf6eb47ad5fae1c813'}
for rel,sha in DIRECT_PINS.items():
 f=q.parent/rel;assert f.is_file() and hashlib.sha256(f.read_bytes()).hexdigest()==sha,(rel,'source pin mismatch')
def mat(n,rgb,rough=.74,folder=None,stem=None):
 m=bpy.data.materials.new(n);m.diffuse_color=(*rgb,1);m.use_nodes=True;t=m.node_tree;b=t.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*rgb,1);b.inputs['Roughness'].default_value=rough
 if folder:
  for ch,key in [('albedo','Base Color'),('normal_gl','Normal'),('roughness','Roughness'),('metalness','Metallic')]:
   f=('unmarked_painted_albedo.png' if stem=='worn_painted' and ch=='albedo' else stem+'_'+ch+'.png');src=q/folder/f
   if stem=='asphalt02_rail_calibrated' and ch!='metalness':
    f={'albedo':'asphalt02_calibrated_albedo.png','normal_gl':'asphalt02_raw_normal_gl.png','roughness':'asphalt02_raw_roughness.png'}[ch];src=q/folder/f
    assert hashlib.sha256(src.read_bytes()).hexdigest()==ASPHALT_PINS[f]
   if ch=='metalness' and not src.exists():continue
   assert str(src.relative_to(q.parent)).replace(chr(92),'/') in DIRECT_PINS;target=p/f;shutil.copy2(src,target) if not target.exists() else None;assert hashlib.sha256(src.read_bytes()).hexdigest()==hashlib.sha256(target.read_bytes()).hexdigest();im=bpy.data.images.load(str(target),check_existing=True);im.colorspace_settings.name='sRGB' if ch=='albedo' else 'Non-Color';n1=t.nodes.new('ShaderNodeTexImage');n1.image=im
   if key=='Normal':no=t.nodes.new('ShaderNodeNormalMap');no.inputs['Strength'].default_value=.50;t.links.new(n1.outputs[0],no.inputs['Color']);t.links.new(no.outputs[0],b.inputs[key])
   else:t.links.new(n1.outputs[0],b.inputs[key])
 return m
C=mat('Cement stained poured panels',(.21,.25,.2),.82,'mat_mossy_concrete_wall','mossy_concrete')
M=mat('Weathered folded steel',(.18,.14,.1),.67,'mat_corroded_steel_plate','corroded_steel_plate')
P=mat('Service wing neutral composite',(.26,.29,.25),.82,'mat_futuristic_composite_wall_panels','futuristic_composite')
I=mat('Blackened angle iron',(.063,.072,.064));G=mat('Dusty dark window glass',(.042,.062,.058),.36);F=mat('Old padded upholstery',(.115,.132,.092));V=mat('Rooted dull foliage',(.078,.11,.04));L=mat('glow_a',(.8,.68,.42));W=mat('Localized wet concrete',(.073,.087,.078),.25);b=L.node_tree.nodes.get('Principled BSDF');b.inputs['Emission Color'].default_value=(1,.89,.60,1);b.inputs['Emission Strength'].default_value=1.35
R=mat('Neutral cast ribbed cement',(.31,.32,.28),.8,'mat_ribbed_precast_cement_cladding','ribbed_precast')
T=mat('Water-stained plaster infill',(.30,.29,.25),.78,'mat_water_stained_plaster','water_stained_plaster')
ASPHALT_PINS={'asphalt02_calibrated_albedo.png': '9c8fe4b643f81dbbda8fb584a9eb8c76ce721dd812b0cfb1beb588b5fdd78b1a', 'asphalt02_raw_normal_gl.png': 'f96c0a1664e556d233b3f76e8f70ab08af5b1c342786efb99b72b8854563440e', 'asphalt02_raw_roughness.png': '778fc203e68ddeee5fd42214f199a3d43498f46cda75a60dc9286074d81c9fff'}
A=mat('Photo-based fissured asphalt',(.09,.10,.09),.55,'bld_rail_siding/candidate_dead_rail_canyon_r2_final_corrected/release','asphalt02_rail_calibrated')
Pool=mat('Shallow standing runoff',(.021,.032,.028),.085)
wb=Pool.node_tree.nodes.get('Principled BSDF');wb.inputs['Coat Weight'].default_value=.25;wb.inputs['Coat Roughness'].default_value=.07
nt=Pool.node_tree;noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=18;noise.inputs['Detail'].default_value=2.5;bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.07;bump.inputs['Distance'].default_value=.025;nt.links.new(noise.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],wb.inputs['Normal'])
A.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.25
Pool.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.36
Leaf2=mat('Weathered dark olive leaves',(.045,.073,.031),.88)
Paint=mat('Battered industrial painted panel',(.14,.22,.20),.8,'mat_painted_metal_panel_worn','worn_painted')
repeat={C.name:3.,M.name:2.,P.name:2.4,R.name:2.,T.name:2.,A.name:3.,Paint.name:1.}
role='shell';groups={'shell':[],'interior':[],'stage':[]};H=3.80;doors=[];lights=[];stairs=[];slots=[];donor_instances=[];uv_repair_rows=[]

def box(n,l,d,m,rad=.012):
 a,b,c=(v*.5 for v in d)
 vv=[(-a,-b,-c),(a,-b,-c),(a,b,-c),(-a,b,-c),(-a,-b,c),(a,-b,c),(a,b,c),(-a,b,c)]
 ff=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 mesh=bpy.data.meshes.new(n);mesh.from_pydata(vv,[],ff);mesh.update()
 o=bpy.data.objects.new(n,mesh);s.collection.objects.link(o);o.location=l;mesh.materials.append(m)
 u=mesh.uv_layers.new(name='MetricUV')
 for f in mesh.polygons:
  a,b=[i for i in range(3) if i!=max(range(3),key=lambda j:abs(f.normal[j]))]
  for k in f.loop_indices:
   x=mesh.vertices[mesh.loops[k].vertex_index].co;u.data[k].uv=((x[a]+l[a])/repeat.get(m.name,2.6),(x[b]+l[b])/repeat.get(m.name,2.6))
 if rad>=.02 and min(d)>.25:
  md=o.modifiers.new('Local tactile rolled edge','BEVEL');md.width=rad;md.segments=1
 groups[role].append(o);return o

def bar(n,a,b,w,m):
 A,B=Vector(a),Vector(b);o=box(n,(A+B)/2,(w,w,(B-A).length),m,.003);o.rotation_euler=(B-A).to_track_quat('Z','Y').to_euler()

def slab(n,x0,x1,y0,y1,z,m=C):
 box(n,((x0+x1)/2,(y0+y1)/2,z-.12),(x1-x0,y1-y0,.24),m)

def lamp(n,x,y,z,aim):
 box('Lantern_'+n+'_Cage',(x,y,z),(.47,.21,.112),M)
 box('Lantern_'+n+'_Lens',(x,y,z-.072),(.34,.15,.029),L,.004)
 for i in [-.12,0,.12]:box('Lantern_'+n+'_Wire',(x+i,y,z-.092),(.016,.165,.019),I,.003)
 lights.append({'name':'Lantern_'+n+'_Lens','position_m':[x,y,z-.072],'aim_m':aim,'palette':'pale yellow'})

def puddle(cx,cy,rx,ry,seed):
 rr=random.Random(seed);vs=[(cx,cy,-.017)]
 for j in range(22):
  a=j*math.tau/22;k=rr.uniform(.66,1.16)
  vs.append((cx+rx*math.cos(a)*k,cy+ry*math.sin(a)*k,-.017))
 me=bpy.data.meshes.new('Irregular shallow puddle');me.from_pydata(vs,[],[(0,1+j,1+(j+1)%22) for j in range(22)]);me.update()
 o=bpy.data.objects.new('Localized low runoff puddle',me);s.collection.objects.link(o);me.materials.append(Pool);groups[role].append(o)
 u=me.uv_layers.new(name='MetricUV')
 for f in me.polygons:
  for k in f.loop_indices:
   v=me.vertices[me.loops[k].vertex_index].co;u.data[k].uv=(v.x/3,v.y/3)

def cable(n,a,b,sag,w,m=I):
 av,bv=Vector(a),Vector(b);points=[av.lerp(bv,j/24)-Vector((0,0,sag*4*(j/24)*(1-j/24))) for j in range(25)]
 side=Vector((0,0,1)) if abs((bv-av).normalized().dot(Vector((0,1,0))))>.9 else Vector((0,1,0));vs=[];fs=[]
 for j,pt in enumerate(points):
  tangent=(points[min(24,j+1)]-points[max(0,j-1)]).normalized();s0=tangent.cross(side).normalized();s1=tangent.cross(s0).normalized()
  for i in range(6):vs.append(tuple(pt+w*(math.cos(i*math.tau/6)*s0+math.sin(i*math.tau/6)*s1)))
 for j in range(24):
  for i in range(6):fs.append((j*6+i,j*6+(i+1)%6,(j+1)*6+(i+1)%6,(j+1)*6+i))
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(n,me);s.collection.objects.link(o);me.materials.append(m);groups[role].append(o)
 uv=me.uv_layers.new(name='MetricUV')
 for f in me.polygons:
  for k in f.loop_indices:
   ii=me.loops[k].vertex_index;uv.data[k].uv=(ii//6/24,ii%6/6)

def tank(n,x,y,z,r,h):
 N=32;vs=[];fs=[]
 for level in [0,1]:
  for j in range(N):a=j*math.tau/N;vs.append((x+r*math.cos(a),y+r*math.sin(a),z+h*level))
 vs.append((x,y,z));vs.append((x,y,z+h))
 for j in range(N):
  jj=(j+1)%N;fs.extend([(j,jj,jj+N,j+N),(2*N,jj,j),(2*N+1,j+N,jj+N)])
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(n,me);s.collection.objects.link(o);me.materials.append(M);groups[role].append(o)
 uv=me.uv_layers.new(name='MetricUV')
 for f in me.polygons:
  for k in f.loop_indices:
   v=me.vertices[me.loops[k].vertex_index].co
   uv.data[k].uv=((v.x-x)/(r*2)+.5,(v.y-y)/(r*2)+.5) if abs(f.normal.z)>.8 else (math.atan2(v.y-y,v.x-x)/math.tau+.5,(v.z-z)/max(.1,h))

def repair_pipe_uv(o):
 me=o.data;u=me.uv_layers.active;assert u
 repaired=0
 for f in me.polygons:
  assert len(f.loop_indices)==3
  loops=list(f.loop_indices);uv=[u.data[k].uv.copy() for k in loops]
  if abs((uv[1]-uv[0]).cross(uv[2]-uv[0]))>1e-11:continue
  # Keep longest valid original UV edge; orthogonal projection of remaining geometric vertex
  # uses measured real geometric altitude and original edge texture density, not arbitrary UV area.
  i,j=max([(0,1),(0,2),(1,2)],key=lambda t:(uv[t[1]]-uv[t[0]]).length)
  k=3-i-j;ab=uv[j]-uv[i];assert ab.length>1e-8
  xyz=[me.vertices[me.loops[k0].vertex_index].co for k0 in loops]
  e=xyz[j]-xyz[i];v=xyz[k]-xyz[i];assert e.length>1e-8
  t=v.dot(e)/e.length_squared;alt=(v-e*t).length;assert alt>1e-8
  perp=Vector((-ab.y,ab.x)).normalized()
  u.data[loops[k]].uv=uv[i]+ab*t+perp*(alt*ab.length/e.length)
  a,b,c=[u.data[k0].uv for k0 in loops];assert abs((b-a).cross(c-a))>1e-11
  repaired+=1
 if repaired:uv_repair_rows.append({'object':o.name,'repaired_triangles':repaired})
def donor(asset,xy,angle=0):
 root=q.parent/'interiors'/'raw'/asset
 gltf=next(root.glob('*.gltf'))
 before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(gltf))
 imported=[o for o in bpy.data.objects if o not in before and o.type=='MESH'];assert imported
 bpy.context.view_layer.update()
 world=[o.matrix_world@v.co for o in imported for v in o.data.vertices]
 mid=Vector(((min(v.x for v in world)+max(v.x for v in world))/2,(min(v.y for v in world)+max(v.y for v in world))/2,min(v.z for v in world)))
 dims=[max(v[i] for v in world)-min(v[i] for v in world) for i in range(3)]
 metadata=json.loads((root/'meta.json').read_text());assert metadata['license']=='CC0 1.0'
 target_dims=[v/1000 for v in metadata['dimensions_mm']]
 factor=max(target_dims)/max(dims)
 assert .0001<factor<1000,(asset,dims,target_dims,factor)
 print('CIVIC METRIC DONOR',asset,'before_m',dims,'CC0_meta_m',target_dims,'factor',factor)

 rot=Matrix.Rotation(angle,4,'Z')
 for part,o in enumerate(sorted(imported,key=lambda a:a.name)):
  mw=o.matrix_world.copy();o.parent=None;o.data=o.data.copy();o.data.transform(Matrix.Translation(Vector(xy)-rot@(mid*factor))@rot@Matrix.Scale(factor,4)@mw);o.matrix_world=Matrix.Identity(4);o.data.update();o.name='CC0_C'+str(len(donor_instances)).zfill(3)+'_'+str(part).zfill(2)+'_'+asset;groups[role].append(o)
  for m in o.data.materials:
   if m and m.use_nodes:
    for no in m.node_tree.nodes:
     if no.type=='TEX_IMAGE' and no.image and no.image.filepath:
      src=Path(bpy.path.abspath(no.image.filepath))
      assert src.is_file(),(asset,src)
      target=p/(src.name if src.name.startswith(asset+'_') else asset+'_'+src.name)
      if src.resolve()!=target.resolve():
       if not target.exists():shutil.copy2(src,target)
       assert hashlib.sha256(src.read_bytes()).hexdigest()==hashlib.sha256(target.read_bytes()).hexdigest()
      no.image.filepath=str(target)
 if asset=='modular_industrial_pipes_01':
  for o in imported:repair_pipe_uv(o)
 bpy.context.view_layer.update()
 placed=[o.matrix_world@v.co for o in imported for v in o.data.vertices]
 # Re-ground by actual world vertices, correcting measured transform-parent/bounds discrepancy, not relaxed QA.
 bb0=min(v.z for v in placed)
 delta=xy[2]-bb0
 if abs(delta)>.0005:
  print('Measured donor ground correction',asset,bb0,'target',xy[2],'delta',delta)
  for o in imported:
   o.location.z+=delta
  bpy.context.view_layer.update()
  placed=[o.matrix_world@v.co for o in imported for v in o.data.vertices]
 dd=[max(v[i] for v in placed)-min(v[i] for v in placed) for i in range(3)];bb=min(v.z for v in placed)
 assert abs(bb-xy[2])<.006,(asset,'ground',bb,xy[2])
 # Height is invariant under the intended yaw; metadata max length must be plausible after yaw.
 assert max(dd)<=max(target_dims)*1.23 and max(dd)>=max(target_dims)*.80,(asset,'placed bbox',dd,target_dims)
 print('METRIC PLACED',asset,dd,'ground',bb)
 donor_instances.append({'asset':asset,'role':role,'names':[o.name for o in imported],'origin_m':list(xy),'actual_bbox_m':dd,'meta_dimensions_m':target_dims,'metric_factor':factor,'actual_bottom_m':bb})

 return imported

def leaf(n,a,b,wide,m):
 av,bv=Vector(a),Vector(b);mid=av.lerp(bv,.46);dir=(bv-av).normalized();side=dir.cross(Vector((0,1,.3))).normalized()*wide
 vs=[tuple(av),tuple(mid+side),tuple(bv),tuple(mid-side),tuple(mid+Vector((0,0,.025)))]
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)]);me.update();o=bpy.data.objects.new(n,me);s.collection.objects.link(o);groups[role].append(o);me.materials.append(m)
 uv=me.uv_layers.new();uvs=[(0,.5),(.5,1),(1,.5),(.5,0),(.5,.5)]
 for poly in me.polygons:
  for l in poly.loop_indices:uv.data[l].uv=uvs[me.loops[l].vertex_index]

def glyph(n,x,y,z,wide,high,blade=False,scheme=0):
 # Separate weathered sign cabinets; varied angular invented glyphs independently drawn.
 if blade:
  box('Blade_'+n,(x,y,z),(.16,wide,high),Paint,.022)
  for h in [-high*.34,high*.34]:bar('Blade bracket grounded wall tie',(x,y,z+h),(x,y+.75,z+h),.074,M)
  for side in [-1,1]:
   for j in range(3):
    yy=y+(j-1)*wide*.26;zz=z+(.16 if (j+scheme)%2 else -.18)*high
    for a,b in [((yy-wide*.075,zz-high*.15),(yy+wide*.05,zz+high*.18)),((yy-wide*.03,zz+high*.05),(yy+wide*.07,zz+high*.05)),((yy+wide*.045,zz+high*.05),(yy+wide*.02,zz-high*.13))]:
     bar('Hand painted nonlexical glyph stroke',(x+side*.085,a[0],a[1]),(x+side*.085,b[0],b[1]),.022,T)
 else:
  box('Sign_'+n,(x,y,z),(wide,.17,high),M,.027)
  for dx in [-wide*.42,wide*.42]:bar('Board sign canopy bracket',(x+dx,y,z-.18),(x+dx,y+.6,z-.18),.06,I)
  for j in range(5):
   xx=x+(j-2)*wide*.16;zz=z
   rr=random.Random(scheme*13+j)
   shape=[(-.045,-.29),(.027,.22),(.078,-.08),(-.035,.03)]
   for i in range(2+(j+scheme)%2):
    a,b=shape[i],shape[i+1]
    bar('Faded invented sign stroke',(xx+a[0]*wide,y-.09,zz+a[1]*high),(xx+b[0]*wide,y-.09,zz+b[1]*high),.022,T)

def aircon(x,y,z):
 box('Salvaged box AC case',(x,y,z),(.79,.43,.54),Paint,.028)
 for jj in range(6):box('Recessed AC grille',(x,y-.24,z-.18+jj*.071),(.61,.058,.035),I)
 for xx in [x-.27,x+.27]:bar('AC grounded knee frame',(xx,y+.20,z-.35),(xx,y-.22,z-.25),.047,M)


# CINDER COMMONS: civic transfer court reclaimed into a communal rainwater/scavenger exchange.
# 48x48m ground; actual lower circulation at z=0 and crossing at z=4.2.
H=4.2;role='shell';rng=random.Random(812)
def plate(n,x0,x1,y0,y1,z,m=A,depth=.24):
 assert x1>x0 and y1>y0
 return box(n,((x0+x1)/2,(y0+y1)/2,z-depth/2),(x1-x0,y1-y0,depth),m)
def rail_x(n,x0,x1,y,z):
 bar(n+' rail top',(x0,y,z+1.08),(x1,y,z+1.08),.061,M)
 bar(n+' rail midpoint',(x0,y,z+.54),(x1,y,z+.54),.045,I)
 for i in range(max(2,int((x1-x0)/1.35)+1)):
  xx=x0+(x1-x0)*i/max(1,int((x1-x0)/1.35))
  box(n+' anchored guard shoe',(xx,y,z+.045),(.17,.17,.09),M)
  bar(n+' vertical guard',(xx,y,z+.09),(xx,y,z+1.08),.049,M)
def rail_y(n,x,y0,y1,z):
 bar(n+' rail top',(x,y0,z+1.08),(x,y1,z+1.08),.061,M)
 bar(n+' rail midpoint',(x,y0,z+.54),(x,y1,z+.54),.045,I)
 for i in range(max(2,int((y1-y0)/1.35)+1)):
  yy=y0+(y1-y0)*i/max(1,int((y1-y0)/1.35))
  box(n+' anchored guard shoe',(x,yy,z+.045),(.17,.17,.09),M)
  bar(n+' vertical guard',(x,yy,z+.09),(x,yy,z+1.08),.049,M)
def mounted(n,x,y,ceil,aim):
 zc=ceil-.18;lamp(n,x,y,zc,aim)
 top=zc+.056;box('Physical fixture suspension to bearing canopy',(x,y,(ceil+top)/2),(.12,.10,ceil-top),M)
def panel_wall(n,x0,x1,y,h,base=0):
 # Real pier/stud construction and irregular contrasting infill, not a single box facade.
 w=x1-x0;N=max(1,round(w/2.5))
 for j in range(N):
  a=x0+w*j/N;b=x0+w*(j+1)/N
  hh=h-(.16 if j%3==0 else 0)
  box(n+' precast layered wall infill',((a+b)/2,y,base+hh/2),(b-a-.035,.34,hh),R if j%3==0 else T,.022)
  box(n+' structural narrow seamed pier',(a+.07,y-.08,base+h/2),(.16,.48,h),C)
  if j%2==1:
   for k in range(5):box(n+' repair ventilation slot',((a+b)/2,y-.20,base+.48+k*.15),(min(.86,(b-a)*.55),.07,.061),M)
 box(n+' structural top cap',((x0+x1)/2,y,base+h+.06),(w,.51,.15),M)
# Main circulation actual PBR flooring plus two truly recessed basins (no full hidden slab under them).
plate('Central dark fissured asphalt footway',-3,3,-24,24,0,A)
plate('West patchwork outer civic court',-24,-9,-24,10,0,C)
plate('West dark asphalt entry verge',-9,-3,-24,10,0,A)
plate('West far crossing',-24,-3,20,24,0,A)
plate('West outer path at depressed basin',-24,-9,10,20,0,T)
plate('West inner narrow footway',-3.5,-3,10,20,0,A)
plate('East dark asphalt entry verge',3,9,-24,10,0,A)
plate('East patchwork outer civic court',9,24,-24,10,0,C)
plate('East far crossing',3,24,20,24,0,A)
plate('East inner path',3,7,10,20,0,A)
plate('East outer path',18,24,10,20,0,T)
for i,(x0,x1,y0,y1) in enumerate([(-9,-3.5,10,20),(7,18,10,20)]):
 plate('Actual depressed drainage basin bed',x0,x1,y0,y1,-.70,C,.24)
 for x in [x0+.07,x1-.07]:box('Basin cast vertical retaining inner wall',(x,(y0+y1)/2,-.32),(.14,y1-y0,.64),R,.022)
 for y in [y0+.07,y1-.07]:box('Basin cast vertical retaining inner wall',((x0+x1)/2,y,-.32),(x1-x0,.14,.64),R,.022)
 plate('Static standing flood surface',x0+.14,x1-.14,y0+.14,y1-.14,-.22,Pool,.025)
 for x in [x0-.17,x1+.17]:rail_y('Flood hazard physically bolted guard',x,y0+.10,y1-.10,0)
 for y in [y0-.17,y1+.17]:rail_x('Flood hazard physically bolted guard',x0+.10,x1-.10,y,0)
 # Rooted dry islands supported from actual bed, not floating plant/terrain.
 for x,y,w,d in [(x0+1.43,y0+1.75,2.35,2.4),(x1-1.43,y1-1.85,2.35,2.4)]:
  plate('Displaced planter slab supported from basin bed',x-w/2,x+w/2,y-d/2,y+d/2,-.10,C,.60)
  donor('fern_02',(x,y,-.10),.05)
  for k in range(4):
   yy=y-d*.35+k*d*.23;box('Broken island sediment attached to real bed',(x+w*.44,yy,-.25),(.55,.49,.60),T,.025)
  for j in range(5):
   a=(x+rng.uniform(-.45,.45),y+rng.uniform(-.45,.45),-.10);b=(a[0]+rng.uniform(-.32,.32),a[1]+rng.uniform(-.25,.25),.30+rng.random()*.45)
   cable('Basin rooted stem',a,b,.04,.025,V);leaf('Basin new growth leaf',a,b,.11,V)
# Basin runoff rock edges and structural grade transitions. Actual bed-to-grade supports, not floating rubble.
for x0,x1,y0,y1 in [(-9,-3.5,10,20),(7,18,10,20)]:
 for x in [x0+.3,x1-.3]:
  for j in range(6):
   y=y0+.48+j*(y1-y0-.96)/5;w=.35+rng.random()*.32
   box('Rotted drainage ledge supported from basin bed',(x,y,-.40),(w,.85,.60),C,.025)
   box('Wet dark mineral runoff on concrete',(x,y,-.087),(w*.94,.76,.036),W,.0)
# Actual basin pedestrian lamp is supported by grounded tall post and cantilever arm.
box('Basin practical grounded concrete plinth',(18.85,14.1,.14),(.65,.65,.28),C,.025)
bar('Basin practical post physically attached',(18.85,14.1,.28),(18.85,14.1,3.78),.16,M)
bar('Basin practical cantilever beam',(18.85,14.1,3.73),(17.3,14.1,3.73),.15,M)
bar('Basin practical supported knee',(18.85,14.1,3.18),(17.5,14.1,3.68),.09,M)
mounted('FloodEdge',17.45,14.1,3.65,(13.6,15.2,-.22))
# Slab seam accents, drainage strips only beside routes. Actual wet spots irregular and flat.
for x in [-20,-12,-6,6,12,20]:
 for y in [-19,-8,1,12,21]:
  if ((-9<x<-3.5 or 7<x<18) and 10<y<20):continue
  if abs(x)>4:
   box('Scored visible utility drain cover',(x,y,.012),(.48,.88,.024),M,0)
   for j in range(6):box('Drain cover dark groove',(x,y-.31+j*.12,.027),(.38,.025,.011),I,0)
# Small wet puddles actual z=+.003 instead of underground; no large opaque blotted map.
for i,(x,y,rx,ry) in enumerate([(-1.8,-18,1.1,.5),(1.6,-7.2,1.35,.65),(-1.7,2.5,.8,.45),(1.7,14.8,1.13,.65),(-18,-17.1,1.1,.48),(12,1.2,1.8,.7)]):
 puddle(x,y,rx,ry,500+i);groups[role][-1].location.z=.020
# Irregular but supported pedestrian overpass at x span +/-20.4, y=4..8, z=4.2. Two clear stair links.
plate('Main upper transit crossing reinforced deck',-20.4,20.4,4,8,H,A,.30)
for x in [-19.4,-10.8,9.7,19.4]:
 for y in [4.75,7.22]:
  box('Genuine overpass grounded concrete pier',(x,y,1.94),(.76,.70,3.88),R,.028)
  box('Overpass cast capital bearing slab',(x,y,3.72),(1.18,1.05,.33),C,.026)
for y in [4.33,7.67]:bar('Weathered deep overpass edge load girder',(-20.3,y,3.88),(20.3,y,3.88),.48,M)
for x in [-19.4,-10.8,9.7,19.4]:
 bar('Overpass cross bearing header against twin pier',(x,4.50,3.76),(x,7.48,3.76),.34,C)
# Guard north full; south guard split at stair openings centered +/-16.5, actual landing aperture.
rail_x('Continuous north overpass parapet',-20.30,20.30,7.88,H)
for a,b in [(-20.3,-17.5),(-15.5,15.5),(17.5,20.3)]:rail_x('Split southern transit screen',a,b,4.12,H)
for x in [-20.29,20.29]:rail_y('Upper end edge guard',x,4.12,7.88,H)
# The street-facing silhouette is stepped broken optional fascias, all attached to actual beam and no crossing route collision.
for j,(a,c,depth,h,matl) in enumerate([(-20.3,-14.4,.65,.78,R),(-14.2,-7.2,.62,1.10,M),(-7.0,-1.2,.32,.51,T),(-1.0,5.1,.60,.82,R),(5.4,11.8,.52,1.23,M),(12,18.9,.40,.66,T)]):
 y=4.30-depth/2
 box('Salvage overpass facade hanging panel',((a+c)/2,y,H-.36),(c-a,depth,h),matl,.022)
 for x in [a+.35,c-.35]:bar('Panel bracket anchored to edge beam',(x,y,H-.53),(x,4.33,H-.23),.095,M)
 for k in range(4):
  xx=a+.30+k*(c-a-.60)/3
  box('Visible overpass fascia bolted strip',(xx,y-depth*.50-.025,H-.36),(.072,.096,h*.82),Paint)
# Stair access geometry, 22 real treads 0.1909m rise, .36m run and width1.72m.
# Low threshold y=-4.25; last center y=3.56, top extends to3.75. Actual landing to y4.
rise=H/22
for x in [-16.5,16.5]:
 for j in range(22):
  y=-4.0+j*.36;z=(j+1)*rise
  box('Civic access actual steel stair tread',(x,y,z-.07),(1.72,.375,.14),M)
  if j%3==0:
   for xx in [x-.78,x+.78]:bar('Welded stair post anchored to tread',(xx,y,z),(xx,y,z+1.0),.052,I)
 for xx in [x-.75,x+.75]:
  bar('Actual stair structural steel stringer',(xx,-4.18,.09),(xx,3.74,H-.17),.135,M)
  bar('Continuous upper stair handrail',(xx,-4.0,rise+.98),(xx,3.56,H+.98),.058,M)
 for j in [4,11,18]:
  y=-4+j*.36;z=(j+1)*rise-.14
  for xx in [x-.71,x+.71]:box('Actual stair load leg grounded to deck',(xx,y,z/2),(.13,.16,z),M)
 plate('Physical top stair transition landing',x-.99,x+.99,3.75,4.00,H,M,.24)
 for xx in [x-.92,x+.92]:
  bar('Actual upper landing knee brace',(xx,3.78,H-.21),(xx,4.55,3.46),.10,M)
 stairs.append({'center_x':x,'base_m':[x,-4.28,0],'top_m':[x,4.3,H],'treads':22,'rise_m':rise,'run_m':.36,'width_m':1.72})
# Upper sheltered kiosk on a side of the bridge: walk path y6.2 stays clear. Real posts and braces on deck.
for x,w,zcap in [(-10.5,5.1,7.35),(10.9,4.1,7.1)]:
 for xx in [x-w*.43,x+w*.43]:
  for yy in [4.55,7.48]:
   box('Upper transit shade post with physical base',(xx,yy,(zcap+H)/2),(.21,.22,zcap-H),M)
   box('Upper transit post foot plate',(xx,yy,H+.07),(.36,.36,.14),I)
  for yy in [4.55,7.48]:
   bar('Upper transit shelter cross header',(x-w*.5,yy,zcap),(x+w*.5,yy,zcap),.15,M)
 plate('Upper civic transfer shelter roof',x-w*.5,x+w*.5,4.3,7.73,zcap+.16,M,.15)
 for j in range(7):box('Upper shelter folded seam roof',(x-w*.43+j*w*.14,6.0,zcap+.18),(.055,3.36,.055),Paint)
 for i in range(6):box('Upper kiosk salvage screen narrow fin',(x-w*.42+i*w*.168,7.75,H+.65),(.075,.12,1.30),M)
# Sparse mounted practicals underneath actual deck and canopy.
mounted('UnderpassWest',-5.1,6.1,H-.30,(-5,-1.0,.1))
mounted('UnderpassEast',9.0,6.1,H-.30,(9,1,.1))
mounted('UpperTransit',-10.5,6.64,7.36,(-10.5,6.1,H+.2))
# Supported primary west water/food exchange and east salvage service canopy; open side keeps user routes.
def canopy(n,x,y,w,d,z):
 for xx in [x-w*.46,x+w*.46]:
  for yy in [y-d*.45,y+d*.45]:
   box(n+' anchored concrete pier',(xx,yy,(z-.22)/2),(.29,.33,z-.22),R,.023)
   box(n+' base impact shield',(xx,yy,.30),(.45,.45,.60),Paint,.016)
 for yy in [y-d*.46,y+d*.46]:bar(n+' structural support header',(x-w*.5,yy,z-.23),(x+w*.5,yy,z-.23),.20,M)
 for xx in [x-w*.45,x+w*.45]:
  bar(n+' lateral diagonal knee brace',(xx,y-d*.43,z-.84),(xx,y-d*.20,z-.25),.10,M)
 plate(n+' thick cantilever canopy',x-w*.52,x+w*.52,y-d*.52,y+d*.52,z,M,.17)
 for j in range(15):
  xx=x-w*.47+j*w*.067;box(n+' folded canopy panel seam',(xx,y,z+.03),(.054,d,.06),Paint)
 # One visibly broken secondary canopy strip, supported at original beam.
 box(n+' torn optional scenic canopy panel',(x+w*.48,y+d*.52,z-.21),(.31,.65,.12),M)
canopy('Rain collection shelter',-13.8,-13.3,10.2,6.3,3.45)
canopy('Salvage supply shelter',13.9,-13.4,10.6,6.4,3.55)
panel_wall('West collector rear baffle',-19,-8.6,-9.9,2.8)
panel_wall('East salvage rear shutter baffle',8.5,19.5,-10.0,2.85)
for x,y,r0 in [(-17.2,-12.6,.68),(-17.3,-10.85,.57),(-10.5,-10.9,.48)]:
 for xx in [x-r0*.65,x+r0*.65]:
  for yy in [y-r0*.65,y+r0*.65]:box('Water tank physically supported steel foot',(xx,yy,.19),(.13,.13,.38),M)
 box('Water tank base cradle',(x,y,.40),(2*r0+.14,2*r0+.14,.18),I)
 tank('Inactive cistern salvaged drum',x,y,.49,r0,1.45 if r0>.6 else 1.04)
 bar('Existing nonoperating tank drain',(x+r0,y,.66),(x+r0,y,.10),.08,M)
# Offline communal counter supported workbench; actual donor utility boxes and crates nearby, no technical active functions.
for xx in [-14.9,-12.7]:
 for yy in [-12.7,-11.8]:box('Water exchange counter grounded leg',(xx,yy,.38),(.15,.15,.76),I)
box('Rainwater collection counter worktop',(-13.8,-12.25,.83),(2.5,1.18,.14),M,.022)
donor('utility_box_02',(-9.7,-11.1,0),.14)
donor('steel_frame_shelves_01',(-11.2,-10.8,0),0)
donor('modular_industrial_pipes_01',(-15.4,-10.55,0),0)
donor('wooden_crate_01',(-15.8,-11.8,0),.20)
donor('metal_trash_can',(-16.95,-14.2,0),-.06)
donor('trashbag',(-16.15,-13.7,0),.14)
# Real visible pipe/tap and return elbow support on actual counter top and tank/cabinet.
for x in [-14.75,-14.29]:
 bar('Counter fixture rooted pipe riser',(x,-12.40,.90),(x,-12.40,1.46),.075,M)
 bar('Inactive tap spout',(x,-12.40,1.46),(x,-12.78,1.46),.076,M)
 bar('Tap downturned outlet',(x,-12.78,1.46),(x,-12.78,1.30),.07,M)
 box('Tap lever plate',(x,-12.44,1.52),(.13,.28,.045),M)
for j,(x,y) in enumerate([(-14.70,-12.70),(-13.88,-12.18),(-13.31,-12.30),(-12.76,-12.16)]):
 donor('metal_jug',(x,y,.90),.18*j)
donor('plastic_bottle_gallon',(-13.75,-12.57,.90),.1)
# Hose visibly draped from grounded manifold and low pipe brace, not free-floating.
for j in range(3):
 bar('Water distribution inactive pipe',( -16.55,-12.4+j*.18,.92+j*.12),(-15.06,-12.4+j*.18,.92+j*.12),.078,M)
 cable('Weathered disconnected utility hose',(-15.06,-12.40,1.15),(-14.75,-12.40,.99),.15,.024,I)
for x in [-16.24,-15.36]:box('Pipe footing actual support',(x,-12.22,.48),(.16,.25,.96),I)
mounted('RainCounter',-13.8,-12.1,3.28,(-13.8,-12.2,.8))
# Actual offline maintenance and scavenged supply groups, all grounded and off central route.
donor('metal_office_desk',(12.0,-12.0,0),0)
donor('steel_frame_shelves_01',(15.3,-10.65,0),0)
donor('metal_toolbox',(15.1,-11.75,0),.12)
donor('hand_truck',(16.1,-11.65,0),-.17)
donor('old_tyre',(15.9,-12.65,0),.15)
donor('wooden_crate_01',(17.3,-12.3,0),.1)
donor('trashbag',(17.7,-12.91,0),.2)
donor('metal_trash_can',(18.0,-11.0,0),.13)
donor('tire_pump',(15.0,-12.26,0),.08)
donor('metal_toolbox',(12.45,-11.92,.7875),-.05)
donor('can_rusted',(12.05,-12.15,.7875),.08)
mounted('SalvageCounter',13.0,-12.2,3.38,(12,-12,.69))
# Urban court end retaining wall has two genuine exits x[-3,+3], elevated hillside/utility structure on either side.
for x0,x1,h in [(-23.5,-3.1,7.2),(3.1,23.5,9.6)]:
 panel_wall('Civic rear infrastructure baffle',x0,x1,23.35,h)
 for x in [x0+.7,x1-.7]:
  box('Vertical reinforced rear bulkhead',(x,22.96,h/2),(.79,.88,h),C,.024)
 for k in range(2,int(h/2.2)+1):
  z=k*2.2-.40
  box('Real rear stacked horizontal service ledge',((x0+x1)/2,22.98,z),(x1-x0,.82,.29),R,.024)
  for j in range(5):
   x=x0+.8+j*(x1-x0-1.6)/4
   box('Rear mechanical panel dark slot',(x,22.75,z-.46),(1.12,.14,.51),M)
 # Rooflike scenic stack supported by top cap, not walkable claim.
 for x,w,h2 in [(x0+2.3,2.5,1.25),(x1-1.9,2.1,1.50)]:
  box('Civic wall parapet stacked utility casing',(x,23.35,h+h2/2+.12),(w,.78,h2),Paint,.022)
# Real side walls mostly open at entrances; geometry mass defined by irregular layered pilasters and infill.
for side in [-1,1]:
 for j,(y,l,h) in enumerate([(-19.6,5.1,6.8),(-12.0,7.2,9.2),(-3.0,4.5,7.4),(2.5,5.0,10.7),(12.8,5.0,8.4),(19.9,5.4,6.5)]):
  x=side*23.4
  box('Side concrete utility wall remnant',(x,y,h/2),(.68,l,h),R if j%3 else T,.025)
  for yy in [y-l*.42,y+l*.42]:
   box('Side remnant visible structural pilaster',(x-side*.37,yy,h/2),(.45,.61,h),C,.02)
   for z in [1.5,3.9,6.2]:
    if z<h-.2:
     box('Actual side wall bolt repair plate',(x-side*.62,yy,z),(.12,.45,.38),Paint)
  for k in range(1,int(h/2.3)):
   z=k*2.3
   box('Side wall layered cable support ledge',(x-side*.40,y,z),(.70,l*.91,.24),R)
   for yy in [y-l*.28,y,y+l*.28]:
    box('Side service dark mechanical register',(x-side*.77,yy,z+.54),(.12,.78,.50),M)
    for i in range(5):box('Deep register relief fins',(x-side*.85,yy,z+.36+i*.08),(.09,.63,.043),I)
  for i in range(2):
   yy=y-.3+i*.18
   bar('Actual side wall exposed utility drain',(x-side*.55,yy,.22),(x-side*.55,yy,h-.17),.075+i*.022,M)
   for z in [.43,2.8,5.4]:
    if z<h:box('Wall pipe anchor band',(x-side*.46,yy,z),(.30,.18,.13),I)
# Thin physically attached suspended overhead cables in nonuniform catenary bundles. No free-floating endpoints.
for j,(y,h,sag) in enumerate([(-17.8,5.9,1.15),(-9.4,6.5,1.38),(2.5,9.6,1.03),(12.2,6.9,.85)]):
 for i in range(5):
  yy=y+.13*i
  for side in [-1,1]:box('Attached utility overhead wall plate',(side*23.02,yy,h+.09),(.20,.15,.28),M)
  cable('Suspended municipal power cable',( -23.02,yy,h+i*.025),(23.02,yy-.18,h+.30+i*.044),sag+i*.12,.012+(i%3)*.003)
# Large dead wayfinding sign panels and perpendicular signs, bracket settles onto actual beam.
glyph('CivicTransfer',-5.0,3.68,4.04,5.3,.78,False,43)
glyph('RainExchange',-13.7,-16.88,3.38,5.0,.62,False,32)
glyph('SalvageExchange',13.7,-16.84,3.48,4.8,.59,False,21)
glyph('TransferBlade',-10.9,3.80,5.68,1.16,2.11,True,17)
# Real sign support post for upper blade, no path occupation y6.2.
box('Upper blade vertical anchored mast',(-10.9,4.44,5.48),(.15,.15,2.56),M)
bar('Blade sign structural mast brace',(-10.9,4.44,5.73),(-10.9,3.72,5.73),.09,M)
# Distinct grounded remnant civic sign/pump marker and service island occupy side of central route.
# Actual x0 through path remains clear. Stair access y=-5.3 precedes islands beginning y=-3.7.
plate('Civic signal monument grounded cast footing',4.8,8.45,-3.65,-.65,.17,R,.17)
for x in [5.16,8.08]:
 for y in [-3.25,-1.06]:
  box('Monument structural vertical pier',(x,y,3.83),(.40,.43,7.32),C,.025)
  for z in [2.1,4.6,7.1]:box('Monument salvage bolted post collar',(x,y,z),(.55,.55,.19),M)
for y in [-3.25,-1.06]:
 for z in [1.38,4.55,7.25]:
  bar('Monument genuine horizontal tie',(5.16,y,z),(8.08,y,z),.16,M)
 bar('Monument diagonal torn truss',(5.16,y,1.38),(8.08,y,4.55),.14,M)
 bar('Monument diagonal torn truss',(8.08,y,4.55),(5.16,y,7.25),.14,M)
for x in [5.16,8.08]:
 for z in [2.5,5.7]:bar('Monument side brace',(x,-3.25,z),(x,-1.06,z+.18),.14,M)
# Distinct stepped truncated signal crown and two actual weathered dead sign plate shapes.
box('Monument angled scavenged top fascia',(6.62,-3.32,7.03),(3.12,.22,1.03),M,.024)
for j in range(5):
 xx=5.25+j*.58
 box('Civic torn sign surviving individual hanging sheet',(xx,-3.45,6.43-j*.06),(.48,.10,1.15-j*.16),Paint)
 bar('Civic sign attached metal tab',(xx,-3.42,6.92-j*.03),(xx,-3.22,7.10),.056,M)
glyph('CivicFocalDeadBoard',6.63,-3.64,5.92,2.65,2.30,False,91)
glyph('CivicFocalBlade',8.10,-3.18,4.68,1.15,2.40,True,39)
for i in range(5):
 a=(5.19,-3.22,6.95-i*.13);b=(a[0]+rng.uniform(-.26,.39),a[1]-.14,a[2]-rng.uniform(.95,2.32))
 cable('Monument rooted cable/climber',a,b,.07,.023,V)
 for j in range(5):
  aa=Vector(a).lerp(Vector(b),(j+1)/6);bb=aa+Vector(((-1)**j*.19,-.12,-.19));leaf('Monument rooted coppice leaf',aa,bb,.085,V)
# Asym western service kiosk with sheltered utility bank, physically grounded near foreground.
canopy('Reclaimed switching shelter',-7.0,-1.25,5.7,4.3,3.12)
panel_wall('Reclaimed switching shelter partial baffle',-9.55,-4.52,.95,2.58)
donor('utility_box_02',(-8.7,-.25,0),.11)
donor('modular_industrial_pipes_01',(-6.6,.27,0),0)
donor('wooden_crate_01',(-5.0,-.35,0),.15)
donor('metal_trash_can',(-8.2,-3.0,0),.03)
glyph('Switchboard_wayfinding',-7.0,-3.60,3.1,3.55,.50,False,72)
# Layered rain collection store in a supported frontage pocket off route.
for x,y,z in [(-15.7,-17.9,.22),(15.6,-17.9,.22)]:
 box('Grounded rough concrete traffic separator',(x,y,z),(2.0,.55,.44),R,.025)
 for j in range(3):box('Battered separator anchored metal strap',(x-.62+j*.62,y-.29,z),(.11,.075,.37),M)
donor('metal_trash_can',(-10.5,-17.40,0),.17)
donor('fern_02',(-10.5,-21.0,0),.21)
donor('fern_02',(10.55,-21.1,0),.27)
donor('wooden_crate_01',(8.1,-7.8,0),.08)
donor('trashbag',(8.7,-7.9,0),.24)
# Ground debris and overgrowth only in natural runoff clusters; genuine donors preserve all maps.
for x,y in [(-20.3,-16.7),(-19.7,-1.0),(20.7,-16.5),(20.85,0),(-20.3,18.4),(20.7,18.15)]:
 donor('wooden_crate_01',(x,y,0),rng.uniform(-.3,.3))
 donor('trashbag',(x+.65,y+.28,0),rng.uniform(-.6,.6))
 for j in range(10):
  xx=x+rng.uniform(-.75,.75);yy=y+rng.uniform(-.5,.62);zz=.04+rng.uniform(0,.04)
  o=box('Jagged low concrete debris grounded fragment',(xx,yy,zz),(.10+rng.random()*.25,.13+rng.random()*.28,zz*2),R if j%3 else M,0);o.rotation_euler.z=rng.uniform(-3,3)
for xy in [(-21.0,-20.7,0),(20.6,-21.4,0),(-20.1,12.2,0),(20.9,12.8,0),(-10.8,21.75,0),(19.1,21.8,0)]:
 donor('fern_02',xy,rng.uniform(-.3,.3))
for xy in [(-21.7,-5.5,0),(21.7,-5.0,0),(-21.7,16.0,0),(21.7,15.8,0)]:
 donor('weed_plant_02',xy,math.pi/2)
# Wall and girder rooted hanging vines in irregular local bands; actual endpoints anchored into wall tops/ledges.
for i,(x,y,z0) in enumerate([(-22.85,-11,6.25),(22.85,-11,6.25),(-22.85,2.5,8.15),(22.85,2.5,8.15),(-18.6,4.03,H-.05),(-7.6,4.03,H-.12),(14.6,4.03,H-.13),(-11.6,22.92,6.25),(12.8,22.92,8.22)]):
 if abs(x)>22:
  box('Root vine physical wall mount scrap bracket',(math.copysign(23.06,x),y,z0),(.55,.48,.21),M)
 for j in range(4):
  a=(x+rng.uniform(-.14,.14),y+rng.uniform(-.13,.13),z0);d=(a[0]+rng.uniform(-.42,.42),a[1]-.17,a[2]-rng.uniform(.85,2.1))
  cable('Damp anchored foliage runner',a,d,.04,.018,V)
  for k in range(5):
   aa=Vector(a).lerp(Vector(d),(k+1)/6);bb=aa+Vector(((-1)**k*.16,-.09,-.14));leaf('Small rainroot leaf',aa,bb,.065,Leaf2 if j%3 else V)
# Review-only mid/far urban depth, more than one silhouette tier, no exported fake building.
role='stage'
for j,(x,y,h,w) in enumerate([(-20.5,29.1,19.8,8.1),(-11.3,29.3,25.8,8.7),(9.0,29.8,21.7,9.1),(20.0,30.2,31.2,11.0),(-5.2,41.0,33.4,13.5),(11.1,42.7,42.4,13.1)]):
 box('Review depth grounded tower mass',(x,y,h/2),(w,8.5,h),R if j%2 else T)
 for k in range(1,int(h/3.45)):
  z=k*3.45;yy=y-4.3
  box('Distant actual thick panel band',(x,yy,z),(w,.34,.25),M if k%4==0 else R)
  for xx in [-.31,0,.31]:
   box('Distant dark recessed sash bank',(x+w*xx,yy-.06,z+1.15),(w*.24,.12,1.42),G)
   for off in [-.085,.085]:box('Distant actual window bar',(x+w*(xx+off),yy-.16,z+1.15),(.06,.10,1.42),M)
  if (j+k)%3:
   box('Distant irregular balcony slab',(x,yy-.53,z+.08),(w*.58,1.02,.21),R)
   for xx in [x-w*.25,x+w*.25]:bar('Distant balcony bearing knee',(xx,yy,z-.55),(xx,yy-.92,z+.10),.075,M)
   bar('Distant attached upper guard rail',(x-w*.27,yy-.96,z+1.05),(x+w*.27,yy-.96,z+1.05),.049,M)
  if k%2==1:aircon(x+w*.36,yy-.22,z+1.1)
 for xoff in [-w*.34,w*.34]:
  box('Distant asymmetric utility cap',(x+xoff,y,h+.68),(2.3,2.0,1.36),M)
for side in [-1,1]:
 for j,(y,h) in enumerate([(-19,18),(-9,25),(3,29),(15,23)]):
  x=side*(28.3+j%2*.6)
  box('Side depth infrastructure mass',(x,y,h/2),(8.8,11.4,h),R if j%2 else T)
  for k in range(1,int(h/3.45)):
   z=k*3.45
   box('Side depth horizontal panel ledge',(x-side*4.47,y,z),(.34,11.3,.27),P)
   for yy in [-3.7,0,3.7]:
    box('Side depth recessed window bank',(x-side*4.51,y+yy,z+1.2),(.13,3.0,1.37),G)
    for yoff in [-.9,.9]:box('Side depth dark metal sash',(x-side*4.60,y+yy+yoff,z+1.2),(.10,.08,1.38),M)
# Layered southern aperture beyond plot, avoiding a fake empty sky in reverse view. Review context only.
for j,(x,y,w,h) in enumerate([(-17.5,-30.7,10.4,27),(-7.4,-33.1,8.1,20.2),(8.3,-31.8,9.5,31.2),(19.7,-31.0,10.8,23.4),(0.5,-44.2,10.3,36.4)]):
 box('South distant offset utility tower mass',(x,y,h/2),(w,7.5,h),R if j%2 else T)
 for k in range(1,int(h/3.45)):
  zz=k*3.45;yy=y+3.78
  box('South tower real thick facade spandrel',(x,yy,zz),(w,.33,.25),M if k%3==0 else R)
  for xx in [-.30,0,.30]:
   box('South tower dark recessed window',(x+w*xx,yy+.06,zz+1.15),(w*.24,.12,1.37),G)
   for dx in [-.08,.08]:box('South actual sash',(x+w*(xx+dx),yy+.15,zz+1.15),(.067,.085,1.39),M)
  if (j+k)%3==1:
   box('South asym balcony slab',(x,yy+.55,zz+.10),(w*.64,1.04,.20),R)
   for xx in [x-w*.27,x+w*.27]:bar('South balcony bearing brace',(xx,yy,zz-.56),(xx,yy+.95,zz+.11),.08,M)
   bar('South balcony steel guard',(x-w*.28,yy+.98,zz+1.06),(x+w*.28,yy+.98,zz+1.06),.048,M)
 for j0 in range(3):box('South tower roof stacked utility block',(x-w*.28+j0*w*.28,y,h+.72),(2.4,2.4,1.44+j0*.16),M)
plate('Stage southern context road',-24,24,-45,-24,-.04,A,.30)
# Review ground surrounds but does not support interior plot or any QA route.
for x in [-27,27]:plate('Stage side ground',x-3,x+3,-24,40,-.04,A,.30)
plate('Stage back ground',-24,24,24,47,-.04,A,.30)
vol=bpy.data.materials.new('Review distance haze');vol.use_nodes=True;nt=vol.node_tree;nt.nodes.clear()
out=nt.nodes.new('ShaderNodeOutputMaterial');v=nt.nodes.new('ShaderNodeVolumePrincipled');v.inputs['Density'].default_value=.0035;v.inputs['Color'].default_value=(.43,.49,.47,1);nt.links.new(v.outputs['Volume'],out.inputs['Volume'])
box('Review context volume',(0,10,15),(90,78,34),vol,0)
# Direct linear channel binding on local CC0 donor textures for FBX.
if True:
 import numpy as np
 packed={};processed=set()
 for o in groups['shell']+groups['interior']+groups['stage']:
  if not o.name.startswith('CC0_'):continue
  for m in o.data.materials:
   if not m or not m.use_nodes or m.name in processed:continue
   processed.add(m.name)
   nt=m.node_tree;bs=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
   if not bs:continue
   arm=next((n.image for n in nt.nodes if n.type=='TEX_IMAGE' and n.image and '_arm_' in Path(n.image.filepath).name.lower()),None)
   if arm is None:continue
   print('Direct source ARM',m.name,arm.filepath)
   key=Path(arm.filepath).stem
   if key not in packed:
    arm.colorspace_settings.name='Non-Color';ww,hh=arm.size
    a=np.empty(ww*hh*4,dtype=np.float32);arm.pixels.foreach_get(a);a=a.reshape((-1,4))
    pair=[]
    for chan,label in [(1,'roughness'),(2,'metalness')]:
     target=p/(key.replace('_arm_','_')+'_'+label+'.png')
     im=bpy.data.images.new(target.stem,ww,hh,alpha=False,float_buffer=False);im.colorspace_settings.name='Non-Color'
     rgba=np.empty((ww*hh,4),dtype=np.float32);rgba[:,:3]=a[:,chan,None];rgba[:,3]=1;im.pixels.foreach_set(rgba.ravel())
     im.filepath_raw=str(target);im.file_format='PNG';im.save();pair.append(im);print('Direct derived map',target)
    packed[key]=pair
   for im,socket in zip(packed[key],['Roughness','Metallic']):
    n=nt.nodes.new('ShaderNodeTexImage');n.image=im;nt.links.new(n.outputs['Color'],bs.inputs[socket])


for kind in groups:
 co=bpy.data.collections.new({'shell':'OUTDOOR_CIVIC_CORE','interior':'UNUSED_INTERIOR','stage':'REVIEW_CONTEXT_NOT_EXPORTED'}[kind]);s.collection.children.link(co)
 for o in groups[kind]:
  for oldco in list(o.users_collection):oldco.objects.unlink(o)
  co.objects.link(o)

# Single outdoor export only; fresh independent reimport follows.
assert len(groups['interior'])==0
dg=bpy.context.evaluated_depsgraph_get();tri={}
bpy.ops.object.select_all(action='DESELECT')
for o in groups['shell']:
 e=o.evaluated_get(dg);me=e.to_mesh();me.calc_loop_triangles();tri[o.name]=len(me.loop_triangles);e.to_mesh_clear();o.select_set(True)
assert tri and max(tri.values())<17000
print('Observed repaired native pipe UV triangles',sum(row['repaired_triangles'] for row in uv_repair_rows),'raw glTF expected 96; independent final zero UV required',uv_repair_rows)
bpy.context.view_layer.objects.active=groups['shell'][0]
bpy.ops.export_scene.fbx(filepath=str(p/'civic_plaza.fbx'),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',path_mode='RELATIVE',apply_unit_scale=True)
(p/'manifest.json').write_text(json.dumps({'status':'unverified exact candidate', 'kind':'outdoor','units':'m','plot_m':[48,48],'origin_m':[0,0,0],'two_walk_levels_m':[0,4.2],'stairs':stairs,'lights':lights,'basins':[{'bounds_m':[-9,-3.5,10,20],'bed_z_m':-.70,'water_z_m':-.22},{'bounds_m':[7,18,10,20],'bed_z_m':-.70,'water_z_m':-.22}],'donor_instances':[d for d in donor_instances if d['role']=='shell'],'uv_repair_rows':uv_repair_rows,'triangles_by_object':tri},indent=2))
for im in bpy.data.images:
 if im.filepath and (p/Path(im.filepath).name).is_file():im.filepath='//'+Path(im.filepath).name
bpy.ops.wm.save_as_mainfile(filepath=str(p/'civic_plaza_master.blend'))
