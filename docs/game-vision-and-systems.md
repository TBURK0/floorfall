# OUTSIDE THE WALL
## Game Vision & Systems Design Document — v0.1
**Status:** Working design direction; numerical values and unresolved rules are proposals, not finalized decisions. The playable first-person resource match and its remaining gaps are described in [floorfall-playable-match.md](floorfall-playable-match.md).
**Project:** Competitive multiplayer, movement-driven scavenging and machine assembly.  
**Design promise:** *Run fast. Carry what matters. Build your way out. Every death costs something.*

---

## 1. High concept

Two opposing scavenger teams race through a ruined, industrial/cyber-archaic city. Each team owns one unique **Core** that must be physically carried, protected, charged, and ultimately integrated into a victory machine. Loot is both tactical power and the raw material for manufacturing replacement bodies. Death is not free: a surviving teammate must spend scarce resources at an appropriate fabrication station to bring a fallen teammate back. Teams win by either (A) assembling and activating a major machine using their Core, (B) powering the Capitol Beacon with their Core, or (C) permanently eliminating the opposing team by preventing any further body assembly.

The experience should be fast, physical, improvisational, and full of high-stakes carrying/assembly decisions, not a slow survival crafting menu.

### Genre and differentiators
- Fast first-person movement and environmental traversal (updated playable direction).
- PvPvE is part of the expanded game vision: seeded Human Centers may contain infected humans, guarded compounds, gangs, or neutral survivors. Prototype NPC encounters after the core movement/loot/respawn vertical slice, rather than building every faction immediately.
- Shared material economy connects respawning, crafting, weaponry, mobility, and winning.
- Physical logistics: pockets, satchels, mounted equipment, hand-carry loads, and two-person loads.
- Distributed recipe discovery and combinatorial modular assemblies.
- A trackable Core makes every team a mobile objective and prevents purely passive hiding.
- Several win paths create tactical adaptation to the generated map's available resources.

### Intended feelings
Urgency, cleverness, salvage joy, risk, coordinated teamwork, near-disaster recovery, and spectacular movement-based escapes.

### Non-goals
- Do not require players to read long recipe trees mid-fight.
- Do not force all players into a single crafter/support role.
- Do not allow a team to be permanently eliminated from one unlucky early loot roll.
- Do not let players win merely by hiding the Core in unreachable geometry.
- Do not sacrifice the approved Playtest 14 camera feel for visual spectacle.

---

## 2. Core gameplay loop

```text
DEPLOY WITH TEAM CORE
   ↓
MOVE / SCOUT / LOCATE SALVAGE
   ↓
SCAVENGE COMPONENTS + FIND RECIPES
   ↓
SORT LOOT: RESPAWN RESERVE / TOOLS / CORE PROGRESSION
   ↓
CRAFT OR ASSEMBLE ON THE MOVE / AT A STATION
   ↓
FIGHT, STEAL, DEFEND, CHARGE OR TRANSPORT CORE
   ↓
CHOOSE VICTORY PATH
   ├─ Construct and activate a supermachine using the Core
   ├─ Activate the Capitol Beacon using the Core
   └─ Permanently eliminate the opposing team
```

**Moment-to-moment (10–30 sec):** route choice, looting, short crafting, wall traversal, bursts of combat, load swapping.  
**Tactical (1–4 min):** assemble gear, retrieve lost Core, escort bulky components, activate fabrication station, contest a charging site.  
**Strategic (match scale):** budget respawns, choose Core upgrades, pick win route, deny the enemy critical ingredients.

### Match structure (proposed)
1. **Drop:** Teams enter at different outer-neighborhood spawn sites. Core spawns with the team in a carrier harness.
2. **Scavenge:** Teams raid nearby lots and essential sites; craft basic tools and secure materials for a first replacement body.
3. **Escalate:** Specialized components become contested around industrial and vertical-city sites; Core upgrades unlock routes.
4. **Converge:** Teams move toward machine assembly sites, high-output charging sites, or the Capitol.
5. **Endgame:** Machine activation, Beacon hold, or irreversible team elimination.

