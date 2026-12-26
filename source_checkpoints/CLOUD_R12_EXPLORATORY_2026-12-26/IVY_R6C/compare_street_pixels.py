"""Source-projected plant ROIs and matched street pixel comparison. No semantic pixel identity or occlusion claims."""
from pathlib import Path
import numpy as np, json, hashlib
from PIL import Image
R=Path('/workspace/shared');P=Path(__file__).resolve().parent;E=R/'floorfall_cloud_r12_facade_E2F';F=R/'floorfall_cloud_r12_ivy_r6b_mixed_source'/'R6B_FROZEN.json';H=R/'floorfall_cloud_r12_facade_E2H_R1B'/'PREFLIGHT_ACTUAL.json'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(F)=='03e7f00c50e6ae9a3883d986a61ee013bae672d9bed9b4070b5ce227435ed692'
old=E/'street_eye.png';new=P/'street_context.png';assert sha(old)=='3d9cb26f9d7288d97b01ac1dbeb7de9986ae3ece90f2e57bf14ce723096dd870'
receipt=json.loads((P/'street_context.png.frame.json').read_text());assert sha(new)==receipt['sha256'];cam=json.loads(H.read_text())['actual_fixed_camera'];assert np.max(np.abs(np.array(cam['matrix'])-np.array(receipt['matrix'])))<2e-6 and receipt['lens']==cam['lens_mm']==27.
oldim=np.array(Image.open(old).convert('RGB'),dtype=np.int16);newim=np.array(Image.open(new).convert('RGB'),dtype=np.int16);assert oldim.shape==newim.shape==(1080,1920,3)
# Use identical thresholds on full and local crops. Color is not a material/plant segmentation.
def summary(a,b):
 d=np.max(np.abs(a-b),axis=2)
 def gr(v):return float(np.mean((v[:,:,1]-v[:,:,0]>=6)&(v[:,:,1]-v[:,:,2]>=5)&(v[:,:,1]>=25))*100)
 return {'pixels':int(d.size),'old_green_proxy_percent':gr(a),'new_green_proxy_percent':gr(b),'changed_gt2_percent':float(np.mean(d>2)*100),'changed_gt16_percent':float(np.mean(d>16)*100),'mean_max_RGB_abs_diff':float(d.mean())}
inv=np.linalg.inv(np.array(receipt['matrix']));scale=27/36;out={}
for n,P0 in json.loads(F.read_text())['plants'].items():
 v=np.array([z for q in P0 for z in q['vertices']]);q=(inv@np.c_[v,np.ones(len(v))].T).T;assert np.all(q[:,2]<0);x=(.5+scale*q[:,0]/-q[:,2])*1920;y=(.5-scale*1920/1080*q[:,1]/-q[:,2])*1080
 x0=max(0,int(np.floor(x.min()))-3);x1=min(1920,int(np.ceil(x.max()))+4);y0=max(0,int(np.floor(y.min()))-3);y1=min(1080,int(np.ceil(y.max()))+4);assert x0<x1 and y0<y1
 out[n]={'source_projected_world_vertices':len(v),'ROI_xyxy':[x0,y0,x1,y1],**summary(oldim[y0:y1,x0:x1],newim[y0:y1,x0:x1])}
q=P/'STREET_MATCHED_PIXEL_DIAGNOSTIC.json';assert not q.exists();q.write_text(json.dumps({'state':'MATCHED_ACTUAL_RGB_DIAGNOSTIC_NOT_SEMANTIC_NOT_ART_PASS','old_sha256':sha(old),'new_sha256':sha(new),'whole_frame':summary(oldim,newim),'source_projections':out},indent=2));print(sha(q))
