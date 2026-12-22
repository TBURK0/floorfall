# Art review part 2 (vs THEME.md + refs 8, 9, 10, 12, 13)
Common to every FBX job here: bakes into a handful of merged meshes (s_shell, s_roof, i_props...). Only Lantern_* exist as emissive parts; zero Sign_/Blade_ parts (except factory_polish's single `Blade_DockMarkerOld`). Every street render is one grey fog + flat checker/blotch ground: no wet specular, puddles, haze depth or warm/cool split. Interiors are near-black with props floating in an empty box.

## bld_factory — REWORK
- Long dock facade (preview_01) is a flat green corrugated slab on a concrete plinth: a box with texture. Break the 72 m wall into 6-8 bays, each a different panel type (ribbed, perforated plate, cement precast), with stepped heights and bolted-on extensions (ref 8 container stacks, ref 12 window grids).
- No signage. Add a tall vertical blade sign with glyphs, a rusted gantry billboard and 3-4 Blade_/Sign_ parts. Each must be a separate mesh with its own colour parameter.
- Roof (preview_02) is clean parallel stripes. Add roof tanks, stacks, antennas, ducts and cable swoops (ref 8) and break the silhouette so it fades into haze.
- Interiors (04, 10) are unreadable black. Add warm practicals (5 Lantern_ is too few for 72x48 m), shafts of cool daylight through the roof tears, volumetric haze, perforated steel plate floor (ref 8).
- Props are blocky tiled "lego" presses and lockers. Bevel and add pipe runs, drip stains, hanging cables.
- Ground: add wet cracked asphalt, puddles, drain grates, debris, vehicles. It currently reads as a grey checker.
- Split the 117k tris so the shell carries real detail, not the 5 donor crane/drill meshes (~60k).

## bld_factory_polish — REWORK
- Only adds louvres, cables and a dock marker. Preview_polish_dock is still a flat wall with 2 shuttered holes and one lit door. The wall above is untouched green sheet.
- `Blade_DockMarkerOld` is a 44-tri stub, invisible in the render. Make a real 3-4 m perpendicular glyph blade sign with a pale-yellow emissive panel and a Lantern marker.
- Add the missing layers: stacked AC units, conduit bundles climbing the wall, fire-escape or catwalk with ladders, balconies-on-balconies (ref 10), overhead cable swoops spanning to the opposite side.
- Process view is unchanged from the base and still black. Fix lighting (see bld_factory).
- 40 of the objects are "Sagging dead service cable.NNN" and 44-tri bolts. Join them into a few named parts and move them where the camera sees them.

## bld_fuel_depot — REWORK
- Exterior (preview_01) is a low suburban-looking shed with a flat awning and a tiny office on top. It reads tidy and empty. Raise the mass and stack extra floors.
- Add dense facade: window grid with frames and bars (ref 12), shutters, AC units on every wall (not just 5 on one side), cable runs and a blade sign (s_blade is merged and invisible in renders).
- Tank yard (preview_02) is two clean cylinders and one gas bottle on an empty checker plain. Add a pipe rack, gantry stairs, hoses, bunding wall with puddles, rust streaks, leaning drums, a gantry canopy with sign.
- Interiors (03, 05) are bare empty rooms with two boxes. Add clutter, a desk, a dead terminal, a hanging lamp with a warm cone. They fail "hurried last habitation".
- Only 4 Lantern_ parts. Add a Sign_ light box over the dock and warm window glow on the upper floor against the cool street.

## bld_garage_v2_rework — REWORK
- r2 street preview is a bare concrete post-and-slab frame (columns, slab plates, a few AC boxes and 2 water tanks). It reads as a parking-structure skeleton, not a dense facade. No walls, shutters, window grids or cladding.
- Infill the frame with metal and panel cladding, rolldown shutters on the bays, glazing grids, signage and hung cables. The "stacked balconies" need rails, laundry and tarps so they read as inhabited.
- Water tanks and stair are fine in concept. Add antenna clutter and a Blade_ glyph sign (source claims one; none visible).
- Pit/stair interior (preview_pit_stair) shows void grey sky through the floor. Close the envelope: it is not a room. Add the missing office and pit, and warm interior against a cool street.
- r3 is source-only (no render). Render it and re-submit with FBX plus manifest. Currently only r2 has a manifest with 0 triangles evaluated.
- Ground is a flat slab. Add wet asphalt, oil puddles and wrecks.

## bld_grocery_v2_rework — REWORK
- Street (preview_street) is a long flat dark-green box with scattered ledges. Small windows, thin ladder, 2 tanks. Not dense. Needs 3-4 stacked storeys of window grids, shutter bays and layered awnings (ref 10 shopfront rhythm).
- The shopfront should be the hero: half-down shutters, crates and bottle racks on the pavement, hand-painted vertical blade sign with glyphs, a lit window. Currently one dark door and one ceiling strip.
- Source says "blade signs" but no Sign_/Blade_ part exists in the manifest (only 'Lantern_Glow_PaleYellow' markers). Add them as separate meshes.
- Interiors (sales, receiving, office) are black rooms with a lone table or empty shelves, with brick-free but clean tile. Add looted stock, toppled shelving, a till counter, makeshift partitions and rot stains. The pale-yellow practical should visibly pool.
- Cable swoops across the facade are only a few thin lines. Triple them and add a conduit riser.
- Manifest triangles_evaluated = 0. Report real tri counts. r3 is source only: render it.

## bld_hospital — REWORK
- Exterior (preview_01/02) is the best of the batch (3 stacked floors, window rhythm, roof plant) but is a tidy institutional block with uniform windows. It reads like a clean 1970s clinic, not a megaslum ruin.
- Break uniformity: boarded and broken windows (about 30%), a few lit warm, bars (ref 12), shutters, mismatched jury-rigged extensions, fire escape, laundry, wires, a big glyph blade sign "+".
- Roof (preview_02) is bare. Add water tanks, antennas, ducts and tarp shelters (ref 9 rooftops).
- Interiors: ward (04) is decent (beds, curtain). Triage/hall (03) and the basement are vast empty black halls, and the "operative kit" is five plain cubes with cylinders. Rebuild those as real equipment with cables, stains, flooded floor with reflection.
- Ground is a grey checker with no wet look. Add cracked asphalt, puddles and an ambulance wreck.
- Keep the polished panel seams. This is the nearest candidate to passing after another facade pass.

## bld_hospital_polish — REWORK
- r2 approach render: the canopy and a bank of cables are a real upgrade, concrete columns have scabbed texture and a broken window. Still only a frontage overlay.
- Add: a sign (the "chevron" strip over the canopy reads as ornament, not signage). Make a lit vertical `Blade_` plus a hanging Lantern at the entry.
- Make the upper 3 floors match: boarded windows, AC units, balconies. The overlay only fixes the ground band.
- Intake interior is a black hall with 2 couches. Add pools of warm light on the floor, a reception counter, stacked chairs, blood-stain/graffiti scavenger marks.
- Wet ground: puddles beyond the kerb with reflected canopy light.

## bld_industrial_landmark — REWORK
- Kilnworks from street (preview_01): a ribbed-steel box with sawtooth roof, one chimney, one vent panel and a window-less wall. Needs landmark verticality: a tall chimney stack, kiln tower, silhouette that reads from afar in haze (the brief calls it a landmark).
- Wall detail is one green panel with 4 grey squares and louvres. Add overhead pipe bridges, gantries, hanging cable swoops (ref 8), vertical sign with glyphs, scaffold/container stacks.
- Kiln interior (preview_05) is the strongest asset in the batch: riveted tank, pipe and valve. Reuse that quality on the exterior.
- Entry corridor (preview_03) is a blank corrugated block in a bare cell. Add equipment and a lit practical with a warm pool.
- The "kiln heat ring" glow is not visible on the exterior. Add one hot pale-yellow slot or vent (Sign_/Lantern_) so the landmark has a focal light against cool fog.
- Ground, wet, puddles: same checker plain as the rest.

## bld_light_factory — REWORK
- Source-only: build_light_factory.py and SOURCE.md. No FBX, manifest, preview or tri count, so there is nothing to approve visually.
- Run the Blender build, export shell and interior FBX, and render at least 1 exterior and 2 interiors.
- SOURCE.md claims "scabbed shutters", sawtooth roof and Kenney Factory Kit donor machinery. When rendered, check against the common failures above (flat sheet walls, no signs, no wet ground).
- Make sure the emissive parts are named Lantern_/Sign_ and included in the manifest.
