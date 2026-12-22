# Service entry slice

The warehouse, workshop and Capitol now have optional paid rear service approaches. Their generous front arrivals stay available. These use the existing evaluated Blender Boolean apertures, without changing the sealed walls, floor supports or reserved loot/chamber slots. No paid assets or new room exports are required.

| Entry | Existing aperture, world meters | Requirement | Destination |
|---|---|---|---|
| Warehouse rear access panel | x30, z−8.75; 3 wide × 4.8 high | Equipped salvage tool + 2 scrap | Receiving floor, with existing basement and rafter ramps |
| Workshop maintenance door | x22.5, z33.75; 3 wide × 4.8 high | 1 power cell | Machinery/service floor |
| Capitol rear service hatch | x−110, z134; 2.4 wide × 4.8 high | Equipped salvage tool + 1 mechanical part | Central service lane and gallery circulation |

The existing front/back asymmetry is functional: wide public/cargo arrival versus narrower maintenance access. Closed secondary doors are intentional exceptions to open primary arrivals. The existing 2.05m body and generous building ceilings remain unchanged. External roof approaches are outside this slice; no new roof route is claimed.

Aim within 3m to see the price and requirement in the low context prompt. Press E to open. Missing materials/tools, another floor, or structure blocking the control prevent payment. Opening is permanent for that match and shared by both teams. The lamp changes from amber to green. A rejected or simultaneous second attempt cannot spend again.

`floorfall-data.json` defines stable entry and blocker IDs and exact boxes. The model adds only those closed boxes to movement/sight. The client draws matching leaves, adds matching movement/head-collision obstacles, and includes closed leaves in the production combat-visibility ray set. An opened snapshot removes that exact box/leaf; adjacent walls and lintels remain intact. Normal loot throws use the same server sight blockers.

The three assemblies reuse one box geometry and four materials, with no additional dynamic lights. Their simple geometry stays secondary to the building role and circulation.

Validation covers exported aperture clearance/lintels, bad definitions, 3D reach/tools/materials/line of sight, shared one-time costs, late joins, actual closed/open walking for two browsers, and a runtime ray confirming that the opened passage has no opaque wall behind it. Browser fixture supplies and initial positions are seeded per site; opening and traversal use production commands and controller movement. Broader regression results are recorded in the shared queue checkpoint.
