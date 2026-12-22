# Abandoned sedan set
Static ruin props: two separate scale-correct silhouettes, no car controls, unpowered lights, no exact make. A keeps the broader flat four-door body with sagged rear tire, exposed bench and a detached-but-tethered lower bumper; B has a smaller tapered cabin, exposed cloth seats, salvaged wheel faces and a bent windshield hem. Cabin openings are actual mesh voids. Wide and detail PNGs are Blender renders; preview ground and light rig are excluded. Decorative FBXs, not tested in Studio.

## Sources
- [Abandoned Sedan](https://3dassets.dev/assets/battle-royale-town-and-airfield-abandoned-sedan-096c9459), 3D Assets; [pinned GLB](https://cdn.3dassets.dev/assets/28260/v1/model.glb), SHA256 0b959b73ff57dbb4fc7c6bcb10d4efa2d286eb6eccfe3d47ec4a2a2f314dfea0.
- [Classic saloon](https://3dassets.dev/assets/car-park-and-road-vehicle-fleet-classic-saloon-b5f8c353), 3D Assets; [pinned GLB](https://cdn.3dassets.dev/assets/32499/v1/model.glb), SHA256 1fc53f2ba300dcc17a3b6e1514afaaab2aa0fb3b695fea0d780864b9fbf52fbb.
- Both original donors released by creator as [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) with AI assistance disclosed. The final shapes are materially altered: body cuts, offsets, cabin furniture or donor seat bodies, revised fascia, removed lighting/glazing, new hardware and surface retouching.
- Steel shading comes from completed local sibling mat_corroded_steel_plate ([Poly Haven Rusty Metal Sheet](https://polyhaven.com/a/rusty_metal_sheet), [CC0](https://polyhaven.com/license)); same three linked 2048 maps, normal intensity reduced for panel metal. Preview paving is local sibling concrete moss and is not part of either FBX. Builder also stages existing library textures for stock presets that are not linked in the final FBX. Powered by Poly Haven.

## Reproduction
Run build_sedan_r6.py using Blender 5.2 background and use validate_sedan.py from this job directory after rendering. See manifest.json for triangle counts in the two mesh groups and bounds in Blender meters. All parts static and centered within an approximately 4.5–4.8 m vehicle footprint. Reimport tests verify positive UV triangle area, decoded linked PBR color spaces, low point near floor, triangle budgets and real clear rays across both cabins; see QA.txt.

Visual limit: the salvaged B windscreen has repeated angular cut edges; use it at normal street viewing distance rather than as a windshield closeup hero. Glass removed, not transparent glass simulation.
