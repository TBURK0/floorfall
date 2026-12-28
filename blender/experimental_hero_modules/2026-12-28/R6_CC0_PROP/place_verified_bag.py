"""Conditional source-only until exact corrected R2 native donor restored.
Actual couple of bag placement variants on exact Mini Alley R5. No engine route claim.
"""
import bpy, math, hashlib, json, argparse, sys, struct
from pathlib import Path
from mathutils import Vector, Matrix
P=argparse.ArgumentParser();P.add_argument('--input',type=Path,required=True);P.add_argument('--input-sha256',required=True);P.add_argument('--output',type=Path,required=True);P.add_argument('--donor',type=Path,required=True);P.add_argument('--donor-sha256',required=True);P.add_argument('--donor-object',required=True);P.add_argument('--official-root',type=Path,required=True);P.add_argument('--manifest',type=Path,required=True);P.add_argument('--pockets-manifest',type=Path,required=True)
a=P.parse_args(sys.argv[sys.argv.index('--')+1:]);SRC=a.input.resolve();OUT=a.output.resolve();D_PATH=a.donor.resolve()
dig=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert SRC!=OUT and not OUT.exists() and Path(bpy.data.filepath).resolve()==SRC
assert dig(SRC)==a.input_sha256 and dig(D_PATH)==a.donor_sha256
PM=json.load(open(a.pockets_manifest));assert PM['hero_A_B_unchanged'] and len(PM['empty_trashbag_placement_pockets'])==2
assert PM['R5_exact_sha']=='ad8082722938aff83062070536126c0066828a5bd545865149bbd9f4da575229'
POCKETS=PM['empty_trashbag_placement_pockets'];route_x=max(PM['main_route_clear_x'])
OF=json.load(open(a.manifest));assert OF['state']=='OFFICIAL_CC0_SUPPLIER_FILES_EXACT' and OF['asset']=='trashbag'
S=bpy.context.scene;G=bpy.data.collections['ALLEY | shared ground & real service connections'];bpy.context.view_layer.update()
DG=bpy.context.evaluated_depsgraph_get()
def bounds(o):
    e=o.evaluated_get(DG);v=[e.matrix_world@Vector(q) for q in e.bound_box]
    return [min(p[k] for p in v) for k in range(3)],[max(p[k] for p in v) for k in range(3)]
def center(b,i):return (b[0][i]+b[1][i])*.5
OLD=bpy.data.collections['R4 | street wear, cross street & focal service']
old_bags=[o for o in OLD.all_objects if o.name in ('Collapsed tied rubbish bag','Second sagging bag')]
old_ties=[o for o in OLD.all_objects if o.name.startswith('Bag tied twisted closure')]
assert len(old_bags)==2 and len(old_ties)==2,([o.name for o in old_bags],[o.name for o in old_ties])
old_bbox=[bounds(o) for o in old_bags]
old_center=sum(center(b,0) for b in old_bbox)/2
counter=bpy.data.objects['Midshop recessed counter plinth'];cb=bounds(counter)
riser=bpy.data.objects['Midshop utility riser'];rb=bounds(riser)
curbs=[(o,bounds(o)) for o in G.all_objects if o.name.startswith('A drain edge curb')]
curb,curb_b=min(curbs,key=lambda t:abs(center(t[1],0)-old_center))
wallfront=cb[0][1];curb_inner=curb_b[1][1]
assert -3.18<wallfront<-3.12 and -4.44<curb_inner<-4.38,(wallfront,curb_inner)
assert 7.9<old_center<8.8 and abs(center(rb,0)-8.63)<.05
removed={o.name for o in old_bags+old_ties}
# Fingerprint old world transforms, geometry and UV before/after, excluding only four source procedural pieces.
def fp():
    h=hashlib.sha256()
    for o in sorted(S.objects,key=lambda q:q.name):
        if o.name in removed or o.name.startswith('CC0 R2 trashbag placement'):continue
        if o.name.startswith('CC0 R2 corrected reusable donor'):continue
        h.update(o.name.encode());h.update(o.type.encode());h.update(struct.pack('<16d',*[v for row in o.matrix_world for v in row]))
        if o.type=='MESH':
            for v in o.data.vertices:h.update(struct.pack('<3f',*v.co))
            for f in o.data.polygons:h.update(struct.pack('<'+'I'*len(f.vertices),*f.vertices))
            for uv in o.data.uv_layers:
                for u in uv.data:h.update(struct.pack('<2f',*u.uv))
        if o.type=='LIGHT':h.update(str((o.data.type,o.data.energy,list(o.data.color))).encode())
        if o.type=='CAMERA':h.update(str((o.data.lens,o.data.clip_end)).encode())
    return h.hexdigest()
