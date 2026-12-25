"""R4 diagnostic: cluster secondary runners rooted on exact R3 parent nodes, retain comparison leaf/cameras."""
from pathlib import Path
import sys,json,hashlib,random,math
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parent;CL=ROOT/'floorfall_cloud_r12_ivy_cluster';OLD=ROOT/'floorfall_cloud_r12_ivy_review_guarded';HOST=ROOT/'floorfall_cloud_r12_ivy_review'
sys.dont_write_bytecode=True

def H(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert H(CL/'R3_MANIFEST.json')=='1a7d50e0e57c2fe4ab1688dc0c9bcb76aa13298cfccf6e98714dcd80f62ef515'
assert H(OLD/'ACTUAL_IVY_RENDER_RECEIPT.json')=='430a7b3f5d476bc0f29a51045063fd18cc00c79f184abfb28484db1bba2d988a'
assert H(HOST/'host_source.py')=='2d463ac5af6eddf0c18296a6ed8e8c4539212adeee3fc6f668cfac966675c69b'
sys.path.insert(0,str(HOST));import host_source as host
from ivy_source_r3 import A,unit,tube,leaf,audit

def build():
 variants,hp=host.verify();prior=host.prior;regions=prior['actual_nine_leaf_regions'];out={};stats=[]
 for kind,(old,rec) in variants.items():
  rng=random.Random(953 if kind.startswith('base') else 1277);M=list(old);root='ivy_'+kind+'_main';by={m.name:m for m in M};added=[]
  for i in (2,3,4,5,6,7,8,9):
   bid=f'{root}_branch_{i}';parent=by[bid];path=A(parent.attachment['source_centerline_points_m']);rad=parent.attachment['source_radii_m'];sg=1 if path[-1,0]>path[0,0]else -1
   # Variable density (not regimented pairs): local short branching in dense shaded nodes,
   # occasional bare node and trailing terminal shoot. Runners curve organically via 4 nodes.
   count=([2,1,3,2,3,1,2,2] if kind.startswith('base') else [3,2,1,3,2,3,1,2])[i-2]
   for j in range(count):
    n=(1,3,2)[j];p=path[n];reach=rng.uniform(.040,.102);dz=rng.uniform(-.122,.088);dx=sg*rng.uniform(-.048,.052);dy=-rng.uniform(.018,.050)
    pts=[p,p+A((dx*.30,dy*.45,dz*.28)),p+A((dx*.65+sg*reach*.20,dy*.82,dz*.74)),p+A((dx+sg*reach*.32,dy,dz))]
    name=f'{bid}_r4_runner_{j}';r0=min(rad[n]*.72,.0019);rr=[r0,r0*.8,r0*.57,r0*.38]
    M.append(tube(name,pts,rr,'ivy_woody_stem',{'type':'branch_centerline_starts_at_actual_parent_node','parent':bid,'node':n,'center_m':p.tolist(),'parent_radius_m':rad[n],'branch_radius_m':r0}));added.append(name)
    for k in (1,2,3):
     bp=pts[k];fan=-1 if(k+j)%2 else 1;dr=unit((sg*rng.uniform(-.3,.8),-rng.uniform(.45,.95),fan*rng.uniform(.3,.9)));L=rng.uniform(.012,.027);anchor=bp+dr*L
     pn=f'{name}_pet_{k}';pr=[.00095,.00073,.00053];M.append(tube(pn,[bp,bp+dr*L*.53,anchor],pr,'ivy_petiole',{'type':'petiole_starts_exact_branch_node','parent':name,'node':k,'center_m':A(bp).tolist(),'tip_m':anchor.tolist()}));added.append(pn)
     # Stronger varied facing and curling; still real opaque petiole and no wall penetration.
     d=unit((sg*rng.uniform(-.35,.8),rng.uniform(-.35,.25),fan*rng.uniform(.20,.86)-.18));hint=unit((rng.uniform(-.85,.85),-1,rng.uniform(-.70,.70)));rid=rng.choice([0,1,2,3,4,5,6,7,8]);size=rng.uniform(.05,.078)
     m=leaf(f'{name}_leaf_{k}',anchor,d,hint,regions[rid],size,rng.uniform(.006,.011),rng.uniform(.004,.010),{'type':'leaf_card_has_exact_opaque_petiole_vertex','parent':pn,'anchor_m':anchor.tolist()})
     assert np.max(A(m.vertices)[:,1])<0,(m.name,np.max(A(m.vertices)[:,1]));M.append(m);added.append(m.name)
  # rootlets from the embedded main root into actual soil; tapered curled tips, not suspended decals.
  p=A(by[root].attachment['source_centerline_points_m'][0]);
  for j in range(4):
   sg=-1 if j%2 else 1;dx=sg*rng.uniform(.028,.071);dz=(1 if j<2 else -1)*rng.uniform(.015,.04)
   q=[p,p+A((dx*.30,.008,dz*.18)),p+A((dx*.73,.017,dz*.67)),p+A((dx,.024,dz))]
   n=f'{root}_r4_soil_rootlet_{j}';M.append(tube(n,q,[.0024,.0018,.0012,.00055],'ivy_aerial_root',{'type':'soil_rootlet_starts_at_actual_parent_node','parent':root,'node':0,'center_m':p.tolist(),'embedded_soil_tip':A(q[-1]).tolist()}));added.append(n)
  checks={m.name:audit(m)for m in M};assert len(checks)==len(M);b={m.name:m for m in M}
  for m in old:assert checks[m.name]['geometry_UV_sha256']==rec['geometry'][m.name]['geometry_UV_sha256']
  contacts=[]
  for m in M:
   if 'parent' not in m.attachment:continue
   par=b[m.attachment['parent']];pts=par.attachment['source_centerline_points_m'];a=m.attachment
   if m.role=='ivy_leaf_atlas':assert np.array_equal(A(a['anchor_m']),A(pts[-1]));idx=-1
   else:idx=a['node'];assert np.array_equal(A(a['source_centerline_points_m'][0]),A(pts[idx]))
   contacts.append([m.name,par.name,idx])
  assert len(contacts)==len(M)-1
  pl=host.PLACEMENTS[kind];T=A(pl['translation']);soil=host.HOSTS[pl['soil']];rootlets=[m for m in M if m.attachment['type']=='soil_rootlet_starts_at_actual_parent_node'];assert len(rootlets)==4
  for m in rootlets: assert all(host.contains(v+T,soil) for v in A(m.vertices)),m.name
  V=np.concatenate([A(m.vertices)+T for m in M]);leaves=[m for m in M if m.role=='ivy_leaf_atlas'];assert V[:,2].min()>0 and V[:,1].min()>host.ROUTE[1][1] and all(A(m.vertices)[:,1].max()<0 for m in leaves)
  rr={'mesh_count':len(M),'triangle_count':sum(c['triangles']for c in checks.values()),'max_triangles_per_chunk':max(c['triangles']for c in checks.values()),'leaf_count':len(leaves),'old_exact_geometry_count':len(old),'added_geometry_count':len(added),'actual_source_world_bounds':[V.min(0).tolist(),V.max(0).tolist()],'clearance_m':float(V[:,1].min()-host.ROUTE[1][1]),'all_four_soil_rootlets_full_vertex_inside':True,'geometry':checks,'exact_parent_contacts':contacts,'attachments':{m.name:m.attachment for m in M}}
  out[kind]=(M,rr);stats.append(rr)
 assert stats[0]['actual_source_world_bounds'][1][0]<stats[1]['actual_source_world_bounds'][0][0]
 return out,{'state':'PURE_SOURCE_R4_CLUSTERED_IVY_NOT_NATIVE_NOT_ART','R3_actual_prior_review_sha256':H(OLD/'ACTUAL_IVY_RENDER_RECEIPT.json'),'R3_host_source_proof_unchanged':hp,'old_art_comparison_cameras_preserved_by_exact_original_geometry':True,'same_exact_atlas':prior['exact_material_dependencies'],'variants':{k:v[1]for k,v in out.items()}}
if __name__=='__main__':
 out,proof=build();print({k:{n:v[1][n]for n in ['mesh_count','triangle_count','leaf_count','clearance_m']}for k,v in out.items()});
 (P/'R4_SOURCE_PROOF.json').open('x').write(json.dumps(proof,indent=2));(P/'R4_FROZEN_GEOMETRY.json').open('x').write(json.dumps({k:[vars(m)for m in v[0]]for k,v in out.items()},separators=(',',':')))
