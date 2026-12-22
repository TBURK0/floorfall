# Floorfall photo-corner local review
All snapshots and source here are isolated from the game and asset queue. Keep the original hero import (14 local MeshParts) and original locked registration geometry; no assets published. This is a local Studio test, not a shared place or AAA sign-off. A local copy may rely on the imported local mesh asset data present on Burkens; portability to another account/machine was not tested.

## Exact native R4
- Floorfall_Photo_Corner_R4.rbxlx; SHA256 EC3AFC32C1A19FF7E735AF6060F3FDF94D08110DD7EC392F2F8A690A41C0CAEF.
- Studio 0.751.0.7511598, actual Play Client view; native window titled this exact path. Entry and reverse eye-level viewed; aligned overview, near detail and roof were not observed in this checkpoint because OS capture overlay intercepted input. No local screenshots saved; never present tool screenshots as exported files.
- Built-in native Brick now renders on both wall planes, with shallow selectively rebuilt masonry and different glass tint. Real reference-model shutters, bands, wall openings, metal stairs and load-bearing walls retained. Continuous route, curb, opposing sidewalks, recessed contextual banks, darker metal, repaired horizon, one pale practical, localized vegetation and runoff.
- Accepted visually only as improvement over the previous photo-corner native test, not final: unusually high-contrast uniform stock brick/mortar, repetitive adapted distant structures, clean street still reads too new, practical barely shapes the shot, sparse path story, rear/roof not approved.
- Reference usage: City-03 hero shapes and street perspective; Insurgency-01/05 proportional mass hierarchy; Stray 01 practical focal light role only; Ready or Not and TTK weathering/environmental wear role. Dark-green desaturated and a single pale-yellow practical, no cyan lighting/neon. No external game or photo image is shipped in the place.

## R4 numeric evidence (separate from visual observations)
Studio log: 0.751.0.7511598_20261221T034703Z_Studio_A92B7_last.log
2026-12-21T03:49:16.579Z [PHOTO R4 ENGINE] floor=9/9 head=9/9 contextual=1145 dressing=681 lights=1 noNeon=true
2026-12-21T04:05:20.815Z [PHOTO R4 PERF] viewport=1350x590 samples=399 median=16.64ms p95=18.51ms
2026-12-21T04:05:20.815Z [PHOTO CORNER AVATAR] 2:PASS / 3:PASS / 4:PASS / 5:PASS / 4:PASS / 3:PASS / 2:PASS / 1:PASS
This is a single local-avatar round trip with a setup teleport, not mobile perf or native access to roof. Roof camera is visual only. R3 under same viewport had 399 samples, median 16.66ms, p95 17.92ms, no performance improvement claim.

## Playing the isolated test
Open the versioned place locally and use F5. X: entry. C: reverse. Z: photo alignment view. E: contact detail. O: overview from roof height. F: manual first person. T: native sidewalk walk + return. Shift+F5 stops Play. Do not save runtime-generated changes over originals. 

