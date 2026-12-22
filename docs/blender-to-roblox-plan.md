# Blender (Dot + interiors) -> Roblox plan

Inputs: `blender/dot_queue_out/<job>/` (materials, props, buildings) and `blender/interiors/` (rooms, facade kit).

## Scale decision (needs Thomas)
Dot's buildings are real-life metres (hospital plot 72x48 m = 3x2 catalog tiles of 24 m). Characters are 5 studs tall, so 1 m = 3.57 studs. Current city tile is 40 studs, so a 24 m tile is ~86 studs. Options:
- A (recommended): import at 3.57 studs/m and rescale the city grid to tile ~86 studs (travel distances x2.1; bases, Beacon radius, cover clearing, flyovers need retuning). Interiors become properly walkable.
- B: keep the 40-stud tile (1.67 studs/m): doors ~3.5 studs, interiors not enterable. Exteriors only.

## Pipeline per building (one slice first: hospital)
1. Blender headless: apply scale 3.57, Z-up -> Roblox Y-up, split any mesh >20k tris, merge textures per material family, export FBX.
2. Studio 3D Importer (batches of <=6 FBX), save place, read mesh asset ids.
3. Upload PBR PNGs (albedo/normal/roughness) -> SurfaceAppearance entries under ServerStorage.TexSA in `default.project.json` (SurfaceAppearance ColorMap cannot be set from scripts).
4. Generate `src/shared/<Name>Data.luau` from the Studio-saved place + Blender manifest (same method as OvergrownData: part name -> bbox, mesh id, size, pos).
5. `Templates.luau`: place shell + interior, invisible collision hulls from manifest `colliders`, PointLights from manifest `lights` (Lantern_*/Sign_*/Blade_* parts keep colour switchable).
6. Playtest in a light `rojo build` place, not with Rojo connected to a heavy place.

## Known limits
- Rojo connect wipes imported Workspace models; meshes must load from asset ids at runtime.
- Import takes ~1 min per FBX; 12+ Dot buildings x (shell + interior) is hours of GUI time. Open Cloud asset upload (needs an API key from Thomas) would automate it.
