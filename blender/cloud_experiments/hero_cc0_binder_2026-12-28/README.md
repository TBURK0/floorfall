# Hero material binder — source-only experiment

**Not an accepted art pass, game import, or native Blender test.** No third-party bytes downloaded and no Blender process launched by this scout. Branch isolated from main.

## Evidence
- Source `bind_hero_cc0.py`, 20,955 UTF-8 bytes, SHA-256 `fd1609d8b8755df8a19ea26ca1fe4cbc5f599e1658f68c02716296e61099c8ef`.
- Exact source committed at d302c41990bf5557e46627801759e81a68a696e1. Subsequent GitHub fetch compared byte-for-byte with author text.
- Natural exit 0 `python3 -B - --self-test` on the same source. Tests physical meter/stud parity, exact shared coplanar UV boundaries, orientation, diagonal/rotated/horizontal projection, degenerate rejection and material names.
- Source role mapping taken from the current A01 and Kestrel builders, not inferred from generic category names.

## Usage
Create a new output directory separate from prior model. Point raw-root to existing private repo's `blender/interiors/raw` folder. Verify required files exist; the script does not download anything.

```sh
python -B bind_hero_cc0.py --self-test
blender -b --factory-startup --python-exit-code 3 --python bind_hero_cc0.py -- \
  --input A01_Reclaimed_Service_Tenement.blend \
  --output isolated/A01_CC0_R2.blend --raw-root /path/to/blender/interiors/raw \
  --preset a --meters-per-unit 1.0
blender -b --factory-startup --python-exit-code 3 --python bind_hero_cc0.py -- \
  --input Kestrel_Service_Tenement.blend \
  --output isolated/Kestrel_CC0_R2.blend --raw-root /path/to/blender/interiors/raw \
  --preset b --meters-per-unit 0.30
```

A is authored metric; B source says 1 unit = 1 stud. The proposed 0.30 m/stud is existing interiors' 3.33 studs/m convention, not a hidden assumption: pass the actual project scale explicitly. Both produce a new packed blend and hash receipt if successful. Existing output is rejected. Optional `--pins-json` is a complete map of asset IDs to expected role basenames and SHA-256; providing it requires all used hashes to match. `--exclude` takes exact source material names and makes intentionally omitted roles explicit.

## Prior raw asset provenance
Private repo baseline commit 313a34b0f2f6f88d349bc13eeee642cec9521e18, paths `blender/interiors/raw/<id>/meta.json`; all six metadata files verified there. License [Poly Haven CC0](https://polyhaven.com/license). Existing texture importer used four JPEGs named Diffuse.jpg, nor_gl.jpg, Rough.jpg, AO.jpg. Raw image availability and bytes were not checked in this source-only pass.

| Role | Scan | Tile width |
| --- | --- | --- |
| Broad cast wall | [concrete_wall_008](https://polyhaven.com/a/concrete_wall_008) | 2.71m |
| Repair precast | [painted_concrete](https://polyhaven.com/a/painted_concrete) | 2m |
| Dark repair/soot | [dirty_concrete](https://polyhaven.com/a/dirty_concrete) | 3m |
| Oxidized steel | [rusty_metal_sheet](https://polyhaven.com/a/rusty_metal_sheet) | 2m |
| Worn rust | [rusty_metal_02](https://polyhaven.com/a/rusty_metal_02) | 1m |
| Asphalt | [asphalt_02](https://polyhaven.com/a/asphalt_02) | 3m |

## Art and engineering limits
- Geometry and original UV fingerprints are checked before/after; hard-edge planar UV seams intentional. Shader uses explicitly named new world-metric layer, no generated-coordinate object stretch.
- RGB source preserved, AO multiplied only lightly. No global green color adjustment; concrete and metal scans provide material-specific contrast. Actual modeled shutters receive steel rather than double-bumping scan corrugation over existing physical ribs. Asphalt keeps prior procedural wet roughness field multiplied by scan microstructure. Physical puddles remain separate and untouched.
- Glow, paint, glass, plants, cable jacket, paper, dark openings, specific signs, figures, review lights and cameras remain unchanged. The source four-map sets have no recovered metallic map; steel/oxide use documented scalars.
- Need visual close street and roof checks against the exact predecessor and references. Look for scan repetition, narrow chamfer distortions, real broad material hierarchy, directional water streaks, non-uniform contrast, legible entrances and no brick/neon. Do not claim AAA, live texture import, UV packing for Roblox, geometry gameplay testing, or approval before actual tests and image review.
