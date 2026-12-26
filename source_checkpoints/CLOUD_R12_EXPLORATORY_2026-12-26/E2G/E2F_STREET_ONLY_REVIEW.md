# Floorfall — independent E2F actual street art / E1E matched comparison
**REJECT as art; real incremental bridge/depth improvement, not a finished street or city.** E2F's first water view is actual and valid. Its dry, damp, fixed legacy roof, and supplemental court macro are missing at review time. Nothing here is a completed E2F multi-camera review, runtime/import check, official queue completion or AAA pass.

## Reference basis and boundary
I directly inspected all five render files and the user-supplied photographic references in the conversation. The reference board's actual directory on the desktop is unavailable in this cloud workspace; no claim is made to have opened that directory. I used the supplied overhead Kowloon superblock image (multidirectional compact footprint and staggered rooftops), first city overview image (tightly attached mixed uses, viable roads, varied balcony details), narrow street shot (slender shutters, overhead utility runs at multiple depths, weathered layered awnings, street-edge clutter), third street image (intermediate pedestrian scale, perpendicular connection, puddles), and futuristic concrete/panel examples (layered real building structure, signage and infrastructure, grounded shadows). The brick/colored neon and logos in some photographs are not to be reproduced: current direction is no brick, no neon, cement/metal/panels, ruined/overgrown, pale-yellow practical lights only, restrained cool street, haze depth. Images are mood/structure references, not measured survey plans.

## Actual input evidence
Each file was separately parsed for PNG signature, header, 1920x1080 RGB8, every chunk CRC and IEND; then decoded fully with PIL and SHA256 verified. The quantitative comparisons are reproducible in measure_review.py and MEASURED.json.

| View | SHA256 | Bytes | CRC chunks |
|---|---|---:|---:|
| E1E water | `7eb7b864b676d68fd4a7255e1e959167dd13d44a763fc607995e8966e2fc3ccc` | 3958294 | 499 |
| E1E dry | `00f1c7a392818d68f76fcb901d43808d98f532cf9719eada5182a61295b4fd2b` | 3956944 | 499 |
| E1E damp | `9bde34b34c35200ce32023f62d998636f9f58331caa5b4eb094bc170fa41a4ca` | 3956967 | 499 |
| E1E roof | `bcc8192e126c913ec810c091351610f968ad974595069e106e8626c28462b4f2` | 2697726 | 345 |
| E2F water only | `3d9cb26f9d7288d97b01ac1dbeb7de9986ae3ece90f2e57bf14ce723096dd870` | 3986676 | 502 |

E2F source receipt `521cbe510cced99439e281b032d0349e5cb71ea4ee38f7fbcf7e1f413d7cf042` specifies unchanged camera A: 27mm at (-6.85,-3.30,1.67), main lane 3.8m, retained 54m road, 7778 meshes/77236 base polys/55 curves, three practical sources and one sky sun. E2F bridge receipt `11fb8ebc9c13a3dfb733e4b9fa731a3412b508b6491be8bf77382d111b4195db` identifies 52 meshes, 624 triangles, eight exact named host bounds, sixteen positive base contacts. E2F actual geometric/optical pre-render gates do not prove the missing rendered dry/damp controls or bridge usability. No route or native claim. The old E1E rooftop image remains diagnostic of the old model only.

## Measurable fixed camera changes
Coordinates are hand-selected image rectangles, x0,y0,x1,y1 exclusive. Luma round(0.299R+0.587G+0.114B), channel max delta; percentages are local to each ROI, not semantic segmentation. Both water views are separately rendered and differences include geometry, shadow/Monte Carlo effects, and material changes, not isolated causal claims.

