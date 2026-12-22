# Floorfall next-build work queue

Updated 2026-10-19. Current user gate: fix the client heal/loot/audit handoffs, keep district access tolerance at20%, and complete the combined browser gate before any further main merges. Main4433f87 already contains the earlier gameplay/client stack; PR34 and bioflesh remain pending the gate. Public deployment is out of scope. Historical checkpoints below describe their original dates.

Updated 2026-10-17. User correction: no barter UI; B4 is shared physical loot. Owners: **Claude — server rules/data/model tests**; **Codex — controller/world/presentation/browser integration**. These are planned assignments; a ticket is not evidence an agent has started it.

## Current integration status (20 October 2026)

The checkpoints below are historical. Main includes the original gameplay stack through district #35 and client recovery #36. #23/#28/#29 were closed after their commits were verified as already included. Persistence/session #34 and Bioflesh/client fixes #37 are awaiting their final combined gate before landing, in that order. First-deployment nonce recovery, shared floor-drop saves, exact entry restore, district identity and shutdown checkpoints are implemented and covered by tests; they are no longer pending server contracts.

The current client has named syringe/medkit heals, Bioflesh loot and timer-based nearby chamber heartbeats independent of rendering. Keep district tolerance at 20% for the 150 m access proxy; fix placement rather than relax it. Input-authoritative fixed-step movement remains an isolated unfinished worker change. PR #38 contains scoped economy and measurement tools; it does not establish balance or a full release. Fresh supply-to-win multiplayer runs, district fairness, representative hardware measurements and the new chassis/ring design remain open. Public deployment is out of scope.

## Starting point (historical)

Integrated code baseline: `9ced60c6d190c627d68d8569ac159365947e4fb2` on `feat/merged-match-ui`, including Claude's `749f8bf`. Startup/mode isolation, server-only movement, Charged HUD, finite/unlimited cling, and Charged gear swap/death/recovery are verified. 33 model/API/helper/controller tests, existing match browser checks, a two-browser Charged Exo wreck recovery, building route/loot/renderer checks and focused camera/movement regression pass. The focused camera pass skips the exhaustive entrance/ramp tour; full tours remain in CI. Main is not claimed merged.

## Working rules

- Start **batch 1 now** from the same published combined head. Queue the others; do not implement all eight against an old base.
- Use separate branches/checkouts. Each owner edits only their listed lane. Shared changes to snapshot fields, geometry/collision manifests or commands need a written contract on the batch tickets before caller changes. Codex may resolve an integration-only conflict on its own integration branch by preserving already-published fields from both lanes, without changing their feature rules; record the source SHAs and run both owners' suites. Feature changes stay with their owner.
- Existing shared files remain single-owner: Claude owns `lib/floorfall-match.cjs`, `public/floorfall-data.json`, `public/crafting.js`, `public/crystal.js` and model/helper tests. Codex owns `public/movement.js`, match UI/CSS, world presentation and browser tests. `server.js`/API are Claude's in batch 7; CI and player guide are Codex's. New focused modules may reduce collisions; no unrelated refactor.
- Keep authoritative finite resources, one timed craft/no queue, nearby hold-E recovery, Charged item identity, limited class storage, physical Cores/components, spacious futuristic rundown buildings and low HUD throughout.
- Finish a batch, publish exact commits and changed paths, combine in an integration branch, run both lanes' tests and real browser checks, then advance from the verified combined head. A model-only pass is insufficient. Stop to fix regressions before adding content.
- Later tickets depend on all earlier combined gates. If one lane finishes early, it can prepare the next contract/tests in isolation, but cannot assume unfinished interfaces. Do not overwrite the other checkout or merge main automatically.
- The completion target is a coherent playable local/private-host build implementing the supplied brief. Prototype features already present should be completed and verified, not replaced wholesale. Balance numbers are initial proposals. Public deployment and competitive-readiness claims require their own completed gate.

