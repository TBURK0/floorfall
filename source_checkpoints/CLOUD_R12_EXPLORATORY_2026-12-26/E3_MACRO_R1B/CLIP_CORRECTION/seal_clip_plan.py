"""Seal only source plan + guarded launcher after exact completed E3 files exist. No launch."""
from pathlib import Path
import hashlib,json,os
R=Path(__file__).resolve().parent;B=R.parent;O=B/'floorfall_cloud_r12_facade_E3_macro_R1B'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def pin(q,expect=None):
 q=Path(q);assert q.resolve(strict=True)==q and q.is_file()and not q.is_symlink()
 h=sha(q)
 if expect:assert h==expect,q
 return {'sha256':h,'bytes':q.stat().st_size}
fin=json.loads((O/'ACTUAL_E3_RECEIPT.json').read_text());dec=json.loads((O/'INDEPENDENT_FRAME_DECODE_RECEIPT.json').read_text())
assert fin['state']=='ACTUAL_E3_THREE_VIEW_EXPLORATORY_NOT_NATIVE_NOT_ART' and dec['state']=='INDEPENDENT_THREE_ACTUAL_RGB8_FRAME_DECODE_NOT_ART' and dec['actual_receipt_sha256']==sha(O/'ACTUAL_E3_RECEIPT.json')
assert fin['editable_sha256']=='c35628fb3eb5916b6108d099865f2b7428f3a47c6d8563eb6e6453df37221aed'
assert fin['preflight_sha256']=='3f31b0cd85810c1bcc6ad4e6b972c7a62a3504f3bee29d4038b7dbab1f7016c3'
assert fin['frames']['WHOLE_FIT.png']['sha256']=='ebf7f057ae935c0709804d89b1669630899c47b93eb337f8e93cdf505ea6e04d'
paths={
 O/'facade_r12E3_macro.blend':fin['editable_sha256'],O/'ACTUAL_MACRO_PREFLIGHT.json':fin['preflight_sha256'],O/'ACTUAL_E3_RECEIPT.json':None,O/'INDEPENDENT_FRAME_DECODE_RECEIPT.json':None,
 O/'macro_actual.py':'45787bd6f58c37123dda727fda2b5956c9661a3cbafa6631599398963ea7924c',
 O/'SOURCE_PLAN.json':'59a614752e6bce299f6632fb3fac6d7e7962484e9a6e98cf04acbee849f83af5',
 O/'WHOLE_FIT_CLIP_ARTIFACT_LOCALIZATION_R2.json':'5f65f254d18255bd80f74512f65b50b44cdbac35b1d93a02066dac6f18a5f754',
 B/'floorfall_cloud_r12_facade_E2H_R1B'/'retrofit_exact.py':'909a90c3c67a0ec446f948f735a6ec4468a6920f9af20b104305f3ced98f9752',
 B/'floorfall_cloud_r12_macro_megablock_source'/'GROUPED_PREFLIGHT_R4.json':'7d94e01cf2d7211492a91fb05a3653b2b0351eaacd5293c1f70da72df7818fe6'}
for n,r in fin['frames'].items():paths[O/n]=r['sha256'];paths[O/(n+'.frame.json')]=None
p={'state':'SOURCE_ONLY_E3_EXACT_COPY_CAMERA_CLIP_CORRECTION_NOT_LAUNCHED','inputs':{q.relative_to(B).as_posix():pin(q,h)for q,h in paths.items()},'driver':pin(R/'correct_fullfit_clip.py'),'decoder':pin(R/'independent_decode.py'),'planned_outputs':['ACTUAL_CLIP_PREFLIGHT.json','facade_r12E3_fullfit_clip_corrected.blend','WHOLE_FIT_CORRECTED.png','WHOLE_FIT_CORRECTED.png.frame.json','ACTUAL_CLIP_FINAL_RECEIPT.json','INDEPENDENT_DECODE_RECEIPT.json','decode.log'],'scope':'Distinct exact saved E3 copy, only whole-fit diagnostic camera far clip correction. Preserve original flawed render, all geometry/material/light/world/original cameras. Actual evaluated bounds and actual source part ray localization mandatory. No art/native claim. Root explicit slot; CPU4 fresh ≥4.5GiB mem disk≥8GiB.'}
q=R/'SOURCE_PLAN.json';l=R/'launch_exact.sh';assert not q.exists()and not l.exists()
with q.open('x')as f:json.dump(p,f,indent=2);f.flush();os.fsync(f.fileno())
launcher='''#!/usr/bin/env bash
set -euo pipefail
set -C
D=__R__
cd "$D"
python -B - <<'CHECK'
from pathlib import Path
import hashlib,os,stat,json,shutil
r=Path('__R__');base=r.parent
def h(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check(p,sha,size=None):assert p.resolve(strict=True)==p and stat.S_ISREG(os.lstat(p).st_mode) and not p.is_symlink() and h(p)==sha and(size is None or p.stat().st_size==size),p
check(r/'SOURCE_PLAN.json','__PLAN__');p=json.loads((r/'SOURCE_PLAN.json').read_text())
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
'''.replace('__R__',str(R)).replace('__PLAN__',sha(q))
with l.open('x')as f:f.write(launcher);f.flush();os.fsync(f.fileno())
l.chmod(0o755)
print('PLAN',sha(q),'LAUNCHER',sha(l),'DRIVER',p['driver']['sha256'])
