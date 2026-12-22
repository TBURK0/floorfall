# Playtest 23 — A/B Kenney Modular Residential House

## Goal and actual implementation

**Implemented on main:** a limited visual swap experiment on the ONE curated residential reference house. It uses actual **Kenney Modular Buildings** GLB meshes, not geometry inspired by them or a plan for future importing. All new architecture is optional and noncolliding. The original house physics, basement, two stair flights, structural doorways, roof, existing sparse furnishing selection, and procedural exterior remain the authoritative gameplay geometry.

**License:** Kenney Modular Buildings v2.1 CC0 (Creative Commons Zero); original creator Kenney. Vendored from [petroulacl/fps-buildings-env-kit](https://github.com/petroulacl/fps-buildings-env-kit) under `public/assets/kenney-modular/`. License and provenance are preserved in `public/assets/kenney-modular/LICENSE.txt`. Original: https://kenney.nl/assets/modular-buildings .

## What the A/B prototype actually changes

- 10 original Kenney modular building GLBs are locally included as `*.glb.b64` files: `building-block`, `building-door`, `building-window`, `building-window-wide`, `building-window-sill`, `building-corner`, `roof-gable`, `building-steps-wide`, `door-brown`, `window-brown-detailed`.
- `public/house-modular-kit.js` validates GLB headers, lazily parses models through the project's self-hosted GLTFLoader, fits them to fixed source-part coordinates, and rotates X-facing facades to maintain four house orientations.
- The **initial curated test selection** uses **4 interior structural wall panels + 2 solid front facade panels + 4 window units**. The remaining imported modules are validated in the asset catalog but are NOT yet inserted into the house, because replacing our true walkable stairs, open doorway or gable roof with a closed decorative asset would risk visual/collision mismatch.
- Every replacement loads asynchronously and swaps the visual source panel only **after** its model has successfully loaded. A failed GLB leaves the old panel in place. No new model enters the collision world.
- Kenney geometry adopts darkened PBR materials, casts no extra small-object shadows, and is cleaned up with the streamed interior.
- **Material A/B:** existing seeded plaster/wood/tile/siding/roof bump and roughness maps are preserved. The original house retains eight wall-side **noncolliding** furniture anchors, flat socks/stains/dust, and a large clear traversal spine.
- **Further simplification:** removed the horizontal west/east room-dividing walls on both occupied storeys and removed the cellar cross-partition. The reference plan now has just **six spacious functional zones**: entrance hall, ground-floor living/kitchen great room, open flex room, upstairs shared sleeping loft, open cellar, and side stairwells. Furniture remains at the perimeter.
- This is a limited **real asset experiment**, not a complete Kenney house mesh replacement or a finished photorealistic interior. The roof, door leaf, stairs, basement slabs and most major structural surfaces remain original by design to ensure 1:1 gameplay collision.

## How to compare

**Standalone 3D showroom:**

1. Run `git pull origin main`, `node server.js`.
2. Open `http://localhost:3100/house-showroom.html`.
3. Use the new checkbox **CC0 Modular Building Kit (A/B)** to switch the imported wall/window art on/off without changing the camera, layout or lighting.
4. Compare **Living**, **Kitchen**, **Upstairs** and **Exterior**, including dusk/night. Click **SAVE ACTUAL 3D RENDER AS PNG** to make A/B image pairs.
5. To force the original reference art at startup, open `house-showroom.html?kit=0`.

**In the playable world:** visit `http://localhost:3100/index.html?world=1&house=1&seed=modular-house-23&kit=1` for the imported kit; change `kit=0` to remove the kit. The same seed ensures the surrounding city and house are identical. Press H to jump to the home, F6 to see physics.

**Performance:** compare the world HUD's actual FPS, hitches above 55ms, and draw calls between `kit=0` and `kit=1`. The original 37 movement/camera tuning defaults were untouched.

## Visual acceptance checklist

- [ ] No new wall or window seals the main door or either stair passage.
- [ ] The one large ground-floor living/kitchen volume and sleeping loft look appropriately sparse.
- [ ] Modular interior wall materials feel less blocky in daylight and read clearly in night lighting.
- [ ] Outside window trim aligns with the physically glazed source aperture; report cases where GLB scaling warps a facade.
- [ ] Transparent floors with socks and cellar damp stains stay subtle and noncolliding.
- [ ] The modular toggle restores original panels without changing player movement or collision.
- [ ] The measured GPU cost per imported module is acceptable; otherwise batch repeated meshes / use baked variations.
- [ ] Keep the roof, stairs, real door leaf and basement shell original until a licensed modular visual has been aligned **without compromising the existing collision model**.

## Automated verification

`node tests/modular-house.test.cjs` checks all nine catalog model definitions (some variants are not currently placed), GLB v2 headers and mesh payloads; tests 80 rotated/seeded original house plans; checks a deterministic ten-part slot limit, large rooms and unchanged colliders. The GitHub Actions visual QA workflow runs this alongside the reference-house, decor, world and materials regression tests before the Chromium showroom capture step. Check workflow status before claiming browser screenshots are complete.

**Implementation files:** `public/house-modular-kit.js`, `public/assets/kenney-modular/`, `public/world-scene.js`, `public/house-showroom.js`, `public/residential-reference.js`, `tests/modular-house.test.cjs`.

**Next decision:** compare a real matched screenshot of the living room and front facade in both variants. Only promote the imported wall prefab if it improves fidelity AND has no new camera occlusion, clipping, startup or frame-time regression.