## Queue
| Batch | Claude | Codex | Combined checkpoint |
|---|---|---|---|
| 1. Combat readability | NPC combat rules and encounter state | Combat feedback and readable NPC presentation | A readable, fair fight with recoverable finite wreck loot. |
| 2. Team recovery and load handling | Recovery eligibility, team state and physical carry contracts | Team status, death view and carrying feedback | A teammate can understand, fund and complete a body return; shared loads never duplicate. |
| 3. Finish the three objective paths | Objective prerequisites, interruption and result contracts | Objective assembly visuals and first-match guidance | All three wins have visible, tested paths from a new match. |
| 4. Shared physical loot | Seeded center occupancy and authoritative inventory drops/throws | Stack drag/drop, throwing and shared floor pickup | Players exchange real finite loot by putting it in the world. |
| 5. Multiple entry strategies | Shared entry-state interactions and validation | Alternate entries for warehouse, workshop and Capitol | Three key buildings support multiple real synchronized entry paths. |
| 6. Real match district | Seeded match manifests and fair resource allocation | Spacious seeded district from official building templates | A seeded district supports a full match beyond the demonstration yard. |
| 7. Session and hosting reliability | Reconnect persistence and public-hosting trust boundaries | Reconnect, input recovery and accessibility | Disconnect/restart/input recovery work for the agreed hosting scope. |
| 8. Balance and complete-build gate | Economy balance and full match simulations | Full-match playtests, measured performance and release package | The full brief loop passes multiplayer playtests and ships with evidence and known limits. |

## Task details

### B1 — Claude: NPC combat rules and encounter state · [GitHub task](https://github.com/TBURK0/outside-the-wall/issues/6)

Owned paths: lib/floorfall-match.cjs; public/floorfall-data.json; tests/floorfall-match.test.cjs; new tests/npc-combat.test.cjs. Branch: `feat/npc-combat-rules`.

- Give infected a readable melee chase, gangs ranged attacks with cooldowns, and robots a distinct attack cadence. Keep survivors neutral until attacked.
- Use building collision/line of sight and home/leash bounds so NPCs cannot attack through walls or pursue indefinitely. Freeze a snapshot contract for target, state and attack timing before changing client fields.
- Keep finite ammo/material drops, exactly one Robot Core, friendly-team protections and existing victory rules. Add deterministic tests for blocked attacks, cooldowns, disengagement and deaths.

### B1 — Codex: Combat feedback and readable NPC presentation · [GitHub task](https://github.com/TBURK0/outside-the-wall/issues/7)

Owned paths: public/floorfall-match.js; public/floorfall-match.css; new public/match-combat-effects.js; browser tests. Branch: `feat/combat-feedback`.

- Make gangs, infected, robots and survivors distinguishable using existing meshes/materials. Show hit feedback, damage direction and short nearby enemy health feedback while preserving the forward sight line.
- Add simple attack/hit/death feedback using bounded reusable effects. Give robot wrecks a short collapse/smoke effect and an obvious loot interaction, without repeated drops.
- Start against existing snapshot fields; integrate Claude's published contract once ready. Browser-test enemy hit, occluded target, death/wreck loot and continued movement. Do not add guns or recipes in this batch.

### B2 — Claude: Recovery eligibility, team state and physical carry contracts · [GitHub task](https://github.com/TBURK0/outside-the-wall/issues/8)

Owned paths: lib/floorfall-match.cjs; public/floorfall-data.json; server/model tests. Branch: `feat/team-recovery-contract`.

- Expose minimal authoritative teammate down/alive status, eligible reconstruction target, payment shortage and blocked-job reason. Preserve hold-E nearby behavior and atomic payment.
- Verify back/hand/two-person loads under separation, death, disconnect and partner recovery. Define one serializable shared carry state; never duplicate or orphan a Core/component.
- Test two simultaneous reconstruction attempts, two carriers splitting, interrupted activation and a team with no viable return. Do not add free respawns.

### B2 — Codex: Team status, death view and carrying feedback · [GitHub task](https://github.com/TBURK0/outside-the-wall/issues/9)

Owned paths: public/floorfall-match.js; public/floorfall-match.css; new public/match-team-ui.js; browser tests. Branch: `feat/team-recovery-ui`.

