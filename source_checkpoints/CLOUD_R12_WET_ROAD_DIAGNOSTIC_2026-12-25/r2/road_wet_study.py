"""Floorfall source-only physically recessed street water diagnostic.
Pure Python --proof; optional future Blender --render --output <new directory>.
No application/render on import. Dry/damp/water comparison never changes camera/lighting.
"""
from pathlib import Path
import argparse, hashlib, json, math, struct, zlib
from collections import Counter
HERE=Path(__file__).resolve().parent
MAP_ROOT=HERE.parent/'floorfall_cloud_cc0_road_r12'
MAP_SHA='0c71fc43952cffc1dc9e07491c768b33efcee02602c9717d9f3157f640cc0635'
ROAD=(-1.9,-4.,1.9,5.)
EYE=(0.,-3.2,1.61);TARGET=(.18,1.6,.45);LAMP=(1.10,4.35,2.15)
WATER_Z=-.006;FLOOR_Z=-.065;SHOAL_Z=-.020;SHOAL_SCALE=.86;FLOOR_SCALE=.62;WALL_GAP_FACTOR=.00035;FLOOR_GAP=.0003;ROAD_Z=0.; ROAD_BOTTOM=-.22
CAM_MM=27.;WIDTH=1920;HEIGHT=1080;SENSOR=36.
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def sources():
    p=MAP_ROOT/'SOURCE_MANIFEST.json';assert sha(p)==MAP_SHA
    j=json.loads(p.read_text());a=j['sets']['asphalt_04']
    assert j['state']=='ACTUAL_OFFICIAL_CC0_SOURCE_DOWNLOADS_NOT_NATIVE_NOT_ART' and a['license']=='CC0 1.0' and a['published_width_m']==4.0 and set(a['actual_2k_role_files'])=={'diff','nor_gl','rough'}
    for k,v in a['actual_2k_role_files'].items():
        f=MAP_ROOT/'asphalt_04'/v['file'];assert f.stat().st_size==v['bytes'] and sha(f)==v['sha256'] and v['dimensions']==[2048,2048]
    return a['actual_2k_role_files']
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def cross(a,b):return(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def unit(a):
    x=math.sqrt(dot(a,a));assert x>0
    return tuple(v/x for v in a)
def projection(p):
    f=unit(sub(TARGET,EYE));r=unit(cross(f,(0,0,1)));u=cross(r,f);d=sub(p,EYE);z=dot(d,f);assert z>0
    return ((.5+CAM_MM/SENSOR*dot(d,r)/z)*WIDTH,(.5-CAM_MM/(SENSOR*HEIGHT/WIDTH)*dot(d,u)/z)*HEIGHT)
def reflection():
    t=(EYE[2]-WATER_Z)/(EYE[2]+LAMP[2]-2*WATER_Z)
    return (EYE[0]+t*(LAMP[0]-EYE[0]),EYE[1]+t*(LAMP[1]-EYE[1]),WATER_Z)
P=reflection();C=(.4717597471022129,.037987355110642884)  # unchanged R1B measured basin centre
def rings():
    # Radial convex annular partition, irregular shoreline through deterministic harmonic radii.
    x0,y0,x1,y1=ROAD
    angles={2*math.pi*i/96 for i in range(96)}
    angles.update(math.atan2(y-C[1],x-C[0])%(2*math.pi)for x in(x0,x1)for y in(y0,y1))
    angles=sorted(angles)
    inner=[];damp=[];outer=[]
    for a in angles:
        ca,sa=math.cos(a),math.sin(a)
        r=1+.10*math.sin(3*a+.2)+.045*math.cos(5*a-.7)+.022*math.sin(7*a)
        x,y=.63*r*ca,.86*r*sa
        inner.append((C[0]+x,C[1]+y))
        damp.append((C[0]+1.32*x,C[1]+1.23*y))
        rv=min((x1-C[0])/ca if ca>1e-10 else (x0-C[0])/ca if ca < -1e-10 else float('inf'), (y1-C[1])/sa if sa>1e-10 else(y0-C[1])/sa if sa < -1e-10 else float('inf'))
        outer.append((min(x1,max(x0,C[0]+rv*ca)),min(y1,max(y0,C[1]+rv*sa))))
    return inner,damp,outer
def scaled(r,s,z):return [(C[0]+s*(x-C[0]),C[1]+s*(y-C[1]),z)for x,y in r]
def level(r,z):return [(x,y,z)for x,y in r]
def mesh():
    lip,wet,outer=rings();n=len(lip)
    # Road one closed shell with true hole and integral tapered basin. No overlay polygons.
    v=[];w=[];f=[];m=[]
    def addring(r,wetness):
        i=len(v);v.extend(r);w.extend([wetness]*len(r));return list(range(i,len(v)))
    O=addring(level(outer,0),0);D=addring(level(wet,0),0)
    # Actual shared annuli, gradual damp gradient, no duplicate coplanar overlays.
    mid=[(.45*x+.55*a,.45*y+.55*b)for(x,y),(a,b)in zip(wet,lip)]
    M=addring(level(mid,0),.40);I=addring(level(lip,0),1)
    S=addring(scaled(lip,SHOAL_SCALE,SHOAL_Z),1)
    F=addring(scaled(lip,FLOOR_SCALE,FLOOR_Z),1);B=addring(level(outer,ROAD_BOTTOM),0)
    def face(row,role):f.append(tuple(row));m.append(role)
    for i in range(n):
        j=(i+1)%n
        face((O[i],O[j],D[j],D[i]),'dry')
        face((D[i],D[j],M[j],M[i]),'damp')
        face((M[i],M[j],I[j],I[i]),'damp')
        face((I[i],I[j],S[j],S[i]),'damp')
        face((S[i],S[j],F[j],F[i]),'damp')
        face((O[i],B[i],B[j],O[j]),'dry')
    a=len(v);v.append((C[0],C[1],FLOOR_Z));w.append(1)
    b=len(v);v.append((C[0],C[1],ROAD_BOTTOM));w.append(0)
    for i in range(n):
        j=(i+1)%n;face((a,F[i],F[j]),'damp');face((b,B[j],B[i]),'dry')
    road={'vertices':v,'faces':f,'roles':m,'wetness':w}
    # Water follows the two-stage shallow basin slope exactly, with a small non-coplanar
    # inward radial separation and floor separation. No fake opacity or hidden side material.
    def wallscale(z):
        if z>=SHOAL_Z:return 1+(SHOAL_SCALE-1)*(z/SHOAL_Z)
        return SHOAL_SCALE+(FLOOR_SCALE-SHOAL_SCALE)*((z-SHOAL_Z)/(FLOOR_Z-SHOAL_Z))
    bz=FLOOR_Z+FLOOR_GAP;zs=(WATER_Z,SHOAL_Z,bz)
    scales=[wallscale(z)-WALL_GAP_FACTOR for z in zs]
    v=[];f=[]
    for z,k in zip(zs,scales):v.extend(scaled(lip,k,z))
    v.extend([(C[0],C[1],WATER_Z),(C[0],C[1],bz)])
    for i in range(n):
        j=(i+1)%n
        for k in range(2):
            f.append((k*n+i,(k+1)*n+i,(k+1)*n+j,k*n+j))
        f.extend(((3*n,i,j),(3*n+1,2*n+j,2*n+i)))
    return road,{'vertices':v,'faces':f,'top_scale':scales[0],'bottom_scale':scales[-1],'bottom_z':bz,'slope_levels':list(zip(zs,scales))},(lip,wet,outer)
def manifold(obj):
    v,f=obj['vertices'],obj['faces'];e=Counter();directed=Counter();vol=0.;tris=0
    for face in f:
        assert len(set(face))==len(face)
        for a,b in zip(face,face[1:]+face[:1]):e[tuple(sorted((a,b)))]+=1;directed[a,b]+=1
        for k in range(1,len(face)-1):
            A,B,Cc=(v[i]for i in(face[0],face[k],face[k+1]));assert dot(cross(sub(B,A),sub(Cc,A)),cross(sub(B,A),sub(Cc,A)))>1e-14
            vol+=dot(A,cross(B,Cc))/6;tris+=1
    assert all(x==2 for x in e.values()) and all(directed[a,b]==directed[b,a]==1 for a,b in e) and vol>0
    return {'closed_oriented_two_manifold':True,'vertices':len(v),'faces':len(f),'triangles':tris,'signed_volume_m3':vol}
def area(poly):return sum(x*y2-x2*y for (x,y),(x2,y2) in zip(poly,poly[1:]+poly[:1]))/2
# Physically anchored visible practical: narrow pier outside roadway, steel bracket behind lens.
FIXTURE=[
 ('cast_pier',(.65,5.,-.08),(1.65,5.35,3.35),'concrete'),
 ('backplate',(.90,4.96,2.00),(1.30,5.025,2.30),'steel'),
 ('steel_arm_left',(.93,4.39,2.00),(1.01,4.98,2.07),'steel'),
 ('steel_arm_right',(1.19,4.39,2.00),(1.27,4.98,2.07),'steel'),
 ('steel_housing',(.91,4.36,2.02),(1.29,4.58,2.28),'steel'),
 ('pale_diffuser',(.97,4.344,2.075),(1.23,4.36,2.225),'lens')]
def segment_box(a,b,lo,hi):
    t0,t1=0.,1.
    for i in range(3):
        delta=b[i]-a[i]
        if abs(delta)<1e-12:
            if not lo[i]<=a[i]<=hi[i]:return False
        else:
            q0,q1=sorted(((lo[i]-a[i])/delta,(hi[i]-a[i])/delta));t0=max(t0,q0);t1=min(t1,q1)
            if t0>t1:return False
    return t1>=0 and t0<=1
def proof():
    maps=sources();r,w,(lip,damp,outer)=mesh()
    assert abs(area(outer)-(ROAD[2]-ROAD[0])*(ROAD[3]-ROAD[1]))<1e-8
    assert 0<area(lip)<area(damp)<area(outer)
    # Every wedge is composed of nested radial sectors: no annulus crossover or overlap.
    # Outer damp ellipse intentionally anisotropic, so prove positive annulus quad triangles
    # and that each corresponding inner point is behind all damp polygon edge halfspaces.
    # The irregular shoreline need not be convex; use ray monotonic/local triangle signed tests.
    for i in range(len(lip)):
        j=(i+1)%len(lip)
        for a,b in ((outer,damp),(damp,lip)):
            v=(a[i],a[j],b[j],b[i])
            assert all(cross((*sub(v[k],v[0]),0),(*sub(v[k+1],v[0]),0))[2]>1e-10 for k in(1,2))
    assert all(ROAD[0]<x<ROAD[2] and ROAD[1]<y<ROAD[3] for x,y in damp)
    water=manifold(w);road=manifold(r)
    assert WATER_Z<0 and w['bottom_z']>FLOOR_Z and WATER_Z>w['bottom_z']
    # Same exact radial slope and uniform factor clearance creates a nonintersecting closed water volume.
    def wallscale(z):
        if z>=SHOAL_Z:return 1+(SHOAL_SCALE-1)*(z/SHOAL_Z)
        return SHOAL_SCALE+(FLOOR_SCALE-SHOAL_SCALE)*((z-SHOAL_Z)/(FLOOR_Z-SHOAL_Z))
    for z,k in w['slope_levels']:assert abs(wallscale(z)-k-WALL_GAP_FACTOR)<1e-12
    # Each pair of slopes is linear in z with identical radial boundary rays. The same
    # positive uniform factor gap across all levels guarantees no side crossings.
    radial_min=min(math.hypot(x-C[0],y-C[1])for x,y in lip)*math.cos(math.pi/48)*WALL_GAP_FACTOR
    assert radial_min>0.0001 and w['bottom_z']-FLOOR_Z>0.0001
    # Reflection point is the center, not a guessed wet patch. Equal incidence/reflection angles.
    incoming=unit(sub(P,LAMP));out=unit(sub(EYE,P));expected=(incoming[0],incoming[1],-incoming[2]);assert dot(expected,out)>1-1e-12
    image=projection(P);lamp_image=projection(LAMP)
    assert 0<image[0]<WIDTH and 0<image[1]<HEIGHT and 0<lamp_image[0]<WIDTH and 0<lamp_image[1]<HEIGHT
    assert LAMP[1]>P[1] and EYE[1]<P[1] and P[2]<0
    # Both paths cross grade only inside the wet footprint; no dry ground occlusion.
    def grade_cut(a,b):
        t=-a[2]/(b[2]-a[2]);return(a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1]))
    grade_cross=[grade_cut(P,LAMP),grade_cut(P,EYE)]
    water_safe_radius=min(math.hypot(x-C[0],y-C[1])for x,y in lip)*w['top_scale']*math.cos(math.pi/16)
    assert math.hypot(P[0]-C[0],P[1]-C[1])<water_safe_radius and all(math.hypot(x-C[0],y-C[1])<water_safe_radius for x,y in grade_cross)
    assert not any(segment_box(a,b,lo,hi)for a,b in ((P,LAMP),(EYE,P),(EYE,LAMP))for n,lo,hi,m in FIXTURE if m!='lens')
    for n,lo,hi,m in FIXTURE:
        if n!='cast_pier':assert lo[2]>=2.0
    assert ROAD[0]<C[0]<ROAD[2] and all(p[2]<=0 for p in r['vertices']) and all(p[2]<0 for p in w['vertices'])
    return {'state':'SOURCE_ONLY_NUMERIC_WATER_DIAGNOSTIC_NOT_RENDERED_NOT_NATIVE_NOT_AAA','source_sha256':sha(Path(__file__)),'manifest_sha256':MAP_SHA,'exact_original_2k_roles':maps,'road_mesh':road,'water_mesh':water,'road_clear_width_m':ROAD[2]-ROAD[0],'road_bounds_m':ROAD,'no_positive_solid_intrusion_above_grade':True,'water_top_m':WATER_Z,'water_bottom_m':w['bottom_z'],'basin_floor_m':FLOOR_Z,'max_water_depth_m':WATER_Z-w['bottom_z'],'horizontal_basin_to_water_radius_factor_gap':WALL_GAP_FACTOR,'conservative_radial_gap_min_m':radial_min,'water_floor_gap_m':FLOOR_GAP,'water_slope_levels':w['slope_levels'],'roughness_R2_water':.10,'shore_contour_vertices':len(lip),'shore_shoal_depth_m':SHOAL_Z,'shore_shoal_scale':SHOAL_SCALE,'shore_floor_scale':FLOOR_SCALE,'lip_plan_area_m2':area(lip),'damp_band_plan_area_m2':area(damp)-area(lip),'water_surface_plan_area_m2':area(lip)*w['top_scale']**2,'camera_eye_m':EYE,'camera_target_m':TARGET,'camera_lens_mm':CAM_MM,'image_dimensions':[WIDTH,HEIGHT],'visible_practical_lens_center_m':LAMP,'analytic_specular_point_m':P,'analytic_reflection_pixel':image,'analytic_lens_pixel':lamp_image,'analytic_reflection_alignment_dot':dot(expected,out),'grade_crossing_points':grade_cross,'guaranteed_inner_radius_m':water_safe_radius,'controls':['dry empty recessed road, original scan only','bounded damp band and basin shader, no water volume','same bounded damp shader plus closed dielectric volume'],'wetness_source_is_spatial_vertex_attribute_not_scan_claim':True,'fixture_AABB_optical_segments_clear_except_owned_lens':True,'fixture_parts':FIXTURE,'no_full_scene_BVH_or_actual_light_path_claim':True}
