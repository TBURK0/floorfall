# Floorfall recovered exact CC0 source texture archive (2026-12-27)

This is the private deduplicated backup of 27 original, byte-exact 2K texture maps (five concrete/metal/asphalt PBR families, ambientCG ivy atlas, Poly Haven shutter and trashbag textures). The 16 R4C dependencies are included in that same 27-image payload, not duplicated; 31 E10 path bindings point to it. The **historical external asphalt fissure mask remains missing** and is deliberately absent. This archive is not a render, model, native admission, or AAA approval. A new authored fissure mask must be treated as a new revision.

## Restore and verify
```bash
cat archive.part{00..57} > Floorfall_CC0_Exact_27_Texture_Dependency_Bundle_E10_R4C_20261227.zip
sha256sum Floorfall_CC0_Exact_27_Texture_Dependency_Bundle_E10_R4C_20261227.zip
# expected: 75c5fc5aa0f44d4b84af2ffcd9a49a9c9b1d36ec0d2edc5c8d9b1595ee2e525d
unzip -t Floorfall_CC0_Exact_27_Texture_Dependency_Bundle_E10_R4C_20261227.zip
unzip Floorfall_CC0_Exact_27_Texture_Dependency_Bundle_E10_R4C_20261227.zip -d source_textures
python3 source_textures/verify_bundle.py source_textures
```
The archive totals 206,766,777 bytes across 58 numbered chunks (3,600,000 bytes each except last). The outer MANIFEST.json lists each chunk SHA-256/Git SHA1 and each exact image SHA-256, bytes, relative path, source archive/member and CC0 license. The inner MANIFEST.json contains portable path mappings and full provider/source receipts. Relink a separate copy of the model; do not alter the exact archived original model or old filesystem paths.

Providers: [Poly Haven CC0](https://polyhaven.com/license), [ambientCG CC0](https://docs.ambientcg.com/license/). Each official supplier receipt and exact source archive identity are included. See the inner manifest for map roles. No brick, no neon. The private Library copy was downloaded and compared byte-for-byte with the original build.
