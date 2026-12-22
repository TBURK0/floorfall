# Ruined lounge pair

All donor inputs are CC0 under https://polyhaven.com/license. Powered by Poly Haven.

- Sofa 02 by Kirill Sannikov, https://polyhaven.com/a/sofa_02. Geometry: https://dl.polyhaven.org/file/ph-assets/Models/fbx/2k/sofa_02/sofa_02_2k.fbx (MD5 0d8e0e39562563ec95763d8750c40c77).
- Modern Arm Chair 01 by Vibrant Nordic, https://polyhaven.com/a/modern_arm_chair_01. Geometry: https://dl.polyhaven.org/file/ph-assets/Models/fbx/2k/modern_arm_chair_01/modern_arm_chair_01_2k.fbx (MD5 39589b8db3330e60e266799d5b71ab4a).
- Exact donor PBR map URLs and vendor checksums in map_provider_sofa_02.json and map_provider_modern_arm_chair_01.json. Concrete Moss by Rob Tuytel, https://polyhaven.com/a/concrete_moss, for the local preview only, not the asset.

A and B each provide two separately named metric furniture meshes with distinct positioning, upholstery tear locations and exposed modeled lining/foam. The authoring script applies the desaturated cloth/wood grade and cuts the damage into each real seat mesh. Foam is deliberately read as an art-directed geometric break, not a cloth simulation. Use the aged albedos as sRGB and the normal/roughness maps as Non-Color.

Fresh Blender 5.2.2 FBX reimport from exact staged bytes: A 23,148 and B 23,160 actual triangles, 0 collapsed UV triangles, nine decoded 2048x2048 maps per variant, both object feet within 0.0004 m of grade and ray measured tear cavities 0.056 m deep. Three actual rendered PNGs inspected. No runtime collision, seating behavior, or Roblox validation is claimed.