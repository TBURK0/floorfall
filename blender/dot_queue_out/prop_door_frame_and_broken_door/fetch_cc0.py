from pathlib import Path, PurePosixPath
import io,re,stat,sys,hashlib,zipfile
from urllib.request import urlopen,Request
root=Path(sys.argv[1])
url='https://opengameart.org/sites/default/files/doorsandwindows_fbx_gltf_textures_blend.zip'
req=Request(url,headers={'User-Agent':'FloorfallAssetPipeline/1.0 (Floorfall texture acquisition)'})
with urlopen(req,timeout=55) as r: b=r.read(60000000)
assert b[:4]==b'PK\x03\x04' and len(b)<60000000,('unexpected donor bytes',len(b))
with zipfile.ZipFile(io.BytesIO(b)) as z:
 paths=[]
 for m in z.infolist():
  n=m.filename.replace('\\','/')
  path=PurePosixPath(n)
  assert (not path.is_absolute()) and '..' not in path.parts and not stat.S_ISLNK((m.external_attr >> 16) & 0xFFFF),n
  paths.append((n,m.file_size))
 print('\n'.join('%d %s'%(size,n) for n,size in paths),flush=True)
 with (root/'input_oga_donor.zip').open('xb') as f:f.write(b)
print('Exact ZIP SHA-256',hashlib.sha256(b).hexdigest(),flush=True)