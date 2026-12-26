"""Actual source gate ONLY, exact E2F copy into new folder. Root slot + peer clearance first. No render."""
from pathlib import Path
import os,hashlib,json,sys
P=Path(os.path.abspath(__file__)).parent;ROOT=P.parent
def H(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def plain(p,exists=True):
 assert p.is_absolute() and '..' not in p.parts
 for q in [p,*p.parents]:
  if os.path.lexists(q):assert not q.is_symlink()
  else:assert not exists
 return p
assert os.environ['R6C_GATE_ONLY']=='EXACT_E2F_COPY_NEW_CONTEXT'
plan=plain(P/'R6C_STAGE_PLAN.json');assert H(plan)==os.environ['R6C_STAGE_PLAN_SHA256'];prior=json.loads(plan.read_text())['exact_files']
for rel,row in prior.items():
 q=plain(ROOT/rel);assert q.is_file() and H(q)==row['sha256'] and q.stat().st_size==row['bytes']
input_path=plain(P/'E2F_EXACT_INPUT.blend')
old=plain(ROOT/'floorfall_cloud_r12_facade_E2F'/'facade_r12E2F.blend')
assert H(input_path)==H(old)=='9e37075f0a1d1fe2c552ffe329b315d2de936853a3b54aa407f24aa82d620efa'
for n in ('R6C_ACTUAL_CONTEXT.blend','R6C_ACTUAL_CONTEXT.blend1','R6C_ACTUAL_CONTEXT.blend@','R6C_ACTUAL_STAGE_RECEIPT.json'):assert not os.path.lexists(plain(P/n,False))
sys.dont_write_bytecode=True;sys.path.insert(0,str(P));from adapter_r6c import apply_R6C
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
assert Path(bpy.data.filepath).resolve()==input_path;s=bpy.context.scene
r=apply_R6C(s)
# Keep E2F original cameras, add supplementary close only from measured habitat. No lighting/scene edits here.
# Source-selected eye in measured street lane y−4.77..−.97; target is the actual current lower root midpoint.
def camera(name,pos,target,lens):
 assert name not in bpy.data.objects;data=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,data);s.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();o.data.lens=lens;o.data.clip_end=150;return o
root=r['actual_root_and_grip_seats']['near_shutter_damp_seam'];lo,hi=root['actual_world_bounds'];x=(lo[0]+hi[0])*.5;z=(lo[2]+hi[2])*.5
assert -1.38<x<-.96 and .25<z<1.53
groundcam=camera('R6 supplemental actual lower habitat', (x-1.40,-2.20,1.40),(x,-.09,z),35.)
# Exact historical R1E close grazing camera pose from verified actual receipt, to compare same upper habitat.
q=json.loads((ROOT/'floorfall_cloud_r12_ivy_E1E_context_diagnostic_r1e'/'ACTUAL_CONTEXT_RECOVERY_RECEIPT.json').read_text())['actual_frames']['CLOSE_CONTEXT.png']
from mathutils import Matrix
upper=camera('R6 supplemental fixed upper habitat',(0,0,0),(0,1,0),q['lens']);upper.matrix_world=Matrix(q['matrix'])
bpy.context.view_layer.update()
camera_rows={}
for k,o in [('near_shutter_damp_seam',groundcam),('upper_l1_old_ivy_replacement',upper)]:
 C=bpy.data.collections['R6 exact mixed foliage '+k];project=[world_to_camera_view(s,o,p.matrix_world@v.co)for p in C.objects for v in p.data.vertices]
 import numpy as np
 a=np.asarray([list(q)for q in project]);lo=a.min(0);hi=a.max(0);assert lo[0]>0 and lo[1]>0 and lo[2]>0 and hi[0]<1 and hi[1]<1,(k,lo,hi)
 camera_rows[k]={'name':o.name,'matrix':[list(t)for t in o.matrix_world],'lens':o.data.lens,'actual_projected_cluster_bounds':[lo.tolist(),hi.tolist()],'projection_only_no_occlusion_claim':True}
r['actual_supplemental_camera_projection']=camera_rows
assert H(old)==H(input_path)
# Source model only, never overwrite input or prior model.
bpy.ops.wm.save_as_mainfile(filepath=str(P/'R6C_ACTUAL_CONTEXT.blend'),relative_remap=False)
assert H(old)==H(input_path)=='9e37075f0a1d1fe2c552ffe329b315d2de936853a3b54aa407f24aa82d620efa'
r['saved_actual_context_sha256']=H(P/'R6C_ACTUAL_CONTEXT.blend');r['same_unchanged_input_sha256']=H(old);r['no_render_performed']=True
with (P/'R6C_ACTUAL_STAGE_RECEIPT.json').open('x')as f:json.dump(r,f,indent=2)
