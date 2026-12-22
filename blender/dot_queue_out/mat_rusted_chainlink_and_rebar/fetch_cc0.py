from pathlib import Path
from urllib.request import urlopen,Request
import sys,io,zipfile,re,struct,hashlib
root=Path(sys.argv[1]);url='https://ambientcg.com/get?file=Fence001_2K-PNG.zip'
p=Request(url,headers={'User-Agent':'FloorfallAssetPipeline/1.0 (Floorfall texture acquisition)'})
with urlopen(p,timeout=70) as r:b=r.read(55000000)
assert b[:4]==b'PK\x03\x04' and 15000000<len(b)<30000000,('official ZIP bytes',len(b))
with zipfile.ZipFile(io.BytesIO(b)) as z:
 inp={}
 for ext in z.infolist():
  if not re.fullmatch(r'Fence001_2K-PNG_[A-Za-z0-9]+[.]png',ext.filename):continue
  token=ext.filename.split('_')[-1].split('.')[0].lower()
  if token not in ('color','normalgl','roughness','opacity'):continue
  if ext.file_size>33_000_000 or token in inp:raise ValueError(ext.filename)
  f=z.read(ext)
  if f[:8]!=b'\x89PNG\r\n\x1a\n' or struct.unpack('>II',f[16:24])!=(2048,2048):raise ValueError(ext.filename)
  inp[token]=f
 assert {'color','normalgl','roughness'}<=set(inp),z.namelist()
 for key, data in inp.items():
  with (root/('input_'+key+'.png')).open('xb') as f:f.write(data)
 print('Official archive SHA-256',hashlib.sha256(b).hexdigest(),'source keys',sorted(inp),flush=True)