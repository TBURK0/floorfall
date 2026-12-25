"""Original source-only Floorfall curb refuse. No bpy, no downloaded files."""
from dataclasses import dataclass, field
import math, collections, hashlib, json, pathlib
P=pathlib.Path(__file__).resolve().parent
TAU=2*math.pi
@dataclass
class Mesh:
    name:str
    vertices:list
    triangles:list
    roles:list
    parent:str|None=None
    support:dict=field(default_factory=dict)
    uv:list=field(default_factory=list)
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def mul(a,s):return tuple(x*s for x in a)
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def length(a):return math.sqrt(dot(a,a))
def unit(a):
    z=length(a);assert z>0
    return mul(a,1/z)
def bounds(v):return [[min(x[i]for x in v)for i in range(3)],[max(x[i]for x in v)for i in range(3)]]
def mesh(n,V,F,roles,parent=None,support=None):
    M=Mesh(n,[tuple(map(float,v))for v in V],[tuple(t)for t in F],list(roles),parent,support or {})
    assert len(F)==len(roles)
    # Preserve physically metric per-triangle UV witness; later seam-aware bake/atlas required.
    for t in M.triangles:
        a,b,c=[M.vertices[i]for i in t];u=unit(sub(b,a));normal=unit(cross(sub(b,a),sub(c,a)));v=cross(normal,u)
        M.uv.append([(dot(sub(q,a),u)/.5,dot(sub(q,a),v)/.5)for q in (a,b,c)])
    return M
def quad(F,roles,a,b,c,d,r,alternate=False):
    if alternate:F.extend(((a,b,d),(b,c,d)))
    else:F.extend(((a,b,c),(a,c,d)))
    roles.extend((r,r))
