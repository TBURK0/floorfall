# Installed-runtime diagnostic only — distinct from exact official R16E route plan
The restored exact current input/model and 18 original nonruntime pins were verified. The official 4.3.2 executable SHA-256 `23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4` is not present here. The preinstalled distribution executable `/usr/bin/blender` SHA-256 `0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4` is different. **Never use the diagnostic branch to claim official runtime equivalence or historical route certification.**

Root explicitly authorized only a separate diagnostic plan using the installed runtime, not an official-runtime download. The plan retains all 18 old nonruntime pins and binds the original exact dynamic plan and staged driver as provenance, plus the installed binary identity (21 total). Its actual driver requires native reported version 4.3.2, exact installed binary and all old strict inventory/ray/grade/triangle/optical conditions. Any divergence fails closed. Its phase and validator receipt states explicitly assert `official_runtime_recertified:false`, `historical_route_recertification:false`, and no candidate install/edit/save/render. Missing external image inputs are not restored; structural read-only proof only, never visual QA.

- New plan: `EXACT_INSTALLED_RUNTIME_DIAGNOSTIC_PLAN.json` SHA `97026b011f666e38477bde80d2432bf2a698cecf9710118bb33836366126c0bd`.
- Diagnostic driver: `route_probe_staged_installed_runtime_diagnostic.py` SHA `2c43923374fb3dfc5013818893d3e35f252f1d3109b46184d171edacbccc2898`.
- Diagnostic validator: `seal_staged_receipts_installed_runtime_diagnostic.py` SHA `3dc98798265e0392cd4e1831a7dcb28741ec0a2819b7f018feacd5238d3bbcaf`.
- Diagnostic test: `test_source_installed_runtime_diagnostic.py` SHA `8ad59940049345acfec6ff898eee4fa1c6e2627ccfa23068b4e717e5cf77259a`.
- Actual terminal source test receipt: `PREPARED_INSTALLED_RUNTIME_DIAGNOSTIC_SOURCE_TEST.json`, SHA `9e168962012737af11f84816a34b631215167cb9b73cb647417f0a092186525f`: 21 exact pins verified, original archive hashes/CRCs, all source compiled, comparison of 29 original vs 38 diagnostic AST checks (only four original source/plan/runtime/final location conditions deliberately strengthened/rebound), correct handling of source-only synthetic schema and 12 synthetic negative tests. **No Blender execution at time of receipt.**

## Actual stage launch only after root explicitly grants slot and fresh RAM/disk/process guard
Use unchanged phase/archive protocol from parent README. The installed diagnostic driver sits beside the old exact plan's original route probe; fresh output under that same parent directory, unique diagnostic prefix. Do not put stdout/log file inside fresh output until Blender starts. Example:

```bash
/usr/bin/blender -b "$EXACT_MODEL" -t 2 --python-exit-code 1 -P "$DIAG_DRIVER" -- \
   --plan "$DIAG_PLAN" \
   --plan-sha 97026b011f666e38477bde80d2432bf2a698cecf9710118bb33836366126c0bd \
   --staged-sha 2c43923374fb3dfc5013818893d3e35f252f1d3109b46184d171edacbccc2898 \
   --phase inventory --output "$FRESH_DIAG_OUTPUT"
```
Capture actual external status/natural exit, archive receipt and logs before continuing. Next stage requires exact previous diagnostic receipt SHA(s) and actual external natural0(s). Never mix old official-intended stage receipts with installed-runtime diagnostic stage receipts. All original native tests remain strict; any failed condition remains HOLD, with partial diagnostic evidence only. No model changes, no art or queue admission.
