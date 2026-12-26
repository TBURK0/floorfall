"""Source-only plan/launcher authoring. Does NOT start Blender."""
from pathlib import Path
import hashlib,json,sys,os
R=Path(__file__).resolve().parent;BASE=R.parent
def sha(q):
 with q.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def pin(rel,expected=None):
 q=BASE/rel;assert q.resolve(strict=True)==q and q.is_file() and not q.is_symlink(),q
 h=sha(q)
 if expected is not None:assert h==expected,(q,h,expected)
 return {'sha256':h,'bytes':q.stat().st_size}
assert len(sys.argv)==5,'usage: seal_launch_plan.py ADAPTER_REL ADAPTER_SHA ADAPTER_PROOF_REL ADAPTER_PROOF_SHA'
adapter,adapter_sha,adapter_proof,adapter_proof_sha=sys.argv[1:]
paths={
 'floorfall_cloud_r12_facade_E2H_R1B/facade_r12E2H.blend':'e536a54c0415bf6557b6c2ac6693820b323a8f9ba6f97456a29e732a2c16e732',
 'floorfall_cloud_r12_facade_E2H_R1B/ACTUAL_E2H_RECEIPT.json':'cbf3ee11f4cfa5ca6c8d056d1c3847be1bdfce8efc51c92cb6af95a696c183d8',
 'floorfall_cloud_r12_facade_E2H_R1B/PREFLIGHT_ACTUAL.json':'79f30332f22fceaddf1c3c96da579f51a24cb15b24a1a71fe31b915c581691ec',
 'floorfall_cloud_r12_facade_E2H_R1B/retrofit_exact.py':'909a90c3c67a0ec446f948f735a6ec4468a6920f9af20b104305f3ced98f9752',
 'floorfall_cloud_r12_facade_E2H_R1B/SOURCE_PLAN.json':'15e71c69fa754465a2baaff7ee1d246e08f978f47f061ad9e8f423dc0c834a3d',
 'floorfall_cloud_r12_facade_E2F/facade_r12E2F.blend':'9e37075f0a1d1fe2c552ffe329b315d2de936853a3b54aa407f24aa82d620efa',
 'floorfall_cloud_r12_facade_E2F/build_facade_E2F.py':'099c8d18012634c23c7262a952af999ef9391b8911e3991e5a9a3f34f90dae77',
 'floorfall_cloud_r12_facade_E2F/SCAN_BINDING_RECEIPT.json':'7d523d5bf81c63bc921d81f9e79c8eea86cd58a9f1c1cfe54cd7e54aaf61b322',
 'floorfall_cloud_r12_facade_E2F/IVY_BINDING_RECEIPT.json':'f25b25b4526fa7812c521960f961f7c37e2a49bc65e54122c6bf1d50854cf30d',
 'floorfall_cloud_r12_facade_E3_macro_R1/macro_actual.py':'40d157016538ca791a485de3f9261eb66fac09abf9751f74f14262eec7ad316b',
 'floorfall_cloud_r12_facade_E3_macro_R1/SOURCE_PLAN.json':'ac4fdc3286284c97ba9b0ac3042a799458d74fd3bab3d01de655b465a1101598',
 'floorfall_cloud_r12_facade_E3_macro_R1/launch_exact.sh':'6ca12f794dad881cccebaaa7fcaea7481b26d719f78065f9d62870f6a23f8490',
 'floorfall_cloud_r12_facade_E3_macro_R1/INTERRUPTED_KNOWN_EXTERNAL_BVH_COORDINATE_HOLD.json':'aa5c1cad802a3825372ad4be773ea9f500c573969553cb876c5d22044c5a7cf1',
 'floorfall_cloud_r12_facade_E3_macro_R1/render_actual.log':'da4d2d4723ee8baa6e30e3a24a8b8cd1424d3881c34b78f951428d7c1a21f232',
 'floorfall_cloud_r12_facade_E2F/WET_BINDING_RECEIPT.json':'bde801b31303fe76e00c32aea7214201f93636575239323c55992bae5d23a7eb',
 'floorfall_cloud_r12_facade_E2G/ACTUAL_EXPLORATORY_RECEIPT.json':'a53f0eaab88c86f07140b925de0623c2893a57042f7fd55444893d835053bbff',
 'floorfall_cloud_r12_facade_E2G/recover_exact.py':'1e0865834b674430797a10ee845d92876b774f74fdf5de6300d7d13a1616aece',
 'floorfall_cloud_r12_macro_art_peer_dec26/GROUPED_R4_INDEPENDENT_AUDIT.json':'5e741ba57526a4db48f7e0680c2866b8cfd38535b644f6ac2ee769b9ce35362b',
 'floorfall_cloud_r12_macro_art_peer_dec26/GROUPED_R4_INDEPENDENT_SEATS_UV.json':'896402213219c73c57881195b2a7d982883cfa9aa186ad747057a59a1eb6eea8',
 'floorfall_cloud_r12_macro_megablock_source/megablock_r2.py':'7e330e394a0f82b06916bb89c80a090995446cccfe75abdac42bb44981c7ae15',
 'floorfall_cloud_r12_macro_megablock_source/SOURCE_PREFLIGHT_R2.json':'2c3ec28e6f3f7f62ed46c87923c310927c70e5a425db954608c2c66dfcef9767',
 'floorfall_cloud_r12_macro_megablock_source/grouped_macro_mesh_r4.py':'185dfcba9c1cbfccb2de35b51599151eaf86f20e408b481d0a108c719cc0057a',
 'floorfall_cloud_r12_macro_megablock_source/GROUPED_PREFLIGHT_R4.json':'7d94e01cf2d7211492a91fb05a3653b2b0351eaacd5293c1f70da72df7818fe6',
 'floorfall_cloud_r12_macro_projection_peer/INDEPENDENT_PROJECTION_AND_ROUTE_AUDIT.json':'7d5261c7fda0d85e8de7d982c9c6af02000707fa60f9ec9c43d08b2e94679cb9',
 'floorfall_cloud_r12_roof_signature_kits_R1/roof_kits.py':'b1dd4f7b62b6af8854b3b3ca19146ca23f183a4a178b03c1853300387ef99ded',
 'floorfall_cloud_r12_roof_signature_kits_R1/SOURCE_PROOF.json':'928571af287361ff6946b257be00ca2e99d1ef97681c4eb713ca0ec872273618',
 'floorfall_cloud_r12_roof_signature_kits_R1/FROZEN_WORLD.json':'911e283608361bed80641a0d08711316b240f9a1a86365661905b49e2d6d158e',
 'floorfall_cloud_r12_wet_street_E2_adapter_R1B/wet_street_E2_adapter.py':'5a12603d2aa225bcb89b7ef745722f6dd1224915430eba3865010474c918a596',
 'floorfall_cloud_r12_wet_street_E2_adapter_R1B/SOURCE_RECEIPT.json':'e4fb67fdb21fe7c8b3d881170f37d0495a8da5f19aaa9e19be87cfcb53b98732',
 adapter:adapter_sha,adapter_proof:adapter_proof_sha}
