# Actual E9 final validated editable model + two-view archive
Natural exit0, both real independent imagery and full scene hard controls pass. Local foreground dramatically improved but overall art still rejected. To reconstruct exact ZIP from this directory:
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
Exact ZIP also in private ChatGPT Library. External exact raw texture donors separately retained. No AAA/native/official queue approval.