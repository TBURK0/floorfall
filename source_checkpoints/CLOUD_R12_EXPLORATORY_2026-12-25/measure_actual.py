"""Read-only PNG evidence; metrics aren't an artistic/AAA verdict."""
import argparse, hashlib, json
from pathlib import Path
from PIL import Image
import numpy as np
p=argparse.ArgumentParser();p.add_argument('files',nargs='+');a=p.parse_args()
rows=[]
for name in a.files:
 f=Path(name); h=hashlib.sha256(f.read_bytes()).hexdigest()
 with Image.open(f) as im:
  im.verify()
 with Image.open(f) as im:
  rgb=np.asarray(im.convert('RGB'),dtype=np.float64); wh=im.size
 y=rgb@np.array([.2126,.7152,.0722]); mx=rgb.max(axis=2); mn=rgb.min(axis=2)
 q=np.percentile(y,[1,5,10,25,50,75,90,95,99]); chroma=mx-mn
 tiles=[]
 for iy in range(3):
  for ix in range(3):
   v=y[iy*y.shape[0]//3:(iy+1)*y.shape[0]//3,ix*y.shape[1]//3:(ix+1)*y.shape[1]//3]
   tiles.append({'tile_xy':[ix,iy],'luma_median':float(np.median(v)),'luma_p95':float(np.percentile(v,95)),'dark_luma_le8_pct':float(100*np.mean(v<=8))})
 rows.append({'path':f.name,'sha256':h,'bytes':f.stat().st_size,'decoded_dimensions':list(wh),'luma_percentiles':dict(zip(['p1','p5','p10','p25','p50','p75','p90','p95','p99'],map(float,q))),'dark_luma_le8_pct':float(100*np.mean(y<=8)),'near_black_all_rgb_le8_pct':float(100*np.mean(mx<=8)),'clipped_any_channel_ge254_pct':float(100*np.mean(mx>=254)),'chroma_gt48_pct':float(100*np.mean(chroma>48)),'adjacent_luma_abs_mean_x':float(np.mean(np.abs(np.diff(y,axis=1)))),'adjacent_luma_abs_mean_y':float(np.mean(np.abs(np.diff(y,axis=0)))),'tiles':tiles})
print(json.dumps({'scope':'Actual decoded PNG measurements only; not matched-camera improvements or visual acceptance.','images':rows},indent=2))
