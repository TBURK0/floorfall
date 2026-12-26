# Reconstruct the partial validated construction archive
This is an actual Blender model that passed geometry/UV, seats, collision, route, wet and aperture checks. It has not completed final four-view camera validation or art review; not AAA/Roblox-ready.

From this folder, run Python:
```python
import json, hashlib
from pathlib import Path
m = json.loads(Path("MANIFEST.json").read_text())
with open(m["original_archive"], "wb") as out:
    for p in m["parts"]:
        b = Path(p["name"]).read_bytes()
        assert len(b) == p["bytes"] and hashlib.sha256(b).hexdigest() == p["sha256"]
        out.write(b)
assert hashlib.sha256(Path(m["original_archive"]).read_bytes()).hexdigest() == m["sha256"]
```
Original archive also saved separately to private ChatGPT Library. External texture files are not embedded by this checkpoint; use exact source archives recorded in source provenance. This does not change official queue counts.