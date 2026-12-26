"""Independent actual PNG integrity, matched street controls, manual macro silhouette proxy.
No Blender, no semantic segmentation, no source mutation."""
import json,hashlib,struct,zlib
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
ROOT=Path('/workspace/shared'); HERE=Path(__file__).resolve().parent
E1=ROOT/'floorfall_cloud_r12_facade_E1E';E2=ROOT/'floorfall_cloud_r12_facade_E2F';G=ROOT/'floorfall_cloud_r12_facade_E2G'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):
 b=p.read_bytes();assert b[:8]==b'\x89PNG\r\n\x1a\n';i=8;n=0;saw=[]
 while i<len(b):
  assert i+12<=len(b)
  l,t=struct.unpack_from('>I4s',b,i);q=b[i+8:i+8+l];assert len(q)==l and i+12+l<=len(b)
  assert zlib.crc32(q,zlib.crc32(t))&0xffffffff==struct.unpack_from('>I',b,i+8+l)[0]
  if n==0:assert t==b'IHDR' and struct.unpack('>IIBBBBB',q)==(1920,1080,8,2,0,0,0)
  i+=12+l;n+=1;saw.append(t)
  if t==b'IEND':assert l==0;break
 assert i==len(b)and saw[-1]==b'IEND'and b'IDAT'in saw
 with Image.open(p)as im:
  im.load();assert im.mode=='RGB'and im.size==(1920,1080);v=np.array(im,dtype=np.uint8);rgb=hashlib.sha256(v.tobytes()).hexdigest()
 return v,{'path':str(p),'sha256':sha(p),'bytes':len(b),'dimensions':[1920,1080],'CRC_chunks':n,'RGB_sha256':rgb,'full_PIL_RGB_decode':True}
paths={'E1_water':E1/'street_eye.png','E1_dry':E1/'street_eye_dry.png','E1_damp':E1/'street_eye_damp.png','E1_roof':E1/'roof_macro.png','E2G_water':E2/'street_eye.png','E2G_dry':G/'street_eye_dry.png','E2G_damp':G/'street_eye_damp.png','E2G_roof':G/'roof_macro.png','E2G_full_macro':G/'secondary_court_macro.png'}
data={n:load(p)for n,p in paths.items()};F={k:v[1]for k,v in data.items()}
receipt=G/'ACTUAL_EXPLORATORY_RECEIPT.json';rec=json.loads(receipt.read_text())
assert sha(receipt)=='a53f0eaab88c86f07140b925de0623c2893a57042f7fd55444893d835053bbff'
assert sha(G/'RECOVERY_BINDING_RECEIPT.json')==rec['binding_sha256']=='7567fb4a91bb688f52783d39d5a6f1e61e8eceec070d9f8d44d3c4d41d01b069'
assert sha(G/'facade_r12E2F_exact_copy.blend')==sha(E2/'facade_r12E2F.blend')==rec['saved_model_copy_sha256']=='9e37075f0a1d1fe2c552ffe329b315d2de936853a3b54aa407f24aa82d620efa'
assert rec['prior_original_outputs_preserved'] and rec['state']=='ACTUAL_FIVE_FRAME_EXPLORATORY_RECOVERY_NOT_NATIVE_NOT_AAA'
for n,label in [('street_eye.png','water'),('street_eye_dry.png','dry'),('street_eye_damp.png','damp'),('roof_macro.png','roof'),('secondary_court_macro.png','full_macro')]:
 ev=rec['frames'][n];r=F['E2G_'+label]
 assert ev['file']==r['path']and all(ev[k]==r[k]for k in ('sha256','bytes','dimensions')) and ev['png_crc_chunks']==r['CRC_chunks']
