# OUTSIDE THE WALL — Playtest 21: Residential Materials, Lighting & Visual QA

**Status**: Visual-quality code shipped to `main`. The curated house is still a stylized, modular prototype, not a photorealistic AAA scene. Browser screenshot CI is configured; review workflow status before describing captures as verified.

## Two complementary ways to inspect the same house

**Isolated art showroom — easiest place to judge visual quality**

`http://localhost:3100/house-showroom.html`

- Loads the same `makeReferenceHouse`, `makeReferenceHouseExterior` and `referenceGableTriangles` used by the world generator, without the thousands of other city lots.
- Shows authored structural geometry, explicit basement access, real local glTF furniture, yard dressing, tree shadows, day/dusk/night presets and editable camera.
- Seven named views: street, entry porch, living room, kitchen, upstairs, basement, rooftop.
- Mouse-drag orbit, mouse-wheel zoom; Shift+drag pans; optional cutaway of front wall/roof, wireframe mode and PBR texture toggle.
- **SAVE ACTUAL 3D RENDER AS PNG** creates a screenshot from the WebGL canvas (not an AI-generated picture).
- Visible draw-call, triangle and GLB-furniture counters for basic real-hardware performance feedback.
- `?materials=ultra` generates 512×512 triplet textures for close-up material inspection; default 384×384; `?materials=low` supports 192×192 in the full game.

**Playable house — test collision + interior camera while moving**

`http://localhost:3100/index.html?world=1&house=1&visual=1&seed=house-visual-21`

1. Click **ENTER RESIDENTIAL HOUSE LAB**.
2. **F8** toggles camera/lighting quality studio using the **real, playable Three.js world scene**.
3. Click the 7 named viewpoints / 3 lighting presets. Press **1–7** to switch camera positions.
4. **CAPTURE GAME RENDER AS PNG** exports a screenshot. **P** is the studio shortcut. Exit with F8 or Escape.
5. Press **H** to teleport just outside the reference house for interactive movement. F6 shows actual collision volumes; F3 shows camera diagnostics.
6. Sprint/sliding at the entrance, climb two stairs, enter the cellar, jump at upper ceiling and roof. Move outdoors and indoors repeatedly.

## Material improvements

`public/house-surfaces.js` creates *seeded original* albedo + bump + roughness maps for six material families:
- **Siding** — aged horizontal lap seams, discoloration and weather streaks.
- **Plaster** — multi-frequency wear with fine pores and irregular surface stains.
- **Wood** — staggered floor joints, subtle grain, scratches and creasing.
- **Shingles** — offset roof tab pattern and rough mineral wear.
- **Tile** — grouted old-cellar / kitchen style surface.
- **Fabric** — visible fiber crosshatching and edge-wear details.

Surface lighting now depends on small relief and roughness variations, rather than purely painted colors. These materials multiply the curated per-surface colors already in the procedural geometry.

### Startup performance
Early 512px triplet build was approximately 19 MB and took ~4 seconds in a standalone pure JS timing test. This was too slow for a normal game start; the **default is now 384px** and a 192px low mode is available. Texture generation can eventually move off the render thread or be cached per reference house.

## Architectural detailing and storytelling

`public/residential-reference.js` adds a curated set of nonblocking visual features: two stories of shutters, ridge caps, downpipes, porch sconces, house plaque, painted trim, masonry foundation, plant beds and weathering; the foyer has a distinct threshold and hooks, kitchen has counters and backsplash, bedrooms have rugs and fixtures, and the cellar has joists, cables and utility runs.

Doorways, stairwell strips, front-porch canopy, floorplates and collision layout remain governed by the existing house source. Dressings are intentionally mostly noncolliding. The game's moving camera retains its baseline values; the QA camera is a separate temporary spectator view.

## Offline 3D dependencies and licenses
To eliminate unreliable runtime CDN downloads and make the build reproducible, `public/vendor/` now contains the pinned official **Three.js r180** ES modules and addons:
- `three.module.js`, `three.core.js`
- `controls/OrbitControls.js`
- `loaders/GLTFLoader.js`
- `utils/BufferGeometryUtils.js`

The official Three.js MIT license is vendored in `public/vendor/LICENSE-threejs.txt`. The local furnishings are from Kenney Furniture Kit under CC0; asset origins are documented in `docs/playtest19-building-quality.md`.

These are original or appropriately licensed assets—not copied Resident Evil or H1Z1 models.

## Screenshot automation

`.github/workflows/house-visual-qa.yml` configures GitHub Actions:
1. Install Playwright and headless Chromium.
2. Start the local game server on port 3100.
3. Run `node tests/residential-reference.test.cjs` and `node tests/house-materials.test.cjs`.
4. Run `node tests/house-showroom-browser.test.cjs` to capture all **seven real Three.js WebGL camera views** and require actual triangle/draw-call counts, valid PNG bytes and distinct frames.
5. Upload image PNGs and `showroom-metrics.json` in the workflow artifact named **house-visual-qa**.

GitHub Actions results appear under [Actions → House visual QA](https://github.com/TBURK0/outside-the-wall/actions/workflows/house-visual-qa.yml). Download the artifact to view actual renderer screenshots when the workflow passes.

An older whole-city stress test `tests/house-visual-browser.test.cjs` remains for later testing; it proved too expensive for early software-rendered screenshot CI. The focused showroom test is intentionally the first visual acceptance gate.

### Review checklist before cloning this house
- [ ] Readable architectural silhouette at street distance; distinguish shutters, trim, porch and roof.
- [ ] Entry gap still reads clearly, even at dusk/night, and furniture does not block it.
- [ ] Floor / stair / cellar transition and wall-to-floor lighting are plausible.
- [ ] Materials show fine detail without moiré, banding or artificial color repetition.
- [ ] Indoor and outdoor exposure are legible; basement lights do not blow out.
- [ ] Distinct seven views and the day/dusk/night presets capture without browser exceptions.
- [ ] Simulated browser automated tests pass; then visually inspect images for errors and iterate.
- [ ] Real target Windows/GPU screenshots and FPS confirm acceptable quality and speed.

**Main principle:** this is one visually controlled house, not permission to spawn 1,000 expensive house prefabs. Promote only the proven mesh/material kit into the procedural library after QA.
