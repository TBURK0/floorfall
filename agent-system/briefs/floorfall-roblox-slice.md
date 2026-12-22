# Brief: Floorfall Roblox slice, "One life is expensive"

Source of truth: docs/game-vision-and-systems.md (Milestone 1, plus Beacon-lite from Milestone 3), docs/floorfall-playable-match.md, public/floorfall-data.json. Supersedes the generic wave+shop placeholder (deleted).

Target: roblox          Loop template: extraction / PvPvE-lite (two teams, no NPCs yet)
One line: Two teams scavenge finite crates; dead players only return if a teammate pays materials at the fabricator; carry your Core to the Beacon or wipe the other team.
Core loop: scavenge crates -> deposit at team cache -> fight / rebuild fallen teammates -> carry Core to Beacon -> hold it
Player verbs: sprint, search crate (hold), deposit, rebuild (hold E 2.5 s), carry/drop Core (G), shoot, reload (R)
Choice at loop boundary: spend the cache on a body now, or keep it (design question: bodies vs. gear/objective). Gear is NOT in this slice, so the choice is bodies vs. nothing yet. Flagged below.
Win / lose: Attrition (all enemies down, no rebuild in progress) or Beacon (own Core in zone 45 s, contested decay)
Onboarding 10s: spawn at team pad, HUD shows cache, "CAN BUILD n BODIES", own Core compass
Monetization hook: none (deferred, G3+)
Growth hook: Core theft chase / rebuild under fire at the fabricator

## Faithful to the design (numbers from floorfall-data.json)
Body cost 8 scrap + 2 parts + 1 electronics + 8 dust; rebuild hold 2.5 s; build 5 s, pauses with an enemy within 6; satchel 48 kg with item weights; server-owned everything; Core always trackable by owner, enemy sees it only when within 40 studs or in the Beacon zone; Core slows carrier to 90%, drops on death; finite crates with no refill; death spills the satchel into a salvageable wreck.

## Deliberate cuts (not in this slice)
Crystal tiers/effects, recipes/crafting, large and two-person components, Ascension machine, full Beacon build, classes, NPCs and Human Centers, finite ammo, modular weapons, district map, DataStore, art. The fun question this slice answers: is body-reserve scarcity tense on its own?

## ASSUMED
- One guaranteed rebuild at start (design question 2 is open).
- Team elimination = no living member and no build in progress (design question 3 is open).
- Beacon-lite replaces the component build so the Core objective is testable now.
- 1 stud = 1 meter for gameplay distances; 16 crates, rolls and loot weights are untuned.
- Late joiners get a free body.
- Enemy Core marker data is replicated to all clients (info leak, same as the repo's prototype).
- Infinite ammo with reload.

## Status
Written and `rojo build` passes. NOT run in Studio. Needs a 2-player local test (Test tab > Clients and Servers > 2 Players); a solo player cannot trigger attrition because the other team is empty.

## Graphics Setup
See roblox/src/shared/LookConfig.luau: neon-noir night arena (teal strips, sodium lamps, haze, bloom), Future lighting. Placeholder arena, not the Floorfall district; gray-box parts for base, cache, fabricator, Core.