def A(n):return data[n][0].astype(np.int16)
def lum(a):return np.rint(a@np.array([.299,.587,.114])).astype(np.int16)
def compare(a,b):
 d=np.abs(a-b);maxdelta=d.max(axis=2);L,LB=lum(a),lum(b)
 return {'mean_abs_RGB':float(d.mean()),'any_channel_delta_gt2_pct':float((maxdelta>2).mean()*100),'any_channel_delta_gt16_pct':float((maxdelta>16).mean()*100),'luma_median_before_after':[float(np.median(L)),float(np.median(LB))],'luma_max_before_after':[int(L.max()),int(LB.max())],'gray_le8_pct':[float((L<=8).mean()*100),float((LB<=8).mean()*100)]}
rects={'whole':[0,0,1920,1080],'bridge_gap':[1170,155,1500,320],'near_shutter':[260,570,540,840],'near_sign':[860,480,965,630],'unchanged_open_sky':[1260,10,1470,65],'deep_terminal':[1300,440,1450,790],'remote_road':[1240,850,1450,920],'front_road':[1160,940,1530,1080],'wider_water_envelope':[1180,945,1380,1070],'wide_water_core':[1235,998,1320,1030],'owned_middle_mirror_ROI':[1190,1030,1204,1042]}
street={}
for name,p in rects.items():
 x,y,r,b=p;sl=(slice(y,b),slice(x,r))
 d,e,w=[A('E2G_'+q)[sl]for q in ('dry','damp','water')]
 old=A('E1_water')[sl]
 street[name]={'rect':p,'E1_water_to_E2G_water':compare(old,w),'E2G_dry_to_damp':compare(d,e),'E2G_damp_to_water':compare(e,w),'E2G_dry_to_water':compare(d,w),'E2G_luma_ge180_px':[int((lum(i)>=180).sum())for i in(d,e,w)]}
# Hand-traced outer envelope; polygons deliberately span small inaccessible roof slots, include
# projected occupied building silhouette only (excluding exposed asphalt/stage and visible sidewalks).
# At most outer silhouette estimate, not semantic segmentation or actual roof/floor coverage.
base_trace=[(495,678),(590,636),(590,622),(606,613),(605,550),(709,507),(750,531),(753,520),(782,504),(848,514),(885,522),(885,420),(926,399),(952,412),(977,416),(993,414),(994,322),(1043,300),(1074,287),(1135,310),(1170,316),(1171,226),(1205,208),(1232,219),(1248,207),(1247,182),(1297,172),(1318,184),(1352,183),(1354,174),(1403,157),(1444,166),(1448,82),(1496,65),(1550,80),(1510,349),(1494,368),(1481,392),(1450,426),(1411,457),(1375,483),(1302,539),(1295,543),(1275,548),(1270,600),(1226,625),(1200,658),(1160,684),(1128,709),(1091,731),(1061,751),(1033,768),(1010,786),(982,806),(660,976),(577,930),(550,880),(555,859),(530,829)]
# New adjacent actual front bank plus measured skyline equipment and altered bridge silhouette.
new_front=[(720,783),(737,743),(791,708),(847,735),(849,701),(907,675),(963,644),(983,650),(992,647),(1025,649),(1065,664),(1064,623),(1117,598),(1187,631),(1193,672),(1210,691),(1211,711),(1198,863),(1185,884),(962,1079),(773,1079),(731,1014)]
new_sky=[(994,322),(1014,296),(1043,293),(1046,280),(1071,276),(1085,285),(1092,298),(1135,310),(1136,337),(1000,343)]
secondary_trace=[(484,659),(555,625),(558,609),(570,594),(569,551),(658,515),(690,533),(698,529),(731,509),(769,525),(771,517),(784,507),(811,523),(800,448),(839,422),(857,433),(858,415),(879,409),(891,421),(893,355),(920,337),(943,328),(955,316),(972,333),(1009,348),(1011,375),(1049,358),(1048,275),(1074,254),(1110,264),(1117,239),(1155,224),(1198,238),(1201,229),(1239,210),(1276,220),(1287,141),(1334,129),(1371,141),(1331,399),(1315,419),(1271,468),(1212,508),(1151,538),(1142,534),(1143,555),(1073,592),(1066,648),(1056,665),(1062,677),(1057,800),(766,998),(679,940),(668,863),(626,885),(583,843),(555,817),(535,824),(510,801)]
# fixed roof broad staging plane proxy, drawn conservatively; not used to infer street or terrain extent.
stage_fixed=[(0,765),(1457,365),(1857,488),(1170,1079),(172,1079)]
stage_secondary=[(48,748),(1331,399),(1635,488),(856,1079),(313,1079)]
paved_fixed=[(502,924),(731,785),(1067,717),(1302,884),(1075,1079),(633,1079)]
paved_secondary=[(493,856),(686,720),(960,690),(1141,806),(854,1079),(747,1079)]
def mask(polys):
 m=Image.new('1',(1920,1080));draw=ImageDraw.Draw(m)
 for p in polys:draw.polygon(p,fill=1)
 return np.asarray(m,dtype=bool)
