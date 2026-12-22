# THEME BIBLE (overrides any "normal" reading of a building name)

World: the enclosed megacity ruin inside "the Wall": a Kowloon-Walled-City-density, high-tech-but-low-life collapsed megaslum, long abandoned, being eaten by jungle and smog. NOT a normal town, NOT suburbia, NOT a tidy neighbourhood, NOT a clean sci-fi set.

Every building and prop must read as: improvised, jury-rigged, stacked, illegal-extension, scavenged, structurally failing. Think: rebar-and-sheet-metal additions, exposed conduit bundles, tangled cabling, hand-painted vertical signs in faded kanji/latin, water tanks and AC units bolted on, dead terminals and salvaged server/tech junk, makeshift barricades, collapsed floors, daylight through holes, flooded basements, roots and vines through concrete, hanging moss, rust streaks, mold, puddles, fallen ceilings, scorch marks, and a few signs of hurried last habitation (bedrolls, barricaded doors, scavenger markings).

Palette: desaturated grey-green smog, rust brown, damp concrete, faded paint. Light: only a few dim pale-yellow sources (dying bulbs, one lamp). NO neon, no saturated colours, no clean showroom materials, no manicured lawns, no picket fences, no cute suburban house shapes.

Reinterpret "normal" types:
- detached_house / rowhouse / safehouse / boarded_building: cramped walled-slum dwelling, patchwork stacked rooms, tin roof additions, barricaded; safehouse = hidden reinforced bunker flat.
- corner_store / grocery / retail_block: looted warren stalls, shutters half-down, rotted stock, hand-painted signs, makeshift counters.
- neighborhood_block / residential_compound / community_center / neighborhood_landmark: dense interlocked slab tenements around a dark light-well, laundry lines, shared stairwells, shrine corner, communal kitchens.
- small_park / park / riverbank / plaza / civic_plaza / monument: overgrown cracked concrete courtyards swallowed by jungle, flooded planters, toppled statues, dead trees, tarps and scavenger camps; no benches-and-lawn.
- parking_lot / vacant_lot / storage_yard / rail_siding / construction_site: wrecks, container stacks, rubble, rusted rail cars, half-built concrete frames with rebar.
- clinic / hospital: grim improvised triage, rusted beds, curtains, flooded lower floors.
- towers / offices / hotel / government: skeletal, floors collapsed, wind through curtain-wall gaps, vines down facades.
- factory / warehouse / substation / data_center / fuel_depot / garage / workshop: heavy rusted machinery, dead server halls, leaking pipes, makeshift scrap forges.

## Visual rules (from Thomas; apply to every shell, interior and prop)
- Practical lights only: every light is a visible fixture (bulb, lantern, sign, vending machine, dying fluorescent). No ambient glow from nowhere. Emissive parts get a matching light marker in the manifest.
- Blade signs: perpendicular signs jutting out over the street/sidewalk on facades (hand-made, rusted, one or two letters dead).
- Light temperature split: warm pale-yellow interiors against a cool green-grey smog street.
- Wet-look specular on pavement/floors with colour bleed from the few light sources.
- Aerial perspective: shells must read well fading into haze (strong silhouette, simple distant mass, detail up close).
- Fenestration rhythm: window grid with a low lit ratio (about 5-10 percent lit), most dark, some boarded/curtained/broken. Never uniformly lit.
- Vertical stacking: AC units, pipes, balconies, antennas, tanks, cable bundles accumulate on facades; no clean boxes.
- Glyph signage: invented characters (not readable real text, no gibberish Latin) on signs.
- Chiaroscuro: mostly dark, accents bright and rare. If everything glows nothing does.
- Limited palette: charcoal/concrete base, desaturated green-grey smog. NOTE conflict resolved: the pasted cyberpunk guide says "two neon accents"; Thomas's standing direction is NO neon, so the single accent colour is pale yellow only.

## REFERENCE BOARD (Thomas, 2026-12-21): refs/ folder, 10 images. Every building, shell and prop must be judged against these.
What the references show (copy these qualities; builds currently do NOT look like this):
- Cyberpunk 2077 night streets (refs 4-7): tall stacked mixed-era buildings, overhead elevated roadways/flyovers, huge vertical billboards and blade signs with glyph/kanji lettering, red paper lanterns, dense neon accents on wet pavement with strong colour reflections, cars in the street, steam, trash bags, cool cyan shadow vs warm red/orange lights.
- Ghostrunner (ref 8): industrial megastructure, hanging cable swoops, scaffold/container stacks, rusted perforated steel plate floors, volumetric haze, strong colour split.
- Ruined dense city (refs 9, 12, 13): 5-8 storey cement/concrete tenements (NOT brick) with fire escapes, ornamented cornices, water tanks and antennas on roofs, AC units on facades, boarded windows, shutters, graffiti, cracked wet asphalt with puddles, rubble, abandoned cars, overhead wire clutter, aerial haze down the street.
- Hong Kong alley (ref 10): narrow canyon street, shutters, crates, bottle racks, dense overhead cabling, laundry, hanging signs, balconies stacked on balconies.
- Spider-Man NYC (ref 11) and mixed-era street (ref 13): concrete + metal + glass mixed heights, barred windows, window grids with a few lit, chimneys, storefront awnings.
Key point: these are DENSE, LAYERED, DETAILED facades with real architecture (cornices, fire escapes, balconies, shutters, signage, cabling, rooftop clutter) and strong lighting contrast. Flat boxes with a texture are a fail.
LIGHTING/COLOUR CONFLICT: the refs are neon-lit; the standing instruction is no neon / pale-yellow. Unless Thomas says otherwise, build the geometry and signage fully to this reference density, keep emissive sign panels as separate named meshes (Sign_*, Lantern_*, Blade_*) with a material colour parameter so colour can be switched between pale-yellow and neon later.

## NO BRICK (Thomas, absolute)
There is no brick in these games. Facade/wall materials are ONLY: poured/precast cement and concrete, metal (corrugated, plate, perforated, rusted steel, aluminium), and futuristic panels (composite cladding, ribbed panels, modular wall panels, glass curtain wall, display/sign panels). No brick, no brownstone, no masonry texture, no classic ornamental cornice in stone; ornament comes from panel seams, vents, conduits, signage frames and stacked utilities. Do not use mat_peeling_painted_brick anywhere; replace it with the panel/cement materials below.
