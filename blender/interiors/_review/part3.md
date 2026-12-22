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
