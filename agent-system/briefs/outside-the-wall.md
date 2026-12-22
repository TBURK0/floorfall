# Brief: Outside the Wall / Floorfall (worked example of GAME-FORMAT.md)

Target: threejs          Loop template: extraction + PvPvE (closest: "Thick as Thieves" betrayal + wave/shop economy)
One line: Two scavenger teams race through a ruined cyber-archaic city, carrying a Core to a win machine; death costs scarce crystal.
Core loop: scavenge crates -> craft / fabricate bodies -> move the Core -> contest the win site -> back to scavenging
Player verbs: sprint/slide, loot (E), craft (C wheel), shoot, carry
Choice at loop boundary: spend crystal on a replacement body vs. gear / machine parts (from docs/game-vision-and-systems.md)
Win / lose: Ascension, Capital Beacon, or total attrition
Onboarding 10s: spawn at team base with class chosen, HUD shows health/crystal, nearest loot crate in view
Monetization hook: none (prototype; flag if this ever goes to Roblox)
Growth hook: movement escape with the Core while the other team's tracker pings

## Graphics Setup (current, read from code)

```
look: rugged-realism night city
render:   profile hifi   msaa on   (ps1 / ps2 retro available via createRetroRenderer)
palette:  base [cold teal-grey, dark concrete, brick]  accent [sodium orange]  emissive [fluorescent strips, LED panels]
light:    sun [from environment-cycle KEYS]  hemi [from KEYS]  hdri [cc0-hdri/urban_street_01_1k.hdr | cobblestone_street_night_1k.hdr]  shadows [lamps via light-pool: 6 lights, 2 shadowed, 512 map]
fog:      per weather in environment-cycle.js (smog = near x.25, far x.38, warm tint)
time:     hour 9.5 default (?time=)  weather clear (?weather=)
post:     bloom .55 (threshold 1.1)  grade cold-filmic  vignette on  grain fine  dither off (ps1 only)
materials: cc0-textures dark_brick_wall, dirty_concrete, concrete_floor_worn_001, rusty_corrugated_iron, worn_asphalt
budgets:  UNMEASURED (renderer exposes sceneStats calls/triangles; read them before setting numbers)
```

## Asset list (existing, so cards are retro-fitted only when touched)

| id | source | license row |
|---|---|---|
| m4a1 carbine | OpenGameArt, nisu | weapons/credits.json (CC0) |
| fps_arms | rigged arms viewmodel | weapons/credits.json |
| 18 building templates | `tools/build_*.py` -> `templates/*.glb` + `.json` | own |
| kenney furniture / modular | Kenney | kenney-modular/LICENSE.txt |

Next cards to write when we touch them: enemy NPC, Core object, crafting stations (stand-in boxes exist or not: not checked).

## Scope cut (v1)
No public hosting, no competitive netcode, no monetization.

## ASSUMED
- Treating the repo's existing look as the target look (no new art direction requested yet).
- Perf budgets deliberately left blank rather than guessed.
