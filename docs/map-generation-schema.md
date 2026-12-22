# Outside the Wall — Concentric Grid World Generation (v0.1)

## Status and links

- This is the **map schema and preview**, not yet the 3D world. It does not replace the approved Playtest 14 camera or the Playtest 15 movement/class sandbox.
- Browser preview: `http://localhost:3100/map-preview.html` (also linked from the game home screen).
- Edit distribution/config: `public/map-schema.json`.
- Generator algorithm: `public/map-generator.js` (pure module: `generateMap(schema, seed)`).
- Preview/inspector: `public/map-preview.js`, `public/map-preview.css`, `public/map-preview.html`.
- Core preserved: `docs/playtest14-baseline.json` and git branch `baseline/playtest-14-camera`.

**Percentages are initial editable proposals.** Earlier plans established the concentric region types and approximately 18 special locations, but not a finalized exact filler probability table. The provided percentages should be refined by playtesting; they aren't represented as a previously agreed final list.

## 1. Geometry

- Underlying grid: **51 × 51**.
- One grid tile: **24 meters** per side.
- Active disk: radius **24 tiles** = 576 m; full playable diameter ~1.15 km.
- Tiles beyond the disk are void.
- Regions are defined by radius from the center; ordered center outward:

| District | Ring bounds (grid cells) | Gameplay |
|---|---:|---|
| Capitol Beacon | 0–3.5 | Final objective, defense and activation |
| Vertical City | 3.5–10.3 | Tall city blocks, rooftop/vertical traversal |
| Industrial / Warehouses | 10.3–16.6 | Depots, machinery, salvage, wide interiors |
| Outer Neighborhoods | 16.6–24 | Player spawning, smaller buildings and services |

Within each region, `kind:road` cells form eight radial approaches plus four concentric road loops at radii 4.5, 10.5, 16.7 and 21.1. The center beacon is guaranteed road-adjacent.

## 2. Essential-building quota comes first

All quotas are **guaranteed before filler sampling**. Placement uses seeded randomization constrained by district, spacing, and adjacent reachable roads.

| District | Always included | Count |
|---|---|---:|
| Outer Neighborhoods | 1 Signal Core, 1 Neighborhood Landmark, 1 Clinic, 1 Grocery, 1 Safehouse, 1 Garage | **6** |
| Industrial | 1 Signal Core, 1 Industrial Landmark, 1 Warehouse Hub, 1 Power Substation, 1 Factory, 1 Fuel Depot | **6** |
| Vertical City | 1 Signal Core, 1 City Landmark, 1 Hospital, 1 Transit Hub, 1 Data Center | **5** |
| Capitol | 1 Capitol Beacon | **1** |
| **Whole map** | **3 Signal Cores and 1 Beacon within 18 guaranteed special locations** | **18** |

- The **three Signal Cores** are guaranteed one each in the Neighborhoods, Industrial, and Vertical City; the Capitol holds the final Beacon.
- One of the other essential buildings (not a Core/Beacon) gets a **Haunt** event modifier each run; the modifier does not consume another lot.
- Every required POI must be accessible from the same road component used by the spawn location, with at least one orthogonally adjacent connected road tile.
- Essential POIs are spread out within their region (default 3.1-cell spacing, with a fallback if a tiny region lacks space).

## 3. Random filler weights (draft)

These weights describe each district's **remaining building lots after roads and essentials**. Each district totals 100%; the generator uses weighted random sampling with some block-theme coherence, so realized shares vary by seed.

| Outer Neighborhoods | % | Industrial | % |
|---|---:|---|---:|
| Detached House | 42 | Small Warehouse | 34 |
| Rowhouse | 16 | Workshop | 20 |
| Corner Store | 10 | Light Factory | 14 |
| Low-rise Apartment | 10 | Storage Yard | 12 |
| Small Park | 7 | Industrial Office | 8 |
| Parking Lot | 6 | Rail Siding | 7 |
| Boarded Building | 5 | Vacant Lot | 5 |
| Community Center | 4 | | |
| **Total** | **100** | **Total** | **100** |

| Vertical City | % | Capitol | % |
|---|---:|---|---:|
| Apartment Tower | 26 | Government Office | 35 |
| Office Tower | 24 | Civic Plaza | 25 |
| Retail Block | 16 | Security Checkpoint | 20 |
| Hotel | 10 | Monument | 20 |
| Parking Structure | 9 | | |
| Plaza | 8 | | |
| Construction Site | 7 | | |
| **Total** | **100** | **Total** | **100** |

For exact percentages, modify `percent` inside each ring's `filler` list in `public/map-schema.json`. Each ring must still total 100%.

## 4. Deterministic procedure

1. Hash string seed to a reproducible pseudorandom sequence.
2. Allocate a circular set of tiles in the rectangular grid.
3. Assign each active tile to one district by radial distance.
4. Mark radial and loop roads. Ensure main road network is connected.
5. Place Capitol Beacon in the center; find the main connected road graph.
6. Place one Signal Core per outer/industrial/vertical ring at separated approximate sectors.
7. Place all other fixed essential buildings, requiring nearby connected road access.
8. Pick one special POI as the Haunt event.
9. Fill all remaining lots by each district's weighted percentages. Neighboring 4×4 lot blocks share a theme some of the time (default coherence 0.3).
10. Pick a reproducible outer-neighborhood spawn on the connected road network.
11. Validate required POI counts, three cores, beacon, and connected road access. Throw a descriptive error if any invariant fails.

A given seed + identical schema yields identical output JSON.

## 5. Output shape

```js
import {generateMap} from './map-generator.js';
const map = generateMap(schema,'run-001');
// {
//   seed, schemaVersion, diameter, tileMeters, activeRadius,
//   tiles: [null | { x,z,dx,dz,radius,ring,kind,building,essential,haunted }, ...],
//   essential: [{id,type,ring,x,z,worldX,worldZ,haunted}, ...],
//   objectives: {signalCoreIds:[...],beaconId,hauntedId},
//   spawn: {x,z,worldX,worldZ,ring},
//   stats: {counts,roads,buildings,essential,reachableRoads,totalRoadCells}
// }
```

A road tile has `kind:'road'`. A guaranteed POI has `kind:'essential'`. A filler lot has `kind:'building'`. The generator intentionally does not create interior meshes, collision shapes, or streetside props yet.

## 6. Roadmap / next integration

- Give each `building` type a **prefab definition** (footprint, allowable rotation, floor count, roof height, entrances, loot tables, collision).
- Let large landmarks and factories reserve multiple grid tiles as a single connected footprint; currently each essential is a single-cell anchor.
- Define traversable exits/doorways and a pathing graph beyond roads (rooftops, alleys, interiors).
- Add biome/encounter/event overlays separate from buildings.
- Connect the generated tile map to a 3D renderer without altering the successful Playtest 14 camera.
- Implement persistent chunk loading, deterministic multiplayer seeds, and seeded POI loot/spawn distributions.

## Test expectations

- Filler percentages sum to 100 in every district.
- Every seed places **18 guaranteed POIs**, **3 Signal Cores**, **1 Capitol Beacon** and **1 Haunt**.
- Spawn and all POIs have connected road access.
- Roads remain connected; the same seed is byte-identical in serializable map output.
- Invalid schemas fail early rather than emitting partial worlds.
