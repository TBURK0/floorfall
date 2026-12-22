# OUTSIDE THE WALL — HUMAN CENTERS & ENCOUNTER DIRECTOR
**Working design specification v0.1 · 2026-10-13**  
**Status:** Proposed design, not yet implemented in the playable map or NPC simulation.

## 1. Design thesis
Human Centers are contested points of interest that may be neutral, friendly, infested, guarded, gang-controlled, abandoned, or in transition. Their locations, factions, danger, and rewards vary by seed. They should reward mechanical skill, preparation, teamwork, stealth, and creative use of movement/crafting. A dangerous site must have desirable, recognizable, and sufficiently differentiated loot; otherwise it becomes a location players learn to avoid.

**Core rule: high danger = higher expected value and distinctive utility, not merely more scrap.** Keep multiple viable strategies and readable tells. No mandatory PvE grind to win.

## 2. Encounter types
| State | NPCs | Challenges | Distinctive rewards |
|---|---|---|---|
| Survivor Haven | Traders, mechanics, wary civilians | Negotiation, favors, trust, occasional protection | Blueprint clues, uncommon modules, body-fabrication services |
| Infested Center | Infected humans, roaming packs, specialized variants | Noise management, route planning, mobility, extraction under pursuit | Bio-gel, synthetic tendons, experimental body tech, rare actuators |
| Guarded Compound | Disciplined sentries, guards, automated defenses | Patrol observation, alarms, shield breaking, infiltration | Precision electronics, military-grade batteries, fabricator modules |
| Gang Territory | Organized raiders, scavengers, patrol leaders | Flanking, dynamic aggression, traps, opportunistic bargaining | Custom weapons, stolen cargo, heavy mechanical parts |
| Abandoned / Unclaimed | Environmental hazards, intermittent wanderers | Traversal puzzles, collapsing floors, power restoration | Low-to-medium salvage, occasional hidden caches |
| Contested / Mixed (future) | Two factions or NPCs and players | Emergent conflict, timing, exploitation | Multiple loot categories and risk-based bonuses |

Friendly or neutral centers may become hostile based on player actions; do not assume all humans are enemies. NPCs should have readable motives and behavior.

### Abandoned Survival Haven variant

Distinguish an **Abandoned Survival Haven** (unoccupied or derelict infrastructure) from an inhabited **Survivor Haven**. Abandoned havens have a proposed **40% chance** to contain a respawn pod. Presence is not functionality: pods can be damaged, unpowered, functional, or compromised. Teams may discover, repair, capture, and mark a pod on their shared tactical map. Different site themes bias randomized crate and NPC drops toward relevant recipes; a Capitol facility may provide Capitol keycards and Beacon-related components, but no specific drop is guaranteed.

See [Exploration, Intelligence & Adaptive Loot](exploration-intelligence-and-loot.md) for fog-of-knowledge, map annotations, loot randomness, and adaptive win-route planning.

## 3. Human Center placement and seeded variation
Human Centers are **an encounter overlay on top of building POIs**, not a replacement for existing ring/building generation. They may attach to existing clinic, warehouse hub, hospital, safehouse, transit hub, or other eligible anchor; later reserve 2–6 cells for larger compounds.

**Generator sequence:**
1. Generate concentric districts, roads, guaranteed critical POIs, and filler buildings.
2. Select eligible Human Center anchors and validate accessible entrances and retreat routes.
3. Allocate a seed-driven mix of center states using per-ring weights and global encounter budgets.
4. Assign faction, threat tier, population, patrol routes, alertness, environmental hazards, and reward tier.
5. Place themed loot and guarantee distinct reward categories for risky centers.
6. Validate no early spawn soft-lock, no mandatory victory-route blockage, and at least one feasible respawn supply path.
7. Run optional dynamic events during the match: gang raid, infected migration, outpost lockdown, survivor evacuation, etc.

