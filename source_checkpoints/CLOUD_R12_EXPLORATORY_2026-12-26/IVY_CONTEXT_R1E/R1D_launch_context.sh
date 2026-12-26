#!/usr/bin/env bash
set -euo pipefail
# Root passes independently verified exact plan SHA (not derived inside launcher).
[[ $# == 1 && "$1" =~ ^[0-9a-f]{64}$ ]] || exit 44
export IVY_CONTEXT_PLAN_SHA256="$1"
# Lexical script parent; Python validates every ancestor before reading sources or copying.
python -B - "$0" <<'PY'
import os,sys,hashlib,shutil,json,stat
from pathlib import Path
raw=Path(sys.argv[1]);assert '..' not in raw.parts
p=Path(os.path.abspath(raw)).parent

def plain(q,require=True):
 q=Path(q);assert q.is_absolute()and '..' not in q.parts
 for a in reversed([q,*q.parents]):
  if not os.path.lexists(a):assert not require;continue
  assert not a.is_symlink(),a
 if require:assert q.exists()
 return q

def H(q):
 with q.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
plain(p);plan=plain(p/'SOURCE_PLAN.json');assert plan.is_file()and H(plan)==os.environ['IVY_CONTEXT_PLAN_SHA256'];r=json.loads(plan.read_text());assert r['state']=='SOURCE_ONLY_EXACT_E1E_COPY_CONTEXT_R1D'
for rel,row in r['exact_source_inputs'].items():
 q=plain(p.parent/rel);assert q.is_file()and q.stat().st_size==row['bytes']and H(q)==row['sha256']
names=('CONTEXT_R5.blend','STREET_CONTEXT.png','CLOSE_CONTEXT.png','STREET_CONTEXT.png.frame.json','CLOSE_CONTEXT.png.frame.json','ACTUAL_CONTEXT_READBACK.json','ACTUAL_CONTEXT_RECEIPT.json','E1E_INPUT.blend','render_context.log','CONTEXT_R5.blend1','CONTEXT_R5.blend@','E1E_INPUT.blend1','E1E_INPUT.blend@')
assert all(not os.path.lexists(plain(p/n,False))for n in names)
free=int(next(l.split()[1]for l in open('/proc/meminfo')if l.startswith('MemAvailable:')));disk=shutil.disk_usage(p).free;assert free>=4194304 and disk>=4*1024**3,(free,disk)
src=plain(p.parent/'floorfall_cloud_r12_facade_E1E'/'facade_r12E1E.blend');h='aa9df5fe70b27d85e4d7d02ecb7b03dff54397ebec58086920717429a015c489';assert H(src)==h
with src.open('rb')as a, (p/'E1E_INPUT.blend').open('xb')as b:shutil.copyfileobj(a,b);b.flush();os.fsync(b.fileno())
assert H(src)==H(p/'E1E_INPUT.blend')==h
print('EXACT_COPY_CONTEXT_PREFLIGHT',free,disk,flush=True)
PY
cd -- "$(dirname -- "$0")"
set -o noclobber
export IVY_CONTEXT_DIAG=E1E_EXACT_COPY_R1D
exec blender -b "$PWD/E1E_INPUT.blend" -t 4 --python-exit-code 41 --python "$PWD/build_context.py" >render_context.log 2>&1
