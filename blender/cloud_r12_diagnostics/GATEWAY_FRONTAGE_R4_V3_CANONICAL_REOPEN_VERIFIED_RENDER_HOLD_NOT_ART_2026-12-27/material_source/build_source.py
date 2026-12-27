"""No Blender. Exact native source arrays and camera source forecast; not actual first hits."""
import json,hashlib,re,collections,sys
from pathlib import Path
import numpy as np
from PIL import Image
H=Path(__file__).resolve().parent;W=H.parent;S=W/'far_gateway_R4_structured_source';G=W/'far_gateway_R4_actual_binder_V3';D=G/'actual_1798352317144277410';I=G/'render_retry_source/actual_1798354127198966994/GATEWAY_R4_FAR_R2_SUPPORTED_PLAYER_EYE.png';RR=lambda p:json.load(open(p));sha=lambda p:hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest()
assert sha(I)=='bcac344121072233abee29be0f049e67263f8a4633faaf92a9adc3376074e974'; assert sha(D/'GATEWAY_R4_EDITABLE.blend')=='f81a3ffaeddc0430e78b9da79e7ba8c3f872b43c5b34bff7520b4932edbe6cd2' and (D/'actual_natural_exit.txt').read_text().strip()==(D/'reopen_natural_exit.txt').read_text().strip()=='0'
P=RR(S/'GATEWAY_PLAN.json')['parts'];C=RR(S/'GATEWAY_CHUNK_PLAN.json')['chunks'];M=RR(S/'MATERIAL_PLAN.json');A=np.load(S/'GATEWAY_ARRAYS.npz');B=np.load(S/'GATEWAY_CHUNKS.npz');R=RR(S/'SOURCE_RAY_FORECAST.json')['source_rows'];N=np.load(W/'far_gateway_R3_envelope_source/GATEWAY_HERO_RAYS.npz');o=N['origin'];directions=N['directions'];source_yx=N['sample_yx'];im=np.asarray(Image.open(I).convert('RGB'));assert im.shape==(1080,1920,3) and len(R)==17376
roles={'cast_column','cast_beam','cast_slab','cast_field','cast_sill'};fams=['WestPlant','WestProcessStack','EastExchange','EastSetbackStack','TerminalDogleg','TerminalSetbackStack'];
# Palette by exact structural family and process. Refined against measured actual RGB source-sample medians from R1: avoid further darkening the already dark EastExchange field/recess. Ratios multiply old pre-weather scan color, not final rendered pixel.
palette={'WestPlant':{'cast_column':(.68,.72,.75),'cast_beam':(.73,.76,.74),'cast_slab':(.73,.76,.74),'cast_field':(.99,1.03,1.05),'cast_sill':(.66,.70,.68)},'WestProcessStack':{'cast_column':(.75,.79,.80),'cast_beam':(.77,.80,.79),'cast_slab':(.77,.80,.79),'cast_field':(1.02,1.04,1.03),'cast_sill':(.74,.77,.75)},'EastExchange':{'cast_column':(.96,1.00,1.01),'cast_beam':(.74,.75,.73),'cast_slab':(.77,.79,.75),'cast_field':(.99,1.09,1.13),'cast_sill':(.72,.75,.74)},'EastSetbackStack':{'cast_column':(.78,.79,.77),'cast_beam':(.78,.80,.80),'cast_slab':(.80,.81,.80),'cast_field':(.86,.93,.99),'cast_sill':(.82,.88,.89)},'TerminalDogleg':{'cast_column':(.72,.76,.79),'cast_beam':(.69,.73,.75),'cast_slab':(.74,.75,.75),'cast_field':(.86,.84,.78),'cast_sill':(.70,.73,.72)},'TerminalSetbackStack':{'cast_column':(.83,.85,.83),'cast_beam':(.75,.79,.81),'cast_slab':(.79,.81,.79),'cast_field':(.78,.80,.78),'cast_sill':(.69,.73,.73)}}
# Source three wall receivers and beam/contact; entire horizontal joint physically seats. Nonperiodic runs only near real ends.
causes={'GatewayR4_EastExchange_side_S_267':'GatewayR4_EastExchange_side_S_266','GatewayR4_EastSetbackStack_side_S_422':'GatewayR4_EastSetbackStack_side_S_421','GatewayR4_TerminalSetbackStack_side_S_661':'GatewayR4_TerminalSetbackStack_side_S_660'}
# Exact physically contiguous louver salvage pair, same frame group (not scattered random stripes).
metal_salvage={'GatewayR4_EastSetbackStack_side_S_392','GatewayR4_EastSetbackStack_side_S_393'}
Q={};regions={};witness=[];count=collections.Counter();samples=collections.defaultdict(list)
contact=RR(S/'CONTACT_AUDIT.json')['opposite_face_seats']
for c in C:
 fam,role=c['family'],c['role'];chunk=c['chunk'];
 if fam not in fams or role not in roles|{'dark_steel','recess_dark'}:continue
 for r in c['component_ranges']:
  n=r['source_name'];
  if role in roles:
   if '_side_S_' not in n and '_Slab_' not in n:continue
   if role=='cast_slab' and '_Slab_' not in n:continue
  elif role=='dark_steel' and n not in metal_salvage:continue
  elif role=='recess_dark' and not(n.startswith('GatewayR4_TerminalDogleg_side_S_') or n.startswith('GatewayR4_EastExchange_side_S_')):continue
  V=A[n+'_V'];F=A[n+'_F'];UV=A[n+'_UV'];v=V[F].astype(float);norm=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]);norm/=np.linalg.norm(norm,axis=1)[:,None];lo,hi=np.array(P[n]['bounds']);sel=np.where((norm[:,1]<-.99999)&(np.max(abs(v[:,:,1]-lo[1]),axis=1)<2e-6))[0];assert len(sel)==2, (n,sel)
  a,b=r['triangle_first'],r['vertex_first'];assert np.array_equal(B[chunk+'_V'][b:b+len(V)],V) and np.array_equal(B[chunk+'_F'][a:a+len(F)],F+b) and np.array_equal(B[chunk+'_UV'][a:a+len(F)],UV)
  gain=palette[fam][role] if role in roles else ((1.48,1.53,1.50)if role=='dark_steel' else (1.17,1.21,1.19));rough= .04 if role in ('cast_field','cast_column') else (.07 if role=='recess_dark' else (.015 if role=='dark_steel' else .025))
  z={'name':n,'chunk':chunk,'family':fam,'old_role':role,'exact_local_faces':sel.tolist(),'exact_chunk_faces':(sel+a).tolist(),'front_plane_y':float(lo[1]),'bounds':[lo.tolist(),hi.tolist()],'base_preweather_gain':gain,'rough_add':rough,'exact_raw_material_family':M['roles'][role]['raw_family'],'preserve_normal_strength':M['roles'][role]['normal_strength'],'source_raw_array_SHA256':{k:hashlib.sha256(A[n+'_'+k].tobytes()).hexdigest() for k in ('V','F','UV')},'zones':[]}
  if n in causes:
   anc=causes[n];al,ah=np.array(P[anc]['bounds']);proof=[q for q in contact if {q['a'],q['b']}=={n,anc} and q['axis']==2];assert len(proof)==1 and proof[0]['area']>1 and abs(al[2]-hi[2])<3e-6 and .10<lo[1]-al[1]<.14 and max(abs(al[0]-lo[0]),abs(ah[0]-hi[0]))<3e-6
   # Beam intersects full panel top; two end joints physically contact adjacent same-layer columns. No claim active leaks.
   ends=[]
   for q in contact:
    if q['axis']!=0 or n not in [q['a'],q['b']]:continue
    other=q['a'] if q['b']==n else q['b'];ol,oh=np.array(P[other]['bounds']);
    if P[other]['role']=='cast_column' and q['area']>.5:ends.append((other,q))
   assert len(ends)==2
   width=hi[0]-lo[0];height=hi[2]-lo[2]; z['zones']=[{'source_beam':anc,'source_beam_contact':proof[0],'source_column_contacts':ends,'projection_m':float(lo[1]-al[1]),'center_x':float(lo[0]+.10),'half_width_m':min(.52,.11*width),'run_m':min(1.02,.35*height),'gain':(.56,.60,.59),'rough_add':.065},{'source_beam':anc,'source_beam_contact':proof[0],'source_column_contacts':ends,'projection_m':float(lo[1]-al[1]),'center_x':float(hi[0]-.08),'half_width_m':min(.42,.09*width),'run_m':min(.64,.27*height),'gain':(.70,.73,.70),'rough_add':.045}]
  Q[n]=z
