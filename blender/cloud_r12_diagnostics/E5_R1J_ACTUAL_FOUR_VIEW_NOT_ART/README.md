# Actual E5 final validated four-view Blender archive, NOT AAA
All four genuine renders and actual independent technical receipt passed. Art rejected at 28–33/70; no native/official queue approval. Reconstruct exact ZIP from this directory by reading the manifest:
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
The original exact archive also saved privately in ChatGPT Library. External exact raw texture donors separately archived.