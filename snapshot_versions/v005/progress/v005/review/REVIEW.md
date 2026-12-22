# REVIEW of Dot bld_* jobs (orchestrator, 2026-12-22)

Judged against agent-system/dot-queue/THEME.md + refs/ (8, 9, 10, 12, 13) and Thomas's rules: NO BRICK (cement, metal,
futuristic panels), dense layered facades, glyph blade signs, cable clutter, wet ground, haze, practical lights
(warm interior vs cool street, sparse).

**Verdict: 0 PASS / 27 REWORK.** Closest: bld_clinic_v2_rework, bld_hospital, bld_transit_hub (interior), bld_industrial_landmark (kiln interior).

## Fixes that apply to EVERY job
1. Missing outputs: bld_rowhouse, bld_safehouse_v2_rework, bld_small_warehouse, bld_community_center, bld_corner_store,
   bld_detached_house_v2_rework, bld_light_factory have source only. Build, export the FBX and manifest, and render previews before re-submitting.
2. Facades: copy the density of `blender/interiors/scripts/facade.py` (see `blender/interiors/_demo_street/*.png`).
   It provides window grids with frames, cornices, fire escapes, stacked balconies, AC units, roof tanks/antennas,
   cable swoops, and glyph blade signs. A flat slab with a texture fails.
3. Signage: at least 1 billboard and 2 blade signs per building, with invented-glyph textures. Emissive panels must be separate
   meshes named Sign_* / Blade_* / Lantern_* with a colour parameter. None of the current jobs has visible signs.
4. Ground: wet cracked asphalt/concrete with real puddle decals (low roughness, soft edges), kerbs, trash and leaf litter.
   No grey checker.
5. Interiors: near-black everywhere. Add warm practical lamps (visible fixtures) plus a cool smog fill through openings,
   and dress the rooms with scavenger props (Poly Haven CC0 ids are in blender/interiors/ASSETS.md).
6. Keep MeshParts split by material and role (do not merge everything into a few meshes); 20k tris per part max.

# Art review part 1 (vs THEME.md + refs 8, 9, 10, 12, 13)

Common failure across the batch: shells are massed boxes or slabs with some applied bits. None has the dense layered facade of refs 9, 12 and 13. Common gaps:
- No window grids with frames and mullions.
- No full-height fire escapes.
- No stacked balconies.
- No roof water tanks or antenna clutter, except the data center tanks.
- No cable swoops that cross the street.
- No glyph blade signs or billboards. Only generic `Lantern_*` markers exist.
- No wet ground or puddles, and no haze depth. Every preview uses a flat grey-green backdrop on a dry tiled plane.
- Interiors are near-black rooms with one bulb and no props. None has the warm interior against cool street split.

## bld_boarded_building — REWORK
- Candidate r3 (only the r2/r3 folders have previews; r3 is the latest) is a single 2-storey slab with 5 window holes. It reads as a bunker box with a texture, not a ref 9/10 facade. Rebuild it as a narrow 4-5 storey slum tenement, 6-7 m wide and 14+ m tall. Stack a recessed window grid 3 bays wide by 5 floors high, with frames and sills. Board or shutter about 60% of the bays and leave about 10% lit.
- Add real depth layers: balconies on balconies, 2-3 cantilevered slabs with rails, a rusted fire escape zig-zag on the full height, and a corrugated metal infill panel on the top floor (ref 10).
- Put roof clutter on top: water tank on legs, 2-3 antennas, AC units, a stair bulkhead. The roofline is currently a flat parapet.
- Add a perpendicular blade sign (`Blade_*`, emissive, glyph panel with 1-2 dead glyphs) and a hand-painted vertical sign. The current plaque is dots on a plate.
- The 6 grep hits on Lantern_/Sign_ are only in the script. Verify the FBX object names; the preview shows no emissive part.
- Replace the sparse wire bundle with 3-5 swooping cable runs to the pole and neighbouring walls (ref 10).
- Ground: wet cracked slab with puddle patches. Add crates and trash bags at the door, and a shutter or board over the entry so it feels barricaded.
- Interior (threshold preview): an empty black room with a bare lit doorway. Add warm bulb pools and bedroll or barricade props, and make the interior warm against a cool street.