# source existing forecast unique first owner; independent triangle intersection for actual raw front polygon and measured existing actual RGB. No actual visibility claim.
for i,row in enumerate(R):
 hit=row['source_triangle_first'];
 if not hit or len(hit[1])!=1:continue
 n=hit[1][0];z=Q.get(n)
 if not z:continue
 d=directions[i]; t=(z['front_plane_y']-o[1])/d[1];x=o+t*d;lo,hi=np.array(z['bounds']);
 if t<=0 or abs(t-hit[0])>.0021 or np.any(x<lo-2e-5)or np.any(x>hi+2e-5):continue
 if d[1]<=0:continue
 yx=row['yx'];assert yx==source_yx[i].tolist(); rgb=im[*yx].tolist();weights=[]
 for zz in z['zones']:
  dz=hi[2]-x[2];h=zz['run_m'];half=zz['half_width_m']; taper=max(.45,1-.55*dz/h); a=max(0,1-abs(x[0]-zz['center_x'])/(half*taper)); b=max(0,min(1,1-dz/h));weights.append(a*a*b*b if 0<=dz<=h else 0.)
 count[n]+=1;samples[n].append(rgb);witness.append({'source_index':i,'yx':yx,'source_receiver':n,'source_position':x.tolist(),'existing_actual_RGB8':rgb,'localized_mask_weights':weights})
