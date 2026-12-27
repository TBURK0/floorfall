"""Independent non-Blender PNG integrity and prior camera matcher, post natural0."""
from pathlib import Path
import hashlib,json,struct,zlib,sys
from PIL import Image
import numpy as np
sha=lambda p:hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest()
read=lambda p:json.loads(Path(p).read_text())
O=Path(sys.argv[1]).resolve();q=read(O/'RENDER_PLAN.json');G=Path(q['prior_render_dir']);A=O/'ACTUAL_RENDER_ONLY_RECEIPT.json';r=read(A);g=read(G/'ACTUAL_RENDER_ONLY_RECEIPT.json')
assert (O/'actual_natural_exit.txt').read_text().strip()=='0' and r['state']=='ACTUAL_GATEWAY_FRONTAGE_R4_EXCLUSIVE_MATCHED_FOUR_FRAMES_NO_SAVE_NOT_ART' and r['model_and_original_disk_unchanged'] and r['model_sha256']==q['model_sha256']==sha(q['model'])
a={}
for name,v in r['frames'].items():
 p=O/name;old=g['frames'][v['prior_frame_name']];assert v['prior_frame_sha256']==old['sha256'] and v['lens_mm']==old['lens_mm'] and v['max_prior_camera_matrix_abs_delta']==float(np.max(abs(np.array(v['camera_matrix'])-np.array(old['camera_matrix']))))<1e-6
 raw=p.read_bytes();assert raw[:8]==b'\x89PNG\r\n\x1a\n'and raw[24:26]==b'\x08\x02'and struct.unpack('>II',raw[16:24])==(1920,1080)and len(raw)==v['bytes'] and sha(p)==v['sha256'];i=8;k=0
 while i<len(raw):
  n=struct.unpack('>I',raw[i:i+4])[0];assert zlib.crc32(raw[i+4:i+8+n])==struct.unpack('>I',raw[i+8+n:i+12+n])[0];t=raw[i+4:i+8];i+=12+n;k+=1
 assert i==len(raw)and t==b'IEND'and k==v['crc_chunks']
 with Image.open(p)as im:assert im.size==(1920,1080)and im.mode=='RGB';im.load()
 assert read(O/(name+'.frame.json'))==v
 a[name]={'sha256':sha(p),'bytes':len(raw),'CRC_chunks':k,'dimensions':[1920,1080],'mode':'RGB8','Pillow_full_decode':True,'max_prior_camera_matrix_abs_delta':v['max_prior_camera_matrix_abs_delta'],'prior_frame_sha256':old['sha256']}
assert len(a)==4 and set(p.name for p in O.glob('*.png'))==set(a)
p=O/'INDEPENDENT_FRAME_DECODE.json'
with p.open('x')as f:json.dump({'state':'INDEPENDENT_FULL_DECODE_ALL_FOUR_ACTUAL_NATURAL0_UNCHANGED_CANONICAL_NOT_ART','actual_render_receipt_sha256':sha(A),'model_sha256':r['model_sha256'],'frames':a},f,indent=2,sort_keys=True);f.write('\n')
print(sha(p),len(a))
