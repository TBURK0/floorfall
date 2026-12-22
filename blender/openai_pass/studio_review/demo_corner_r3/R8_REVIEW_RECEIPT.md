# Floorfall: native photo-corner R8 candidate

Playable in local Roblox Studio on the source computer. File: Floorfall_Photo_Corner_R8.rbxlx. SHA-256 7D32245036AC33FE7CCB853FCA77AD908375214ECD0333B456B583C4B7BFD7E8.

## What changed
- The same 14 original hero meshes preserve the City-03 arches, fire escape, cornice and height; Roblox now visibly renders native masonry on the facades instead of untextured plastic.
- One closed but physically recessed pedestrian entry is recognizable beside a separate shut delivery bay. The light belongs to its real housing. Corrected R6's inherited visible grille occlusion in R7 without altering the fire escape, then softened oversized door grain in R8.
- Context is a rooted two-bank street with actual recessed dark windows and more variation in roof cap, bay count and material. The R8 foreground block is set back to expose the reference hero on the aligned camera, while the reverse remains physically grounded. Roof is a dark lapped membrane with an access hatch and drain details instead of stone cobbles.
- One pale practical, no neon. Drain grates, concentrated dirt at catchment and threshold, a few rooted plants, irregular curb-side water.

## Exact native evidence
Observed in Roblox Studio 0.751.0.7511598, active Play Client, full fixed viewport 1350x590. R8 entry, reverse, aligned street, and roof-height reviewed natively by builder; exact E close angle is inspectable on demand. No durable screen capture image saved here.
Raw lines from 0.751.0.7511598_20261221T034703Z_Studio_A92B7_last.log:
2026-12-21T04:11:37.499Z [PHOTO R8 ENTRY] openingRays=9/9 minDoorRecessFromMouth=0.58 studs parts=68 closedInterior=true
2026-12-21T04:11:37.502Z [PHOTO R8 ENGINE] floor=9/9 head=9/9 contextual=1090 dressing=925 lights=1 noNeon=true
2026-12-21T04:11:51.231Z [PHOTO R8 PERF] viewport=1350x590 samples=398 median=16.62ms p95=18.52ms
2026-12-21T04:11:51.231Z [PHOTO CORNER AVATAR] 2:PASS / 3:PASS / 4:PASS / 5:PASS / 4:PASS / 3:PASS / 2:PASS / 1:PASS

The 9 opening rays show geometric depth from the frontage to the closed leaf; not permission or proof for interior traversal. Actual sidewalk round trip has one setup teleport; roof is an inspection camera, not a playable rooftop route. Timings are local and do not imply a performance improvement or device-wide benchmark.

## Open/review
Open locally, acknowledge Studio's one-time migration notice if present, then F5. X player eye; C reverse; Z City-03 alignment; E entry detail; H roof height; F first-person manual; T physical sidewalk walk out and back. Shift+F5 ends Play. Do not save runtime changes to versioned source. Prior candidates, game place and asset queue are untouched by the demo authoring.
Visual acceptance still requires independent review. Stock mortar contrast, uniform glass, low wet response, long sterile roadway and reverse horizon silhouette prevent claiming AAA or reference parity. No uploads, publish, runtime benchmarking beyond this local viewport, or portability warrant.

