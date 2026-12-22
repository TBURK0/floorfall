# Hero-prop brief: megaslum props with no CC0 source

No verified CC0 mesh found (Poly Haven, Smithsonian, NASA, Quaternius, ambientCG checked 2026-12-20; OpenGameArt blocked).
Model these. Theme: agent-system/dot-queue/THEME.md (rusted, jury-rigged, faded, overgrown; no neon, no clean surfaces).

| id | real size (m) | notes |
|---|---|---|
| vending_machine_dead | 0.9 x 0.8 x 1.85 | smashed glass front, faded hand-painted panel, rust bleeding at base, door pried open, a few cans inside |
| rooftop_water_tank | 1.2 dia x 1.6 on steel stand | streaked galvanised/plastic, patched, pipes + valve, vines |
| server_rack_dead | 0.6 x 1.0 x 2.0 | open rack, pulled blades, cable spaghetti, dust, mould |
| crt_monitor / terminal | 0.4 x 0.4 x 0.4 | cracked screen, yellowed plastic, keyboard variant |
| iv_drip_stand | 0.5 base x 1.9 | rusted, wheeled, empty bag variant |
| shipping_container_20ft | 6.06 x 2.44 x 2.59 | corrugated, doors (open/closed variants), rust, dents, faded markings |
| car_wreck | ~4.3 x 1.8 x 1.4 | stripped hatchback shell, no wheels, collapsed roof variant, moss |
| rail_freight_car | ~14 x 3 x 3.5 | rusted boxcar, one door off its track |
| cable_spool | 1.2 dia x 0.8 | wooden drum, frayed cable |
| sandbag (+ wall of 3 rows) | 0.6 x 0.35 x 0.15 per bag | slumped, torn burlap |
| street_sign_vertical | 0.5 x 3.0 | hand-painted vertical kanji/latin, faded, NOT emissive |

Output per prop: FBX (axis_up Y, forward -Z, apply_unit_scale + FBX_SCALE_UNITS), 1 Blender unit = 1 stud,
scale real size x 3.33, origin at bottom centre, <= 6k tris (container/rail car <= 15k), split by material,
1024 px albedo/roughness/normal(OpenGL)/metalness PNGs, names `<id>_<map>.png`. Drop into
blender/interiors/raw/<id>/ with a meta.json (licence: own work).
