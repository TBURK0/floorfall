# OUTSIDE THE WALL — PLAYTEST 19
## Collision hardening, reusable architecture kit & real CC0 3D furniture

**Status:** Implemented in `main`, code-level tests passed. Live browser performance and visual QA are still required.  
**Scope:** First production-quality foundations, not a completed realistic-city art pass.

### Why this pass was necessary
Playtest 18 made multi-storey, enterable buildings possible, but the visual shells and physics were mismatched. The player could tunnel through narrow walls at speed, jump through overhead slabs, and get trapped when a chunk swapped an occupied interior back to a single exterior cube. Some entrances also faced immediate partitions. The architecture was predominantly flat boxes.

### Changes that are actually implemented
**Collision and movement safety**
- `public/world-physics.js` contains a 2D continuous (swept) circular-player versus AABB solver for horizontal movement, including **diagonal** corner impacts and sliding. It uses the existing player movement velocities; no Playtest 14 tuning defaults were changed.
- `ceilingHit` stops upward player penetration through upper floors, roofs, lintels, and colliders, with a 2.05m standing height and a 0.36m horizontal radius.
- `cameraSurfaceFraction` prevents the spring camera ray from crossing horizontal floor plates; basement camera clipping uses the real local ground height rather than treating y=0 as everywhere.
- The building streamer's interior activation system **pins the currently occupied building**, preventing it from being converted back into a solid cube while a player is in the room, basement, or on the roof.
- Ground-floor east/west entrances no longer intersect the central room divider. Main corridors line up with the street-facing doorway, and broken glass colliders are separate from true wall openings.
- World-mode debug toggle **F6 / SHOW COLLIDERS** renders collision solids in cyan and walkable floor slabs in amber. Use this to compare the modeled geometry with what the player actually collides with.

**Exterior architecture**
- `public/building-architecture.js` is an original procedural component kit: foundation/plinth, roof edge and parapet, corner trims, door-aligned canopies and posts, framed window bands, metal roof pipes/ventilation, shop details.
- **Residential**: distinct sloped gable roof planes with corresponding walkable roof ramps, chimneys, porch supports, window casings and sills, small human-scale furnishings at doorways.
- **Medical**: vertical facade ribs, emphasized entry canopy, service bands, rooftop HVAC equipment, dedicated foyer lighting.
- **Industrial**: corrugated facade ribs, service ducts, roof machinery, factory gantry-like details and exhaust stacks.
- **Towers and civic**: floor bands, vertical fins, window treatments, parapets, rooftop installations.
- `public/world-textures.js` generates original 256px concrete/plaster, painted-steel and asphalt grain maps. World mode alone uses ACES tone mapping and calibrated render pixel density. Renderer groups details into instanced batches by material for streaming.

**Interior architecture**
- `public/building-interiors.js` now creates **true wall apertures**, including a central exterior doorway and upper-level windows with physical pane colliders. It no longer relies only on black rectangles pasted on solid cubes.
- Different decor and cover arrangements for homes, clinics/hospitals, industrial buildings, offices, shops and technical buildings.
- Medical buildings get a central circulation spine with multi-room ward entrances and emergency signage/lighting; ground-level side entrances have a cross-lobby opening.
- Every level keeps physical floor platforms, roof access where generated, switchback stair/ramp geometry and occasional underground service spaces.
- Furniture primitive meshes are no longer erroneously rendered with emissive lamp materials; windows, walls, steel, floor plates, light fixtures and workstations are separated.

