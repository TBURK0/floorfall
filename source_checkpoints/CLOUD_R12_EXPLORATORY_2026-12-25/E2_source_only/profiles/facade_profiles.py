"""Source-only metric window profiles. No bpy/import side effects. Preserve host shell and route.
Axes: x along facade, d >=0 inward, z up. Base geometry is bounded by the existing aperture;
optional cast spine is separate, needs measured host/no obstacle admission. Closed box specs.
"""
from dataclasses import dataclass, asdict
import math, hashlib

@dataclass(frozen=True)
class Profile:
    bank:str; li:int; bi:int; a:float; b:float; lo:float; hi:float; mode:str
    variant:str; divisions:tuple; transom:bool; depth:float; thickness:float

@dataclass(frozen=True)
class Part:
    name:str; center:tuple; dimensions:tuple; role:str; bevel:float; parent:str
    @property
    def bounds(self):
        return (tuple(x-d/2 for x,d in zip(self.center,self.dimensions)),tuple(x+d/2 for x,d in zip(self.center,self.dimensions)))

def old_cuts(x0,x1):
    w=x1-x0
    cuts=(x0+.35,x0+w*.34,x0+w*.39,x0+w*.66,x0+w*.72,x1-.35) if w>5.4 else (x0+.32,x0+w*.44,x0+w*.52,x1-.30)
    return tuple(zip(cuts[::2],cuts[1::2]))

def cuts_for(bank,li,x0,x1):
    """Conservative source only: only named, non-gallery upper floors narrow existing bays; L2 bridge hosts unchanged.
    No pier is removed, old anchors remain solid; first bay always intact. Other levels exact.
    Widening must be separately measured and approved, never silently enabled here.
    """
    old=old_cuts(x0,x1); new=list(old)
    edits={('Depth1North',3):{1:(.08,.02)},('Depth1South',4):{1:(.12,.08)},('Depth2North',2):{1:(.09,.04),2:(.04,.12)},('Depth2North',4):{1:(.00,.10)}}
    for i,(left,right) in edits.get((bank,li),{}).items():
        a,b=old[i]
        if b-a-left-right>=.65:new[i]=(a+left,b-right)
    assert new[0]==old[0] and all(a>=c and b<=d and b>a for (a,b),(c,d)in zip(new,old))
    return tuple(new)

def profile_for(bank,li,bi,a,b,vlo,vhi,mode):
    """No new door or ground route; known lower shutter, door/open return unchanged.
    Returns None for host-preserved modes or small/unknown bays.
    """
    assert isinstance(li,int) and isinstance(bi,int) and all(math.isfinite(x)for x in (a,b,vlo,vhi)) and b>a and vhi>vlo
    w,h=b-a,vhi-vlo
    if li==0 or mode in ('open','door','shutter') or w<.58 or h<.72:return None
    if mode not in ('pane','mixed','repair','board'):return None
    # Stable bank-wide choice, never Python's salted hash. Broad window band is architecture,
    # not random scatter, and leaf count follows physical clear width.
    key=int.from_bytes(hashlib.sha256(bank.encode()).digest()[:2],'big')
    if bank=='L1_mixed' and li==1 and bi==1 and mode=='mixed': variant='gallery_sliding_door';divisions=(.60,);trans=False;depth=.23
    elif mode=='board': variant='folded_cassette'; divisions=(.5,); trans=False; depth=.20
    elif w>=1.90: variant='broad_three_leaf_band';divisions=(.31,.68);trans=h>=1.25;depth=.24
    elif mode in ('mixed','repair'):variant='asymmetric_covered_pair';divisions=(.58,);trans=False;depth=.22
    elif w<.95:variant='narrow_single_sash';divisions=();trans=h>=1.35;depth=.18
    elif (key+bi)%3==0:variant='offset_transom_pair';divisions=(.42,);trans=h>=1.2;depth=.21
    else:variant='deep_pair';divisions=(.5,);trans=False;depth=.25
    return Profile(bank,li,bi,a,b,vlo,vhi,mode,variant,divisions,trans,depth,.026)

