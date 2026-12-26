#!/usr/bin/env bash
set -euo pipefail
[[ $# == 1 && "$1" =~ ^[0-9a-f]{64}$ ]] || exit 44
export R6C_GATE_ONLY=EXACT_E2F_COPY_NEW_CONTEXT R6C_STAGE_PLAN_SHA256=$1
python -B - "$0" <<'PY'
from pathlib import Path
import os,sys,hashlib,shutil,json
P=Path(os.path.abspath(sys.argv[1])).parent;ROOT=P.parent
assert '..' not in Path(sys.argv[1]).parts
def H(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def plain(q,exists=True):
 for p in [q,*q.parents]:
  if os.path.lexists(p):assert not p.is_symlink(),p
  else:assert not exists,p
 return q
plan=plain(P/'R6C_STAGE_PLAN.json');assert H(plan)==os.environ['R6C_STAGE_PLAN_SHA256'];d=json.loads(plan.read_text())['exact_files']
for rel,row in d.items():
 assert not Path(rel).is_absolute()and '..' not in Path(rel).parts
 q=plain(ROOT/rel);assert q.is_file() and H(q)==row['sha256']and q.stat().st_size==row['bytes']
for n in ('E2F_EXACT_INPUT.blend','E2F_EXACT_INPUT.blend1','E2F_EXACT_INPUT.blend@','R6C_ACTUAL_CONTEXT.blend','R6C_ACTUAL_CONTEXT.blend1','R6C_ACTUAL_CONTEXT.blend@','R6C_ACTUAL_STAGE_RECEIPT.json','stage_actual.log'):assert not os.path.lexists(plain(P/n,False))
avail=int(next(l.split()[1]for l in open('/proc/meminfo')if l.startswith('MemAvailable:')));disk=shutil.disk_usage(P).free;assert avail>=4194304 and disk>=8*1024**3,(avail,disk)
src=plain(ROOT/'floorfall_cloud_r12_facade_E2F'/'facade_r12E2F.blend')
with src.open('rb')as a,(P/'E2F_EXACT_INPUT.blend').open('xb')as b:shutil.copyfileobj(a,b);b.flush();os.fsync(b.fileno())
assert H(src)==H(P/'E2F_EXACT_INPUT.blend')
print('R6 EXACT COPY STAGE PREFLIGHT',avail,disk,flush=True)
PY
cd -- "$(dirname -- "$0")"
set -o noclobber
exec blender -b "$PWD/E2F_EXACT_INPUT.blend" -t 4 --python-exit-code 41 --python "$PWD/stage_context_r6c.py" >stage_actual.log 2>&1
