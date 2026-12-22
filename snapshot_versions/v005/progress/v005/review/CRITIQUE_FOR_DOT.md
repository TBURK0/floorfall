# HARSH CRITIQUE (Claude, 2026-12-22) - you MUST act on every item. Passing check_queue.py means nothing: files exist is not quality.
I looked at bld_hospital, bld_transit_hub, bld_city_landmark previews against refs/. Verdict: NOT ACCEPTABLE. Rework required. Also read REVIEW.md (orchestrator's per-job notes: 27 REWORK, 0 PASS).

## What is wrong (seen in the actual renders)
1. Monochrome: everything is one grey-green. The refs have strong value structure and colour accents: faded paint, rust, warm practical lights vs cool smog, sign colour. Add colour variety (painted panels, rust streaks, hazard stripes, faded stencil colours) while staying desaturated overall.
2. No signage at all. Zero blade signs, zero billboards, zero shop fronts. Every building needs >=2 blade signs and 1 billboard/vertical sign with invented glyphs, hung out over the street, as separate Sign_*/Blade_*/Lantern_* meshes.
3. Facades are flat repeated window grids (hospital = a plain slab with identical windows). Refs have layered depth: balconies on balconies, fire escapes, projecting AC stacks, pipe runs, tarps, boarded/curtained/broken window variety, shutters, cornice-like panel lips, rooftop tanks/antennas/clutter. Break the rhythm: no more than 3 identical windows in a row.
4. No cables or utilities in the air. Add overhead cable swoops, poles, conduit bundles across the street and between buildings.
5. Ground is a repeating blob/checker texture with fake puddle blotches. Replace with wet cracked asphalt/concrete, kerb, gutter, manholes, road markings, real puddles (low roughness) with reflections, litter, leaf debris, abandoned car/props for scale.
6. Sky is a flat grey-green wall. Render with aerial haze/fog depth, a gradient, distant silhouettes of other buildings, so the building sits in a city.
7. Silhouettes are boxy: hospital and transit hub read as a plain slab and a warehouse. Add massing variety, setbacks, bridges, towers, cantilevers.
8. Lighting: near-black interiors, one lamp. Add practical fixtures (visible), warm interior glow in a FEW windows (5-10 percent lit), cool smog fill.
9. Previews are same-angle low-res. Provide street-level eye-height views (like refs), a wide, and a detail close-up, 1920px.

## Rules for the rework
- Do the work, do not just describe it. After each job, write new preview_r2_*.png (and updated FBX) and list what changed in CHANGES.md in the job folder. I will compare against the old previews; unchanged previews = job rejected.
- Priority order: bld_hospital, bld_transit_hub, bld_city_landmark, bld_factory, bld_warehouse_hub, bld_data_center, bld_signal_core, bld_industrial_landmark, bld_capitol_beacon, bld_fuel_depot, bld_power_substation, then the rest of the REVIEW.md list.
- Use the facade kit blender/interiors/scripts/facade.py as a starting point if it helps (it does the signs/fire escapes/cables).
- No brick. Cement, metal, futuristic panels only. No neon (sign emissives separate so colour can switch).
