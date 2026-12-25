"""Pure source host and proof, no Blender, no output map or external read beyond pinned assets."""
from pathlib import Path
import hashlib,json,sys
import numpy as np
P=Path(__file__).resolve().parent;IVY=P.parent/'floorfall_cloud_r12_ivy_cluster';SMOOTH=P.parent/'floorfall_cloud_cc0_smoothcast_r12';sys.dont_write_bytecode=True

def H(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert H(IVY/'R3_MANIFEST.json')=='1a7d50e0e57c2fe4ab1688dc0c9bcb76aa13298cfccf6e98714dcd80f62ef515'
manifest=json.loads((IVY/'R3_MANIFEST.json').read_text())
for n,r in manifest['new_files'].items():p=IVY/n;assert p.is_file()and not p.is_symlink()and p.stat().st_size==r['bytes']and H(p)==r['sha256']
prior=json.loads((IVY/'PURE_SOURCE_IVY_R3_RECEIPT.json').read_text());assert prior['identical_R2_geometry_UV_anchors_proven'] and H(SMOOTH/'SOURCE_MANIFEST.json')=='8e08c54f495535017740f07f7c42fab52e2013dda409e6d1bd8d4d39d01d1dd4'
for r in prior['exact_material_dependencies'].values():p=IVY/'bound_atlas_original'/r['archive_member'];assert p.is_file()and not p.is_symlink()and p.stat().st_size==r['bytes']and H(p)==r['sha256']
sys.path.insert(0,str(IVY));from ivy_source_r3 import build
# Physical wall front plane y=0, interior positive. Niche source boxes occupy exact holes, no soil pasted over intact wall.
HOSTS={
 'cast_left':([-1.65,0,0],[-.92,.32,2.60],'cement'),
 'cast_base_above':([-.92,0,.22],[-.58,.32,2.60],'cement'),
 'base_niche_back':([-.92,.18,0],[-.58,.32,.22],'cement'),
 'base_soil_niche':([-.92,0,0],[-.58,.18,.22],'soil'),
 'cast_mid':([-.58,0,0],[.58,.32,2.60],'cement'),
 'cast_hanging_below':([.58,0,0],[.92,.32,2.22],'cement'),
 'hanging_niche_back':([.58,.18,2.22],[.92,.32,2.40],'cement'),
 'hanging_soil_niche':([.58,0,2.22],[.92,.18,2.40],'soil'),
 'cast_hanging_above':([.58,0,2.40],[.92,.32,2.60],'cement'),
 'cast_right':([.92,0,0],[1.65,.32,2.60],'cement'),
 'parapet_cap':([-1.65,-.045,2.60],[1.65,.36,2.72],'cement'),
 'ground_walkway':([-1.85,-1.26,-.16],[1.85,.32,0],'ground'),
}
PLACEMENTS={'base_crack_climber':{'translation':[-.75,0,.12],'soil':'base_soil_niche'},'parapet_hanging_drape':{'translation':[.75,0,2.34],'soil':'hanging_soil_niche'}}
ROUTE=[[-1.65,-1.26,0],[1.65,-.445,2.10]]
def contains(p,b,strict=True):p=np.asarray(p);a,c=np.asarray(b[0]),np.asarray(b[1]);return bool(np.all(p>a)&np.all(p<c))if strict else bool(np.all(p>=a)&np.all(p<=c))
def overlaps(a,b):return np.minimum(a[1],b[1])-np.maximum(a[0],b[0])
def verify():
 variants,proof=build();assert proof['atlas']==prior['atlas']and proof['exact_material_dependencies']==prior['exact_material_dependencies']and proof['actual_nine_leaf_regions']==prior['actual_nine_leaf_regions']
 for k,v in variants.items():assert json.loads(json.dumps(v[1]))==prior['variants'][k]
 out=[]
 for an,(alo,ahi,am)in HOSTS.items():
  assert np.all(np.asarray(ahi)>np.asarray(alo))
  for bn,(blo,bhi,bm)in HOSTS.items():
   if an>=bn:continue
   assert not np.all(overlaps(np.asarray([alo,ahi]),np.asarray([blo,bhi]))>1e-8),(an,bn)
 for k,(meshes,rec)in variants.items():
  pl=PLACEMENTS[k];T=np.array(pl['translation']);r=[m for m in meshes if 'parent'not in m.attachment];assert len(r)==1;r=r[0];ctr=np.array(r.attachment['embedded_center_m'])+T;soil=HOSTS[pl['soil']];assert contains(ctr,soil);root_ring=np.asarray(r.vertices[:8])+T;inside_count=sum(contains(x,soil)for x in root_ring);assert inside_count>0
  rootmargin=float(np.minimum(ctr-np.array(soil[0]),np.array(soil[1])-ctr).min());assert rootmargin>0
  tiprows=[]
  for m in meshes:
   if m.attachment['type']!='root_starts_exact_parent_node_and_crosses_nominal_wall':continue
   tip=np.array(m.attachment['embedded_tip'])+T;hosts=[n for n,h in HOSTS.items()if h[2]=='cement'and contains(tip,h)];assert len(hosts)==1,(m.name,tip,hosts);tipring=np.asarray(m.vertices[-8:])+T;inside=sum(contains(x,HOSTS[hosts[0]])for x in tipring);assert inside>0;tiprows.append({'root':m.name,'host':hosts[0],'tip_world':tip.tolist(),'actual_tip_ring_inside_count':inside})
  assert len(tiprows)==4
  V=np.concatenate([np.asarray(m.vertices)+T for m in meshes]);bounds=[V.min(0).tolist(),V.max(0).tolist()];assert V[:,2].min()>0 and V[:,1].min()>ROUTE[1][1] and 1.26-.445>=.78
  leaves=[m for m in meshes if m.role=='ivy_leaf_atlas'];assert len(leaves)==24 and all(np.max(np.asarray(m.vertices)[:,1])<0 for m in leaves)
  # Plant source cannot hit adjacent variant: actual disjoint x envelopes.
  out.append({'variant':k,'source_translation_m':T.tolist(),'geometry_count':len(meshes),'leaf_count':len(leaves),'triangle_count':rec['triangle_count'],'max_mesh_triangles':rec['max_triangles_per_chunk'],'nominal_soil_host':pl['soil'],'actual_root_center_world':ctr.tolist(),'actual_root_center_min_inside_margin_m':rootmargin,'actual_root_initial_ring_inside_count':inside_count,'actual_four_wall_root_tips':tiprows,'actual_source_bounds_world_m':bounds,'nominal_route_y_clearance_m':float(V[:,1].min()-ROUTE[1][1]),'actual_leaves_outside_wall_plane':True,'actual_host_nominal_contact_only_not_native':True})
 a,b=[np.asarray(x['actual_source_bounds_world_m'])for x in out];assert a[1,0]<b[0,0]
 return variants,{'state':'PURE_SOURCE_NOMINAL_REAL_SAMPLE_HOST_NOT_NATIVE_NOT_ART','prior_R3_receipt_sha256':H(IVY/'PURE_SOURCE_IVY_R3_RECEIPT.json'),'original_atlas_manifest_sha256':prior['atlas']['manifest_sha256'],'actual_source_host_boxes':HOSTS,'actual_route_clear_envelope':ROUTE,'actual_route_width_m':.815,'variant_rows':out,'variant_x_envelopes_disjoint':True,'no_runtime_collision_or_native_geometry_claim':True}
if __name__=='__main__':_,out=verify();print(json.dumps(out,indent=2))
