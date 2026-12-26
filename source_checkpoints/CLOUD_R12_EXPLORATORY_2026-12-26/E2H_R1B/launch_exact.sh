#!/usr/bin/env bash
set -euo pipefail
set -C
D=/workspace/shared/floorfall_cloud_r12_facade_E2H_R1B
cd "$D"
: "${FLOORFALL_E2H_E2G_FINAL_SHA256:?Root must grant after actual E2G five-frame final receipt}"
export FLOORFALL_E2H_E2G_FINAL_SHA256
export FLOORFALL_E2H_PLAN_SHA256=15e71c69fa754465a2baaff7ee1d246e08f978f47f061ad9e8f423dc0c834a3d
python -B - <<'CHECK'
from pathlib import Path
import hashlib,json,stat,os,shutil
r=Path('/workspace/shared/floorfall_cloud_r12_facade_E2H_R1B');root=r.parent;e2=root/'floorfall_cloud_r12_facade_E2F';g=root/'floorfall_cloud_r12_facade_E2G'
for p in(r,e2,g,*r.parents):assert p.resolve(strict=True)==p and stat.S_ISDIR(os.lstat(p).st_mode) and not p.is_symlink(),p
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def verify(p,h,b=None):
 assert p.resolve(strict=True)==p and stat.S_ISREG(os.lstat(p).st_mode) and not p.is_symlink() and sha(p)==h and (b is None or p.stat().st_size==b),p
verify(r/'SOURCE_PLAN.json',os.environ['FLOORFALL_E2H_PLAN_SHA256']);plan=json.loads((r/'SOURCE_PLAN.json').read_text());assert plan['state']=='FROZEN_SOURCE_ONLY_E2H_COPY_ADAPTER_PLAN_HOLD_ACTUAL_NOT_NATIVE_NOT_ART'
for rel,row in plan['inputs'].items():verify(root/rel,row['sha256'],row['bytes'])
h=os.environ['FLOORFALL_E2H_E2G_FINAL_SHA256'];verify(g/'ACTUAL_EXPLORATORY_RECEIPT.json',h);rec=json.loads((g/'ACTUAL_EXPLORATORY_RECEIPT.json').read_text());assert rec['state']=='ACTUAL_FIVE_FRAME_EXPLORATORY_RECOVERY_NOT_NATIVE_NOT_AAA' and rec['prior_original_outputs_preserved'] is True and rec['saved_model_copy_sha256']==plan['inputs']['floorfall_cloud_r12_facade_E2F/facade_r12E2F.blend']['sha256']
assert set(rec['frames'])=={'street_eye.png','street_eye_dry.png','street_eye_damp.png','roof_macro.png','secondary_court_macro.png'}
for n,row in rec['frames'].items():verify((e2 if n=='street_eye.png'else g)/n,row['sha256'],row['bytes'])
verify(g/'RECOVERY_BINDING_RECEIPT.json',rec['binding_sha256'])
for n in plan['planned_outputs']+['E2F_INPUT.blend1','E2F_INPUT.blend@','facade_r12E2H.blend1','facade_r12E2H.blend2','facade_r12E2H.blend@']:assert not os.path.lexists(r/n),n
with open('/proc/meminfo')as f:av=int(next(x for x in f if x.startswith('MemAvailable:')).split()[1]);disk=shutil.disk_usage(r).free
assert av>=4194304 and disk>=8*1024**3,(av,disk)
orig=e2/'facade_r12E2F.blend';dest=r/'E2F_INPUT.blend';row=plan['inputs']['floorfall_cloud_r12_facade_E2F/facade_r12E2F.blend']
with orig.open('rb')as f,dest.open('xb')as out:shutil.copyfileobj(f,out,1024*1024);out.flush();os.fsync(out.fileno())
verify(orig,row['sha256'],row['bytes']);verify(dest,row['sha256'],row['bytes'])
with open('/proc/meminfo')as f:av=int(next(x for x in f if x.startswith('MemAvailable:')).split()[1]);disk=shutil.disk_usage(r).free
assert av>=4194304 and disk>=8*1024**3,(av,disk)
print('E2H_FRESH_GATE MemAvailableKiB',av,'DiskFreeBytes',disk,'EXACT_COPY_SHA',row['sha256'],'E2G_FINAL_SHA',h,flush=True)
CHECK
exec env FLOORFALL_E2H_LOG="$D/render_actual.log" /usr/bin/blender -b "$D/E2F_INPUT.blend" -t 4 --python-exit-code 11 --python "$D/retrofit_exact.py" > "$D/render_actual.log" 2>&1