def bag(n,rx,ry,h,phase,body,creases,lean):
    # Human-scaled folded plastic, unique asymmetric cross sections, no repeated sphere.
    N=20
    levels=[(0,.67,.72,0,0),(.055,1.,.88,-.035,.025),(.27,.96,1.,.02,-.035),(.56,.84,.88,.08,.01),(.79,.58,.64,.10,.035),(.91,.30,.31,.11,.025),(1.,.13,.15,.12,.03),(1.07,.105,.12,.13,.035)]
    rings=[]
    for j,(z,fx,fy,cx,cy) in enumerate(levels):
        ring=[]
        for i in range(N):
            a=TAU*i/N
            # Deep continuous folds in two sectors, not random triangle color; shoulder local pinch.
            fold=.065*math.sin(3*a+phase+.32*j)+.043*math.cos(5*a-phase-.27*j)
            for k in creases:
                d=abs((i-k+N/2)%N-N/2)
                fold-= (.14 if j in (2,3,4) else .06)*math.exp(-(d/1.15)**2)
            q=1+fold
            drift=lean*z*h
            ring.append(((cx*rx+drift)+rx*fx*q*math.cos(a),(cy*ry)+ry*fy*q*math.sin(a),h*z))
        rings.append(ring)
    V=[q for ring in rings for q in ring]
    V.append((sum(q[0]for q in rings[0])/N,sum(q[1]for q in rings[0])/N,0.))
    bot=len(V)-1
    V.append((sum(q[0]for q in rings[-1])/N,sum(q[1]for q in rings[-1])/N,h*1.075));top=len(V)-1
    F=[];R=[]
    for i in range(N):
        k=(i+1)%N;F.append((bot,k,i));R.append(body)
    for j in range(len(rings)-1):
        for i in range(N):
            k=(i+1)%N
            near=min(abs((i-c+N/2)%N-N/2)for c in creases)
            role=body
            if near<=1 and j in (2,3,4):role='plastic_fold_dark'
            elif j in (0,1) and i in (7,8,9):role='plastic_grimed_hem'
            elif j in (3,4) and i in (14,15,16):role='plastic_damp_fold'
            quad(F,R,j*N+i,j*N+k,(j+1)*N+k,(j+1)*N+i,role,(i+j)%2==1)
    j=len(rings)-1
    for i in range(N):F.append((top,j*N+i,j*N+(i+1)%N));R.append(body)
    B=mesh(n,V,F,R)
    # Tie is a true annular collar around a neck interval. Its inner surface overlaps
    # original neck surface radially by 1.5mm and outer extends 2.8mm.
    lo,hi=rings[-2],rings[-1]
    def interp(t):
        q=[tuple((1-t)*a[k]+t*b[k]for k in range(3))for a,b in zip(lo,hi)]
        c=(sum(v[0]for v in q)/N,sum(v[1]for v in q)/N,q[0][2])
        return q,c
    q0,c0=interp(.23);q1,c1=interp(.77)
    def offset(q,c,amount):
        return [(v[0]+amount*unit((v[0]-c[0],v[1]-c[1],0))[0],v[1]+amount*unit((v[0]-c[0],v[1]-c[1],0))[1],v[2])for v in q]
    inner=.0015;outer=.0028
    # inner and outer actual ring vertices relative to exact source interpolation.
    V2=offset(q0,c0,outer)+offset(q1,c1,outer)+offset(q1,c1,-inner)+offset(q0,c0,-inner)
    F2=[];R2=[]
    for i in range(N):
        k=(i+1)%N
        quad(F2,R2,i,k,N+k,N+i,'tie_dark')
        quad(F2,R2,N+i,N+k,2*N+k,2*N+i,'tie_dark')
        quad(F2,R2,2*N+i,2*N+k,3*N+k,3*N+i,'tie_dark')
        quad(F2,R2,3*N+i,3*N+k,k,i,'tie_dark')
    T=mesh(n+'_gathered_tie',V2,F2,R2,n,{'type':'exact_source_neck_radial_interpolation','radial_inner_overlap_m':inner,'outer_projection_m':outer,'neck_interval_m':[q0[0][2],q1[0][2]],'paired_body_ring_indices':[len(rings)-2,len(rings)-1],'anchor_count':2*N})
    # Two drooping short tie ends. Attach at exact interpolated ring edges;
    # tail root begins on mid-surface with a millimetre radial embed.
    tails=[]
    for ix,sg,d in [(3,1,.061),(13,-1,.047)]:
        q,c=interp(.50);v=q[ix];r=unit((v[0]-c[0],v[1]-c[1],0));side=(-r[1],r[0],0.)
        # closed ribbon with sections perpendicular to radial direction; source collar covers root z.
        stations=[(0.,0.,0.,.006),(.020,sg*.012,-.005,.007),(d*.70,sg*.023,-.018,.006),(d,sg*.026,-.043,.0035)]
        rr=[]
        for u,s,z,w in stations:
            cc=add(v,add(mul(r,u),add(mul(side,s),(0,0,z))))
            rr.append([add(cc,add(mul(side,a*w),(0,0,b*.0013)))for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))])
        vv=[q for r0 in rr for q in r0];ff=[];rs=[]
        # frame (r,side,z) right-handed; ring side, z CCW; caps opposite.
        quad(ff,rs,0,3,2,1,'tie_dark')
        for j in range(len(rr)-1):
            for i in range(4):
                k=(i+1)%4;quad(ff,rs,4*j+i,4*j+k,4*(j+1)+k,4*(j+1)+i,'tie_dark')
        j=(len(rr)-1)*4;quad(ff,rs,j,j+1,j+2,j+3,'tie_dark')
        tails.append(mesh(n+f'_tie_tail_{ix}',vv,ff,rs,T.name,{'type':'tie_ribbon_root_on_neck_interpolated_ring','source_ring_index':ix,'root_center_m':list(v),'collar_radial_inner_m':inner,'collar_radial_outer_m':outer,'root_half_thickness_m':.0013}))
    return [B,T,*tails]
def box(n,a,b,r,parent=None):
    x,y,z=a;X,Y,Z=b
    V=[(x,y,z),(X,y,z),(X,Y,z),(x,Y,z),(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)]
    F=[];R=[]
    for ids in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):quad(F,R,*ids,r)
    return mesh(n,V,F,R,parent,{'type':'planar_box_seat'}if parent else {})
