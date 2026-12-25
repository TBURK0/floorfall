"""Fixed-frame exploratory PNG comparison only; not proof of geometry, optics, or AAA."""
import argparse,hashlib,json
from pathlib import Path
from PIL import Image
import numpy as np
p=argparse.ArgumentParser();p.add_argument('kind',choices=['facade','material']);p.add_argument('a');p.add_argument('b');z=p.parse_args()
def load(n):
 f=Path(n)
 with Image.open(f) as im:im.verify()
 with Image.open(f) as im: rgb=np.array(im.convert('RGB'),np.int16)
 assert rgb.shape==(1080,1920,3),rgb.shape
 return rgb,{'name':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'bytes':f.stat().st_size}
a,aa=load(z.a);b,bb=load(z.b)
Y=np.array([.2126,.7152,.0722]);d=np.max(np.abs(a-b),axis=2)
regions={'full':[0,0,1920,1080]}
if z.kind=='facade': regions.update({'visible_A_stage_end':[1320,285,1560,820],'near_shutter':[120,540,550,995],'near_cable_band':[380,140,1050,275],'far_road':[1180,925,1550,1070],'near_sign':[820,470,972,640],'right_context':[1690,300,1905,900]})
else: regions.update({'upper_concrete':[1130,35,1360,145],'lower_left_concrete':[450,780,745,960],'cabinet_door':[1050,550,1370,725],'cabinet_right_edge':[1420,360,1480,680],'mounts_and_drain':[520,100,670,930],'lower_concrete':[1520,790,1840,1010]})
rows=[]
for k,(x0,y0,x1,y1) in regions.items():
 ar=a[y0:y1,x0:x1];br=b[y0:y1,x0:x1];dr=d[y0:y1,x0:x1]
 def stats(s):
  y=s@Y;return {'luma_median':float(np.median(y)),'luma_std':float(y.std()),'dark_le8_pct':float(np.mean(y<=8)*100),'mean_rgb':list(map(float,s.mean(axis=(0,1))))}
 rows.append({'region':k,'xyxy':[x0,y0,x1,y1],'A':stats(ar),'B':stats(br),'changed_max_rgb_gt_pct':{str(t):float(np.mean(dr>t)*100) for t in [2,8,16,32]},'median_abs_max_rgb_delta':float(np.median(dr))})
out={'scope':'Same pixel coordinates only. Separately verify camera/light settings. Noise, geometry, material and lighting all affect RGB; no causal inference or score.','A':aa,'B':bb,'regions':rows}
if z.kind=='facade':
 sky=np.median(a[300:400,1400:1480],axis=(0,1));out['A_sky_color_proxy']={'A_median_rgb':sky.tolist(),'A_full_pct_within6':float((np.max(np.abs(a-sky),axis=2)<=6).mean()*100),'B_full_pct_within6':float((np.max(np.abs(b-sky),axis=2)<=6).mean()*100),'warning':'Color similarity is not semantic segmentation or proof of world exposure.'}
print(json.dumps(out,indent=2))
