#!/usr/bin/env bash
# Candidate-only E2F immutable copy; no invocation without root grant and E2G final exact receipt.
set -euo pipefail
set -C
D=/workspace/shared/floorfall_cloud_r12_drainage_connected_wet_R1C
cd "$D"
[[ $# == 3 && "$1" == --root-granted-cpu4 ]]
id="$2"; export FLOORFALL_DRAIN_E2G_FINAL_SHA256="$3"
[[ "$id" =~ ^[A-Za-z0-9_-]+$ && "$3" =~ ^[a-f0-9]{64}$ ]]
out="/workspace/shared/floorfall_cloud_r12_drainage_connected_wet_R1C_actual_$id"; [[ ! -e "$out" && ! -L "$out" ]]
[[ "$(command -v blender)" == /usr/bin/blender ]]
visible="$(ps -eo comm= | awk '$1=="blender"{n++} END{print n+0}')"; [[ "$visible" -lt 2 ]]
sha256sum -c SOURCE_SEAL.sha256
python -B - "$out" <<'PY'
import sys,stat,json,os,hashlib,shutil
from pathlib import Path
h=Path('/workspace/shared/floorfall_cloud_r12_drainage_connected_wet_R1C');r=Path(sys.argv[1]);root=h.parent;f=root/'floorfall_cloud_r12_facade_E2F';g=root/'floorfall_cloud_r12_facade_E2G'
for p in (h,f,g,*h.parents):assert p.resolve(strict=True)==p and stat.S_ISDIR(os.lstat(p).st_mode) and not p.is_symlink(),p
assert r.parent==root and r.name.startswith('floorfall_cloud_r12_drainage_connected_wet_R1C_actual_') and not os.path.lexists(r)
def sha(p):
 with p.open('rb')as o:return hashlib.file_digest(o,'sha256').hexdigest()
def verify(p,expected,size=None):
 assert p.resolve(strict=True)==p and stat.S_ISREG(os.lstat(p).st_mode)and not p.is_symlink() and sha(p)==expected and (size is None or p.stat().st_size==size),p
prior=h.with_name('floorfall_cloud_r12_drainage_connected_wet_R1');verify(prior/'drainage_source.py','4dd634e085975e10cb322535aec584d5d286ced863385c296f255b28ccd18a99');verify(prior/'SOURCE_PROOF.json','6d57d2ff0b4204a6c3f317b7de99e3154bd546e4c135684c6e54475ae524fe8f');src=json.loads((prior/'SOURCE_PROOF.json').read_text());r1b=h.with_name('floorfall_cloud_r12_drainage_connected_wet_R1B');verify(r1b/'copy_candidate_adapter.py','8e87ef26049efb34249a26ce2d26fedb17e8937c2cf20526c95295c973d802d9');verify(r1b/'top_uv_source.py','0cf5085845e953636eb7a85fc8a06fcf97f679be67eaf50013b3c1db2cbc6148');verify(r1b/'TOP_UV_PROOF.json','840a84fd8daa12ce61503682e94c58ead98539e76ad255481d8c4416a350488e')
for rel,d in src['pins'].items():verify(root/rel,d)
receipt=g/'ACTUAL_EXPLORATORY_RECEIPT.json';verify(receipt,os.environ['FLOORFALL_DRAIN_E2G_FINAL_SHA256']);j=json.loads(receipt.read_text())
assert j['state']=='ACTUAL_FIVE_FRAME_EXPLORATORY_RECOVERY_NOT_NATIVE_NOT_AAA' and j['prior_original_outputs_preserved']is True and j['saved_model_copy_sha256']==src['pins']['floorfall_cloud_r12_facade_E2F/facade_r12E2F.blend']
assert set(j['frames'])=={'street_eye.png','street_eye_dry.png','street_eye_damp.png','roof_macro.png','secondary_court_macro.png'}
for n,o in j['frames'].items():verify((f if n=='street_eye.png'else g)/n,o['sha256'],o['bytes'])
verify(g/'RECOVERY_BINDING_RECEIPT.json',j['binding_sha256'])
def guards():
 with open('/proc/meminfo')as o:av=int(next(x for x in o if x.startswith('MemAvailable:')).split()[1])
 disk=shutil.disk_usage(h).free
 assert av>=4194304 and disk>=8*1024**3,(av,disk)
 return av,disk
guards();r.mkdir(exist_ok=False);source=f/'facade_r12E2F.blend';dest=r/'E2F_INPUT.blend'
expected=j['saved_model_copy_sha256'];verify(source,expected,51991424)
with source.open('rb')as a,dest.open('xb')as b:shutil.copyfileobj(a,b,1024*1024);b.flush();os.fsync(b.fileno())
verify(source,expected,51991424);verify(dest,expected,51991424)
av,disk=guards();print('DRAINAGE_FRESH_GUARD',av,disk,expected,receipt,flush=True)
PY
exec env FLOORFALL_DRAIN_LOG="$out/render_actual.log" /usr/bin/blender -b "$out/E2F_INPUT.blend" -t 4 --python-exit-code 11 --python "$D/render_candidate.py" -- --candidate "$out" > "$out/render_actual.log" 2>&1
