# Interiors progress log

Goal: life-size walkable interior rooms for Floorfall (overgrown ruin, pale-yellow light only, no neon).
Pipeline: `scripts/fetch.py` (Poly Haven CC0 -> `raw/<id>/`, logs `ASSETS.md`) -> room script using `scripts/ilib.py`
(weathered PBR bake, shell geometry, props, decals, vines, markers) -> `rooms/<Room>/` FBX + textures + manifest + preview PNGs.

Conventions: 1 Blender unit = 1 stud (same as overgrown kit). Props scaled 3.33 studs/m (2.1 m door = 7 studs).
Ceiling 11 studs, doors >= 7.5 x 5 studs. Assumed caps: 20k tris per MeshPart, 1024 px maps.

## 2026-12-20
- Sources: Poly Haven only (uniformly CC0, API reachable). Kenney rejected (stylised), Sketchfab/OpenGameArt skipped (account / mixed licences).
- Wrote fetch.py + ilib.py; pilot room Apartment_Ruined builds and exports (27 parts, ~65k tris).

## 2026-12-21
- Rooms done (rooms/): Apartment_Ruined, Corridor_Service (best), Stairwell_Concrete, FabHall_Ruin.
- ilib consolidated (kit keep=, soft decals, stair/slab/window/cyl, smog_light). fetch.py UTF-8 fix.
- Buildings v1 with THEME.md pass (orchestrator-reviewed, 1-2 critique rounds each): clinic (191k tris, over budget),
  grocery (154k), safehouse (141k), garage (154k), detached_house (141k). Marked [~] in docs/building-checklist.md:
  exteriors predate the reference board and need the facade kit.
- Facade kit scripts/facade.py + demo street (_demo_street/) built against refs 9/10; tune pass in progress.
- Dot briefs: dot_briefs/{hospital,factory,warehouse_hub,apartment_tower,office_tower,props_megaslum}.md.
- CC0 scout: Poly Haven covers AC units, cables, poles, payphone, cameras; vending machine, server rack, container,
  car wreck, rail car, sandbags, IV stand have no verified CC0 source -> props_megaslum.md.
