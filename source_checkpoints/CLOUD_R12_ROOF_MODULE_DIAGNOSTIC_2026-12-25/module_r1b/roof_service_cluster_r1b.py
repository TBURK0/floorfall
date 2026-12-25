"""Distinct exact-source triangulation successor to roof module R1; source only."""
from pathlib import Path
import hashlib,json,importlib.util
from collections import Counter
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'floorfall_cloud_r12_roof_service_cluster'
ORIGINAL_SRC_SHA='0bd9a7088e8ca152fde1d890a99075bdcfcbd1e4b9724c2b475e558420550d14'
ORIGINAL_PROOF_SHA='6bc1aa269db96b7828b12aff3daa7733371a3bfbd5b347f1e1dbc48e5686c36c'
FAIL_LOG=HERE.parent/'floorfall_cloud_r12_roof_service_review'/'actual_20261225T085634_85d025cd-055c-426e-a1dd-25fc94a05f56.log'
FAIL_SHA='634bcf974baa9e07b5d64cff44f34f6c9c053dfb22dd95ef4b76c320628ca56f'
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(OLD/'roof_service_cluster.py')==ORIGINAL_SRC_SHA
assert sha(OLD/'SOURCE_GEOMETRY_RECEIPT.json')==ORIGINAL_PROOF_SHA
assert sha(FAIL_LOG)==FAIL_SHA
spec=importlib.util.spec_from_file_location('exact_original_roof_service',OLD/'roof_service_cluster.py')
original=importlib.util.module_from_spec(spec);spec.loader.exec_module(original)
source_maps=original.source_maps
dot,sub,add,mul,cross,norm,unit=original.dot,original.sub,original.add,original.mul,original.cross,original.norm,original.unit
interior,first_hit,valid,bbox=original.interior,original.first_hit,original.valid,original.bbox

def generate():
    original_parts,seats,host=original.generate();maps=source_maps();parts={}
    for n,p in original_parts.items():
        f=[];charts=[];lineage=[];source_poly_boundary=[]
        period=maps['rusty_metal_04']['physical_width_m']if p['role']=='oxide'else maps['scuffed_cement']['physical_width_m']if p['role']=='repair_concrete'else 1.
        for pi,poly in enumerate(p['f']):
            cuv,U,V,N=original.surface_uv(p,pi,period)
            local_f=[];directed=Counter()
            for i in range(1,len(poly)-1):
                idx=(0,i,i+1);tri=tuple(poly[j]for j in idx)
                chart=tuple(cuv[j]for j in idx)
                # Identical exact authored fan geometry, no evaluated remesh or new vertex.
                a,b,c=(p['v'][j]for j in tri)
                TN=unit(cross(sub(b,a),sub(c,a)));assert dot(TN,N)>1-1e-10
                for x,y in zip(tri,tri[1:]+tri[:1]):directed[x,y]+=1
                f.append(tri);local_f.append(tri);charts.append((chart,U,V,N,period));lineage.append((pi,idx))
            boundary=Counter()
            for (x,y),v in directed.items():
                d=v-directed[y,x]
                if d>0:boundary[x,y]=d
            assert boundary==Counter(zip(poly,poly[1:]+poly[:1])),(n,pi)
            source_poly_boundary.append(True)
        assert len(f)==p['triangles']==len(charts)==len(lineage)
        vol,tr=valid(p['v'],f);assert tr==p['triangles'] and vol==p['volume'] and bbox(p['v'])==p['bounds']
        parts[n]=dict(p,f=f,charts=charts,source_face_lineage=lineage,source_ordered_boundary_preserved=all(source_poly_boundary))
    return parts,seats,host

def surface_uv(part,face_id,period):
    uv,U,V,N,expected=part['charts'][face_id]
    assert period==expected
    return uv,U,V,N

