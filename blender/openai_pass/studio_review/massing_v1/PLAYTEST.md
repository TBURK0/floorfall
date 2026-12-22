# Floorfall V1 massing evidence
This is the isolated Studio Play review, not the active game. No facade, lighting preset, density, gameplay or streetscape authoring in this pass.

## Verified in Studio Play
| Seed | Occupied lots | Distinct occupied cardinal pairs | Violations | Recessed lots |
| --- | ---: | ---: | ---: | ---: |
| 20261220 (pictured) | 69 | 59 | 0 | 57 |
| 1 | 67 | 56 | 0 | 54 |
| 446267238 | 71 | 62 | 0 | 53 |
| 987654321 | 70 | 60 | 0 | 56 |

All four seeded samples passed zone, plot, setback range/support and envelope tests; min measured footprint dimension difference between cardinal neighbors 4 studs, min body-to-body cardinal gap 15 studs. Repeat on 20261220 produced exact full massing trace plus same layout signature (318f7113; mass signature 6e7babc1). The four are QA samples, not a test of every possible seed. Laws derive from the review's occupied grid and district ranges. Layout signature tracks occupied/template selections, original roads/flyovers and covers. The same original road code, density rules and RNG draws in the successful template/kit branch were preserved; active match randomizes its seed and no active seed was asserted.

For the displayed seed, 126/126 visible mass volumes are the collision parts; 57/57 sampled setback deck points supported and clear above; 57 upper roof support checks with zero misses; 138/138 outward public-margin overlap probes clear of the generated mass. The legacy proxy is noncolliding when V1 is shown. Actual Humanoid traversed street out/back and a generated terrace out/back; one test teleport positions it before each walk. This does not claim natural access to roofs, edge protection, interiors, NPC pathfinding, or global performance.

## What the fixed cameras show
The legacy view is deliberately the original successful-template branch's solid collider envelope, not the live textured game. The street comparison uses the identical camera, lighting, road and seed for both. V1 lowers the walls next to the near street, leaving much more open sky; middle podiums make stepped roof breaks and taller masses beyond more apparent. The terrace image shows a supported, walkable tier next to taller neighboring volumes; the old flyover continues to frame the view.

Insurgency 01 contributes stepped and overlapping masses, not the reference's destruction. 04 has continuous edge walls, a tight water-side route and a few taller shapes at depth; this broad, straight street loses its compression and irregular block continuity. 05's readable low street edge with a standout taller setback is closer to the result; our cadence still looks algorithmically alternating rather than like a settled street. On the terrace the distant edge exposes a light horizon strip, the unchanged dark green look mutes silhouettes, and the cyan reflective road dominates like standing water. Context beyond V1 would include tighter grouping and controlled landmark placement, a route to rooftops, and a separate surface/lighting/art pass; those are not approved or implemented here.

## Open the review
Open Floorfall_Massing_V1.rbxlx in Studio and press F5. Z street, X terrace, 1 legacy proxy, 2 V1, F first-person, T street walk, Y terrace walk. Source and reproducible build in this folder. No uploads or published assets.