**Initial match target (hypothesis):** 15–25 minutes. Test; do not hard-code yet. **Initial team size (hypothesis):** 2–4 per side, scalable later.

---

## 3. Team Core — central objective

Every team has **exactly one persistent Core**.

### Core rules (proposed)
- Always assigned to one team; cannot be duplicated, crafted from scratch, or destroyed in the first prototype.
- **Trackable by its owning team at all times**, including a compass marker and map icon. The enemy should receive a weaker/conditional clue (audible pulse, charged emissions, nearby scanner), not permanent exact wallhacks.
- Core is a **physical world object**: someone must carry it; it can be dropped, passed, transported, mounted into a machine, or inserted into the Capitol.
- The Core occupies a dedicated **Core Harness** mount, leaving hands free at baseline but using the carrier's one heavy back slot. More powerful charged states may add movement or stealth drawbacks.
- When the carrier dies, the Core drops at the death site. It cannot be hidden inside ordinary inventory or despawned.
- Enemy teams may **seize and transport** the Core; owning team still tracks it. Decide later whether enemies can power their own machines with a captured Core.
- If unattended, the Core remains recoverable; after a long unreachable/stuck state, a neutral recovery rule returns it to a contested location, never silently to the owner's pocket.
- If mounted in a machine, the machine becomes a visible strategic target.

### Core states
`UNSTABLE → STABILIZED → CHARGED → INTEGRATED → ACTIVATING`
- **Unstable:** baseline, must be carried; can supply a low-level utility function.
- **Stabilized:** assembled protective frame prevents leakage and enables safe charging.
- **Charged:** accumulated power from chargers, scavenged cells, generators, and riskier overcharge options.
- **Integrated:** physically mounted into a constructed supermachine or Beacon coupler.
- **Activating:** victory countdown/defense phase with visible counterplay.

### Core interactions
- Charge via battery stacks, generators, power substations, portable crank/kinetic charger, and other map-dependent recipes.
- Use charge for emergency respawn power, high-end gadgets, or machine activation (intentional resource conflict).
- Core may power short-range detection, doors, shields, or equipment, but must not become an unlimited utility battery.
- Core weight, heat, charge noise, and signal strength can provide tradeoffs.
- **Do not allow a solo player to permanently soft-lock the match by stealing both teams' Cores**; define recovery and contest rules.

---

## 4. Death, bodies, and respawn economy

### Fiction
Characters inhabit manufactured bodies/shells. A player's consciousness or identity is restored to a newly fabricated shell. The team survives as long as it can make and power replacement bodies.

### Proposed respawn transaction
1. Player dies; their current body collapses into a recoverable wreck. Carried loot spills or stays attached based on item category.
2. Fallen player enters a spectator/blueprint state. Teammates see **BODY REQUIRED** and a recipe cost.
3. A living teammate brings materials to an available **Body Fabricator** (or builds a field fabricator later).
4. Fabricator reserves the ingredients and takes a short, interruptible fabrication interval.
5. New body emerges at the station. The player chooses a valid deployment point if unlocked.
6. Team's material stock is reduced. Lost equipment is **not automatically restored**.

### Initial body recipe (placeholder economy)
| Input | Units | Purpose |
|---|---:|---|
| Scrap Alloy | 8 | Structural shell |
| Conductive Wire | 4 | Neural/control wiring |
| Synthetic Fiber | 3 | Actuators and bindings |
| Power Cell | 1 | Start-up energy |
| Optional Core charge | TBD | Alternative power source / emergency override |

**Important:** These are balancing placeholders, not final prices. Recipes should have substitutions so no single rare item causes unwinnable early deadlocks.

