"""Export only exact source meshes with original R3 geometry/UV SHA from verified system Python, no Blender."""
from pathlib import Path
import hashlib,json,sys
P=Path(__file__).resolve().parent;OLD=P.parent/'floorfall_cloud_r12_ivy_review';sys.dont_write_bytecode=True;sys.path.insert(0,str(OLD));from host_source import verify,H,prior
assert H(OLD/'host_source.py')=='2d463ac5af6eddf0c18296a6ed8e8c4539212adeee3fc6f668cfac966675c69b'

assert H(OLD/'PURE_HOST_PROOF.json')=='7067a14fb77785343ccdca5169359300148ed9e6e6aea7e7c74309786da54045'
variants,source=verify();assert json.loads(json.dumps(source))==json.loads((OLD/'PURE_HOST_PROOF.json').read_text())
rows={}
for k,(meshes,rec)in variants.items():
 mrows=[]
 for m in meshes:
  h=hashlib.sha256(json.dumps([m.vertices,m.triangles,m.uv],separators=(',',':')).encode()).hexdigest();assert h==prior['variants'][k]['geometry'][m.name]['geometry_UV_sha256'];assert json.loads(json.dumps(m.attachment))==prior['variants'][k]['attachments'][m.name]
  mrows.append({'name':m.name,'vertices':m.vertices,'triangles':m.triangles,'uv':m.uv,'role':m.role,'attachment':m.attachment,'geometry_uv_sha256':h})
 assert len(mrows)==61
 rows[k]=mrows
out={'state':'ACTUAL_FROZEN_EXACT_R3_SOURCE_GEOMETRY_ONLY_NOT_NATIVE_NOT_ART','original_R3_receipt_sha256':'c8b74aa1e09e66c208c6c1704a87f9b5ae37e1e2003b472a623aabe734842df8','original_pure_host_proof_sha256':H(OLD/'PURE_HOST_PROOF.json'),'variants':rows}
with (P/'FROZEN_R3_GEOMETRY.json').open('x')as f:json.dump(out,f,separators=(',',':'))
print('EXACT_EXPORT',sum(len(x)for x in rows.values()),H(P/'FROZEN_R3_GEOMETRY.json'))