before=fp()
# Append exact native corrected object only. Original source donor .blend remains untouched.
with bpy.data.libraries.load(str(D_PATH),link=False) as (src,dst):
    assert a.donor_object in src.objects,(a.donor_object,src.objects)
    dst.objects=[a.donor_object]
donor=dst.objects[0];assert donor and donor.type=='MESH' and len(donor.data.uv_layers)>0
donor.name='CC0 R2 corrected reusable donor';G.objects.link(donor);bpy.context.view_layer.update()
MD=donor.matrix_world.copy();DG=bpy.context.evaluated_depsgraph_get();ev=donor.evaluated_get(DG);me=ev.to_mesh();me.calc_loop_triangles();assert len(me.loop_triangles)==4482,len(me.loop_triangles)
assert len(me.polygons)==4482 and me.polygons[3147].material_index==1 and sum(p.material_index==1 for p in me.polygons)==1
v=[ev.matrix_world@p.co for p in me.vertices];ev.to_mesh_clear()
lo=Vector(tuple(min(p[k] for p in v) for k in range(3)));hi=Vector(tuple(max(p[k] for p in v) for k in range(3)))
dim=hi-lo
assert .42<dim.x<.64 and .35<dim.y<.62 and .45<dim.z<.72,(tuple(dim),tuple(lo))
origin=Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z))
# Rebind exact official native EXR and JPEG role files; preserve corrected donor material graph, not a new guessed shader.
roles={'diff':'textures/trashbag_diff_2k.jpg','nor':'textures/trashbag_nor_gl_2k.exr','rough':'textures/trashbag_rough_2k.exr'}
loaded={};use={}
for role,rel in roles.items():
    f=(a.official_root/rel).resolve();info=OF['files'][rel]
    assert f.exists() and f.stat().st_size==info['size'] and dig(f)==info['sha256'],(role,f)
    im=bpy.data.images.load(str(f),check_existing=False);im.name='CC0 Native trashbag exact '+role;im.colorspace_settings.name='sRGB' if role=='diff' else 'Non-Color';assert tuple(im.size)==(2048,2048)
    im.pack();assert im.packed_file and im.packed_file.size==info['size'];loaded[role]=im
for mat in donor.data.materials:
    if not mat or not mat.use_nodes:continue
    for n in mat.node_tree.nodes:
        if n.type!='TEX_IMAGE' or not n.image:continue
        key=(n.image.name+' '+n.image.filepath+' '+n.label+' '+n.name).lower()
        roles_here=[r for r,tokens in [('diff',['trashbag_diff','exact trashbag diff']),('nor',['trashbag_nor','exact trashbag normal']),('rough',['trashbag_rough','exact trashbag rough'])] if any(t in key for t in tokens)]
        if not roles_here:
            # Neutral face correction may be generated/packed within exact donor. Keep as-is.
            assert n.image.packed_file or n.image.source=='GENERATED',('Unverified external donor image',n.image.name)
            continue
        assert len(roles_here)==1;role=roles_here[0];n.image=loaded[role];use[role]=use.get(role,0)+1
