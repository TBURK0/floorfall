"""Independent system-Python Pillow full RGB8 decode, CRC and exact final receipt verification after natural Blender exit."""
from pathlib import Path
import hashlib,json,struct,zlib,os,stat
from PIL import Image
R=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
p=R/'ACTUAL_E3_RECEIPT.json';assert p.is_file()and not p.is_symlink()
rec=json.loads(p.read_text());assert rec['state']=='ACTUAL_E3_THREE_VIEW_EXPLORATORY_NOT_NATIVE_NOT_ART'
assert rec['preflight_sha256']==sha(R/'ACTUAL_MACRO_PREFLIGHT.json')and rec['editable_sha256']==sha(R/'facade_r12E3_macro.blend')
assert 'E3_ACTUAL_THREE_VIEW_COMPLETED'in (R/'render_actual.log').read_text()
assert set(rec['frames'])=={'ROOF_FIXED.png','WHOLE_FIT.png','STREET_FIXED.png'}
out={}
for name,row in rec['frames'].items():
 q=R/name;assert q.resolve()==q and stat.S_ISREG(os.lstat(q).st_mode);b=q.read_bytes();assert b[24:26]==b'\x08\x02'
 im=Image.open(q);im.load();assert im.size==(1920,1080)and im.mode=='RGB'
 o=8;count=0;assert b[:8]==b'\x89PNG\r\n\x1a\n'
 while o<len(b):
  k=struct.unpack('>I',b[o:o+4])[0];assert zlib.crc32(b[o+4:o+8+k])==struct.unpack('>I',b[o+8+k:o+12+k])[0]
  count+=1;o+=k+12
 assert o==len(b)and sha(q)==row['sha256']and count==row['crc_chunks']and len(b)==row['bytes']
 out[name]={'sha256':row['sha256'],'decoded_rgb_sha256':hashlib.sha256(im.tobytes()).hexdigest(),'bytes':len(b),'crc_chunks':count,'dimensions':list(im.size),'mode':'RGB8'}
q=R/'INDEPENDENT_FRAME_DECODE_RECEIPT.json';assert not os.path.lexists(q)
with q.open('x')as f:json.dump({'state':'INDEPENDENT_THREE_ACTUAL_RGB8_FRAME_DECODE_NOT_ART','natural_blender_exit':0,'actual_receipt_sha256':sha(p),'frames':out},f,indent=2);f.flush();os.fsync(f.fileno())
print('INDEPENDENT_RGB8_DECODE_PASS',sha(q))
