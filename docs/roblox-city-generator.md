# Roblox city generator (Kowloon megaslum, blended with cyber-industrial relics)

Decisions (user, 2026-12-20): Roblox only for now; blend cyberpunk with the design doc's riveted-iron/pipes/steam/arc-glass look; Kowloon megaslum flavor; about 12 building types x 3 variants. Research and photos: [reference/cyberpunk-look-research.md](reference/cyberpunk-look-research.md).

## Files (all under roblox/src)
- `shared/CityConfig.luau`: grid, districts, weights, the 12 types and their 3 variants each. Edit here to rebalance or add looks.
- `server/City.luau`: `City.build(parent, seed, clearSpots)`. Same seed, same city. Builds roads (reflective), plots, buildings, street cover, and returns crate spots.
- `server/Match.server.luau`: picks a new random seed every match, builds the city, places crates on its street edges. HUD shows the seed.
- `shared/LookConfig.luau` + `server/Look.server.luau`: lighting, haze, bloom, grade.

## Grid
15 x 15 tiles of 40 studs (600 studs across), disk radius 7.2 tiles. A road runs on every third row and column, so the center tile is a crossing: the Beacon plaza. Team bases sit on the east and west end crossings (x = +-240). Districts by distance from center: capitol (corp towers around the Beacon), vertical (towers, mega blocks, capsule hotels), industrial (plants, reactors, yards, tank farms), outer (slum housing, markets, terraces, clinics). Each plot is one tile with a 32-stud max footprint and a sidewalk slab; 6% of plots are junk lots.

## Looks
| Type | Shape | Districts |
|---|---|---|
| Tenement, MegaBlock, RipperClinic, CapsuleHotel | slab (windows, shopfronts, signs, rooftop kit) | outer / vertical |
| MarketArcade | two blocks with a lantern lane | outer |
| ShantyTerrace | stepped tiers with eaves and lanterns | outer |
| FabPlant, ReactorAnnex, CoolantDepot | hall plus chimneys, reactors or tanks, pipes | industrial |
| ScrapYard | container stacks, crane or wrecks, floodlight | industrial |
| CorpTower, DataVault | dark monolith with LED bands, crown or logo; vault with cooling fins | capitol / vertical |

Kits reused everywhere: blade and flat neon signs with CJK and Latin text, lit-window strips, shopfront with awning, rooftop kits (shanty, tanks, antennas, vents, billboard), AC units, corner pipes, overhead cables, steam. Each variant changes floors, footprint, material, tone, roof kit, sign count and hue.

## Not done / known limits
- Written but never run in Studio and not type-checked. Expect first-run Luau errors; Output tells us.
- Part count and lights are budgeted by guess (about 45 point lights, up to several thousand parts). Not measured.
- CJK sign text depends on Roblox font fallback; unverified.
- No multi-tile mega plots, sky-bridges, interiors, or per-building hit boxes; buildings are solid masses.
- Cover and cables are decoration; enemy pathing is not involved (no NPCs in the slice).
- Reflectance on road strips is the only "wet" effect. Puddles and rain are not built.
