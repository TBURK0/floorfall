# R1E exact contextual ivy recovery — two-view diagnostic, NOT AAA

## Evidence and provenance

- Prior R1D rendered its actual 1920×1080 street frame naturally at CPU4, 40 samples; its post-write PNG validator failed because a variable named `struct` shadowed the Python module. The source blend and readback were already saved. No source file was overwritten.
- R1E loaded a byte-identical copy of that exact saved blend; independently decoded the previous street frame, re-read and verified 222 actual plant meshes and 21 host meshes, exact source geometry/named UVs, cast/soil contact, and the same six near evaluated non-host triangle-surface tests with zero intersections. The actual scene's unchanged fixed street camera and 35mm supplemental grazing camera were verified. Only the missing close view was rendered; there were no geometry, lighting, or material edits.
- The supplemental close render exited naturally with code 0 after 4m45.20s at CPU4, 40 samples. Both actual RGB8 1920×1080 frames have full PNG CRC and zlib scanline verification; supplemental close independently fully loaded in Pillow. Original E1E model, saved R1D context blend, old original PNG, and original receipts remain unchanged.
- R1D actual street SHA `64aef01ffbc4eb15e053b1136c77fe67d0ba953dd292a322fe02e0e367d80d03`; supplemental close SHA `a5ba26c112bc4e1d22f6dd6461efba44e674b3307cec163c138ebfaec21cdf9a`; exact editable model SHA `fa48f2f7c51e643324346619cb320ac27b741ebc10f5bfcc4306a510686c26e5`.
- See `ACTUAL_CONTEXT_RECOVERY_RECEIPT.json`, `RECOVERY_READBACK.json`, `STREET_MATCH_DIAGNOSTIC.json`. This is not a runtime or formal queue approval.

## Harsh actual image comparison

The important improvement is local, not city-wide. In the fixed street view, the former R3 lime specks on a left upper-story concrete pier become a more continuous cluster of muted foliage. In the selected visible pier ROI (x=900…999, y=150…404), an explicitly non-semantic RGB green proxy rises from 3.42% to 6.20%. Whole image proxy moves only 4.248% to 4.281%; whole image mean absolute RGB byte change is 0.097. The root/seating improvement is genuinely present but foliage is almost invisible at street scale.

The actual close provides a necessary reality check. The stems emerge from the same real cut concrete niche, and foliage hugs the real host without penetrating its nearby cables. However, star-like leaves look flat and similarly oriented, the fine stems hang too uniformly, and the top soil/niche silhouette looks like a single unnatural flat polygon. Broad cast pier has too little local water streak/lichen transition around the growth; greenery is evidently attached but not visually integrated into the damp-concrete story. Window frames and boarded aperture are very blocky and smooth at this distance.

Against the user-provided Kowloon aerial and cluttered alley/city photos, the weak street still reads as a uniform corridor with sparse signs and repeated shutters, similar building rhythm, an empty pavement and little reflected wet light. No amount of one-pier improvement can meet the required overgrown ruined urban density. The current muted no-neon palette is correct but the scene lacks differentiated weathered architecture and depth beneath the canopy. Preserve the unobstructed route and do not confuse density with random scatter.

### Non-formal diagnostic score (not an independent final AAA approval)

| Criterion | /10 | Why |
| --- | ---: | --- |
| Silhouette | 4 | Real rail/cable visual structure but repeated slab silhouettes; close plant lacks distinct layered canopy. |
| Detail density | 4 | 106 cards exist; visually sparse at street scale; street surfaces are empty. |
| Materials | 4 | Physical cast UV and subdued foliage improve; flat cards, uniform cement wear and bland window trim remain. |
| Wear/story | 3 | Real seated root is progress, missing adjacent moisture/lichen narrative and decay. |
| Lighting | 4 | Owned small pale-yellow practicals and cool sky good, but broad value structure remains flat. |
| Theme match | 5 | Concrete, metal, no brick/neon, plausible overgrowth; weak megaslum density. |
| Reference match | 3 | Missing rich reference layers and irregular urban accumulation. |
| **Total** | **27/70** | **Street art REJECT; R5 conditional distant background only.** |

## Next iteration requirements

1. Replace the exposed flat-shaded root opening silhouette with structurally irregular layered fractured edges, actual soil and root tangles. Keep root and grip actual intersection gates.
2. Use linked causal moisture and wear around the habitat, not a blanket stain. Preserve exact physical-scale cast maps and distinct vegetation color/opacity/normal/roughness.
3. Vary leaf shape/curvature, branch side, branch density and transition between old and young leaves, not saturated green or repetitive cards. Improve cluster shape at distance while keeping the real window/shutter and protected routes.
4. Only add further foliage to measured existing hosts, e.g., real water runoffs or damp seams with verified cut/soil seats, then test actual new E2 scene BVH against utilities, aperture and travel paths. Source-diff and receipt comparison confirm this exact L1 pier's E2F base role matches E1E, but this does not grant placement clearance for the changed E2 scene.
5. For final city work, solve meaningful architecture silhouette, clutter clusters, deeper compositional layers, cracked/wet asphalt and sky hazing. A separate true street/full rooftop iteration is required; these two frames are diagnostic evidence, not a production result.
