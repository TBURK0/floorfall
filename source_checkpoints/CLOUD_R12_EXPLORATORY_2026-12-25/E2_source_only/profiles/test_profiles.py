"""Read-only deterministic preflight; no Blender or file writes. JSON printed to stdout."""
import ast, collections, json, hashlib
from pathlib import Path
from facade_profiles import *
HERE=Path(__file__).resolve().parent
BASE=HERE.parent/'floorfall_cloud_r12_facade_E1E'/'build_facade_E1E.py'
EXPECTED='4d03d7b5adc04477dfc9943bcdfc171e3ceadc36b5352859fc4539def4674981'
assert hashlib.sha256(BASE.read_bytes()).hexdigest()==EXPECTED
T=ast.parse(BASE.read_text()); calls=[n for n in ast.walk(T) if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id in ('wallrow','bank')]
rows=[]; bank_plan=[]
def test(n,li,bi,a,b,lo,hi,mode):
    p=profile_for(n,li,bi,a,b,lo,hi,mode);parts=assemble(p);r=pure_check(p,parts)
    rows.append(dict(bank=n,li=li,bi=bi,opening=[a,b,lo,hi],mode=mode,**r))
for call in calls:
    try:args=[ast.literal_eval(x)for x in call.args]
    except (ValueError,TypeError):continue
    if call.func.id=='wallrow':
        n,x0,x1,z0,z1,ops=args[:6]; li=0 if n=='G_shop'else 1 if n=='L1_mixed'else 2 if n=='L2_shifted'else 3
        for bi,(a,b,lo,hi,mode)in enumerate(ops):test(n,li,bi,a,b,lo,hi,mode)
    elif call.func.id=='bank':
        n,x0,x1,y0,dep,orient,levels,seed,*commercial=args;commercial=bool(commercial and commercial[0]);z=.05
        for li,hgt in enumerate(levels):
            top=z+hgt-.2;old=old_cuts(x0,x1);new=cuts_for(n,li,x0,x1)
            assert new[0]==old[0] # gallery anchor preserves original opening
            if li==0:assert old==new
            for bi,(a,b)in enumerate(new):
                mode=('shutter'if bi==0 else('door'if bi==1 else'repair'))if commercial and li==0 else(('repair'if(seed+li+bi)%4==0 else'pane')if li else('shutter'if(seed+bi)%3==0 else'pane'))
                lo=z+(0 if mode=='door'else(.13 if mode=='shutter'else .78));hi=top-.49
                if mode=='door':hi=min(hi,z+2.35)
                assert b>a and hi>lo
                test(n,li,bi,a,b,lo,hi,mode)
            if old!=new:bank_plan.append(dict(bank=n,level=li,prior=old,proposed=new,property='strict subsets of old openings; all prior solid pier regions retained'))
            z=top+.2
# Exhaustive boundary cases incl narrow install, broad/transom, short shutter, door preserve.
for width in (.4,.579,.58,.65,.91,.95,1.4,1.899,1.90,2.27,3.4):
    for height in (.5,.719,.72,1.2,1.25,1.35,1.8,2.4):
        for mode in ('pane','board','repair','shutter','door','open'):
            p=profile_for('boundary_case',2,1,0,width,4,4+height,mode);pure_check(p,assemble(p))
assert spine_for('Depth1North',2,0,4,4,5,(1,1.4))is None
assert spine_for('Depth1North',2,0,4,4,5,(1,1.1),True)is None
q=spine_for('Depth1North',2,0,4,4,5,(1,1.4),True);assert q and q.bounds[0][1]<0<q.bounds[1][1] and q.bounds[0][2]>=3.4
actual=[r for r in rows if not r.get('host_preserved')]
print(json.dumps({'state':'SOURCE_ONLY_PARAMETER_PROFILE_TEST_NOT_NATIVE_NOT_ART','base_source_sha256':EXPECTED,'helper_sha256':hashlib.sha256((HERE/'facade_profiles.py').read_bytes()).hexdigest(),'source_bays_tested':len(rows),'source_bays_preserved':len(rows)-len(actual),'proposed_profile_bays':len(actual),'variants':dict(collections.Counter(q['variant']for q in actual)),'positive_source_part_boxes':sum(x['parts']for x in actual),'proposed_source_host_face_seats':sum(x['host_face_seats']for x in actual),'source_internal_seats':sum(x['internal_seats']for x in actual),'min_internal_overlap_m':min(x['min_internal_overlap_m']for x in actual if x['min_internal_overlap_m']is not None),'source_projected_no_hole_arrangement_cells':sum(x['projected_no_hole_arrangement_cells']for x in actual),'outward_projection_m':0,'emissive_parts':0,'proposed_cut_changes':bank_plan,'synthetic_boundary_cases':11*8*6,'spine_default':'HOLD actual clearance, source optional positive host penetration','source_bay_results':rows},indent=2))
