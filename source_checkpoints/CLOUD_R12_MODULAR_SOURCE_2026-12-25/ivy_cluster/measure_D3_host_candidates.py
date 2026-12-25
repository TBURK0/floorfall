"""Source-measured candidate placements only; no host mutation, no actual render/occlusion claim."""
from pathlib import Path
import math,hashlib,json
import numpy as np
from ivy_source_r3 import build
P=Path(__file__).resolve().parent;D3=P.parent/'floorfall_cloud_r12_facade_D3'/'build_facade_D3.py'
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert H(D3)=='118480dcb78c183c96f7f466ea2c7e5af331d38296206b79890100d25f87b12c'
s=D3.read_text()
assert "wallrow('L1_mixed',-4.4,4.4,3.36,6.34,[(-3.88,-2.09,4.26,5.82,'pane'),(-1.82,-.34,3.60,5.82,'mixed'),(.32,2.02,4.17,5.84,'pane'),(2.81,3.99,4.26,5.75,'board')])"in s
assert "street=cam('Street eye',(-6.85,-3.30,1.67),(2.38,-.20,3.09),27)"in s
assert "ac('Lower exhaust',2.50,3.80,.61,.49)"in s
assert "for x in (-4.27,4.24):"in s
# Actual L1 source wall row has central pier x2.02..2.81, end pier x3.99..4.4, front y=0 depth.36.
M=build()[0]['parapet_hanging_drape'][0];root=[m for m in M if 'parent'not in m.attachment][0]
roots=[m for m in M if 'embedded_tip'in m.attachment]
local=np.asarray([q for m in M for q in m.vertices]);c=np.asarray([-6.85,-3.30,1.67]);target=np.asarray([2.38,-.20,3.09])
F=(target-c)/np.linalg.norm(target-c);R=np.cross(F,[0,0,1]);R/=np.linalg.norm(R);U=np.cross(R,F)
out=[]
for name,origin,pier,context in [
 ('right_drain_pier',(4.08,0,5.05),(3.99,4.4),'Actual vertical downpipe x4.24; root source x4.08 within right L1 cast end pier. Source leaves may meet pipe, actual contact/occlusion check required.'),
 ('mid_right_pier_above_exhaust',(2.18,0,5.82),(2.02,2.81),'Actual L1 central cast pier, lower exhaust center x2.50/z3.8 h.49 unobstructed by ivy bottom4.164. Source leaves may meet power cables, actual check required.')]:
 a=np.asarray(origin);pts=[np.asarray(root.attachment['embedded_center_m'])+a]+[np.asarray(m.attachment['embedded_tip'])+a for m in roots]
 assert all(pier[0]<x<pier[1] and 0<y<.36 and 3.36<z<6.34 for x,y,z in pts)
 V=local+a;lo=V.min(0);hi=V.max(0);assert lo[2]>=2.1
 q=V-c;dep=q@F;h=q@R/dep;v=q@U/dep
 assert np.all(dep>0)and np.all(abs(h)<36/(2*27))and np.all(abs(v)<36*1080/(2*27*1920))
 out.append({'name':name,'root_world_m':list(a),'actual_D3_cast_wall_source_bounds_m':[list(pier),[0,.36],[3.36,6.34]],'actual_source_5_embedded_root_centers_in_cast_bounds_m':[p.tolist()for p in pts],'source_rotated_variant':False,'world_source_bounds_m':[lo.tolist(),hi.tolist()],'actual_source_camera_projection_all_vertices_in_FOV':True,'projected_tan_horizontal_range':[float(h.min()),float(h.max())],'projected_tan_vertical_range':[float(v.min()),float(v.max())],'camera_visibility_scope':'Projection only; actual occluders/material alpha pending','context':context,'host_planting_scope':'Actual wall pier exists; add/verify physically rooted damp crack, soil or fastened growth niche. No existing soil pocket is asserted.'})
p=P/'D3_MEASURED_IVY_CANDIDATES.json';assert not p.exists();p.write_text(json.dumps({'state':'SOURCE_MEASURED_CANDIDATE_NOT_INTEGRATED_NOT_NATIVE','D3_source_sha256':H(D3),'source_ivy_receipt_sha256':H(P/'PURE_SOURCE_IVY_R3_RECEIPT.json'),'placements':out,'no_D3_modification':True},indent=2))
print(H(p))
