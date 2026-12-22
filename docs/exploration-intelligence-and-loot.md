# OUTSIDE THE WALL — Exploration, Intelligence & Adaptive Loot
**Design specification v0.1 — 2026-10-13**  
**Status:** Game design proposal, not yet implemented. Numerical values are starting points for playtesting.

## North star
Every match is an unfamiliar place. Players explore to discover what exists, **make their own map**, share intelligence, establish footholds, and adapt their crafting/victory plan to what they actually find. The map is not merely random scenery: it is a partially unknown strategic puzzle.

**Loop:** Explore → Identify → Mark → Communicate → Secure → Exploit → Reassess → Assemble → Contest/Win.

## 1. Three independent layers of uncertainty
1. **Geography:** Building footprints, roads, shortcuts, vertical routes, compound entrances, hidden rooms, and service tunnels vary by seed.
2. **Occupation/infrastructure:** The same site can be abandoned, infested, gang-controlled, guarded by Capitol personnel, or a neutral survivor center. A haven may or may not have a usable respawn pod.
3. **Resources:** Site themes bias loot; individual containers and NPC drops are randomized. No deterministic “kill guard X to receive keycard Y.”

Generate each layer from a match seed with independent PRNG streams (geography, centers, containers, NPC drops, dynamic events). This prevents adjusting a loot table from reshuffling the whole map.

## 2. Discovery and player-built team map
**Crucial design rule: players do not begin with a fully revealed map.** They can know their immediate deployment zone and broad environmental silhouettes, but must learn the actual layout.

### Fog of knowledge (separate from fog of war)
- **Unknown:** Unvisited tile, no known infrastructure or loot.
- **Seen:** Geometry/silhouette revealed by line of sight or elevation; function unknown.
- **Surveyed:** Building/entrances/faction signs identified via close inspection, scanner, or scouting.
- **Entered:** Interior routes, machinery, and containers mapped.
- **Secured:** Team has interacted with/captured an objective; can see its current functionality.
- **Stale:** Last reported faction/loot/ownership may have changed since observation.

A player can share a discovery to the team using pings, labels, sketches, or a map-board interface. **Personal discoveries should not automatically become perfect omniscient team intel.** Propose quick auto-sharing of explored *terrain* while detailed observations require a ping/report or radio connection; make this accessibility-friendly and test friction.

### Map tools
- Open a tactical map and place/edit markers: **respawn pod, fabricator, Core charger, keycard access, hostile group, rare loot, heavy object, blocked route, shortcut, enemy team, rally point, planned objective**.
- Team markers include author, timestamp, confidence (confirmed/suspected), and optional text/icon.
- Draw simple routes, mark a building as “clear” or “needs 2 carriers,” and pin missing recipe components.
- Share a lightweight **plan**: current objective, route, required components, role assignments, fallback.
- Markers can become stale; time-limited enemy sightings expire.
- If carrying a physical map tablet/communications rig becomes part of gameplay, it should **enhance** the map, not remove basic teammate communication.

### Technical schema sketch
```js
MapIntel = {
  teamId, matchId,
  revealedTiles: Set<TileId>,
  sightings: [{tileId, structureType, faction, observedAt, confidence}],
  markers: [{id, tileId, kind, note, authorId, createdAt, expiresAt}],
  routes: [{id, waypoints: TileId[], assignedTo: PlayerId[]}],
  plans: [{id, victoryRoute, neededItems, status, roles}]
}
```

## 3. Abandoned Survival Havens
**Abandoned Survival Haven** is a location subtype, distinct from an inhabited Survivor Haven. These can appear in ordinary buildings as well as designated human-center anchors.

**Proposed per-haven probability of containing a respawn pod: 40%.** This is an independent random roll *before* applying overall fairness checks.

A pod may be:
- **Intact but unpowered:** needs power cell/generator connection.
- **Damaged:** needs repair parts, time, and possibly a tool.
- **Functional:** still needs body fabrication ingredients and activation time.
- **Compromised:** jammed, alarmed, or contaminated; clearing hazards unlocks it.

Do not confuse **pod presence** with **ready-to-respawn status**. For prototype tuning, roll presence at 40%, then separately roll condition. Make condition visible after inspection.