## bld_capitol_beacon — REWORK
- Geometry is a low (about 4 m) one-storey slab, 24 m plot, with vertical-rib wall panels and pilasters. It reads as a bunker or substation, not a capitol or beacon. The only vertical is a small timber A-frame tower. Make the silhouette the landmark: a 6-10 storey stepped or tapered cement and metal mass, so it fades into haze (aerial perspective rule).
- Add a real beacon: a tall mast with an emissive lantern housing `Lantern_*` (pale yellow), plus guy cables and an antenna cluster. Currently the beacon is a tiny box on timber.
- The front facade has no window grid. Add framed windows in rows, a cornice-replacement band of conduits and vents, and AC units and balconies. Vertical ribbing alone repeats the same texture.
- No Sign_/Blade_ parts: add a large vertical billboard or blade with glyph lettering (ref 8 tower, ref 13 right side).
- Roof is a flat plate with 2 tanks and 4 boxes. Add layered roof tiers, tank cluster on stilts, and cable swoops to adjacent poles.
- Ground is a dry paver tile with soft blotches. Make it wet cracked asphalt with puddle reflections and a few rubble piles.
- Interiors (3 of 5 previews) are tidy empty rectangular halls with a blue panel band. Drop the blue-grey tile band (it reads as brick-pattern or sci-fi tile), add junk, and keep the warm bulb against dark.

## bld_city_landmark — REWORK
- Best structural idea of this batch. The stepped 4-tier ziggurat has a recognizable silhouette and balcony rhythm. It still reads as a repeating grid of identical window boxes and balcony shelves, with no variation. Break the symmetry: remove or board 30-40% of bays, shift floors, add collapsed corners with rebar and daylight.
- Facade has plaster-looking vertical boards at the base. `plaster_*` material is in the pack, which is off-theme (no masonry or plaster). Replace with cement or ribbed panels.
- Add what is missing from refs 9 and 12: full-height fire escapes, shutters, AC units, laundry and antennas, rooftop tanks. The crown (the roof) has only 4 timber A-frames.
- Landmark needs a signature: a huge vertical glyph billboard and 2-3 blade signs, emissive and named `Sign_*`/`Blade_*`. The 8 `Lantern_*` markers are not visible in the exterior preview.
- Street level: base is a plain dark band with 6 vent louvers. Add shuttered shopfronts, awnings, crates, a wet cracked street and puddles.
- Interiors (entry corridor, relay room) are near-black. Raise exposure on the bulb, add practical lights and props, stair clutter, and some floor holes and daylight shafts.
- Keep the stepped massing; fix details on top of it.

## bld_clinic — REWORK
- This is the V1 clinic (candidate_base), a 2-storey rectangle with window holes and boxy sills. Superseded by bld_clinic_v2_rework; do not reuse it. It has no fire escape or signage and an empty black hallway as the interior.
- If it must be kept, merge it into v2 rather than polishing.

## bld_clinic_v2_rework — REWORK (close; best exterior in this batch)
- Strongest facade: 4 stacked levels with balconies, fire-escape stairs, AC unit, roof tank and vents, and an intake awning. Matches ref 9/10 intent. Keep it.
- It is still far too clean and boxy. Push it: add window grids per floor, shutters, cable swoops, and mismatched slab depths (the floors are near-uniform stacked plates).
- Facade material reads as dark green-teal flat panels with a few maroon shutters (maroon reads like brick or wood). Use rusted corrugated, perforated metal and cement panel seams; remove brick-coloured louvers.
- Signage: only a flat white intake header with plain bars. Replace with a hand-made glyph sign with a cross glyph, and a `Blade_` over the street. Emissive parts and manifest practicals: only 2 pale practicals in the whole building. Mark the intake header `Sign_`.
- Add street context: wet cracked ground and puddles with a warm spill from the intake into the cool street.
- Interiors (intake, triage, ward): clean pale-green cots on bare concrete with a single tube light. The theme asks for grim improvised triage: rusted frames, stained curtains on rails, IV stands, flooded floor patch, spill debris, and 2-3 dying practical lights with a warm cast.
- Stair preview: clean treads. Add rust, debris and a collapsed section.
- The upper facade tiers above the ward are staged and not designed for play; confirm they stay visual only.

## bld_community_center — REWORK (no output)
- Only `build_community_center_a.py` (198 lines) and SOURCE.md exist. There is no FBX, preview or manifest. Nothing can be judged visually.
- Required: run the build, export shell and interior FBX plus previews, then it can be reviewed.
- Spec to match THEME: interlocked slab tenements around a dark light-well, laundry lines, shared stairwells, shrine corner, communal kitchen. The facade must meet the common checklist.

