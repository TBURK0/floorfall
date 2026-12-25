"""Read exact system-Python source geometry, no numerical regeneration in Blender runtime.
Each mesh hash, metadata and original source proof verified before creating any Blender mesh.
"""
from pathlib import Path
import hashlib,json,sys,types
P=Path(__file__).resolve().parent;OLD=P.parent/'floorfall_cloud_r12_ivy_review';sys.dont_write_bytecode=True;sys.path.insert(0,str(OLD));from host_source import H,prior

def load_frozen():
 assert H(OLD/'host_source.py')=='2d463ac5af6eddf0c18296a6ed8e8c4539212adeee3fc6f668cfac966675c69b'and H(OLD/'PURE_HOST_PROOF.json')=='7067a14fb77785343ccdca5169359300148ed9e6e6aea7e7c74309786da54045';p=P/'FROZEN_R3_GEOMETRY.json';assert H(p)=='8c2293a576dcf737a9488f1d7e3de7d7f431d9504f73a8c34be8693cfb47cd55';q=json.loads(p.read_text());assert q['state']=='ACTUAL_FROZEN_EXACT_R3_SOURCE_GEOMETRY_ONLY_NOT_NATIVE_NOT_ART'and q['original_R3_receipt_sha256']=='c8b74aa1e09e66c208c6c1704a87f9b5ae37e1e2003b472a623aabe734842df8';assert q['original_pure_host_proof_sha256']==H(OLD/'PURE_HOST_PROOF.json')and set(q['variants'])==set(prior['variants']);out={}
 for k,rows in q['variants'].items():
  rec=prior['variants'][k];assert len(rows)==rec['mesh_count']==61 and len({r['name']for r in rows})==61 and {r['name']for r in rows}==set(rec['geometry']);m=[]
  for r in rows:
   n=r['name'];h=hashlib.sha256(json.dumps([r['vertices'],r['triangles'],r['uv']],separators=(',',':')).encode()).hexdigest();assert h==r['geometry_uv_sha256']==rec['geometry'][n]['geometry_UV_sha256']and r['attachment']==rec['attachments'][n];assert len(r['vertices'])==rec['geometry'][n]['vertices']and len(r['triangles'])==rec['geometry'][n]['triangles'];assert (r['role']=='ivy_leaf_atlas')==rec['geometry'][n].get('thin_two_sided_alpha_surface',False)
   m.append(types.SimpleNamespace(name=n,vertices=[tuple(v)for v in r['vertices']],triangles=[tuple(v)for v in r['triangles']],uv=r['uv'],role=r['role'],attachment=r['attachment']))
  out[k]=(m,rec)
 return out,json.loads((OLD/'PURE_HOST_PROOF.json').read_text())
if __name__=='__main__':a,b=load_frozen();print('FROZEN_LOAD_EXACT',sum(len(x[0])for x in a.values()))
