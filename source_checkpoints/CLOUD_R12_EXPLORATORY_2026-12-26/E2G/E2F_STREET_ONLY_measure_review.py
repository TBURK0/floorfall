#!/usr/bin/env python3
"""Independent pixel evidence; manual ROI masks, not semantic segmentation."""
import hashlib,json,struct,zlib
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
ROOT=Path('/workspace/shared')
OLD=ROOT/'floorfall_cloud_r12_facade_E1E'; NEW=ROOT/'floorfall_cloud_r12_facade_E2F'
dest=Path(__file__).parent/'MEASURED.json'
def read(p):
 b=p.read_bytes(); assert b[:8]==b'\x89PNG\r\n\x1a\n' ; n=0; i=8; saw=set()
 while i<len(b):
  length,t=struct.unpack_from('>I4s',b,i); q=b[i+8:i+8+length]; assert zlib.crc32(t+q)&0xffffffff==struct.unpack_from('>I',b,i+8+length)[0]
  if t==b'IHDR': assert struct.unpack_from('>IIBB',q)==(1920,1080,8,2)
  i+=12+length;n+=1;saw.add(t)
  if t==b'IEND': break
 assert i==len(b) and {b'IHDR',b'IDAT',b'IEND'}<=saw
 with Image.open(p) as im:
  im.load(); assert im.mode=='RGB'; a=np.array(im,dtype=np.int16)
 return a,dict(path=str(p),sha256=hashlib.sha256(b).hexdigest(),bytes=len(b),crc_chunks=n)
L={}
for tag,p in [('E1E_water',OLD/'street_eye.png'),('E1E_dry',OLD/'street_eye_dry.png'),('E1E_damp',OLD/'street_eye_damp.png'),('E1E_roof',OLD/'roof_macro.png'),('E2F_water',NEW/'street_eye.png')]: L[tag]=read(p)
a,b=L['E1E_water'][0],L['E2F_water'][0]
lum=lambda x: np.rint(x@np.array([.299,.587,.114])).astype(np.int16)
delta=np.abs(a-b).max(axis=2); la,lb=lum(a),lum(b)
rects={'whole':[0,0,1920,1080],'sky_gap_bridge':[1170,155,1500,320],'near_shutter':[260,570,540,840], 'near_sign':[860,480,965,630], 'deep_facade':[1300,440,1450,790], 'left_balcony_edge':[600,255,850,345], 'right_curb_dressing':[1630,890,1840,1040], 'remote_road':[1240,850,1450,920], 'front_road':[1160,940,1530,1080],'new_water_envelope':[1180,945,1380,1070],'old_tiny_water_envelope':[1135,1018,1213,1051],'new_water_core':[1235,998,1320,1030],'unchanged_open_sky':[1260,10,1470,65]}
def metrics(sl):
 aa,bb,dd=la[sl],lb[sl],delta[sl]
 return {'pixels':int(dd.size),'median_E1E_E2F':[float(np.median(aa)),float(np.median(bb))], 'E1E_E2F_luma_le_8_pct':[float((aa<=8).mean()*100),float((bb<=8).mean()*100)], 'any_channel_delta_gt2_pct':float((dd>2).mean()*100),'any_channel_delta_gt16_pct':float((dd>16).mean()*100),'mean_abs_rgb_delta':float(np.abs(a[sl]-b[sl]).mean())}
res={k:dict(rect=rect,**metrics((slice(rect[1],rect[3]),slice(rect[0],rect[2])))) for k,rect in rects.items()}
# Generous manually traced outer puddle boundaries, approximate visual areas only.
polys={'E1E_tiny':[(1138,1040),(1150,1028),(1167,1022),(1182,1021),(1198,1025),(1204,1031),(1202,1037),(1191,1043),(1148,1049),(1140,1046)],
'E2F_wider':[(1184,1048),(1189,1026),(1202,1002),(1217,980),(1237,963),(1260,951),(1280,950),(1300,954),(1320,958),(1340,965),(1358,976),(1371,993),(1376,1007),(1372,1020),(1351,1027),(1324,1036),(1292,1044),(1250,1052),(1213,1059),(1190,1065),(1184,1061)]}
areas={}
for name,p in polys.items():
 m=Image.new('1',(1920,1080)); ImageDraw.Draw(m).polygon(p,fill=1); sel=np.asarray(m)
 v=(la if name.startswith('E1') else lb)[sel]
 areas[name]=dict(polygon=p,approx_px=int(sel.sum()),median=float(np.median(v)),p10=float(np.percentile(v,10)),p90=float(np.percentile(v,90)))
# Sky brightness loss in bridge aperture B: threshold is an indicator, not segmentation.
sl=(slice(155,320),slice(1170,1500));res['sky_gap_bridge']['luma_ge180_pct_before_after']=[float((q[sl]>=180).mean()*100) for q in (la,lb)]
report=dict(scope='actual inputs; no native or AAA claim; ROIs are hand selected and polys approximate; only E2F water actual',files={k:x[1] for k,x in L.items()},rectangles=res,approx_water_masks=areas)
dest.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
