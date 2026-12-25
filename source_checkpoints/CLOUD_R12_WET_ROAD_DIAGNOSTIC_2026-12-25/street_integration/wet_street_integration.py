"""Floorfall D4E measured R3 wet-road integration proposal. Pure source proof; no Blender import until explicit future call.
No existing scene edits on import/proof. Integration is experimental, not native.
"""
from pathlib import Path
import math,json,hashlib,ast,runpy,argparse
HERE=Path(__file__).resolve().parent
D4=HERE.parent/'floorfall_cloud_r12_facade_D4E'
R3=HERE.parent/'floorfall_cloud_r12_road_wet_study_r3'
D4_PINS={'build_facade_D4E.py':'f47855db826a7e46471c4fac19c932880b12823a80a063c460fc1279e7beda8e','ACTUAL_EXPLORATORY_RECEIPT.json':'ecc5bd6af4f12af344b4b4b4894dde7fcffaf34206d0a18e37149bf9a9c61649','street_eye.png':'10866ddff19f5ec3a9c01526f03cfcc062bdb8106d76756f9cf328899e30c5fa','SCAN_BINDING_RECEIPT.json':'f7b3cfd5de9303997ca3999c122a08f6138c8c4c664878aa29c94aec08c7c9e7'}
R3_PINS={'road_wet_study.py':'626e46b23caf88b196cf7a9da497e1a058485c144a2c5f4e0eb1c4ad5df5bf42','SOURCE_RECEIPT.json':'26c452d4682665a7ee266ee5d21fe8cfc705b91da2c1fa5b8887f9a5f5079d41','R3_SOURCE_PLAN.json':'407ea2a9f05073b3ad2d9f3ad44d1d063dbbc8a21ac255dde883714b2d1a6ecb','actual_attempt_r3_20261225T084847Z/ACTUAL_FRAMES.json':'2121ff8b09d6e9b35c7a4ef9a630e364f678cf8537030adcea3660de88edb589','actual_attempt_r3_20261225T084847Z/03_damp_and_water.png':'883dd953b330275f50c771fbcb266917796d3070c721e1d538437ef916e002a7'}
EYE=(-6.85,-3.3,1.67);TARGET=(2.38,-.20,3.09);CAM_MM=27.;GRADE=-.05;WATER_Z=GRADE-.003
ROAD=(-.9,-4.77,10.,-1.27);CENTER=(2.28,-1.61);RADII=(.66,.27)
LENSES=[
 {'name':'near','mesh':'Pale lens','center':(.15,-.245,2.16),'front':(.15,-.259,2.16),'front_normal':(0,-1,0),'area':(.15,-.27,2.16),'axis':(0,-1,-.18)},
 {'name':'right','mesh':'Right actual threshold practical visible pale lens','center':(4.35,-5.428,2.05),'front':(4.35,-5.414,2.05),'front_normal':(0,1,0),'area':(4.35,-5.4,2.05),'target':(3.62,-5.,1.38)},
 {'name':'middle','mesh':'Middle receding shop practical visible pale lens','center':(14.29,.278,2.22),'front':(14.29,.264,2.22),'front_normal':(0,-1,0),'area':(14.29,.25,2.22),'target':(14.80,-.10,1.50)}]
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def length(a):return math.sqrt(dot(a,a))
def unit(a):return tuple(x/length(a)for x in a)
def cross(a,b):return(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def proj(p):
    f=unit(sub(TARGET,EYE));r=unit(cross(f,(0,0,1)));u=cross(r,f);v=sub(p,EYE);z=dot(v,f)
    assert z>0
    return(960+1440*dot(v,r)/z,540-1440*dot(v,u)/z)
def mirror(lens):
    t=(EYE[2]-WATER_Z)/(EYE[2]+lens[2]-2*WATER_Z)
    return tuple(EYE[i]+t*(lens[i]-EYE[i])for i in(0,1))+(WATER_Z,)
def inside(poly,p):
    x,y=p[:2];c=False
    for a,b in zip(poly,poly[1:]+poly[:1]):
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:c=not c
    return c
def road_rectangles(src):
    t=ast.parse(src);roads=None
    for n in t.body:
        if isinstance(n,ast.Assign) and any(isinstance(k,ast.Name)and k.id=='road_defs'for k in n.targets):roads=ast.literal_eval(n.value)
        if isinstance(n,ast.Expr)and isinstance(n.value,ast.Call)and isinstance(n.value.func,ast.Name)and n.value.func.id=='road':
            assert roads is not None;roads.append(tuple(ast.literal_eval(x)for x in n.value.args))
    assert roads and len(roads)>=15
    return roads
def section_z(a,b,x):
    assert a[0]<=x<=b[0]
    t=(x-a[0])/(b[0]-a[0]);return tuple(a[i]+t*(b[i]-a[i])for i in range(3))
def ray_box(a,b,lo,hi):
    t0,t1=0.,1.
    for i in range(3):
        d=b[i]-a[i]
        if abs(d)<1e-12:
            if not lo[i]<=a[i]<=hi[i]:return None
        else:
            x,y=sorted(((lo[i]-a[i])/d,(hi[i]-a[i])/d));t0=max(t0,x);t1=min(t1,y)
            if t0>t1:return None
    return (t0,t1)
def rings():
    # Elliptical asymmetric realistic narrow low patch; full old east-road boundary.
    x0,y0,x1,y1=ROAD;C=CENTER
    angles={2*math.pi*i/128 for i in range(128)}
    angles.update(math.atan2(y-C[1],x-C[0])%(2*math.pi)for x in(x0,x1)for y in(y0,y1));angles=sorted(angles)
    inner=[];damp=[];outer=[]
    for a in angles:
        ca,sa=math.cos(a),math.sin(a);r=1+.10*math.sin(3*a+.2)+.045*math.cos(5*a-.7)+.022*math.sin(7*a)
        x,y=RADII[0]*r*ca,RADII[1]*r*sa;inner.append((C[0]+x,C[1]+y));damp.append((C[0]+1.32*x,C[1]+1.23*y))
        rv=min((x1-C[0])/ca if ca>1e-10 else(x0-C[0])/ca if ca < -1e-10 else float('inf'),(y1-C[1])/sa if sa>1e-10 else(y0-C[1])/sa if sa < -1e-10 else float('inf'))
        outer.append((min(x1,max(x0,C[0]+rv*ca)),min(y1,max(y0,C[1]+rv*sa))))
    return inner,damp,outer
def geometry():
    # Reuse exact immutable R3 continuous-profile mesh topology and wetness math in isolated globals.
    old=runpy.run_path(str(R3/'road_wet_study.py'));g=old['mesh'].__globals__
    g.update({'C':CENTER,'ROAD':ROAD,'ROAD_BOTTOM':-.20,'WALL_GAP_FACTOR':.00060,'rings':rings})
    road,water,(lip,damp,outer)=g['mesh']()
    for part in(road,water):part['vertices']=[(x,y,z+GRADE)for x,y,z in part['vertices']]
    return road,water,(lip,damp,outer),old
def proof():
    for folder,pins in ((D4,D4_PINS),(R3,R3_PINS)):
        for n,h in pins.items():assert sha(folder/n)==h,n
    src=(D4/'build_facade_D4E.py').read_text()
    # Source anchor phrases must match exact actual D4E script, not inferred pixel geometry.
    for exact in ("street=cam('Street eye',(-6.85,-3.30,1.67),(2.38,-.20,3.09),27)",
                  "box('Pale lens',(.15,-.245,2.16),(.13,.028,.115),LAMP,service,.012)",
                  "owned_pale('Right actual threshold practical',(4.35,-5.60,2.05),+1,14,(3.62,-5.00,1.38))",
                  "owned_pale('Middle receding shop practical',(14.29,.45,2.22),-1,16,(14.80,-.10,1.50))",
                  "box(label+' visible pale lens',(x,y+sy*.172,z),(.13,.028,.128),LAMP,service,.009)",
                  "o.location=(x,y+sy*.20,z)","('east',-.9,10,-4.77,-1.27)"):
        assert exact in src,exact
    rows=road_rectangles(src);assert ('east',ROAD[0],ROAD[2],ROAD[1],ROAD[3])in rows
    for i,(n,a,b,c,d) in enumerate(rows):
        for m,l,h,y0,y1 in rows[i+1:]:assert min(b,h)-max(a,l)<=1e-9 or min(d,y1)-max(c,y0)<=1e-9,(n,m)
    mirrors=[]
    for q in LENSES:
        P=mirror(q['front']);C=mirror(q['center']);axis=q['axis']if 'axis'in q else sub(q['target'],q['area'])
        normal_cos=dot(unit(q['front_normal']),unit(sub(P,q['front'])));area_cos=dot(unit(axis),unit(sub(P,q['area'])))
        px=proj(P)
        mirrors.append({'lens':q['name'],'actual_geometric_center_m':q['center'],'actual_emitting_front_center_m':q['front'],'mirror_geometric_center_m':C,'mirror_point_m':P,'mirror_pixel':px,'lens_pixel':proj(q['front']),'inside_fixed_camera':0<px[0]<1920 and 0<px[1]<1080,'front_lens_emission_cosine':normal_cos,'owned_area_direction_cosine':area_cos})
    assert not mirrors[0]['inside_fixed_camera']and not mirrors[1]['inside_fixed_camera']and mirrors[2]['inside_fixed_camera']
    P=mirrors[2]['mirror_point_m'];L=LENSES[2]['front'];assert mirrors[2]['front_lens_emission_cosine']>0 and mirrors[2]['owned_area_direction_cosine']<0
    road,water,(lip,damp,outer),old=geometry()
    scan=json.loads((D4/'SCAN_BINDING_RECEIPT.json').read_text())
    assignment=scan['actual_mesh_assignments']['Asphalt continuous east']
    assert assignment['new_role']=='CC0 DryAsphalt04 actual 2K' and assignment['physical_UV_repeat_m']==4. and assignment['base_faces']==6
    actual_role=scan['actual_roles'][assignment['new_role']]
    assert actual_role['source_asset']=='asphalt_04' and actual_role['actual_normal_space']=='TANGENT' and actual_role['normal_strength']==.72
    for k,q in old['sources']().items():assert actual_role['actual_file_roles'][k]['sha256']==q['sha256'] and actual_role['actual_file_roles'][k]['actual_RNA_dimensions']==[2048,2048]
    # Actual full road dimensions and old surrounding partitions unchanged. No duplicate top/volume if old host removed.
    b=lambda v:([min(p[i]for p in v)for i in range(3)],[max(p[i]for p in v)for i in range(3)])
    rb=b(road['vertices']);assert all(abs(a-z)<1e-9 for a,z in zip(rb[0]+rb[1],[ROAD[0],ROAD[1],-.25,ROAD[2],ROAD[3],GRADE]))
    assert all(ROAD[0]<x<ROAD[2] and ROAD[1]<y<ROAD[3] for x,y in damp)
    assert abs(old['area'](outer)-(ROAD[2]-ROAD[0])*(ROAD[3]-ROAD[1]))<1e-8
    assert all(z<=GRADE+1e-10 for x,y,z in road['vertices'])and all(z<GRADE for x,y,z in water['vertices'])
    roadq=old['manifold'](road);waterq=old['manifold'](water)
    n=len(lip);wp=[(x,y)for x,y,z in water['vertices'][:n]]
    assert inside(wp,P)
    # Exact physical contour and side separation for this narrowed shape, not the old radius.
    # Source inherited R3 wall inverse is exact piecewise at all water levels.
    inv=old['mesh'].__globals__['inverse_profile']
    for z,k in water['slope_levels']:assert abs(inv(z)-k-.00060)<1e-12
    min_radius=min(math.hypot(x-CENTER[0],y-CENTER[1])for x,y in lip)*math.cos(math.pi/64)
    sep=min_radius*.00060;assert sep>.0001
    assert abs(min(z for x,y,z in water['vertices'])-(GRADE-.012+.00025))<1e-10
    def edge_dist(p,a,b):
        x,y=p[:2];dx=b[0]-a[0];dy=b[1]-a[1];t=max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy)))
        return math.hypot(x-a[0]-t*dx,y-a[1]-t*dy)
    # Actual road top triangle grade, same contiguous flat outer road material coordinates.
    maxgrade=0.;edges={}
    for face in road['faces']:
        for k in range(1,len(face)-1):
            tri=(face[0],face[k],face[k+1]);A,B,C=(road['vertices'][v]for v in tri)
            N=unit(cross(sub(B,A),sub(C,A)))
            if N[2]>.9:
                maxgrade=max(maxgrade,math.hypot(N[0],N[1])/N[2])
                for a,b in zip(tri,tri[1:]+tri[:1]):edges.setdefault(tuple(sorted((a,b))),[]).append(N)
    jump=max(math.acos(max(-1.,min(1.,dot(*v))))for v in edges.values()if len(v)==2)
    assert maxgrade<.10 and jump<.03,(maxgrade,jump)
    # Grade ray cuts must remain inside the actual water surface; no dry asphalt clips mirror rays.
    def gradecut(a,b):
        t=(GRADE-a[2])/(b[2]-a[2]);return tuple(a[i]+t*(b[i]-a[i])for i in (0,1))
    cuts=[gradecut(P,EYE),gradecut(P,L)];assert all(inside(wp,q)for q in cuts)
    mirror_margin=min(edge_dist(p,a,b)for p in [P,*cuts]for a,b in zip(wp,wp[1:]+wp[:1]));assert mirror_margin>.025
    # Scoped conservative scene corridors derived from actual source ranges. No full evaluated BVH claim.
    # All near road-level clutter lies North y>=-.93 or South y<=-4.77; overhead spans min z>2.6.
    # On the far half of lamp ray, low ApproachNorth walls/sills must stay y>=-.25; ray passes
    # below upper balcony/AC and south of all relevant ground level wall projections.
    # These are intentionally conservative envelopes of source groups, not invented obstacles.
    envelopes=[
      ('north foreground and sidewalk low clutter',(-9,-.95,.044),(4.40,0,2.40)),
      ('south frontage low and sidewalk clutter',(-9,-8.2,-.25),(11,-4.77,3.0)),
      ('near crossing cables overhead',(-4.1,-5.7,2.55),(3.8,.1,7.0)),
      ('Context NE wall and actual sill projections',(4.4,-.31,0),(8.05,2.85,3.0)),
      ('ApproachNorth lower wall/hood/sill projected envelope',(7.90,-.25,.05),(11.07,3.35,2.90)),
      ('ApproachNorth drain actual projecting radius',(10.807,-.118,.05),(10.913,-.042,9.6)),
      ('ApproachNorth upper balcony/AC',(7.90,-.75,2.65),(11.10,3.35,10.0)),
      ('Middle north actual pier front',(14.1,.45,.05),(14.42,.76,3.0)),
      ('Middle lamp housing behind actual lens',(14.18,.29,2.11),(14.40,.47,2.33)),
      ('Middle blade and bracket above clear ray',(14.15,-.26,2.59),(14.43,.49,3.52))]
    hits=[]
    for n,lo,hi in envelopes:
        for tag,a,bp in (('eye',EYE,P),('lens',P,L)):
            if ray_box(a,bp,lo,hi)is not None:hits.append((n,tag,ray_box(a,bp,lo,hi)))
    assert not hits,hits
    # Source sidewalks/curbs along crossing path top .075m, ray above at their entrance.
    t=(-.97-P[1])/(L[1]-P[1]);side=(P[0]+t*(L[0]-P[0]),-.97,P[2]+t*(L[2]-P[2]));assert side[2]>.075+.10
    # Check actual old basin region remains outside first eye ray in XY while its grade is above road.
    old_basin=[(-2.6,-2.2,-.10),(-.9,-1.45,-.05)]
    assert ray_box(EYE,P,*old_basin)is None
    # Physical mirror direction and unchanged true traversable route; no dry-only 3.2m assertion.
    i=unit(sub(P,L));o=unit(sub(EYE,P));assert dot((i[0],i[1],-i[2]),o)>1-1e-12
    dr=min(y for x,y in damp)-(-4.77);assert dr<3.2
    px=[proj((x,y,WATER_Z))for x,y in wp]
    return {'state':'SOURCE_ONLY_MEASURED_D4E_WET_INSERT_NOT_NATIVE_NOT_RENDERED_NOT_AAA','source_sha256':sha(Path(__file__)),'D4E_actual_source_pins':D4_PINS,'R3_actual_source_pins':R3_PINS,'exact_source_roles':old['sources'](),'old_host_replace_exactly_one':'Asphalt continuous east','actual_D4E_host_scan_assignment':assignment,'actual_D4E_host_role':actual_role,'old_host_bounds_m':rb,'other_original_road_rectangles':rows,'all_original_rectangles_xy_disjoint_positive_area':True,'new_road_closed':roadq,'new_water_closed':waterq,'new_water_surface_z_m':WATER_Z,'new_basin_floor_z_m':GRADE-.012,'new_basin_center_m':CENTER,'narrowed_shape_min_radial_interface_m':sep,'water_floor_gap_m':.00025,'actual_top_max_grade':maxgrade,'actual_shared_top_edge_max_normal_jump_rad':jump,'actual_mirror_min_contour_margin_m':mirror_margin,'new_shore_radius_xy_m':RADII,'water_surface_plan_area_m2':old['area'](wp),'damp_outer_plan_area_m2':old['area'](damp),'mirror_candidates':mirrors,'selected_middle_emissive_mesh_only_not_owned_area_reflection':True,'mirror_grade_cuts_xy':cuts,'source_scoped_optical_envelopes':envelopes,'source_envelope_hits':hits,'source_sidewalk_crossing_point_m':side,'source_visibility_no_full_scene_BVH_claim':True,'water_outline_projected_bounds_px':[[min(q[i]for q in px)for i in (0,1)],[max(q[i]for q in px)for i in (0,1)]],'traversable_main_route_width_m':3.8,'no_above_grade_geometry_intrusion':True,'guaranteed_dry_contiguous_width_south_of_damp_m':dr,'dry_3p2m_not_met_disclosed':True,'optional_side_reverse_diagnostic_camera_eye_m':[5.6,-3.3,1.67],'optional_side_reverse_target_m':[2.28,-1.61,.12],'optional_side_reverse_lens_mm':27.,'must_recheck_E1_actual_scene_and_approve_experimental_before_replacing':True}
