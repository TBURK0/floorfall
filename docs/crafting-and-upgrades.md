# OUTSIDE THE WALL — Crafting, Body Upgrades & Crystal Infusion
**Status:** Proposal v0.1. Numbers are starting points for playtests, not final balance.
**Goal:** Lots of cool stuff to build, made from a *tiny* set of overlapping materials. Every common item gets used everywhere; rare items are instantly recognizable and have one or two jaw-dropping uses.

---

## 1. Design rules
1. **Five common materials, period.** Every recipe is 2–3 of them. Players should memorize them by the third match.
2. **Same item, many futures.** A Cell can be ammo, a respawn part, a tool battery, or a Core charge. That's the tension: *"Can we afford to spend this?"*
3. **Rares are obvious.** Distinct glow + silhouette + name. When you see one you think "that's the jetpack piece," not "what's this for?"
4. **You start weak.** A fresh body has no mods. Power comes from building your body during the match.
5. **Death strips you.** You respawn naked (see §6). Loot and mods drop where you died. Dying carelessly means handing the enemy your build.
6. **Crystal makes good things great.** Any tool or mod can be *infused* with crystal for a big upgrade (our Pack-a-Punch).

---

## 2. Materials

### Common (everywhere, stackable in satchel)
| Material | Looks like | Mostly for |
|---|---|---|
| **Scrap** | bent plating, bolts | shells, frames, armor, bodies |
| **Wire** | copper spool | control, electronics, tools |
| **Cell** | chunky battery | power for anything active |
| **Spring** | coil/piston | movement, launchers, legs |
| **Gel** | green medical pouch | healing, bodies, bio-mods |

That's it. Mechanical parts / electronics from the Floorfall doc collapse into **Spring** and **Wire** to keep the list short.

### Crystal (advanced, see existing crystal system)
Personal reserve 0–100 already in game. Crystal also exists as loot:
**Shard** (+5) → **Chunk** (+20) → **Mega Crystal** (needed for top-tier infusions and win conditions). 4 of one size forge into 1 of the next at a Forge.

### Rare one-offs (1–3 per map, glow + unique icon, map ping when first seen)
| Rare | Where | Recipes that use it (only these) |
|---|---|---|
| **Overclocked Robot Core** | heavy security robot boss, gang warehouse | **Servo Exo-Frame** or **Sentry Buddy** |
| **Jet Turbine** | crashed drone / rooftop | **Jet Pack** |
| **Mutant Heart** | zombie outbreak warehouse boss | **Regen Organ** or **Instant Body** |
| **Phase Coupler** | sealed lab, keycard route | **Phase Dash** suit module |
| **Gravity Lens** | top of tallest building | **Grav Boots** or **Gravity Well** grenade |
| **Signal Spike** | radio tower | **Enemy Core Tracker** (shows enemy Core for 60s) |

Rule: every rare has **max 2 recipes**, and both are clearly "big moment" items.

---

## 3. Your body: equip slots
A fresh body has 5 empty slots. You start slow and soft; filling slots is how you get fast and strong.

| Slot | Example mods |
|---|---|
| **Legs** | Spring Legs, Sprint Servos, Grav Boots |
| **Arms** | Grip Claws, Power Fists, Stabilizers |
| **Torso** | Plate Armor, Shield Emitter, Regen Organ |
| **Back** | Battery Pack, Jet Pack, Core Harness (shared with Core!) |
| **Head** | Scanner Visor, Threat HUD |

Base fresh-body stats are deliberately low (~85% of current movement). A fully built body should feel like ~130%. Crystal level multiplies on top.

---

## 4. Recipes

### Field kit (craft anywhere in ~2s)
| Item | Recipe | Effect |
|---|---|---|
| Bandage Gel | Gel + Wire | heal 30 |
| Heat Syringe | Shard + Gel | refill: +6s speed/jump boost (already in game, costs crystal) |
| Spring Mine | Spring + Scrap | launches anyone who steps on it |
| Flash Cell | Cell + Wire | blinds/stuns robots & players briefly |
| Grapple Line | Wire + Spring + Scrap | one-shot grapple to a ledge |
| Smoke Can | Gel + Scrap | smoke cloud, breaks enemy tracking |