### Elimination logic
- A team is eliminated when **all of its players are dead and no pending, valid respawn can complete**.
- Also support a future **terminal elimination** rule when the final living player is killed while the team has no autonomous fabricator active.
- The precise definition of a 'pending valid respawn' needs testing; do not create an endless stall where a dead team has materials but nobody can initiate fabrication.
- A living team member with insufficient material is **not eliminated**; they can still scavenge.
- Enemies may raid material caches and disable fabricators, but fabricators should be repairable.
- The Core persists in the world after elimination and can become salvage, a neutral objective, or a match-end artifact.

### Fairness protections
- Spawn teams with **one guaranteed emergency respawn kit** or guaranteed reachable components for one body.
- Prevent infinite body fabrication from renewable common scrap; limit power/fabricator throughput.
- Use escalating respawn cost, diminishing material yields, or contested fabrication locations **only if** matches otherwise stalemate.
- Keep death meaningful without punishing a new player for several minutes: spectator should retain tactical pings, cameras, blueprint suggestions, and team communication.

---

## 5. Physical inventory and logistics

### Carry tiers
| Tier | Example | Storage | Movement impact | Interaction |
|---|---|---|---|---|
| T0: Pocket | Bolts, circuit chips, chemical vials | Quick pockets | None | Instant pickup |
| T1: Satchel | Wire spools, metal plates, tool modules | Grid/weight-limited satchel | Low-to-moderate | Fast pickup, stackable |
| T2: Mounted | Battery backpack, compressor, Core Harness | Back/hip/shoulder slots | Slot tradeoff, some weight | Equip/unequip |
| T3: Hand-carry | Engine block, reactor casing, generator head | One or both hands | Cannot use some weapons/tools; speed cost | Visible in-world |
| T4: Team-carry | Beacon coil, giant turbine, supermachine frame | Two-person synchronized carry | Shared speed, limited jumps, coordinated steering | Two players must hold interaction |

**Inventory model:** small items use satchel capacity; bulky items use physical slots. Avoid a fully realistic weight simulation at first. Use readable slot limits plus broad mass classes.

### Initial slot proposal
- 2 hand slots; a two-handed weapon/tool occupies both.
- 1 Core/large-back slot (carrying the Core means forgoing another large backpack item).
- 1 utility belt, 1 gadget, 1 protective equipment slot.
- 1 satchel with **12 small-item cells** as a prototype starting point.
- 1 temporary hand-carry object in addition to satchel contents, subject to available hands.
- Cooperative objects have **two separate grab handles**; both players remain responsible for movement.

### Carrying and movement
- Preserve fast movement when lightly loaded.
- Satchel burden affects acceleration or stamina **gradually**, not by disabling wall jumps.
- Heavy hand-carry: slower sprint, restricted slides, lower jump; dropping the object instantly restores full agility.
- Team-carry: the pair must stay within tether distance and can set the item down; synchronized vaults should be a future feature, not required for MVP.
- Emergency **throw/drop** is crucial for chase scenes; heavier objects cannot be launched implausibly far.
- Valuable parts should create recognizable silhouettes that enemies can identify at distance.

---

## 6. Scavenging, components, and crafting

### Material categories
| Category | Common examples | Core uses |
|---|---|---|
| Structural | Scrap Alloy, beams, fasteners, ceramics | Body shells, frames, armor |
| Electrical | Conductive Wire, coils, capacitors, chips | Body control, gadgets, charging |
| Power | Cells, fuel, generator rotors | Respawn start-up, devices, Core |
| Mechanical | Springs, gears, bearings, pistons | Mobility, weapons, machines |
| Synthetic/Biological | Fiber, polymer, gel | Bodies, seals, insulation |
| Rare/Ancient Tech | Resonance glass, phase couplers, control cores | High-end recipes, victory devices |

