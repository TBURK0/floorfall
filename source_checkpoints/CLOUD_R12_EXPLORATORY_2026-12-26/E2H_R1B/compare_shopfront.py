"""Actual matched E2H/R1B vs E2F fixed street convenience audit. No render or file modifications; prints JSON if inputs exist."""
from pathlib import Path
import hashlib,struct,zlib,json,math
import numpy as np
from PIL import Image
B=Path('/workspace/shared');E=B/'floorfall_cloud_r12_facade_E2F';H=B/'floorfall_cloud_r12_facade_E2H_R1B'
def digest(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def decode(p):
 d=p.read_bytes();assert d[:8]==b'\x89PNG\r\n\x1a\n';i=8;count=0;types=[]
 while i<len(d):
  k,t=struct.unpack_from('>I4s',d,i);v=d[i+8:i+8+k];assert i+12+k<=len(d) and zlib.crc32(t+v)&0xffffffff==struct.unpack_from('>I',d,i+8+k)[0];i+=12+k;count+=1;types.append(t)
  if count==1:assert t==b'IHDR'and struct.unpack('>IIBBBBB',v)==(1920,1080,8,2,0,0,0)
  if t==b'IEND':break
 assert i==len(d)and len(types)>2 and types[-1]==b'IEND'and b'IDAT'in types
 im=Image.open(p);im.load();assert im.mode=='RGB'and im.size==(1920,1080);a=np.asarray(im).copy();return a,{'sha256':digest(p),'bytes':len(d),'png_all_CRC_chunks':count,'decoded_RGB_SHA256':hashlib.sha256(a.tobytes()).hexdigest()}
def luma(a):return a@np.array([.299,.587,.114])
def roi(a,b,rect):
 x,y,X,Y=rect;v=a[y:Y,x:X];w=b[y:Y,x:X];u=luma(v);t=luma(w);d=np.max(abs(v.astype(float)-w),axis=-1)
 return {'rect':rect,'median_luma_before_after':[float(np.median(u)),float(np.median(t))],'dark_luma_le_8_pct_before_after':[100*float((u<=8).mean()),100*float((t<=8).mean())],'max_channel_delta_gt2_pct':100*float((d>2).mean()),'max_channel_delta_gt16_pct':100*float((d>16).mean()),'mean_abs_luma_delta':float(abs(t-u).mean())}
def proj(X,Y,Z):
 eye=np.array([-6.85,-3.30,1.67]);f=np.array([2.38,-.2,3.09])-eye;f=f/np.linalg.norm(f);r=np.cross(f,[0,0,1]);r/=np.linalg.norm(r);u=np.cross(r,f);q=np.stack([X,Y,Z],axis=-1)-eye;d=q@f;return 960+q@r/d*27/36*1920,540-q@u/d*27/36*1920
# Compare along physical source shutter across several x positions, bilateral sample bilinear pixel coords.
def projected_slats(a,b):
 x=np.linspace(-3.10,-2.42,49);z=np.linspace(.80,2.28,384);xx,zz=np.meshgrid(x,z);yy=np.full_like(xx,.134);px,py=proj(xx,yy,zz)
 mask=(px>=1)&(px<=1918)&(py>=1)&(py<=1078);rows=mask.all(1);assert rows.sum()>=128
 xx0=np.floor(px[rows]).astype(int);yy0=np.floor(py[rows]).astype(int);u=px[rows]-xx0;v=py[rows]-yy0;zz1=z[rows]
 def sample(im):
  lum=luma(im);vals=(1-u)*(1-v)*lum[yy0,xx0]+u*(1-v)*lum[yy0,xx0+1]+(1-u)*v*lum[yy0+1,xx0]+u*v*lum[yy0+1,xx0+1];s=np.median(vals,axis=1);return s
 out={}
 for tag,im in [('before',a),('after',b)]:
  s=sample(im);base=np.polyval(np.polyfit(zz1,s,3),zz1);d=s-base;win=np.hanning(len(d));freq=np.fft.rfftfreq(len(d),d=float(zz1[1]-zz1[0]));pow=abs(np.fft.rfft(d*win))**2
  oldband=(freq>=8)&(freq<=11);newband=(freq>=14)&(freq<=18);search=(freq>=3)&(freq<=24)
  pk=freq[search][np.argmax(pow[search])]
  out[tag]={'z_sample_range_m':[float(zz1[0]),float(zz1[-1])],'pixels_bounds':[float(px[rows].min()),float(py[rows].min()),float(px[rows].max()),float(py[rows].max())],'frequency_peak_cycles_per_m':float(pk),'old_8_11_band_energy':float(pow[oldband].sum()),'new_14_18_band_energy':float(pow[newband].sum()),'luma_detrended_RMS':float(np.sqrt(np.mean(d*d))),'median_luma':float(np.median(s))}
 return out
if __name__=='__main__':
 a,r=decode(E/'street_eye.png');b,s=decode(H/'STREET_SHOPFRONTS.png');assert r['sha256']=='3d9cb26f9d7288d97b01ac1dbeb7de9986ae3ece90f2e57bf14ce723096dd870'
 print(json.dumps({'state':'ACTUAL_MATCHED_IMAGE_DIAGNOSTIC_ONLY_NOT_NATIVE_NOT_AAA','files':{'before':r,'after':s},'whole':roi(a,b,[0,0,1920,1080]),'near_previous_shutter_ROI':roi(a,b,[260,570,540,840]),'sign_anchor_ROI':roi(a,b,[860,480,965,630]),'far_road_ROI':roi(a,b,[1230,810,1435,920]),'physical_projected_slats':projected_slats(a,b),'scope':'Matched same eye/seed source projection spectral proxy, not actual physical screen visibility proof or art verdict. Full close renders and independent critique required.'},indent=2))