def proof():
    old=json.loads((OLD/'SOURCE_GEOMETRY_RECEIPT.json').read_text())
    assert json.loads(json.dumps(original.proof()))==old
    original_parts,old_seats,old_host=original.generate();parts,seats,host=generate()
    assert old_seats==seats and old_host==host and set(parts)==set(original_parts)
    count=0;minimum=1.;maxerr=0.;details={}
    for n,p in parts.items():
        a=original_parts[n];assert p['v']==a['v']and p['role']==a['role']and p['bounds']==a['bounds']and p['volume']==a['volume']
        assert p['source_ordered_boundary_preserved'] and all(len(f)==3 for f in p['f'])
        assert p['f']==[tuple(q[i]for i in (0,k,k+1))for q in a['f']for k in range(1,len(q)-1)]
        for j,tri in enumerate(p['f']):
            pi,ids=p['source_face_lineage'][j];uv,U,V,N,period=p['charts'][j]
            raw,*basis=original.surface_uv(a,pi,period)
            assert tuple(raw[i]for i in ids)==uv and [U,V,N]==basis
            x,y,z=(p['v'][i]for i in tri);e1,e2=sub(y,x),sub(z,x);q1,q2=sub(uv[1],uv[0]),sub(uv[2],uv[0])
            det=q1[0]*q2[1]-q1[1]*q2[0];assert det>1e-12
            T=mul(sub(mul(e1,q2[1]),mul(e2,q1[1])),1/det);B=mul(sub(mul(e2,q1[0]),mul(e1,q2[0])),1/det)
            minimum=min(minimum,dot(unit(T),U),dot(unit(B),V),dot(cross(unit(T),unit(B)),N))
            maxerr=max(maxerr,norm(sub(T,mul(U,period))),norm(sub(B,mul(V,period))));count+=1
        details[n]={'original_polygons':len(a['f']),'exact_fan_triangles':len(p['f']),'source_vertices':len(p['v']),'role':p['role'],'ordered_parent_polygon_boundaries_preserved':True,'per_triangle_original_UV_corner_chart_equal':True,'signed_volume_delta_m3':0.}
    assert count==4800 and minimum>1-1e-10 and maxerr<1e-7
    # Physical witnesses and original rays replay against explicit triangle source.
    for n,parent,w in seats:
        A=parts[n];B=host if parent=='VIRTUAL_ROOF'else parts[parent]
        ia,da=interior(w,A);ib,db=interior(w,B);assert ia and ib and min(da,db)>.0002
    for k in ('actual_louver_open_rays','actual_louver_blocked_rays'):
        for row in old[k]:
            assert json.loads(json.dumps(first_hit(parts,row['origin'],(0,1,0))))==row['first_hit']
    return dict(old,source_sha256=sha(Path(__file__)),state='SOURCE_ONLY_EXACT_FAN_TRIANGLES_NOT_NATIVE_NOT_RENDERED_NOT_AAA',
      exact_original_source_sha256=ORIGINAL_SRC_SHA,exact_original_proof_sha256=ORIGINAL_PROOF_SHA,prior_actual_tangent_failure_log_sha256=FAIL_SHA,
      explicit_triangle_source={'per_mesh':details,'all_original_positions_roles_UV_charts_signed_volumes_exact':True,
      'all_source_parent_polygon_oriented_boundaries_exact':True,'all_original_contact_and_louver_ray_witnesses_preserved':True,
      'triangles':count,'min_signed_tangent_bitangent_dot':minimum,'max_metric_derivative_error_m':maxerr,'actual_blender_tangent_gate_pending':True})