### Crafting layers
1. **Field assembly (seconds):** simple 2–3-component recipes, usable while moving slowly or crouched; e.g. scrap + spring = recoil assist.
2. **Workbench assembly (tens of seconds):** modular weapons, armor, traversal tools, charging gear.
3. **Fabricator assembly:** replacement bodies and larger precision parts; requires power and a station.
4. **Heavy machine assembly:** several large physical parts at a construction site; teammates must transport and mount components.

### Recipe system
- Every item has typed inputs, substitutions, crafting time, station/tool requirement, output, mass/volume, and gameplay effect.
- Support **recipes and discovery**: blueprints are helpful shortcuts; experimentation can discover compatible components. Avoid hiding essential survival recipes behind RNG.
- Recipes form a **directed dependency graph**, with cycle checks; the generator should ensure victory recipe ingredients can spawn in reachable regions.
- Example: `wire + cell + coil → charged capacitor`; `charged capacitor + barrel + grip → pulse launcher`.
- **Recipes are modular:** `chassis + power source + action mechanism + attachment` creates meaningful variants rather than thousands of bespoke recipe icons.
- Components can be repurposed: the same power cell might be a respawn ingredient, gun battery, charging input, or Beacon requirement.
- Provide quick assembly shortcuts and contextual recipe hints so gameplay remains fast.

### Loot generation
- Each building type has thematic loot pools, guaranteed essentials, and random variation.
- Critical recipes use **supply guarantees** at the map-generation level. No match may spawn with zero possible route to at least one win condition.
- Loot is discoverable through sound, visible piles, scanners, risky hotspots, and map hints.
- Rare machine parts are **physical objects with known carry tier**, not invisible numbers in a menu.
- After looting a building, it may become a temporary staging base, ambush point, or workshop.

---

## 7. Victory conditions and counterplay

### A. Construct a supermachine
- Teams choose from several high-tier machine blueprints based on loot, map, and tactical preferences.
- A machine requires a physical frame, specialized modules, power, an assembly location, and the team's Core.
- Once activated, it enters a **loud, visible, contestable defense phase**.
- Example machines (concepts): **Skybreaker Array** (vertical rooftop transmitter), **Burrow Engine** (ground-level drill/escape platform), **Resonance Loom** (field generator).
- Counterplay: sabotage exposed modules, steal power, interrupt the Core coupling, or kill the builders.
- The victory is **completion plus a short activation window**, not merely finding the last recipe item.

### B. Power the Capitol Beacon
- Center-map alternative to building a mobile supermachine.
- Reach Capitol, acquire a compatible coupler, insert/charge the Core, and survive a highly visible activation sequence.
- The Beacon should be accessible through several movement routes (street, rooftops, industrial service tunnels) so a single choke cannot dominate.
- The Core is committed/contested during activation; attackers can interrupt or force extraction.
- The Beacon and supermachine win routes should use overlapping resources but **different spatial demands**.

### C. Permanent elimination
- Kill opposing players and prevent further valid body fabrication.
- Loot raids, fabrication-station disruption, and Core theft can make this viable.
- Must not devolve into spawn camping; multiple fabrication locations, warning signals, or emergency deployments may be needed.

### Discovery, team mapping, and adaptive victory planning

The world begins partially unknown. Players scout locations, identify infrastructure, annotate a shared team map, and choose victory routes based on discovered resources and facilities. Abandoned Survival Havens have a proposed **40% independent chance** to contain a respawn pod; a found pod may still require repairs, power, or materials. Capitol-controlled centers bias crate and NPC loot toward Capitol access credentials and Beacon components **without guaranteeing** them. Other factions and regions similarly bias toward different assembly strategies. Loot luck shapes opportunity, while movement, scouting, crafting, and teamwork determine success.

**Detailed specification:** [Exploration, Intelligence & Adaptive Loot](exploration-intelligence-and-loot.md).

### Human Centers and dangerous salvage