| Region | E1E -> E2F luma median | >16 any-channel delta | Read |
|---|---:|---:|---|
| Whole image | 34 -> 32 | 5.72% | Conservative darkening, not total redesign |
| Bridge sky slit (1170,155,1500,320) | 209 -> 52 | 64.04% | Real visible infrastructure, bright ≥180 proxy occupancy 76.43% -> 25.52% |
| Open upper sky (1260,10,1470,65) | 212 -> 212 | 0% | Original bright sky remains |
| Foreground shutter (260,570,540,840) | 9 -> 9 | 0.26% | Near-black ≤8 occupancy 47.71% -> 48.19%; readability issue remains |
| Foreground blade sign (860,480,965,630) | 43 -> 43 | 0.032% | Pale anchor and its same design retained |
| Deep terminal facade (1300,440,1450,790) | 58 -> 56 | 3.44% | Hardly any change to visible terminal block articulation |
| Left balcony edge (600,255,850,345) | 39 -> 38 | 0.57% | Thick primary slab still square and repetitive |
| Right curb (1630,890,1840,1040) | 53 -> 52 | 1.30% | Visible clutter still sparse |
| Near asphalt (1160,940,1530,1080) | 82 -> 77 | 43.22% | Real appearance change including bigger puddle |
| Puddle center (1235,998,1320,1030) | 86 -> 61 | 79.52% | Broad, dull dark reflection; not a glossy mirror image |

Manual outline proxy of old small puddle approximately 1288px, new approx 14322px (~11x, approximate hand-traced area only); outline seen lower center, enlarged bean-shaped region. Old true water median over own outline 44, new 59; no controlled E2F measurement of specular intensity or broad wetness without recovery. E1E true dry/damp/water shown and E1E source previously independently validated small owned lens glint; this result may not transfer. A new specular observation in only one E2F water image is insufficient. The post-write guard failure is not an art failure of the existing image but prohibits calling E2F all-five complete.

## Art read
- **Strong gain**: the open bridge replaces a massive white sky gap with a new horizontal architectural layer. A genuine truss, local rust, two closure panels, maintained openings; reads as a service link instead of a floating sign. The street still has a viable perspective, real sill shadows, cables anchored on both sides, hue-restraint, practical ownership and depth contrast. Preserve bridge structure, foreground practical, quiet cool cement, rare muted vegetation, and real building recesses.
- **Why it still misses**: foreground and midstreet architecture remains an almost identical repeat of prior concrete apartment front. Window bays, extruded sills, balcony slab thickness, clean straight borders, evenly deep shutter grooves and simplistic blade sign motifs read machine repeated. Looking between buildings feels like orderly low-density game test street rather than occupied, subsequently abandoned megaslum. A bridge alone is not sufficient topology or aged structural history. There is no visual evidence yet of the new adjacent blocks or courtyard density; the actual E2F roof and supplemental macro must prove them. Bridge panels should read like mismatched aged repair sheets and show credible access portals/junctions from later side/court camera, without claiming access before actual checks.
- **Scale**: near shutter resembles giant wide separate bars instead of fine overlapping slats; awning huge smooth strip; windows in near left visually solid black rectangles. Reference narrow street has tighter material transitions, shutters with subtle rail/housing detail, several scale bands of diverse cable runs, and drips/crates/refuse concentrated at street edges. Our assembly feels artificially tidy. Foreground walls are not visibly ruined/overgrown despite local rusty edges. Foliage still reads as thin strings at corners, not a lived-in reclaimed ecosystem in this exact frame; visible lighting fixtures nearly identical.
- **Road**: new dark patch at lower center reads like applied dark oil/sticker more than trapped rain. A single smooth island is too clean against uniformly matte road around it, with only a narrow pale sliver. Lighting is physically restrained but nearly all street still matte, little crack network, localized drainage, edge wetness or reflection hierarchy. Wet reference photos show damp matrix with broken irregular puddles collecting along low points and meaningful scene reflection contrast. Do not raise global metalness/gloss or add glowing fill to chase reflection brightness. Existing sky wash and far haze are credible but do not support a believable wet/age story by themselves.
- **Signal-to-noise**: actual 40-sample grain is severe in dark shutter, distant facade and wet specular. This is a preview quality limitation, not proof of actual asset surface granularity, and should not substitute for aging or texture. Keep matched 40-sample frames for change evidence; later increase samples or validated denoise on a supplemental locked camera only when art changes actually satisfy visible targets.

## Seven-category provisional per-view rubric
Scores evaluate each actual view, not an official job review. Dry and damp are optical controls, not expected to look fully wet, so their score does not punish lack of a literal deep puddle. They still lack valuable pavement structure and wear. Scores are per-category /10; any <8 is reject. Old independent E1E combined 27/70 remains its own historical assessment, not silently overwritten by the separate per-view scores.

