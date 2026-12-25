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
def pipe_sweep(points,r,n=20):
    # Planar routed closed cylinder sweep, exact triangles for curved sides.
    # Each ring uses local centerline tangent and +X perpendicular. No operational geometry.
    v=[];f=[]
    for i,Q in enumerate(points):
        t=unit(sub(points[min(i+1,len(points)-1)],points[max(0,i-1)]))
        U=(1.,0.,0.);assert abs(dot(U,t))<1e-10;V=cross(t,U)
        v.extend(add(Q,add(mul(U,r*math.cos(2*math.pi*j/n)),mul(V,r*math.sin(2*math.pi*j/n))))for j in range(n))
    f.extend([tuple(reversed(range(n))),tuple(range((len(points)-1)*n,len(points)*n))])
    for k in range(len(points)-1):
        for i in range(n):
            j=(i+1)%n;a,b,c,d=k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i
            f.extend(((a,b,c),(a,c,d)))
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
    mesh('Tank_rolled_cylindrical_shell',lathe_x([(.49,R),(1.98,R)],Y,Z,64),'tank_paint',
         tuple((f'Tank_cradle_saddle_{i}',(x,Y,Z-.448))for i,x in enumerate((.74,1.69))),uv_mode='cylinder_body')
    mesh('Tank_left_rounded_end',lathe_x([(.29,.055),(.296,.125),(.305,.20),(.32,.27),(.34,.32),(.365,.365),(.40,.40),(.445,.435),(.49,.45),(.505,.45)],Y,Z,64),'tank_paint',(('Tank_rolled_cylindrical_shell',(.498,Y,Z)),))
    mesh('Tank_right_rounded_end',lathe_x([(1.965,.45),(1.98,.45),(2.02,.435),(2.07,.40),(2.105,.365),(2.13,.32),(2.15,.27),(2.165,.20),(2.174,.125),(2.18,.055)],Y,Z,64),'tank_paint',(('Tank_rolled_cylindrical_shell',(1.972,Y,Z)),))
    for i,x in enumerate((.93,1.50)):
        # Existing upper band identity retained; real split opposite half and clamped fastening.
        mesh(f'Tank_narrow_rolled_band_{i}',annular_sector(x-.027,x+.027,Y,Z,.448,.472,.012,math.pi-.018,48),'galv',(('Tank_rolled_cylindrical_shell',(x,Y,Z+.449)),))
        mesh(f'Tank_rolled_band_lower_{i}',annular_sector(x-.027,x+.027,Y,Z,.448,.472,math.pi+.018,2*math.pi-.012,48),'galv',(('Tank_rolled_cylindrical_shell',(x,Y,Z-.449)),))
        B(f'Tank_band_lug_upper_{i}',(x-.043,1.31,1.039),(x+.043,1.39,1.073),'oxide',((f'Tank_narrow_rolled_band_{i}',(x,1.38,1.055)),))
        B(f'Tank_band_lug_lower_{i}',(x-.043,1.31,.987),(x+.043,1.39,1.021),'oxide',((f'Tank_rolled_band_lower_{i}',(x,1.38,1.005)),))
        C(f'Tank_band_visible_clamp_bolt_{i}',(x,1.338,.979),(x,1.338,1.082),.011,'galv',((f'Tank_band_lug_upper_{i}',(x,1.338,1.055)),(f'Tank_band_lug_lower_{i}',(x,1.338,1.005))),N=16)
        for k,z in enumerate((.987,1.073)):
            C(f'Tank_band_hex_nut_{i}_{k}',(x,1.338,z-.008),(x,1.338,z+.009),.022,'oxide',((f'Tank_band_visible_clamp_bolt_{i}',(x,1.338,z)),(f'Tank_band_lug_{"lower" if k==0 else "upper"}_{i}',(x,1.338,z+(.004 if k==0 else -.004)))),N=6)
    # Narrow physical seams around each end of the formed tank, not broad printed rust.
    for i,x in enumerate((.502,1.972)):
        mesh(f'Tank_end_weld_bead_{i}',annular_sector(x-.011,x+.011,Y,Z,.447,.463,.001,2*math.pi-.001,64),'oxide',
             (('Tank_rolled_cylindrical_shell',(x,Y,Z+.448)),('Tank_left_rounded_end'if i==0 else'Tank_right_rounded_end',(x,Y,Z+.448))))
    # Static inspection cover oriented tangentially on real cylindrical shell.
    A=unit((0.,-.90,.43));defpoint=lambda t:(1.23,Y+t*A[1],Z+t*A[2])
    C('Tank_inspection_port_neck',defpoint(.432),defpoint(.496),.094,'galv',(('Tank_rolled_cylindrical_shell',defpoint(.440)),),N=32)
    C('Tank_inspection_weld_collar',defpoint(.433),defpoint(.450),.109,'oxide',(('Tank_rolled_cylindrical_shell',defpoint(.441)),('Tank_inspection_port_neck',defpoint(.441))),N=40)
    C('Tank_inspection_port_rounded_lid',defpoint(.486),defpoint(.518),.119,'tank_paint',(('Tank_inspection_port_neck',defpoint(.491)),),N=40)
    for j in range(6):
        ang=2*math.pi*j/6;U=(1.,0.,0.);V=cross(A,U)
        a=add(defpoint(.507),add(mul(U,.093*math.cos(ang)),mul(V,.093*math.sin(ang))))
        b=add(a,mul(A,.022))
        C(f'Tank_inspection_hex_bolt_{j}',a,b,.0135,'oxide',(('Tank_inspection_port_rounded_lid',add(a,mul(A,.006))),),N=6)
    # Foot bolts seated on actual flange and plinth, not floating studs.
    for i,x in enumerate((.74,1.69)):
        for j,(dx,yy) in enumerate(((-.12,1.43),(.12,1.43),(-.12,2.24),(.12,2.24))):
            C(f'Tank_foot_anchor_bolt_{i}_{j}',(x+dx,yy,.102),(x+dx,yy,.181),.0105,'oxide',
              ((f'Tank_cradle_foot_{i}',(x+dx,yy,.14)),(f'Tank_base_plinth_{i}',(x+dx,yy,.106))),N=16)
            C(f'Tank_foot_anchor_hex_{i}_{j}',(x+dx,yy,.153),(x+dx,yy,.179),.021,'galv',
              ((f'Tank_foot_anchor_bolt_{i}_{j}',(x+dx,yy,.165)),(f'Tank_cradle_foot_{i}',(x+dx,yy,.156))),N=6)
    # Real front-side routed capped elbow and physically grounded little support.
    # Source scenery only; no operational pressure/flow representation.
    pts=[(1.82,1.426,.88),(1.82,1.215,.88)]
    pts.extend((1.82,1.215-.10*math.sin(t),.78+.10*math.cos(t))for t in [math.pi/2*i/12 for i in range(1,13)])
    pts.append((1.82,1.115,.32))
    mesh('Tank_front_capped_elbow_routing',pipe_sweep(pts,.032,24),'galv',(('Tank_rolled_cylindrical_shell',(1.82,1.423,.88)),))
    C('Tank_front_elbow_collar',(1.82,1.41,.88),(1.82,1.46,.88),.047,'oxide',(('Tank_front_capped_elbow_routing',(1.82,1.415,.88)),('Tank_rolled_cylindrical_shell',(1.82,1.445,.88))),N=24)
    C('Tank_elbow_dead_end_cap',(1.82,1.115,.305),(1.82,1.115,.338),.046,'oxide',(('Tank_front_capped_elbow_routing',(1.82,1.115,.329)),),N=24)
    B('Tank_pipe_bracket_root',(1.77,1.255,.085),(1.87,1.30,.42),'galv',(('Tank_base_plinth_1',(1.82,1.275,.10)),))
    B('Tank_pipe_bracket_actual_arm',(1.77,1.10,.33),(1.87,1.29,.37),'oxide',(('Tank_pipe_bracket_root',(1.82,1.275,.35)),('Tank_front_capped_elbow_routing',(1.82,1.115,.35)),('Tank_elbow_dead_end_cap',(1.82,1.115,.334))))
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
    B('Shack_louver_header',(2.69,1.16,1.32),(3.64,1.29,1.62),'roof_paint',(('Shack_front_left',(2.695,1.22,1.40)),('Shack_front_mid',(3.635,1.22,1.40))))
    B('Shack_service_access_panel',(3.75,1.18,.11),(4.05,1.25,1.47),'galv',(('Shack_cast_plinth',(3.9,1.21,.115)),('Shack_front_mid',(3.755,1.21,.60)),('Shack_front_right',(4.045,1.21,.60))))
    B('Shack_access_small_repair_patch',(3.84,1.155,.32),(3.99,1.195,.63),'oxide',(('Shack_service_access_panel',(3.88,1.185,.45)),))
    # Small real door leaf hinge barrels and bent service pull, seated into existing panel.
    for i,z in enumerate((.41,1.16)):
        B(f'Shack_access_hinge_leaf_{i}',(3.755,1.145,z-.065),(3.825,1.195,z+.065),'galv',(('Shack_service_access_panel',(3.790,1.188,z)),('Shack_front_mid',(3.7575,1.18,z))))
        C(f'Shack_access_hinge_pin_{i}',(3.77,1.143,z-.061),(3.77,1.143,z+.061),.016,'oxide',((f'Shack_access_hinge_leaf_{i}',(3.77,1.153,z)),),N=16)
    for i,z in enumerate((.79,.96)):
        B(f'Shack_access_pull_seat_{i}',(3.955,1.16,z-.035),(4.015,1.195,z+.035),'galv',(('Shack_service_access_panel',(3.98,1.185,z)),))
    # Pipe sweep in YZ plane with actual 25mm projection and both terminal seats.
    pts=[(3.985,1.182,.79),(3.985,1.131,.79),(3.985,1.111,.81),(3.985,1.111,.94),(3.985,1.131,.96),(3.985,1.182,.96)]
    mesh('Shack_access_curved_pull',pipe_sweep(pts,.012,16),'galv',(('Shack_access_pull_seat_0',(3.985,1.18,.79)),('Shack_access_pull_seat_1',(3.985,1.18,.96)),('Shack_service_access_panel',(3.985,1.181,.79))))
    # Deep actual louver faces: thin angled cross-section blades, visible dark receiver behind.
    B('Louver_left_jamb',(2.68,1.135,.59),(2.74,1.37,1.34),'oxide',(('Shack_front_left',(2.69,1.21,.8)),))
    B('Louver_right_jamb',(3.59,1.135,.59),(3.65,1.37,1.34),'oxide',(('Shack_front_mid',(3.64,1.21,.8)),))
    for i in range(7):
        z=.65+.10*i;profile=[(1.19,z-.008),(1.33,z-.043),(1.34,z-.022),(1.20,z+.012)]
        mesh(f'Louver_real_angled_slats_{i}',prism_x(2.72,3.61,profile),'louver_paint',
             (('Louver_left_jamb',(2.73,1.245,z-.012)),('Louver_right_jamb',(3.60,1.245,z-.012))))
    B('Louver_deep_receiver',(2.71,2.54,.58),(3.64,2.66,1.35),'dark',(('Shack_shell_rear',(3.2,2.635,.8)),))
    # Real sloping folded roof cap and narrow rim; geometric roof shape not second block.
    profile=[(1.10,1.60),(2.80,1.49),(2.80,1.56),(1.10,1.67)]
    mesh('Shack_sloping_metal_roof',prism_x(2.39,4.29,profile),'roof_paint',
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
        period=maps['rusty_metal_04']['physical_width_m']if p['role']in ('oxide','tank_paint','roof_paint','louver_paint','paint')else maps['scuffed_cement']['physical_width_m']if p['role']=='repair_concrete'else 1.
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
    disjoint=[]
    for row in broad:
        n,m=row['pair']
        if n.startswith('Tank_cradle_web_')and m=='Tank_rolled_cylindrical_shell':
            a,b=parts[n]['bounds'];dy=max(a[1]-1.84,1.84-b[1],0);dz=max(a[2]-1.03,1.03-b[2],0)
            separation=math.hypot(dy,dz)-.45;assert separation>.001
            disjoint.append({'pair':[n,m],'radial_separation_m':separation})
        elif (n=='Tank_rolled_cylindrical_shell'and m.startswith('Tank_inspection'))or (n in ('Tank_inspection_port_neck','Tank_inspection_weld_collar')and m.startswith('Tank_inspection')):
            axis=unit((0.,-.90,.43));O=(1.23,1.84,1.03)
            amax=max(dot(sub(x,O),axis)for x in parts[n]['v']);bmin=min(dot(sub(x,O),axis)for x in parts[m]['v'])
            separation=bmin-amax;assert separation>.001,(n,m,separation)
            disjoint.append({'pair':[n,m],'separating_actual_projection_axis':axis,'separation_m':separation})
        elif n=='Tank_front_capped_elbow_routing'and m=='Tank_pipe_bracket_root':
            # Every pipe triangle whose z span meets the root has its full Y interval
            # in front of the root; remaining tube triangles are vertically disjoint.
            root_lo,root_hi=parts[m]['bounds'];candidates=[(a,b,c)for a,b,c in triangles(parts[n]['v'],parts[n]['f'])if min(a[2],b[2],c[2])<=root_hi[2] and max(a[2],b[2],c[2])>=root_lo[2]]
            separation=root_lo[1]-max(q[1]for tri in candidates for q in tri);assert separation>.001
            disjoint.append({'pair':[n,m],'source_triangles_Y_separation_m':separation})
        else:raise AssertionError(('unclassified broad pair',n,m))
    return {'state':'SOURCE_ONLY_ROOF_SERVICE_CLUSTER_NOT_NATIVE_NOT_RENDERED_NOT_AAA','source_sha256':sha(Path(__file__)),'unit':'metre','minimum_virtual_site_dimensions_m':SITE,'virtual_roof_not_emitted':True,'clear_walkway_rect_xy_m':WALK,'clear_walkway_width_m':WALK[3]-WALK[1],'walkway_positive_AABB_hits':walk_hits,'part_bounds_m':[lo,hi],'parts':len(parts),'triangles':sum(q['triangles']for q in parts.values()),'max_mesh_triangles':max(q['triangles']for q in parts.values()),'all_meshes_closed_positive_oriented_volumes':True,'positive_support_seats':len(seats),'min_verified_seat_intersection_ball_radius_m':min_clear,'full_rooted_to_virtual_host':len(rooted)-1,'source_contact_witnesses':contacts,'actual_louver_open_rays':passages,'actual_louver_blocked_rays':blocked,'source_UV_proof':uv_proof(parts,maps),'exact_CC0_original_roles':maps,'source_non_declared_AABB_candidates_proven_disjoint':disjoint,'unresolved_non_declared_positive_AABB_candidates':[],'integration_requires_measured_host_roof_structure_walkway_collision_and_art':True}
def explicit_triangles(parts,maps):
    result={}
    for n,p in parts.items():
        period=maps['rusty_metal_04']['physical_width_m']if p['role']in ('oxide','tank_paint','roof_paint','louver_paint','paint')else maps['scuffed_cement']['physical_width_m']if p['role']=='repair_concrete'else 1.
        fs=[];charts=[];lineage=[]
        for pi,poly in enumerate(p['f']):
            cuv,U,V,N=surface_uv(p,pi,period);directed=Counter()
            for j in range(1,len(poly)-1):
                ids=(0,j,j+1);tri=tuple(poly[k]for k in ids);chart=tuple(cuv[k]for k in ids)
                a,b,c=(p['v'][k]for k in tri);assert dot(unit(cross(sub(b,a),sub(c,a))),N)>1-1e-10
                for x,y in zip(tri,tri[1:]+tri[:1]):directed[x,y]+=1
                fs.append(tri);charts.append((chart,U,V,N,period));lineage.append((pi,ids))
            boundary=Counter({(x,y):v-directed[y,x]for (x,y),v in directed.items()if v-directed[y,x]>0})
            assert boundary==Counter(zip(poly,poly[1:]+poly[:1]))
        vol,tr=valid(p['v'],fs);assert tr==p['triangles'] and abs(vol-p['volume'])<1e-12
        result[n]=dict(p,f=fs,charts=charts,source_face_lineage=lineage,source_ordered_boundary_preserved=True)
    return result
BASE_PROOF=proof
def proof():
    p=BASE_PROOF();parts,seats,host=generate();tr=explicit_triangles(parts,source_maps())
    oldp=HERE.parent/'floorfall_cloud_r12_roof_service_cluster_R1B'/'SOURCE_GEOMETRY_RECEIPT.json'
    old=json.loads(oldp.read_text());assert sha(oldp)=='7614e406ee1941fe1e5c44685242023862b54d515cfdfcc67bcefc9943938086'
    # Preserve every original physical witness (excluding none) and all original louver rays.
    oldseats={(r['child'],r['parent'],tuple(r['interior_witness']))for r in old['source_contact_witnesses']};newseats=set(seats);assert oldseats<=newseats
    for a,b,w in seats:
        A=tr[a];B=host if b=='VIRTUAL_ROOF'else tr[b]
        va,da=interior(w,A);vb,db=interior(w,B);assert va and vb and min(da,db)>.0002
    for k in ('actual_louver_open_rays','actual_louver_blocked_rays'):
        for row in old[k]:
            assert json.loads(json.dumps(first_hit(tr,row['origin'],(0,1,0))))==row['first_hit']
    p.update({'state':'SOURCE_ONLY_ROOF_R2_ART_REFINEMENT_EXPLICIT_TRIANGLES_NOT_NATIVE_NOT_RENDERED_NOT_AAA','explicit_triangle_faces':sum(len(q['f'])for q in tr.values()),'all_original_96_seat_and_14_ray_witnesses_preserved':True,'material_zone_contract':{'tank_paint':'muted coating, source rust mask localized at physical end seams/bottom/pipe runoff','roof_paint':'sheltered roof/header with exposed drip edge, lid corners and localized wear','louver_paint':'protected slat body, corrosion at outer ends and lower guides','paint':'aged muted enclosure panel, localized source lower edges/joins with physical patches','oxide':'exposed small seams/fasteners/feet/collar only','galv':'tarnished procedural supporting hardware, no scan claim','repair_concrete':'exact scuffed floor proxy only on actual repairs/plinth','concrete':'localized original procedural roof dirt around mounted foot/pipe and parapet'}})
    # Geometric surface area, not rendered visible pixel area; quantifies removal of blanket raw oxide.
    role_area={}
    for q in parts.values():
        role_area[q['role']]=role_area.get(q['role'],0.)+sum(norm(cross(sub(b,a),sub(c,a)))/2 for a,b,c in triangles(q['v'],q['f']))
    p['source_total_surface_area_by_role_m2']=role_area
    p['source_unmasked_raw_oxide_area_fraction']=role_area['oxide']/sum(role_area.values())
    assert p['source_unmasked_raw_oxide_area_fraction']<.10
    return p
MATERIAL_NAMES={
 'oxide':'R2 exposed small CC0 oxide hardware',
 'tank_paint':'R2 tank surviving muted coating with bounded CC0 exposure',
 'roof_paint':'R2 roof hood surviving coating with bounded CC0 exposure',
 'louver_paint':'R2 sheltered slat coating with bounded CC0 exposure',
 'paint':'R2 enclosure weathered coating with bounded CC0 exposure',
 'repair_concrete':'R2 CC0 localized plinth scuffed cement repair proxy',
 'concrete':'R2 aged mineral cast bounded procedural runoff',
 'galv':'R2 tarnished rolled hardware procedural study','dark':'R2 deep louver receiver procedural study'}
HYBRID={'tank_paint','roof_paint','louver_paint','paint'}
def build_bpy(scene,origin=(0.,0.,0.),yaw_radians=0.):
    """Future explicit candidate only. Real exact triangle meshes; no scene reset/render/export."""
    import bpy
    maps=source_maps();original_parts,_,_=generate();parts=explicit_triangles(original_parts,maps)
    coll=bpy.data.collections.new('Floorfall R2 Roof Service REFINE SOURCE STUDY');scene.collection.children.link(coll)
    anchor=bpy.data.objects.new('Roof R2 local coating metric origin',None);coll.objects.link(anchor);anchor.location=origin;anchor.rotation_euler.z=yaw_radians
    setup={'oxide':((.18,.13,.10),.75,.60),'tank_paint':((.125,.145,.127),.65,.08),'roof_paint':((.105,.13,.126),.68,.06),'louver_paint':((.105,.125,.12),.70,.10),'paint':((.115,.15,.132),.69,.07),'repair_concrete':((.35,.32,.28),.79,0.),'concrete':((.23,.24,.22),.84,0.),'galv':((.165,.185,.178),.72,.76),'dark':((.083,.09,.080),.85,0.)}
    mats={}
    for role,(col,rough,metal)in setup.items():
        m=bpy.data.materials.new(MATERIAL_NAMES[role]);m.use_nodes=True;m.diffuse_color=(*col,1);n=m.node_tree.nodes;l=m.node_tree.links;bs=n.get('Principled BSDF')
        bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
        asset='rusty_metal_04'if role in HYBRID|{'oxide'}else'scuffed_cement'if role=='repair_concrete'else None
        tx={}
        if asset:
            cfg=maps[asset];uv=n.new('ShaderNodeUVMap');uv.uv_map='ScanMetricPBR'
            for r,row in cfg['roles'].items():
                path=HERE.parent/row['relative_path'];im=bpy.data.images.load(str(path),check_existing=True);im.colorspace_settings.name='sRGB'if r=='diff'else'Non-Color'
                assert list(im.size)==[2048,2048] and im.source=='FILE' and im.packed_file is None and sha(path)==row['sha256']
                t=n.new('ShaderNodeTexImage');t.name='EXACT_CC0_'+r;t.image=im;t.extension='REPEAT';t.projection='FLAT';l.new(uv.outputs['UV'],t.inputs['Vector']);tx[r]=t
        if role in ('oxide','repair_concrete'):
            l.new(tx['diff'].outputs['Color'],bs.inputs['Base Color']);l.new(tx['rough'].outputs['Color'],bs.inputs['Roughness'])
            no=n.new('ShaderNodeNormalMap');no.space='TANGENT';no.uv_map='ScanMetricPBR';no.inputs['Strength'].default_value=.42 if role=='oxide'else .35;l.new(tx['nor_gl'].outputs['Color'],no.inputs['Color']);l.new(no.outputs['Normal'],bs.inputs['Normal'])
            if 'metal'in tx:l.new(tx['metal'].outputs['Color'],bs.inputs['Metallic'])
            else:assert bs.inputs['Metallic'].default_value==0 and not bs.inputs['Metallic'].is_linked
            mats[role]=m;continue
        tc=n.new('ShaderNodeTexCoord');tc.object=anchor
        xyz=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Object'],xyz.inputs[0]);X,Y,Z=(xyz.outputs[q]for q in ('X','Y','Z'))
        noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=3.4 if role=='concrete'else 5.2;noise.inputs['Detail'].default_value=3.5;noise.inputs['Roughness'].default_value=.72;l.new(tc.outputs['Object'],noise.inputs['Vector'])
        def f(op,a,b=None,name=None):
            q=n.new('ShaderNodeMath');q.operation=op
            if name:q.name=name
            for i,v in enumerate((a,b)):
                if v is None:continue
                if isinstance(v,(float,int)):q.inputs[i].default_value=float(v)
                else:l.new(v,q.inputs[i])
            return q.outputs[0]
        def clamp(a):return f('MINIMUM',1.,f('MAXIMUM',0.,a))
        def band(a,c,r):return clamp(f('SUBTRACT',1.,f('DIVIDE',f('ABSOLUTE',f('SUBTRACT',a,c)),r)))
        def lower(a,end,width):return clamp(f('DIVIDE',f('SUBTRACT',end,a),width))
        def higher(a,start,width):return clamp(f('DIVIDE',f('SUBTRACT',a,start),width))
        def maxn(*a):
            q=a[0]
            for v in a[1:]:q=f('MAXIMUM',q,v)
            return q
        def prod(*a):
            q=a[0]
            for v in a[1:]:q=f('MULTIPLY',q,v)
            return q
        def mix(name,mask,a,b):
            q=n.new('ShaderNodeMixRGB');q.name=name;q.blend_type='MIX'
            l.new(mask,q.inputs[0])
            for i,v in ((1,a),(2,b)):
                if isinstance(v,tuple):q.inputs[i].default_value=v
                else:l.new(v,q.inputs[i])
            return q.outputs[0]
        ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.13;ramp.color_ramp.elements[0].color=(*(q*.69 for q in col),1);ramp.color_ramp.elements[1].position=.87;ramp.color_ramp.elements[1].color=(*(q*1.16 for q in col),1);l.new(noise.outputs['Fac'],ramp.inputs[0])
        coat=ramp.outputs['Color']
        rm=n.new('ShaderNodeMapRange');rm.inputs['From Min'].default_value=0.;rm.inputs['From Max'].default_value=1.;rm.inputs['To Min'].default_value=max(.3,rough-.14);rm.inputs['To Max'].default_value=min(.96,rough+.13);l.new(noise.outputs['Fac'],rm.inputs[0]);coating_rough=rm.outputs['Result']
        fine=n.new('ShaderNodeTexNoise');fine.inputs['Scale'].default_value=72. if role=='concrete'else 100.;fine.inputs['Detail'].default_value=2.5;l.new(tc.outputs['Object'],fine.inputs['Vector'])
        bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.29;bump.inputs['Distance'].default_value=.006 if role=='concrete'else .0025;l.new(fine.outputs['Fac'],bump.inputs['Height'])
        if role in HYBRID:
            # Shared same source exposure mask over all four donor channels. Spatial zones are
            # anchored to exact pipe/seam/roof/louver geometry in module-local metres.
            if role=='tank_paint':
                end=prod(maxn(band(X,.50,.11),band(X,1.97,.11)),.86)
                bottom=prod(lower(Z,.84,.25),.75)
                drip=prod(band(X,1.40,.14),lower(Y,1.88,.35),lower(Z,1.48,.50),.72)
                elbow=prod(band(X,1.82,.22),band(Y,1.42,.30),lower(Z,1.04,.34),.85)
                zone=maxn(end,bottom,drip,elbow)
            elif role=='roof_paint':
                lip=prod(maxn(band(Y,1.10,.17),band(Y,2.80,.19)),.80)
                corner=prod(maxn(band(X,2.40,.16),band(X,4.28,.16)),.68)
                vent=prod(band(X,3.36,.26),band(Y,2.22,.27),.70)
                # Header uses same weathered role but normal front plane is largely protected.
                zone=maxn(lip,corner,vent)
            elif role=='louver_paint':
                guide=prod(maxn(band(X,2.72,.16),band(X,3.61,.16)),.78)
                lower_guide=prod(lower(Z,.84,.24),.48)
                zone=maxn(guide,lower_guide)
            else:
                base=prod(lower(Z,.39,.29),.74)
                seam=prod(maxn(band(X,2.55,.08),band(X,3.75,.08),band(X,4.14,.08)),lower(Y,1.60,.45),.54)
                runoff=prod(band(X,3.88,.17),lower(Z,1.22,.70),lower(Y,1.46,.40),.44)
                zone=maxn(base,seam,runoff)
            modulation=f('ADD',.36,prod(noise.outputs['Fac'],.64))
            mask=f('MULTIPLY',zone,modulation,name='R2_SHARED_PHYSICAL_EXPOSURE_MASK')
            baseout=mix('R2_masked_diffuse',mask,coat,tx['diff'].outputs['Color']);l.new(baseout,bs.inputs['Base Color'])
            rout=mix('R2_masked_roughness',mask,coating_rough,tx['rough'].outputs['Color']);l.new(rout,bs.inputs['Roughness'])
            mout=mix('R2_masked_metallic',mask,(metal,metal,metal,1),tx['metal'].outputs['Color']);l.new(mout,bs.inputs['Metallic'])
            nout=mix('R2_masked_GL_normal',mask,(.5,.5,1,1),tx['nor_gl'].outputs['Color'])
            no=n.new('ShaderNodeNormalMap');no.space='TANGENT';no.uv_map='ScanMetricPBR';no.inputs['Strength'].default_value=.38;l.new(nout,no.inputs['Color']);l.new(no.outputs['Normal'],bump.inputs['Normal']);l.new(bump.outputs['Normal'],bs.inputs['Normal'])
        else:
            # Source original cast weather response is tightly localized below actual feet/pipe
            # and rear parapet instead of changing all surfaces or adding a fictitious wet scan.
            if role=='concrete':
                foot=prod(maxn(band(X,.74,.47),band(X,1.69,.47)),band(Y,1.84,.80),lower(Z,.13,.13),.74)
                drain=prod(band(X,1.82,.27),band(Y,1.20,.38),lower(Z,.16,.16),.88)
                rear=prod(band(Y,3.05,.19),lower(Z,.29,.29),.72)
                mask=prod(maxn(foot,drain,rear),f('ADD',.35,prod(noise.outputs['Fac'],.65)))
                shaded=mix('R2_local_cast_runoff',mask,coat,(.075,.085,.060,1));l.new(shaded,bs.inputs['Base Color'])
            else:l.new(coat,bs.inputs['Base Color'])
            l.new(coating_rough,bs.inputs['Roughness']);l.new(bump.outputs['Normal'],bs.inputs['Normal'])
        mats[role]=m
    for name,p in parts.items():
        me=bpy.data.meshes.new(name);me.from_pydata(p['v'],[],p['f']);me.update();assert not me.validate(verbose=False)
        assert all(len(q.vertices)==3 and not q.use_smooth for q in me.polygons)
        ob=bpy.data.objects.new(name,me);coll.objects.link(ob);ob.location=origin;ob.rotation_euler.z=yaw_radians;me.materials.append(mats[p['role']])
        uv=me.uv_layers.new(name='ScanMetricPBR');uv.active_render=True;expected={}
        for poly in me.polygons:
            coord,U,V,N,period=p['charts'][poly.index];assert len(coord)==len(poly.loop_indices) and dot(tuple(poly.normal),N)>.99999
            for li,xy in zip(poly.loop_indices,coord):uv.data[li].uv=xy;expected[li]=(tuple(xy),U,V,N)
        def fresh():
            layer=me.uv_layers.get('ScanMetricPBR');assert layer and layer.active_render
            a=[tuple(layer.data[i].uv)for i in range(len(me.loops))];b=[tuple(layer.uv[i].vector)for i in range(len(me.loops))]
            assert a==b and max(max(abs(x-y)for x,y in zip(a[i],expected[i][0]))for i in range(len(a)))<2e-6
            return a
        pre=fresh();me.calc_tangents(uvmap='ScanMetricPBR');assert fresh()==pre
        for loop in me.loops:
            _,U,V,N=expected[loop.index];T=tuple(loop.tangent);B=tuple(loop.bitangent)
            assert min(dot(T,U),dot(B,V),dot(cross(T,B),N),loop.bitangent_sign)>.999,(name,loop.index)
        me.free_tangents();assert fresh()==pre
    return coll
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--proof',action='store_true');a=p.parse_args()
    if not a.proof:p.error('explicit --proof required; no Blender execution from CLI')
    print(json.dumps(proof(),indent=2,sort_keys=True))
