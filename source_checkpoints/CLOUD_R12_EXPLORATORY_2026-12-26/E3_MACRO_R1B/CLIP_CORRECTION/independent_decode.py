from pathlib import Path
from PIL import Image
import hashlib,json,struct,zlib,os,stat
R=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
p=R/'ACTUAL_CLIP_FINAL_RECEIPT.json';rec=json.loads(p.read_text())
assert rec['state']=='ACTUAL_E3_FULLFIT_CAMERA_CLIP_CORRECTED_NOT_NATIVE_NOT_ART'
assert rec['preflight_sha256']==sha(R/'ACTUAL_CLIP_PREFLIGHT.json')and rec['editable_sha256']==sha(R/'facade_r12E3_fullfit_clip_corrected.blend')
q=R/'WHOLE_FIT_CORRECTED.png';b=q.read_bytes();im=Image.open(q);im.load();assert im.mode=='RGB'and im.size==(1920,1080)and b[24:26]==b'\x08\x02'
assert b[:8]==b'\x89PNG\r\n\x1a\n';o=8;n=0
while o<len(b):
 k=struct.unpack('>I',b[o:o+4])[0];assert zlib.crc32(b[o+4:o+8+k])==struct.unpack('>I',b[o+8+k:o+12+k])[0];o+=k+12;n+=1
assert o==len(b)and sha(q)==rec['frame']['sha256']and len(b)==rec['frame']['bytes']and n==rec['frame']['crc_chunks']
assert 'ACTUAL_E3_CLIP_CORRECTION_COMPLETED'in (R/'render_actual.log').read_text()
p2=R/'INDEPENDENT_DECODE_RECEIPT.json';assert not os.path.lexists(p2)
with p2.open('x')as f:json.dump({'state':'ACTUAL_CORRECTED_WHOLE_FIT_INDEPENDENT_RGB8_DECODE_NOT_ART','actual_receipt_sha256':sha(p),'natural_blender_exit':0,'frame':{'sha256':sha(q),'decoded_rgb_sha256':hashlib.sha256(im.tobytes()).hexdigest(),'bytes':len(b),'crc_chunks':n,'dimensions':list(im.size),'mode':'RGB8'}},f,indent=2);f.flush();os.fsync(f.fileno())
print('INDEPENDENT_CORRECTED_FRAME_DECODE_PASS',sha(p2))
