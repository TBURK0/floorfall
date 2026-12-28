# R16E 31-piece experimental integration — SOURCE ONLY, NOT ART
All four prior installed-runtime diagnostics naturally passed and independent evidence-chain seal SHA `4bab354d669e72edde9f3ada945c26dffdeb9f6a32944462b64e945a32dc1ab0` is exact. This source-only integration is a separate candidate on exact old model SHA `6a4d5558e4eb2fb825b512499c001f94cf9d633f82b6d23849b03bed0cac27d4`, not canonical.

**31 exact source named meshes, 380 source triangles**. The new geometry driver creates only the validated source names/vertices/triangles/metric UVs; it installs no material clone, no media, no road, and no actual light. 4 dark-frame parts use existing verified `Corner_dark_frame`; the lens uses existing `Corner_lantern_lens`; all 5 panel and 21 steel pieces use verified image-free `Corner_tank_metal` as an explicit temporary procedural fallback. Correct original `Corner_panel_metal` / `Corner_steel` graphs require missing source media and are NOT bound to these 26 pieces. No new material graphs or external texture assignments, no modification to existing materials, objects, roads, images, world, cameras, existing lights, or source .blend. The fallback is not final appearance. Exact original image references are preserved; missing original media makes visual review HOLD until actually restored.

Driver SHA `d39f1ca3de21cdfded3f795419aae65c28acf71fd1ba06e81b0f354d9d86cd09`; source test SHA `940b499b0e64b49d7b738f55b72867f07a8ed26c09518f5f2947ce0c3a4a30a4`; actual terminal source test receipt SHA `63083d5361a53dd5de57528b22a81f4d949992930db50594aeeb9684d5674a56` (no Blender launch). Test verifies 21 exact inherited input pins, exact 31/380 source arrays, UVs, role counts and graph images, no positive old AABB overlap. No actual candidate yet.

## Future root-authorized run
Installed `/usr/bin/blender` SHA `0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4`, reported Blender 4.3.2, **not official-runtime equivalence**. Before each Blender subprocess, root grants a CPU2 slot and verifies fresh RAM/disk/process guard. Driver beside staged diagnostic source (same project scratch root); output directories each unique, empty, directly beneath driver's folder.

Use flags common to each mode:
```
--plan /abs/EXACT_INSTALLED_RUNTIME_DIAGNOSTIC_PLAN.json
--seal /abs/ACTUAL_INSTALLED_RUNTIME_DIAGNOSTIC_FOUR_STAGE_SEAL.json
--graph-projection /abs/ACTUAL_NATIVE_IMAGE_AND_GRAPH_PROJECTION.json
--driver-sha d39f1ca3de21cdfded3f795419aae65c28acf71fd1ba06e81b0f354d9d86cd09
--output-dir /abs/fresh_output_beneath_driver_folder
```
Graph projection SHA `5e855b7b7c94c9b440d87dc1057c569cede9f0fae19f0003f963efb045695a1e` is the exact actual R16D graph projection (already restored read-only in current scratch). The driver requires exact 21 plan pins and 4-stage seal, and fails closed on divergence.

1. **Save**: load original exact model by `/usr/bin/blender -b "$ORIGINAL_MODEL" -t 2 --python-exit-code 1 -P "$DRIVER" -- --mode save` plus common flags. Verify old scene mesh data/slot/bounds, create 31 native meshes in new named collection, validate each native V/F/UV/bounds equals source and no positive old overlap; 13 fresh route volumes each 9 body rays +9 grade/headroom pairs post-install. Confirm untouched original nonmesh/material/image/world/camera inventory. Save a new experimental .blend copy only, no source edit, record exact SHA in `EXPERIMENTAL_SAVE_RECEIPT.json`. Capture real external natural exit and archive candidate/receipt/logs before advancing.
2. **Reopen**: load exact saved experimental candidate, mode `reopen`, fresh output, common flags plus `--save-receipt ABS --save-receipt-sha SHA256 --save-natural ABS`. Verify old data/slots/bounds and all 31 native meshes/source bytes/material fallback roles again, rerun same bounded route checks. Only if independent external natural0 plus `EXPERIMENTAL_REOPEN_RECEIPT.json` is actually verified is the separate candidate structurally valid for further experimentation.
3. **Optional technical preview**: mode `preview` on exact same candidate, fresh output, above flags and `--reopen-receipt ABS --reopen-receipt-sha SHA256 --reopen-natural ABS --camera STREET_EYE` (or CANYON_STREET). Automatically fails/HOLD if any old external image is absent. After real restoration only, 1280x720 RGB8 / 12 OIDN Cycles samples, no model save, specifically **NOT ART or matched prior 1920px art-quality render**. Temporary fallback appearance still not final.

Source-only release. No actual installed candidate, save/reopen, preview or visual claim yet. No historical sweep replay/certification, original official-runtime recertification, or queue/AAA admission.
