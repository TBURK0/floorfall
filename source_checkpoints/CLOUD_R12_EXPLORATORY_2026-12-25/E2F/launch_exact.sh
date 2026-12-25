#!/usr/bin/env bash
set -euo pipefail
set -C
D=/workspace/shared/floorfall_cloud_r12_facade_E2F
cd "$D"
python -B - <<'CHECK'
import os,stat,hashlib
from pathlib import Path
r=Path('/workspace/shared/floorfall_cloud_r12_facade_E2F');assert r.resolve(strict=True)==r
for q in [r,*r.parents]:assert stat.S_ISDIR(os.lstat(q).st_mode) and not q.is_symlink()
for n,h in [('build_facade_E2F.py','099c8d18012634c23c7262a952af999ef9391b8911e3991e5a9a3f34f90dae77'),('PARENT_SOURCE_PREFLIGHT.json','01b4aa626acf258be9f6881968d6f74280aaea8833c3404d473dba9647640d34'),('SOURCE_PREFLIGHT.json','5be09145921605ec3365443c8c519e5c08242a5e439da9993183828689b7fe3a')]:
 q=r/n;assert stat.S_ISREG(os.lstat(q).st_mode)and not q.is_symlink()and hashlib.sha256(q.read_bytes()).hexdigest()==h
for n in ('COURT_BINDING_RECEIPT.json', 'SKYLINE_BINDING_RECEIPT.json', 'ROOF_BINDING_RECEIPT.json', 'REFUSE_BINDING_RECEIPT.json', 'BRIDGE_BINDING_RECEIPT.json', 'APERTURE_PROFILE_BINDING_RECEIPT.json', 'IVY_BINDING_RECEIPT.json', 'R5_IVY_CONTEXT_HOLD.json', 'SCAN_BINDING_RECEIPT.json', 'WET_BINDING_RECEIPT.json', 'SOURCE_RECEIPT.json', 'STAGE_TIMINGS.json', 'street_eye.png', 'street_eye_dry.png', 'street_eye_damp.png', 'roof_macro.png', 'secondary_court_macro.png', 'facade_r12E2F.blend', 'facade_r12E2F.blend1', 'facade_r12E2F.blend2', 'facade_r12E2F.blend@', 'ACTUAL_EXPLORATORY_RECEIPT.json', 'render_actual.log'):assert not os.path.lexists(r/n),n
with open('/proc/meminfo')as f:av=int(next(x for x in f if x.startswith('MemAvailable:')).split()[1]);assert av>=4194304;print('MemAvailableKiB',av)
CHECK
df -h /workspace
exec env FLOORFALL_E2F_EXCLUSIVE_LOG="$D/render_actual.log" /usr/bin/blender -b -t 4 --python-exit-code 11 --python "$D/build_facade_E2F.py" > "$D/render_actual.log" 2>&1