def crate():
    # Low salvaged ventilated bottle crate, real open top, missing mid rail, worn foot.
    w=.43;d=.31;h=.205;e=.031
    out=[box('crate_base', (0,0,0),(w,d,.032),'crate_faded_olive')]
    for i,(x,y)in enumerate(((0,0),(w-e,0),(0,d-e),(w-e,d-e))):
        out.append(box(f'crate_corner_{i}',(x,y,.032),(x+e,y+e,h),'crate_worn_corner','crate_base'))
    for name,y,parent in [('front',0,'crate_corner_0'),('back',d-e,'crate_corner_2')]:
        for k,z in enumerate((.061,.145)):
            if name=='front' and k==1:continue
            out.append(box(f'crate_{name}_rail_{k}',(e,y,z),(w-e,y+e,z+.035),'crate_faded_olive',parent))
    for name,x,parent in [('left',0,'crate_corner_0'),('right',w-e,'crate_corner_1')]:
        for k,z in enumerate((.06,.145)):
            out.append(box(f'crate_{name}_rail_{k}',(x,e,z),(x+e,d-e,z+.035),'crate_faded_olive',parent))
    # A smaller plate repair bolted to surviving upper side rail, no fictitious holes.
    out.append(box('crate_old_repair_plate',(.004,.08,.18),(.027,.18,.205),'crate_rust_patch','crate_left_rail_1'))
    return out
def folded(n,stations,thick,role):
    # 2D strip with actual different crease elevations and finite thickness.
    # x,y0,y1,zTop. First two stations create a genuine area grounded at z=0.
    V=[]
    for x,a,b,z in stations:V.extend(((x,a,z),(x,b,z),(x,a,z-thick),(x,b,z-thick)))
    F=[];R=[]
    for i in range(len(stations)-1):
        a=4*i;b=a+4
        quad(F,R,a,b,b+1,a+1,role)
        quad(F,R,a+2,a+3,b+3,b+2,'paper_grime_underside')
        quad(F,R,a,a+2,b+2,b,'paper_exposed_edge')
        quad(F,R,a+1,b+1,b+3,a+3,'paper_exposed_edge')
    quad(F,R,0,1,3,2,'paper_exposed_edge')
    j=4*(len(stations)-1);quad(F,R,j,j+2,j+3,j+1,'paper_exposed_edge')
    return mesh(n,V,F,R)
def translate(assembly,xstart,yfront):
    b=bounds([v for p in assembly for v in p.vertices]);dx=xstart-b[0][0];dy=yfront-b[1][1]
    for m in assembly:
        m.vertices=[(v[0]+dx,v[1]+dy,v[2])for v in m.vertices]
        if 'root_center_m'in m.support:
            q=m.support['root_center_m'];m.support['root_center_m']=[q[0]+dx,q[1]+dy,q[2]]
    return bounds([v for p in assembly for v in p.vertices])
def overlap(a,b):
    return [min(a[1][i],b[1][i])-max(a[0][i],b[0][i])for i in range(3)]
def proof(m):
    edges=collections.defaultdict(list);V=m.vertices;volume=0.;areas=[];ground=0.;uvareas=[]
    for k,t in enumerate(m.triangles):
        a,b,c=[V[i]for i in t];A=length(cross(sub(b,a),sub(c,a)))/2
        assert A>1e-11,(m.name,k,A);areas.append(A);volume+=dot(a,cross(b,c))/6
        if all(abs(v[2])<1e-12 for v in (a,b,c)):ground+=A
        u,v,w=m.uv[k];uvarea=abs((v[0]-u[0])*(w[1]-u[1])-(v[1]-u[1])*(w[0]-u[0]))/2;assert uvarea>1e-11;uvareas.append(uvarea)
        for x,y in zip(t,t[1:]+t[:1]):edges[tuple(sorted((x,y)))].append((x,y))
    assert volume>1e-10,(m.name,'volume',volume)
    assert all(len(q)==2 and q[0]==q[1][::-1]for q in edges.values()),(m.name,'manifold')
    assert len(m.triangles)<=17000
    return {'triangles':len(m.triangles),'vertices':len(V),'signed_volume_m3':volume,'min_triangle_area_m2':min(areas),'min_metric_UV_area':min(uvareas),'ground_triangle_area_m2':ground,'bounds_m':bounds(V),'geometry_UV_roles_sha256':hashlib.sha256(json.dumps([V,m.triangles,m.uv,m.roles],separators=(',',':')).encode()).hexdigest()}