**Actual open-source GLB assets, not just recommendations**
- Eight small, actual self-contained models are vendored in `public/assets/kenney-furniture/*.glb.b64`: single/double beds, sofa, table, desk, bookcase, bathroom cabinet, bench.
- Models are from the **Kenney Furniture Kit**, CC0 1.0; converted GLBs sourced from the published open catalog [Hidencod/tge-assets](https://github.com/Hidencod/tge-assets), and compared byte-for-byte in their base64 representation against that catalog's source files when imported.
- Our `public/cc0-models.js` decodes the local base64 data into GLB and parses through Three.js `GLTFLoader`. It loads lazily as the player enters nearby interiors.
- When a GLB succeeds, its corresponding low-detail **visual** fixture is hidden; the already-tested, world-space primitive collision fixture remains in place. If GLB loading fails, the procedural geometry stays visible.
- No external GLB download is necessary at runtime. `?models=0` disables these assets to compare the procedural fallback or isolate performance.
- Original Kenney source/license: https://kenney.nl/assets/furniture-kit . Optional attribution is appreciated, not required under CC0. Check the pack's license again before external distribution.

### Why the models aren't yet realistic Resident Evil 2 remake quality
This is a **modular architecture foundation** with select real assets and procedural/low-poly geometry. It is not AAA-authored interiors, photogrammetry or full PBR texture art. Instancing, consistent scale, safe collision and repeatable generation come first. The next visual leap requires actual high-quality architectural GLBs, material atlases, lighting, prop kits, decals and specific composition in each building archetype.

### CC0 libraries worth building from
| Source | Best use | License, source |
|---|---|---|
| [Kenney Building Kit](https://kenney.nl/assets/building-kit) | Modular walls, doors, frame and roof pieces | CC0 (official page) |
| [Kenney Modular Buildings](https://kenney.nl/assets/modular-buildings) | City and building variations, glTF | CC0 (official page) |
| [Kenney Furniture Kit](https://kenney.nl/assets/furniture-kit) | Beds, cabinets, desks, chairs — **eight already imported** | CC0 (official page) |
| [Quaternius Downtown City MegaKit](https://quaternius.itch.io/downtown-city-megakit) | Distinct detailed city facades, street furniture, city grids | CC0 (publisher page) |
| [Quaternius Modular Sci-Fi MegaKit](https://quaternius.com/packs/modularscifimegakit.html) | Capitol tech, lab corridors, doors and modular industrial rooms | CC0 (publisher page) |
| [Poly Haven](https://polyhaven.com/license) | Higher-quality licensed PBR concrete, brick, metal, worn interior surfaces, HDRI lighting | CC0 (official license) |

Do **not** rip or redistribute actual Resident Evil, Biohazard or H1Z1 models or textures. Use their readability, environmental storytelling, color restraint and rough urban-survival feel as inspiration only.

### Recommended one-building-at-a-time production workflow
Each completed building type should become a **reusable prefab** with visual/physics contracts, then be seeded into the ring map without hand-authoring every placement.

1. **Residential house (first proof):** roof and silhouette, structural doors/windows, legible interior room plan, staircase and basement, furniture and prop styling, sprint/wall jump and camera collision test.
2. **Hospital:** 3×2 land-cell compound, emergency entrance, lobby, ward corridors, treatment rooms, contaminated basement and distinct roof equipment; test both the side entrance and the ward doors.
3. **Industrial warehouse/factory:** wide loading bays, vertical gantries, upper catwalks and machine cover; verify large part carry routes and two-person movement clearance.
4. **City apartment/office tower:** real stair core, elevator shaft option, height variation and rooftop tactical approaches, with distance-LOD window impostors.
5. **Capitol compound:** bespoke architecture and silhouette, keycard doors, a power/Beacon chamber and captureable fabrication space.

**Prefab quality acceptance gate:**
- Visual footprint, stair geometry and collision use consistent meters; one door minimum of **3.2m clear width and 2.7m clear height** for a standard player (heavier cargo needs dedicated wider routes).
- Approaches, entrances, stair corners, windows and roof edges are legible at sprinting speed.
- High-speed straight and diagonal movement never skips a collider, and jumping from beneath a ceiling doesn't phase to the floor above.
- Camera never travels through floor slabs in standard third-person view or a basement.
- A building never desolidifies, re-solifies or pops while occupied; interiors and collision have persistent handles.
- Texture channels and colors maintain readable contrast, including dark, foggy and night-time gameplay.
- Per archetype: check GPU batches, triangle count, materials/draw calls and streaming times on a real target PC.

### Test and review procedure
1. In repository root, `git pull origin main`, `node server.js`.
2. Open `http://localhost:3100` → **GENERATE & EXPLORE WORLD**.
3. Select **DETACHED HOUSE** in the in-game **LOCATION INSPECTOR** and choose **VISIT SITE [T]**; turn on **SHOW COLLIDERS [F6]**.
4. Sprint and recoil-boost at walls from different angles. Go through the highlighted doorway; inspect furniture and window physical panes.
5. Jump beneath an upper floor; verify a head bump and fall, not teleporting through the slab. Climb to a roof, walk along the gable pitch, and try the basement.
6. Repeat using **HOSPITAL** and **SMALL WAREHOUSE**. Compare assets on `?world=1&seed=some-seed&models=0`.
7. Run `node tests/world-quality.test.cjs` after altering rooms, geometry, materials or collision code.

### Automated verification
- 25 seeded layouts, 9,997 building metadata records and 9,972 generated interiors checked with the pure-JS test harness.
- Tests cover the 18 essential POIs, consistent river/parks, deterministic layouts, finite geometry/colliders, clear doors, roof slope pairs, high-speed straight and diagonal wall contact, ceiling hit, and camera slab hit.
- World streamer was initialized in a mocked Three.js-like environment, spawned outer neighborhoods, streamed close and fog LOD, visited a hospital, toggled collision debug and unloaded without stale colliders.
- **These tests do not replace visual validation in a real browser**, especially when GLTFLoader parses the local GLBs and hardware GPU shaders/lights render textured geometry.

### Known remaining work
- Replace more primitive interior props with realistic licensed models and author a coherent floorplan + medical/industrial dressing pass per building.
- Switch final asset delivery from ASCII-base64 GLBs to native binary GLB once the source control upload pipeline supports it (runtime decode is fine for this small prototype, not ideal for production bundles).
- Improve exact collision for sloped/nonrectangular geometry and window-breaking; imported visual bounding-box shapes are still approximate colliders.
- Add performance telemetry and line-of-sight/occlusion culling; streamed exterior batch instancing is only part of overall optimization.
- Correct special-case architectural geometry or camera clipping revealed in live testing and add a regression test before expanding the catalog.

**North star:** Build one structure you can confidently sprint, jump, fight and scavenge *inside* before distributing it into thousands of procedural lots.