## bld_corner_store — REWORK (no output)
- Only `build_corner_store.py` (107 lines) and SOURCE.md exist. No FBX, preview or manifest. SOURCE.md says "No Blender, preview, export". Nothing can be judged visually.
- Required: build and export. The script is only 107 lines, a size that suggests thin geometry. It must reach ref 10 density: half-down shutters, hand-painted blade sign with an emissive `Blade_*`, crate and bottle racks, awning, AC units, balcony stack above, cables, wet pavement.

## bld_data_center — REWORK
- The exterior is a stepped metal-clad box with blue-grey panel bands, 3 cooling tanks, 4 roof sheds and 6 loading bays. It is the most industrial and metal-consistent (no brick), but it is still large flat planes. The panel cladding band (blue-grey tile grid) reads as tile, not as ribbed or composite panels; swap in ribbed panel or perforated steel.
- Add the Ghostrunner ref 8 megastructure layer: conduit and pipe bundles running up the facade, cable swoops across the street, scaffold and container stacks at the loading dock, big vertical glyph sign, heat-vent steam.
- Roof: 4 identical sheds and 3 tanks. Vary the roof: add chillers, pipe runs, catwalks, antenna mast, damaged section with daylight.
- Add `Sign_`/`Blade_` named emissive parts (only 6 `Lantern_*` are present, all interior or porch practicals).
- Ground: dry tile; make it wet, cracked, with puddles and colour bleed from the dock lamps.
- Interiors are close to unreadable: the rack-aisle preview is almost fully black with rack frames barely visible, and the dry-control room has a plain pale wall with one window. Add dead server racks with cable runs, status LEDs (rare, practical), dripping pipes, a flooded floor patch, and a warm lamp pool so shapes read.
- The pack is 136k tris and ships both FBXs. The QA note says routes are unchecked (the offline Blender reimport was denied). Re-run validation before promoting.

## bld_detached_house_v2_rework — REWORK (no output)
- Only `build_detached_house_v2.py` (194 lines) and SOURCE.md exist. No FBX, preview or manifest. Nothing can be judged visually.
- Required: build, export and preview. Theme reinterpretation: cramped patchwork stacked slum dwelling with tin roof additions, barricaded entry, balcony and AC clutter, a blade sign, and a wet yard. Avoid suburban house shape.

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

# Art review part 3 (vs THEME.md + refs 8/9/10/12/13)

Global (all jobs with output): previews are chunky low-detail masses on a flat grey-green sky and a blurry tiled "wet" ground with no real puddles/reflections. Zero glyph signage, zero overhead cable swoops, no fire escapes, no real window grids with frames. Manifests contain only `Lantern_*` emissives. Several have `s_blade` / `s_cassettes` meshes, but none is named `Sign_*` / `Blade_*`, and none shows in the previews. No brick found (good). No FBX/preview outputs exist for rowhouse, safehouse_v2_rework and small_warehouse (source scripts + SOURCE.md only).

## bld_lowrise_apartment — REWORK
- r3 is 3 storeys of stacked boxes with 3x2 recessed window cells per floor, so it reads as a tidy modern block. Ref 9/12/13 want 5-8 storeys of dense layered facade. Add at least 3 more storeys and break the silhouette with setbacks and a stepped roofline.
- Add a real window grid: 5-6 bays per floor with frames, mullions, sills, a few boarded or shuttered, and about 1 in 10 warm-lit. Right now it is 6 big identical panels.
- Facade layers are missing: balconies on balconies (ref 10), fire-escape zigzag stairs with landings (ref 9/13), AC units (only 2 on the front), pipe and conduit runs, a roof water tank and antennas, cornice and panel-seam banding.
- Add blade signs and a vertical billboard with invented glyphs (ref 8/13), modelled as separate `Sign_*`/`Blade_*` meshes with a colour param. Current `s_blade` is invisible in the previews.
- Add overhead cable swoops from the pole to the facade and across the street (ref 10).
- Ground: the road is a flat tile with no puddles or cracks. Add cracked asphalt with puddle decals or glossy patches that pick up the lantern colour, plus kerb rubble, trash bags and a wrecked car.
- Interiors (lightwell, stair) are readable but nearly black. Raise the fill so the warm bulb reads against the cool shell, and add clutter (laundry lines, bedrolls, taped doors).

