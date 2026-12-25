# Independent wet-road R2 review — optical improvement, nested bowl remains unacceptable

**Controlled physical optical mechanism PASS again; art REJECT as-is.** Actual three-frame CPU exploratory diagnostic only, no native/export/runtime/queue/AAA. R2 final `8fd5755611877dbe2a90338a403407f85989f4c594d917bfabdabafa1b87c1ff`, setup `c2d0e14008e6b135d1d4dec5d380f0838683331f488ef4b7b4eb3b51703ef5d4`, source `400bb5ce16a6f7d6891740f831a0531ae86e937186903dbfc48132666b0a3f4d`, source proof `584e78decd1d343be439d1823bc5acf5d03661fcea1b4ffae46dd92bc3f8d0e1`; setup equals final controls other than state/frames. Camera matrix exact historical R1B, eye 1.61m lens27mm, one owned pale practical, genuine source scan, actual IOR1.333. Actual water roughness changed .035→.10, top−18→−6mm, floor remains −65mm; closed source water depth now58.7mm vs46mm. R2 two-stage slope retains deep center and adds shoal at−20mm. Radial clearance narrowed to factor .00035 (conservative193µm minimum), floor gap300µm. Road mesh actual source 702 vertices/1400 tris and water302/600, both closed per source. No claim actual game collision or independently measured BVH path. Setup, source and old R1B three-frame evidence retained separately.

| R2 actual frame | SHA256 | Bytes | PNG CRC chunks |
|---|---|---:|---:|
| Dry | `0a767c82213de2b91041e86a8154d661899b9dcfd41588c24579033e5a7ce332` |2358445|304|
| Damp no water | `e3d2ed5a5ab5f3525903da77a9d2e86ce3de19cc3d918ea2f1a9ee31c86e36b7` |2409948|310|
| Damp and water | `7818b4d1696fdaf331aad9a6cc03ceca1a6c6d5d5e7d296fbbada7c05d2c3c3c` |2479542|319|

All three independently SHA/CRC verified, 1920×1080 RGB8; actual visible and controlled dry0/none, damp1/none, damp1/physical water.

## Matched independent pixel evidence

Manual rectangle x0,y0,x1,y1 exclusive, rounded luma .299R+.587G+.114B; >2 max RGB channel delta. No semantic segmentation or calibrated intensity. R2 compared same R1B ROI positions even though water top elevation and projected reflection moved by 3.84px (historical y872.63→868.78). Whole R2 >2 changes8.503% dry→damp and6.254% damp→water.

| ROI | Rectangle | R2 dry/damp/water median | R1B water median |
|---|---|---|---:|
| Reflection core |1075,850,1129,897|97/116.5/245|219|
| Broader reflection |1065,835,1140,912|95/115/219|97|
| Reflected pillar |1020,780,1080,835|96/105/79|64|
| Adjacent water |1210,865,1280,930|95/101/87|93|
| Outer damp margin |950,750,1000,770|91/100/94|78|
| Prior pale right shoreline |1305,910,1325,950|96/112/76|173|
| Prior pale left shoreline |905,925,920,960|91/106/70|173|
| New dark internal lower band |1060,1010,1190,1040|87/96/44|80|
| Remote road |700,570,900,650|99/99/99|99|
| Owned lamp |1100,70,1140,95|227/227/227|227|

Analytic specular center R2 **(1102.319,868.785)**. Independent luma≥245 mask in prior fixed rectangle x1065–1140,y835–912 gives **1273 pixels**, centroid **(1101.963,868.484)**, error **0.466px**; zero such pixels dry/damp. R1B same threshold1049 pixels, centroid1101.781,872.908 and error0.524px vs its own analytic solution. R2 water core has luma≥245 50.118% vs R1B41.332%; but all-three-channel white clipping in that rectangle falls21.474%→0%, broad rectangle9.437→0. The highlight now has visibly pale-yellow softened footprint rather than a clipped sharp white rectangle; still extremely bright and broad (broad median97→219), not a physically calibrated energy measure. Direct emitter and remote road are unchanged in sampled areas, zero >2 delta. Actual pillar silhouette softened but remains visible only water-on. This is genuine optical signal from actual dielectric, not merely damp material texture.

## Art judgment and next source changes

1. **R2 resolves R1B's severe white angular shoreline artifacts:** old right/left ROI water medians173→76/70; no longer obvious white slivers. The dry recess is also much subtler than old R1B. Real denser contour, reduced air gap and near-grade water surface are useful. Can't isolate which change removed the old optical artifact, as several changed. Retain this grounded mechanism and source evidence.
2. **But it now resembles an artificial layered pond basin.** The water has a conspicuous continuous black nested band enclosing a smaller lighter central shape. Lower internal ROI median44 vs old80 and R2 damp96, so issue is strong on-water differential, not just asphalt color. Source geometry explains plausible cause: water wall follows two explicitly linear shoal/floor segments, −6 surface/−20 shoal/−65 floor, with slope break and radial scale .95765/.85965/.62125. Reflection/refraction may accentuate the slope break/side interface; image alone not isolated optical causation. The actual outer shape and inner terrace create an engineered bowl rather than shallow irregular wet depression from the reference streets. A bigger number of angular points cannot eliminate a macroscopic annulus.
3. **Real next corrective geometry should replace the deep stepped profile**, not hide it with opacity, dark paint or overlay. Use a genuinely shallow continuous C1 radial/asymmetric basin (e.g. broad low spot shaped by continuous heightfield, max10–20mm below grade, water top near −1–3mm, irregular varying perimeter, floor tangent at central low region and road transition; no shoal/flat-rim steps). Select enough radial and azimuth samples to approximate smooth curvature and shared topology; derive true intersecting water contour by solving actual host surface height at water elevation, maintain watertight independent physical boundaries with minimum verified clearance hidden at below-grade shore. No floating water sheet or opaque side material. Validate host/water exact nonintersection and geometric depth/clearance and render same three fixed controls; inspect inner-band ROI plus new image-aligned line transects to show no concentric black ring. If visual ring persists, isolate water-side/floor interface in separate diagnostics before choosing model; no unsupported TIR certainty.
4. **Retain current softer actual dielectric response as starting point**, roughness .10 and real IOR1.333, no fake specular. A broad intense pale glow remains, arguably too glossy/bright for tiny shallow ordinary puddle. Preserve source-owner alignment and actual mirror centroid under revised elevation, add bounded small ripple normal or roughness variation only after geometric curve and optical interface verified; actual lamp-off/on or controlled exposure/fixture radiance rather than giant new highlight. Source ground still a dry sample, no street-context wet-pass.
5. **Damp pattern too circular and staged:** R2 damp image looks deliberately tan painted oval with distinct interior darker band. Instead let actual low gradient, gutter, tire wear/cracks and irregular drainage cause spread; localized material wetness continuous in physical world with asymmetric broad damp halo, not clean concentric patches. Keep original 4m scan true scale and source bytes. Integrate only into actual street after corrected standalone and actual visual optical tests. Current isolated single lamp/floor does not prove broader player-facing street, runtime or AAA.