| Actual view | Silhouette | Density | Material | Wear/story | Lighting | Theme | Ref match | Sum |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| E1E water street |5|4|5|3|5|4|4|30|
| E1E dry street |5|4|5|3|5|4|4|30|
| E1E damp street |5|4|5|3|5|4|4|30|
| E1E roof macro |2|2|3|2|3|2|2|16|
| E2F water street |6|5|5|3|5|4|4|32|
| E2F dry |—|—|—|—|—|—|—|NOT RENDERED|
| E2F damp |—|—|—|—|—|—|—|NOT RENDERED|
| E2F fixed roof |—|—|—|—|—|—|—|NOT RENDERED|
| E2F secondary court macro |—|—|—|—|—|—|—|NOT RENDERED|

E1E roof is honest diagnostic: thin single strip, pale flat blank stage outside it, broad exposed walls, simplistic footprints, almost no meaningful rooftops. Dark street composition alone does not cure this. E2F street conditional only as preliminary model iteration, reject as hero/reference match. Do not aggregate incomplete E2F scores, count queue jobs complete, or extrapolate AAA quality to missing vistas.

## Ranked fix list for next architecture iteration
1. **First complete the exact E2F recovery, not another redesign.** Hold prior four camera/fixed-control source identities and existing water PNG immutable; get new dry, damp, fixed roof, supplemental court at 1920 with verified CRC and actual readback. Separate recovery outputs preserve first PNG. Compare the old fixed roof E1E and new fixed roof, not a new more flattering crop. Verify real connected rear/perpendicular/courtyard routes, full-depth mass, no exposed empty stage visible from unchanged camera, real roof/side details. Do not pretend outer mass is visible from the current E2F eye.
2. **Improve one visible street bay to hero standard before multiplying generic parts.** Use measured hero shutter source and actual host dimensions; replace giant spaced bars with real rolled profile, side guides, shutter box/endcaps, lock plate and bent/repair patch; smaller rib spacing, controlled highlights, bottom gap only if physically seated and no aperture failure. Split one facade family's width/height/relief at doorway; vary lintel depth, concrete panel joints, parapet projection, service holes/gaps and authentic reveals without random damage. Give one recessed ground-floor window real depth, damaged casing and faint reflected ambient only, not added ambient or clutter. Review same 27mm street and localized eye-height grazing; require visibly readable shutter silhouette/details and material edge transitions versus this frame's 48% near-black ROI.
3. **Make the environmental story causal.** Use measured host R5 ivy adapters only with actual seats/roots and independent visual/context approval; grow from identified cracks/soil at downspout base to joints, not scatter thin vines. Root larger settled refuse/dumpster only in measured dedicated bay preserving lane and actual walkway; populate visibly, not hidden behind current camera. Add no more than a few coherent causal clusters per 10m (blocked drain/rust/runoff; repair shutter/obsolete cabling; torn sign/moss seam); physically support different-size utilities, clipped cable dropout and asymmetric sag at varied elevations. Use broad damp stains from balcony drip edges, rust at metal fastener and runoff below, soot around real fixture; no uniform grunge overlays.
4. **Fix wet read by drainage architecture, not bigger black puddle.** Preserve actual shallow basin and verified owned lens path; plan broken wet shoulders and shallow connected gutter wetness tied to crack/drain path plus alternating dry rough matte islands. Visible puddle silhouette should have irregular fine edge erosion controlled by heightfield and roughness, not one elliptical homogeneous patch. Require actual dry/damp/water control comparison; color bleed from owned pale-yellow lens only, physical reflections along facade/sky, no fake glowing decals. Keep geometry below finished road surface. Measure wet/dry ROI and independent visual shape, leave broad navigable lane.
5. **Only after full macro read, add purposeful skyline differentiation.** Roof levels and recess widths asymmetry, distinct stairheads/duct/repair canopies, service maintenance access, corner and courtyard return, different cladding age histories. True connected city blocks at Kowloon density instead of another row of same facade. Bridge panel seams and lower cross member/landing details should have distinct structural attachment and real doorway at endpoints if access is intended; preserve visible open truss and no opaque bulk tunnel. Use close macro to judge rooftop equipment weather and space; do not prioritize filling undecided interiors.

No re-render, source overwrite, runtime export, or production approval was executed by this reviewer.