## bld_neighborhood_landmark — REWORK
- Best composition of the set (court plan, stacked terraces, shrine). The exterior is still low, flat and corrugated-green with no verticality. The street face is 2 storeys of boxes with AC grilles over a dark arcade. Raise the front blocks to 5+ storeys and add a taller landmark element (a tower or water-tank stack) so it reads from haze distance.
- Facade needs window grids with frames and shutters, fire escapes, laundry poles, cable bundles, rooftop tanks and antennas (ref 9/10). Currently only 2 tanks and AC louvres.
- The shrine (preview_08) is a bare concrete box with 4 white crosses. Add a hanging lantern string (red or pale-yellow paper lanterns, as `Lantern_*` meshes), offerings, a roof canopy and a glyph plaque.
- Add `Sign_*`/`Blade_*` glyph signs over the arcade, plus a hanging sign cluster (ref 10/13).
- The courtyard floor is dry and flat, and the interior floors have no puddle gloss. Add a flooded planter and puddles with bulb colour bleed.
- Lighting is too even. Pick 5-8 practical bulbs (lantern, kitchen fluorescent, shrine) and leave the rest dark. Keep the warm interior against a cool street.

## bld_power_substation — REWORK
- The silhouette has a good idea (cooling tower, cable-fed transformers, pole line) but it is low and flat-roofed, and the blue-grey tiled panels look like a toy. Raise the tower, add a visible rusted gantry or lattice with insulator strings, and add hanging cable swoops from the pole to the building (ref 8).
- Facade is 3 bays of blank wall with 3 small awnings. Add vent banks, conduit bundles, warning plates, caged ladders, hazard stripes and glyph signage as separate `Sign_*` meshes.
- Add the wet ground, with puddles around the transformers and oil sheen. Add a rusted perforated plate walkway (ref 8) and cracks.
- Interiors (relay room, watchroom) are nearly black boxes with panel cabinets. They need a visible practical (a dying fluorescent, one lit terminal panel), cable trays, leaking-pipe drips, and 3-5 `Lantern_*` emissives that actually render. Right now the cabinets are just dark.
- Vegetation and graffiti are thin. Add roots on the walls and moss streaks to match ref 9/12.

## bld_rowhouse — REWORK (no deliverable)
- No FBX, previews or manifest, only `build_rowhouse_a.py` (r1, r2) and SOURCE.md. Nothing to judge visually, so it cannot pass.
- Re-run the build and export shell+interior FBX, manifest and 4-6 previews (street, section, upper room).
- The SOURCE brief ("compressed passage, canopy layers, steel braces") must show up as stacked illegal extensions: tin roof additions, tacked balconies, blade sign, AC clutter, barricaded door, cable swoops (see THEME rowhouse line and ref 10).

## bld_safehouse_v2_rework — REWORK (no deliverable)
- The source script exists, but SOURCE.md says "exports, walkthrough, viewport visuals unverified" and there are no previews or FBX. Execute it and ship outputs.
- It should read as a hidden reinforced bunker flat with one pale lamp and a barricaded door. The brief calls the external facade stair scenic only. Make the interior route stairs real and verify tread and path samples in the manifest.
- Facade needs the same layering as the other jobs (glyph blade sign, conduit, AC, shutters). Wet cracked ground with puddles needs to be in the preview scene.

## bld_signal_core — REWORK
- The exterior is a 3-tier ziggurat of vertical-ribbed panel with identical louvred window boxes on a regular grid. It reads like a clean sci-fi bunker, which fails "tidy". Break the symmetry: offset floors, add illegal extensions, rusted lattice on the sides, cable bundles dropping from the dish and from the roof.
- The dish is a good silhouette piece. Add guy wires, a rooftop antenna cluster, a beacon (a dim `Lantern_*`) and a lit warning sign.
- Facade needs glyph blade signs and billboard panels (ref 8 tower), fire escape or service stair, pipe runs, and boarded and shuttered windows between the louvres. Louvres are currently the only window motif.
- Ground is blurred tile with no puddles or rubble. Add street clutter and wet reflections, and a street wall or fence.
- The upper relay room is believable but under-detailed: add wall-mounted cable looms, dead terminals with one lit screen, a floor drain, scorch marks.

## bld_small_warehouse — REWORK (no deliverable)
- Only `build_warehouse.py` and SOURCE.md exist, with no render, export or manifest (SOURCE.md: "No render/export/reimport... triangle count / roof clearance / walking not verified"). Build it and produce previews and FBX.
- Dense layered facade needed: 8 loading bays with mismatched hand-patched shutters, hanging blade signs, a rooftop tank and vents, exterior pipes and AC stack, overhead cable swoops, container stack or forklift wreck outside (ref 8, 9).
- Wet cracked yard with puddles, a single warm bay lamp against cool haze, and one "last habitation" camp corner.

