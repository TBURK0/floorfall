from pathlib import Path
import ast,collections,itertools,json,hashlib,numpy as np
H=Path(__file__).resolve().parent;G=H.parent/'far_gateway_R4_structured_source';R=H.parent.parent
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
P=json.load(open(G/'GATEWAY_PLAN.json'));old=P['parts'];A=np.load(G/'GATEWAY_ARRAYS.npz')
parts={};arrays={}
tree=ast.parse((G/'build.py').read_text())
for f in tree.body:
 if isinstance(f,ast.FunctionDef) and f.name in ('prism','box'):
  s=ast.unparse(f).replace('GatewayR4_','SalvageR1_')
  exec(s)
src=R/'materials/raw/Floorfall_Trashbag_PolyHaven_Official2K_CC0_Source'
raw=(src/'trashbag.bin').read_bytes();J=json.load(open(src/'trashbag_2k.gltf'))
def ac(i,d,k):
 a=J['accessors'][i];b=J['bufferViews'][a['bufferView']];return np.frombuffer(raw,d,a['count']*k,b['byteOffset']).reshape(-1,k).copy()
v=ac(0,'<f4',3);uv=ac(2,'<f4',2);f=ac(3,'<u2',1).reshape(-1,3).astype(np.int32)
# Native glTF charts preserved; explicit weld position-identical duplicates but retain per-loop donor UV.
V0=v[:,[0,2,1]].copy();V0[:,1]*=-1
V,inv=np.unique(V0,axis=0,return_inverse=True);F=inv[f];UV=uv[f].copy();UV[:,:,1]=1-UV[:,:,1]
e=collections.Counter(tuple(sorted((int(t[i]),int(t[(i+1)%3]))))for t in F for i in range(3))
print('donor welded edge multiplicity',collections.Counter(e.values()))
def bag(n,center,scale,angle,host):
 t=V.astype(float)*scale;c,s=np.cos(angle),np.sin(angle);t[:,:2]=t[:,:2]@np.array([[c,s],[-s,c]])
 t[:,:2]+=center[:2]-(t[:,:2].min(0)+t[:,:2].max(0))/2;t[:,2]+=center[2]-t[:,2].min();t=t.astype(np.float32)
 N='SalvageR1_'+n;arrays[N+'_V']=t;arrays[N+'_F']=F.copy();arrays[N+'_UV']=UV.copy();parts[N]={'role':'trashbag_cc0','bounds':[t.min(0).tolist(),t.max(0).tolist()],'triangles':len(F),'declared_root_ids':[host],'donor_native_UV':True,'ground_contact':'exact minimum z; contact vertex only, no claim watertight or broad physical seat'}
def bnd(n):return np.array(old['GatewayR4_'+n]['bounds'])
west=bnd('WestPlant_Slab_0p18');east=bnd('EastExchange_Slab_0p18');parcel=bnd('Site_Parcel_WestDogleg');terminal=bnd('TerminalDogleg_Slab_0p18')
# A/B recess dressing occupies ONLY the gap between recessed shutter skin and facade plane. 1.05m historic side walk unchanged.
X=west[1,0];Y=bnd('WestPlant_side_E_43')[1,1];z=west[1,2]
bag('WestShutter_TiedA',[X-.27,Y+.53,z],.65,.35,'WestPlant_Slab_0p18')
bag('WestShutter_TiedB',[X-.28,Y+1.09,z],.72,-.12,'WestPlant_Slab_0p18')
# A discarded cut-off folded steel panel behind the bags at the far end of shutter, real edge folds, no full rectangle.
prism('WestShutter_TornSkin',1,Y+2.1,Y+2.78,[(X-.43,z),(X-.36,z),(X-.17,z+.76),(X-.22,z+.79)],'sheet_worn',['WestPlant_Slab_0p18'])
box('WestShutter_TornSkinFoot',[X-.46,Y+2.06,z],[X-.33,Y+2.81,z+.045],'rust_frame',['WestPlant_Slab_0p18','WestShutter_TornSkin'])
X=east[0,0];Y=bnd('EastExchange_side_W_195')[1,1];z=east[1,2]
bag('EastShutter_TiedA',[X+.27,Y+.42,z],.71,.10,'EastExchange_Slab_0p18')
bag('EastShutter_TiedB',[X+.28,Y+1.00,z],.61,-.52,'EastExchange_Slab_0p18')
# C: west dogleg salvage bay between opposite building end and terminal, leaves full 3.2m road and >1.05m edge offset.
# Root to actual parcel bounds and WestPlant north corner, not a freehand city coordinate.
px=parcel[0,0]+2.25;py=parcel[0,1]+.36;z=parcel[1,2]
def crate(tag,x,y,z,w,d,h,broken):
 host='Site_Parcel_WestDogleg';base=tag+'_Base';box(base,[x,y,z],[x+w,y+d,z+.07],'rust_frame',[host])
 for i,(x0,x1) in enumerate([(x,x+.07),(x+w-.07,x+w)]):
  for j,(y0,y1) in enumerate([(y,y+.07),(y+d-.07,y+d)]):
   hh=h*(.68 if broken and i==0 and j==1 else 1.)
   box(f'{tag}_Post{i}{j}',[x0,y0,z+.07],[x1,y1,z+hh],'rust_frame',[base])
 for k in range(3):
  a=z+.10+k*(h-.13)/3;b=a+.065
  for i,(y0,y1) in enumerate([(y,y+.06),(y+d-.06,y+d)]):
   if broken and i==1 and k==2:continue
   box(f'{tag}_Rail{k}_{i}',[x+.07,y0,a],[x+w-.07,y1,b],'sheet_worn',[base])
  for i,(x0,x1) in enumerate([(x,x+.06),(x+w-.06,x+w)]):
   if broken and i==0 and k==1:continue
   box(f'{tag}_End{k}_{i}',[x0,y+.07,a],[x1,y+d-.07,b],'sheet_rust',[base])
