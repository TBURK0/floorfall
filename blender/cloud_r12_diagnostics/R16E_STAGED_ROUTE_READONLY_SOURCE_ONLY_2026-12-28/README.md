# R16E four-phase read-only probe — SOURCE ONLY (2026-12-28)

The prior single-process exact-19 route probe was interrupted after the inventory checkpoint, with no complete route/contact/optical receipt. This is a new **experimental source release**, not an actual execution, model save, screenshot, historical certification, or approval.

## Exact source scope

- Original exact-19 archive: `Floorfall_R16E_Fresh13_Route_Exact19_Dynamic_SOURCE_ONLY.zip` SHA-256 `b07ab2d17e71a5b587f4afbcd4aa6fbe0a6ff6494bf1f4753426f5a39c651bb5`; original driver hash `55743dc01d6fd884f1bdbf9727358db934590699499bbaab891c9ceab5d4d6af`.
- Original plan SHA-256 `92be6d293d930c663781cd0df8b20a24290be4d6f54cfa81d748d8f70aa4d1b2`; original 19 file pins remain checked byte-for-byte, including the old driver. No rebasing/fallback on missing files.
- Source geometry archive SHA-256 `02cf71947d3df9103f0765823310191285a67b6703a141f2530c8d160333ac79`.
- Exact current model SHA-256 `6a4d5558e4eb2fb825b512499c001f94cf9d633f82b6d23849b03bed0cac27d4`; inherited canonical/reopen hashes and natural-0 remain checked. Official Blender 4.3.2 CPU2 only; existing model scene/camera/pins exact.
- New `route_probe_staged.py` (13,879 B) SHA-256 `9e1e2e5f11e4f0d2196489ed819abc31b9459df363d8e199e24d0e55c7e8c086`.
- New `seal_staged_receipts.py` (7,170 B) SHA-256 `885af2747a4d256505ea9b2c564cae4ba049a13c5473f9ae2f60673c5f626a6f`.

## Run protocol (future root-authorized actual work)

1. Restore exact original files at the absolute paths in the pinned plan (no fabricated/naked receipt). Copy the new staged driver beside the original `route_probe.py` without changing any of the 19 pinned files. Use a fresh empty absolute output directory directly under that same directory for each phase. No Blender run until explicit root slot authorization and fresh RAM/disk guard.
2. Start one native Blender subprocess for **inventory** alone. It rechecks all 6,082 evaluated incumbent geometry/UV/material/bounds records and tests 31 new-source AABBs. It writes the complete `STAGE_01_INVENTORY.json` and fsyncs the file and directory before returning. Capture *actual external process status* as `natural_exit.txt` after Blender returns. In the shell, use `--python-exit-code 1`; never manufacture a zero from a printed line, timeout, killed process, or reset.
3. Archive the receipt, actual natural exit, stdout and stderr to durable private repository/Library; independently verify SHA-256 on restored bytes **before proceeding**. The staged driver writes only to scratch; it cannot itself persist or attest the external process exit. A partial receipt saved before a reset is useful diagnosis, not a completed phase.
4. Run **routes** alone, attaching the inventory receipt SHA and external natural file with `--prior`. It reopens the same immutable model and verifies the same 19 pins and exact source/candidate arrays, consumes the previous exact stage receipt, and tests the 8 fresh corridors + 5 local joints: 1,755 native body sweep rays and 2,601 grade/headroom sample pairs (each pair consists of separate grade and upward rays; corresponding source candidate checks unchanged). Each completed route gets an fsynced `PARTIAL_ROUTE_*.json`; the complete 13-row receipt is `STAGE_02_ROUTES.json`. Archive it plus natural0 before proceeding.
5. Run **contacts** with both earlier exact receipts (each `--prior RECEIPT SHA256 NATURAL_EXIT` in phase order). It checks 33 opposed roots / 119 exact triangle patch witnesses, writes per-pair partial receipts and `STAGE_03_CONTACTS.json`; archive and verify natural0 before proceeding.
6. Run **optics** with all three earlier receipts. It verifies old native hit owners/points and the nearer source-BVH targets for 782 Canyon and 64 Street observations; bounded forecast only, not rendered pixels. Every 64 optical rows and each completed view have fsynced partial output. `STAGE_04_OPTICS.json` is complete only after all 846 exact rows pass.
7. The pure Python `seal_staged_receipts.py` takes all four independently archived receipts, exact receipt hashes, real external status files, the unchanged plan and source geometry/joint/optics JSONs. It checks the full prior-chain, all evidence counts, geometry bounds/grade owners and first-witness values, source root/face/normal/polygon witnesses, and fixed optical ownership/pixel/point rows. It writes only a validator receipt; not a second Blender execution. No candidate installed, no old historical sweeps recertified, no save/render/no artwork approval.