## bld_transit_hub — REWORK
- Strongest interior in the batch. Platform truss and train car (preview_04) have good depth and the right ruined-industrial mood, though the platform surface is a flat planked plane. Keep the truss and train.
- The exterior is a flat grey-green strip with a few AC boxes and a curved roof of tiled panels. It lacks height and layers. The street front (preview_01/02) is a low blank wall. Add a clock tower or tall signage mast, a big vertical glyph station sign, blade signs, hanging cable swoops, billboards on the flyover, and stacked stair and ticket annexes.
- The "flyover" is not readable in the shot. Make the elevated roadway deck with piers and railings clearly visible (ref 9 elevated roads, ref 8 megastructure) and add lamps along it.
- Wet ground: the road gets a blotchy highlight but no real puddles. Add puddle decals, cracked asphalt, parked wrecks, and a warm entrance bulb and a window lit against the cool street.
- Manifest has 6 `Lantern_*` and 5 lights. Make sure the exports name the sign meshes `Sign_*`/`Blade_*`.
- Fill light is too uniform (grey haze on everything). Push chiaroscuro: darker shell and one or two bright practicals.

## bld_warehouse_hub — REWORK
- Exterior is a long blank corrugated slab with a few AC boxes and a lone dock canopy. Right now it is a box with a texture (the explicit fail). Add stacked loft offices, loading-dock canopies at different heights, pipe and duct runs, a roof tank and vent stack, cable swoops from poles, and a tall glyph billboard or blade sign.
- The ripped roof (preview_02) is fine as a hero feature, and a good "daylight through holes". Add dangling debris, cables hanging through the hole, and vine drape.
- Interior racking and forklift are chunky and toy-like (round cartoon wheels, uniform crates). Replace them with rusted perforated shelving, tarp-covered pallets, a toppled rack, and a spill with oil puddles. Dark unlit corners are good but add 1-2 visible practicals (fluorescent tubes, a caged lamp) that cast pools.
- Ground: no puddles on the approach. Add cracked wet asphalt with the dock lamp's colour bleeding, trash, crates, and a wrecked truck (ref 9/12).
- Scale and haze read: strong long silhouette is good. Add a stack tower or a gantry crane at one end so it holds up in distance haze.


## How to act on these reworks (no need to ask the orchestrator)
- Accepted benchmark to match: `blender/interiors/grocery/grocery_ext.png` (built by `blender/interiors/scripts/bld_grocery.py`).
  It uses the facade kit `blender/interiors/scripts/facade.py`. `F.tenement`, `F.fire_escape`, `F.balconies`, `F.ac_units`,
  `F.roof_clutter`, `F.cables`/`F.pole`, `F.blade_sign`/`F.billboard`/`F.lantern` and `F.street`/`F.fog` are reusable as-is.
  The base library is `blender/interiors/scripts/ilib.py`.
- The five *_v2_rework jobs already have a facade-kit, brick-free version in `blender/interiors/<id>/`. Each has an FBX, a manifest and
  full-quality PNGs, and is under 150k tris. Start from those rather than from scratch:
  clinic (148k), grocery (128k, accepted), safehouse (141k), garage (146k), detached_house (147k), plus workshop (102k).
  Known remaining issues with them:
  - clinic: concrete_panels reads like stone block on the neighbours. Swap to `precast_concrete_wall`/`metal_plate`. Waiting room: remove the white column and grime the chairs. Make the ward curtains real cloth.
  - garage: PNGs predate the poured-concrete wall swap, so re-render. Use `ext_bays` as the hero view.
  - safehouse: the lower corrugated cladding is too light. Neighbour tenements are plain, so use `F.tenement` balconies and fire escapes on them.
  - detached_house: panels are still mid-grey (dark <= .3, add rust streaks). Tint the lantern warm.
  - workshop: the street foreground is flat (add puddles and trash). Make the shutters clearly half up. Increase the forge glow and scorch decals.
- CC0 sources for every material and prop family: `blender/interiors/ASSETS.md` ("Ready-to-use sources by family" plus per-building sections).
  Hero props with no CC0 source: `blender/interiors/dot_briefs/props_megaslum.md`.
