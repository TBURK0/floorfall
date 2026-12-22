# Lantern-Step Hotel R5 — independent art review

**Hero quality: RETURN.** Bounded modular-baseline eligibility only; final acceptance and any canonical copy remain the root reviewer’s decision. The full seven 1920×1080 native-render views exist. The original Cycles street shot is unchanged. The four recovered views use identical review scene construction and camera paths rendered with EEVEE at 12 samples (fixed 2 CPU threads); two additional proof views use EEVEE 48 samples and a real recorded walking-path camera/aerial camera, respectively. No artifact geometry or FBXs were edited by this render recovery. Review-only surroundings are not part of the shipped model and do not prove a finished urban district.

Against THEME and the actual reference board (especially refs 10, 13 for alley scale and window/entry architecture; 9/12 for density and ruin):
- Street eye: physical window returns, board patches, painted blade signs, real conduits/cables and balcony support brackets are visible. Still too square/repetitive: facade has large flat panel spans, regular apertures, simple box AC units, very sparse vegetation; limited concrete/weather variety and no convincing built-up ruin layers.
- Wide: stepped side masses and balcony stack read structurally. The main skyline remains a plain slab, with generic disconnected staging-neighbor silhouettes, no genuine skyline haze/atmospheric perspective. Pavement reads as smeared mottled ground, not physically distinct wet cracked asphalt with puddles/reflections. Sparse street clutter fails reference 10 density.
- Threshold/reception: mounted warm practical, luggage, check-in counter, bench and approach route visible/grounded; near-black adjacent walls, blocky furniture and unpopulated voids. No fabricated light sources were inserted solely to disguise geometry; practical-light layout still requires a future design pass for readable wayfinding.
- Original stair eye had a foreground column obscuring stairs. Additional view `preview_stair_route_unoccluded.png` at the manifest `southside_0` waypoint `(7.12,-4.28,1.67)` gives physical treads, continuous handrails, full flight direction, stairwell and upper guard. Upper landing remains excessively dark. The exact independent bidirectional route/clearance QA is evidence for walkability, not a claim of visual quality.
- `preview_roof_plant_aerial.png` demonstrates two actual mechanical roof plant enclosures on physical footings and louvers, but wide empty roof is unacceptable as a hero. Actual vegetation is limited to sparse planter drain roots near setbacks rather than roof jungle. No antennas/dense ducts/tanks/roof debris or broken parapet staging; roof/service balconies expressly scenic, not playable.

Technical receipt (existing exact import QA, unchanged): 118 meshes, 154,332 triangles, max 4,860 per mesh, zero geometric/UV degenerates, 9 bound 2K texture maps; 5 occupied above-grade floors, 13 doors, 12 cache supports, 88 tread supports, 6 aligned sparse lamps; all bidirectional path checks pass including guest minimum 2.34 m headroom and arrival 2.74 m. Exact QA.txt SHA256 31E4AA689E3C8DE159EA2ED46DBD9432F9407B2CB1B4C37349B6ABA4B5AFF471. No Studio or runtime test claim.

Priority future work: 1. richer asymmetrical fractured silhouette and actual functional rooftop plant/overgrowth; 2. tightly framed canyon with layered context, true wet asphalt/puddle materials and fore/mid/background hierarchy; 3. route-consistent local practical fixture placement and visible wayfinding at upper stair; 4. believable material transitions, water runoff, chipped edges, stronger ground clutter and varied balconies/windows.

## Pinned native and binary hashes (SHA256)
- Native 9F5150FCB0FBEAC805C4A5ECC793AD77F56DAF936693C6BCA7665B31B54AE95A
- Shell 89A68C09025C41F5A8A745F2C361A6BB5755B2FB27C61001CAF251921948CEFA
- Interior F5906ABA3DC458F410319CFFC5B3128951B98F010BE535604744BA4BCBD46147

## Actual PNG receipt (each 1920x1080, SHA256)
- preview_detail_lobby_threshold.png E93E0B670623D8B26A20146738AEFBCA33AFC479CBA108558DA7136D650EE0A6
- preview_lobby_decision.png 2EB5A25B550A02F1E233B783CAD77EA6F46EE8B78A3C49964E675625AE985BAF
- preview_roof_plant_aerial.png FC63B06036ECBD78871FE8786F0C93DDB296323A8C8BDB742EA33CAB5E7FDDB2
- preview_stair_normal_eye.png E06CFF1CF3000A26C306D12A310E7A87BE2DCA4491907FC30733A91D62517373
- preview_stair_route_unoccluded.png BFF9A92EC4E51D7CE1A95873B533BF3772B8430A4C7AD0D17724A0CD46C05FF4
- preview_street_eye.png 0737C2FF13171930B7A19157B8A571FD8768DE9EB022FD7E10257D491BB8361F
- preview_wide_curbs_and_silhouette.png 66D2A41D2EE2CAEA09EA9E29FFBC6B6A0DA845BE864C58E602121F3085EE0989
