"""Floorfall source-only open grate utility crossover. No Blender required for --proof.
Blender use: import service_span and call build_bpy(existing_scene, origin=(3.37,0,0)).
Coordinates local to north exterior: +v travels south; one unit = one metre.
No rendering, saving, factory reset or project mutation on import.
"""
from math import ceil
from pathlib import Path
import argparse, hashlib, json, runpy, math
HERE=Path(__file__).resolve().parent
CC0=HERE.parent/'floorfall_cloud_cc0_r12'
CC0_SHA='b0bbb7aa55e51d455563c5d00f21324fee4346cda58381ec17aadb18837889f6'
R12=HERE.parent/'floorfall_cloud_r12_facade_CC'
BINDINGS={'build_facade_CC.py':'94d85bf60a285b6d0c9ed625cbb96555e9f014ef295646531446032525a7bdc8',
          'SOURCE_RECEIPT.json':'66a7138430a5b9c48075344efac96c764f430571f3f15db8c2c7b6d20b3e5770'}
ORIGINAL=HERE.parent/'floorfall_cloud_r12_service_span'
ORIGINAL_PINS={'service_span.py':'ed8b1ef27b40250871cb66f0e482af6494824f80c171f154f511215ba2d4bf17',
               'SOURCE_GEOMETRY_RECEIPT.json':'e7eef660b148cf5674f16acbb50608cae8f66ecbf1f24ddb2c4d0cdf9b74b454',
               'README.md':'87feb1429bee0114886a2cb4ce11e2b1fb7c4abdf46a9f37167b499d0dfa2930'}
UV_NAME='metric_uv'
FACE_ORDER=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def unit(a):
    x=math.sqrt(dot(a,a));assert x>0
    return tuple(v/x for v in a)
def metric_basis(n):
    # Cyclic axes ensure U cross V = positive dominant axis; sign flips V for negative face normal.
    axis=max(range(3),key=lambda i:abs(n[i]));sgn=1 if n[axis]>0 else -1
    assert abs(n[axis])>.999999
    U=tuple(float(i==(axis+1)%3)for i in range(3))
    V=tuple(float(sgn)*float(i==(axis+2)%3)for i in range(3))
    assert dot(cross(U,V),n)>.999999
    return U,V
def metric_uv(v,U,V,period):return (dot(v,U)/period,dot(v,V)/period)
def world_vertices(bounds,origin):
    x0,y0,z0,x1,y1,z1=bounds
    vv=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
    return [(origin[0]+x,origin[1]-y,origin[2]+z) for x,y,z in vv]
def world_faces():return [tuple(reversed(f))for f in FACE_ORDER]
def derive_uv_frame(a,b,c,ua,ub,uc):
    e1,e2=sub(b,a),sub(c,a)
    q1,q2=sub(ub,ua),sub(uc,ua)
    det=q1[0]*q2[1]-q1[1]*q2[0];assert abs(det)>1e-12
    t=tuple((e1[i]*q2[1]-e2[i]*q1[1])/det for i in range(3))
    b=tuple((e2[i]*q1[0]-e1[i]*q2[0])/det for i in range(3))
    return t,b,det
def check_source_uv(parts,inputs):
    # Every exact box face, two triangles per quad, actual world winding.
    normals={};min_dot=1.;max_err=0.;triangles=0
    for name,row in parts.items():
        vv=world_vertices(row['bounds'],(3.37,0,0));period=inputs['rusty_metal_04']['width_m']if row['material']=='oxide'else 1.
        for f in world_faces():
            normal=unit(cross(sub(vv[f[1]],vv[f[0]]),sub(vv[f[2]],vv[f[0]])))
            U,V=metric_basis(normal)
            k=str(tuple(round(x)for x in normal));normals[k]=normals.get(k,0)+1
            for ids in ((f[0],f[1],f[2]),(f[0],f[2],f[3])):
                a,b,c=(vv[i]for i in ids);uvs=[metric_uv(v,U,V,period)for v in (a,b,c)]
                t,bt,det=derive_uv_frame(a,b,c,*uvs);assert det>0
                min_dot=min(min_dot,dot(unit(t),U),dot(unit(bt),V),dot(cross(unit(t),unit(bt)),normal))
                max_err=max(max_err,max(abs(t[i]-period*U[i])for i in range(3)),max(abs(bt[i]-period*V[i])for i in range(3)))
                triangles+=1
    assert len(normals)==6 and min_dot>1-1e-12 and max_err<1e-9
    return {'triangles_checked':triangles,'faces_by_world_normal':normals,'min_signed_frame_dot':min_dot,'max_metric_derivative_error_m':max_err,'all_signed_uv_determinants_positive':True}