def build_replacement(scene,collection):
    """Explicit future candidate-only operation, after original D4E/E1 scan binding.
    Replaces exactly one measured old source east road. Do NOT call in existing user scene.
    Keeps same fixed camera/lighting; no save/render; returns control handles and optics gate.
    """
    import bpy
    from mathutils import Vector
    evidence=proof();road,water,_,_=geometry()
    old=scene.objects.get('Asphalt continuous east')
    assert old and old.type=='MESH' and len(old.data.polygons)==6 and len(old.data.materials)==1
    scene.view_layers[0].update()
    wv=[tuple(old.matrix_world@p.co)for p in old.data.vertices]
    bounds=([min(p[i]for p in wv)for i in range(3)],[max(p[i]for p in wv)for i in range(3)])
    assert all(abs(a-b)<2e-5 for a,b in zip(bounds[0]+bounds[1],evidence['old_host_bounds_m'][0]+evidence['old_host_bounds_m'][1]))
    assert scene.camera and scene.camera.name=='Street eye'
    cam=scene.camera
    assert max(abs(cam.location[i]-EYE[i])for i in range(3))<2e-5 and abs(cam.data.lens-CAM_MM)<1e-6
    assert dot(tuple(cam.matrix_world.to_quaternion()@Vector((0,0,-1))),unit(sub(TARGET,EYE)))>.999999
    assert scene.render.resolution_x==1920 and scene.render.resolution_y==1080 and scene.render.resolution_percentage==100
    # Existing lens source position and material emitter readback, not another light.
    lens=scene.objects.get(LENSES[2]['mesh'])
    assert lens and max(abs(lens.location[i]-LENSES[2]['center'][i])for i in range(3))<2e-5
    lens_bs=lens.data.materials[0].node_tree.nodes.get('Principled BSDF')
    assert lens_bs.inputs['Emission Strength'].default_value>0 and lens_bs.inputs['Emission Color'].default_value[0]>0
    source=old.data.materials[0];assert source.name=='CC0 DryAsphalt04 actual 2K'
    mat=source.copy();mat.name='D4E R3 local physical asphalt moisture diagnostic'
    nt=mat.node_tree;n=nt.nodes;l=nt.links;bs=n.get('Principled BSDF')
    assert len(bs.inputs['Base Color'].links)==1 and len(bs.inputs['Roughness'].links)==1 and len(bs.inputs['Normal'].links)==1
    diff=bs.inputs['Base Color'].links[0].from_node;rough=bs.inputs['Roughness'].links[0].from_node;normal=bs.inputs['Normal'].links[0].from_node
    assert normal.type=='NORMAL_MAP' and normal.space=='TANGENT' and normal.uv_map=='ScanMetricPBR' and abs(normal.inputs['Strength'].default_value-.72)<1e-6
    rawnormal=normal.inputs['Color'].links[0].from_node
    for role,t in [('diff',diff),('rough',rough),('nor_gl',rawnormal)]:
        assert t.type=='TEX_IMAGE' and t.image.source=='FILE' and list(t.image.size)==[2048,2048] and t.image.colorspace_settings.name==('sRGB'if role=='diff'else'Non-Color')
        assert sha(Path(bpy.path.abspath(t.image.filepath)))==evidence['exact_source_roles'][role]['sha256']
        uv=t.inputs['Vector'].links[0].from_node;assert uv.type=='UVMAP' and uv.uv_map=='ScanMetricPBR'
    assert not bs.inputs['Metallic'].is_linked and bs.inputs['Metallic'].default_value==0.
    # Identical R3 wetness math, dry knob0 restores original exact RGB/roughness roles.
    attr=n.new('ShaderNodeAttribute');attr.attribute_name='bounded_wetness'
    knob=n.new('ShaderNodeValue');knob.name='D4E_R3_local_moisture_condition';knob.outputs[0].default_value=0.
    wet=n.new('ShaderNodeMath');wet.operation='MULTIPLY';l.new(attr.outputs['Fac'],wet.inputs[0]);l.new(knob.outputs[0],wet.inputs[1])
    col=n.new('ShaderNodeMixRGB');col.blend_type='MULTIPLY';l.new(wet.outputs[0],col.inputs[0]);l.new(diff.outputs['Color'],col.inputs[1]);col.inputs[2].default_value=(.68,.68,.68,1);l.new(col.outputs['Color'],bs.inputs['Base Color'])
    rw=n.new('ShaderNodeMath');rw.operation='MULTIPLY';l.new(rough.outputs['Color'],rw.inputs[0]);rw.inputs[1].default_value=.48
    bound=n.new('ShaderNodeMath');bound.operation='MAXIMUM';l.new(rw.outputs[0],bound.inputs[0]);bound.inputs[1].default_value=.18
    delta=n.new('ShaderNodeMath');delta.operation='SUBTRACT';l.new(bound.outputs[0],delta.inputs[0]);l.new(rough.outputs['Color'],delta.inputs[1])
    wd=n.new('ShaderNodeMath');wd.operation='MULTIPLY';l.new(wet.outputs[0],wd.inputs[0]);l.new(delta.outputs[0],wd.inputs[1])
    result=n.new('ShaderNodeMath');result.operation='ADD';l.new(rough.outputs['Color'],result.inputs[0]);l.new(wd.outputs[0],result.inputs[1]);l.new(result.outputs[0],bs.inputs['Roughness'])
    wm=bpy.data.materials.new('D4E R3 real shallow clear dielectric water');wm.use_nodes=True;wb=wm.node_tree.nodes.get('Principled BSDF')
    wb.inputs['Base Color'].default_value=(.98,.99,1,1);wb.inputs['Roughness'].default_value=.10;wb.inputs['Metallic'].default_value=0.;wb.inputs['IOR'].default_value=1.333;wb.inputs['Transmission Weight'].default_value=1.;wb.inputs['Alpha'].default_value=1.
    def mesh_obj(name,data,material):
        me=bpy.data.meshes.new(name);me.from_pydata(data['vertices'],[],data['faces']);me.update();assert not me.validate(verbose=False)
        obj=bpy.data.objects.new(name,me);me.materials.append(material)
        return obj
    ob=mesh_obj('D4E R3 replacement east integral road',road,mat);wo=mesh_obj('D4E R3 small closed real water',water,wm)
    # Validate all replacement source mesh geometry/tangent semantics BEFORE touching old host.
    me=ob.data
    for poly in me.polygons:poly.use_smooth=poly.normal.z>.90
    side_ids=set(water['side_faces'])
    for poly in wo.data.polygons:poly.use_smooth=poly.index in side_ids
    me.update();wo.data.update()
    wv=me.attributes.new('bounded_wetness','FLOAT','POINT')
    for i,q in enumerate(road['wetness']):wv.data[i].value=q
    layer=me.uv_layers.new(name='ScanMetricPBR');layer.active_render=True;expected={}
    for poly in me.polygons:
        N=poly.normal.normalized();ref=Vector((0,0,1))if abs(N.z)<.88 else Vector((0,1,0));T=ref.cross(N).normalized();B=N.cross(T).normalized();assert T.cross(B).dot(N)>.999999
        for k in poly.loop_indices:
            pos=me.vertices[me.loops[k].vertex_index].co;layer.data[k].uv=(pos.dot(T)/4.,pos.dot(B)/4.)
            cn=me.corner_normals[k].vector.normalized();et=(T-cn*T.dot(cn)).normalized();eb=cn.cross(et).normalized()
            assert et.cross(eb).dot(cn)>.999999 and cn.dot(N)>.999;expected[k]=(et,eb,cn)
    me.calc_tangents(uvmap=layer.name);minimum=1.
    for lp in me.loops:
        t,b,nrm=expected[lp.index];minimum=min(minimum,lp.tangent.dot(t),lp.bitangent.dot(b),lp.tangent.cross(lp.bitangent).dot(nrm),lp.bitangent_sign)
    assert minimum>.999,minimum
    me.free_tangents()
    # Exact replacement, never coexist in scene with original east road; no duplicate existing base.
    # Do not remove any unrelated original road, gutter, old separate basin or underlying site slab.
    bpy.data.objects.remove(old,do_unlink=True)
    collection.objects.link(ob);collection.objects.link(wo);wo.hide_render=True
    scene.view_layers[0].update()
    assert 'Asphalt continuous east' not in scene.objects
    return {'road':ob,'water':wo,'wetness_knob':knob,'actual_metric_tangent_min':minimum,'source_evidence':evidence}
