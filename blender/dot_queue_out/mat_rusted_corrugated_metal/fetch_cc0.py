from pathlib import Path
from urllib.request import urlopen
from concurrent.futures import ThreadPoolExecutor
import sys, struct
p=Path(sys.argv[1])
BASE='https://dl.polyhaven.org/file/ph-assets/Textures/png/2k/rusty_corrugated_iron/rusty_corrugated_iron_'
def download(t):
 u=BASE+t+'_2k.png'
 with urlopen(u,timeout=35) as r:
  b=r.read()
 assert b[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',b[16:24])==(2048,2048),(u,len(b),b[:24])
 with (p/('input_'+t+'.png')).open('xb') as f:f.write(b)
 print(t,len(b),r.url,flush=True)
with ThreadPoolExecutor(max_workers=3) as e:list(e.map(download,['diff','nor_gl','rough']))