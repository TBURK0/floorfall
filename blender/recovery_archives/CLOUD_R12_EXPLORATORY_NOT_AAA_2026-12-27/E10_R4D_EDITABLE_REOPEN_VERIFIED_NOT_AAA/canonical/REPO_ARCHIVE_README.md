# E10 R4D independently reopened editable checkpoint (NOT AAA)

Exact model and all actual technical proofs preserved. The final independent art review is **40/70 REJECT**, no AAA/native/Roblox/production admission. Gallery commit 95ae7a5dfe0561e24ff5cf134251390b26adf509, `demo_screenshots/CLOUD_R12_EXPLORATORY_NOT_AAA_2026-12-27/E10_R4D_FOLIAGE_WEATHER`. All three true 1920x1080 OIDN frames are already in that gallery and not duplicated here.

## Reconstruct exact archive

The model ZIP is divided into ordered binary parts under `model/`; use `canonical/REPO_PARTS_MANIFEST.json` to verify each part and concatenate in order. Python example, run from this directory:

```python
import hashlib, json, pathlib, zipfile
m = json.loads(pathlib.Path("canonical/REPO_PARTS_MANIFEST.json").read_text())
with open(m["archive"], "wb") as out:
    for row in m["ordered_parts"]:
        data = pathlib.Path(row["path"]).read_bytes()
        assert len(data) == row["bytes"] and hashlib.sha256(data).hexdigest() == row["sha256"]
        out.write(data)
p = pathlib.Path(m["archive"])
assert p.stat().st_size == m["archive_bytes"] and hashlib.sha256(p.read_bytes()).hexdigest() == m["archive_sha256"]
with zipfile.ZipFile(p) as z:
    assert z.testzip() is None
    z.extractall("E10_R4D_exact")
```

The exact editable Blender model uses 32 external recovered texture-role files; the new R4 weather mask is packed. See `canonical/ACTUAL_REBIND_RECEIPT.json` for exact external names, source byte SHA, dimensions and colorspace. This ZIP preserves model/proof, not a claim that every external file is embedded. To move the model to another machine, resolve and verify the authorized exact texture files and relink a **working copy** only; preserve this immutable original. The missing historical asphalt fissure mask was explicitly replaced with a new source-grounded revision in an earlier recovery; do not claim it is the original.