# Pin each real prior frame exact bytes from actual final receipts, no output claimed merely filename.
h=json.loads((BASE/'floorfall_cloud_r12_facade_E2H_R1B/ACTUAL_E2H_RECEIPT.json').read_text())
for n,row in h['frames'].items():paths['floorfall_cloud_r12_facade_E2H_R1B/'+n]=row['sha256']
g=json.loads((BASE/'floorfall_cloud_r12_facade_E2G/ACTUAL_EXPLORATORY_RECEIPT.json').read_text())
for n,row in g['frames'].items():paths[Path(row['file']).relative_to(BASE).as_posix()]=row['sha256']
inputs={q:pin(q,v)for q,v in paths.items()}
out=['ACTUAL_MACRO_PREFLIGHT.json','facade_r12E3_macro.blend','ROOF_FIXED.png','ROOF_FIXED.png.frame.json','WHOLE_FIT.png','WHOLE_FIT.png.frame.json','STREET_FIXED.png','STREET_FIXED.png.frame.json','ACTUAL_E3_RECEIPT.json','INDEPENDENT_FRAME_DECODE_RECEIPT.json','decode.log']
driver=pin((R/'macro_actual.py').relative_to(BASE).as_posix());decoder=pin((R/'independent_decode.py').relative_to(BASE).as_posix())
plan={'state':'SOURCE_ONLY_E3_EXACT_E2H_COPY_ADDITIVE_MACRO_NOT_LAUNCHED','inputs':inputs,'driver':driver,'decoder':decoder,'material_adapter':adapter,'material_adapter_proof':adapter_proof,'planned_outputs':out,'actual_slot_requirement':'Root exclusive Blender CPU4 slot; fresh MemAvailable≥6GiB disk free≥8GiB. Do not launch before explicit root grant. No third Blender, no changes to existing model.','scope':'E2H exact saved copy additive macro distinct R1B after interrupted R1; corrected actual BVHTree object-local external roof host parity and actual prior raw image rehash only; no gate waiver. First real broad diagnostic. All existing E2H/E2F/E2G preserved; no R6C mix. Fixed roof first, whole-fit true wider diagnostic second, unchanged fixed street last; no native or AAA acceptance.'}
p=R/'SOURCE_PLAN.json';q=R/'launch_exact.sh'
assert not p.exists() and not q.exists()
with p.open('x')as f:json.dump(plan,f,indent=2);f.flush();os.fsync(f.fileno())
launcher='''#!/usr/bin/env bash
set -euo pipefail
set -C
D=__ROOT__
cd "$D"
python -B - <<'CHECK'
import hashlib,json,os,stat,shutil
from pathlib import Path
r=Path('__ROOT__');base=r.parent
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def verify(p,h,size=None):
 assert p.resolve(strict=True)==p and stat.S_ISREG(os.lstat(p).st_mode) and not p.is_symlink()and sha(p)==h and(size is None or p.stat().st_size==size),p
for p in (r,*r.parents):assert p.resolve(strict=True)==p and stat.S_ISDIR(os.lstat(p).st_mode)and not p.is_symlink()
verify(r/'SOURCE_PLAN.json','__PLAN_HASH__')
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
'''.replace('__ROOT__',str(R)).replace('__PLAN_HASH__',sha(p))
with q.open('x')as f:f.write(launcher);f.flush();os.fsync(f.fileno())
q.chmod(0o755)
print('PLAN_SHA',sha(p),'LAUNCHER_SHA',sha(q),'DRIVER_SHA',driver['sha256'])
