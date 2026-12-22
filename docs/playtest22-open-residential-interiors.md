# Playtest 22 — Open Residential Interiors and Stable Exterior Streaming

**Implementation status:** Committed to `main`. This is the execution checklist and source-of-truth for the first navigable reference home. Code-level navigation and generated-world tests are present; browser frame rates still need to be measured on real hardware.

## Guiding rule

**Architecture creates movement. Dressing creates mood.** Furnishings and household clutter must never accidentally control player traversal. The reference house is deliberately very empty; visible atmospheric storytelling primarily comes from six PBR material families and *flat* floor decals.

### Residential plan coordinates

The canonical reference house has an approximately **18 × 17 m** footprint, two **3.65 m** storeys, and a 3.65 m cellar. The procedural generator rotates this same local layout to face the nearest street on any of four cardinal sides.

- Local **U** is left/right when entering from the road, **V** runs from porch to back yard.
- The **central through-route** is reserved at **3.86 m wide**, runs from front entrance toward the rear circulation spaces, and is never furnished.
- Front entrance retains a **2.85 m physically open doorway** with actual wall opening, porch and jamb geometry.
- Separate stair strips along the left and right sides: right-hand ramp upstairs, left-hand ramp to cellar; no furnishings, loose debris or floor props within the stair corridor.
- The dedicated hero house contains exactly **eight non-colliding furniture anchors** across all three levels. Dynamic clutter never adds collision shapes.

## Exact room-by-room furnishing / decal layout

Distances below are in **local building meters**; all layouts rotate with the house.

| Level and room | Furniture (where it is allowed) | Visual detail only | Movement acceptance rule |
|---|---|---|---|
| Ground — foyer | None | Non-colliding 2D dust wear / threshold scuffs | Clear straight line from front door to central hall |
| Ground — living, west-front | Single sofa beside west perimeter wall | Faint floor paper / wear and neutral fabric, no piles | Central floor remains open; no coffee table in travel lane |
| Ground — kitchen, west-rear | 1 cabinet, 1 compact range, 1 fridge **all along west/back perimeter** | Thin backsplash, light grease marks and floor scuffs | Open room center and unobstructed kitchen-to-hall exit |
| Ground — east flex room | Intentionally empty | Surface wear only | Free movement and multiple tactical paths |
| Upper — bedroom A, west-rear | 1 bed against wall, 1 dresser at perimeter | Very faint floor wear | Walk straight into bedroom and around bed |
| Upper — bedroom B, east-front | 1 small bed against wall | **Two printed socks** and a low-opacity cloth mark on floor | Socks are part of a floor texture, not obstacles |
| Upper — center hallway | None | Material wear only | Clear access to upstairs landing and bedrooms |
| Cellar — service area | 1 small wall-side cabinet | Shallow wall piping, **flat** damp-floor stains | Large empty movement floor; cellar staircase completely clear |
| Both stairwells | **Nothing** | Structural railing and treads only | No debris on stairs or on landing approaches |

**Eight objects total:** sofa, kitchen cabinet, electric stove, fridge, double bed, dresser, single bed, cellar wall cabinet.

**Movement geometry is unchanged:** physical door/wall collision and high-speed swept traversal still apply to architecture, stair rails and porch. The furniture visuals do **not** enter the collision list.

### Collision policy

| Geometry | Player collision? | Notes |
|---|---|---|
| Exterior and interior structural walls | Yes | Real apertures for door and window |
| Floors / landings / stair surfaces / roof ramps | Yes | Platform and ramp surfaces; ceiling also tested |
| Window panes, door leaf, porch supports, stair rails | Yes | Architectural obstruction; no invisible walls |
| Chimney and key structural columns | Yes | Designed obstacle for rooftop use |
| Sofa, beds, counters, cabinets, household furnishing models | **No** | Purely visual; even tall furniture does not block player |
| Socks, dust, paper, room scuffs, damp patches | **No** | Three transparent floor sheets, one per level |
| Wallpaper wear / backsplash / service wall conduits | **No** | Shallow non-physical decoration |

General procedural neighborhood houses have also had their earlier collidable furniture removed and simplified to a couple of visual perimeter fixtures. The bespoke hero-house artwork remains one-per-seed until approved.

## How the floor details work