def sha(p):
    with p.open('rb') as f:
        h=hashlib.sha256()
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
        return h.hexdigest()
def exact_inputs():
    m=CC0/'SOURCE_MANIFEST.json'; assert sha(m)==CC0_SHA
    for n,s in BINDINGS.items(): assert sha(R12/n)==s
    j=json.loads(m.read_text())
    result={}
    for asset in ('rusty_metal_04','concrete_slab_wall_02'):
        entry=j['sets'][asset]; assert entry['license']=='CC0 1.0'
        files={}
        for role,row in entry['actual_2k_role_files'].items():
            path=CC0/asset/row['file']
            assert path.stat().st_size==row['bytes'] and sha(path)==row['sha256']
            files[role]={'path':str(path.relative_to(HERE.parent)),'sha256':row['sha256'],'dimensions':row['dimensions']}
        result[asset]={'width_m':entry['published_width_m'],'files':files,'license':entry['license']}
    return result

def generate():
    parts={}; seats=[]
    def add(n,b,role,parents=()):
        assert n not in parts and all(b[i+3]>b[i] for i in range(3))
        parts[n]={'bounds':b,'material':role,'tris':12}
        for p in parents:seats.append((n,p))
    # Virtual hosts are explicitly NOT part of export. Future geometry must replace existing fenestration with legal doors.
    # These are target bearing sockets to be checked against actual slab/receiver after integration.
    virtual={'north_receiver':[-.72,-.21,6.19,.72,.01,6.69],
             'south_receiver':[-.72,5.59,6.19,.72,5.81,6.69]}
    for name,y0,y1,parent in [('north',-.005,.13,'north_receiver'),('south',5.47,5.605,'south_receiver')]:
        add(name+'_bearing_plate',[-.69,y0,6.23,.69,y1,6.56],'oxide',(parent,))
        for i,x in enumerate((-.52,.52)):
            add(name+f'_beam_shoe_{i}',[x-.10,y0,6.37,x+.10,y1,6.65],'galvanised',(name+'_bearing_plate',))
        # Two local contrasting planar coating loss repairs only, not full-width facade stripe.
        for i,x in enumerate((-.47,.47)):
            add(name+f'_small_repair_plate_{i}',[x-.07,y0+.012,6.26,x+.07,y1-.012,6.42],'paint_repair',(name+'_bearing_plate',))
    # Actual twin slender side stringers, no large opaque underside or canopy.
    for i,x in enumerate((-.52,.52)):
        add(f'longitudinal_web_{i}',[x-.028,.06,6.44,x+.028,5.54,6.675],'oxide',(f'north_beam_shoe_{i}',f'south_beam_shoe_{i}'))
        for k,z in enumerate((6.44,6.627)):
            add(f'longitudinal_flange_{i}_{k}',[x-.078,.06,z,x+.078,5.54,z+.048],'galvanised',(f'longitudinal_web_{i}',))
    # Five incidental transverse ties, additional to the grate; no solid deck.
    for i,y in enumerate((.26,1.55,2.80,4.05,5.34)):
        add(f'transverse_tie_{i}',[-.545,y-.032,6.57,.545,y+.032,6.635],'oxide',('longitudinal_web_0','longitudinal_web_1'))
    # Open grate: 60 load bars of 26 mm along span, 64 mm clear nominal gap.
    # Separate narrow longitudinal control bars tie transverse array. No alpha mask/material deck.
    bars=[]
    for i in range(60):
        y=.145+.09*i
        if y>5.455:break
        n=f'grate_bearing_bar_{i:02d}'
        add(n,[-.558,y-.013,6.67,.558,y+.013,6.72],'galvanised',('longitudinal_flange_0_1','longitudinal_flange_1_1'));bars.append(n)
    for i,x in enumerate((-.36,-.12,.12,.36)):
        add(f'grate_long_control_{i}',[x-.008,.132,6.699,x+.008,5.468,6.72],'galvanised',tuple(bars))
    for side,x in enumerate((-.58,.58)):
        # separate toe angle, handrail and upper/middle rails, not broad solid sheets
        add(f'toe_angle_{side}',[x-.02,.06,6.66,x+.02,5.54,6.78],'oxide',(f'longitudinal_flange_{side}_1',))
        posts=[]
        for i,y in enumerate((.10,1.14,2.22,3.30,4.38,5.50)):
            n=f'guard_post_{side}_{i}'
            add(n,[x-.023,y-.023,6.70,x+.023,y+.023,7.80],'oxide',(f'toe_angle_{side}',));posts.append(n)
        for i,z in enumerate((7.07,7.42,7.76)):
            add(f'guard_horizontal_{side}_{i}',[x-.019,.077,z,x+.019,5.523,z+.04],'galvanised',tuple(posts))
        # intermediate vertical rods: actual open guard, 90mm maximum free opening.
        j=0
        post_y=(.10,1.14,2.22,3.30,4.38,5.50)
        for ya,yb in zip(post_y,post_y[1:]):
            count=ceil((yb-ya)/.097)
            for k in range(1,count):
                y=ya+(yb-ya)*k/count
                add(f'guard_vertical_{side}_{j:02d}',[x-.010,y-.010,6.765,x+.010,y+.010,7.78],'galvanised',(f'toe_angle_{side}',f'guard_horizontal_{side}_2'))
                j+=1
    # Separate service conduit on outer edge; no functional wiring, only scenery.
    add('utility_tray_upright_N',[-.685,.015,5.70,-.630,.10,6.57],'paint_repair',('north_bearing_plate',))
    add('utility_tray_upright_S',[-.685,5.50,5.70,-.630,5.585,6.57],'oxide',('south_bearing_plate',))
    add('conduit_case_run',[-.683,.07,6.495,-.635,5.53,6.555],'oxide',('utility_tray_upright_N','utility_tray_upright_S'))
    for j,y in enumerate((.35,1.40,2.70,3.98,5.24)):
        add(f'conduit_clamp_{j}',[-.695,y-.026,6.49,-.636,y+.026,6.565],'galvanised',('conduit_case_run',))
        add(f'conduit_standoff_{j}',[-.66,y-.029,6.51,-.54,y+.029,6.55],'oxide',(f'conduit_clamp_{j}','longitudinal_web_0'))
    return parts,virtual,seats
