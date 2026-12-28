# Floorfall A01 + Kestrel mini-alley R3 — independent actual art review

**45/70, REJECT.** Early composed visual exploration, not AAA, Roblox ready or native queue credit. Comparison to R13 44/70 is qualitative only; different assets and cameras, not matched improvement. R3 takes the strongest separate components from A R2/B R3 into a genuinely connected street, but still misses the photo board's layered architecture and atmosphere.

## Actual evidence
- Eye `alley_eye_r3.png`, RGB 960×720, SHA-256 `8f970f3644968f837acfffa2bc28cca79843f376c2e3b47c7eca9ff45174a423`, full Pillow decode verified. Natural render log reached Saved, Blender quit.
- Roof `alley_roof_r3.png`, RGB 900×750, SHA-256 `4d97aab01c774de934221203d1fedfc85673528fa6ca27adcf5761b6058566f3`, full Pillow decode verified. Natural render log reached Saved, Blender quit.
- Editable composition current SHA-256 `62c4afe226d22144624de616e717438d675c1a211af380b0e88bb2885caafeb4`. Separate A/B original source hashes in manifest. Corrected A Z bounds 0..13.8, B −.035..32.82. A art scale1.15, B1.0; intended curb lane ~3.07 shared visual units. Not engine-certified clearance/import or evidence of final scale. Surrounding context is preview-only.
- Pixel cues (not semantic segmentation): eye median Rec709 luma 28.42/255; all channels <20 in 34.231% full image. Near-uniform center sky sampled [137,151,153] within ±3 all RGB covers 4.016% full frame and is disproportionately visually dominant as empty vanishing slot. Roof median luma 82.09; all channels<20 in 4.086%. Low Cycles samples/no OIDN yield visible grain.

| Criterion | /10 | Evidence |
|---|---:|---|
| Silhouette/architecture | 8 | Two actual opposed facades, tall B service stack, lower stepped A, real bracketed side pod and roof tanks. Blank context box forms and featureless end overpower depth. |
| Detail density/scale | 7 | Eye reveals deep shutters, realistic framed openings, blade signs, rooted cables, awnings and practical housings. Mid/far sides are repeated window grids with little service distinction. |
| Material hierarchy | 6 | Cast concrete and dirty metal appropriately separate. Ground mostly uniform matte noisy dark gray, wide walk segments too clean; wet shoulders still long black geometric strips, not credible worn asphalt breakup. |
| Wear/environmental story | 5 | Few plausible curb fragments and rooted plants, some patch/oxidation; no convincing wet downspout/runoff relationship, only sparse facade wear and largely immaculate spaces. |
| Practical lighting/atmosphere | 6 | Warm practicals at actual storefronts and wet reflected highlight work well, no neon. Far flat gray gap, near darkness and grain prevent readable wall depth; no clear aerial perspective in eye. |
| Theme | 7 | Denser alley than earlier isolated models, no brick/neon; dark cool concrete and pale practicals. Still feels like newly constructed empty industrial/apartment passage. |
| Reference match | 6 | Reference alley has richer street material, layered narrow entrances and overhead graph, far end enclosed by real distinctive buildings. Aerial reference shows intertwined irregular rooflines, not detached blank slabs. Current look is strongly linear and spare. |
| **Total** | **45/70** | **REJECT**. |

## Three highest-return visual fixes
1. **Real layered end and massing depth.** Close the featureless gray vanishing slit with a traversable cross-street framed by substantial return buildings and stepped distant skyline beyond, derived from evaluated corridor bounds rather than arbitrary barrier/wall. Introduce midground edge recess/awning/cross-cables as spatial layers. Near context facades must have believable construction and rooftop edges, not blank slabs. High camera should show both opposing roofs and lane/connected ground instead of only B's side. Retain original camera for same-frame evaluation; add a more oblique eye camera (small offset toward curb, yaw to catch shop) rather than a centered infinite runway.
2. **Real wet asphalt/curb history.** Long black strips look like outlines or ink cutouts. Make integrated irregular dark damp shoulder with smooth roughness/thickness transition (not elevated planar shapes), localized shallow drainage near actual grate, asphalt aggregate and patched seams, dirty curb-edge water/dirt, a few clustered debris details. Avoid evenly continuous straight lines or more random clutter. Practical reflections remain physically motivated.
3. **Readable low-midtones and causal street detail.** Keep deep shadows and pale-yellow visible fixtures, but adjust cool overcast sky/exposure to reveal window reveal/panel repair details and distinct shop types. A few backed dark apertures with visible interior return walls, side blade-sign identity, drainage corrosion/ivy at joints. Reduce screen noise for final comparison if compute allows. Do not furnish interiors contrary to user focus.

R13 prior genuine 44/70 had one protruding cage and grounded salvage but repetitive enclosure and matte road. This scene adds actual opposing facade layout and practical pool/cross-cable hierarchy; it leaves comparable darkness and a new huge empty horizon issue. Standalone A49/B46 scores aren't directly transferable to the composed environment. Strict acceptance still each criterion at least 8, 3 genuine 1920px reviews with export/validation gates. No AAA admission.