masks={'E1_roof':([base_trace],stage_fixed,[]),'E2G_roof':([base_trace,new_front,new_sky],stage_fixed,[paved_fixed]),'E2G_full_macro':([secondary_trace],stage_secondary,[paved_secondary])}
macro={}
for n,(polys,stage,paved)in masks.items():
 b=mask(polys);st=mask([stage]);pa=mask(paved);ys,xs=np.where(b);arch=int(b.sum())
 # Stage estimate excludes manually traced sidewalk/paving; remaining area predominantly sky or visible blank gray ground.
 bare=st&~b&~pa
 macro[n]={'trace_polygons_px':polys,'approx_stage_envelope_polygon_px':stage,'approx_paved_polygon_px':paved,'trace_architecture_px':arch,'trace_architecture_pct':float(b.mean()*100),'trace_nonarchitecture_pct':float((~b).mean()*100),'trace_bbox':[int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)],'trace_bbox_pct':(xs.max()-xs.min()+1)*(ys.max()-ys.min()+1)/(1920*1080)*100,'approx_bare_stage_pixels':int(bare.sum()),'approx_bare_stage_pct':float(bare.mean()*100),'approx_stage_luma_median':float(np.median(lum(A(n))[bare]))}
roofrects={'whole':[0,0,1920,1080],'open_sky':[100,50,800,300],'bare_stage_left':[175,800,410,950],'bare_stage_right':[1510,540,1740,625],'new_bank_roof_area':[888,695,970,743],'new_bay_wall_area':[1080,795,1165,860],'retained_far_blank_back':[1375,325,1420,400],'middle_old_roof_service':[1020,300,1075,326],'retained_near_pale_roof':[715,517,742,537]}
roofmatched={}
for n,p in roofrects.items():
 x,y,r,b=p;sl=(slice(y,b),slice(x,r));roofmatched[n]={'rect':p,**compare(A('E1_roof')[sl],A('E2G_roof')[sl])}
result={'scope':'Actual input files all complete CRC+RGB decoded; E2G five verified final. Manually traced image-space architecture envelope including small silhouette voids, no semantic segmentation, camera-fixed E1/E2 matched; secondary camera differs. No native/AAA approval.','E2G_final_receipt_sha256':sha(receipt),'E2G_binding_sha256':rec['binding_sha256'],'original_exact_saved_blend_sha256':rec['saved_model_copy_sha256'],'frames':F,'matched_street_controls':street,'macro_architecture_trace_proxy':macro,'same_camera_E1_to_E2G_roof':roofmatched}
(HERE/'E2G_FINAL_NUMERIC_RECEIPT.json').write_text(json.dumps(result,indent=2)+'\n')
for k,v in macro.items():print(k,{q:x for q,x in v.items()if q not in ('trace_polygons_px','approx_stage_envelope_polygon_px','approx_paved_polygon_px')})
for k,v in roofmatched.items():print(k,v)
for k in ('whole','wider_water_envelope','owned_middle_mirror_ROI','unchanged_open_sky'):print(k,street[k])
