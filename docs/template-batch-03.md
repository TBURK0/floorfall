# Batch 03: spacious civic district

The user approved the abandoned future-city direction, requested more jump headroom and much larger official building types, and previously waived further layout approval pauses. Continue the procedural Blender pipeline without paid services. Preserve the existing player, movement speeds, eye height and object heights; expand the architecture around that movement envelope.

## Scale contract

Existing templates gain 25% more width/depth, 5.6 m floor spacing and 4.8 m door height. Original furniture heights remain unchanged. Tall single-storey garages, workshops and grocery spaces have 6.5 m shells. The warehouse has an 11.4 m eave / 13.2 m ridge, a +5.6 m gallery and a -5.6 m basement. A normal 10 m/s jump under 24 m/s² gravity rises about 2.08 m; the 2.05 m standing capsule therefore needs about 4.14 m clear height. Ordinary jumps fit under the new floors with margin. Powerful launch pads and wall rebounds can still reach ceilings and must collide normally.

New civic buildings use 24 m grid cells, 6.4 m floor spacing, 12 m front entrances, a central route at least 8 m wide, 4 m access ramps and broad landings. Galleries look into a true open atrium where appropriate. Structural columns, guards, openings, floors and reserved features share the exported collision/navigation data. Architectural repetition follows structural bays; stripped service covers, dead displays and abandoned equipment establish the failed civic society.

| Official type | Template / grids / floors | Defining features and circulation |
|---|---|---|
| capitol_beacon | Capitol complex / 3×3, 72×72 m / 3 | Public assembly banks, address desks, broadcast wall, open atrium galleries and a sealed 65 m relay tower above the podium. Main front-to-rear ceremonial route remains clear. |
| government_office | Government offices / 2×2, 48×48 m / 3 | Public-service counters, workstations, records banks and galleries around a large reception atrium. |
| hospital | Hospital / 3×2, 72×48 m / 3 | Broad treatment bays, telemetry, medical service spines, ground/upper recovery spaces and medical crosses. |
| transit_hub | Transit hub / 3×2, 72×48 m / 2 | Two guideways, abandoned carriages, covered platforms, benches and an upper fare concourse. |
| data_center | Data center / 2×3, 48×72 m / 3 | Real server rows with wide aisles, cooling cabinets, overhead cable buses and full service floors. |
| city_landmark | Civic archive / 2×3, 48×72 m / 4 | Archive stacks, consultation desks and four levels of galleries around a tall central void. |

Each new template reserves six loot crates, one optional control/salvage terminal, and recovery spaces where appropriate. The hospital reserves two chambers; data center has none. Caches are distributed between front/rear approaches and upper floors. Reserved volumes are not decorative furniture space. Fixed glass and sealed tower surfaces are barriers, not promised traversable openings.

The Capitol podium is an authored 3×3 template variant. `building-catalog.js` records its template footprint separately from the generated city's existing one-cell central beacon, so this batch does not block the city's radial roads. City-wide placement remains separate from the template yard.

## Delivery and checks

Individual GLB assets and local manifests are in `public/assets/floorfall-buildings/templates/`; matching packed editable Blender files are in `docs/blender/templates/`. Rebuild with `tools/build_buildings.py`, which executes `expand_template_yard.py` and `build_civic_batch.py`. The combined yard uses shared batched materials and the existing PS2-inspired runtime.

Verify every reserved volume, its supported approach, routes from street spawn to all floors, grid footprint parity, jump clearance, thin-wall/ceiling camera safety, seeded loot and individual packages. Review actual player-height captures of all six large interiors and the Capitol exterior. Asset ceiling: 150,000 static triangles and 16 MB for the combined eighteen-building yard; hardware performance remains unmeasured. The bundled paid-asset validator cannot certify this procedural pipeline; no paid-provider gate pass is claimed.

Production note: player feedback exposed a missing movement-envelope check in the earlier room scale. The current build validates ordinary jump clearance before export. Nonuniform plan stretching is baked into mesh vertices so rotated ramp/roof slopes remain aligned with navigation, and all nine resized ramps are checked from actual vertex heights. This is a project lesson for review, not an approval of a global skill rule.