**Example:** Five abandoned havens yield 2 expected pods; probability of at least one is `1-(1-0.4)^5 = 92.224%`. This is not a guarantee. A map validator should ensure each team has at least one viable *route* to respawn capacity, whether through a pod, a guaranteed starting fabricator, or a craftable alternative.

### Securing a pod
1. Discover haven and inspect power, damage, enemies, and entrances.
2. Clear hazards or hostile occupants; interact with pod controller.
3. Supply repair components/power; register pod to team (not instant free respawn).
4. Bring body recipe materials to pod or accessible team cache.
5. Fabricate a replacement body. Enemies can raid/disrupt, with fair warning and counterplay.

A secured pod becomes a valuable **forward operating base**. Multiple pods create meaningful territorial strategy, but avoid endless respawn loops through finite materials and limited fabrication throughput.

## 4. Site identity biases the strategy, not the outcome
A location has a **theme profile** that influences its loot and machinery. For example, a Capitol-controlled building has increased odds of Capitol keycards, couplers, security circuits, and Beacon-oriented schematics; it should not guarantee all of them.

| Site | Increased odds | Opens up |
|---|---|---|
| Capitol barracks / respawn facility | Capitol keycards, access tokens, security circuits, body-print hardware | Capitol infiltration and Beacon assembly |
| Guarded Capitol substation | High-output cells, regulators, grid couplers | Beacon charging and heavy machine power |
| Infested medical haven | Neural gel, bio-actuators, tissue loom fragments | Body upgrades, specialized respawn recipes |
| Gang scrapyard | Reinforced chassis, stolen tools, custom weapon modules | Combat/transport and machine frames |
| Industrial warehouse | Turbines, bearings, frame struts, cables | Mobile supermachine assembly |
| Vertical-city research lab | Optics, chips, resonance modules | Scanners, precision tools, Core upgrades |
| Abandoned survival haven | Survival supplies, body parts, 40% pod-presence chance | Recovery, field base, flexible crafting |

**Example Capitol route:** Team discovers Capitol-run respawn building → defeats/evades defenders → secures fabrication equipment → rolls randomized guard drops and crate contents → obtains some combination of keycards, circuits, and Beacon-related parts → chooses to pursue Capitol Generator/Beacon because the *expected remaining cost* is now favorable. Another match may yield mostly generic materials and a rare non-Capitol module, nudging them elsewhere.

## 5. Container and NPC loot RNG
Use **thematic weighted loot tables** with:
- Common salvage (high probability, consistent utility).
- Faction/site signature parts (higher odds in matching centers).
- Rare flexible components (low odds, can unlock unexpected recipes).
- Keycards/access items (contextual, non-guaranteed unless needed to prevent an unwinnable map).
- Equipment or salvage from defeated NPCs (loadout-based + randomized pocket drops).

**Provisional example Capitol Guard drop weights (illustrative, not a promise):**
- 45% ordinary salvage/wire/cell.
- 25% Capitol circuit or regulator fragment.
- 15% weapon or armor component.
- 10% Capitol access credential/keycard.
- 5% rare relic/blueprint fragment.

Treat this as a **category roll**, not five independent drops; optional additional rolls can be added later. Crates have their own separate pools and tier chances.

### Controlled randomness
- Loot is sampled **per container/NPC**, not deterministic by building.
- Different match seeds produce different loot outcomes.
- One bad drop does not block the only possible victory path: allow alternate sources, substitutions, salvage/recycling, bypasses, or alternative victory conditions.
- The map validator guarantees broad resource viability and some route to necessary fabrication; it does **not** guarantee a specific Capitol keycard or exact build.
- Avoid pre-generating hidden loot into public client-side map JSON in competitive multiplayer; authoritative server reveals contents only when opened/killed.
- Protect against reroll farming: loot generated once per entity, tracked by stable ID; no reconnect rerolls.

## 6. Player adaptation as a primary progression system
Progression happens through **knowledge and opportunity**, not fixed quests.

At any moment, the team evaluates:
- What useful sites have we actually found?
- What rare parts do we have versus what the recipes still require?
- Which routes are safer, faster, or more contested?
- Which respawn pods/fabricators do we control?
- Is it better to spend our resources on survival, tools, or a victory machine?
- What has the enemy likely discovered, built, or occupied?

