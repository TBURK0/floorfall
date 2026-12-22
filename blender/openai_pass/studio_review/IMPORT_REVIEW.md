# Floorfall / Block 04: Studio review

Open **Floorfall_Review_B.rbxlx** with Roblox Studio **File > Open from File**, then **F5**. This is a separate local test slice, not the active Floorfall place. Do not connect the visible Rojo server for the main game to this file. Rebuilding from this review folder uses `rojo build default.project.json --output Floorfall_Review_Probe.rbxlx` (the sources include the optional local route probe; remove the probe script from the review copy if comparing visuals only).

- **1–5:** shoulder-level street, market, rail yard, scaffold, exit angles.
- **F:** switch between free walk (WASD/mouse) and the selected fixed angle.
- **B** sets the clearer muted profile; **Tab** toggles it during Play if the viewport receives Tab; **H** hides the review HUD.
- The road is the clear route. The 16-tread scaffold is a short elevated viewpoint. This is a review street, not an implementation of Floorfall's complete scavenging/match loop.

## Engine evidence
`STUDIO_A_Before.png`, `STUDIO_B_Street.png` and `STUDIO_B_Railyard.png` are **Roblox Studio's own Play screenshots**. A is cropped on the right to exclude the Studio player-list name. B has review HUD/avatar/chat/player list hidden where applicable. `BLENDER_*` are a separate, deliberately labeled offline comparison with the original FBX PBR textures, not Roblox evidence.

Studio executed the standalone place's local Play server/client on Burkens. Both builds resolved **239 of 239** pre-existing mesh chunks (0 failures; visible HUD and Studio output). Settled sample briefly showed ~60 FPS in this viewport; not a controlled benchmark, frame-time distribution or full game FPS. Albedo detail is visibly present on selected surfaces, using the repo's referenced assets. This does not certify original Blender normal/roughness fidelity or that another account can resolve the existing assets.

## Critique and revised result

1. **Before:** the default cyan sky and gaps outside the lots killed the ruined-city silhouette. The center entry board filled the frame and hid the road. **Revised and retested:** added muted cloud cover, irregular backdrop silhouettes and extended ground; moved and reduced the board, and hid the avatar in composed cameras. The centerline now leads toward the gate instead of through a title card.
2. **Before:** pavement puddles picked up a bright blue cast; the shutters and loading apron collapsed into similar dark values. **Revised:** removed glass from the standing-water material, reduced road patch reflectance, and balanced lighting and mapped-mesh tint. The actual rail-yard view shows the rusted doors/carriage and separate foliage without new neon. Road reflections remain a cheap approximation and the sky is still flatter than the Blender treatment.
3. **Next meaningful art pass:** break the most repetitive brick stains and blue window bands with two or three locally authored decals and one larger landmark silhouette. Compare a 30-second footsteps route before raising visual density. Six mesh-heavy plots are enough for a review, not a proof of a whole AAA city.

## Mesh and raw FBX import boundary

The local place recreates six approved Overgrown template plots using existing `roblox/src/shared/OvergrownData.luau` mesh references, positions and dimensions, and existing project SurfaceAppearance color-map references. No new assets were uploaded or published. These existing IDs may require the same Studio account/access; when they fail, the HUD counts failures and proxy geometry stays visible. Do not treat the fallback as the FBX design.

To trial raw FBX without upload, work on a **disposable local copy**, use [Studio Importer](https://create.roblox.com/docs/studio/importer), select an `overgrown/*.fbx`, uncheck **Upload to Roblox** before committing the import, and compare its foundation with a 29.45×29.45-stud test pad. Size and orientation in this review came from the existing repository conversion; do not assume Studio's FBX defaults reapply normal/roughness maps or serialize local mesh data in every build. No collision proxies were added to the source FBXs; in this review use the route/scaffold proxies rather than making every render mesh collidable.


## Additional verification

- The disposable `Floorfall_Review_Probe.rbxlx` Play run checked actual Roblox collision and navigation: **22/22** centerline road samples hit collidable asphalt; **16/16** stair samples hit collidable treads at expected heights. Pathfinding returned **Success** for the main road (34 waypoints) and elevated scaffold (7 waypoints). These probes use one humanoid-size agent and sampled surfaces, not manual controller traversal or a proof against all collision cases.
- In the same disposable Studio window (after stopping Play), **Tenement_SiltCourt.fbx** completed raw **local** import with **Upload to Roblox disabled**, Add to Workspace enabled, and Anchored enabled. Studio's queue showed green completion and the workspace rendered the model. This trial was not saved over the probe or B. The default import showed grey fixture geometry / white window surfaces compared with the six-plot review, demonstrating that the default raw-import appearance and the reference in-game look are not interchangeable. Raw default scale, raw FBX collision and raw mesh serialization across save/reopen were not measured. 
- `ENGINE_EVIDENCE.txt` extracts only the review's asset and route diagnostic lines. `Floorfall_Review_B.rbxlx` is the recommended launch, and `Floorfall_Review_Probe.rbxlx` is the optional verification copy. No new Roblox assets, publish, commits, Studio-wide configuration changes, or changes to the existing main `roblox/play.rbxlx` were performed.

