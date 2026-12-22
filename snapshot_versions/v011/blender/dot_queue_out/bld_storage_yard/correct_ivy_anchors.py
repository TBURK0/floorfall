import bpy,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;O=P.parent/'candidate_silt_exchange_r2_exact'
M=json.loads((O/'manifest.json').read_text());Q=json.loads((P/'QA_INITIAL_FAIL.json').read_text())
assert not Q['pass']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(O/'silt_exchange_storage_yard.blend')==Q['native_sha256']
assert sha(O/'silt_exchange_storage_yard.fbx')==Q['fbx_sha256']
bpy.ops.wm.open_mainfile(filepath=str(O/'silt_exchange_storage_yard.blend'))
def objects(tag):return [o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(tag+'__')]
def tree(tag):
 vs=[];fs=[]
 for o in objects(tag):
  k=len(vs);vs.extend(o.matrix_world@v.co for v in o.data.vertices);fs.extend(tuple(k+i for i in f.vertices) for f in o.data.polygons)
 assert vs and fs
 return BVHTree.FromPolygons(vs,fs)
delta={};notes=[]
for ivy,host in [('AnchoredIvy_3','Container_1_upper'),('AnchoredIvy_4','Container_7_upper')]:
 objs=objects(ivy);assert objs
 pts=[o.matrix_world@v.co for o in objs for v in o.data.vertices];top=max(v.z for v in pts);high=[p for p in pts if p.z>top-.35];T=tree(host)
 pairs=[]
 for p in high:
  h=T.find_nearest(p,2.5)
  if h and h[0] is not None:pairs.append((h[3],p,h[0]))
 assert pairs
 d,p,h=min(pairs,key=lambda q:q[0]);assert .24<d<1.5,(ivy,d)
 shift=(h-p)*(1-.018/d);delta[ivy]=shift
 for o in objs:o.matrix_world.translation+=shift
 rec=next(x for x in M['donor_placements'] if x['placement_name']==ivy);rec['translation']=[x+y for x,y in zip(rec['translation'],shift)]
 notes.append({'ivy':ivy,'host':host,'original_nearest':d,'delta':list(shift),'target_clearance_m':.018})
print('ACTUAL ANCHOR CORRECTION',notes,flush=True)
def repoint():
 maps={r['file']:r['sha256'] for r in M['local_2k_sidecars']}
 for im in bpy.data.images:
  n=Path(im.filepath).name
  if n in maps:
   f=P/n;assert f.is_file() and sha(f)==maps[n]
   im.filepath=str(f)
repoint()
# Native exported geometry only, all actual meshes; review objects never present in this native.
bpy.ops.object.select_all(action='DESELECT')
obs=[o for o in bpy.context.scene.objects if o.type=='MESH'];assert len(obs)==Q['mesh_count']
for o in obs:o.select_set(True)
bpy.context.view_layer.objects.active=obs[0]
F=P/'silt_exchange_storage_yard.fbx';assert not F.exists()
bpy.ops.export_scene.fbx(filepath=str(F),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',path_mode='RELATIVE',embed_textures=False,object_types={'MESH'},add_leaf_bones=False)
for im in bpy.data.images:
 n=Path(im.filepath).name
 if n in {r['file'] for r in M['local_2k_sidecars']}:im.filepath='//'+n
N=P/'silt_exchange_storage_yard.blend';assert not N.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(N),relative_remap=False)
M['anchor_correction']=notes;M['prior_exact_fbx_sha256']=Q['fbx_sha256'];M['prior_exact_native_sha256']=Q['native_sha256']
(P/'manifest.json').write_text(json.dumps(M,indent=2))
bpy.ops.wm.open_mainfile(filepath=str(O/'silt_exchange_review_only.blend'))
for tag,shift in delta.items():
 objs=objects(tag);assert objs
 for o in objs:o.matrix_world.translation+=shift
repoint()
for im in bpy.data.images:
 n=Path(im.filepath).name
 if n in {r['file'] for r in M['local_2k_sidecars']}:im.filepath='//'+n
R=P/'silt_exchange_review_only.blend';assert not R.exists();bpy.ops.wm.save_as_mainfile(filepath=str(R),relative_remap=False)
print('CORRECTED_ASSETS',sha(F),sha(N),sha(R),flush=True)