- Add compact teammate status and a useful death view showing who can rebuild you, the required materials and current fabrication progress/reason.
- Show hands/back/partner carrying state, missing partner and slowed movement clearly. Keep prompts low; retain movement/look-away tolerance while holding E in range.
- Test two clients carrying and separating, death/reconstruction, and fresh-body equipment reset. Consume server reasons instead of calculating purchases in the browser.

### B3 — Claude: Objective prerequisites, interruption and result contracts · [GitHub task](https://github.com/TBURK0/outside-the-wall/issues/10)

Owned paths: lib/floorfall-match.cjs; public/floorfall-data.json; server/model tests. Branch: `feat/objective-rules`.

- Audit Ascension, Capitol Beacon and attrition against the supplied brief, including Mega Crystal progression, physical components, charged Core, contested progress and victory finality.
- Keep costs centralized and expose ordered missing steps plus authoritative progress/contested reason. Announce any recipe/cost changes before Codex uses them; keep the essential recipe list small.
- Deterministically test all three wins, stealing/removing a Core, contested reversal, restart attempts, duplicate activation and unaffordable actions with no mutation.

### B3 — Codex: Objective assembly visuals and first-match guidance · [GitHub task](https://github.com/TBURK0/outside-the-wall/issues/11)

Owned paths: public/floorfall-match.js; public/floorfall-match.css; public/template-world.js; new objective presentation module; browser tests. Branch: `feat/objective-presentation`.

- Give the Ascension machine and Capitol Beacon visible assembly stages, installed parts, Core socket and activation feedback using existing geometry.
- Add a compact optional first-match route: split crystal, scavenge, craft, rebuild, assemble. Surface server missing steps and tracking in the low HUD, plus a clear match result screen.
- Run playable seeded short fixtures for each win path and interruption. Ensure guide/markers do not cover aim or reveal enemy Core locations beyond the existing rules.

### B4 — corrected by user on 2026-10-17: shared physical loot

The user explicitly rejected barter/trade interfaces. This supersedes the former #12/#13 barter plan and PR #31's trading feature. Survivor/occupied/destroyed center identities remain. No NPC shop or additional currency.

Codex is completing this correction on `feat/shared-loot-drops`, temporarily editing the affected server/data paths as well as its client lane. Drop a selected inventory quantity at the body, or throw it along validated aim with a bounded server trajectory. Expose finite shared `drops`; reuse authoritative loot/capacity/replay checks for collection. Client native drag-out, Shift-release throw and accessible quantity/Drop/Throw controls must work. Test two clients, partial stacks, overflow, Charged gear, walls, upper floors/basement, cancellation and one-time pickup. Resume the server/client ownership split after this corrective slice.

### B5 — Claude: Shared entry-state interactions and validation · [GitHub task](https://github.com/TBURK0/outside-the-wall/issues/14)

Owned paths: lib/floorfall-match.cjs; public/floorfall-data.json; server collision adapters/tests. Branch: `feat/building-entry-rules`.

- Agree entry IDs and collision metadata with Codex before implementation. Add only the shared state/actions needed for a breakable access panel and powered maintenance door.
- Validate reach, line of sight, tool/material costs and one-time transitions. Apply opening state to server movement/combat collision and preserve it for late joiners.
- Test simultaneous opening, blocked/rejected entry, late join and opened-state combat/collision agreement. No client-only holes.

### B5 — Codex: Alternate entries for warehouse, workshop and Capitol · [GitHub task](https://github.com/TBURK0/outside-the-wall/issues/15)

Owned paths: Blender source/tools and exported building assets; public/template-world.js; public/movement.js if needed; route/browser tests. Branch: `feat/alternate-building-entries`.

- Plan recognizable critical features before editing: warehouse cargo bay/rafters/basement routes, workshop service access, Capitol public/service/upper approaches. Preserve generous jump headroom and futuristic abandoned materials.
- Provide at least two distinct supported approaches for these three templates, including a roof/service path and the agreed interactive entry points. Reserve loot/chamber/special clearances.
- Export geometry and collision/entry IDs together. Test traversable routes, camera/ceiling safety, open/closed synchronization and no loot inaccessible behind permanent geometry. Follow the building skill during execution.

