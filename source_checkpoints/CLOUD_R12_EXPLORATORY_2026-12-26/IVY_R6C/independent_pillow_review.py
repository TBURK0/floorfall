"""Post-natural Blender exit receipt verification; independent Pillow RGB decode and exact CRC."""
from pathlib import Path
from PIL import Image
import json,hashlib,zlib,struct,os
P=Path(__file__).resolve().parent;D=P.parent/'floorfall_cloud_r12_ivy_r6c_mixed_stage';E=P.parent/'floorfall_cloud_r12_facade_E2F'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
r=P/'ACTUAL_CONTEXT_RENDER_RECEIPT.json';j=json.loads(r.read_text());assert j['state']=='ACTUAL_R6C_THREE_VIEW_DIAGNOSTIC_NOT_NATIVE_NOT_ART' and j['originals_unchanged'] and j['actual_cpu4_samples40'];assert set(j['actual_frames'])=={'street_context.png','lower_context.png','upper_context.png'}
assert sha(D/'R6C_ACTUAL_STAGE_RECEIPT.json')==j['exact_actual_stage_receipt_sha256']=='615eba840f740427bb09220cff6683dae70f5173ba887d7f4620bee3e8e7def5';assert sha(P/'R6C_EXACT_INPUT.blend')==sha(D/'R6C_ACTUAL_CONTEXT.blend')==j['input_model_sha256']=='d08d81c87fc2578e50cb80fb47c6956d60f9d35536eb137369afe5158809a428';assert sha(E/'facade_r12E2F.blend')=='9e37075f0a1d1fe2c552ffe329b315d2de936853a3b54aa407f24aa82d620efa'
out={}
for n,v in j['actual_frames'].items():
 f=P/n;assert f.resolve()==f and f.is_file()and not f.is_symlink();assert json.loads((P/(n+'.frame.json')).read_text())==v;b=f.read_bytes();assert b[:8]==b'\x89PNG\r\n\x1a\n' and b[24:26]==b'\x08\x02';o=8;cnt=0
 while o<len(b):
  k=struct.unpack_from('>I',b,o)[0];assert zlib.crc32(b[o+4:o+8+k])==struct.unpack_from('>I',b,o+8+k)[0];cnt+=1;o+=12+k
 assert o==len(b) and b[-8:-4]==b'IEND' and cnt==v['png_crc_chunks'] and len(b)==v['bytes'] and sha(f)==v['sha256']
 with Image.open(f)as im:
  im.load();assert im.mode=='RGB'and im.size==(1920,1080);rgb=hashlib.sha256(im.tobytes()).hexdigest()
 assert rgb==v['full_decoded_rgb_sha256'];out[n]={'sha256':v['sha256'],'bytes':len(b),'crc_chunks':cnt,'decoded_rgb_sha256':rgb,'resolution':[1920,1080],'mode':'RGB8'}
q=P/'INDEPENDENT_PILLOW_READBACK.json';assert not q.exists()
with q.open('x')as f:json.dump({'state':'INDEPENDENT_THREE_ACTUAL_RGB8_AND_CRC_NOT_ART','actual_receipt_sha256':sha(r),'natural_exit_acknowledged':True,'originals_unchanged':True,'frames':out},f,indent=2);f.flush();os.fsync(f.fileno())
print(sha(q))