### Lightweight strategic guidance (UI, not autopilot)
Show a recipe/plan comparison:
- **Capitol Beacon:** 4/7 required components, 1 access route known, high enemy threat.
- **Mobile Supermachine:** 3/6 required components, two-person cargo needed, safe workshop found.
- **Combat elimination:** enemy likely low on body reserves, but unknown pod control.

These counts are examples. Avoid giving away unknown loot, enemy inventory, or hidden locations. Players make the decision.

## 7. Dynamic ownership and evolving maps
A Human Center is not a permanent static loot chest. Its state can change:
`UNSEEN → DISCOVERED → CONTESTED → CLEARED → SECURED → RAIDED/LOST`.

- A captured Capitol facility may provide ongoing *limited* services (fabrication, charging, access control), not infinite loot.
- NPCs may reinforce or abandon sites.
- Opposing players can sabotage or retake a secured site.
- Team map records may become stale; scouting remains useful after first discovery.
- Some events can modify building access or reveal a new loot source.

## 8. Difficulty, skill, and reward
- Hard locations should reward **technical movement**, environmental manipulation, combat, teamwork, planning, and efficient carrying.
- Multiple approaches: roof entry, stealth, electrical bypass, faction distraction, direct assault, negotiation where supported.
- Make threats legible through patrols, sounds, barricades, and visible defenses.
- Reward partial victories: steal a keycard, secure a pod, escape with one rare component, or map a route even without clearing the site.
- Strong rewards are **meaningful options**, not automatic wins.
- Loot luck should influence strategic choices, not dominate skill: good play can exploit mediocre rolls, and rare drops still require extraction/assembly.

## 9. Generation and validation contract
**Proposed implementation additions to `public/map-generator.js`:**
1. Seed geography independently of faction, infrastructure, and loot streams.
2. Generate Human Centers on eligible POIs/buildings with faction/theme weighting.
3. For every `abandoned_survival_haven`, roll `respawnPodPresent = rng() < 0.40`.
4. Roll pod condition separately.
5. Generate service/control metadata, site threat, thematic loot table IDs, and candidate entrance positions.
6. Validate spawn safety, reachable respawn capacity, route diversity, at least one viable victory path, and no mandatory single random keycard.
7. Return a **public exploration view** with unknowns hidden and a **server-only authoritative map** with full faction/loot state.

**Important:** Existing `map-generator.js` is currently a pure layout generator with known building categories and essential anchors. This document specifies future systems; it does not claim the map currently supports Human Centers, pods, fog-of-knowledge, or loot rolls.

## 10. Build sequence
1. **Exploration prototype:** fog-of-knowledge on the current 2D map preview; manually mark and share locations in a simulated team map.
2. **Human Center overlay:** seeded faction/site states, abandoned haven subtype, 40% pod presence.
3. **Loot table simulator:** open crates and defeat NPC test entities; inspect thematic drop rates across 100+ seeds.
4. **Capture and infrastructure:** clear and activate a haven pod or Capitol facility.
5. **Adaptive recipes:** let real collected loot populate a victory-route planning panel.
6. **Multiplayer sync:** server-authoritative hidden map, team-shared observations/markers, contested site control.
7. **3D integration:** actual discovery through camera/line-of-sight, entrances, loot containers, and NPC behavior.

## 11. Acceptance tests
- Same seed + schema yields same layout and initial encounter/infrastructure rolls.
- Across thousands of independent abandoned havens, pod presence approaches 40%.
- Distinct seeds produce different faction arrangements, infrastructure, and loot outcomes.
- Players cannot see unvisited building functionality or unopened loot.
- Team map can record, edit, and share findings; stale intel is indicated.
- Capitol-themed locations yield Capitol-oriented loot more often than unrelated locations, without guaranteeing any single keycard.
- All generated maps have viable respawn opportunities and at least one achievable victory route.
- No strategy is guaranteed best by the map seed alone; opponents and player execution matter.

## 12. Open design questions
- Does a team receive an automatically shared explored-terrain map, or must players actively transmit all discoveries?
- Are abandoned haven pod states inspectable from outside, or only after entering?
- Can NPC factions reoccupy a secured facility, and can opponents capture its respawn pod?
- How many alternative access routes should a Capitol keycard open, versus bypass tools?
- Should special rare loot be visible in the environment before opening, or always hidden until rolled?
- Can players build their own respawn pods, or only restore/capture existing ones?

**Design principle:** *A run is defined by what the team discovers and decides to build, not by a preselected build order.*
