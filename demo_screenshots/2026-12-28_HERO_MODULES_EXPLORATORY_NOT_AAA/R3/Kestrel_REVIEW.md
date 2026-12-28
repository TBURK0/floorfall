# B Kestrel Service Tenement — R3 independent actual art review
**46/70 REJECT** (8 silhouette / 7 detail / 7 materials / 5 wear / 6 light / 7 theme / 6 reference). R2 43/70, R1 40/70. Real material/geometry progress; no AAA or strict queue pass, all previews below 1920px.

## Evidence
- Full-fit street 960×720 RGB, full verified Pillow decode, SHA-256 `7174775ee83a450c5d0c987125da2e7c23b04aff97988d1b525b32c637d60614`.
- Eye 960×720 RGB, full verified Pillow decode, SHA-256 `1fc1b983fd15a96fc8fb104506bec762a0d1ac49a01a1c497436bcaea5e5e43f`.
- Compared R2/R3 generator camera definitions verbatim: same street loc (30,-47,17), aim (0,-1.6,15.9), lens35; same eye loc (9.4,-22,3.1), aim(-2,-1,8.1), lens31. This checks named source camera definitions, not full runtime matrices/hash-chain.
- Direct PNG delta R2→R3: street mean absolute RGB difference 2.089/255, 5.205% pixels any RGB channel >10; right facade region (x=590..724, y=135..644, includes pod/adjacent facade), 42.094% pixels >10 and mean difference 15.481. Eye 1.321/255, 3.382%. Low sample render noise contributes; differences are observational, not semantic segmentation or production validation.

## Findings
Actual R3 visibly resolves repeated black sidewall horizontal bands. Far-side metal cantilever service pod with diagonal supports, different repair sheet panels, partial curtain to warm upper window, grounded entrance plants and threshold improve read. This is a legitimate architectural, not just decoration, correction: side elevation now has large cast uninterrupted wall fields with smaller actual punched windows, rather than stripes. Structural and theme scores improve.

Retained eye crop shows real clamped conduits, cable paths, balcony braces and shutter slats. Front remains mainly repeated apartment-like dark openings; service core central slit and open ground bays look black/empty with little depth. Overgrowth has one repetitive vertical vine and sparse small leaves; environment story is barely present. Ground reflects warm light but is broad, uniformly matte/noisy, without connected drainage or distinctive street story. Some far-left cable ends read unresolved out-of-frame electrical endpoints. Preserve empty interiors but supply readable wall depth and material lighting, not furniture. Blade signs are similarly sized and faded; a different anchored shop fascia or physical repair plate could separate zones.

**Next:** Prioritize A+B mini-alley actual composition. Set opposing facade setback so ceiling/canopies do not block movement, connect cables to actual equipment or wall brackets, real continuous pavement/gutter, near/mid/far depth, and enough exposed wall contrast to see material work. Retain exact separate originals, don't claim that an isolated rendering satisfies reference match. Strict acceptance requires each criterion ≥8 and 3 real 1920px iterations with appropriate runtime validation; none of these is a final production pass.