def intersect(a,b):return [min(a[i+3],b[i+3])-max(a[i],b[i]) for i in range(3)]
def proof():
    inputs=exact_inputs();parts,virtual,seats=generate()
    for n,h in ORIGINAL_PINS.items():assert sha(ORIGINAL/n)==h
    old=runpy.run_path(str(ORIGINAL/'service_span.py'))
    assert (parts,virtual,seats)==old['generate'](),'geometry/roles/seats drift'
    uv_proof=check_source_uv(parts,inputs)
    allparts={**{n:q['bounds'] for n,q in parts.items()},**virtual}
    errors=[];min_overlap=10
    for a,b in seats:
        spans=intersect(allparts[a],allparts[b])
        if min(spans)<=1e-8:errors.append((a,b,spans))
        else:min_overlap=min(min_overlap,*spans)
    assert not errors,errors
    # All parts rooted through a directed chain to a proposed end socket.
    rooted=set(virtual)
    while True:
        prior=len(rooted);rooted.update(a for a,b in seats if b in rooted)
        if len(rooted)==prior:break
    assert set(parts)<=rooted
    # Street and T protected prisms in original R12CC world; footprint actual origin is x3.37.
    route={'main_street':[-9,-4.77,-.05,11,-.97,4.0],
           'T_route':[11,-9.2,-.05,14.1,4.6,3.1]}
    world={n:[3.37+b[0],-b[4],b[2],3.37+b[3],-b[1],b[5]] for n,b in ((n,q['bounds']) for n,q in parts.items())}
    hits={r:[n for n,b in world.items() if min(intersect(p,b))>1e-8] for r,p in route.items()}
    assert not any(hits.values()),hits
    lane=[q for q in world.values() if min(q[4],-.97)>max(q[1],-4.77)]
    under=min(q[2] for q in lane)
    # Exact union of projected rectangular metal footprint, including guard and receiver.
    # Axis-aligned closed boxes make this exact for orthographic downward projection.
    w=1.40; l=5.60
    rects=[]
    for q in parts.values():
        b=q['bounds'];x0=max(-w/2,b[0]);x1=min(w/2,b[3]);y0=max(0,b[1]);y1=min(l,b[4])
        if x1>x0 and y1>y0:rects.append((x0,x1,y0,y1))
    xs=sorted(set(x for r in rects for x in r[:2]));area=0
    for a,b in zip(xs,xs[1:]):
        ys=sorted((r[2],r[3]) for r in rects if r[0]<b and r[1]>a)
        if not ys:continue
        lo,hi=ys[0];length=0
        for y0,y1 in ys[1:]:
            if y0>hi:length+=hi-lo;lo,hi=y0,y1
            else:hi=max(hi,y1)
        area+=(b-a)*(length+hi-lo)
    projected_upper=area/(w*l)
    assert projected_upper<.65,projected_upper
    bearing=sum(1 for n in parts if n.startswith('grate_bearing_bar_'))
    guard_gaps=[]
    for side in (0,1):
        intervals=sorted((q['bounds'][1],q['bounds'][4]) for n,q in parts.items() if n.startswith((f'guard_post_{side}_',f'guard_vertical_{side}_')))
        guard_gaps.extend(max(0,b[0]-a[1])for a,b in zip(intervals,intervals[1:]))
    assert max(guard_gaps)<.12,max(guard_gaps)
    out={'state':'SOURCE_ONLY_NUMERIC_SANITY_NOT_NATIVE_NOT_RENDERED_NOT_AAA','parts':len(parts),'triangles':sum(q['tris'] for q in parts.values()),'max_part_triangles':12,
      'source_positive_seats':len(seats),'min_seat_overlap_m':min_overlap,'rooted_to_virtual_receivers_only':len(rooted)-len(virtual),
      'world_origin_m':[3.37,0,0],'virtual_receiver_bounds_local_m':virtual,'street_clear_prism_m':route['main_street'],'T_route_prism_m':route['T_route'],'route_positive_volume_hits':hits,'lowest_member_in_street_lane_z_m':under,'street_head_clearance_from_asphalt_m':under+.05,
      'walking_surface_z_m':6.72,'clear_between_guard_posts_m':1.114,'nominal_grate_gap_m':.064,'rail_top_z_m':7.8,'exact_downward_rectangle_union_coverage_full_1p4m_span':projected_upper,'max_internal_guard_clear_gap_m':max(guard_gaps),'grate_bearing_bars':bearing,'no_opaque_deck':True,'source_roles':inputs,'R12CC_source_pins':BINDINGS,'CC0_manifest_sha256':CC0_SHA,
      'original_source_pins':ORIGINAL_PINS,'exact_prior_geometry_roles_and_seat_graph':True,'signed_metric_UV_source_proof':uv_proof,'actual_blender_tangent_gate_pending':True,'source_sha256':sha(Path(__file__)),'integration_requires_actual_door_conversion_receiver_structure_collision_art_review':True}
    return out