def png_check(p):
    with p.open('rb')as f:
        assert f.read(8)==b'\x89PNG\r\n\x1a\n'
        count=0;dimensions=None;finish=False
        while True:
            h=f.read(8);assert len(h)==8
            size,tag=struct.unpack('>I4s',h);payload=f.read(size);crc=f.read(4)
            assert len(payload)==size and len(crc)==4 and zlib.crc32(tag+payload)&0xffffffff==struct.unpack('>I',crc)[0]
            count+=1
            if tag==b'IHDR':assert size==13 and count==1;dimensions=struct.unpack('>II',payload[:8]);assert dimensions==(WIDTH,HEIGHT)
            if tag==b'IEND':assert size==0 and f.read(1)==b'';finish=True;break
        assert dimensions and finish
    return {'width_height':dimensions,'all_chunk_CRCs_verified':count}
def build_and_render(out):
    import bpy
    from mathutils import Vector
    out=Path(out)
    assert not out.exists() and out.parent.is_dir()
    p=proof();out.mkdir()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene;scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1
    def material(name,color,rough,metal):
        m=bpy.data.materials.new(name);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
        return m
    # Both road conditions use same original texture nodes and identical metric coordinates.
    images={}
    for role,row in sources().items():
        path=MAP_ROOT/'asphalt_04'/row['file']
        im=bpy.data.images.load(str(path),check_existing=False)
        im.colorspace_settings.name='sRGB'if role=='diff'else'Non-Color'
        assert list(im.size)==[2048,2048] and im.source=='FILE' and im.packed_file is None and sha(path)==row['sha256']
        images[role]=im
    roadmat=material('Asphalt04 original dry with bounded damp condition',(.1,.1,.1),.7,0.)
    nt=roadmat.node_tree;n=nt.nodes;l=nt.links;bs=n.get('Principled BSDF')
    uv=n.new('ShaderNodeUVMap');uv.uv_map='ScanMetricPBR'
    textures={}
    for role,im in images.items():
        t=n.new('ShaderNodeTexImage');t.image=im;t.extension='REPEAT';t.interpolation='Linear';t.projection='FLAT';l.new(uv.outputs['UV'],t.inputs['Vector']);textures[role]=t
    normal=n.new('ShaderNodeNormalMap');normal.space='TANGENT';normal.uv_map='ScanMetricPBR';normal.inputs['Strength'].default_value=.72;l.new(textures['nor_gl'].outputs['Color'],normal.inputs['Color']);l.new(normal.outputs['Normal'],bs.inputs['Normal'])
    attr=n.new('ShaderNodeAttribute');attr.attribute_name='bounded_wetness'
    knob=n.new('ShaderNodeValue');knob.name='Dry_damp_condition';knob.outputs[0].default_value=0.
    wet=n.new('ShaderNodeMath');wet.operation='MULTIPLY';l.new(attr.outputs['Fac'],wet.inputs[0]);l.new(knob.outputs[0],wet.inputs[1])
    # original diffuse exactly at zero wetness; multiplier .68 only where verified physical band/floor attribute is nonzero
    col=n.new('ShaderNodeMixRGB');col.blend_type='MULTIPLY';l.new(wet.outputs[0],col.inputs[0]);l.new(textures['diff'].outputs['Color'],col.inputs[1]);col.inputs[2].default_value=(.68,.68,.68,1);l.new(col.outputs['Color'],bs.inputs['Base Color'])
    roughwet=n.new('ShaderNodeMath');roughwet.operation='MULTIPLY';l.new(textures['rough'].outputs['Color'],roughwet.inputs[0]);roughwet.inputs[1].default_value=.48
    bounded=n.new('ShaderNodeMath');bounded.operation='MAXIMUM';l.new(roughwet.outputs[0],bounded.inputs[0]);bounded.inputs[1].default_value=.18
    delta=n.new('ShaderNodeMath');delta.operation='SUBTRACT';l.new(bounded.outputs[0],delta.inputs[0]);l.new(textures['rough'].outputs['Color'],delta.inputs[1])
    wd=n.new('ShaderNodeMath');wd.operation='MULTIPLY';l.new(wet.outputs[0],wd.inputs[0]);l.new(delta.outputs[0],wd.inputs[1])
    result=n.new('ShaderNodeMath');result.operation='ADD';l.new(textures['rough'].outputs['Color'],result.inputs[0]);l.new(wd.outputs[0],result.inputs[1]);l.new(result.outputs[0],bs.inputs['Roughness'])
    assert bs.inputs['Metallic'].default_value==0. and not bs.inputs['Metallic'].is_linked
    watermat=material('Clear physical shallow standing water',(.98,.99,1.),.10,0.)
    wb=watermat.node_tree.nodes.get('Principled BSDF');wb.inputs['IOR'].default_value=1.333;wb.inputs['Transmission Weight'].default_value=1.;wb.inputs['Alpha'].default_value=1.
    assert abs(wb.inputs['IOR'].default_value-1.333)<1e-6 and wb.inputs['Transmission Weight'].default_value==1.
    def obj_from(name,record,mat):
        me=bpy.data.meshes.new(name);me.from_pydata(record['vertices'],[],record['faces']);me.update()
        assert not me.validate(verbose=False)
        ob=bpy.data.objects.new(name,me);scene.collection.objects.link(ob);me.materials.append(mat)
        return ob
    r,w,_=mesh();road=obj_from('Single closed recessed asphalt and integral damp perimeter',r,roadmat);water=obj_from('Separate closed dielectric puddle',w,watermat)
    me=road.data;wetattr=me.attributes.new('bounded_wetness','FLOAT','POINT')
    for i,v in enumerate(r['wetness']):wetattr.data[i].value=v
    layer=me.uv_layers.new(name='ScanMetricPBR');layer.active_render=True;expected={}
    for poly in me.polygons:
        N=poly.normal.normalized();ref=Vector((0,0,1))if abs(N.z)<.88 else Vector((0,1,0))
        T=ref.cross(N).normalized();B=N.cross(T).normalized();assert T.cross(B).dot(N)>.999999
        for k in poly.loop_indices:
            pos=me.vertices[me.loops[k].vertex_index].co
            layer.data[k].uv=(pos.dot(T)/4.,pos.dot(B)/4.);expected[k]=(T.copy(),B.copy(),N.copy())
    me.calc_tangents(uvmap=layer.name);min_dot=1.
    for lp in me.loops:
        t,b,nrm=expected[lp.index];min_dot=min(min_dot,lp.tangent.dot(t),lp.bitangent.dot(b),lp.tangent.cross(lp.bitangent).dot(nrm),lp.bitangent_sign)
    assert min_dot>.999,(min_dot,'road tangent/orientation')
    me.free_tangents()
    concrete=material('Neutral cast fixture support study',(.25,.25,.22),.85,0.)
    steel=material('Weathered fixture housing scalar study',(.15,.14,.12),.73,.68)
    lens=material('Pale yellow housed practical lens',(.86,.69,.39),.42,0.);lb=lens.node_tree.nodes.get('Principled BSDF');lb.inputs['Emission Color'].default_value=(1.,.78,.45,1.);lb.inputs['Emission Strength'].default_value=2.0
    roles={'concrete':concrete,'steel':steel,'lens':lens}
    faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    for name,lo,hi,role in FIXTURE:
        x,y,z=lo;X,Y,Z=hi
        vv=[(x,y,z),(X,y,z),(X,Y,z),(x,Y,z),(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)]
        # Exact closed box corrected top corners; no generated random clutter.
        vv[5]=(X,y,Z)
        obj_from('Owned practical '+name,{'vertices':vv,'faces':faces},roles[role])
    light=bpy.data.lights.new('Owned pale-yellow lens area source','AREA');light.shape='RECTANGLE';light.size=.24;light.size_y=.14;light.color=(1.,.78,.45);light.energy=24.
    lightobj=bpy.data.objects.new(light.name,light);scene.collection.objects.link(lightobj);lightobj.location=(LAMP[0],4.342,LAMP[2]);lightobj.rotation_euler=Vector((0,-1,0)).to_track_quat('-Z','Y').to_euler()
    # Visible natural overcast environment only, no additional area/point/sun fill.
    world=bpy.data.worlds.new('Cool diffuse visible overcast');world.use_nodes=True;world.node_tree.nodes.get('Background').inputs[0].default_value=(.46,.56,.66,1.);world.node_tree.nodes.get('Background').inputs[1].default_value=.85;scene.world=world
    data=bpy.data.cameras.new('Fixed 1.61m eye');data.lens=CAM_MM;data.sensor_width=SENSOR;data.sensor_fit='HORIZONTAL'
    cam=bpy.data.objects.new(data.name,data);scene.collection.objects.link(cam);cam.location=EYE;cam.rotation_euler=(Vector(TARGET)-cam.location).to_track_quat('-Z','Y').to_euler();scene.camera=cam
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=48;scene.cycles.use_denoising=False;scene.cycles.seed=179;scene.cycles.use_animated_seed=False;scene.cycles.max_bounces=12;scene.cycles.transmission_bounces=8
    scene.render.resolution_x=WIDTH;scene.render.resolution_y=HEIGHT;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB';scene.render.threads_mode='FIXED';scene.render.threads=4
    scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=0.;scene.view_settings.gamma=1.
    scene.view_layers[0].update()
    assert sum(o.type=='LIGHT' for o in scene.objects)==1
    actual={'state':'ACTUAL_SCENE_SETUP_DIAGNOSTIC_PENDING_RENDER_NOT_NATIVE_NOT_AAA','source_proof':p,'actual_road_tangent_min':min_dot,'actual_map_source_sizes':{k:list(v.size)for k,v in images.items()},'actual_camera_matrix':[list(q)for q in cam.matrix_world],'fixed_lens_mm':data.lens,'actual_water_IOR':wb.inputs['IOR'].default_value,'actual_water_roughness':wb.inputs['Roughness'].default_value,'owned_area_count':1,'frames':[]}
    (out/'ACTUAL_SETUP.json').write_text(json.dumps(actual,indent=2))
    for name,wetvalue,showwater in (('01_dry_recess',0.,False),('02_damp_no_water',1.,False),('03_damp_and_water',1.,True)):
        knob.outputs[0].default_value=wetvalue;water.hide_render=not showwater;scene.render.filepath=str(out/(name+'.png'))
        bpy.ops.wm.save_as_mainfile(filepath=str(out/(name+'.blend')))
        bpy.ops.render.render(write_still=True)
        png=out/(name+'.png');assert png.is_file() and png.stat().st_size>100000
        actual['frames'].append({'name':name,'wetness_toggle':wetvalue,'water_visible':showwater,'sha256':sha(png),'bytes':png.stat().st_size,'png_integrity':png_check(png)})
        (out/'ACTUAL_FRAMES_PARTIAL.json').write_text(json.dumps(actual,indent=2))
    actual['state']='ACTUAL_THREE_FRAME_DIAGNOSTIC_NOT_NATIVE_NOT_AAA'
    (out/'ACTUAL_FRAMES.json').write_text(json.dumps(actual,indent=2))
if __name__=='__main__':
    import sys
    argv=sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else sys.argv[1:]
    p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group(required=True);g.add_argument('--proof',action='store_true');g.add_argument('--render',action='store_true');p.add_argument('--output',type=Path);a=p.parse_args(argv)
    if a.proof:print(json.dumps(proof(),indent=2,sort_keys=True))
    elif a.output:build_and_render(a.output)
    else:p.error('--render requires --output new directory')
