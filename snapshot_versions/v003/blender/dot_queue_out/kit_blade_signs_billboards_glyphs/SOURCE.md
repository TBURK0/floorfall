# Provenance
All geometry, procedural wear and invented lettering authored from scratch in the candidate Blender source. Approved catalogue search turned up ambientCG Sign027A (a PBR surface only) and Poly Haven street_lamp_02 (Victorian gaslamp construction, unsuitable for this industrial lantern family); neither was embedded. No third-party fonts, logos, display art, meshes or photos copied. Exact source script only; no finished package/approval claims.
## Local CC0 texture binding
- Folded steel and bracket oxide: adjacent mat_corroded_steel_plate, deriving from https://polyhaven.com/a/rusty_metal_sheet (CC0 https://polyhaven.com/license), 2 m repeat/1024 px per meter.
- Blank worn front face: adjacent mat_painted_metal_panel_worn unmarked albedo with compatible NormalGL/Roughness, deriving from https://polyhaven.com/a/green_metal_rust (CC0 https://polyhaven.com/license), 1 m repeat/2048 px per meter. Invented glyphs are separate geometry, not inherited artwork.
- Dead display housings: adjacent mat_futuristic_composite_wall_panels, deriving from https://ambientcg.com/view?id=MetalPlates016A (CC0 https://docs.ambientcg.com/license/), 2.4 m repeat/~853 px per meter.
- Adjacent mat_mossy_concrete_wall from https://polyhaven.com/a/concrete_moss (CC0 https://polyhaven.com/license), 3 m/~683 px per meter, verified/planned for contextual wall only and not bound to signage.
- Albedo sRGB, NormalGL and roughness Non-Color. UV coordinates are projected in meters onto the dominant face plane; physical repetition, shell orientation, seams and downstream baked/FBX export require visual review. Practical metadata is assigned to pale-yellow sign strokes and lantern sleeves only; all billboard modules and dark variants have no emission. No normalization, rendering, packaging or Studio was run. Future reviewed outputs stay under this candidate folder.


## R2 review additions
Blade wall shoes are connected to the deeper brackets; cabinet has four mounted feet, lanterns seat against actual overhead mount plates. Review wall/ceiling surround is preview only. Atlas sample is individual invented glyph geometry, not yet a flat baked alpha atlas. Readable proprietary/real text excluded. Existing CC0 2K texture provenance unchanged.

## R3 atlas and fixture manifest
Original glyph stroke layouts were hand authored; raster atlas is transparent RGBA (white-ish neutral coverage, antialiased), 2048 x 2048 with an explicit 4x4 layout (16 original glyphs, first five preserve original shapes as variants). `glyph_atlas_layout.json` uses lower-left Blender UV orientation, sized 512 px cells and 28 px inset safe bounds; image file is in textures. RGB is sRGB and alpha is straight linear edge coverage. Original geometric glyphs are retained, not copied logos. Two separate metadata empty sockets correspond to the pale blade and pale lantern; dark and dead fixtures get no socket and no emissive material. No prior stages touched.

## R4 FBX material correction
The R3 fresh import found only six bound images because FBX ignored diffuse through MixRGB. This exact revision connects the canonical desaturated local 2K Albedo images directly to Principled Base Color for all modeled surfaces; NormalGL and Roughness wire as before. Existing atlas, provenance, fixture empties, and geometry retained. R3 source/output/failure left intact.
