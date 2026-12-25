from pathlib import Path
import json,hashlib,sys,types
P=Path(__file__).resolve().parent;OLD=P.parent/'floorfall_cloud_r12_ivy_review';sys.dont_write_bytecode=True;sys.path.insert(0,str(OLD));from host_source import H,prior

def load():
 for n,h in {'r5_source.py':'a7aa56c1b3a87ad553ba9c24b7aa1d42ad65aa37c7eef52736f7fb83b9e3b61d','R5_FROZEN.json':'caabd18c66e24421bffba031dda8f222cc7378a5cb4fe01616690ef48724252f','R5_PROOF.json':'b2b99085ff002baee2cbe6cd5589c6a45ba8e63461e99bb201d0d32fe13a4875'}.items():assert H(P/n)==h
 q=json.loads((P/'R5_FROZEN.json').read_text());r=json.loads((P/'R5_PROOF.json').read_text());assert r['exact_atlas']==prior['exact_material_dependencies'];out={}
 for k,rows in q['plants'].items():
  rec=r['variants'][k];assert len(rows)==rec['mesh_count'] and len({x['name']for x in rows})==len(rows);m=[]
  for x in rows:
   n=x['name'];h=hashlib.sha256(json.dumps([x['vertices'],x['triangles'],x['uv']],separators=(',',':')).encode()).hexdigest();assert h==rec['geometry'][n]['geometry_UV_sha256'] and x['attachment']==rec['attachments'][n] and len(x['vertices'])==rec['geometry'][n]['vertices'] and len(x['triangles'])==rec['geometry'][n]['triangles'] and (x['role']=='ivy_leaf_atlas')==rec['geometry'][n].get('thin_two_sided_alpha_surface',False)
   m.append(types.SimpleNamespace(name=n,vertices=[tuple(v)for v in x['vertices']],triangles=[tuple(v)for v in x['triangles']],uv=x['uv'],role=x['role'],attachment=x['attachment']))
  out[k]=(m,rec)
 return out,r,q['hosts']
if __name__=='__main__':a,b,c=load();print(sum(len(x[0])for x in a.values()),len(c))
