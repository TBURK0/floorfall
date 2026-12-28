# R2 binder + byte-verified recovered alternatives

Default four-map source policy remains strict. `--only` explicitly selects exact named material roles instead of requiring all six. `--use-recovered-concrete` is a separate, opt-in prior provider three-map profile; base/normal/roughness are all required, and there is no fabricated AO. It requires `--only`.

## Actual recovery evidence
- Requested original raw families concrete_wall_008, rusty_metal_shutter, asphalt_02 are metadata-only in base repo 313a34b0f2f6f88d349bc13eeee642cec9521e18 and their exact raw texture filenames were absent from inspected v002–v024 recursive snapshot trees. No claim those families were restored.
- Alternative official v017 concrete_wall_005 + concrete_wall_007 recovered from six actual existing repository blobs; 14,088,360 bytes total. Decoded base64, independently SHA-256 checked each against exact prior provider receipt, JPEG SOF 2048×2048. Existing blob aliases are archived at `recovered_v017/` (commit 3384b32e16f8376a72a9d8017613edf060d84d9e), with originals' provider receipts, dimensions metadata, manifest, byte lengths and exact hash pins.
- Primary provider physical tile dimensions: [Concrete Wall005](https://api.polyhaven.com/info/concrete_wall_005) 1.15×1.15m; [Concrete Wall007](https://api.polyhaven.com/info/concrete_wall_007) 2.16×2.16m. [CC0 license](https://polyhaven.com/license).
- No complete local-media bundle or Library copy from this read-only worker. Incomplete transfer test explicitly renamed `TRANSFER_TEST_INCOMPLETE_DO_NOT_USE.part`. Repo alias archive is the durable location; copy exact blobs in a writable environment.
- Asphalt derivative v002 has three PNGs totaling 21,566,385 bytes (not original raw Asphalt02), above this recovery's approximate budget; no asphalt derivative retrieved. Roller-shutter-window model donor uses texture atlas, not interchangeable tileable shutter texture; not retrieved.
- Source R2 SHA-256 `66a2101852627599fb91b592089237723549466e4c61f2d306f21edb6dda506f`; natural exit0 self-test verifies exact allowlist and rejects an unlisted/implicit/mixed selection; metric geometry tests intact. No Blender launch, actual bind, visual pass or engine validation.

## Explicit example R3/4 Blender invocation once source bytes and slot are available

```sh
blender -b --factory-startup --python-exit-code 3 --python bind_hero_cc0_r2.py -- \
 --input A01_Reclaimed_Service_Tenement.blend --output isolated/A01_CC0_R3.blend \
 --raw-root /path/to/recovered_v017 --preset a --meters-per-unit 1.0 \
 --use-recovered-concrete --only '01 Salt-cured cast concrete • streaked'

blender -b --factory-startup --python-exit-code 3 --python bind_hero_cc0_r2.py -- \
 --input Kestrel_Service_Tenement.blend --output isolated/Kestrel_CC0_R3.blend \
 --raw-root /path/to/recovered_v017 --preset b --meters-per-unit 0.30 \
 --use-recovered-concrete --only 'Cement | shuttered spalled grey-green'
```

If source material hierarchy calls for 007 distinct repair texture, add A's exact `'03 Repairs • darker skim coat'` or B's `'Cement | protected soot band'` to each `--only` respectively. Do not apply 007 unnecessarily: prior user rejects horizontal courses that read bricklike. 005 can repeat at physical 1.15 m, so street/roof critique should verify no tiled obvious patch motifs. See prior README for unchanged geometry/UV, practical-light boundary, packed-image verification, and runtime limitations.
