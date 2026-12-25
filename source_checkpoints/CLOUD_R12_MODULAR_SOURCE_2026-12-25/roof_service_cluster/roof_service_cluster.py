"""Roof service cluster original source study. No Blender on import or --proof.
Static nonfunctional scenery; local metric roof template origin at finished roof front-left.
"""
from pathlib import Path
import math,json,hashlib,argparse
from collections import Counter
HERE=Path(__file__).resolve().parent
SITE=(4.6,3.2);WALK=(0,0,4.6,.82)
MAPS={
 'rusty_metal_04':('floorfall_cloud_cc0_r12','b0bbb7aa55e51d455563c5d00f21324fee4346cda58381ec17aadb18837889f6'),
 'scuffed_cement':('floorfall_cloud_cc0_smoothcast_r12','8e08c54f495535017740f07f7c42fab52e2013dda409e6d1bd8d4d39d01d1dd4')}
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def source_maps():
    result={}
    for asset,(folder,h) in MAPS.items():
        root=HERE.parent/folder;p=root/'SOURCE_MANIFEST.json';assert sha(p)==h
        j=json.loads(p.read_text());a=j['sets'][asset];assert j['state']=='ACTUAL_OFFICIAL_CC0_SOURCE_DOWNLOADS_NOT_NATIVE_NOT_ART' and a['license']=='CC0 1.0'
        result[asset]={'manifest_sha256':h,'physical_width_m':a['published_width_m'],'license':'CC0 1.0','source_use':'localized worn floor-cast repair only'if asset=='scuffed_cement'else 'weathered actual steel housing','roles':{}}
        for role,row in a['actual_2k_role_files'].items():
            f=root/asset/row['file'];assert sha(f)==row['sha256'] and f.stat().st_size==row['bytes'] and row['dimensions']==[2048,2048]
            result[asset]['roles'][role]={'relative_path':str(f.relative_to(HERE.parent)),'sha256':row['sha256'],'bytes':row['bytes'],'dimensions':row['dimensions']}
    assert set(result['rusty_metal_04']['roles'])=={'diff','nor_gl','rough','metal'} and set(result['scuffed_cement']['roles'])=={'diff','nor_gl','rough'}
    return result
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def mul(a,s):return tuple(x*s for x in a)
def cross(a,b):return(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm(a):return math.sqrt(dot(a,a))
def unit(a):d=norm(a);assert d>1e-12;return mul(a,1/d)
def triangles(v,f):
    for q in f:
        for i in range(1,len(q)-1):yield(v[q[0]],v[q[i]],v[q[i+1]])
def valid(v,f):
    e=Counter();di=Counter();vol=0.;count=0
    for q in f:
        assert len(set(q))==len(q)
        for a,b in zip(q,q[1:]+q[:1]):e[tuple(sorted((a,b)))]+=1;di[a,b]+=1
    assert all(k==2 for k in e.values()) and all(di[a,b]==di[b,a]==1 for a,b in e)
    for a,b,c in triangles(v,f):
        assert norm(cross(sub(b,a),sub(c,a)))>1e-10
        vol+=dot(a,cross(b,c))/6;count+=1
    assert vol>1e-10,(vol,count)
    return vol,count
def bbox(v):return(tuple(min(p[i]for p in v)for i in range(3)),tuple(max(p[i]for p in v)for i in range(3)))
def box(lo,hi):
    x,y,z=lo;X,Y,Z=hi
    return [(x,y,z),(X,y,z),(X,Y,z),(x,Y,z),(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def prism_x(x0,x1,profile):
    # profile is CCW in Y,Z. +X cap oriented CCW viewed from +X.
    n=len(profile);v=[(x,y,z)for x in(x0,x1)for y,z in profile]
    f=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    for i in range(n):
        j=(i+1)%n;f.append((i,j,j+n,i+n))
    return v,f
def cylinder(a,b,r,n=24):
    axis=unit(sub(b,a));ref=(0,0,1)if abs(axis[2])<.85 else(0,1,0);U=unit(cross(ref,axis));V=cross(axis,U)
    v=[add(p,add(mul(U,r*math.cos(2*math.pi*i/n)),mul(V,r*math.sin(2*math.pi*i/n))))for p in(a,b)for i in range(n)]
    f=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    for i in range(n):
        j=(i+1)%n;f.append((i,j,j+n,i+n))
    return v,f
def lathe_x(rings,y,z,n=48):
    # positive x axis; ring radii are explicit manufactured rounded end profile.
    v=[(x,y+r*math.cos(2*math.pi*i/n),z+r*math.sin(2*math.pi*i/n))for x,r in rings for i in range(n)]
    f=[tuple(reversed(range(n))),tuple(range((len(rings)-1)*n,len(rings)*n))]
    for k in range(len(rings)-1):
        for i in range(n):
            j=(i+1)%n;f.append((k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i))
    return v,f
def annular_sector(x0,x1,y,z,r0,r1,a0,a1,n=24):
    # closed extruded annular strip, quad triangulation explicitly avoids concave n-gon.
    angles=[a0+(a1-a0)*i/n for i in range(n+1)]
    v=[(x,y+r*math.cos(a),z+r*math.sin(a))for x in(x0,x1)for r in(r0,r1)for a in angles]
    N=n+1;f=[]
    for i in range(n):
        j=i+1
        # left/right annular faces, outer and inner curved strips
        f.extend(((i,N+i,N+j,j),(2*N+i,2*N+j,3*N+j,3*N+i),(N+i,3*N+i,3*N+j,N+j),(i,j,2*N+j,2*N+i)))
    f.extend(((0,2*N,3*N,N),(n,N+n,3*N+n,2*N+n)))
    # determine whole winding from signed volume, not opaque hull or automatic triangulation
    vol=sum(dot(a,cross(b,c))/6 for a,b,c in triangles(v,f))
    if vol<0:f=[tuple(reversed(q))for q in f]
    return v,f
def segment_distance(p,a,b):
    ab=sub(b,a);q=max(0.,min(1.,dot(sub(p,a),ab)/dot(ab,ab)));return norm(sub(p,add(a,mul(ab,q))))
def triangle_distance(p,a,b,c):
    N=unit(cross(sub(b,a),sub(c,a)));d=dot(sub(p,a),N);q=sub(p,mul(N,d))
    if all(dot(cross(sub(v,u),sub(q,u)),N)>=-1e-10 for u,v in ((a,b),(b,c),(c,a))):return abs(d)
    return min(segment_distance(p,a,b),segment_distance(p,b,c),segment_distance(p,c,a))
def interior(p,part):
    total=0.;clear=1e9
    for a,b,c in triangles(part['v'],part['f']):
        A,B,C=(sub(q,p)for q in(a,b,c));la,lb,lc=(norm(q)for q in(A,B,C))
        den=la*lb*lc+dot(A,B)*lc+dot(B,C)*la+dot(C,A)*lb
        total+=2*math.atan2(dot(A,cross(B,C)),den)
        clear=min(clear,triangle_distance(p,a,b,c))
    return abs(total)>3*math.pi,clear
def generate():
    p={};seats=[]
    def mesh(n,geom,role,parents=(),uv_mode='planar'):
        assert n not in p;v,f=geom;vol,tr=valid(v,f);p[n]={'v':v,'f':f,'role':role,'triangles':tr,'volume':vol,'bounds':bbox(v),'uv_mode':uv_mode}
        for parent,witness in parents:seats.append((n,parent,witness))
    def B(n,lo,hi,role,parents=()):mesh(n,box(lo,hi),role,parents)
    def C(n,a,b,r,role,parents=(),N=20):mesh(n,cylinder(a,b,r,N),role,parents)
    # Virtual finished roof host, not emitted. Each physical base foot embeds 6-10mm.
    host=box((0,0,-.20),(SITE[0],SITE[1],0))
    # Selective parapet heights and actual repaired cast inserts. Front walkway remains open.
    B('Parapet_rear_west_cast',(0.,2.98,-.008),(1.86,3.16,.56),'concrete',(('VIRTUAL_ROOF',(.8,3.05,-.004)),))
    B('Parapet_rear_mid_repaired_cast',(1.85,2.98,-.008),(2.29,3.16,.43),'repair_concrete',(('VIRTUAL_ROOF',(2.05,3.05,-.004)),('Parapet_rear_west_cast',(1.855,3.05,.32))))
    B('Parapet_rear_east_cast',(2.76,2.98,-.008),(4.58,3.16,.68),'concrete',(('VIRTUAL_ROOF',(3.4,3.07,-.004)),))
    B('Parapet_west_return',(0.,1.07,-.008),(.17,3.05,.46),'concrete',(('VIRTUAL_ROOF',(.08,2.,-.004)),('Parapet_rear_west_cast',(.08,3.015,.30))))
    B('Parapet_east_return',(4.42,1.23,-.008),(4.58,3.05,.55),'concrete',(('VIRTUAL_ROOF',(4.50,2.,-.004)),('Parapet_rear_east_cast',(4.5,3.015,.30))))
    # Small repaired railing where original masonry section broke, not solid strip.
    for i,x in enumerate((2.39,2.66)):
        B('Repair_rail_plate_'+str(i),(x-.085,3.00,-.008),(x+.085,3.12,.075),'oxide',(('VIRTUAL_ROOF',(x,3.06,-.004)),))
        C('Repair_rail_post_'+str(i),(x,3.06,.04),(x,3.06,.63),.025,'oxide',(('Repair_rail_plate_'+str(i),(x,3.06,.055)),))
    C('Repair_rail_top',(2.39,3.06,.60),(2.66,3.06,.60),.025,'oxide',(('Repair_rail_post_0',(2.40,3.06,.60)),('Repair_rail_post_1',(2.65,3.06,.60))))
    # Actual horizontal old pressureless service/water tank, recognizable rolled shell/domed end shapes.
    Y,Z,R=1.84,1.03,.45
    for i,x in enumerate((.74,1.69)):
        B(f'Tank_base_plinth_{i}',(x-.23,1.26,-.010),(x+.23,2.42,.11),'repair_concrete',(('VIRTUAL_ROOF',(x,1.37,-.005)),))
        B(f'Tank_cradle_foot_{i}',(x-.17,1.34,.095),(x+.17,2.33,.16),'oxide',((f'Tank_base_plinth_{i}',(x,1.43,.102)),))
        for side,yy in enumerate((1.54,2.14)):
            B(f'Tank_cradle_web_{i}_{side}',(x-.083,yy-.075,.145),(x+.083,yy+.075,.63),'galv',((f'Tank_cradle_foot_{i}',(x,yy,.152)),))
        # true curved cradle strip; inside radius embeds 4mm into rolled shell by positive geometry.
        mesh(f'Tank_cradle_saddle_{i}',annular_sector(x-.093,x+.093,Y,Z,.446,.53,math.radians(208),math.radians(332),32),'oxide',
             ((f'Tank_cradle_web_{i}_0',(x,1.54,.61)),(f'Tank_cradle_web_{i}_1',(x,2.14,.61))))
    mesh('Tank_rolled_cylindrical_shell',lathe_x([(.49,R),(1.98,R)],Y,Z,64),'oxide',
         tuple((f'Tank_cradle_saddle_{i}',(x,Y,Z-.448))for i,x in enumerate((.74,1.69))),uv_mode='cylinder_body')
    mesh('Tank_left_rounded_end',lathe_x([(.29,.055),(.305,.20),(.34,.32),(.40,.40),(.49,.45),(.505,.45)],Y,Z,64),'oxide',(('Tank_rolled_cylindrical_shell',(.498,Y,Z)),))
    mesh('Tank_right_rounded_end',lathe_x([(1.965,.45),(1.98,.45),(2.07,.40),(2.13,.32),(2.165,.20),(2.18,.055)],Y,Z,64),'oxide',(('Tank_rolled_cylindrical_shell',(1.972,Y,Z)),))
    for i,x in enumerate((.93,1.50)):
        mesh(f'Tank_narrow_rolled_band_{i}',annular_sector(x-.027,x+.027,Y,Z,.448,.472,0,2*math.pi-1e-5,64),'galv',(('Tank_rolled_cylindrical_shell',(x,Y,Z+.449)),))
    # Capped vertical service pipe and real roof-mounted support brackets (static scenery only).
    C('Tank_top_dead_pipe',(1.40,Y,1.46),(1.40,Y,1.81),.044,'oxide',(('Tank_rolled_cylindrical_shell',(1.40,Y,1.47)),))
    C('Tank_pipe_top_capped',(1.40,Y,1.795),(1.40,Y,1.855),.061,'galv',(('Tank_top_dead_pipe',(1.40,Y,1.803)),))
    # Actual service enclosure on plinth; front y=1.16 with real opening and depth.
    B('Shack_cast_plinth',(2.36,1.10,-.009),(4.32,2.79,.12),'repair_concrete',(('VIRTUAL_ROOF',(3.6,1.5,-.004)),))
    # Side panels follow the actual roof pitch; no wall projects above rear roof skin.
    sideprofile=[(1.17,.106),(2.72,.106),(2.72,1.52),(1.17,1.62)]
    mesh('Shack_shell_left',prism_x(2.43,2.55,sideprofile),'paint',(('Shack_cast_plinth',(2.49,1.5,.112)),))
    mesh('Shack_shell_right',prism_x(4.13,4.25,sideprofile),'paint',(('Shack_cast_plinth',(4.19,1.5,.112)),))
    B('Shack_shell_rear',(2.53,2.61,.106),(4.15,2.73,1.52),'paint',(('Shack_cast_plinth',(3.3,2.65,.112)),('Shack_shell_left',(2.54,2.65,.8)),('Shack_shell_right',(4.14,2.65,.8))))
    # No front blocking box: thick frame around ventilated interval x[2.70,3.63] z[.60,1.33].
    for n,lo,hi in [('front_left',(2.54,1.16,.106),(2.70,1.29,1.62)),('front_mid',(3.63,1.16,.106),(3.76,1.29,1.62)),('front_right',(4.04,1.16,.106),(4.14,1.29,1.62)),('below_louver',(2.69,1.16,.106),(3.64,1.29,.59))]:
        B('Shack_'+n,lo,hi,'paint',(('Shack_cast_plinth',((lo[0]+hi[0])/2,1.22,.112)),))
    B('Shack_louver_header',(2.69,1.16,1.32),(3.64,1.29,1.62),'oxide',(('Shack_front_left',(2.695,1.22,1.40)),('Shack_front_mid',(3.635,1.22,1.40))))
    B('Shack_service_access_panel',(3.75,1.18,.11),(4.05,1.25,1.47),'galv',(('Shack_cast_plinth',(3.9,1.21,.115)),('Shack_front_mid',(3.755,1.21,.60)),('Shack_front_right',(4.045,1.21,.60))))
    B('Shack_access_small_repair_patch',(3.79,1.155,.32),(3.99,1.195,.63),'oxide',(('Shack_service_access_panel',(3.88,1.185,.45)),))
    # Deep actual louver faces: thin angled cross-section blades, visible dark receiver behind.
    B('Louver_left_jamb',(2.68,1.135,.59),(2.74,1.37,1.34),'oxide',(('Shack_front_left',(2.69,1.21,.8)),))
    B('Louver_right_jamb',(3.59,1.135,.59),(3.65,1.37,1.34),'oxide',(('Shack_front_mid',(3.64,1.21,.8)),))
    for i in range(7):
        z=.65+.10*i;profile=[(1.19,z-.008),(1.33,z-.043),(1.34,z-.022),(1.20,z+.012)]
        mesh(f'Louver_real_angled_slats_{i}',prism_x(2.72,3.61,profile),'oxide',
             (('Louver_left_jamb',(2.73,1.245,z-.012)),('Louver_right_jamb',(3.60,1.245,z-.012))))
    B('Louver_deep_receiver',(2.71,2.54,.58),(3.64,2.66,1.35),'dark',(('Shack_shell_rear',(3.2,2.635,.8)),))
    # Real sloping folded roof cap and narrow rim; geometric roof shape not second block.
    profile=[(1.10,1.60),(2.80,1.49),(2.80,1.56),(1.10,1.67)]
    mesh('Shack_sloping_metal_roof',prism_x(2.39,4.29,profile),'oxide',
         (('Shack_shell_left',(2.48,1.24,1.609)),('Shack_shell_right',(4.20,1.24,1.609)),('Shack_shell_rear',(3.2,2.66,1.511))))
    # Actual roof mounted ventilation upstand with sleeve and cowl (static scenery only).
    C('Shack_vent_curled_riser',(3.36,2.22,1.53),(3.36,2.22,1.96),.105,'galv',(('Shack_sloping_metal_roof',(3.36,2.22,1.55)),))
    C('Shack_vent_rust_collar',(3.36,2.22,1.54),(3.36,2.22,1.63),.135,'oxide',(('Shack_vent_curled_riser',(3.36,2.22,1.58)),))
    C('Shack_vent_weather_cap',(3.36,2.22,1.91),(3.36,2.22,1.995),.14,'oxide',(('Shack_vent_curled_riser',(3.36,2.22,1.94)),))
    # Short asymmetrical roof antenna rooted on a physically supported host patch, two cable route segments.
    B('Antenna_foot_patch',(3.84,1.40,1.622),(4.04,1.60,1.72),'galv',(('Shack_sloping_metal_roof',(3.94,1.47,1.64)),))
    C('Antenna_old_mast',(3.94,1.50,1.69),(3.94,1.50,2.72),.018,'galv',(('Antenna_foot_patch',(3.94,1.50,1.705)),))
    C('Antenna_crosspiece',(3.69,1.50,2.48),(4.14,1.50,2.48),.014,'oxide',(('Antenna_old_mast',(3.94,1.50,2.48)),))
    C('Antenna_short_upright',(4.11,1.50,2.48),(4.11,1.50,2.67),.009,'oxide',(('Antenna_crosspiece',(4.11,1.50,2.485)),))
    B('Shack_routed_service_junction',(4.10,1.22,.92),(4.35,1.44,1.15),'paint',(('Shack_shell_right',(4.20,1.35,1.0)),))
    B('Shack_riser_outer_bracket',(4.22,1.30,1.36),(4.34,1.38,1.42),'galv',(('Shack_shell_right',(4.235,1.34,1.39)),))
    C('Shack_cable_riser',(4.315,1.34,1.08),(4.315,1.34,1.72),.017,'oxide',(('Shack_routed_service_junction',(4.315,1.34,1.11)),('Shack_riser_outer_bracket',(4.315,1.34,1.39))))
    C('Shack_cable_to_roof',(4.315,1.34,1.713),(3.95,1.50,1.72),.016,'oxide',(('Shack_cable_riser',(4.309,1.343,1.713)),('Antenna_foot_patch',(3.96,1.494,1.714)),('Antenna_old_mast',(3.954,1.498,1.719))))
    # Deliberate lapped enclosure joints and real material seat contacts, with 3D witnesses.
    seats.extend([
      ('Shack_front_left','Shack_shell_left',(2.545,1.22,.8)),
      ('Shack_front_right','Shack_shell_right',(4.135,1.22,.8)),
      ('Shack_below_louver','Shack_front_left',(2.695,1.22,.35)),
      ('Shack_below_louver','Shack_front_mid',(3.635,1.22,.35)),
      ('Shack_sloping_metal_roof','Shack_front_left',(2.62,1.22,1.61)),
      ('Shack_sloping_metal_roof','Shack_front_mid',(3.70,1.22,1.61)),
      ('Shack_sloping_metal_roof','Shack_front_right',(4.09,1.22,1.61)),
      ('Shack_sloping_metal_roof','Shack_louver_header',(3.16,1.22,1.61)),
      ('Louver_left_jamb','Shack_louver_header',(2.715,1.22,1.33)),
      ('Louver_right_jamb','Shack_louver_header',(3.615,1.22,1.33)),
      ('Shack_routed_service_junction','Shack_front_right',(4.12,1.25,1.02)),
      ('Shack_vent_rust_collar','Shack_sloping_metal_roof',(3.39,2.22,1.552))])
    return p,seats,{'v':host[0],'f':host[1]}
def surface_uv(part,face_id,period):
    v=part['v'];f=part['f'][face_id];a,b,c=(v[i]for i in f[:3])
    N=unit(cross(sub(b,a),sub(c,a)));assert all(abs(dot(sub(v[i],a),N))<1e-8 for i in f)
    if part['uv_mode']=='cylinder_body' and face_id>=2:
        U=(1.,0.,0.);V=unit(cross(N,U));i=face_id-2
        chord=norm(sub(v[(i+1)%64],v[i]));ref=v[i]
        uv=[(v[k][0]/period,(-i*chord+dot(sub(v[k],ref),V))/period)for k in f]
    else:
        ref=(0.,0.,1.)if abs(N[2])<.88 else(0.,1.,0.)
        U=unit(cross(ref,N));V=cross(N,U);uv=[(dot(v[i],U)/period,dot(v[i],V)/period)for i in f]
    assert dot(cross(U,V),N)>1-1e-10
    return uv,U,V,N
def uv_proof(parts,maps):
    count=0;min_dot=1.;maxerr=0.
    for n,p in parts.items():
        period=maps['rusty_metal_04']['physical_width_m']if p['role']=='oxide'else maps['scuffed_cement']['physical_width_m']if p['role']=='repair_concrete'else 1.
        for fi,f in enumerate(p['f']):
            uv,U,V,N=surface_uv(p,fi,period);v=p['v']
            for j in range(1,len(f)-1):
                e1,e2=sub(v[f[j]],v[f[0]]),sub(v[f[j+1]],v[f[0]]);q1,q2=sub(uv[j],uv[0]),sub(uv[j+1],uv[0])
                det=q1[0]*q2[1]-q1[1]*q2[0];assert det>1e-12,(n,fi,det)
                T=mul(sub(mul(e1,q2[1]),mul(e2,q1[1])),1/det);B=mul(sub(mul(e2,q1[0]),mul(e1,q2[0])),1/det)
                min_dot=min(min_dot,dot(unit(T),U),dot(unit(B),V),dot(cross(unit(T),unit(B)),N));maxerr=max(maxerr,norm(sub(T,mul(U,period))),norm(sub(B,mul(V,period))));count+=1
    assert min_dot>1-1e-10 and maxerr<1e-7
    return {'triangles_checked':count,'min_signed_tangent_bitangent_dot':min_dot,'max_metric_derivative_error_m':maxerr,'body_cylindrical_chord_UV_continuous_except_manufactured_seam':True,'actual_blender_tangent_gate_pending':True}
def ray_triangle(o,d,a,b,c):
    e1=sub(b,a);e2=sub(c,a);h=cross(d,e2);det=dot(e1,h)
    if abs(det)<1e-10:return None
    s=sub(o,a);u=dot(s,h)/det
    if not -1e-9<=u<=1+1e-9:return None
    q=cross(s,e1);v=dot(d,q)/det
    if v< -1e-9 or u+v>1+1e-9:return None
    t=dot(e2,q)/det
    return t if t>1e-6 else None
def first_hit(parts,o,d):
    hit=[]
    for n,p in parts.items():
        vals=[t for a,b,c in triangles(p['v'],p['f'])if (t:=ray_triangle(o,d,a,b,c))is not None]
        if vals:hit.append((min(vals),n))
    return min(hit)if hit else None
def proof():
    maps=source_maps();parts,seats,host=generate()
    contacts=[];min_clear=1.
    for a,b,w in seats:
        A=parts[a];B=host if b=='VIRTUAL_ROOF'else parts[b]
        va,da=interior(w,A);vb,db=interior(w,B);rad=min(da,db)
        assert va and vb and rad>.0002,(a,b,w,da,db);min_clear=min(min_clear,rad)
        contacts.append({'child':a,'parent':b,'interior_witness':w,'conservative_intersection_ball_radius_m':rad})
    rooted={'VIRTUAL_ROOF'}
    while True:
        old=len(rooted);rooted.update(a for a,b,w in seats if b in rooted)
        if len(rooted)==old:break
    assert set(parts)<=rooted
    walk_hits=[];lo=[1e9,1e9,1e9];hi=[-1e9,-1e9,-1e9]
    for n,p in parts.items():
        a,b=p['bounds'];assert all(a[i]>=-.011 and b[i]<=SITE[i]+1e-8 for i in (0,1)),(n,a,b)
        assert a[2]>=-.011 and p['triangles']<=17000
        if min(b[0],WALK[2])-max(a[0],WALK[0])>1e-8 and min(b[1],WALK[3])-max(a[1],WALK[1])>1e-8:walk_hits.append(n)
        for i in range(3):lo[i]=min(lo[i],a[i]);hi[i]=max(hi[i],b[i])
    assert not walk_hits
    # Actual first-hit test of louver openings and slats; no alpha mask or false grid.
    passages=[];blocked=[]
    for i in range(7):
        z=.65+.10*i
        o=(3.17,1.05,z+.046);hit=first_hit(parts,o,(0,1,0));assert hit and hit[1]=='Louver_deep_receiver',(i,hit);passages.append({'origin':o,'first_hit':hit})
        o=(3.17,1.05,z-.012);hit=first_hit(parts,o,(0,1,0));assert hit and hit[1]==f'Louver_real_angled_slats_{i}',(i,hit);blocked.append({'origin':o,'first_hit':hit})
    # AABB warning means unresolved broad-phase only; exact interior witnesses prove declared seats,
    # but a production insert must still independently verify all unintended geometry collisions.
    known={frozenset((a,b))for a,b,w in seats};broad=[]
    for i,(n,q)in enumerate(parts.items()):
        for m,r in list(parts.items())[i+1:]:
            a,b=q['bounds'];c,e=r['bounds'];x=[min(b[k],e[k])-max(a[k],c[k])for k in range(3)]
            if min(x)>1e-7 and frozenset((n,m))not in known:broad.append({'pair':[n,m],'AABB_overlap_m':x})
    # The only remaining broad-phase candidates are four web/cylinder AABB false overlaps.
    # Minimum radial distance of entire web box to the tank axis exceeds outer shell radius.
    false_cyl=[]
    for row in broad:
        n,m=row['pair'];assert n.startswith('Tank_cradle_web_')and m=='Tank_rolled_cylindrical_shell',(n,m)
        a,b=parts[n]['bounds'];dy=max(a[1]-1.84,1.84-b[1],0);dz=max(a[2]-1.03,1.03-b[2],0)
        radial=math.hypot(dy,dz);assert radial>.45+.001
        false_cyl.append({'pair':[n,m],'conservative_radial_separation_m':radial-.45})
    assert len(false_cyl)==4
    return {'state':'SOURCE_ONLY_ROOF_SERVICE_CLUSTER_NOT_NATIVE_NOT_RENDERED_NOT_AAA','source_sha256':sha(Path(__file__)),'unit':'metre','minimum_virtual_site_dimensions_m':SITE,'virtual_roof_not_emitted':True,'clear_walkway_rect_xy_m':WALK,'clear_walkway_width_m':WALK[3]-WALK[1],'walkway_positive_AABB_hits':walk_hits,'part_bounds_m':[lo,hi],'parts':len(parts),'triangles':sum(q['triangles']for q in parts.values()),'max_mesh_triangles':max(q['triangles']for q in parts.values()),'all_meshes_closed_positive_oriented_volumes':True,'positive_support_seats':len(seats),'min_verified_seat_intersection_ball_radius_m':min_clear,'full_rooted_to_virtual_host':len(rooted)-1,'source_contact_witnesses':contacts,'actual_louver_open_rays':passages,'actual_louver_blocked_rays':blocked,'source_UV_proof':uv_proof(parts,maps),'exact_CC0_original_roles':maps,'source_non_declared_AABB_candidates_proven_disjoint_by_radial_bound':false_cyl,'unresolved_non_declared_positive_AABB_candidates':[],'integration_requires_measured_host_roof_structure_walkway_collision_and_art':True}
def build_bpy(scene,origin=(0.,0.,0.),yaw_radians=0.):
    """Explicit future call. Separate collection, translated/rotated local module only.
    No virtual roof object, no scene reset, save, render, export or existing source edits.
    """
    import bpy
    from mathutils import Vector
    maps=source_maps();parts,_,_=generate()
    coll=bpy.data.collections.new('Floorfall roof service cluster SOURCE STUDY');scene.collection.children.link(coll)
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
    p=argparse.ArgumentParser();p.add_argument('--proof',action='store_true');a=p.parse_args()
    if not a.proof:p.error('explicit --proof required; no Blender execution from CLI')
    print(json.dumps(proof(),indent=2,sort_keys=True))