`public/house-floor-detail.js` builds **3 lightweight transparent CanvasTextures** (ground floor, upper bedroom floor, cellar), mapped to the actual central walkable floor surface. Decals are seed-stable and intentionally subtle: two socks drawn with contours in the upstairs bedroom, tiny papers, low-opacity scuffs, damp cellar patches. These are **not** 3D objects, do not cast shadows, do not appear in player collision, and are fully disposed when an interior unloads. The same source is used by the normal playable world and the standalone showroom.

## Exterior / frame-hitch fixes

1. **Opaque shell popping:** the hero house's near-detail shell is hidden as soon as its exterior facade is loaded, rather than suddenly switching from an opaque box to enterable architecture when interior activation begins. The collider remains until the actual interior is ready; closing an interior no longer restores an ugly opaque hero-house body.
2. **Interior hysteresis:** near-detail interiors activate around **31 m** and remain resident to approximately **47 m**; recently active sites receive a stability bonus. This reduces jitter between competing buildings while crossing the street.
3. **Per-frame loading budget:** at most one interior activation and one deactivation per refresh tick; teleporting directly to the QA reference house can activate its nearby setup immediately.
4. **Lighting shadow budget:** small architectural trim and decorative CC0 furnishings no longer generate expensive shadow-map passes; large structural geometry still casts shadows.
5. **Camera broadphase:** camera avoidance rejects offscreen/faraway building bounding boxes before running precise 3D slab intersection; no Playtest 14 camera or momentum defaults were changed.
6. **Default graphics budget:** world mode caps device pixel ratio at **1.4** and directional shadow map at **1536²**. Add **`?graphics=ultra`** for the previous 1.65 / 2048² values if hardware can handle them.
7. **Live actual frame metrics:** the world HUD reports *wall-clock* FPS, **hitches above 55 ms**, worst hitch duration and render draw calls. The movement simulation still caps per-step `dt` independently.
8. **Showroom cutaway:** only the front facade and roof should disappear, not the entire exterior building.

### Browser playtest

1. `git pull origin main`, `node server.js`, open `http://localhost:3100`.
2. Select **Residential House Visual Test** or enter `http://localhost:3100/index.html?world=1&house=1&seed=open-house-22`.
3. Exit the porch, sprint back through the front doorway, rapidly rotate the camera at the wall, then run living ↔ foyer ↔ kitchen.
4. Sprint diagonally beside furniture: **no household prop should stop movement**.
5. Go upstairs; walk directly over the printed socks; their appearance should remain on the floor without collision or shadow.
6. Descend into the basement: check ceiling head bumps, cellar walls and central open area; there should be no random objects on the stairs.
7. Move outside 30–50 m from the house and repeatedly cross the activation boundary. Look for opacity pops / house facades vanishing.
8. Record the **FPS / HITCHES >55ms / WORST** readout outdoors, at the porch, inside, and around the basement stair.
9. F6 toggles actual building collision volumes; F3 shows camera diagnostics.
10. Compare `?graphics=ultra` and default graphics with the **same seed**. Use `http://localhost:3100/house-showroom.html` for visual inspection and PNG snapshots.

### Automated checks

- `node tests/residential-reference.test.cjs`: 80 seeds, all four rotations, entrances, stairs, roofs, 8 furnishing anchors, zero furnishing colliders, reserved central corridor.
- `node tests/house-decor.test.cjs`: 32 orientation/seed combinations, seed-stable floor marks, flat texture overlays, disposal and no decorative collision.
- `node tests/world-quality.test.cjs`: seeded multi-zone districts, enterable building geometry, no unexpected structural blockers.
- `node tests/house-materials.test.cjs`: material determinism, map channels and texture cleanup.
- `node tests/house-showroom-browser.test.cjs`: actual real-Chromium screenshots, GPU draw calls and material/architecture camera tour; requires Playwright and Chromium.
- GitHub Actions: [House visual QA](https://github.com/TBURK0/outside-the-wall/actions/workflows/house-visual-qa.yml) uploads its screenshot artifact when the browser stage passes.

## Next art acceptance gate

**Do not add more props.** First confirm that the house is readable and completely fluid to navigate at sprint speed; then tune floor finish, ambient light, stair rhythm, frame-time stability and doorway scale with screenshots or a short in-game recording. Once this house passes, generalize its collision-safe furnishing/decal rules across other residential models.

**Known limitations:** no advanced interior occlusion culling, no destructible windows, the furniture is nonphysical by design, and actual on-device frame-time measurements are needed to decide whether the GPU budget is sufficient.
