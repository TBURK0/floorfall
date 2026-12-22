# Room-builder brief (for sub-agents)

You build ONE walkable interior room for the Roblox game Floorfall, headless in Blender. Work only inside
`C:\Users\thoma\outside-the-wall\blender\interiors\`. Use the Bash tool with absolute paths.

## Theme (non-negotiable)
FIRST read `C:\Users\thoma\outside-the-wall\agent-system\dot-queue\THEME.md`: it overrides any normal reading of a
building name (Kowloon-density megaslum ruin, improvised/stacked/jury-rigged, scavenged tech junk, cabling, illegal
extensions, barricades, faded hand-painted signs). Nothing may read tidy, suburban or showroom.
Then LOOK at the reference board `agent-system/dot-queue/refs/` (esp. 9, 10, 12, 13) and its THEME.md section: dense,
layered real architecture: cornices, fire escapes, balconies on balconies, shutters, AC units, rooftop tanks/antennas,
overhead cable swoops, blade signs/billboards with glyphs, wet cracked asphalt, haze depth, wrecked cars. A box with a
texture FAILS. Use `scripts/facade.py` (facade kit) for every exterior. Emissive sign/lantern meshes must be separate
parts named `Sign_*`, `Blade_*`, `Lantern_*` (colour switchable pale-yellow <-> neon later).
NO BRICK (direct instruction from Thomas): cement/concrete, metal cladding/panels, futuristic panel facades only.
Lighting (overrides the old "1-3 lamps"): practical lights only (every light has a visible source), warm interiors
vs cool grey-cyan street/smog fill, still sparse: mostly dark, a few bright accents.

Post-apocalyptic, overgrown, ruined concrete/brick. Dark green smoggy mood, desaturated. Moss, vines, wet floors,
puddles, rust, rubble, water stains. Light: pale yellow ONLY (ilib.LAMP), and very few sources (1-3 lamps per room);
the rest is dim smog daylight through holes/windows. NO neon, no saturated colour, no clean surfaces.
Photoreal-leaning: real CC0 scanned props, thick walls, door/window casings, skirting, broken edges, clutter
that tells a story. Every surface should look used and decayed.

## Hard rules
- Do NOT touch `roblox/`, Roblox Studio, rojo, git (no commit/push), and install nothing.
- Do NOT edit `scripts/ilib.py` or `scripts/fetch.py` (shared, other agents use them). If you need a helper, put it in
  your own room script. If ilib has a bug, work around it locally and report it.
- Assets: Poly Haven only, via `python -I scripts/fetch.py model|tex <id> ...` (it logs ASSETS.md). glTF only;
  never download .blend files. Model/texture catalogues: `https://api.polyhaven.com/assets?t=models` / `?t=textures`
  (send a User-Agent header). Many assets are already in `raw/` - reuse them.
- Run Blender: `"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 3 -P <script> [-- --norender]`
  Any plain Python that reads downloaded files: `python -I`.
- CPU is shared with other agents: iterate with `-- --norender` until it builds, then render. Iteration renders:
  pass `samples=24, res=(960, 540)`; final render: defaults.

## How
Read `scripts/ilib.py` (the API) and `scripts/room_apartment.py` (the reference room - copy its structure).
Write `scripts/room_<name>.py`. Units: 1 Blender unit = 1 stud; props auto-scale by ilib.S = 3.33 studs/m.
Room origin = floor centre at (0,0,0), Blender Z up. Ceiling ~11 studs (more for halls), doorways >= 7.5 tall x 5 wide,
corridors >= 8 wide, stairs: rise <= 1 stud, tread >= 1.6 studs, width >= 6. Everything walkable must be reachable,
and every walkable surface needs a collider (box() registers them; add `L.collider()` for stairs/ramps/props).
Mark ceiling objects `ob["ceiling"] = True` so the top-down render can see inside. Put the avatar proxy (5-stud box)
somewhere visible in an eye shot to prove scale. Eye cameras at z = 4.5.
Budgets: room total <= 150k tris; each prop budget 1.5k-6k; <= ~20 distinct prop assets per room.

## Review
Open your own PNGs (Read tool) and critique them hard before reporting: scale vs avatar, are surfaces
convincingly ruined, any floating/intersecting props, anything too clean, too bright, too dark, too uniform,
any visible texture repetition. Iterate at least twice. The orchestrator will reject rooms that read as
"boxes with textures".

## Whole-building jobs (docs/building-checklist.md)
- One building per job, finished in one sitting: exterior shell (facade, roof, entrances, ruin damage) + walkable
  interior on every floor in the checklist's floor range (pick the low end), stairs between floors (`L.stair`, `L.slab`),
  basement only if cheap. Footprint = checklist tiles x 40 studs (keep a 4-stud margin to the plot edge).
- Script `scripts/bld_<id>.py`; output `blender/interiors/<id>/` (pass that folder: call `L.render("<id>", ...)` and
  `L.export("<id>")` with `L.OUT = L.ROOT` set immediately after `L.reset()` (before any mat()), so output lands in `interiors/<id>/`).
  Renders: one exterior 3/4 view from street eye height, 3+ interior eye views, top-down per floor if possible.
- SOURCING RULE (absolute): for anything the player is close to (walls, floors, doors, stairs, furniture, fixtures),
  first use existing CC0 high-res scanned meshes and PBR textures (Poly Haven; fetch textures with `--res 2k`, ilib
  box-downsamples to 1024); tune them. Procedural geometry only for structure (slabs, walls, beams) and where no CC0
  asset exists - note each such case in the report as a candidate for a hero-modelling brief.
- Reuse ideas from `scripts/room_corridor.py` (best quality so far: two-band walls, pipes, rubble gap, soft decals).
- Do NOT tick docs/building-checklist.md or edit LOG.md; the orchestrator does that after review.
- ilib new API: prop(keep=..., scale=(x,y,z)), list_nodes(aid), soft_decal, smog_light (render-only fill), stair, slab,
  window, cyl, render(avatar=(x,y,z), haze=...). Read the docstrings.

## Report back (final message)
Room script path, output folder, total tris and per-part tris over 10k, texture count, Poly Haven ids used,
what you are least happy with, and any ilib bugs/feature requests.