### B6 — Claude: Seeded match manifests and fair resource allocation · [GitHub task](https://github.com/TBURK0/outside-the-wall/issues/16)

Owned paths: lib/floorfall-match.cjs; new server world-manifest adapter; server/world tests. Branch: `feat/seeded-match-district`.

- Consume a seeded runtime district manifest agreed with Codex instead of assuming the demonstration-yard layout. Validate safe spawns, reachable stations, team Cores and designated finite loot anchors.
- Preserve one Robot Core per match and both teams' viable access to refining/reconstruction/objectives. Set a bounded first-playtest district size before scaling.
- Test determinism, different seeds, two-team route reachability, spawn protection and no duplicate reserved IDs/resources. Keep the template yard available for QA.

### B6 — Codex: Spacious seeded district from official building templates · [GitHub task](https://github.com/TBURK0/outside-the-wall/issues/17)

Owned paths: public/world-generator.js and world modules; public/template-world.js; Blender assets only if necessary; route/browser tests. Branch: `feat/playable-district`.

- Connect existing generation and official templates into one playable district with wider streets, sight breaks, lighting and recognizable building roles. Agree manifest/seed format first.
- Use all suitable official template types, including larger Capitol/civic sites, with connected interiors and multiple floors. Keep loot, chamber and special anchors collision-safe.
- Test several fixed seeds for entrances, floor/roof headroom, objective routes, lighting readability and stable camera behavior. Record scene size and a reproducible render scenario before optimizing.

### B7 — Claude: Reconnect persistence and public-hosting trust boundaries · [GitHub task](https://github.com/TBURK0/outside-the-wall/issues/18)

Owned paths: server.js; lib/floorfall-api.cjs; lib/floorfall-match.cjs; storage adapter only if needed; API/server tests. Branch: `feat/match-session-hardening`.

- Define and implement a bounded match save/resume strategy, atomic writes and schema versioning; no secrets or tokens in public snapshots/logs. Document restart behavior.
- Harden movement and action validation for the agreed hosting scope, including swept collision/fixed-step authority before any competitive-public claim. Bound rooms, request load and stale sessions.
- Test reconnect/token isolation, restart recovery, malformed/flooded commands and invalid movement. Document HTTPS/environment requirements; do not deploy or expose a public port as part of this task.

### B7 — Codex: Reconnect, input recovery and accessibility · [GitHub task](https://github.com/TBURK0/outside-the-wall/issues/19)

Owned paths: public/floorfall-match.js; public/movement.js; public/index.html; CSS/presentation modules; browser tests. Branch: `feat/session-recovery-ui`.

- Show connection loss/retry/resume clearly without creating duplicate bodies, commands or purchases. Restore input safely after focus loss, menus, pointer-lock transitions and reconnect.
- Add a minimal controls/help panel and adjustable sensitivity/audio where supported; preserve keyboard navigation, readable contrast and lower-corner HUD on common desktop sizes.
- Test dropped/recovered connections, held-button cancellation, menu focus, resize and resumed craft/reconstruction progress against Claude's server contract. Do not silently auto-purchase.

### B8 — Claude: Economy balance and full match simulations · [GitHub task](https://github.com/TBURK0/outside-the-wall/issues/20)

Owned paths: public/floorfall-data.json; server/model simulation tests; docs/balance-notes.md. Branch: `feat/match-balance`.

- Use repeatable simulations and actual playtest results to tune resource scarcity, ammo versus bodies, crystal upkeep and objective costs. Keep no passive loot refill and no free body returns.
- Verify every resource has immediate and advanced/endgame uses, center risk/reward, all three viable win routes and no deadlocks or infinite production loops.
- Publish tested initial tuning with before/after scenarios; avoid expanding the recipe catalog merely to use materials. Require final combined regression after tuning changes.

### B8 — Codex: Full-match playtests, measured performance and release package · [GitHub task](https://github.com/TBURK0/outside-the-wall/issues/21)

