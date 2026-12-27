"""Pure source exact native donor split normal reconstruction, no Blender."""
from pathlib import Path
import hashlib,json,numpy as np
H=Path(__file__).resolve().parent;R=H.parent.parent;S=H.parent/'gateway_salvage_R1_source';p=json.load(open(S/'SALVAGE_PLAN.json'));A=np.load(S/'SALVAGE_ARRAYS.npz');src=R/'materials/raw/Floorfall_Trashbag_PolyHaven_Official2K_CC0_Source'
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
raw=(src/'trashbag.bin').read_bytes();J=json.load(open(src/'trashbag_2k.gltf'))
def ac(i,d,k):
 a=J['accessors'][i];b=J['bufferViews'][a['bufferView']];return np.frombuffer(raw,d,a['count']*k,b['byteOffset']).reshape(-1,k).copy()
v=ac(0,'<f4',3);n=ac(1,'<f4',3);f=ac(3,'<u2',1).reshape(-1,3).astype(np.int32)
v=v[:,[0,2,1]];v[:,1]*=-1;n=n[:,[0,2,1]];n[:,1]*=-1;V,inv=np.unique(v,axis=0,return_inverse=True);F=inv[f]
rot={'WestShutter_TiedA':.35,'WestShutter_TiedB':-.12,'EastShutter_TiedA':.10,'EastShutter_TiedB':-.52,'Dogleg_TiedA':.83,'Terminal_TiedA':.45,'Terminal_TiedB':-.3};scale={'WestShutter_TiedA':.65,'WestShutter_TiedB':.72,'EastShutter_TiedA':.71,'EastShutter_TiedB':.61,'Dogleg_TiedA':1.03,'Terminal_TiedA':.84,'Terminal_TiedB':.64}
out={};proof=[]
for name,q in p['parts'].items():
 if q['role']!='trashbag_cc0':continue
 k=name.removeprefix('SalvageR1_');a0=rot[k];c,s=np.cos(a0),np.sin(a0);M=np.array([[c,s,0],[-s,c,0],[0,0,1.]])
 v1=V.astype(float)*scale[k]@M;v2=A[name+'_V'].astype(float);delta=v2-v1;res=float(np.max(np.abs(delta-delta.mean(0))));assert res<4e-6 and np.array_equal(A[name+'_F'],F)
 N=n.astype(float)@M;N=N/np.linalg.norm(N,axis=1)[:,None];loops=N[f].astype(np.float32);out[name+'_N']=loops
 tri=v2[F];g=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);g/=np.linalg.norm(g,axis=1)[:,None];dn=np.einsum('ijk,ik->ij',loops,g)
 proof.append({'native_corner_normals_opposed_to_geometric_face':int((dn<0).sum()),'native_min_dot_geometric_face':float(dn.min()),'name':name,'proper_rotation_det':float(np.linalg.det(M)),'uniform_scale':scale[k],'position_replay_max_abs_m':res,'source_normals_count':len(n),'split_loop_normals_count':loops.size//3})
assert len(out)==7
np.savez_compressed(H/'DONOR_NORMALS.npz',**out);(H/'DONOR_NORMAL_PROOF.json').write_text(json.dumps({'state':'SOURCE_ONLY_NATIVE_SPLIT_NORMALS_EXACT_ROTATION','donor_glTF_sha256':sha(src/'trashbag_2k.gltf'),'donor_binary_sha256':sha(src/'trashbag.bin'),'source_arrays_sha256':sha(S/'SALVAGE_ARRAYS.npz'),'normal_arrays_sha256':sha(H/'DONOR_NORMALS.npz'),'proof':proof,'scope':'Exact donor source normals proper rotation and normalize, actual Blender encoded split normal readback mandatory. No smooth-averaging replacement or actual claim.'},indent=2)+'\n');print(max(q['position_replay_max_abs_m']for q in proof))
