#!/bin/bash
set -euo pipefail
[[ $# == 2 && "$1" =~ ^[0-9a-f]{64}$ && "$2" =~ ^[0-9a-f]{64}$ ]]
export IVY_PRIOR_SHA256=$1 IVY_RECOVERY_SHA256=$2 IVY_CONTEXT_RECOVERY=R1E_EXACT_SAVED_COPY
python -B - "$0" <<'PY'
import os,sys,hashlib,json,shutil
from pathlib import Path
P=Path(os.path.abspath(sys.argv[1])).parent
assert '..' not in Path(sys.argv[1]).parts
def plain(p,exists=True):
 for q in [p,*p.parents]:
  if os.path.lexists(q):assert not q.is_symlink(),q
  else:assert not exists,q
 return p
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
plain(P)
assert H(plain(P/'PRIOR_INPUTS.json'))==os.environ['IVY_PRIOR_SHA256']
assert H(plain(P/'recover_context.py'))==os.environ['IVY_RECOVERY_SHA256']
d=json.loads((P/'PRIOR_INPUTS.json').read_text())
for rel,row in d.items():
 assert not Path(rel).is_absolute() and '..' not in Path(rel).parts
 q=plain(P.parent/rel);assert q.is_file()and q.stat().st_size==row['bytes']and H(q)==row['sha256']
for n in ['CONTEXT_R5_INPUT.blend','CONTEXT_R5_INPUT.blend1','CONTEXT_R5_INPUT.blend@','CLOSE_CONTEXT.png','CLOSE_CONTEXT.png.frame.json','STREET_CONTEXT.png.frame.json','RECOVERY_READBACK.json','ACTUAL_CONTEXT_RECOVERY_RECEIPT.json','render_recovery.log']:assert not os.path.lexists(plain(P/n,False))
available=int(next(l.split()[1] for l in open('/proc/meminfo') if l.startswith('MemAvailable:')));disk=shutil.disk_usage(P).free;assert available>=4194304 and disk>=8*1024**3,(available,disk)
src=plain(P.parent/'floorfall_cloud_r12_ivy_E1E_context_diagnostic_r1d'/'CONTEXT_R5.blend')
with src.open('rb')as a,(P/'CONTEXT_R5_INPUT.blend').open('xb')as b:shutil.copyfileobj(a,b);b.flush();os.fsync(b.fileno())
assert H(src)==H(P/'CONTEXT_R5_INPUT.blend')
print('EXACT_SAVED_COPY_RECOVERY_PREFLIGHT',available,disk,flush=True)
PY
cd -- "$(dirname -- "$0")"
set -o noclobber
exec blender -b "$PWD/CONTEXT_R5_INPUT.blend" -t 4 --python-exit-code 41 --python "$PWD/recover_context.py" >render_recovery.log 2>&1