Owned paths: browser/integration tests; CI; user play guide; client rendering modules only with measured evidence. Branch: `feat/complete-build-qa`.

- Run multi-client scenarios from fresh deployment through scavenge/craft/fight/reconstruct/assemble to each victory, with disconnect and failure cases. Test actual current combined commit.
- Record frame-time/scene/interaction metrics on declared hardware and bound any optimization to reproduced problems. Preserve the chosen PS2-inspired readability and broad interiors.
- Deliver a runnable local/private-server build, concise controls/hosting guide, known issues and test evidence. Complete means all batch acceptance checks pass; public deployment/store release needs a separate explicit request.

## Prior B5 implementation checkpoint

- B1/B2/B3: combat receipts/feedback, team recovery/carrying, ordered objectiveStatus and all three win paths are integrated. Claude source a29100c,57a0c7d,952b282,8235eaf,9f2d9d7 is preserved. Objective timer fields do not replace action buttons.
- B4 user correction: feat/shared-loot-drops @ c64dd7c, PR #32 removes barter UI/catalog/commands. Native drag-out partial quantities, Shift-release throws, Drop/Throw buttons, finite shared menu-free E pickup, Charged identity and capacity/replay protection pass. Former barter PR #31 is superseded/closed. Center identity remains; there are no NPC trade offers.
- B5 service entries: feat/service-entrances @ 7cff1a2, PR #33 adds matching rear-aperture leaves/prompts/collision/sight and one-time server costs for warehouse, workshop and Capitol. All three real two-client walking/ray checks and late-join/reload pass. Front arrivals remain freely usable. This replaces the collider-only holes from provisional Claude #30. See docs/service-entries.md. External roof approaches remain outside this slice.
- Additional corrections: thrown/drop loot stays below sealed basement ceilings; a ledge drop falls naturally; partial quantities survive snapshot rerenders; Escape from quantity fields releases focus for shortcuts. The team browser fixture waits for real pointer-lock transitions and focuses the holding player before E; diagnostic state is retained on failure.
- Final local validation:94 model/API/helper/UI tests. Native stack/drop/throw, original match/crafting/Take All/chamber, merged sandbox/exploration/controller/Charged recovery, combat, shared carry/team reconstruction and all three objective-result browser scenarios pass. Dedicated entry browsers verify exact visible apertures, costs, shared open state and both players walking through.
- Local production playtest:port3123, normal supplies/no fixtures. A fresh room drops and recollects two real starting rounds, verifies no barter fields/UI, all three entries, objective cards, recipe tabs and the fully rendered HUD without runtime errors. Older development servers are preserved; use the new port for this build.
- Coordination:#27. Codex temporarily edited the coupled server hunks for this user correction and entry completion. Claude's next lane is #16 district manifest/seed review, then B6 server manifest work from this combined baseline. Codex's next lane is #17 district presentation after the shared manifest agrees. Do not restore rejected trade or provisional wall cuts. Remaining B5 roof/B6 district/B7 hosting/B8 balance/performance work is not claimed complete.

The foundation full district tour previously passed18 entrances/21 ramps; static building geometry remains unchanged. Headless checks are not hardware performance measurements. CI covers both new browser suites. No main merge or public deployment has occurred; latest GitHub CI status is separate from the local gate above.


## Current district checkpoint — PR #35

