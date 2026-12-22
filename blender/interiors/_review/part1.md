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
