from pathlib import Path
import hashlib,json,sys,types
P=Path(__file__).resolve().parent;OLD=P.parent/'floorfall_cloud_r12_ivy_review';sys.dont_write_bytecode=True;sys.path.insert(0,str(OLD));from host_source import H,prior

def load():
 paths={'R4_FROZEN_GEOMETRY.json':'6e0699986577d4d165ad8d7bc85277fcf984a811854e1a92bda94fd274b6cd4b','R4_SOURCE_PROOF.json':'dbfd8450b814013b6d18847564e30609e8508144ef743380fbd8daf67f44b566','R4_NICHE_CHIPS_EARCLIP.json':'d6ef6dc5d59157dfbd58e1f63eb530fc67d966b05b3b459e8731f98200ca4287','cluster_source.py':'6fd48de2de9461c8251e18fefa51d02e94001b077cfc3dcd7fed4e2cab28149f','niche_source_earclip.py':'3ce8ac95eb4deb66f280b1614d1281095197920e69c648d25f933b96fd1ed88b'}
 for n,h in paths.items():assert H(P/n)==h
 q=json.loads((P/'R4_FROZEN_GEOMETRY.json').read_text());r=json.loads((P/'R4_SOURCE_PROOF.json').read_text());assert r['R3_host_source_proof_unchanged']==json.loads((OLD/'PURE_HOST_PROOF.json').read_text()) and r['same_exact_atlas']==prior['exact_material_dependencies'];out={}
 for k,rows in q.items():
  rec=r['variants'][k];assert len(rows)==rec['mesh_count'] and len({x['name']for x in rows})==len(rows);m=[]
  for x in rows:
   n=x['name'];h=hashlib.sha256(json.dumps([x['vertices'],x['triangles'],x['uv']],separators=(',',':')).encode()).hexdigest();assert h==rec['geometry'][n]['geometry_UV_sha256'] and x['attachment']==rec['attachments'][n]
   if n in prior['variants'][k]['geometry']:assert h==prior['variants'][k]['geometry'][n]['geometry_UV_sha256'] and x['attachment']==prior['variants'][k]['attachments'][n]
   assert len(x['vertices'])==rec['geometry'][n]['vertices'] and len(x['triangles'])==rec['geometry'][n]['triangles'] and (x['role']=='ivy_leaf_atlas')==rec['geometry'][n].get('thin_two_sided_alpha_surface',False)
   m.append(types.SimpleNamespace(name=n,vertices=[tuple(v)for v in x['vertices']],triangles=[tuple(v)for v in x['triangles']],uv=x['uv'],role=x['role'],attachment=x['attachment']))
  out[k]=(m,rec)
 return out,r['R3_host_source_proof_unchanged'],json.loads((P/'R4_NICHE_CHIPS_EARCLIP.json').read_text())
if __name__=='__main__':a,b,c=load();print(sum(len(x[0])for x in a.values()),len(c))