- `feat/playable-district` from `d03cbd6`, runtime/API `172abc9`: all 18 authored templates once, nine 96m blocks, 24m streets, central Capitol, opposite team starts, 67 finite crate spots, optional chamber/special spaces, and translated navigation/lighting/service leaves. Four earlier templates gain editable local Blender packages. No barter returns.
- Public geometry is generated by `lib/floorfall-district.cjs`; immutable template-array collider IDs and SHA-256 asset hashes bind the manifest to its revision. Room joins require the district manifest ID and refuse mixed world modes or stale geometry. The first join freezes the world. Yard URLs remain supported. Snapshots expose only the public world identity alongside existing authenticated state.
- Local gate: 100 rule/API/helper tests; pinned assets/local bounds; five-seed safe interaction approaches and three-seed entrance-to-street routes. Two-browser district test covers shared identity, real safehouse movement, shared floor drops and shortcuts. Full district tour passes 18 entrances, 21 ramp landings, all six civic long sprint routes/upper-floor jumps, pitched roof/head collision, camera spike rejection, basement loot and chamber return. Inspection rendering is 21 static batches /106704 triangles, not a hardware benchmark.
- Final local regression passes: all three relocated service leaves with two clients/late join/reload; original match, merged controller and native loot drop/throw suites. Room changes reload the correct manifest while retaining call sign/team/class. A rejected deployment cannot reserve/freeze an empty room. CI now runs both yard and district tours/entries. The tour's roof probe uses warehouse.z, and chamber tests choose an active reserved chamber rather than assuming a chance-based spawn.
- Latest normal local server is port3125. District match: `/index.html?world=1&templates=1&match=1&district=1&room=FALL01`. Port3123 retains the prior stable yard. Match restarts still reset state in this branch.
- Claude's next lane: #16 audit of this exact generated district, then the #18/#34 save/resume repairs posted on GitHub (preserve floor drops/Charged items, remove exact opened entry blockers, pin district identity, checkpoint autonomous changes safely, define offline timers). Do not merge the obsolete entry-states parent over #33. Codex's next lane after this gate is #19 reconnect/input/accessibility. B8 remains balance/full-match/hardware performance and final packaging; no main merge or public deployment.


## Client recovery preview checkpoint

- `feat/session-recovery-ui` from district head `422a23d`; initial client runtime `2a368bb`, with the controls focus correction on PR #36. Changes only match client/CSS, movement input guards, browser fixture/tests, CI and player guide. No model/API/save integration is included.
- Lower-left connection/retry status, eight-second request timeout, no automatic transaction/JOIN replay, discard pre-loss queued inputs, freeze movement and resynchronize authoritative position. Missing sessions require explicit token-based rejoin. F1 opens a low controls/sensitivity panel using the existing camera setting; Escape releases field focus immediately. Blur/hidden-page input is cancelled without changing nearby chamber semantics.
- Local gate: 100 rule/API/helper tests. Network-fault browser passes a committed craft with a lost response (one batch/one payment), hung requests and discarded queued drops, same-body resume, focus-safe wheel cancellation, keyboard help and sensitivity. Original match/crafting/chamber, merged controller/Charged recovery, native drag/drop/throw and two-client district/room-change browsers pass.
- The B6 CI failure was a short-craft test race: output was checked after the valid two-second timer had elapsed. `422a23d` observes active timer/output/blocking input and cancellation atomically in the browser; the local match tour passes unchanged recipe rules. Remote CI remains a separate gate.
- Server work remains with Claude: preserve floor drops/Charged items; restore exact open entry boxes; pin district identity/revision; checkpoint autonomous progress with safe I/O; define offline timer behavior; make first deployment idempotent if its token response is lost. Client does not auto-retry JOIN. An explicit first-join retry can still create another body until that server contract is integrated. Full B7 acceptance is not claimed.
- Next: Claude finishes #16 audit and #18 repairs from the district head, publishes the join/save contract, then starts #20 finite-resource/win-route simulations and initial data tuning. Codex wires the agreed server contract before #21 fresh-match multiplayer/performance/release checks. Keep the three existing victory routes, finite loot, paid bodies, one Robot Core, class storage and current recipe count; no new barter or automatic crafting loops.

Fresh-supply integration gate: `tests/district-browser.test.cjs` uses the normal server and starting inventory. It walks through the safehouse doorway with native movement, empties a real crate with TAKE ALL, verifies every transferred item and the empty crate on a second client, scrolls the available quick-craft wheel to ammunition, and observes one two-second batch with one payment and exactly 20 new rounds. No inventory/position grants are used for that scenario. The existing exploration camera is still used only for the final render inspection. Browser-only startup checks hide geometry before interaction tests and wait for settled mouse control; screenshots re-enable geometry. This is not a hardware frame-rate measurement.
