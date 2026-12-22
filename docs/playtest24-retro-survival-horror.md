# Playtest 24 — Retro Survival Horror Art Direction

**Implemented in `main`**, inspired by the low-resolution audiovisual *character* of late-1990s console horror and early low-poly PC survival games. All shader code, color treatment, lighting and procedural textures are original. No Biohazard, Resident Evil or H1Z1 game archives, protected meshes, shaders or textures were extracted.

## Why this differs from adding another modular kit

Simply swapping ten wall models didn't meaningfully change the game. The larger art-direction difference comes from how the entire scene is drawn: reduced rendering resolution, pixel stepping, coarse wall textures, limited palette, ordered dithering and subdued colored fog. This applies to city streets **and** the walkable house. The modular walls and collision-safe sparse furniture remain in place.

## Current rendering implementation

`public/retro-render.js` builds a complete retro raster stage using real Three.js scene rendering:
- Real source world first renders to a `WebGLRenderTarget` at **288 logical pixels high** and width proportional to the browser aspect ratio.
- The final fullscreen pass samples this buffer with nearest-neighbor pixel centers.
- A 4×4 Bayer pattern introduces ordered color dithering.
- Palette colors are quantized to 22 levels per color channel after a muted blue-grey / olive film grade and restrained vignette.
- The shader preserves camera geometry, map generation, physics and world space, and resources are explicitly disposed.
- Optional `retroRes=low` uses 224 logical pixels high for an even older, coarser image.
- Retro material mode changes nearby house surface maps to **nearest mipmapped texel filtering**, reduces metal shine and increases material roughness; city fog is darker and nearer than in the original clean high-resolution mode.
- **F9** in the world toggles both raster and material/fog treatment. The original and retro views use identical building meshes, camera paths, seed and player movement.

## Preview / QA

From the repo directory:
```powershell
git pull origin main
node server.js
```

- Default retro mode: `http://localhost:3100/index.html?world=1&house=1&seed=retro-horror-24`.
- Clean high-res comparison: `http://localhost:3100/index.html?world=1&house=1&seed=retro-horror-24&retro=0`.
- Extra-coarse retro: `http://localhost:3100/index.html?world=1&house=1&seed=retro-horror-24&retroRes=low`.
- House photography studio: `http://localhost:3100/house-showroom.html`, with a checkbox **RETRO 288P / PS1-STYLE GRAPHICS** and the existing modular-kit A/B.
- **F9** toggles the retro view while moving through the same procedural world.
- **F8** opens seven viewpoint/lighting studies and the screenshot exporter. Captures now use the active retro renderer, not the high-resolution bypass.
- **F6** displays unchanged architectural collision boxes. The house stays a six-zone open floor plan with eight *non-colliding* perimeter furniture anchors.

## Validation and limitations

- Fast tests run via `node tests/retro-render.test.cjs`. They check that retro rendering uses two real draw passes, that high-res mode uses one, scene tone mapping/exposure is restored, internal resolution scales with screen aspect, and GPU buffers and shaders are disposed.
- GitHub Actions runs this alongside movement / 80-seed house / material / modular GLB / floor-decal / city-layout regressions in [Modular House Contracts](https://github.com/TBURK0/outside-the-wall/actions/workflows/modular-house-contracts.yml).
- GPU screenshot QA is run separately in [House visual QA](https://github.com/TBURK0/outside-the-wall/actions/workflows/house-visual-qa.yml). A code-level PASS does not establish good in-browser appearance; inspect actual native browser screenshot assets and hardware FPS before claiming final visual signoff.
- This is a **retro renderer applied to original modular geometry**, not extracted copyrighted game models or exact emulation of a commercial engine. Full old-console character may eventually call for lower-poly hand-authored architecture and custom UV/texture atlases.

## Next refinement after visual review

Build one brand-new original haunted/abandoned house kit rather than repeatedly reskinning the generic suburban prefab. Prioritize old PS1-style geometry and chunky atlased wallpaper/wood textures, visible door depth and believable stairs. Maintain the central 3.86-meter corridor, minimal room dividers, sparse furnishing along walls, and zero decorative collisions. Then apply the same art language to the industrial and medical districts, without copying proprietary source assets.