### Body mods (craft at a Workbench, ~5s)
| Mod | Slot | Recipe | Effect |
|---|---|---|---|
| **Spring Legs** | Legs | Spring ×2 + Scrap | +25% jump, softer landings |
| **Sprint Servos** | Legs | Spring + Wire + Cell | +15% sprint speed |
| **Grip Claws** | Arms | Scrap ×2 + Spring | wall-cling 2s, climb short walls |
| **Power Fists** | Arms | Scrap ×2 + Cell | melee knockback, break weak walls |
| **Plate Armor** | Torso | Scrap ×3 | −25% damage, −5% speed |
| **Shield Emitter** | Torso | Cell ×2 + Wire | 40 regen shield, drains Cells |
| **Battery Pack** | Back | Cell ×2 + Scrap | powers tools longer; 2 extra Cell slots |
| **Scanner Visor** | Head | Wire ×2 + Cell | highlights loot through walls nearby |
| **Threat HUD** | Head | Wire + Gel + Cell | marks enemies who shot you |

### Tools / weapons (Workbench)
| Tool | Recipe | Effect |
|---|---|---|
| Scrap Launcher | Scrap ×2 + Spring | basic ranged weapon, ammo = Scrap |
| Arc Rifle | Wire ×2 + Cell + Scrap | chains between robots |
| Kinetic Hammer | Spring ×2 + Scrap ×2 | huge knockback, breaks doors |
| Portable Pad | Spring ×2 + Cell | deployable launch pad (Crafter already has a free version) |

### Rare recipes (Workbench; the "holy crap" tier)
| Item | Recipe | Effect |
|---|---|---|
| **Servo Exo-Frame** | Overclocked Robot Core + Scrap ×3 + Cell | fills Legs+Arms: +30% speed, carry heavy parts *and* use a weapon, can solo-carry super components |
| **Sentry Buddy** | Overclocked Robot Core + Scrap ×2 + Wire | robot ally that follows you and fights |
| **Jet Pack** | Jet Turbine + Cell ×2 | Back: 3 bursts of flight, recharge on Cells |
| **Regen Organ** | Mutant Heart + Gel ×2 | Torso: passive health regen |
| **Instant Body** | Mutant Heart + Scrap ×2 + Gel | respawn a teammate anywhere, no station needed |
| **Phase Dash** | Phase Coupler + Cell + Wire | short-range teleport dash through thin walls |
| **Grav Boots** | Gravity Lens + Spring ×2 | Legs: double jump + no fall damage |
| **Gravity Well** | Gravity Lens + Cell | grenade that pulls enemies + loot in |
| **Enemy Core Tracker** | Signal Spike + Wire + Cell | reveals enemy Core for 60s |

Notice: **Scrap/Wire/Cell/Spring/Gel** do all the heavy lifting. Rares just plug in.

### Bodies (respawn)
| Body | Recipe | Spawns with |
|---|---|---|
| **Basic Body** | Scrap ×4 + Wire ×2 + Gel | nothing; 85% movement |
| **Reinforced Body** | Scrap ×6 + Wire ×2 + Gel ×2 + Cell | 1 free slot mod of your choice from team cache |
| **Instant Body** | (rare, above) | anywhere |

Every Scrap spent on a body is Scrap not spent on armor. That's the attrition game.

---

## 5. Crystal Infusion ("Pack-a-Punch")
At a **Forge** (rare map station, or a crafted Portable Forge = Mega Crystal + Scrap ×4 + Cell ×2), spend crystal to infuse any mod/tool. Two tiers, visible glow color:

| Tier | Cost | Glow |
|---|---|---|
| **Charged** | Chunk | blue |
| **Overcharged** | Mega Crystal | violet |

Each item has one simple infusion per tier, always a *new trick*, not just bigger numbers:

