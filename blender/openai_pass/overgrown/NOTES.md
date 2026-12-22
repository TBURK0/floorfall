# Floorfall: Overgrown City

**Current art direction.** An isolated post-apocalyptic full-plot kit, not a replacement for the live Roblox generator. No neon: grey-green smog, diffuse overcast light, wet tarmac, damaged concrete, dormant windows, weathered original signage, moss and hanging vines. The previous clean set remains one folder above as a rollback reference.

| Archetype | Base | Ruin variant A | Ruin variant B |
|---|---|---|---|
| Tenement | `Tenement_SiltCourt.fbx` — damp offset compound with terraced roof | `Tenement_ShearedWing.fbx` — side mass gone, cantilever remnants at three levels | `Tenement_HollowCourt.fbx` — split blocks, open center and remnant overhead link |
| CorpTower | `CorpTower_GreyLedger.fbx` — shifted office stages, truncated crown | `CorpTower_RivenCrown.fbx` — split shafts and exposed transfer floors | `CorpTower_FallenConcourse.fbx` — broken civic entrance and leaning concourse slab |
| FabPlant | `FabPlant_SiltWorks.fbx` — pressure block and uneven stacks | `FabPlant_RailWreck.fbx` — collapsed transfer canopy and rusted railcar | `FabPlant_FurnaceRuin.fbx` — toppled stack and partial machine hall |
| MarketArcade | `MarketArcade_RootArcade.fbx` — enclosed lane and surviving bridge | `MarketArcade_BrokenWalk.fbx` — severed bridge and exposed lane frame | `MarketArcade_CanopyYard.fbx` — tilted canopy, partially collapsed lower mass |

Each has two PNGs, named `<model>_overview.png` and `<model>_street.png`. Two `*_draft.png` are deliberately retained for the self-critique comparison. Try **SiltCourt street**, **RailWreck street**, and **BrokenWalk overview** first.

## Integration
- Open one FBX in a blank Studio place via the [3D Importer](https://create.roblox.com/docs/art/modeling/3d-importer), not the live city. Source convention is one Blender coordinate unit per intended stud, plot pivot at (0,0,0), floor Z=0, and 30×30 max XY including foliage and rubble. Check import scale with an anchored 30-stud proxy pad before building placements. Preserve relative transforms.
- Meshes are split by material and role. Anchor the model. Use simple collision proxies for slabs, structure, barriers and agreed walkable surfaces. Turn off automatic collision for decorative geometry, vines, signage, rubble, fallen props and rebar unless explicitly designed and tested as cover. The railcar is a static ruin prop, not a functioning vehicle. Legal traversal around broken openings and slopes has not been tested.
- Six material families use separately named `textures/<family>_albedo.png`, `_roughness.png`, `_normal.png` (18 loose authored PNGs). Keep the `textures` directory alongside the FBXs; assign maps to [SurfaceAppearance](https://create.roblox.com/docs/art/modeling/surface-appearance) as needed after upload. Do not assume imported FBX will recreate Blender shader links, scalar metallic properties, UV repeat or emission.
- The only intended emissive material is exactly **glow_a**, pale yellow, on one tiny fixture per Tenement, CorpTower and FabPlant, two per MarketArcade (not a powered window grid). Emission is authored in the Blender generator, but use the object's `SurvivingLamp` name and `glow_a` material assignment to recreate it in Studio as needed. Keep bloom modest and do not make sign lettering or windows emissive. `Foliage_VineStem`, `Foliage_Leaves` and `Foliage_GroundMoss` are separate meshes.
- For a first Studio lighting check (suggestions only), try daytime overcast clock, Atmosphere density **0.27–0.38**, Haze **1–2**, mild green/grey fog, Bloom intensity **0–0.12**, ColorCorrection saturation **-0.12 to -0.24**. Let diffuse fill reveal doorways and broken silhouettes without erasing the fog. No game lighting settings were changed. Preview sky/fog, plane and lamps are not exported.
- This is a hero-plot kit. For a whole city, build LODs and instance-budget variants after a real Studio profile. Scope does not include runtime LOD switching, buildings suitable for climbing by default, reusable modular Roblox collision authoring or Studio post-processing proof.

## Reproduce and inspect
Run from the repo root with installed Blender 5.2. The isolated script uses the neutral pass's unchanged shared Plot geometry helpers (no write to neutral files):
```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
& $blender -b --factory-startup --python-exit-code 23 --python blender\openai_pass\overgrown\generate_overgrown.py
& $blender -b --factory-startup --python-exit-code 24 --python blender\openai_pass\overgrown\validate_overgrown.py
```
The optional argument `-- draft` recreates a lighting draft with the current geometry; the retained before frames were made before the final geometry revision. The validator opens a blank Blender scene for every FBX and reads actual world-space extents, triangles, UVs, PBR path files, foliage and damage mesh roles, physical connected glow components and preview dimensions. See `VALIDATION.json` for the final evidence. Blender reimport is not Roblox import, physics or runtime performance testing.