Seeded Human Centers populate existing buildings and special POIs. Their conditions vary by run: friendly survivor havens, infested settlements, guarded compounds, gang territories, or abandoned sites. High-risk locations carry distinctive and meaningful loot rather than simply increasing scrap quantities. NPC encounters should reward technical movement skill, stealth, scouting, environmental manipulation, crafting, and teamwork; multiple viable approaches are required. Their threat and reward tiers are correlated, and rare parts must create interesting alternative crafting routes without forcing all teams through a single hostile location.

**Detailed specification:** [Human Centers & Encounter Director](human-centers-and-encounters.md).

### Optional future victory routes
- Core-powered evacuation vehicle.
- Construct a mobile signal tower.
- Capture an enemy Core and perform a high-risk dual-Core ritual/machine.
These are **future options**, not part of initial MVP.

---

## 8. Classes and roles

Playtest 15 already has four playable movement classes. Preserve their feel; expand utility rather than hard-locking recipes behind class selection.

| Class | Primary identity | Long-term direction |
|---|---|---|
| Basic | Generalist | Reliable field assembly and flexible equipment |
| Crafter | Builder/support | Portable workbench, faster fabrication, structural repairs, improved transport rigs |
| Fighter | Aggressive frontline | Breach tools, suppression, heavy weapons, shield/armor synergy |
| Acrobat | Traversal specialist | Wall chains, aerial routes, rapid courier deliveries, hard-to-reach loot |

**Principle:** any team composition can still respawn, scavenge, and win. Classes specialize in *how* they do it, not exclusive access to victory.

---

## 9. Map integration and regional economy

The current radial-grid generator defines 4 concentric regions, 18 guaranteed special locations, 3 Signal Cores, and a Capitol Beacon. **Those three map Signal Cores are distinct from each team's unique carryable Core.** Rename map objectives to **Signal Relays** if necessary to avoid confusion.

| Region | Typical salvage | Strategic use |
|---|---|---|
| Outer Neighborhoods | Fiber, wire, scrap, household cells, medical/body parts | Opening survival kits, low-tier fabrication, safehouses |
| Industrial | Alloy, pistons, rotors, power infrastructure, heavy frames | Large machine construction, energy and industrial tools |
| Vertical City | Precision chips, optics, electronics, vertical transport modules | Advanced weapons, scanners, rooftop charging |
| Capitol | Ancient tech, couplers, fortified stations, rare regulators | Beacon victory route, late-match contested tech |

### Placement constraints
- Guaranteed basic respawn materials reachable near each team spawn.
- At least one reachable fabricator per team's early region, and contested backups.
- Multiple potential charging locations per run; no single mandatory choke.
- Machine assembly locations have access roads **and** hand-carry/two-person carry paths.
- Random recipes and map distributions can vary; a viability validator must verify at least one feasible victory recipe chain.
- Large objects may reserve multi-cell footprints; single-cell POI anchors in the current map schema are temporary.

---

## 10. Combat and weapons

**Art direction:** improvised cyber-industrial relics: riveted iron, cables, arc-glass, steam valves, crude mechanisms, exposed gears, glowing inscriptions, and mysterious high-energy cores. Avoid clean futuristic military hardware.

### Weapon families (concepts)
- **Recoil cannon:** mobility + close-range blast; existing cannon movement becomes a foundation.
- **Piston hammer:** heavy melee knockback, can drive assembly stakes.
- **Arc spear:** modular conductive melee weapon with battery/coil upgrades.
- **Coil sling:** medium-range projectile tool with crafted capacitors.
- **Shield rig:** portable defensive device, can be set down as cover.
- **Grapple winch:** traversal plus towing lightweight components.
- **Rivet launcher:** projectile and temporary construction fastening.

### Combat principles
- Weapons should be useful as **tools** outside combat.
- Loadouts reflect scarcity and assembly choices.
- Traversal skill matters more than simple damage-per-second.
- Encounters should have readable silhouettes, projectile arcs, and sound.
- A heavy objective carrier must have meaningful defensive options from teammates.