Launch outline (paths supplied from the exact plan; output directory initially empty; no execution has occurred here):

```bash
"$BLENDER" -b "$MODEL" -t 2 --python-exit-code 1 -P "$STAGED_DRIVER" -- \
  --plan "$EXACT_PLAN" \
  --plan-sha 92be6d293d930c663781cd0df8b20a24290be4d6f54cfa81d748d8f70aa4d1b2 \
  --staged-sha 9e1e2e5f11e4f0d2196489ed819abc31b9459df363d8e199e24d0e55c7e8c086 \
  --phase inventory --output "$FRESH_OUTPUT"
# Capture actual return code (including failure). Only a naturally completed process
# with all assertions contained in its final receipt can advance.
rc=$?
printf '%s\n' "$rc" > "$FRESH_OUTPUT/natural_exit.txt"
```

Next phase: change `--phase` and supply a new empty output directory; add one `--prior /abs/STAGE_01_INVENTORY.json EXTERNALLY_VERIFIED_RECEIPT_SHA256 /abs/natural_exit.txt` for each prior phase, in order. Successful prior receipts are tied to model/plan/driver SHA and the entire prior chain; skipped/mixed/bad-status stages fail closed. After full stage completion, call validator with: `--plan ... --driver ... --driver-sha ... --geometry ... --joint ... --optics ... --out /abs/fresh_seal.json --stage RECEIPT1 SHA1 NATURAL1 --stage RECEIPT2 SHA2 NATURAL2 --stage RECEIPT3 SHA3 NATURAL3 --stage RECEIPT4 SHA4 NATURAL4`.

## Review and actual source test (no Blender)

`test_source.py` independently checks ZIP hashes/CRCs and pinned exact input members, compiles all three source drivers, compares old/new Python AST checks, rejects save/render/new-object operations in the driver, and tests only synthetic schema/chain fixtures. It was run in memory against the restored exact archives, with new driver/validator bytes supplied in memory. Result: PASS.

- 29 original `need()` call checks; 35 staged calls. The only two original AST check expressions replaced are strengthened exact-plan binding and moved no-model-edit guard invoked independently for every completed stage. All 27 other original condition ASTs are identical, and ray/contact/optical loops are unchanged except staged branches/partial writing.
- The synthetic fixture tested the source schema: 13 routes/joints, 1,755 body rays, 2,601 grade/headroom pairs, 33 contact roots, 119 contact patches, 846 optical rows. It deliberately derives values from source data solely for checker testing; no fixture files are emitted or claimed as native evidence.
- Negative schema tests rejected missing inventory item, missing route, invalid grade owner, wrong contact face, missing optical row and wrong optical owner. Mocked hash-chain tests rejected skipped chain, wrong state/model and nonzero external status.
- Repeat using `python -B test_source.py --source-zip /path/to/old.zip --geometry-zip /path/to/geometry.zip --staged-driver route_probe_staged.py --validator seal_staged_receipts.py`.

**Current status: SOURCE ONLY / actual native stage receipts pending.** No geometry changes, renders, previous candidate changes, queue status changes, canonical asset admission, or historical route claims.