| Item | Charged | Overcharged |
|---|---|---|
| Spring Legs | +50% jump | **Stomp:** landing from height shockwaves enemies |
| Sprint Servos | +30% sprint | **Afterimage:** sprinting leaves decoy clones |
| Grip Claws | infinite wall-cling | **Wall Run** across any surface |
| Plate Armor | no speed penalty | **Reflective:** bounces 20% damage back |
| Shield Emitter | shield 70 | **Burst:** shield breaking knocks everyone back |
| Scanner Visor | range ×2 | **Sees Cores** within 40m |
| Scrap Launcher | ×2 fire rate | **Crystal Shrapnel:** rounds split on hit |
| Arc Rifle | longer chains | **Storm:** leaves damaging field |
| Kinetic Hammer | bigger knockback | **Breach:** breaks any wall |
| Jet Pack | 5 bursts | **Hover:** sustained flight while holding |
| Servo Exo-Frame | +50% speed | **Titan:** immune to knockback, ground-pound |
| Sentry Buddy | 2× HP | **Carries loot** home to team cache |
| Phase Dash | 2 charges | **Phase through enemies** and steal a satchel item |

**Cost tension:** Mega Crystals are also needed for win conditions. Overcharging your jetpack might cost your team the Beacon.

---

## 6. Death & respawn (anti-careless-dying)
- On death you drop a **Loot Bag**: satchel + all equipped mods (infusions stay on the mods). Anyone can pick it up, including enemies.
- Your crystal reserve drops as Shards (−50% lost to the void).
- You respawn in a **fresh body** (§4 Bodies) with nothing but what the body recipe grants.
- Teammates can race to recover your bag; enemies can steal your Exo-Frame and wear it.
- Rare-item mods glow through walls when dropped, so a dead jetpack guy creates a hot zone.

Result: dying costs your team body materials *and* gives the enemy a shot at your gear. Careful play matters.

---

## 7. Stations
| Station | Use | Where |
|---|---|---|
| **Field (no station)** | field kit | anywhere |
| **Workbench** | mods, tools, rare recipes, bodies | common: warehouses, team spawn |
| **Forge** | crystal size upgrades, infusion | 1–2 per map, contested |
| **Fabricator Pod** | respawn bodies | team spawn + Survival Havens |

---

## 8. Build order (suggested slices)
1. Materials + satchel pickup + Workbench menu with 3 body mods (Spring Legs, Sprint Servos, Plate Armor). Hook stats into `movement.js` the same way `crystal.js` does.
2. Death drops Loot Bag; respawn in Basic Body at lower stats.
3. Forge + Charged infusion for those 3 mods.
4. First rare: Overclocked Robot Core → Servo Exo-Frame (pairs with existing robot enemies).
5. **Done:** Jet Turbine → Jet Pack (mobility slot, 3 midair bursts, 5 Charged; a back load grounds it) and Gravity Lens → Grav Boots (legs, double jump; Charged = triple jump +15%). One of each per match in a seeded crate; sandbox has the lens on the tallest block. Procedural models: Workbench (sparks on craft), Forge (spinning crystal, shockwave on charge), rare pickups, Jet Pack flames, Grav Boots rings (`public/gear-visuals.js`).
6. Next: field kit (Spring Mine, Flash Cell, Smoke Can), remaining rares (Mutant Heart, Phase Coupler, Signal Spike), Overcharged tier.

## 9. Open questions
- Does every player share one team cache at spawn, or is it all carried?
- Can enemies *use* infused mods they steal, or do infusions lock to a team?
- How many rares per map: fixed list or random 3 of 6?

## 10. Match integration status (server-owned)
Shipped in the Floorfall match (`lib/floorfall-match.cjs`, `public/floorfall-data.json`). The movement sandbox keeps its own local model for offline testing.
- **Materials map to match stock:** scrap → scrap, spring → parts, wire → boards, cell → battery, gel → medgel. Overclocked Robot Core is `robotCore`; one per match, in a seeded supply crate.
- **Body mods:** Spring Legs, Sprint Servos (legs), Plate Armor (torso), Grip Claws (arms), Servo Exo-Frame (legs, covers arms). Forge recipes: 5 s each, Exo 10 s.
- **Charged tier:** `chargeBody` at the forge costs one chunk. Equipped state stays the base id; `me.bodyCharged` lists charged equipped base ids. Out of a slot (swap, wreck, deposit) a charged mod is stored as `<id>Charged`, so charge survives storage and recovery. A two-slot mod is counted and dropped once.
- **Not implemented:** the design Loot Bag as a separate container, Exo heavy-carry or weapon use, and sandbox-only per-slot mechanics.
