# Outside the Wall — Playtest 16: Recon Scanner + Team Map

## Implemented in movement lab
- Press **G** to equip/stow a laser reconnaissance scanner. Scanner is a tool mode: left click tags instead of firing the cannon while equipped.
- Aim the center reticle at a **building, launch pad, or identifiable salvage/technology object**. A raycast identifies the closest visible valid target and shows an automatic category/name/distance label. Building occlusion prevents tagging through unrelated solid walls.
- Left-click to create a persistent-in-session labeled map pin and simulated team-intelligence alert. Re-tagging the same location reports that it is already mapped.
- Press **M** to open/close a tactical map with initially obscured areas. Nearby tiles reveal as you move; scanned targets remain labeled on the map. Player position/direction are shown.
- Click anywhere on the tactical map to place a custom labeled waypoint. Clear pins button is available.
- Added five **temporary recognizable scan targets** to the existing movement lab: Power Cell Cache, Body Fabrication Module, Capitol Access Terminal, Heavy Machine Frame, and Abandoned Survival Haven. These are representative meshes, not real loot or functioning buildings.
- Scanner and map have no effect on the approved Playtest 14 camera defaults, movement physics, class selection, or existing class abilities.
- Added HUD scanner equip button, map button, live target reticle, and notification feed.

## Prototype limitations (explicit)
- **Not networked:** the “TEAM INTEL” feed represents the messages teammates would receive. It is local to this browser tab; no actual other clients receive pins or alerts.
- **Not yet using the generated world:** this is integrated into the 3D movement sandbox, not the separate `map-preview.html` radial generator.
- No real multiplayer teammates, NPCs, keycard inventory, dynamic building occupation, server-authoritative discovery, or actual respawn pods.
- Scanner labels come from **known tagged meshes and metadata**, not general-purpose AI recognition. Generated-world prefabs will need metadata tags for automatic naming.
- Fog-of-knowledge is coarse (10 m squares) and based on proximity, not full occlusion-aware vision.
- Map markers are kept in memory for the current tab; they are not persisted across refreshes.
- Current local scanner does not consume an equipment slot. Once inventory is implemented, the scanner should equip into a gadget/hand slot.

## Next implementation steps
1. Add a typed `Scannable` component to every generated prefab, item, technology station, and NPC-relevant objective: `{id,kind,label,position,scanRange,teamVisibility,confidence}`.
2. Generate a **server-only authoritative world** with hidden building conditions, haven pod rolls, faction states, and loot; clients get only revealed information.
3. Persist and replicate `TeamIntel` events via server: `{id,teamId,authorId,entityId,label,position,kind,observedAt,confidence}`. Validate range, line of sight, entity visibility, team membership, and spam limits.
4. Implement fog-of-knowledge from line of sight and scouting, separate from team-shared pin annotations. Pins must not reveal hidden loot in unopened crates.
5. Let players update/rename pins and attach tactical notes, planned routes, and stale/confirmed state.
6. Integrate scanner into inventory slots, add item/POI signal feedback, and ensure fast movement while scanning.
7. Test with two clients: a scanner tag should produce a timely teammate notification and shared pin; enemy team should receive no private intelligence.

## Playtest checklist
- G equip, point at a building or sample loot, left click, verify label + team feed + map pin.
- M opens map; move to reveal additional squares; click map to add a custom label.
- Close map and continue movement; scanner remains equipped.
- G stow; left click again fires cannon as before.
- V first-person/third-person, Q/E lean, Ctrl crouch/slide, F ability, B class selection, F3 debug remain operational.
- Verify no accidental cannon fire while tagging.

**Core principle:** the team must *discover and communicate* map knowledge rather than starting with omniscient world information.