def build():
    groups=[bag('bag_A_heavy_creased',.226,.167,.405,.37,'plastic_dark_green',[4,11],-.09),
            bag('bag_B_collapsed_black',.186,.152,.257,1.6,'plastic_charcoal',[1,13],.12),
            bag('bag_C_small_split_read',.128,.106,.185,2.9,'plastic_charcoal',[5,16],-.09),
            crate(),
            [folded('crushed_carton_fold',[(0,0,.22,.0035),(.085,.007,.19,.0035),(.15,.013,.17,.039),(.255,.026,.146,.012)],.0035,'cardboard_damp')],
            [folded('creased_paper_strip',[(0,0,.085,.0015),(.045,.008,.079,.0015),(.095,.01,.072,.018),(.15,.02,.06,.006)],.0015,'paper_dirty')],
            [folded('torn_packet_fold',[(0,0,.055,.0018),(.043,.005,.051,.0018),(.08,.012,.045,.011)],.0018,'paper_dirty')]]
    # Adjacent x intervals derived from source bounds, not guessed scene coordinates.
    gaps=[0,.015,.028,.065,.035,.012,.009];fronts=[.397,.423,.361,.383,.431,.437,.393]
    x=.02;gb=[];meshes=[]
    for g,gap,y in zip(groups,gaps,fronts):
        b=translate(g,x+gap,y);assert b[0][1]>=0 and b[1][1]<=.445 and b[0][2]>=-1e-12
        gb.append({'assembly':g[0].name,'bounds_m':b});x=b[1][0];meshes+=g
    assert all(overlap(a['bounds_m'],b['bounds_m'])[0]<=0 for a,b in zip(gb,gb[1:]))
    by={m.name:m for m in meshes};assert len(by)==len(meshes)
    checks={n:proof(m)for n,m in by.items()};seat=[]
    for n,m in by.items():
        if not m.parent:assert checks[n]['ground_triangle_area_m2']>1e-6,n
        else:
            p=by[m.parent]
            if m.support['type']=='planar_box_seat':
                s=overlap(checks[n]['bounds_m'],checks[m.parent]['bounds_m'])
                assert sum(abs(t)<1e-12 for t in s)==1 and all(t>=-1e-12 for t in s)and sum(t>1e-12 for t in s)==2,(n,m.parent,s)
                seat.append({'a':n,'b':m.parent,'type':'actual_axis_aligned_planar_face_seat','area_m2':math.prod(t for t in s if t>1e-12)})
            elif m.support['type']=='exact_source_neck_radial_interpolation':
                assert m.support['radial_inner_overlap_m']>0;seat.append({'a':n,'b':m.parent,**m.support})
            else:
                assert m.support['type']=='tie_ribbon_root_on_neck_interpolated_ring'
                seat.append({'a':n,'b':m.parent,**m.support,'analytic_anchor_only_not_triangle_intersection':True})
    # Crate every undeclared pair has no positive volumetric AABB intersection; declared face seats also no penetration.
    cr=groups[3]
    for i,a in enumerate(cr):
        for b in cr[i+1:]:assert not all(t>1e-10 for t in overlap(bounds(a.vertices),bounds(b.vertices))),(a.name,b.name)
    extent=bounds([v for m in meshes for v in m.vertices])
    assert extent[1][1]<=.445 and 1.26-extent[1][1]>=.78 and extent[1][0]-extent[0][0]<2.4
    receipt={'state':'ORIGINAL_PURE_SOURCE_CURB_REFUSE_NOT_NATIVE_NOT_ART','source_units':'meters; 1 unit=1m source, origin at wall-side curb strip','clear_walkway_m':1.26-extent[1][1],'reserved_walkway_y_m':[.445,1.26],'local_extent_m':extent,'assemblies':gb,'mesh_count':len(meshes),'total_triangles':sum(q['triangles']for q in checks.values()),'max_triangles_per_chunk':max(q['triangles']for q in checks.values()),'geometry':checks,'support_observations':seat,'all_root_assemblies_actual_positive_ground_area':True,'assembled_distinct_props_no_positive_x_AABB_overlap':True,'no_native_Blend_or_render':True,'material_source':'Original procedural role design only; no downloaded maps. Future texture bake+native check required.'}
    return meshes,receipt
if __name__=='__main__':
    meshes,receipt=build();p=P/'PURE_SOURCE_RECEIPT.json';assert not p.exists();p.write_text(json.dumps(receipt,indent=2))
    print(json.dumps({'meshes':receipt['mesh_count'],'triangles':receipt['total_triangles'],'clear':receipt['clear_walkway_m'],'extent':receipt['local_extent_m']}))
