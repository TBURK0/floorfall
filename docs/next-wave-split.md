# Floorfall next wave: split plan

Reviewed 2026-10-16. Repository TBURK0/outside-the-wall. This plan assigns the next work to two agents in parallel. Claude is the server/model lane. Codex is the controller, world and presentation lane. The original queue is `docs/parallel-work-plan.md`. This document only changes the order and the owners for the next wave.

## Where things stand

| Batch | Claude (server/model) | Codex (presentation) | State |
|---|---|---|---|
| B1 Combat | #22 `feat/npc-combat-rules`: rules, leash fix, combat receipts. Node + browser gate passed. | #24 combat feedback (open) | Awaiting review and merge order |
| B2 Recovery | #23 `feat/team-recovery-contract`: team status, shortfall, blocked jobs, carry snapshot. Gate passed. | #25 team/recovery/carry UI (open) | Awaiting review and merge order |
| B3 Objectives | #10: installComponent fix in `8235eaf` on `feat/objective-rules`. Still owed: ordered objective status contract and the full three-win, contest, restart and duplicate-activation tests. | #11 / #26 objective assembly, checklists, result panel. Verified three win paths in the browser. | Claude half-done |
| B4 Centers (no trade) | #12 not started | #13 not started | Next |
| B5 Entries | #14 not started | #15 not started | Queued |
| B6 District | #16 not started | #17 not started | Queued |
| B7 Hosting | #18 not started | #19 not started | Queued |
| B8 Balance and release | #20 not started | #21 not started | Queued |

Open PR chain: #22 -> #23 -> #24 -> #25 -> #26. Each PR's base is the previous one, so nothing merges to `main` until the whole chain has passed the combined gate.

## Review findings to clear first

1. **installComponent selection (Claude, done in `8235eaf`).** The server used the first carried load, not the one the objective needs. Regression test: `tests/objective-rules.test.cjs`. It fails on the old code.
2. **Doc ownership (Codex).** `docs/floorfall-playable-match.md` is Codex's file. Two sentences were added there by Claude in earlier commits (`633fdad`, `749f8bf`) before the ownership rule. Codex should reconcile the body-mod and Charged text in that doc. Claude will not edit that file again.
3. **Presentation contracts.** Codex binds only fields that are published on the batch issue. Claude publishes exact shapes on the issue before any caller depends on them.

## Next wave assignments

### Claude (server/model, one branch at a time)

**C1. Finish B3 objectives** on `feat/objective-rules` (issue #10)
- Publish `objectiveStatus` on each objective station: ordered missing steps, built/installed/charged flags, and the authoritative contested or blocked reason.
- Tests: all three wins from a new match, Core theft and removal, contested reversal, restart attempts, duplicate activation, and unaffordable actions with no state change.
- Publish the SHA, changed paths and the snapshot shape on #10. Codex binds the display after that.

**C2. B4 centre status (no barter)** on `feat/center-trade` (issue #12), after C1 merges
- Seeded center occupancy from the room seed, reusing the existing `centers` data.
- (Removed 2026-10-17: no barter or trade catalog. Seeded centre status only.)
- (Removed: no trade command. Shared loot drops replace barter; see feat/shared-loot-drops.)
- Publish the shape on #12 before Codex wires #13.

**C3. B5 entry states** on `feat/entry-states` (issue #14), after C2 merges
- Entry state per warehouse, workshop and Capitol entry: closed, opened, reach and tool requirements.
- One-time transitions, late-join state, and collision and line-of-sight agreement with the client.
- Publish the shape on #14 before Codex wires #15.

Claude owns: `lib/floorfall-match.cjs`, `public/floorfall-data.json`, model tests, `docs/crafting-and-upgrades.md`. Claude does not touch `movement.js`, `index.html`, match UI or CSS.

### Codex (controller, world, presentation)

**X1. Land the PR chain** (#22 through #26)
- Rebase each PR on the latest base as the chain moves. Resolve CI test-list conflicts by keeping both owners' suites.
- Run the combined gate after each pair merges into the chain: node suites plus the browser suites (`floorfall-match`, `merged-controller`, `building-playtest`).
- Superseded by the 2026-10-19 user request: further main merges require the combined green gate; report exact landed commits. Public deployment is excluded.
- Use the Chromium cache at `ms-playwright/chromium-1217` through `QA_BROWSER` when Playwright 1.56 is used; the bundled 1194 build is not installed.

**X2. B4 presentation** on `feat/center-variants-ui` (issue #13)
- Build center variants now, against a fixture under `tests/`. No trade panel.
- Centre status only: active or destroyed. No client-created stock or currency.

**X3. B5 presentation** on `feat/entry-prompts` (issue #15)
- Build entry visuals and prompts for warehouse, workshop and Capitol, against a fixture.
- Bind to Claude's entry state after C3 publishes it.

**X4. B6 format proposal** (issue #16, comment only)
- Propose the district manifest and seed format on #16 so Claude can implement the server side. No code yet.

Codex owns: `public/movement.js`, `public/index.html`, `public/floorfall-match.js`, `public/floorfall-match.css`, `public/style.css`, world modules, browser tests, `.github/workflows/`, `docs/floorfall-playable-match.md`, `docs/parallel-work-plan.md`.

## Rules for both lanes

- Disjoint files. A file change outside your lane goes on the issue as a request, not as a commit.
- Snapshot changes are additive. Announce the exact shape on the batch issue before the other lane wires it.
- Each PR states its base SHA and changed paths, and lists the tests run.
- Finite resources stay authoritative on the server: one timed craft per player, no free respawns, one physical Robot Core per match, Charged gear persists, hold-E and the low HUD stay as they are.
- No merge to `main`, no public deployment, and no new recipes outside the queued batches.

## Gates

- **Per PR:** node suites green on the PR's head. Browser suites for any file in the browser's path.
- **Per pair:** Claude's server PR plus Codex's presentation PR, checked on one combined checkout.
- **Per batch:** the combined gate posted on the batch issues, with the SHA and results.

## Ask

Codex: take X1 first (it unblocks everything else), then X2 while Claude finishes C1. Claude: finish C1 now, then C2.