**Provisional map composition targets, NOT confirmed user percentages:** 6–10 centers on a full 51×51 grid, depending on seed and density. Suggested target mix: 20% Haven, 30% Infested, 25% Guarded, 15% Gang, 10% Abandoned. Allow random variation while enforcing minimums such as at least one rewarding high-risk center and one potential recovery/service site. Some seeds should contain multiple infected centers; others more gangs or guards. Do not enforce identical counts on every map.

**Region biases:**
- Outer Neighborhoods: more havens, small gang camps, infested clinics; lower average threat near spawns.
- Industrial: gang yards, guarded power depots, high-value infested factories.
- Vertical City: guarded labs, tower infestations, difficult multi-floor compounds.
- Capitol: fortified or dynamically contested high-tier sites, without blocking all Beacon access.

**Separation:** Centers should be far enough apart to create travel decisions but close enough for interactions (faction spillover, noise propagation, contested routes). Avoid placing high-threat groups immediately beside both team spawn locations. Reserve high-value loot with multiple possible access paths.

## 4. Threat and reward system
Every center has:
- `faction` and `disposition`: neutral, friendly, suspicious, hostile.
- `threatTier` (1–5), based on enemy count, enemy skill, hazards, alarms, reinforcement potential, and extraction difficulty.
- `rewardTier` (1–5), correlated with risk but not strictly deterministic.
- `uniqueLootTags`: materials/modules that cannot be easily obtained at safer sites.
- `approaches`: main gate, roof, maintenance shaft, wall gap, service tunnel.
- `alarmState`: quiet, suspicious, alerted, reinforced, cleared.
- `respawnThreat`: whether enemy pressure can disrupt a fabricator or block an escape route.

**Example rewards:**
- Infested hospital → Neural Gel, Tendon Bundle, Tissue Loom Blueprint; supports advanced replacement bodies or agile equipment.
- Guarded substation → Capacitor Bank, Shield Regulator, High-Output Cell; supports Core charging and machine activation.
- Gang scrapyard → Rivet Launcher, Grapple Winch Parts, Reinforced Chassis; supports combat and heavy-object transport.
- Survivor haven → barter, machine repair, information about nearby rare parts, emergency body-fabrication access.

**Reward rules:**
- Guarantee at least one distinctive reward at each high-threat center; don't rely on a 2% jackpot drop to justify a deadly raid.
- Allow partial success: perimeter salvage, stolen power cells, dropped enemy equipment, scouting intel.
- Risk scales with extraction, not only entry: a team must get bulky loot out physically.
- Let players preview danger via sound, lights, barricades, corpses, patrols, emissions, radio reports, and environmental clues.
- Reward mechanical skill (movement/combat) and tactical skill (stealth, decoys, diversion, planning) comparably, without forcing one playstyle.
- Never require a single dangerous center for all win conditions; multiple viable recipe routes remain essential.

## 5. NPC behavior architecture
A shared, modular state machine:
`IDLE → PATROL → INVESTIGATE → ALERT → ENGAGE → SEARCH → RETURN`
Plus faction-specific states:
- Infected: `WANDER → HEAR/SMELL → PURSUE → SWARM → LOSE TARGET`; attracted by gunshots, loud machines, charged Core noise.
- Guards: `SENTRY → SUSPICIOUS → RADIO ALERT → COVER/FLANK → REINFORCE`; defend objectives and equipment.
- Gangs: `LOOT/PATROL → WARN/EXTORT → AMBUSH/CHASE → RETREAT`; opportunistic and can contest other NPC factions.
- Survivors: `TRADE/REPAIR → WARN → FLEE/DEFEND`; not automatically hostile.

**Skill fairness:** clear telegraphs, avoid instant hitscan punishments during traversal, limited omniscience, and predictable cooldowns. Players can break line of sight, disable power, manipulate noise, bait enemies, and exploit vertical routes.

