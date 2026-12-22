# Outside the Wall — Playtest 17: Procedural City Blockout

**Build:** PLAYTEST 17 — PROCEDURAL DISTRICTS  
**Status:** First playable 3D map blockout with deterministic ring/grid layout and chunk-streamed structures. Not yet real interiors, NPCs, respawn pods, site ownership, or loot.  
**Approved movement:** All 37 Playtest 14 default values and Playtest 15 class abilities remain unchanged. Default movement sandbox remains available.

## How to play
1. Run `git pull origin main` and `node server.js` from the project.
2. Open `http://localhost:3100`, set **WORLD SEED**, click **GENERATE & EXPLORE WORLD**, and click **ENTER PROCEDURAL WORLD** when the spawn district is ready.
3. Or use `http://localhost:3100/map-preview.html` to inspect the full 2D schema and click **PLAY THIS SEED IN 3D**.
4. Move using normal Playtest 14 controls. **G** equips the laser scanner; left-click scans procedurally built structures and creates labeled pins. **M** opens the fog-of-knowledge tactical map.
5. Click **NEW WORLD [N]** (or press N in the 3D world) to generate a fresh city seed. **RETURN TO MOVEMENT LAB** restores the familiar arena.

## City structure — stable logical generation

`map-schema.json` and `map-generator.js` remain the source of truth:
- 51 × 51 cells, each 24 × 24 meters, active disk radius 24 cells (~576 m).
- Four concentric regions: Capitol Center (inner), Vertical City, Industrial, Outer Neighborhoods.
- Eight radial road corridors and four circumferential roads.
- 18 guaranteed special locations: six outer, six industrial, five vertical, Capitol Beacon in the center.
- One Signal Core POI per non-Capitol ring. These **map relays are distinct from the team's future carryable Core**.
- The rest of the lots are populated from each region's weighted filler percentages; the same seed yields the same map.

**World blueprint:** `public/world-blueprint.js` converts each generated lot into a stable prefab plan with dimensions, height, variant, surface color, POI metadata, open-lot designation, and chunk coordinates. It doesn't create Three.js meshes, so it is cheap to test many seeds without rendering.

### General 3D building sets (blockout)
| Ring | Procedurally instantiated forms |
|---|---|
| Outer Neighborhoods | Detached and row houses, corner stores, low-rise apartments, community buildings, garages, parks |
| Industrial | Warehouses, workshops, factories, substations, fuel depots, storage yards, infrastructure |
| Vertical City | Tall apartment and office towers, retail blocks, hotels, transit buildings, hospitals, data centers |
| Capitol Center | Government towers, checkpoints, civic plazas, monuments, central multi-part Beacon |
| Essential locations | Distinct top-mounted identity markers; Beacon spire and halo, Signal Core crystalline indicator |

Building footprint, height, simple facade windows, roof caps, and facade color vary deterministically by the map seed and lot position. These are placeholder massing models—not yet architectural interiors or fully individual building prefabs.

## Generation and streaming

`public/world-scene.js` handles rendering and streaming; it does not mutate the authoritative map data.

### Chunk rules
- One chunk = 6 × 6 grid cells = **144 × 144 m** at most.
- **Near zone:** Chebyshev radius ≤ 1 chunk around player; instantiate building bodies, roads, lot pads, roofs, basic windows and special landmarks. Register simple axis-aligned building colliders and laser-scanner targets.
- **Distance zone:** radius 2 chunks; render only dark, low-detail instanced building silhouettes, no colliders or windows. Fog significantly attenuates these.
- **Outside radius 2:** no chunk geometry is loaded at all. The seeded blueprint stays in memory.
- Chunk priorities: center/adjacent first, then distant silhouettes; up to two chunk changes per render update for streaming.
- Spawn vicinity's near chunks are built before the world becomes playable, avoiding walking through unloaded neighbors.
- Chunk meshes and collision registrations are unloaded/replaced as player travels.
- Building geometry uses Three.js **InstancedMesh** per chunk and layer. Instances are frustum-culled by computed bounding spheres to avoid rendering chunks outside the camera.
- The scene uses distance fog and a camera far plane sized for the streamed world.

### Perf rationale
All ~1,800 active grid cells and building/POI metadata are generated once as lightweight deterministic JS objects. **The game does not create ~1,800 detailed building mesh groups upfront.** Instead, near chunks get detailed instanced geometry and collision; farther ones get silhouettes; remote ones have no GPU meshes.

This is an initial streaming architecture, not a guarantee of any specific FPS. GPU/CPU performance requires real browser measurements on target hardware.

## Scanner, map, and exploration

- In world mode, the recon tool queries the currently loaded **instanced building meshes** and maps raycast instance IDs back to actual generated building metadata.
- A scan labels the building (e.g., OFFICE TOWER, WAREHOUSE HUB, CAPITOL BEACON) and places a local simulated team-intel pin.
- The **team map begins unrevealed** and only paints surrounding tiles as the player physically explores them; labels/pins stay visible.
- User-placed waypoints work at world scale.
- The entire blueprint exists client-side in the prototype; actual competitive fog-of-information and hidden loot will require server-authoritative disclosure.

## Important non-features and limitations
- Solid box collision per building; no doors or enterable interiors yet. Rooftops are physically jumpable where reachable.
- District surfaces are stylized flat massing, not detailed terrain or true radial curved roads; roads are grid cells arranged into approximate ring/spoke shapes.
- No current random Human Center infested/guarded state or 40% abandoned-haven respawn pod roll in the playable world. Those remain documented planned overlay systems.
- No fully simulated loot, containers, NPCs, crafting, respawns, or live multiplayer/team-sync.
- Long-range fog is a rendering optimization only. Logical map generation is eager and deterministic.
- Team map labels/alerts are still local simulation, not networked teammates.
- No performance benchmarks from a real browser have been completed as part of this change.
- The existing movement sandbox remains isolated and accessible from the main game screen.

## Automated checks completed
- Valid JavaScript syntax in `world-blueprint.js`, `world-scene.js`, `movement.js`, and `recon.js`.
- 120 seeds produced stable prefab blueprints, guaranteed 18 essential buildings, consistent road counts, and repeatable output.
- All 37 approved movement settings still have inputs/outputs; all referenced UI IDs were present.
- A stubbed Three.js world streamer initialized an outer-ring spawn, streamed near and far chunks, identified a building scan target, moved to Capitol, and removed old collision/mesh registrations. **This is not a substitute for live browser visual testing.**

## Next recommended increments
1. **Building massing variants:** configurable floor and roof shapes, door positions, destructible boards, windows, and visual identity per building category.
2. **Multi-cell landmarks:** reserve footprints for hospitals, Capitol facilities, giant factories, and defensive compounds instead of treating them as single-cell anchors.
3. **Access/path graph:** doors, roofs, ledges, stairs, interior entrances, cargo-width corridors, and smart collision/navigation.
4. **Encounter overlay:** seeded Human Center faction occupations, abandoned Survival Haven tags, 40% respawn-pod presence, site capture states.
5. **Loot placement:** contextual container locations, hidden server-side contents, faction-biased crate/NPC drops, recipe feasibility validation.
6. **Production streaming:** chunk content async budgeting, occlusion culling, impostor textures, texture atlases, pooled instances/colliders, browser telemetry, and multiplayer seed synchronization.

**Design rule:** never reveal unknown POI types or loot through the tactical map until the player discovers or scans them. Preserve the movement/camera baseline as a separate regression scenario.