def build_bpy(scene,origin=(0.,0.,0.),yaw_radians=0.):
    """Explicit future call. Separate collection, translated/rotated local module only.
    No virtual roof object, no scene reset, save, render, export or existing source edits.
    """
    import bpy
    from mathutils import Vector
    maps=source_maps();parts,_,_=generate()
    coll=bpy.data.collections.new('Floorfall roof service cluster R1B EXPLICIT TRIANGLE SOURCE STUDY');scene.collection.children.link(coll)
    anchor=bpy.data.objects.new('Roof service local metric origin',None);coll.objects.link(anchor);anchor.location=origin;anchor.rotation_euler.z=yaw_radians
    def material(name,role,col,rough,metal,asset=None,strength=.40):
        m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*col,1);n=m.node_tree.nodes;l=m.node_tree.links;bs=n.get('Principled BSDF')
        bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
        if asset:
            cfg=maps[asset];uv=n.new('ShaderNodeUVMap');uv.uv_map='ScanMetricPBR';tx={}
            for r,row in cfg['roles'].items():
                im=bpy.data.images.load(str(HERE.parent/row['relative_path']),check_existing=False);im.colorspace_settings.name='sRGB'if r=='diff'else'Non-Color'
                assert list(im.size)==[2048,2048] and im.source=='FILE' and im.packed_file is None
                t=n.new('ShaderNodeTexImage');t.image=im;t.extension='REPEAT';t.projection='FLAT';l.new(uv.outputs['UV'],t.inputs['Vector']);tx[r]=t
            l.new(tx['diff'].outputs['Color'],bs.inputs['Base Color']);l.new(tx['rough'].outputs['Color'],bs.inputs['Roughness'])
            no=n.new('ShaderNodeNormalMap');no.space='TANGENT';no.uv_map='ScanMetricPBR';no.inputs['Strength'].default_value=strength;l.new(tx['nor_gl'].outputs['Color'],no.inputs['Color']);l.new(no.outputs['Normal'],bs.inputs['Normal'])
            if 'metal'in tx:l.new(tx['metal'].outputs['Color'],bs.inputs['Metallic'])
            else:assert bs.inputs['Metallic'].default_value==0 and not bs.inputs['Metallic'].is_linked
        else:
            # Explicit scalar procedural study finishes, not CC0 or weather scan claims.
            tc=n.new('ShaderNodeTexCoord');tc.object=anchor;noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=3.4 if role=='concrete'else 6.0;noise.inputs['Detail'].default_value=3.;l.new(tc.outputs['Object'],noise.inputs['Vector'])
            ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.15;ramp.color_ramp.elements[0].color=(*(q*.65 for q in col),1);ramp.color_ramp.elements[1].position=.85;ramp.color_ramp.elements[1].color=(*(q*1.15 for q in col),1);l.new(noise.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs['Color'],bs.inputs['Base Color'])
            det=n.new('ShaderNodeTexNoise');det.inputs['Scale'].default_value=58. if role=='concrete'else 90.;l.new(tc.outputs['Object'],det.inputs['Vector'])
            bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.28;bump.inputs['Distance'].default_value=.008 if role=='concrete'else .003;l.new(det.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],bs.inputs['Normal'])
        return m
    mats={'oxide':material('CC0 rusty steel localized roof hardware','oxide',(.18,.13,.10),.75,.6,'rusty_metal_04',.45),
          'repair_concrete':material('CC0 scuffed cement localized plinth and repair','repair_concrete',(.35,.32,.28),.79,0.,'scuffed_cement',.35),
          'concrete':material('Roof aged mineral cast procedural study','concrete',(.23,.24,.22),.84,0.),
          'galv':material('Roof tarnished rolled galvanised procedural study','galv',(.21,.23,.22),.67,.76),
          'paint':material('Roof faded grey-green enamel procedural study','paint',(.12,.18,.15),.68,.31),
          'dark':material('Louver deep interior receiver procedural study','dark',(.07,.075,.065),.86,0.)}
    for name,p in parts.items():
        me=bpy.data.meshes.new(name);me.from_pydata(p['v'],[],p['f']);me.update();assert not me.validate(verbose=False)
        assert all(len(q.vertices)==3 and not q.use_smooth for q in me.polygons)
        ob=bpy.data.objects.new(name,me);coll.objects.link(ob);ob.location=origin;ob.rotation_euler.z=yaw_radians;me.materials.append(mats[p['role']])
        uv=me.uv_layers.new(name='ScanMetricPBR');uv.active_render=True;expected={}
        period=maps['rusty_metal_04']['physical_width_m']if p['role']=='oxide'else maps['scuffed_cement']['physical_width_m']if p['role']=='repair_concrete'else 1.
        for poly in me.polygons:
            coord,U,V,N=surface_uv(p,poly.index,period);assert len(coord)==len(poly.loop_indices) and dot(tuple(poly.normal),N)>.99999
            for li,xy in zip(poly.loop_indices,coord):uv.data[li].uv=xy;expected[li]=(U,V,N)
        me.calc_tangents(uvmap=uv.name)
        for loop in me.loops:
            U,V,N=expected[loop.index];T=tuple(loop.tangent);B=tuple(loop.bitangent)
            assert min(dot(T,U),dot(B,V),dot(cross(T,B),N),loop.bitangent_sign)>.999,(name,loop.index)
        me.free_tangents()
    return coll

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--proof',action='store_true');a=p.parse_args();assert a.proof
    print(json.dumps(proof(),indent=2,sort_keys=True))