crate('Dogleg_CrateA',px,py,z,.84,.60,.61,True)
crate('Dogleg_CrateB',px+1.01,py+.28,z,.72,.52,.44,False)
bag('Dogleg_TiedA',[px+.38,py+1.08,z],1.03,.83,'Site_Parcel_WestDogleg')
# D: coherent terminal loading refuse group to west of actual door clear width.
p=bnd('Site_Parcel_WestNorth');door=next(q for q in P['openings'] if q['tag']=='TerminalDogleg'and q['side']=='S');x=door['u'][0]-1.41;y=terminal[0,1]-.52;z=p[1,2]
bag('Terminal_TiedA',[x,y,z],.84,.45,'Site_Parcel_WestNorth')
bag('Terminal_TiedB',[x-.48,y-.23,z],.64,-.3,'Site_Parcel_WestNorth')
# Torn panel leaning against terminal wall with grounded base, physically separated from donor bags.
prism('Terminal_WastePanel',0,x+.41,x+.82,[(y-.32,z),(y-.26,z),(y+.10,z+.89),(y+.04,z+.94)],'sheet_rust',['Site_Parcel_WestNorth'])
# Sparse triangular rooted moss chips (small source cast wedge clusters along discarded material, not random all-over clutter).
for i in range(5):
 xx=px+.12+i*.135;yy=py+1.65+(i%2)*.04
 prism('Dogleg_Moss'+str(i),2,z,z+.028,[(xx,yy),(xx+.085,yy+.017),(xx+.04,yy+.11)],'moss_dark',['Site_Parcel_WestDogleg'])
# Open-ended rolled duct offcut: real wall thickness and inner bore, short flattened ribbed shell.
def duct(n,cx,cy,z,L,r,t):
 N=12;ang=np.arange(N)*2*np.pi/N+np.pi/12;R=np.array([np.cos(ang),np.sin(ang)]).T
 C=np.array([cx,z-r*R[:,1].min()]);rings=[]
 for yy in [cy,cy+L]:
  for rr in [r,r-t]:
   Q=R*rr+C;rings.extend([[a,yy,b]for a,b in Q])
 V=np.array(rings,np.float32);F=[];UV=[]
 for i in range(N):
  j=(i+1)%N
  for q in [[i,j,2*N+j,2*N+i],[N+j,N+i,3*N+i,3*N+j],[j,i,N+i,N+j],[2*N+i,2*N+j,3*N+j,3*N+i]]:
   F += [[q[0],q[1],q[2]],[q[0],q[2],q[3]]]
 F=np.array(F,np.int32);T=V[F].astype(float)
 if np.einsum('ij,ij->i',T[:,0],np.cross(T[:,1],T[:,2])).sum()<0:F=F[:,::-1].copy();T=V[F].astype(float)
 for i in range(0,len(F),2):
  a=T[i,1]-T[i,0];a/=np.linalg.norm(a);b=np.cross(np.cross(a,T[i,2]-T[i,0]),a);b/=np.linalg.norm(b)
  for j in (i,i+1):
   if (i//2)%4 in (2,3):
    UV.append((T[j][:,[0,2]]-C)/2*np.array([1,1 if (i//2)%4==2 else -1]))
   else:UV.append(np.column_stack([(T[j]-T[i,0])@a,(T[j]-T[i,0])@b])/2)
 N='SalvageR1_'+n;arrays[N+'_V']=V;arrays[N+'_F']=F;arrays[N+'_UV']=np.array(UV,np.float32);parts[N]={'role':'sheet_rust','bounds':[V.min(0).tolist(),V.max(0).tolist()],'triangles':len(F),'declared_root_ids':['Site_Parcel_WestDogleg']}
duct('Dogleg_RolledDuct',px+1.42,py+1.16,z,.63,.245,.035)

np.savez_compressed(H/'SALVAGE_ARRAYS.npz',**arrays)
(H/'SALVAGE_PLAN.json').write_text(json.dumps({'state':'SOURCE_ONLY_NOT_ACTUAL','exact_gateway_manifest':sha(G/'SOURCE_MANIFEST.json'),'parts':parts,'source_donor':{str(p.relative_to(R)):sha(p)for p in [src/'trashbag.bin',src/'trashbag_2k.gltf',*(src/'textures').glob('*.jpg')]},'source_donor_edge_counts':dict(collections.Counter(e.values())),'arrays_sha':sha(H/'SALVAGE_ARRAYS.npz'),'scope':'Unmodified official CC0 bag position/index/UV donor with rigid placement/uniform scale, source clusters in actual planned recesses and parcel geometry. No current actual placement or approval.'},indent=2)+'\n')