assert set(use)==set(roles),(use,[m.name for m in donor.data.materials])
# Write reusable donor as an appendable library object with exact original corrected topology, UV and material graph packed.
OUT.parent.mkdir(parents=True,exist_ok=True);packpath=OUT.parent/'Trashbag_R2_ExactCorrected_PackedDonor.blend';
if not packpath.exists():bpy.data.libraries.write(str(packpath),{donor},fake_user=True,compress=True)
from collections import Counter
FAIL=Counter();DETAIL={}
for o in old_bags+old_ties:bpy.data.objects.remove(o,do_unlink=True)
# Exclude reusable donor from scene visibility, but keep data while selecting instances.
G.objects.unlink(donor);bpy.context.view_layer.update();DG=bpy.context.evaluated_depsgraph_get()
old_bounds=[(o,bounds(o)) for o in S.objects if o.type in ('MESH','CURVE')]
def overlap(a,b,eps=.001):
    return all(min(a[1][i],b[1][i])-max(a[0][i],b[0][i])>eps for i in range(3))

def target(scale,angle,pocket,sx,sy):
    RR=Matrix.Rotation(angle,4,'Z')@Matrix.Scale(scale,4)
    vv=[RR@(p-origin) for p in v]
    mn=Vector(tuple(min(q[k] for q in vv) for k in range(3)));mx=Vector(tuple(max(q[k] for q in vv) for k in range(3)))
    cx=pocket['center'][0]+sx;cy=pocket['center'][1]+sy
    provisional=Vector((cx,cy,0));pb=pocket['max_box']
    # Fit measured R6 reserved recess envelope. No geometry in the branch route x interval.
    if mx.x-mn.x>pb[0] or mx.y-mn.y>pb[1] or mx.z-mn.z>pb[2]:FAIL['size']+=1;return None
    if cx+mn.x<pocket['center'][0]-pb[0]/2 or cx+mx.x>pocket['center'][0]+pb[0]/2 or cy+mn.y<pocket['center'][1]-pb[1]/2 or cy+mx.y>pocket['center'][1]+pb[1]/2:FAIL['bounds']+=1;return None
    if cx+mn.x<route_x+.05:FAIL['route']+=1;return None
    lows=[q for q in vv if q.z<=mn.z+.025*scale]
    if len(lows)<3:FAIL['too_few_low']+=1;DETAIL['too_few_low']=len(lows);return None
    lows=lows[::max(1,len(lows)//20)][:20];supports=[]
    for q in lows:
        p=provisional+q
        hit,loc,n,idx,obj,matrix=S.ray_cast(DG,Vector((p.x,p.y,.92)),Vector((0,0,-1)),distance=1.0)
        if not hit or obj.type!='MESH' or not obj.name.startswith(('R6 worn continuous shop floor','R6 shallow interior threshold repair')) or n.z<.95:
            FAIL['support_obj']+=1;DETAIL['support_obj']=(obj.name if obj else None,list(loc) if hit else None,list(n) if hit else None,list(p));return None
        supports.append(float(loc.z))
    if max(supports)-min(supports)>.008 or not .17<min(supports)<.22:FAIL['support_height']+=1;DETAIL['support_height']=supports;return None
    z=max(supports)-mn.z+.001
    M=Matrix.Translation((cx,cy,z))@RR@Matrix.Translation(-origin)@MD
    bb=[tuple(mn+Vector((cx,cy,z))),tuple(mx+Vector((cx,cy,z)))]
    checked_elbow=None
    for o,b in old_bounds:
        if not overlap(bb,b):continue
        if o.name=='R6 rerouted lower drainage elbow':
            # Exact narrow phase for the one documented broad false-positive. Reject if *any*
            # evaluated triangle AABB overlaps the bag AABB or touches within 2 mm.
            ee=o.evaluated_get(DG);mm=ee.to_mesh();mm.calc_loop_triangles()
            points=[ee.matrix_world@p.co for p in mm.vertices]
            inflated=[[q-.002 for q in bb[0]],[q+.002 for q in bb[1]]]
            near=0
            for t in mm.loop_triangles:
                verts=[points[j] for j in t.vertices];tb=[[min(p[k] for p in verts) for k in range(3)],[max(p[k] for p in verts) for k in range(3)]]
                if all(min(inflated[1][k],tb[1][k])-max(inflated[0][k],tb[0][k])>=0 for k in range(3)):near+=1
            checked_elbow={'native_elbow_triangle_count':len(mm.loop_triangles),'triangle_AABB_positive_or_touching_2mm':near,'scope':'only exact documented elbow object; no blanket waiver'}
            ee.to_mesh_clear()
            if near:FAIL['actual_elbow_triangle_near']+=1;DETAIL['actual_elbow_triangle_near']=checked_elbow;return None
            # Narrow drain tube cannot enclose full bag: actual source procedural radius .05;
            # zero triangle AABB overlap + bag min dimension > .25. Still reject any other overlap.
            assert min(bb[1][k]-bb[0][k] for k in range(3))>.25
            continue
        FAIL['overlap '+o.name]+=1;DETAIL['overlap '+o.name]={'bag':bb,'object':b};return None
    return M,bb,{'pocket':pocket['name'],'scale':scale,'yaw_degrees':math.degrees(angle),'support_hits':len(supports),'ground_minmax':[min(supports),max(supports)],'route_separation_common_units':bb[0][0]-route_x,'bbox':bb,'specific_elbow_narrow_phase':checked_elbow}
instances=[];placed=[]
for i,pocket in enumerate(POCKETS):
    # original .528×.463×.575m scale-down to fit actual reserved envelope, two nonidentical sizes.
    scales=(.68,.64,.60) if i==0 else (.61,.58,.55)
    angle=0 if i==0 else math.pi
    done=False
    for scale in scales:
        for sx,sy in [(0,0),(-.015,0),(.015,0),(0,-.015),(0,.015),(-.02,.02),(.02,-.02)]:
            q=target(scale,angle,pocket,sx,sy)
            if q is None:continue
            M,bb,proof=q
            if any(overlap(bb,b) for b in placed):continue
            ob=donor.copy();ob.data=donor.data;ob.name=f'CC0 R2 trashbag placement {i+1}';G.objects.link(ob);ob.matrix_world=M;instances.append((ob,proof));placed.append(bb);done=True;break
        if done:break
print('PLACEMENT_ATTEMPT_DIAGNOSTIC',dict(FAIL),DETAIL,flush=True)
assert instances,'No donor instance meets actual support and clear sidewalk gate. No scene copy saved.'
# Do not leave original unplaced reusable object visible.
bpy.data.objects.remove(donor,do_unlink=True);bpy.context.view_layer.update()
after=fp();assert before==after,(before,after)
report={'status':'ACTUAL R6 RESERVED POCKET BAG PLACEMENT EXPERIMENT NOT AAA','source_model_sha256':dig(SRC),'corrected_donor_blend_sha256':dig(D_PATH),'official_CC0':OF['official_asset_url'],'author':OF['authors'],'removed_procedural_objects':sorted(removed),'donor_dimensions':list(dim),'donor_triangles':4482,'donor_original_native_graph_rebound':use,'packed_role_sha256':{r:OF['files'][rel]['sha256'] for r,rel in roles.items()},'unchanged_scene_except_4_procedural_bag_objects_fingerprint':before,'actual_after':after,'sidewalk_wall_front':wallfront,'sidewalk_curb_inner':curb_inner,'source_original_bags_bounds':old_bbox,'bounded_reject_diagnostics':dict(FAIL),'placement':[dict({'name':o.name},**p) for o,p in instances],'main_route_clear_x':PM['main_route_clear_x'],'minimum_separation_from_main_route_common_units':min(p['route_separation_common_units'] for o,p in instances),'pocket_manifest_sha256':dig(a.pockets_manifest),'note':'No real Roblox avatar/nav clearance certification. Geometry bounding boxes and low-contact native downward rays only; no prior corrected normals redone or changed. A single donor is acceptable if second is blocked. The two R6 measured reserved envelopes are separate from the original main-alley procedural bag sites. Original provisional pair removed.'}
json.dump(report,open(OUT.parent/'bag_placement_receipt.json','w'),indent=2)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True)
print('BAG_PLACEMENT_SAVED',len(instances),before,flush=True)