---

## 11. Interface and team information

### HUD
- Health/body integrity, movement speed, selected class, active ability.
- Satchel capacity, hand occupancy, mounted equipment and carried-object state.
- Core compass marker, distance, carrier identity, charge/state, danger warnings.
- Team roster: alive / downed / awaiting body / fabrication in progress / permanently eliminated.
- **Body reserve estimate:** `CAN BUILD 2 BODIES` derived from actual materials in accessible team storage.
- Pinned crafting recipe with missing ingredients and nearest known source.
- Machine progress and Beacon activation status.

### Interactions
- One universal interact button with contextual verbs: pick up, install, detach, connect, hand off, carry together, fabricate, repair.
- Quick recipe wheel; recipe browser for safe moments.
- Drag/drop or snap sockets on machines, with clear compatibility feedback.
- Ping system supports items, machines, Core, enemies, fabricators and requested materials.

---

## 12. Multiplayer, simulation, and anti-exploit rules

- Server-authoritative inventory, crafting, item ownership, damage, death, fabrication, Core state, and victory.
- Server validates hand-carry/two-person carry proximity and assembly transactions.
- Atomic crafting transaction: consume materials once, produce output once; no disconnect duplication.
- Persistent Core identity across drops and player disconnects; never allow multiple copies.
- Dropped items have recoverable world IDs and server-side persistence for the match.
- Recipes and RNG seeded by match, but loot locations must be hidden from unauthorized clients if competitive.
- Handle disconnect while carrying Core or two-person object: drop safely in reachable location.
- No physics-based item duplication or climbing exploits from dropped heavy parts.
- Camera/movement baseline from Playtest 14 remains a regression test.

---

## 13. Prototype scope and staged roadmap

### Milestone 0 — already present
- Playtest 14 approved camera/momentum baseline saved.
- Playtest 15 Basic, Crafter, Fighter, Acrobat.
- Radial grid generator with guaranteed essential POIs and weighted filler.
- Separate map preview.

### Milestone 1 — vertical slice: 'One life is expensive'
**Goal:** make scavenging and respawning fun before building a full city.
- Two teams, initially 2 players each (or bots for testing).
- One small test block with salvage, one fabricator per side.
- 6–8 material types, 8–12 recipes.
- Satchel, equipment slot, hand-carry object.
- Die → teammate pays materials → fabricator rebuilds player.
- Team elimination once no viable respawn remains.
- Core pickup/drop/pass and persistent team tracking.
**Acceptance:** a 10-minute test produces meaningful choices between body reserves and stronger gear.

### Milestone 2 — core economy and objective contest
- Core harness and visible Core charge.
- One charger and one contestable Core machine.
- One large two-handed machine component and one two-person carry object.
- First modular weapon/tool family.
- Prototype win condition A: machine assembly + activation.
**Acceptance:** a team can win by building under pressure; defenders can interrupt without impossible-to-counter exploits.

### Milestone 3 — generated districts and Beacon
- Instantiate simplified 3D building prefabs from grid metadata.
- Region-specific loot tables with essential material guarantees.
- Capitol Beacon alternate win condition.
- Multiple machine recipe options depending on seed.
- Traversal and transport connectivity checks.
**Acceptance:** ten seeds each support both teams, body fabrication, and at least one feasible victory path.

### Milestone 4 — content and balance
- Expanded recipes and modular equipment.
- Crafter/Fighter/Acrobat specialization.
- Better physical carry animations, two-person synchronization.
- More map themes, events, audio, effects, and readability.
- Match analytics: time-to-first-body, death frequency, scarcity, win path rates.

### Explicitly defer
- Massive crafting trees, full 3D interiors for every building, hundreds of weapons, highly detailed destruction, many more classes, fully simulated NPC faction wars, persistent progression, open-world scale, advanced vehicle simulation.

---

