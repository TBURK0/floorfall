"""R1C actual independent matched controls, projected source masks (not semantic rendered segmentation).
Run only after four genuine images completed. No source/actual output mutation."""
from pathlib import Path
import runpy,json,hashlib,zlib,struct,math
from PIL import Image,ImageDraw
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
R=ROOT/'floorfall_cloud_r12_drainage_connected_wet_R1C_actual_20261226T023619Z_2565ce48-7d35-4a1b-9215-799d1f4fd30a'
E2=ROOT/'floorfall_cloud_r12_facade_E2F';G=ROOT/'floorfall_cloud_r12_facade_E2G';S=ROOT/'floorfall_cloud_r12_drainage_connected_wet_R1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):
 b=p.read_bytes();assert b[:8]==b'\x89PNG\r\n\x1a\n';i=8;n=0;types=[]
 while i<len(b):
  z,t=struct.unpack_from('>I4s',b,i);q=b[i+8:i+8+z];assert len(q)==z and i+12+z<=len(b) and zlib.crc32(q,zlib.crc32(t))&0xffffffff==struct.unpack_from('>I',b,i+8+z)[0]
  if n==0:assert t==b'IHDR' and struct.unpack('>IIBBBBB',q)==(1920,1080,8,2,0,0,0)
  i+=12+z;n+=1;types.append(t)
  if t==b'IEND':break
 assert i==len(b) and types[-1]==b'IEND'and b'IDAT'in types
 with Image.open(p)as im:
  im.load();assert im.mode=='RGB'and im.size==(1920,1080);v=np.array(im,dtype=np.uint8);rgb=hashlib.sha256(v.tobytes()).hexdigest()
 return v.astype(np.int16),{'path':str(p),'sha256':sha(p),'bytes':len(b),'CRC_chunks':n,'decoded_RGB_sha256':rgb,'dimensions':[1920,1080]}
P={'E2G_water':E2/'street_eye.png','E2G_dry':G/'street_eye_dry.png','E2G_damp':G/'street_eye_damp.png'}
P.update({n:R/(n.removeprefix('R1C_')+'.png')for n in ('R1C_street_water','R1C_street_dry','R1C_street_damp','R1C_street_lowpoint')})
data={k:load(v)for k,v in P.items()}
receipt=R/'ACTUAL_RENDER_RECEIPT.json';rec=json.loads(receipt.read_text())
assert rec['state']=='ACTUAL_EXPLORATORY_DRAINAGE_R1C_4_VIEWS_NOT_NATIVE_NOT_AAA' and rec['all_prior_originals_preserved']
stage=R/'ACTUAL_STAGE.json';s=json.loads(stage.read_text());assert sha(stage)==rec['stage_sha256']
assert sha(R/'drainage_R1C.blend')==rec['editable_sha256']==s['editable_sha256'] and sha(R/'E2F_INPUT.blend')==s['original_E2F_sha256']
for n in ('water','dry','damp','lowpoint'):
 k='street_'+n+'.png';a=data['R1C_street_'+n][1];b=rec['frames'][k]
 assert all(a[q]==b[q]for q in ('sha256','bytes','dimensions','decoded_RGB_sha256'))and a['CRC_chunks']==b['png_crc_chunks']
# Exact original R1 geometry pure, no bpy.
assert sha(S/'drainage_source.py')=='4dd634e085975e10cb322535aec584d5d286ced863385c296f255b28ccd18a99'
m=runpy.run_path(str(S/'drainage_source.py'));proof=m['proof']()
assert json.loads(json.dumps(proof))==json.loads((S/'SOURCE_PROOF.json').read_text())
old=runpy.run_path(str(m['OLD']/'wet_street_integration.py'));road,water=m['geometry']()
# True source triangle projection, manually rasterize image-space masks; no proof every pixel
# actually belongs to a visible material. Source ray receipts are separate evidence.
poolmask={p['name']:Image.new('1',(1920,1080))for p in m['POOLS']}
sh=Image.new('1',(1920,1080));shdraw=ImageDraw.Draw(sh)
for tri in water['faces'][:water['top_count']]:
 v=[water['vertices'][i]for i in tri];x,y=[sum(p[k]for p in v)/3 for k in(0,1)]
 name=min(m['POOLS'],key=lambda p:math.dist((x,y),p['center']))['name'];ImageDraw.Draw(poolmask[name]).polygon([tuple(round(t)for t in old['proj'](p))for p in v],fill=1)
for tri in road['faces'][:road['top_count']]:
 v=[road['vertices'][i]for i in tri];w=sum(road['wetness'][i]for i in tri)/3
 if min(p[2]for p in v)>m['WATER_Z']+.0006 and w>=.12:
  shdraw.polygon([tuple(round(t)for t in old['proj'](p))for p in v],fill=1)
masks={k:np.asarray(v,bool)for k,v in poolmask.items()}
allwater=np.logical_or.reduce(list(masks.values()));masks['all_source_projected_water']=allwater;masks['source_projected_damp_shoulder']=np.asarray(sh,bool)&~allwater
rects={'whole':(0,0,1920,1080),'old_wide_core':(1235,998,1320,1030),'old_wider_envelope':(1180,945,1380,1070),'gutter_link':(1160,960,1320,1040),'mirror':(1190,1030,1204,1042),'unchanged_open_sky':(1260,10,1470,65),'retained_sign':(860,480,965,630)}
for n,(x,y,r,b)in rects.items():
 v=np.zeros((1080,1920),bool);v[y:b,x:r]=True;masks[n]=v
def L(a):return np.rint(a@np.array([.299,.587,.114])).astype(np.int16)
def compare(a,b):
 d=np.abs(a-b);return {'mean_abs_RGB':float(d.mean()),'gt16_max_channel_delta_pct':float((d.max(axis=-1)>16).mean()*100),'gt2_max_channel_delta_pct':float((d.max(axis=-1)>2).mean()*100)}
metrics={}
for name,mask in masks.items():
 pix=[data['R1C_street_'+n][0][mask]for n in ('dry','damp','water')];oldpix=data['E2G_water'][0][mask]
 assert len(pix[0])>0
 l=[L(x)for x in pix];metrics[name]={'mask_pixel_count':int(mask.sum()),'dry_damp_water_luma_median':[float(np.median(x))for x in l],'dry_damp_water_luma_max':[int(x.max())for x in l],'dry_damp_water_luma_ge180_px':[int((x>=180).sum())for x in l],'old_E2G_water_luma_median':float(np.median(L(oldpix))),'old_E2G_water_to_R1C_water':compare(oldpix,pix[2]),'R1C_dry_to_damp':compare(*pix[:2]),'R1C_damp_to_water':compare(*pix[1:]),'R1C_dry_to_water':compare(pix[0],pix[2])}
results={'scope':'Independent RG8 CRC/full decode and matched camera differential; masks source projected triangle outlines rasterized rounded, not semantic rendered coverage. Actual side lowpoint separate camera, no direct pixel compare. No native/AAA/art approval.','stage_sha256':sha(stage),'actual_final_sha256':sha(receipt),'frames':{k:v[1]for k,v in data.items()},'actual_source_ray_visibility':s['actual_optical_path_and_geometry']['actual_visible_counts'],'same_camera_metrics':metrics}
(HERE/'NUMERIC_RECEIPT.json').write_text(json.dumps(results,indent=2)+'\n')
for n,m in metrics.items():print(n,m)