# retain coherent front panels even not visible as off-camera source; no evidence claims there.
assert all(count[n]>=100 for n in causes);assert all(n in Q for n in metal_salvage)
# Reject unsupported physical motifs, retain their unweathered calibrated role.
unsupported=[n for n in causes if not any(any(x>0 for x in z['localized_mask_weights'])for z in witness if z['source_receiver']==n)]
assert unsupported==['GatewayR4_TerminalSetbackStack_side_S_661'];
for n in unsupported:
 Q[n]['rejected_zone_reason']='exact source camera has zero visible joint wet witnesses; do not install weather on this receiver';Q[n]['zones']=[]
 for z in witness:
  if z['source_receiver']==n:z['localized_mask_weights']=[]
for n,q in Q.items():q['source_unique_front_witnesses']=count[n];q['old_actual_image_RGB_median_at_source_samples']=np.median(samples[n],axis=0).tolist() if n in samples else None
summary={'owners':len(Q),'face_count':sum(len(q['exact_chunk_faces'])for q in Q.values()),'chunks':len(set(q['chunk']for q in Q.values())),'source_witnesses':len(witness),'unsupported_zone_receivers':unsupported,'zone_support':{n:{'total':count[n],'nonzero':sum(any(v>0 for v in x['localized_mask_weights'])for x in witness if x['source_receiver']==n),'strong':sum(any(v>.20 for v in x['localized_mask_weights'])for x in witness if x['source_receiver']==n)}for n in causes},'salvage_source':{n:count[n]for n in metal_salvage},'family_counts':dict(collections.Counter(q['family']for q in Q.values()))}
plan={'state':'SOURCE_ONLY_NO_BLENDER_NOT_ACTUAL_NOT_RENDER','genuine_previous_eye_sha256':sha(I),'exact_gateway_predecessor_sha256':sha(D/'GATEWAY_R4_EDITABLE.blend'),'old_pattern':'sin((X+Y)*33), vertical and distance below top <=1.25, repeated .1904m tracks regardless source joint','material_scope':'Clone relevant NEW Gateway role, only explicit front face material_index assignments. Bypass periodic branch using exact preweather Role-specific calibrated cast/metal and Bounded raw roughness nodes. Keep raw maps bytes, exact ScanMetricPBR, all original normal/metal/alpha/emission and original graph. New clone C/R source gain; add nonperiodic physical beam-corner wear only on two supported exact receiver charts; third Terminal rejected and has no mask. Original material slot retained. No old Far change.','actual_gates':'Independent actual stable latest input; exact V/F/UV, actual face normal/plane and source native role/graph/old texture bytes; ray first support and source zone contact + actual positive support; protected optical endpoint exclusions; no change to any old routes, geometry, user/graph outside explicit slot index, actual typed pre/post/reopen, no render in canonical save. Subsequent matched actual images independent critique.','summary':summary,'receivers':Q,'source_witnesses':witness}
(H/'GATEWAY_FRONTAGE_MATERIAL_PLAN.json').write_text(json.dumps(plan,indent=2,sort_keys=True)+'\n');print(json.dumps(summary,indent=2))
