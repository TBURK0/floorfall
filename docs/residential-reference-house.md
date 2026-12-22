# Playtest 20 — Residential Reference House

**Goal:** Establish one intentionally composed, fully enterable house as the architectural quality benchmark before procedurally cloning the design across the neighborhoods.

**Status:** Implemented as a **single reference house per map seed**. This is an improved stylized prototype, **not** a photorealistic, finished game environment. The final visual evaluation and hardware performance must still be done in the actual browser.

## What changed
- `public/residential-reference.js` is a dedicated floor-plan and facade generator for a single house, not a random box building. Both the exterior and interior use one local (U,V) coordinate system rotated into the street-facing orientation.
- **Exterior:** actual gabled pitched roof and triangular end walls, shingle courses, horizontal siding interrupted by real windows/doors, trim, entry porch and steps, chimney, corner details, landscaping/debris and recognizable residential silhouette.
- **Entrance:** 2.85m physically open door with an open door leaf, porch posts and canopy. The portal is generated from the same entrance data used for collision.
- **Rooms:** intentionally placed living area, kitchen, furniture slots, first-floor rooms, basement service space and visible clutter. A room's colliders and visual placement share coordinates.
- **Stairwells:** two separate ramps, one ascending to the second floor and one descending to the cellar. Their geometry is exposed as continuous walkable surfaces; floor platforms reserve the shaft so the player does not teleport through solid slabs.
- **Basement:** true y-negative walkable cellar, not a fake basement prop; service fixtures, cellar stairs, lamps, floor material distinction.
- **Furnishings:** local CC0 GLBs for sofas, tables, beds, cabinets, desk, stove, refrigerator, sink, chair, lamp and plants, loaded near the reference house. Missing models preserve visible blockouts.
- **Camera:** the existing spring camera remains tuned to the Playtest 14 movement baseline. Ceiling/floor and ramp plane collision checks protect indoor camera travel. The reference house has a dedicated indoor camera distance clamp to avoid extreme tight-wall obstruction.
- **Collision:** solid doors/windows/furniture have independent world-space physics. High-speed diagonal sweep prevents wall tunneling. The reference house is pinned in memory while occupied.

## Test it in the browser
1. From the repo root: `git pull origin main`, then `node server.js`.
2. Open `http://localhost:3100`. Use **REFERENCE HOUSE** from the launch panel, or choose **VISIT REFERENCE HOUSE** in the world inspector. This jumps to the same curated house for any seed.
3. Enter through the porch door, inspect the living room and kitchen, use the two stairwells, explore upstairs and the basement, and climb onto the roof.
4. Use **F6** for wireframe colliders; test sprinting, sliding, dashing and jump head-bumps near the doorframe, stairwells, basement ceiling, roof and window casings.
5. Toggle **V** between first and third person, and compare indoor camera behavior in corners and while climbing stairs.
6. Compare with `?models=0` to isolate imported furniture from procedural room geometry.
7. Run `node tests/residential-reference.test.cjs` and `node tests/world-quality.test.cjs`.

## Automated QA
- The reference house test evaluates **80 seeds**, all four street-facing rotations, exactly one reference house per world, the required cellar and two upper levels, true doorway passage, clear upstairs and cellar approach, continuous roof/stair ramps, porch canopy head collision, furniture slots, finite geometry and gable-end alignment.
- A separate procedural world suite checks thousands of generic interiors and high-speed collision.
- These are *code-level* tests. Real-browser shader quality, GLB visual scale, z-fighting, stair camera feel and framerate need manual inspection.

## What is still required to call the house production-quality
1. **Visual art pass:** replace procedural box geometry with high-resolution, properly UV-unwrapped modular walls, doors, trim, roof tiles and stairs; add varied roughness/normal/ambient-occlusion maps from verified licensed PBR sources.
2. **Composition:** add storytelling (family photos, peeling wallpaper, broken glass, vegetation, tools, wires and personal objects), with controlled prop density and meaningful loot placements.
3. **Lighting:** add a deliberate interior lighting rig, skylight/window fill, local shadowing and post-processing tuned for both readable high-speed movement and atmosphere.
4. **Stairs and roof:** make visual stair treads and roof collision surfaces precisely agree, including angled contact at the edges. Current ramp-style stair collision is intentional but approximate.
5. **Camera polish:** test under low ceilings and against door jambs at different aspect ratios; eliminate any occlusion or camera-push jitter with camera fade/shoulder swapping if needed.
6. **Performance:** budget triangle count, GPU draw calls, textures and streamed lighting on target hardware. Only after sign-off should the prefab be replicated.

**Rule:** Do not apply the reference-house art complexity to every neighborhood lot until one actual house passes visual, movement and collision acceptance in a browser.