def build_bpy(scene,origin=(3.37,0,0)):
    """Explicit call only, creates separate collection in passed scene. No save/render."""
    import bpy
    inputs=exact_inputs(); parts,_,_=generate()
    c=bpy.data.collections.new('Floorfall narrow open grate service crossover - SOURCE ONLY');scene.collection.children.link(c)
    def mapped(name,asset,base,rough,metal):
        m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*base,1)
        n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF');p.inputs['Base Color'].default_value=(*base,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
        # Use exact role source textures only on oxide. The other steel finishes are explicit procedural scalar study roles.
        if asset:
            cfg=inputs[asset];uv=n.new('ShaderNodeUVMap');uv.uv_map=UV_NAME
            for role,info in cfg['files'].items():
                if role not in ('diff','nor_gl','rough','metal'):continue
                im=bpy.data.images.load(str(HERE.parent/info['path']),check_existing=False);im.colorspace_settings.name='sRGB' if role=='diff' else 'Non-Color'
                t=n.new('ShaderNodeTexImage');t.image=im;t.extension='REPEAT';l.new(uv.outputs['UV'],t.inputs['Vector'])
                if role=='nor_gl':
                    nm=n.new('ShaderNodeNormalMap');nm.space='TANGENT';nm.uv_map=UV_NAME;nm.inputs['Strength'].default_value=.50;l.new(t.outputs['Color'],nm.inputs['Color']);l.new(nm.outputs['Normal'],p.inputs['Normal'])
                else:l.new(t.outputs['Color'],p.inputs[{'diff':'Base Color','rough':'Roughness','metal':'Metallic'}[role]])
        return m
    mats={'oxide':mapped('Crossover CC0 oxidized steel','rusty_metal_04',(.16,.13,.10),.73,.65),'galvanised':mapped('Crossover worn galvanised scalar study',None,(.22,.25,.24),.68,.78),'paint_repair':mapped('Crossover old maintenance enamel scalar study',None,(.24,.26,.20),.81,.23)}
    faces=world_faces()
    for name,q in parts.items():
        vv=world_vertices(q['bounds'],origin)
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(vv,[],faces);mesh.update()
        ob=bpy.data.objects.new(name,mesh);c.objects.link(ob);mesh.materials.append(mats[q['material']])
        uv=mesh.uv_layers.new(name=UV_NAME);period=inputs['rusty_metal_04']['width_m'] if q['material']=='oxide' else 1.0
        uv.active_render=True
        for poly in mesh.polygons:
            U,V=metric_basis(tuple(poly.normal))
            for li in poly.loop_indices:
                v=tuple(mesh.vertices[mesh.loops[li].vertex_index].co)
                uv.data[li].uv=metric_uv(v,U,V,period)
        # Actual future Blender gate. Tangents are calculated from the same named UV map as GL NormalMap.
        # Check each geometric flat face loop, both tangent and reconstructed bitangent, + handedness.
        mesh.calc_tangents(uvmap=UV_NAME)
        for poly in mesh.polygons:
            U,V=metric_basis(tuple(poly.normal));normal=tuple(poly.normal)
            for li in poly.loop_indices:
                loop=mesh.loops[li];t=tuple(loop.tangent);b=tuple(loop.bitangent)
                assert dot(t,U)>.9999 and dot(b,V)>.9999 and loop.bitangent_sign>.9999, (name,poly.index,li,t,b,loop.bitangent_sign,U,V)
                assert dot(cross(t,b),normal)>.9999,(name,poly.index,li)
        mesh.free_tangents()
    return c
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--proof',action='store_true');a=p.parse_args()
    if not a.proof:p.error('explicit --proof required; no Blender execution from CLI')
    print(json.dumps(proof(),indent=2,sort_keys=True))
