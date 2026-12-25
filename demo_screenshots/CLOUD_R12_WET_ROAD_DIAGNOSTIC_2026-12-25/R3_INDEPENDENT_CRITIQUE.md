# Independent wet-road R3 — optical PASS, scoped street-integration experiment recommended

**Controlled optical mechanism PASS; sufficient to test one measured shallow street puddle, NOT final art/native/export/runtime/queue/AAA approval.** R3 actual final receipt `2121ff8b09d6e9b35c7a4ef9a630e364f678cf8537030adcea3660de88edb589` (11251 B), setup `d197415cfc84776620b9e7f42c37eafbef3448ac419a18c3ce4a395ed07484ce`, source `626e46b23caf88b196cf7a9da497e1a058485c144a2c5f4e0eb1c4ad5df5bf42`, source proof `26c452d4682665a7ee266ee5d21fe8cfc705b91da2c1fa5b8887f9a5f5079d41`, actual log `8a582b278044cfca94e840940273bcc1d2f1a80b759cec8d910021067605a712` (48/48, saved all frames, Blender quit). Actual setup and final state controls/identity exact excluding state/frames; source proof exact original numeric receipt. Camera matrix, 27mm lens, three 2048² role image sizes, one owned area, IOR1.33299994, roughness .10000000149 exact prior R2. Source camera/daylight, fixed seed179/48 CPU samples/no denoise and light24W unchanged. Actual road tangent min .99999967487, 3036 smooth road faces, 1716 water side faces smooth; top water remains flat. Road source 3170verts/6336tris and water1850/3696 both closed; 12mm basin, water3mm below grade, depth8.75mm, radial gap .193435mm, floor gap .25mm, top source grade3.425% and max adjacent triangle normal jump .006186rad. Source nonintersection proof only, not actual street BVH/runtime.

| Actual R3 frame | SHA256 | Bytes | PNG CRC chunks |
|---|---|---:|---:|
| Dry | `72f19e179e601e09cf32effd5d49bf53fc9586fc281cbd159df9d26b2cf87365` |2364438|305|
| Damp | `2ce59ad08d0dfc91954fcb00814b2503130fcf54f995a57b94270bf1b9bfa56e` |2398500|309|
| Water | `883dd953b330275f50c771fbcb266917796d3070c721e1d538437ef916e002a7` |2462920|317|

All three full file SHA, CRC, 1920×1080 RGB8 IHDR and decode independently verified. Dry0/no water, damp1/no water, damp1/separate physical water as recorded. Prior R2 source/actual and review independently pinned; no old artifact altered.

## Matched image evidence

Manual fixed rectangle x0,y0,x1,y1 exclusive; integer rounded luma .299R+.587G+.114B, >2 max RGB-channel change. Whole-frame R3 >2 difference dry→damp **5.950%**, damp→water **2.983%** (R2 8.503/6.254%), reflecting the smaller, shallower water footprint and weaker outer wetness. This is not calibrated photometric energy measurement or semantic segmentation.

| ROI | Rectangle | R3 dry/damp/water median | R2 dry/damp/water median |
|---|---|---|---|
| Reflection core |1075,850,1129,897|94/115/245|97/116.5/245|
| Broad highlight |1065,835,1140,912|93/114/222|95/115/219|
| Reflected pillar |1020,780,1080,835|98/118/95|96/105/79|
| Adjacent water |1210,865,1280,930|96/103/95|95/101/87|
| Outer damp margin |950,750,1000,770|95/94/94|91/100/94|
| Prior dark lower internal band |1060,1010,1190,1040|86/91/91|87/96/44|
| Near new lower water edge (inside) |1070,970,1190,990|84/99/98|82/95/80|
| Remote road |700,570,900,650|99/99/99|99/99/99|
| Direct owned lamp |1100,70,1140,95|227/227/227|227/227/227|

Analytic mirror center **(1102.344,867.824)**. Actual luma≥245 pixels in fixed broad reflection ROI: dry 0, damp 0, water **1306**, centroid **(1102.051,867.604)**, error **0.366px**. No all-channel white clipping in this ROI. Lamp and remote sampled regions unchanged (0% >2 channel delta), outer margin water-on 0% >2 delta, prior band water-on only .1795% >2. Actual pale highlight and pillar reflection occur only in water-on. Source light ownership is grounded and analytic alignment extremely close.

The old lower annulus medians44→91 are strong improvement but old ROI is now mostly outside smaller water. New near-edge inside ROI water98/damp99 shows no broad black interior band. Fixed 20-pixel-wide vertical transect x1125–1145, 5px y groups: R3 water y970/975/980/985/990/995 =100/101/95/92/87/87, then thin boundary y1000/1005=59/65, y1010 onward matches damp102/97/94/91. R2 y1010–1055 instead stays 46/45/44/42/44/43/41/41/38/39. This distinguishes remaining shore outline from the prior broad nested bowl without claiming the geometries share normalized footprint.

## Art decision and bounded next prototype

1. R3 finally reads as a shallow puddle rather than two-stage engineered pond. The real continuous basin is visibly less severe, the old concentric dark inner terrace is gone, and genuine sharp-to-soft pale light response survives. This merits one measured contextual street test, not general art approval.
2. Remaining dark outline (about 10px in chosen transect) is too uniformly high contrast and crisp. The water contour has a small symmetrical lobed silhouette; real cracked gutters, broken asphalt aggregate and drainage should interrupt outline and vary shape causally. No opaque edge paint, false alpha or floating overlay. Existing source shape is an isolated test and must conform to actual host heightfield.
3. Highlight still bright, broad and noisy under 48-sample non-denoised CPU; real pale practical reflections are preferred but not oversized glowing blobs. In the street, choose one grounded near visible source and actual surveyed low spot, lock same camera and lamp off/on or damp/water control, evaluate source radiance and localized roughness/ripple only if needed. Source scan is dry; no blanket wet texture claim. Do not use frame denoising to hide optical defects; actual runtime reflection limitations remain untested.
4. Integrate only an exact measured small basin at real street geometry, retain slope≤~6%, valid watertight host/water and real intersection/separation proof, no positive walking intrusion, no canonical overwrite or assumed runtime collision. Under existing no-neon theme use pale-yellow practical light and cool natural sky. Compare contextual ground contact, route and true mirror alignment in actual eye-level and rooftop images; reject if dark outline/bright blob disproportionate or real source disappears.