## 6. Dynamic ecology and escalation
- Noise events propagate by radius and terrain; guns, explosions, metal cargo, Core overcharge, alarms and machinery attract appropriate enemies.
- Some NPCs roam between centers; seeded initial territories can evolve.
- Factions may fight each other, but NPC-vs-NPC combat should be budgeted to protect performance.
- Centers can change state (cleared, reinforced, occupied, overrun, abandoned) based on player actions.
- Cleared centers may provide temporary safe assembly sites, but not permanently invulnerable bases.
- Dynamic escalation should create tactical pressure, not relentless harassment that makes looting impossible.

## 7. Gameplay examples
**Infested medical center:** team needs Neural Gel for replacement body upgrades. An Acrobat enters from the roof while a Crafter powers a shutter to open an escape. The Fighter draws infected into an adjacent street. A player retrieves a heavy tissue loom and must choose between carrying it slowly or dropping it to fight.

**Guarded substation:** the Core needs charge. Team scouts patrol patterns, cuts a backup generator, and steals capacitor banks. The blackout also disables automated defenses, but broadcasts an alert. Opponents may intercept the loaded carriers.

**Gang-controlled depot:** gang has a turbine frame needed for a supermachine. Players can trade, lure infected toward the compound, ambush the patrol, or attack directly. Taking the frame requires two carriers and an exposed retreat.

## 8. Integration with the established systems
- **Core:** charged state emits noise/signal; high-tier centers can offer chargers, protective frames, and coupling parts.
- **Respawn economy:** centers supply materials, fabricators, power cells, or alternate body recipes; avoid placing all respawn resources behind lethal encounters.
- **Crafting:** special center loot unlocks interesting *branches* of modular recipes, not universally required keys.
- **Inventory:** heavy loot from dangerous sites forces escort, transport, and drop-or-fight decisions.
- **Classes:** Crafter bypasses defenses and repairs systems, Fighter controls fights, Acrobat infiltrates/escapes, Basic remains versatile. No class is mandatory.
- **Map:** attach to `public/map-schema.json` and generated POIs without modifying Playtest 14 camera or Playtest 15 movement.
- **Competitive balance:** NPCs should not target one team unfairly; equal opportunity for value, not mirrored identical map layouts.

## 9. Recommended implementation order
1. **Encounter schema + preview:** place seeded center markers with faction, threat, reward, and building anchor. Keep pure deterministic generation separate from game.
2. **One working center:** an infested warehouse with noise-driven infected, one rare loot cache, and multiple approaches.
3. **Loot extraction:** carry an oversized reward while escaping, with chase and ability interactions.
4. **Guarded variant:** same geometry with patrol/alert NPCs and a different reward pool.
5. **Gang variant:** flanking, territory defense, and interactions with infected.
6. **Survivor variant:** trading, fabricator access, and changing disposition.
7. **Dynamic encounters:** faction migrations, reinforcement events, territorial changes.

## 10. Acceptance tests and analytics
- Across 100+ seeds: no high-tier hostile center within early-spawn safety radius; every center has a reachable entrance; no center seals off the only Beacon route; at least one high-risk/high-reward option and one service/recovery option.
- For each center: test stealth, traversal, and combat approaches; at least two should be viable.
- Rewards: track visits, clear rates, death rates, time spent, valuable loot extracted, material return per minute, and the number of teams that intentionally engage rather than avoid a center.
- Fairness: test predictable telegraphs, no infinite reinforcement loops, and no unavoidable player spawn kills.
- Performance: cap active NPCs and use simulation/LOD at distant centers.

## 11. Open questions
1. Are survivor havens always neutral, or can they have hostile allegiance?
2. Can players negotiate with gangs, or are they combat-only initially?
3. Are infected humans contagious, and does infection interact with manufactured bodies?
4. Should NPCs attempt to steal or transport the team Core?
5. Should high-value centers become permanently depleted or occasionally restock?
6. How much enemy-vs-enemy faction fighting should happen without players present?
7. Should Human Centers always occupy one of the guaranteed 18 POIs or also appear in random filler buildings?
8. What difficulty bands feel right for 2v2 versus 4v4?

**North star:** Players should say, "That place is terrifying, but if we can pull this off, we can build something nobody else has."
