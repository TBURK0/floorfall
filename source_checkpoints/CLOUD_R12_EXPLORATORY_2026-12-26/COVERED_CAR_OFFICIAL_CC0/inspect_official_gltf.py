"""Source-only exact glTF/binary audit; no Blender, render, placement, edits to source."""
import hashlib,json,pathlib
import numpy as np
from PIL import Image
r=pathlib.Path(__file__).resolve().parent/'covered_car_official_4k'
rec=json.loads((r/'DOWNLOAD_RECEIPT.json').read_text())
for n,row in rec['files'].items():
 q=r/n;assert q.is_file() and not q.is_symlink()
 d=q.read_bytes();assert len(d)==row['size'] and hashlib.md5(d).hexdigest()==row['md5'] and hashlib.sha256(d).hexdigest()==row['sha256']
p=json.loads((r/'covered_car_4k.gltf').read_text())
bs=[(r/b['uri']).read_bytes()for b in p['buffers']]
assert all(len(b)==s['byteLength']for s,b in zip(p['buffers'],bs))
dt={5123:'<u2',5125:'<u4',5126:'<f4'};ct={'SCALAR':1,'VEC2':2,'VEC3':3}
def acc(i):
 a=p['accessors'][i];v=p['bufferViews'][a['bufferView']];d=np.dtype(dt[a['componentType']]);k=ct[a['type']];off=v.get('byteOffset',0)+a.get('byteOffset',0);st=v.get('byteStride',k*d.itemsize)
 assert off+(a['count']-1)*st+k*d.itemsize<=v.get('byteOffset',0)+v['byteLength']
 A=np.ndarray((a['count'],k),dtype=d,buffer=bs[v['buffer']],offset=off,strides=(st,d.itemsize));assert np.all(np.isfinite(A))
 return A
rows=[];allv=[]
for node in p['nodes']:
 assert not any(k in node for k in ('rotation','scale','matrix','children'))
 m=p['meshes'][node['mesh']];assert len(m['primitives'])==1;pr=m['primitives'][0];a=pr['attributes']
 assert pr.get('mode',4)==4 and {'POSITION','NORMAL','TEXCOORD_0'}<=set(a)
 v=acc(a['POSITION']).astype(float);n=acc(a['NORMAL']).astype(float);u=acc(a['TEXCOORD_0']).astype(float);f=acc(pr['indices']).reshape(-1,3).astype(int)
 assert len(v)==len(n)==len(u) and f.min()>=0 and f.max()<len(v)
 w=v+np.asarray(node.get('translation',[0,0,0]));allv.append(w)
 tri=w[f];uv=u[f];cr=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);double_area=np.linalg.norm(cr,axis=1)
 det=(uv[:,1,0]-uv[:,0,0])*(uv[:,2,1]-uv[:,0,1])-(uv[:,2,0]-uv[:,0,0])*(uv[:,1,1]-uv[:,0,1])
 ln=np.linalg.norm(n,axis=1)
 # Weld for source seam evidence only; exact quantized 1e-6m, no modification.
 _,inv=np.unique(np.round(v*1e6).astype(np.int64),axis=0,return_inverse=True)
 wf=inv[f];ed=np.concatenate((wf[:,[0,1]],wf[:,[1,2]],wf[:,[2,0]]));ed=np.sort(ed,axis=1)
 _,cnt=np.unique(ed,axis=0,return_counts=True)
 rows.append({'node':node['name'],'mesh':m['name'],'role_index':pr['material'],'vertices':len(v),'triangles':len(f),'welded_vertices_1um':len(set(inv)),'edge_open_1um':int(np.sum(cnt==1)),'edge_nonmanifold_1um':int(np.sum(cnt>2)),'degenerate_position_faces':int(np.sum(double_area<=1e-12)),'degenerate_uv_faces':int(np.sum(abs(det)<=1e-12)),'uv_negative_orient_faces':int(np.sum(det<0)),'UV_min':u.min(0).tolist(),'UV_max':u.max(0).tolist(),'normal_length_min_max':[float(ln.min()),float(ln.max())],'bounds_world_Yup':[w.min(0).tolist(),w.max(0).tolist()],'min_double_area_m2':float(double_area.min())})
W=np.concatenate(allv);images={}
for im in p['images']:
 q=r/im['uri'];I=Image.open(q);I.load();assert I.size==(4096,4096);images[im['uri']]={'size':list(I.size),'mode':I.mode,'format':I.format,'decoded_sha256':hashlib.sha256(I.tobytes()).hexdigest()}
# EXR official files inspect header dataWindow/channel type without decoding heavyweight pixels. OpenEXR header format is little-endian.
import struct
for q in sorted((r/'textures').glob('*.exr')):
 d=q.read_bytes();assert d[:4]==b'\x76\x2f\x31\x01';off=8;attrs={}
 while d[off]!=0:
  e=d.index(0,off);name=d[off:e].decode();off=e+1;e=d.index(0,off);typ=d[off:e].decode();off=e+1;ln=struct.unpack_from('<I',d,off)[0];off+=4;attrs[name]=(typ,d[off:off+ln]);off+=ln
 rect=struct.unpack('<iiii',attrs['dataWindow'][1]);sz=[rect[2]-rect[0]+1,rect[3]-rect[1]+1];assert sz==[4096,4096]
 ch=attrs['channels'][1];o=0;channels={}
 while ch[o]:
  e=ch.index(0,o);n=ch[o:e].decode();o=e+1;typ=struct.unpack_from('<i',ch,o)[0];o+=16;channels[n] = {0:'UINT32',1:'HALF16',2:'FLOAT32'}[typ]
 images[str(q.relative_to(r))]={'dimensions':sz,'channels':channels,'format':'OPENEXR header verified, actual decoded later'}
info=json.loads((r/'OFFICIAL_INFO_API.json').read_text())
assert sum(x['triangles']for x in rows)==info['polycount']==12592
out={'state':'OFFICIAL_GLTF_SOURCE_ARRAY_AUDIT_NOT_BLENDER_NOT_ART','download_receipt_sha256':hashlib.sha256((r/'DOWNLOAD_RECEIPT.json').read_bytes()).hexdigest(),'world_Yup_bounds_m':[W.min(0).tolist(),W.max(0).tolist()],'world_Yup_dimensions_m':(W.max(0)-W.min(0)).tolist(),'total_triangles':sum(x['triangles']for x in rows),'source_meshes':rows,'materials':p['materials'],'images':images,'scope':'Actual downloaded glTF arrays, official PBR file header and JPEG full decode. UV-negative orientation not itself defective; source normals/tangent actual runtime and texture/shader verification remain. Cover is evidently cloth-like source mesh; open boundaries may be intentional and require art/seat inspection. No site, branding/visual claims, Blender, native or AAA.'}
q=r/'GLTF_SOURCE_AUDIT.json';assert not q.exists();q.write_text(json.dumps(out,indent=2));print(json.dumps({x:out[x]for x in ['world_Yup_bounds_m','world_Yup_dimensions_m','total_triangles','source_meshes']},indent=2));print('SHA',hashlib.sha256(q.read_bytes()).hexdigest())