## 14. Design risks and mitigations

| Risk | Mitigation |
|---|---|
| One early team wipe ends the match before crafting matters | Guaranteed starter respawn resources; test team size and opening protection |
| Respawn cost leads to long spectator downtime | Short fabrication times, useful dead-player pings, multiple fabricators |
| Core carrier becomes a chore nobody wants | Harness leaves hands free; carrier can swap; charge abilities create benefits |
| Losing the Core makes a match hopeless | Continuous owner tracking, contested recovery, no irreversible inaccessible placement |
| Large-object transport kills the game's movement identity | Carry penalties are situational; drop and fight; route planning; team assistance |
| Crafting UI is too slow for fast combat | Field assembly shortcuts, snap-to-slot interactions, pinned recipes |
| Too many recipes make loot incomprehensible | Modular parts and clear functional tags; start with 8–12 recipes |
| RNG generates unwinnable maps | Essential loot quotas plus recipe-chain solvability validation |
| Multiple victory conditions feel arbitrary | Every route consumes/commits Core and has an interruptible public activation phase |
| Infinite material farming defeats attrition | Bounded map loot, contested renewables, throughput constraints |
| A losing team turtles indefinitely | Core emission pressure, escalating contested objectives, match endgame timer |
| Players ignore fighting and just race crafting | Public charging/activation tells; critical salvage sites encourage conflict |

---

## 15. Key design decisions to resolve

These should be decided by playtesting and deliberately **are not settled facts**.

1. **Team size and match length:** 2v2, 3v3, or 4v4? 15–25 min target?
2. **Initial respawn stock:** one free rebuild or one guaranteed recipe's materials?
3. **Team-wipe logic:** if all players die but an autonomous fabricator is already building, does the respawn complete?
4. **Core theft:** can enemies steal only for denial, or also use the opposing Core?
5. **Core visibility:** owner always exact; enemy approximate and charge-dependent?
6. **Carry penalties:** does heavy transport disable wall jumps or merely reduce performance?
7. **Recipe discovery:** all common recipes known; advanced recipes found, reverse-engineered, or experimented?
8. **Machine win:** one universal supermachine with interchangeable modules, or several wholly distinct machines?
9. **Beacon:** is it always present in every map seed, and does it require extra relays?
10. **Endgame:** match timer, storm/pressure ring, enemy signal escalation, or resource exhaustion?

---

## 16. North-star playtest scenario

A team has enough scrap and power for **one replacement body**, but also has nearly everything needed for a high-power charging module. One teammate dies while carrying a giant turbine. The surviving players must decide whether to:
- Spend their scarce power cell to rebuild the teammate.
- Use that cell to finish the machine and attempt a risky activation with fewer players.
- Raid a warehouse for another power cell while the enemy tracks their Core.
- Abandon the turbine, travel light, and attempt to seize the Capitol Beacon instead.

Meanwhile, the enemy knows their Core's approximate location because the unfinished machine is radiating energy. One player can sprint ahead while another physically carries the turbine. The team can drop its heavy parts to fight, but doing so risks losing the assembly progress.

**This is the desired game:** movement, loot, physical logistics, teamwork, combat, and winning all collide in a single decision.

---

## 17. Design integrity checklist

Every major new feature should answer:
- Does it make scavenging, carrying, assembly, or team decisions more interesting?
- Does it support fast movement rather than constantly interrupting it?
- Is it readable in multiplayer and counterable by an opposing team?
- Does it create an interesting material tradeoff?
- Can it work with procedurally generated districts?
- Can we prototype and test it without building the whole world?
- Does it preserve the successful camera and movement baseline?

**Document owner:** Game design working spec. Update this file when decisions are made, separating 'confirmed' from 'proposed'.  
**Related:** `docs/playtest14-baseline.json`, `docs/classes-roadmap.md`, `docs/map-generation-schema.md`, `public/map-schema.json`.