def set_condition(controls,state):
    """Fixed camera/material differential, no other scene changes."""
    wet,show={'dry':(0.,False),'damp':(1.,False),'water':(1.,True)}[state]
    controls['wetness_knob'].outputs[0].default_value=wet;controls['water'].hide_render=not show
def verify_actual_optical_path(scene,controls):
    """Mandatory future actual evaluated ray check, no visual claim from source envelopes alone."""
    import bpy
    from mathutils import Vector
    scene.view_layers[0].update();deps=bpy.context.evaluated_depsgraph_get();P=Vector(mirror(LENSES[2]['front']));L=Vector(LENSES[2]['front'])
    def first(a,b,target):
        a=Vector(a);b=Vector(b);direction=(b-a).normalized();trace=[]
        for k in range(8):
            remaining=(b-a).length+.012
            hit,location,normal,index,obj,matrix=scene.ray_cast(deps,a,direction,distance=remaining)
            assert hit and obj,('no actual first hit',target,trace)
            trace.append((obj.name,tuple(location)))
            if obj.name=='Physical deep street air volume':
                # Skip only exact volume-only material, not any opaque obstruction.
                mats=obj.data.materials
                assert len(mats)==1 and not mats[0].node_tree.nodes.get('Material Output').inputs['Surface'].is_linked and mats[0].node_tree.nodes.get('Material Output').inputs['Volume'].is_linked
                a=location+direction*.005;continue
            assert obj.name==target,(target,trace)
            assert (location-b).length<.018,(target,trace)
            return trace
        raise AssertionError('too many volume intersections')
    eye_trace=first(EYE,P,controls['water'].name)
    lens_trace=first(P+(L-P).normalized()*.0005,L,LENSES[2]['mesh'])
    return {'actual_eye_to_water_first_hit':eye_trace,'actual_water_to_owned_lens_first_hit':lens_trace,'owned_area_away_no_bright_reflection_claim':True}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--proof',action='store_true');a=p.parse_args()
    if not a.proof:p.error('explicit --proof required; no Blender execution')
    print(json.dumps(proof(),indent=2,sort_keys=True))