def assemble(p):
    """Box assemblies with exact partition of receiver rectangle and physical positive seats.
    Existing host wall depth must >= .30. No part extends outward (d<0), no new opening.
    Outer jamb/rail inset spans 8mm into adjacent actual host solid. Existing overlapping
    casing/pane/sill must be replaced, not retained. Existing drainage sill can be retained
    only if it does not share positive interior with new assembly; no replacement sill here.
    """
    if p is None:return ()
    a,b,lo,hi=p.a,p.b,p.lo,p.hi;w=b-a;h=hi-lo
    fw=min(.058,w*.096,h*.080); mw=min(.045,fw*.78); d=p.depth; t=p.thickness
    items=[]
    def B(n,x0,x1,y0,y1,z0,z1,r,parent,bev=.003):
        assert min(x1-x0,y1-y0,z1-z0)>1e-5,(n,x0,x1,y0,y1,z0,z1)
        ds=(x1-x0,y1-y0,z1-z0);items.append(Part(n,((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),ds,r,min(bev,min(ds)*.12),parent))
    # Hard-stopped metal frame directly seated into real host returns; no floating cage.
    # Jambs end exactly at header/sill; rails overlap 6mm into jambs for assembly contacts.
    B('jamb_L',a-.008,a+fw,.035,d+.035,lo,hi,'SS','HOST_LEFT')
    B('jamb_R',b-fw,b+.008,.035,d+.035,lo,hi,'SS','HOST_RIGHT')
    B('head_frame',a+fw-.006,b-fw+.006,.035,d+.035,hi-fw,hi+.008,'SS','HOST_TOP')
    B('foot_frame',a+fw-.006,b-fw+.006,.035,d+.035,lo-.008,lo+fw,'SS','HOST_BOTTOM')
    x0,x1=a+fw,b-fw; z0,z1=lo+fw,hi-fw; xcuts=[x0]+[x0+(x1-x0)*f for f in p.divisions]+[x1]
    splitz=z1-(z1-z0)*.23 if p.transom else None
    zmain=splitz-mw/2 if p.transom else z1
    for i,x in enumerate(xcuts[1:-1]):
        B(f'mullion_{i}',x-mw/2,x+mw/2,.065,d+.02,z0-.006,(splitz+mw/2 if p.transom else z1)+.006,'SS','foot_frame')
    if p.transom:
        B('transom',x0-.006,x1+.006,.065,d+.02,splitz-mw/2,splitz+mw/2,'SS','jamb_L')
    # Receiver leaves are physically behind opening/frame; 5mm captured edge all around.
    # Compartment boundaries are structural; cover uses solid sheet, not curtain behind opaque GL.
    for i,(l,r) in enumerate(zip(xcuts,xcuts[1:])):
        l+=mw/2 if i else 0;r-=mw/2 if i<len(xcuts)-2 else 0
        cover=(p.variant=='folded_cassette' or(p.variant=='asymmetric_covered_pair'and i==len(xcuts)-2))
        role=('P' if p.variant=='folded_cassette' and i==0 else 'RUST')if cover else 'GL'
        recv=f'leaf_{i}_'+('opaque' if cover else 'sealed_glazing')
        B(recv,l-.005,r+.005,d,d+t,z0-.005,zmain+.005,role,'foot_frame',.0015)
        if cover:
            # Same sheet secured by small upturned formed edge over receiver (not loose bars).
            cx=l+.020; edge=min(.020,(r-l)*.15)
            B(f'cassette_fold_{i}',cx,cx+edge,d-.012,d+.004,z0+.035,zmain-.035,'S',recv,.001)
            if p.variant=='folded_cassette':
                B(f'cassette_lock_{i}',r-.047,r-.020,d-.019,d+.004,(z0+zmain)/2-.030,(z0+zmain)/2+.030,'SS',recv,.001)
    if p.variant=='gallery_sliding_door':
        # Actual tall existing balcony opening, sealed sliding leaf with tangible pull handle.
        # No new navigable doorway claim; maintain existing cast sill/floor and gallery slab.
        xx=xcuts[1]+mw/2+.060;zz=z0+(z1-z0)*.44
        B('gallery_pull_handle',xx,xx+.026,d-.034,d+.004,zz-.115,zz+.115,'SS','leaf_1_sealed_glazing',.003)
    if p.transom:
        # Entire band is a separate upper leaf spanning continuous welded frame.
        B('transom_receiver',x0-.005,x1+.005,d,d+t,splitz+mw/2-.005,z1+.005,'GL','head_frame',.0015)
    return tuple(items)

def spine_for(bank,li,x0,x1,lo,hi,host_interval, clearance_checked=False):
    """Optional coherent cast spine at existing continuous SOLID interval; default HOLD.
    Actual object/route/vertical cable obstacle scan is external; no blanket façade projection.
    """
    if not clearance_checked:return None
    if bank not in ('Depth1North','Depth1South','Depth2North') or li<1 or lo<3.40:return None
    a,b=host_interval
    if a<x0 or b>x1 or b-a<.20 or hi-lo<.7:return None
    x=(a+b)/2; width=min(.30,b-a-.04)
    return Part('coherent_measured_cast_spine', (x,-.045,(lo+hi)/2),(width,.17,hi-lo),'C2',.008,'MEASURED_EXISTING_SOLID_PIER')

def overlap(a,b):
    c,d=a.bounds;e,f=b.bounds
    return tuple(min(y,z)-max(x,w)for x,y,w,z in zip(c,d,e,f))

def pure_check(p, parts):
    """No manifold claim beyond closed positive boxes; source exact geometry/AABB seat proof.
    Each receiver blocks line through opening except intentionally occupied framing. This is
    closed installed aperture (not a new playable balcony or transparent physical interior).
    """
    if p is None:assert not parts;return {'host_preserved':True}
    by={q.name:q for q in parts};assert len(by)==len(parts)
    host_seats=[];internal=[]
    for q in parts:
        l,h=q.bounds;assert all(math.isfinite(x)for x in (*l,*h));assert all(x>1e-5 for x in q.dimensions)
        assert l[1]>=.03499 and h[1]<=.285001 and l[0]>=p.a-.008001 and h[0]<=p.b+.008001 and l[2]>=p.lo-.008001 and h[2]<=p.hi+.008001
        if q.parent.startswith('HOST_'):
            # Face contact against exact adjacent cast shell, positive depth, never projecting route.
            pen={'HOST_LEFT':p.a-l[0],'HOST_RIGHT':h[0]-p.b,'HOST_TOP':h[2]-p.hi,'HOST_BOTTOM':p.lo-l[2]}[q.parent]
            assert pen>.00799;host_seats.append(pen)
        else:
            ov=overlap(q,by[q.parent]);assert min(ov)>.0001,(q.name,q.parent,ov);internal.append(min(ov))
    # Exact rectangle-union coverage sampled on every arrangement cell using projected face edges.
    # No rear-looking aperture gap; occupied frame/receiver proof independent of host lighting.
    xs=sorted({p.a,p.b}|{x for q in parts for x in (max(p.a,q.bounds[0][0]),min(p.b,q.bounds[1][0])) if p.a<=x<=p.b})
    zs=sorted({p.lo,p.hi}|{x for q in parts for x in (max(p.lo,q.bounds[0][2]),min(p.hi,q.bounds[1][2])) if p.lo<=x<=p.hi})
    cells=0
    for a,b in zip(xs,xs[1:]):
        for c,d in zip(zs,zs[1:]):
            if b-a<1e-10 or d-c<1e-10:continue
            x=(a+b)/2;z=(c+d)/2
            assert any(q.bounds[0][0]<=x<=q.bounds[1][0] and q.bounds[0][2]<=z<=q.bounds[1][2] for q in parts),(p.variant,x,z)
            cells+=1
    return {'variant':p.variant,'parts':len(parts),'base_triangles':len(parts)*12,'host_face_seats':len(host_seats),'min_host_penetration_m':min(host_seats),'internal_seats':len(internal),'min_internal_overlap_m':min(internal)if internal else None,'projected_no_hole_arrangement_cells':cells,'outward_projection_m':0.0,'lit_parts':0}
