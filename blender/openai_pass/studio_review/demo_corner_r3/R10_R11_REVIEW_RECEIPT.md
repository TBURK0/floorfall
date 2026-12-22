# Floorfall Photo Corner — R9, R10, R11 comparison

**Latest verified native candidate:** Floorfall_Photo_Corner_R10.rbxlx
SHA-256 B2BBB8E6AFA554CC2BBDF75515570643FE731EBB375B69DF031763021035927B

**R9 geometry comparator:** Floorfall_Photo_Corner_R9.rbxlx
SHA-256 72E2417D5C93020B877E19BDE615F2DB75CC0F0DC22EA47D42229789A521B13E

**New draft, not native verified:** Floorfall_Photo_Corner_R11.rbxlx
SHA-256 D730B32D03D89EBC2BED115DBD4988B769D13BF4EEC36F3E508C6BF9BAD02EA8

## Observed at same native Play camera
At exact Z alignment, R8's frontal cards stop the road. R9 has actual continuous transverse pavement and separate curb segments with crossing/junction marks and physically receding street banks, lighter tonal clouds, and an unobstructed central route. R10 retains that geometry, with physical grade beyond the meeting of the roads plus serialized Realistic lighting and priority. The left and right banks have directional value separation, the actual fixture produces a restrained pale-yellow pool at the registry threshold, and the new old-glass transom and sidelight create visible local highlights rather than mere blue plates. The 14 original hero meshes, locked cameras, roof/fire escape and clear street loop remain. X (entry), Z (matched alignment) and route motion were actually observed in exact R10; do not carry prior reverse and roof observations to R10 as new tests. No saved screenshot files are claimed.

## Build/validation
- R9: 9/9 floor, 9/9 head, 9/9 doorway rays, 0.58-stud minimum reveal, all eight out-and-back legs. 399 local frames at 1350×590: median 16.64 ms, p95 17.97 ms.
- R10: 9/9 floor, 9/9 head, 9/9 doorway rays, 0.58-stud minimum reveal, all eight out-and-back legs. Seven actual floor and head-space rays across the separate cross street pass 7/7 and 7/7. Engine reports Realistic lighting, priority=true. 399 local frames at 1350×590: median 16.70 ms, p95 18.61 ms. These are one debug-machine sample per variant, not a performance claim. Cross-street rays prove sampled geometry, not an avatar walk through the remote junction.
- Exact source log: 0.751.0.7511598_20261221T034703Z_Studio_A92B7_last.log. R10 level checks at 04:18:52Z, avatar and timing at 04:19:11Z Dec 21, 2026. Both use untouched locked camera code, one review window, no publishing.
- R11 tries a closer actual junction, nonluminous pole supported at a footing, smoother grade and less blue graphic ground patches. User activity paused desktop control before running it. Its XML exists, but no Play assertions or visual qualification yet.

## Rejection/missing list
- R10 still has overly bright mortar at street distance and broad sterile asphalt. Larger damaged pavement transitions, mature crack-driven growth rather than repetitive little puddle lobes, and more visibly distinct contextual facade families are needed before a studio quality claim.
- Distant grade looks ramp-like under fixed X despite eliminating the cyan strip; R11 tests a longer smooth grade rather than leaving it as-is.
- Stronger local lighting shows depth in native R10, but road shadow is too hard for the intended overcast. R11 dials down direct light, adds softer shadow and mutes puddles; not yet observed.
- Exact R10 reverse/roof/contact exports are missing. Registry remains closed; no interior or rooftop climbing claimed. Native file portability and mobile performance unverified.

## Reproduce
F5 Play; Z locked alignment; X near eye; C reverse; E threshold; H roof inspection; T native sidewalk out/back; F first person. Shift+F5 to stop. Keep save changes discarded on prior versioned review files; original game file/production queue not touched by demo author. Lighting enum documentation: https://create.roblox.com/docs/reference/engine/enums/LightingStyle

