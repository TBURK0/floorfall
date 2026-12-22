# Agent playbook: outside-the-wall

Operating layout: one agent, a file-based playbook, bounded tasks, and a human review gate. Same pattern as Scalp's `agent-system/`.

- **Playbook:** this file. Task guidance goes in separate files in this folder.
- **Toolbox:** existing scripts in this repo. Add one only when repeated work justifies it.
- **Game format:** [GAME-FORMAT.md](GAME-FORMAT.md). How ideas become briefs, gates, graphics setups and model cards.
- **Proof:** [PROOF.md](PROOF.md), the completion checklist. It is not a test suite.
- **One Brain:** `C:\Users\thoma\knowledge-pool`. Search it before work. Append only when the user authorizes it.
- **Lessons:** [LESSONS.md](LESSONS.md). Record evidence-backed lessons as proposals.

## Work loop

1. Read the repo's CLAUDE.md or AGENTS.md, then this file.
2. Take one bounded task with a stated outcome and allowed files.
3. Do the work inside that scope and review the diff.
4. Complete PROOF.md and list what is verified and what is not.
5. Write a proposal to LESSONS.md if something went wrong. Do not change project rules without approval.

## Guardrails

- No commits, pushes, installs, or external actions without the user's approval.
- Do not modify the knowledge-pool.
- Keep secrets and generated output out of the repo.
