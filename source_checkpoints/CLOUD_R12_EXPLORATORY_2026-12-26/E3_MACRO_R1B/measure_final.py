"""E3 actual final three PNG integrity and fixed street comparison; supplemental clipping holds full-fit.
No Blender or original modifications."""
import json,hashlib,struct,zlib
from pathlib import Path
from PIL import Image
import numpy as np
ROOT=Path('/workspace/shared');HERE=Path(__file__).resolve().parent;E=ROOT/'floorfall_cloud_r12_facade_E3_macro_R1B';G=ROOT/'floorfall_cloud_r12_facade_E2F';H=ROOT/'floorfall_cloud_r12_facade_E2H_R1B'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p):
 d=p.read_bytes();assert d[:8]==b'\x89PNG\r\n\x1a\n';o=8;n=0;types=[]
 while o<len(d):
  k=struct.unpack_from('>I',d,o)[0];t=d[o+4:o+8];v=d[o+8:o+8+k]
  assert len(v)==k and o+12+k<=len(d) and zlib.crc32(v,zlib.crc32(t))&0xffffffff==struct.unpack_from('>I',d,o+8+k)[0]
  if n==0:assert t==b'IHDR' and struct.unpack('>IIBBBBB',v)==(1920,1080,8,2,0,0,0)
  types.append(t);n+=1;o+=12+k
  if t==b'IEND':assert not v;break
 assert o==len(d) and types[-1]==b'IEND' and b'IDAT'in types
 with Image.open(p)as im:
  im.load();assert im.mode=='RGB'and im.size==(1920,1080);v=np.array(im,dtype=np.uint8);rgb=hashlib.sha256(v.tobytes()).hexdigest()
 return v.astype(np.int16),{'sha256':sha(p),'bytes':len(d),'crc_chunks':n,'dimensions':[1920,1080],'decoded_RGB_sha256':rgb,'mode':'RGB8'}
paths={'E2G_water':G/'street_eye.png','E2H_street':H/'STREET_SHOPFRONTS.png','E3_roof':E/'ROOF_FIXED.png','E3_whole_fit_CLIPPED':E/'WHOLE_FIT.png','E3_street':E/'STREET_FIXED.png'}
d={k:load(p)for k,p in paths.items()}
f=E/'ACTUAL_E3_RECEIPT.json';rec=json.loads(f.read_text())
assert rec['state']=='ACTUAL_E3_THREE_VIEW_EXPLORATORY_NOT_NATIVE_NOT_ART' and rec['old_E2H_input_unchanged'] is True
assert rec['preflight_sha256']==sha(E/'ACTUAL_MACRO_PREFLIGHT.json')=='3f31b0cd85810c1bcc6ad4e6b972c7a62a3504f3bee29d4038b7dbab1f7016c3'
assert rec['editable_sha256']==sha(E/'facade_r12E3_macro.blend')
for n,k in (('ROOF_FIXED.png','E3_roof'),('WHOLE_FIT.png','E3_whole_fit_CLIPPED'),('STREET_FIXED.png','E3_street')):
 a=d[k][1];b=rec['frames'][n];assert all(a[j]==b[j]for j in ('sha256','bytes','crc_chunks','dimensions','mode'))
def L(a):return np.rint(a@np.array([.299,.587,.114])).astype(np.int16)
def diff(a,b):
 x=np.abs(a-b);la,lb=L(a),L(b)
 return {'mean_abs_RGB':float(x.mean()),'max_channel_delta_gt2_pct':float((x.max(axis=2)>2).mean()*100),'max_channel_delta_gt16_pct':float((x.max(axis=2)>16).mean()*100),'luma_median_before_after':[float(np.median(la)),float(np.median(lb))],'gray_le8_pct_before_after':[float((la<=8).mean()*100),float((lb<=8).mean()*100)],'luma_ge180_px_before_after':[int((la>=180).sum()),int((lb>=180).sum())]}
rects={'whole':[0,0,1920,1080],'near_shutter':[260,570,540,840],'near_sign':[860,480,965,630],'near_left_awning':[300,300,680,450],'bridge_gap':[1170,155,1500,320],'upper_open_sky':[1260,10,1470,65],'deep_terminal':[1300,440,1450,790],'near_right_shopfront':[1530,625,1740,850],'old_wide_puddle':[1180,945,1380,1070],'old_mirror_close':[1190,1030,1204,1042],'remote_road':[1240,850,1450,920]}
metrics={}
for k,p in rects.items():
 x,y,r,b=p;sl=(slice(y,b),slice(x,r));a,b,c=[d[n][0][sl]for n in ('E2G_water','E2H_street','E3_street')]
 metrics[k]={'rect':p,'E2G_to_E3':diff(a,c),'E2H_to_E3':diff(b,c),'E2G_to_E2H':diff(a,b)}
out={'scope':'Actual E3 final three PNG complete verified integrity only; WHOLE_FIT visible clipping HOLD not complete mass diagnostic. Actual E3 fixed roof and street compare against exact predecessors. No native/AAA/game approval. No Blender.','actual_E3_final_receipt_sha256':sha(f),'actual_E3_preflight_sha256':rec['preflight_sha256'],'actual_E3_editable_sha256':rec['editable_sha256'],'all_frames':{k:{'path':str(paths[k]),**v[1]}for k,v in d.items()},'roof_numeric_receipt_sha256':sha(HERE/'ROOF_NUMERIC_RECEIPT.json'),'clip_diagnostic_sha256':sha(HERE/'WHOLE_FIT_CLIP_DIAGNOSTIC.json'),'fixed_street_ROI':metrics}
(HERE/'E3_FINAL_NUMERIC_RECEIPT.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
