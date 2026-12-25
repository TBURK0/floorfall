# Independent R12 D material critique — selective material assignment works, wall finish still wrong

**Verdict: reject as a final game look, retain the selective corrosion method and genuine scans.** Actual fixed exploratory material study only, not native/export/runtime/queue/AAA. Independently verified actual C PNG `24d8e654069b2d734428d3bd082e4c96ffa89f64d6a19916bb0ffd2a34ceb2b5` (2,808,532 B,359 valid PNG chunks), D `6d8dab604059eea0951ab5a21c1ac4b0e77857d4ccb9acbb4acba5760ad0cb52` (3,382,134 B,429 valid PNG chunks); both 1920×1080 RGB8. D actual source UV readback `aeae840fff4b92fa91a60339a652bcc5394d5a30a0cdea43eb21aa57abf9c643`, blend `e889802b3798d60feaa253b80a251494a2fd820baf096ab61b9ccce62019c79c`, render log `de01e0433d52dccb353ab640554e3ace93a8828b1fc7b171ebe82347346420fe` naturally ends Blender quit. Same B camera/daylight and geometry through pinned source per actual readback. D reports 23 UV-assigned source meshes,600 edges, max metric error 1.748e-7m, theoretical right-handed basis minimum .9999999702, not an independently measured actual Blender tangent/evaluated bevel/export proof. 19 metal meshes,3 broad rough concrete,1 real boardform insert. Original source CC0 bytes unchanged, roughcast at true 1.2m and striped insert at 2.1m. This is not a wall scan survey nor a matched real photographed cabinet.

## Same-image measured visual change (C→D)

Manual x0,y0,x1,y1 exclusive rectangular samples, RGB8 luma round(.299R+.587G+.114B). Std is luminance contrast, not material roughness. Delta=max absolute RGB channel difference. Whole median82→116, std41.24→39.53; 67.321% pixels >2 and54.392% >16. Because camera/light fixed the main brightness difference is surface assignment, not stylistic exposure adjustment.

| Region | Rectangle | median C→D | std C→D | >16 delta % |
|---|---|---:|---:|---:|
| Upper wall new roughcast |650,300,760,520|90→130|15.23→15.51|92.029|
| Lower new roughcast|650,920,760,1000|79→116|12.90→17.89|87.125|
| Upper right formerly plain repair|1120,50,1300,150|92→130|4.15→16.13|90.633|
| Middle retained boardform|815,240,880,500|83→83|11.43→11.43|0|
| Cabinet core|1120,570,1290,700|61→75|20.86→4.12|66.023|
| Upper oxide edge|1010,541,1030,580|39→57|11.09→14.99|62.051|
| Louver|1110,347,1300,364|25→98|15.75→34.94|84.954|
| Local handle zone|1297,660,1350,679|38→46|13.15→12.28|6.256|
| Below cabinet runoff|1460,785,1500,950|44→64|11.88→21.67|71.076|
| Left joint chip|790,555,812,614|39.5→43|33.06→32.64|2.234|
| Pipe|556,270,575,390|72→72|18.84→16.40|0.044|

## Reference-facing critique

- **Architecture/material logic improves:** broad walls no longer resemble rows of stacked masonry as with C. The narrow middle strip is physically bounded by existing macro panel seams and preserves the exact same cast-form row texture (measured zero delta at retained ROI). That is a legitimate contrast between older boardform insert and adjacent surface; not a brick blanket. However the broad new cast reads light beige-gray rough stucco or sprayed cement rather than worn dense brutalist cast panels. Upper wall RGB median [92,91,85]→[132,132,117] is substantial and entire surfaces have the same fine obsessive rough relief. Under the fixed daylight, it now overwhelms the charcoal-base urban reference's subdued panel hierarchy. Source 1.2m width is genuine: don't shrink/stretch it as a fix or fake new scans by blurring. Reserve this distinct rough donor for localized resurfaced repair/aggregate zones, use genuinely smoother but weathered seam-free cast source for primary mass, with distinct roughness responses. In next source-only successor use matched normal-strength A/B, e.g. source unchanged 1.0 vs 0.35 or 0.55 as shader controls, same physical period, no raw re-encoding; inspect whether coarse relief actually diminishes or predominantly resides in diffuse before deciding. Keep proper normal direction and existing bounded local bump, no stacking another global noise normal.
- **Selective steel is right but still overly clean:** C had blanket rust and ventilation plane structure nearly disappeared. D actual brings core back to B's muted blue-gray ([68,78,77]) and louver median98, restores recognisable vent structure. The D exposed edge now varied and real rust islands survive around the handle/perimeter. This proves bounded role treatment is visually useful. But vent folds and pipe still look like new utility install, while old edges are visibly worn. Add small physically plausible exposed/scraped lower louver edges at a few rain-exposed folds, clamp fastener corrosion, joint runoff and a slightly battered repair plate; do not reapply C's severe corrosion globally. Use actual sheltered state differences: selected recessed parts protected, lower lip/outer panel scratched, fasteners oxidized. Core alignment B75→D75 is correct but not a claim all protected pixels identical.
- **Wear needs shape and cause rather than surface intensity:** exact notch stays a flat black slit; real broken corner aggregate and a short irregular chip edge would sell damage. New wall below the cabinet retains darker patch but high-frequency roughness overwhelms the gravity-rooted streak. Don't add generic staining everywhere; identify lip/pipe exit/drain, use localized damp/runoff with distance-fading and visible capillary trace, distinct material roughness. Darker stain relative to new wall is plausible, but fixed camera cannot isolate optical damp response from diffuse and local prior masks. No proof of wet ground, repeat stability across multiple periods or raking light. A material coupon alone is not a facade art pass.

## Next priorities

1. Keep D selective corrosion mask exactly tied across four roles. Use a separate real smoother wet-weather cast material without masonry rows as dominant neutral, D's roughcoat in small repair regions, retain single genuine board-form strip or structurally authored cast bands. Controlled shader normal-strength comparison at fixed period and identical lighting before committing.
2. Weather utility parts selectively by actual mechanical exposure, then create small physically broken chip plus drainage trace. Preserve original fixed crop and a wider two-period repeat control. Distinguish normal/diffuse/roughness with matched controls, not invented runtime claims.
3. Apply accepted material candidates to actual street geometry and verify scale and visual hierarchy at player eye. This study has no roof/context, no verified wet reflection or actual game engine export. Do not confuse visual material progress with AAA approval.
