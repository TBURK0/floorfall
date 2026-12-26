#!/bin/bash
set -euo pipefail
[[ $# == 2 && "$1" =~ ^[a-f0-9]{64}$ && "$2" =~ ^[a-f0-9]{64}$ ]]
export R6C_ACTUAL_STAGE_SHA256=$1 R6C_RENDER_SCRIPT_SHA256=$2
[[ "$(command -v blender)" == /usr/bin/blender ]]
python -B - "$0" <<'PY'
from pathlib import Path
import os,sys,hashlib,json,shutil
P=Path(os.path.abspath(sys.argv[1])).parent;D=P.parent/'floorfall_cloud_r12_ivy_r6c_mixed_stage'
def H(q):
 with q.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def plain(p,exists=True):
 for q in (p,*p.parents):
  if os.path.lexists(q):assert not q.is_symlink()
  else:assert not exists
 return p
r=plain(D/'R6C_ACTUAL_STAGE_RECEIPT.json');assert H(r)==os.environ['R6C_ACTUAL_STAGE_SHA256'];j=json.loads(r.read_text())
assert j['state']=='ACTUAL_R6C_SAVED_COPY_SCOPED_GEOMETRY_MATERIAL_UV_HOST_CLIP_AND_NONHOST_BVH_NOT_NATIVE_NOT_ART'and j['no_render_performed']
assert H(plain(P/'render_exact_context.py'))==os.environ['R6C_RENDER_SCRIPT_SHA256']
s=plain(D/'R6C_ACTUAL_CONTEXT.blend');assert H(s)==j['saved_actual_context_sha256']
for n in ('R6C_EXACT_INPUT.blend','R6C_EXACT_INPUT.blend1','R6C_EXACT_INPUT.blend@','street_context.png','lower_context.png','upper_context.png','street_context.png.frame.json','lower_context.png.frame.json','upper_context.png.frame.json','ACTUAL_CONTEXT_RENDER_RECEIPT.json','render_actual.log'):assert not os.path.lexists(plain(P/n,False))
av=int(next(l.split()[1]for l in open('/proc/meminfo')if l.startswith('MemAvailable:')));disk=shutil.disk_usage(P).free;assert av>=4194304 and disk>=8*1024**3,(av,disk)
with s.open('rb')as a,(P/'R6C_EXACT_INPUT.blend').open('xb')as b:shutil.copyfileobj(a,b);b.flush();os.fsync(b.fileno())
assert H(P/'R6C_EXACT_INPUT.blend')==H(s);print('R6C EXACT ACTUAL-STAGE COPY GUARD',av,disk,flush=True)
PY
cd -- "$(dirname -- "$0")"
set -o noclobber
exec /usr/bin/blender -b "$PWD/R6C_EXACT_INPUT.blend" -t 4 --python-exit-code 41 --python "$PWD/render_exact_context.py" >render_actual.log 2>&1
