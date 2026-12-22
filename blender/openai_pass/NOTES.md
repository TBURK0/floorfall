# Floorfall Blender prototypes

**Current handoff: post-apocalyptic overgrown kit.** Open [overgrown/NOTES.md](overgrown/NOTES.md) for the 12-model index, Studio integration, texture handling and reproducible Blender commands. See [overgrown/VALIDATION.json](overgrown/VALIDATION.json) for clean FBX reimport results and [CRITIQUE.md](CRITIQUE.md) for the render review.

The first pass below is preserved solely as the neutral rollback reference.

---


# Floorfall: OpenAI local prototype pass

Four full-plot original geometry studies, built by Blender 5.2 with no external meshes, texture assets, paid services, or franchise artwork. They are candidates, not replacements for the live city generator.

| FBX | Intent |
|---|---|
| `Tenement_CinderCourt.fbx` | Unequal brick wings and stepped dwellings above repair/food shops; exposed escape stack, service cables and upper utility terraces. |
| `CorpTower_Heliostat.fbx` | Civic-scale lobby between concrete piers, shifted glass/metal stages, asymmetrical crown and rooftop machinery. |
| `FabPlant_Condensate.fbx` | Sawroof loading hall, side vessel bay and visible transfer header, unequal chimney stacks. |
| `MarketArcade_MothAlley.fbx` | Two uneven building bars, a real ~6-stud ground-level central corridor, independently signed vendor counters, overhead footbridge and hanging lamps. |

Each has an opposing/offset `_overview.png` and lower `_street.png` camera. Read `CRITIQUE.md` for the original render review and `VALIDATION.json` for FBX results, per-chunk triangles, world bounds, UVs, collision guidance, texture paths and artifact hashes. The visual store signs are original mesh lettering. Preview lighting, plane and cameras are not in the FBXs.

## Reproducibility
Run these from the repository root. Blender writes inside this folder only.
```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
& $blender -b --factory-startup --python-exit-code 23 --python blender\openai_pass\generate.py
& $blender -b --factory-startup --python-exit-code 24 --python blender\openai_pass\validate.py
```

The generator uses seeded building modules, palette families, per-face UVs, physically based Blender materials, original 256x256 directional-dirt color/roughness/normal PNGs, and deterministic material/geometry chunking. The maps are directly rasterized from a procedural height and stain field, not photogrammetry, baked lighting or UV atlases. Surface detail is shared tiled UV; keep custom decals or authored unique graffiti for a later pass.

## Trial import, not production integration
1. Keep `textures/` next to the FBXs. Import **one** FBX through Studio's [3D Importer](https://create.roblox.com/docs/art/modeling/3d-importer) into a blank local place first. The Blender coordinates and validated source dimensions are in intended studs, centered on global (0,0) at Z=0. Compare imported width to a 30-stud test pad before choosing the Studio import scale; importer conversion was not tested. Do not rotate or individually recenter chunks, as their relative transforms make the building.
2. Anchor the group. Treat all imported pieces as display geometry first: disable collisions for signs, cables, props, glazing and trim. Add simple anchored collision boxes for foundation, major wall shells, any permitted rooftop access and bridge walkway. Keep the market corridor clear. FBX does not carry reliable Roblox collision settings, and no physics or vault path has been tested. No interiors, actual walkable fire escapes, light rigs, runtime hierarchy, or Roblox NPC/interaction scripting are supplied.
3. Materials are grouped by name. Manually attach the corresponding `<family>_color.png`, `<family>_roughness.png`, and `<family>_normal.png` to [SurfaceAppearance](https://create.roblox.com/docs/art/modeling/surface-appearance) after importing those textures if you choose to upload them. Blender PNGs are loose assets; do not assume PBR or emission migrates from FBX automatically. Check normal orientation against an angled light and confirm UV repeat. The Blender scalar metalness and emission values are preview/source material intent, not guaranteed imported properties. A Roblox material/Neon layer or separate emissive mesh may be appropriate for selected signs after review.
4. Keep the detailed variants for hero plots. Consider merging by material for tile budgets only after a real engine profiling pass; use fewer instances or simplified far-distance shells for the rest of the city. The package is not drop-in Roblox performance certification. No Roblox upload, render, playtest, commit or modification to existing city files was attempted.

