# R5B visible scanned wall/repair material experiment — independent actual review
**49/70 REJECT, material category remains 6/10.** Separate material-only candidate from exact R4 composition, not merged into R5 context. Unlike prior tiny cement-only test, this shows a clearly visible local near-pier material gain, but whole-scene standards remain unmet.

## Actual evidence and limits
- R5B matched eye RGB960×720 SHA-256 `820e8f832b80ff66c4dcacd8a4200260df04e76cd3b00d31f5c269fd8b02ae08`; R4 baseline `673b649cceebc02a57bbe2fae590c615f20f11f128635bb68834d010571ab139`.
- R5B oblique RGB960×720 SHA-256 `f06bc41e57f79eb4a02ac1dc36ba2d9d49cbbaf9e00a6fc9c8820629c9a7ffee`; R4 baseline `73d7449c1b3383c31815ac7faa1d4f7710179f79a1a72a152a75369ca8e88ebc`.
All actual PNGs full Pillow decode verified. Worker source evidence: 17 measured cast wall faces (1,374 sample hits) use exact CC0 2K rough-concrete WALL map at authored 1.2m scale with moderated normal and tonal variation; 3 repair faces (75 hits) use exact scuffed cement 1.6m, after 19,200 ray visibility samples. Receipt reports original geometry/UV/lights/cameras unchanged. Judge checked actual imagery, not independently rerun native ray/material gates or engine export.

## Same-view observational differences
- Matched: full mean absolute RGB1.1573/255, 5.0074% pixels any channel >10, 80.31% exactly equal. Left-near ROI x0..309/y140..599 mean2.480/255,11.457% >10; right-near x650..949/y100..549 mean.570/255,2.404%; road x350..699/y440..699 mean.1134,0.0231%. Left pier x120..179/y100..539 mean11.264/255,55.117% >10, median luma39.51→50.58.
- Oblique: full mean1.2013/255,5.2488%>10,78.903% exact. Same broad left ROI mean2.607,12.173%; right .708,3.073%; ground .147,0.149%. Left pier x95..164/y100..559 mean10.409,51.64%, median luma38.86→49.36. These are screen ROIs, not semantic or actual face coverage; sample noise may contribute.
- Compared with previous cement-only R4 experiment 0.123% full >10, this is a tangible localized material step, not just technical source proof.

## Art assessment
The foreground left structural pier and header brighten into a differentiated mineral cement and surface relief reads more plausibly, without blanket retint, geometry change or loss of overall lighting. This is not degraded art and can be retained as a candidate. However, the rest of the near/far facade material fields remain fairly uniform dark cement/corrugation with noisy low-sample rendering. The source scan detail is still difficult to read and the whole street remains synthetic/repetitive. Local contrast alone does not raise the overall materials score. Existing R4 criteria stay 8/8/6/6/7/7/7. No claim of broad scanned wall fidelity, runtime PBR readiness, AAA or native queue admission.

## Three next priorities
1. Adopt this candidate selectively in the latest actual context lineage after geometry corrections, with fresh visible face binding—not a blind transfer of old polygon IDs or global image tint. Broad original cast vs aged repair vs oxidized sheet metal hierarchy must extend beyond one pier.
2. Differentiate true visible wall zones by construction/age: controlled cast joints, runoff under sills/drains, repaired patches, rust at sheet connections; preserve actual scan scale and neutral roughness/normal strength. Wet road and metal shutter still need separate material families.
3. Evaluate a real closeup under current practical/world lighting and matching eye view once higher-sample/denoised rendering available; verify scan grain versus low-sample noise, retain material identity and avoid false AAA pass.

More facade/architecture/road context corrections remain necessary independent of this local material test.
