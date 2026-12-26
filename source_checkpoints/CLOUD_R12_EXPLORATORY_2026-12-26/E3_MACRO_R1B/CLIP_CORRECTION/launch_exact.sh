#!/usr/bin/env bash
set -euo pipefail
set -C
D=/workspace/shared/floorfall_cloud_r12_facade_E3_fullfit_clip_R1
cd "$D"
python -B - <<'CHECK'
from pathlib import Path
import hashlib,os,stat,json,shutil
r=Path('/workspace/shared/floorfall_cloud_r12_facade_E3_fullfit_clip_R1');base=r.parent
def h(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check(p,sha,size=None):assert p.resolve(strict=True)==p and stat.S_ISREG(os.lstat(p).st_mode) and not p.is_symlink() and h(p)==sha and(size is None or p.stat().st_size==size),p
check(r/'SOURCE_PLAN.json','8190a00f1b70e28ddfbc97cd7ccd9d4f056e911e8f5d965cfdc3ae9e79e3d2fd');p=json.loads((r/'SOURCE_PLAN.json').read_text())
for n,row in p['inputs'].items():check(base/n,row['sha256'],row['bytes'])
check(r/'correct_fullfit_clip.py',p['driver']['sha256'],p['driver']['bytes']);check(r/'independent_decode.py',p['decoder']['sha256'],p['decoder']['bytes'])
for n in p['planned_outputs']+['E3_INPUT.blend','E3_INPUT.blend1','E3_INPUT.blend@','facade_r12E3_fullfit_clip_corrected.blend1','facade_r12E3_fullfit_clip_corrected.blend2','facade_r12E3_fullfit_clip_corrected.blend@','render_actual.log']:assert not os.path.lexists(r/n),n
a=base/'floorfall_cloud_r12_facade_E3_macro_R1B'/'facade_r12E3_macro.blend';row=p['inputs'][a.relative_to(base).as_posix()]
with a.open('rb')as f,(r/'E3_INPUT.blend').open('xb')as g:shutil.copyfileobj(f,g,1024*1024);g.flush();os.fsync(g.fileno())
check(a,row['sha256'],row['bytes']);check(r/'E3_INPUT.blend',row['sha256'],row['bytes'])
with open('/proc/meminfo')as f:av=int(next(x for x in f if x.startswith('MemAvailable:')).split()[1])
disk=shutil.disk_usage(r).free;assert av>=4718592 and disk>=8*1024**3,(av,disk)
print('E3_CLIP_FRESH_GATE MemAvailableKiB',av,'DiskFreeBytes',disk,'EXACT_INPUT_SHA',row['sha256'],flush=True)
CHECK
env FLOORFALL_E3CLIP_LOG="$D/render_actual.log" /usr/bin/blender -b "$D/E3_INPUT.blend" -t 4 --python-exit-code 11 --python "$D/correct_fullfit_clip.py" > "$D/render_actual.log" 2>&1
python -B "$D/independent_decode.py" > "$D/decode.log" 2>&1
