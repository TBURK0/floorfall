#!/usr/bin/env bash
set -euo pipefail
set -C
D=/workspace/shared/floorfall_cloud_r12_facade_E3_macro_R1B
cd "$D"
python -B - <<'CHECK'
import hashlib,json,os,stat,shutil
from pathlib import Path
r=Path('/workspace/shared/floorfall_cloud_r12_facade_E3_macro_R1B');base=r.parent
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def verify(p,h,size=None):
 assert p.resolve(strict=True)==p and stat.S_ISREG(os.lstat(p).st_mode) and not p.is_symlink()and sha(p)==h and(size is None or p.stat().st_size==size),p
for p in (r,*r.parents):assert p.resolve(strict=True)==p and stat.S_ISDIR(os.lstat(p).st_mode)and not p.is_symlink()
verify(r/'SOURCE_PLAN.json','59a614752e6bce299f6632fb3fac6d7e7962484e9a6e98cf04acbee849f83af5')
plan=json.loads((r/'SOURCE_PLAN.json').read_text())
verify(r/'macro_actual.py',plan['driver']['sha256'],plan['driver']['bytes'])
verify(r/'independent_decode.py',plan['decoder']['sha256'],plan['decoder']['bytes'])
for n,row in plan['inputs'].items():verify(base/n,row['sha256'],row['bytes'])
for n in plan['planned_outputs']+['E2H_INPUT.blend','E2H_INPUT.blend1','E2H_INPUT.blend@','facade_r12E3_macro.blend1','facade_r12E3_macro.blend2','facade_r12E3_macro.blend@','render_actual.log']:assert not os.path.lexists(r/n),n
old=base/'floorfall_cloud_r12_facade_E2H_R1B'/'facade_r12E2H.blend';row=plan['inputs'][old.relative_to(base).as_posix()]
with old.open('rb')as f,(r/'E2H_INPUT.blend').open('xb')as g:shutil.copyfileobj(f,g,1024*1024);g.flush();os.fsync(g.fileno())
verify(r/'E2H_INPUT.blend',row['sha256'],row['bytes']);verify(old,row['sha256'],row['bytes'])
with open('/proc/meminfo')as f:av=int(next(x for x in f if x.startswith('MemAvailable:')).split()[1])
disk=shutil.disk_usage(r).free;assert av>=6291456 and disk>=8*1024**3,(av,disk)
print('E3_FRESH_GATE MemAvailableKiB',av,'DiskFreeBytes',disk,'EXACT_E2H_INPUT_COPY_SHA',row['sha256'],flush=True)
CHECK
env FLOORFALL_E3_LOG="$D/render_actual.log" /usr/bin/blender -b "$D/E2H_INPUT.blend" -t 4 --python-exit-code 11 --python "$D/macro_actual.py" > "$D/render_actual.log" 2>&1
python -B "$D/independent_decode.py" > "$D/decode.log" 2>&1
