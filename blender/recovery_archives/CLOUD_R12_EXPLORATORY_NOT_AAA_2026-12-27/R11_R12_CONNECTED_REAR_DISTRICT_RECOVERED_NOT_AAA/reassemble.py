from pathlib import Path
import hashlib,json
H=Path(__file__).resolve().parent
for a in json.loads((H/'manifest.json').read_text())['archives']:
 h=hashlib.sha256();n=0;data=[]
 for p in a['ordered_parts']:
  b=(H/p['path']).read_bytes();assert len(b)==p['bytes']and hashlib.sha256(b).hexdigest()==p['sha256'];g=hashlib.sha1(b'blob '+str(len(b)).encode()+bytes([0])+b).hexdigest();assert g==p['git_blob_sha1'];h.update(b);n+=len(b);data.append(b)
 assert n==a['bytes']and h.hexdigest()==a['sha256']
 with (H/a['assembled_filename']).open('xb')as f:
  for b in data:f.write(b)
 print(a['assembled_filename'],n,h.hexdigest())
