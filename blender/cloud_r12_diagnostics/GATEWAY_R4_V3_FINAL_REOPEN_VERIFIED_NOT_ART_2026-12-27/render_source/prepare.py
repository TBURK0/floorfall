"""Prepare exclusive render retry exact canonical scene after failed concurrent memory attempt. No launch."""
from pathlib import Path
import json,hashlib,time
H=Path(__file__).resolve().parent;B=H.parent;W=B.parent;REC=W.parent;C=B/'actual_1798352317144277410'
def sha(p):return hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()
def read(p):return json.load(open(p))
def row(p):return {'sha256':sha(p),'bytes':p.stat().st_size}
m=C/'GATEWAY_R4_EDITABLE.blend';assert sha(m)=='f81a3ffaeddc0430e78b9da79e7ba8c3f872b43c5b34bff7520b4932edbe6cd2';assert sha(C/'FINAL_ACTUAL_RECEIPT.json')=='b2dc3ac82623c5397f745864fdcfef1224bdfdeebaeb4535513915790d0f760e';I=C/'INDEPENDENT_REOPEN.json';assert sha(I)=='ac50059c3f760b1ad989bf0fa55723cdaaa0ad8bcbca83dfa05012d295cc820a'
assert (C/'actual_natural_exit.txt').read_text().strip()=='0'and (C/'reopen_natural_exit.txt').read_text().strip()=='0'and (C/'render_only_natural_exit.txt').read_text().strip()=='137'and not list((C/'render_only').glob('*.png'))
assert 'Sample 9/40' in (C/'render_only.log').read_text() and not list((C/'render_only').glob('*.blend'))
p=read(C/'DYNAMIC_PLAN.json');assert sha(C/'DYNAMIC_PLAN.json')=='2c2d881366640ec86cf6fd1c36181cf1d96c229e6753c1e4b395c5bcc8a3f1f9';pins=p['pins'];assert all(row(REC/n)==v for n,v in pins.items())
fs=[H/'prepare.py',H/'render_retry.py',H/'NOTES.md',B/'render_only.py',m,I,C/'FINAL_ACTUAL_RECEIPT.json',C/'ACTUAL_PREFLIGHT.json',C/'DYNAMIC_PLAN.json',C/'actual_natural_exit.txt',C/'reopen_natural_exit.txt',C/'render_only_natural_exit.txt',C/'render_only.log',C/'RENDER_ONLY_FRESH_GUARD.json',C/'REOPEN_FRESH_GUARD.json']
pins.update({str(x.relative_to(REC)):row(x)for x in fs})
O=H/('actual_'+str(time.time_ns()));O.mkdir();P=O/'RENDER_RETRY_PLAN.json';d={'state':'SEALED_GATEWAY_R4_EXCLUSIVE_RENDER_ONLY_RETRY_NOT_LAUNCHED','canonical_actual_dir':str(C),'model':str(m),'model_sha256':sha(m),'reopen_sha256':sha(I),'binary':p['binary'],'binary_sha256':p['binary_sha256'],'out':str(O),'pins':pins,'required_exclusive_blender':True,'minimum_available_RAM_bytes':int(8.5*1024**3),'minimum_free_disk_bytes':8*1024**3,'scope':'Same exact four cameras, 1920x1080 RGB8/40 CPU OIDN, no save or changed scene/geometry, fresh output only. Root exclusive slot grant required.'}
with P.open('x')as f:json.dump(d,f,indent=2,sort_keys=True)
print(P,sha(P),len(pins))
