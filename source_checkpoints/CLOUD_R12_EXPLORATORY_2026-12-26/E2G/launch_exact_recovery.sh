#!/usr/bin/env bash
set -euo pipefail
set -C
D=/workspace/shared/floorfall_cloud_r12_facade_E2G
cd "$D"
python -B - <<'CHECK'
import hashlib, json, os, stat, shutil
from pathlib import Path
r=Path('/workspace/shared/floorfall_cloud_r12_facade_E2G')
o=r.with_name('floorfall_cloud_r12_facade_E2F')
for q in [r,o,*r.parents]:
 assert q.resolve(strict=True)==q and stat.S_ISDIR(os.lstat(q).st_mode) and not q.is_symlink(),q
def sha(q):
 with q.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def verify(q,h,size=None):
 assert q.resolve(strict=True)==q and stat.S_ISREG(os.lstat(q).st_mode) and not q.is_symlink() and sha(q)==h and (size is None or q.stat().st_size==size),q
verify(r/'recover_exact.py','1e0865834b674430797a10ee845d92876b774f74fdf5de6300d7d13a1616aece')
verify(r/'SOURCE_PLAN.json','510845e8f478a4816c478b7062cada9fbf44dd204f5b12fede31046863af55e8')
plan=json.loads((r/'SOURCE_PLAN.json').read_text())
for name,row in plan['prior'].items():verify(o/name,row['sha256'],row['bytes'])
dest='facade_r12E2F_exact_copy.blend'
for name in [dest,dest+'1',dest+'2',dest+'@','render_actual.log','RECOVERY_BINDING_RECEIPT.json','ACTUAL_EXPLORATORY_RECEIPT.json',*plan['remaining']]:assert not os.path.lexists(r/name),name
row=plan['prior']['facade_r12E2F.blend']
with (o/'facade_r12E2F.blend').open('rb') as f, (r/dest).open('xb') as g:
 shutil.copyfileobj(f,g,1024*1024);g.flush();os.fsync(g.fileno())
verify(r/dest,row['sha256'],row['bytes'])
verify(o/'facade_r12E2F.blend',row['sha256'],row['bytes'])
with open('/proc/meminfo')as f:av=int(next(x for x in f if x.startswith('MemAvailable:')).split()[1])
disk=shutil.disk_usage(r).free
assert av>=4194304 and disk>=8*1024**3,(av,disk)
print('E2G_FRESH_GATE MemAvailableKiB',av,'DiskFreeBytes',disk,'EXACT_COPY_SHA',row['sha256'],flush=True)
CHECK
exec env FLOORFALL_E2G_LOG="$D/render_actual.log" /usr/bin/blender -b "$D/facade_r12E2F_exact_copy.blend" -t 4 --python-exit-code 11 --python "$D/recover_exact.py" > "$D/render_actual.log" 2>&1
