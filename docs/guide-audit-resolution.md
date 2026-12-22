# Guide audit resolution, 2026-10-19

The user authorized landing the original stack, then explicitly required a green combined browser gate before further merges. Main4433f87 contains11 merged PRs; #23/#28/#29 were verified ancestors and closed as already delivered because GitHub rejects an empty retarget. Persistence #34 and the new bioflesh/client handoff stay open until the gate passes. No public deployment is authorized.

- Player-guide edits from633fdad and749f8bf are accepted by Codex as its owning editor. They accurately describe the tested body-mod and Charged equipment lifecycle. Current healing and persistence paragraphs are reconciled separately.
- The former barter plan is superseded by physical inventory drops/throws. There is no catalog, trade command, shop UI or trade currency. The two current queue docs explicitly describe centre status only.
- Coupled changes in #25/#33/#35 are accepted integration changes for the user's recovery UI, real service apertures and shared seeded district. The existing model/API behavior is retained; the ownership audit is not a reason to revert those requested features.
- The old audit's statement that e.replaces/e.pieces restoration is safe applies only to the obsolete provisional-entry branch. Current entries own their exact e.box. The repaired save path removes that box from both collision sets, with aperture traversal and line-of-sight tests.
- Save schema2 includes physical/Charged drops, opened entries and pinned world identity. Corrupt, incomplete or unavailable-revision checkpoints are refused without replacing the file. Deployment retries reuse a room-scoped random key and preserve one body.
- Bioflesh naming, named syringe/medkit actions, full-health disable and X healing are covered by a new native browser test. Sandbox crystal-lab boost behavior remains distinct from the authoritative match's healing items.

District decision: retain20% maximum spread at150m walking-access radius. Fix layout/access rather than widen tolerance to pass the measured33.6% case. The current ground-lattice test is a proxy; it does not prove upper-floor travel or ring-by-ring fairness. Those acceptance gaps remain explicit.

Unfinished authoritative-movement worker files are isolated in another worktree. They are excluded from this stable client/persistence gate until integration and adversarial tests pass. Economy ledgers are feasibility evidence, not complete victory playthroughs. Hardware performance and release packaging are separate remaining gates.
