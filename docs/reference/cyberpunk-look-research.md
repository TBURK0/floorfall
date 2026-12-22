# Cyberpunk look: what it is, what makes it unique, what we steal

Photos reviewed 2026-12-20 (Wikimedia Commons, licences on the [board](cyberpunk-board.html)): Kowloon Walled City aerial (1989), Mong Kok night signs, Chongqing Hongyadong, Omoide Yokocho alley, Shanghai Pudong skyline. Written sources: shotkit, aesdes, 80.lv and Polycount environment-art threads, MPlus and Smithsonian on Hong Kong / Kowloon / Ghost in the Shell. The Ghost in the Shell link to Kowloon is documented (location photos); the Blade Runner link is looser.

## The core idea: "high tech, low life"
Advanced technology and corporate power sit on top of poverty, decay and crowding. The skyline is clean and lit; the street is cramped, dirty and improvised. Everything unique about the look comes from that contrast, not from neon alone.

## What the photos show (the vocabulary)
1. **Two classes of building.** Dark corporate monoliths with LED facades and one landmark spire (Pudong), versus accreted slum mass (Kowloon aerial: no streets inside, buildings fused, rooftops full of tanks, antennas, tarps).
2. **Light comes from signs, not streetlamps.** Mong Kok: vertical blade signs, overlapping, color-coded, each a different era of tech (old neon tube, new LED, billboard). Street lighting is almost absent.
3. **Layering and density.** Every surface carries something: signs, AC units, cables, pipes, awnings, laundry, scaffolding. Nothing is a clean wall.
4. **Verticality and stepping.** Hongyadong stacks terraces into one megastructure with a readable stepped silhouette. Heights vary a lot between neighbors.
5. **Narrow lanes under cables.** Omoide Yokocho: shoulder-width alleys, lanterns, awnings, overhead wires, wet ground that reflects the lights.
6. **Wet, dark ground and haze.** Reflections double the neon; steam and fog give depth and hide the far clutter.
7. **Restricted palette with one dominant hue per zone.** Teal/blue cool ambient against hot magenta/orange/red signs. Deep blacks, few midtones. Reds and ambers read as "human, cheap, local"; cyan and white read as "corporate, clean".
8. **Text is world-building.** Dense mixed-language signage (and brands) is half the look; unreadable-but-plausible text works.

## What makes it unique (versus generic sci-fi)
Not clean futurism. Tech is mundane, worn and patched; infrastructure is exposed (cables, vents, pipes); advertising is everywhere; light is colored and local; there is a visible class split in the architecture itself. Environment-art sources add: wetness must be consistent (a "rainy" scene with dry sidewalks looks wrong), clutter at ground level, and fog or steam so the eye has somewhere to rest.

## How this maps to our grid (proposal, not decided)
The existing generator (`public/map-generator.js`, 51x51 grid, 24 m tiles, four concentric districts, weighted filler) already gives the structure. Cyberpunk adds a **variant layer inside each plot**, deterministic from the seed:

| District (existing) | Cyberpunk role | Plot flavor |
|---|---|---|
| Capitol Beacon | The corporate spire, the one clean glowing landmark | Monolith + LED facade |
| Vertical City | Corporate and mega-block towers, sign canyons | Towers, arcades, sky-bridges |
| Industrial | Power, fabrication, black-market, vents and steam | Refineries, stacks, depots |
| Outer Neighborhoods | Kowloon-style accreted housing, alley markets | Stacked slabs, shanty tops, noodle lanes |

Per plot: pick a **building type** (existing weighted filler), then a **variant** from that type's set (footprint within the plot, height band, roof kit, sign kit, ground-floor shop kit, material/age, dominant hue). Variants are assembled from kits, not authored one by one: a facade kit (windows, balconies, AC, cables), a sign kit (blade, flat, billboard, hologram), a roof kit (tanks, antennas, helipad, shanty), a ground kit (shopfront, shutter, vent, stairs). Roads get an overhead-cable and wet-decal pass. A "budget" per district caps how many tall, emissive or high-detail plots a map may have so every seed stays playable and fast.
