"""R7 L-shaped sheltered market shell from exact R6 with grounded authenticated bag.
Architecture from A R7 measured socket plan, no Studio or unvalidated external donor.
"""
import bpy,math,hashlib,json,struct,os
from pathlib import Path
from mathutils import Vector
H=Path(__file__).resolve().parent;ROOT=H.parent.parent
SRC=ROOT/'hero_vertical_b/trashbag_r5/R6_actual/Floorfall_R6_CC0_Bags.blend';OUT=H/'Floorfall_R7_L_Market_Actual.blend'
dig=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert Path(bpy.data.filepath).resolve()==SRC and dig(SRC)=='0e54a36745510839c225ee8a608fbc3d66b76d51088af68aa08a3ed8b60f355a'
assert not OUT.exists()
S=bpy.context.scene;bpy.context.view_layer.update()
A=bpy.data.collections['A01 | RECLAIMED SERVICE TENEMENT'];B=bpy.data.collections['HERO | Kestrel service tenement']
R5=bpy.data.collections['R5 | lateral market route, repaired context & roof hierarchy'];R6=bpy.data.collections['R6 | widened corner market, purposeful service architecture'];V=bpy.data.collections['REVIEW | sky & cameras']
C=bpy.data.collections.new('R7 | actual deeper L-shaped service market shell');S.collection.children.link(C)
def mat(n):return bpy.data.materials[n]
cast=mat('R6 close ash cast CC0 wall');steel=mat('Weathered folded galvanized gray');rust=mat('Aged rusty hardware');teal=mat('R6 salvaged faded petrol enamel');brown=mat('R6 aged brown oxide-coated flashing');paper=mat('R6 damp paper ochre and gray');floor=mat('R6 worn ash cement threshold');dark=mat('Recesses');glow=mat('R4 glow_a warm practical');glass=mat('Context aged glazing')
fog=mat('R5 dirty blue-gray replacement glass');mineral=mat('R5 broad pale troweled cement repair');rubber=mat('Alley cable jacket');void=mat('Recesses')
def bounds(o):
    v=[o.matrix_world@p.co for p in o.data.vertices]
    return [min(p[k] for p in v) for k in range(3)],[max(p[k] for p in v) for k in range(3)]
def wb(o):
    D=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(D);v=[e.matrix_world@Vector(p) for p in e.bound_box]
    return [min(p[k] for p in v) for k in range(3)],[max(p[k] for p in v) for k in range(3)]
def mid(b,k):return (b[0][k]+b[1][k])/2
def mesh(n,v,f,m):
    me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new(n,me);C.objects.link(o);me.materials.append(m)
    uv=me.uv_layers.new(name='R5 CC0 metric wall 1.2m' if m==cast else 'R7 metric UV')
    for p in me.polygons:
        axis=max(range(3),key=lambda k:abs(p.normal[k]));sgn=1 if p.normal[axis]>=0 else -1
        for li in p.loop_indices:
            q=me.vertices[me.loops[li].vertex_index].co
            if axis==0:u,v=q.y*sgn,q.z
            elif axis==1:u,v=-q.x*sgn,q.z
            else:u,v=q.x*sgn,q.y
            uv.data[li].uv=(u/1.2,v/1.2)
    return o
def box(n,loc,dim,m,b=.018):
    x,y,z=loc;dx,dy,dz=(q*.5 for q in dim);assert min(dim)>0
    v=[(x+i*dx,y+j*dy,z+k*dz) for i,j,k in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
    o=mesh(n,v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    if b:
        q=o.modifiers.new('Small light-catching formed edges','BEVEL');q.width=min(b,min(dim)*.22);q.segments=1
    return o
def rod(n,a,b,r,m,ns=8):
    a,b=Vector(a),Vector(b);e=(b-a).normalized();u=e.cross(Vector((0,0,1)))
    if u.length<.01:u=e.cross(Vector((0,1,0)))
    u.normalize();w=e.cross(u);v=[p+r*(u*math.cos(j*math.tau/ns)+w*math.sin(j*math.tau/ns)) for p in [a,b] for j in range(ns)]
    return mesh(n,[tuple(p) for p in v],[tuple(reversed(range(ns))),tuple(range(ns,2*ns))]+[(j,(j+1)%ns,(j+1)%ns+ns,j+ns) for j in range(ns)],m)
def area(n,loc,target,energy,size,color):
    d=bpy.data.lights.new(n,'AREA');d.energy=energy;d.color=color;d.shape='RECTANGLE';d.size=size;d.size_y=.12;o=bpy.data.objects.new(n,d);C.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    return o
def fphero():
    q=hashlib.sha256()
    for c in (A,B):
        for o in sorted(c.all_objects,key=lambda v:v.name):
            q.update(o.name.encode());q.update(struct.pack('<16d',*[v for row in o.matrix_world for v in row]))
            if o.type=='MESH':
                for v in o.data.vertices:q.update(struct.pack('<3f',*v.co))
                for p in o.data.polygons:q.update(struct.pack('<'+'I'*len(p.vertices),*p.vertices))
    return q.hexdigest()
hero_before=fphero()
# Actual existing authored receiver envelope.
oldfloor=bpy.data.objects['R6 worn continuous shop floor'];fb=bounds(oldfloor)
oldback=bpy.data.objects['R6 sheltered shop rear shell'];backb=bounds(oldback)
returns=[o for o in R6.objects if o.name.startswith('R6 tied return masonry wall')];assert len(returns)==2
fr=min(returns,key=lambda o:mid(bounds(o),1));rr=max(returns,key=lambda o:mid(bounds(o),1));rrb=bounds(rr)
assert abs(fb[1][0]-14.57083)<.003 and abs(fb[1][2]-.188)<.002
assert abs(mid(bounds(fr),1)+2.855)<.003 and abs(mid(rrb,1)-.621667)<.003
assert abs(backb[0][0]-14.59333)<.003
# Preserve authenticated bag and its exact support pocket.
bag=bpy.data.objects['CC0 R2 trashbag placement 1'];b0=wb(bag);bagmat=bag.matrix_world.copy()
assert abs(b0[0][2]-.189)<.002 and abs(b0[0][0]-13.14379)<.002
# Actual front receiver from source shutter slats; preserve cast piers/main street header.
shutters=[o for o in R5.objects if o.name.startswith('Far branch retained bay street reclaimed shutter')]
assert len(shutters)==15,len(shutters)
shb=[bounds(o) for o in shutters];xlo=min(b[0][0] for b in shb);xhi=max(b[1][0] for b in shb);front=-3.16
assert abs(xlo-13.4828)<.025 and abs(xhi-15.5006)<.025,(xlo,xhi)
lowfields=[o for o in R5.objects if o.name.startswith('Far branch retained bay street aperture cement field') and bounds(o)[1][2]<.7]
assert len(lowfields)==1;oldlow=lowfields[0];lb=bounds(oldlow)
darkbacks=[o for o in R5.objects if o.name.startswith('Far branch retained bay street service door dark recessed')];assert len(darkbacks)==1;oldDark=darkbacks[0];db=bounds(oldDark)
oldpanel=bpy.data.objects['R6 reclaimed teal lower wall panel'];seams=[o for o in R6.objects if o.name.startswith('R6 vertical panel seam rebate')];assert len(seams)==4
removed=[]
def remove(o):
    removed.append({'name':o.name,'bbox':bounds(o)});bpy.data.objects.remove(o,do_unlink=True)
for o in [oldback,fr,oldpanel,*seams,oldlow,oldDark]:remove(o)
kept=[]
for o in shutters:
    # fully raise remaining shutter high enough that front opening has clear art-scale headroom
    if bounds(o)[0][2]<2.30:remove(o)
    else:kept.append(o.name)
assert len(kept)>=2,kept
# Open actual first upper front pane, retain all existing frame members. Split into differently aged panes.
upper=[o for o in R5.objects if o.name.startswith('Far branch retained bay upper inset glazing') and abs(mid(bounds(o),2)-5.22)<.02];assert len(upper)==1;up=upper[0];ub=bounds(up);remove(up)
# Deep room envelope: original bag floor untouched. New ground floor topping starts exactly at original floor edge.
edge=fb[1][0];back=16.91;floorz=fb[1][2];zmin=fb[0][2];ylo=fb[0][1];yhi=fb[1][1]
box('R7 continuous deeper worn shop floor',((edge+back)/2,(ylo+yhi)/2,(floorz+zmin)/2),(back-edge,yhi-ylo,floorz-zmin),floor,.013)
box('R7 continuous street threshold approach',((xlo+xhi)/2,(front+ylo)/2,(floorz+zmin)/2),(xhi-xlo,ylo-front,floorz-zmin),floor,.013)
# Existing far structural side wall supports new rear shell; new terminal return tied to retained R6 rear.
room_lo=-2.76;room_hi=.526667;my=(room_lo+room_hi)/2;depth=room_hi-room_lo
box('R7 deeper rear cement shell', (back,my,1.55),(.18,depth,2.82),cast,.018)
return_edge=rrb[1][0]
box('R7 continuous rear-bound return linked to R6',( (return_edge+back)/2,mid(rrb,1),1.56),(back-return_edge,.19,2.84),cast,.018)
# Existing right independent boarded utility leaf remains; rebuild only right closed backing and lower cast field.
right_start=xhi+.015;right_end=lb[1][0]
box('R7 retained right boarded leaf lower cast field',((right_start+right_end)/2,mid(lb,1),mid(lb,2)),(right_end-right_start,lb[1][1]-lb[0][1],lb[1][2]-lb[0][2]),cast,.014)
box('R7 retained right utility backing',((right_start+db[1][0])/2,mid(db,1),mid(db,2)),(db[1][0]-right_start,db[1][1]-db[0][1],db[1][2]-db[0][2]),dark,.012)
# Real functional new empty shell backing and shallow mounted lower reclaimed liner, not disembodied boxes.
box('R7 deeper shell faded petrol lower liner',(back-.115,my,.70),(.045,depth-.20,1.00),teal,.012)
for y in [room_lo+.40,room_lo+1.25,room_lo+2.15,room_hi-.22]:
    box('R7 liner folded vertical edge',(back-.149,y,.70),(.04,.045,1.01),steel,.006)
# Actual main street portal anchored to retained concrete; clear path on left.
for x in [xlo+.055,xhi-.055]:
    box('R7 main portal formed galvanized jamb',(x,front+.065,(floorz+2.64)/2),(.08,.15,2.64-floorz),steel,.012)
box('R7 rolled shutter housing seated under old lintel',((xlo+xhi)/2,front-.08,2.63),(xhi-xlo+.06,.26,.18),brown,.024)
box('R7 street opening continuous drainage threshold',((xlo+xhi)/2,front+.06,floorz+.009),(xhi-xlo-.12,.16,.018),steel,.004)
# Real service counter occupies only right half of opening; left walking line remains >=.80m-equivalent.
cl=14.48;cr=15.43;cy=-2.43;cd=.56;ch=.98
assert cl-(xlo+.10)>.80
box('R7 integrated service counter cabinet',((cl+cr)/2,cy,(floorz+ch-.09)/2),(cr-cl,cd,ch-.09-floorz),teal,.025)
box('R7 recessed toe kick foot support',((cl+cr)/2,cy+.06,floorz+.08),(cr-cl-.10,cd-.12,.16),dark,.012)
box('R7 service counter rolled metal top',((cl+cr)/2,cy,ch-.045),(cr-cl+.10,cd+.10,.09),steel,.018)
box('R7 counter faded front panel',((cl+cr)/2,cy-cd/2-.024,.63),(cr-cl-.08,.045,.40),brown,.010)
for x in [cl+.10,cr-.10]:rod('R7 counter embedded handle',(x,cy-cd/2-.035,.73),(x+.08,cy-cd/2-.04,.73),.015,steel)
# Expose a plausible lintel above counter, physically tied to rear shell and existing side beam.
box('R7 interior ceiling service beam',((edge+back)/2,room_hi-.09,2.96),(back-edge,.20,.22),mineral,.016)
# One real visible inside work light, no neon. Housing and diffuser meet existing upper underside/beam.
box('R7 interior practical fixture steel housing',(14.72,-2.26,2.72),(.65,.20,.12),steel,.016)
box('R7 interior glow_a frosted diffuser',(14.72,-2.26,2.646),(.54,.145,.028),glow,.006)
for x in [14.51,14.93]:rod('R7 fixture mounting suspension',(x,-2.26,2.78),(x,-2.26,3.16),.025,steel)
area('R7 physically grounded warm task emitter',(14.72,-2.26,2.62),(14.74,-2.48,.75),35,.54,(1,.82,.52))
# Unequal real folded canopy wraps main-street corner toward existing side canopy. Continuous anchored profile with ribs.
ax0=xlo-.06;ax1=xhi+.06;near=front+.035;far=front-.94
for j in range(10):
    xx=ax0+(j+.5)*(ax1-ax0)/10;w=(ax1-ax0)/10-.016
    v=[(xx-w/2,near,3.06),(xx+w/2,near,3.06),(xx+w/2,far,2.88),(xx-w/2,far,2.88),
       (xx-w/2,near,3.105),(xx+w/2,near,3.105),(xx+w/2,far,2.925),(xx-w/2,far,2.925)]
    mesh('R7 folded street canopy panel',v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],rust if j in (2,8) else teal)
    rod('R7 canopy folded seam rib',(xx+w/2,near,3.115),(xx+w/2,far,2.935),.019,steel)
box('R7 canopy front drained rolled lip',((ax0+ax1)/2,far,2.87),(ax1-ax0,.13,.15),steel,.018)
for x in [ax0+.18,ax1-.17]:
    box('R7 canopy cast-header attachment plate',(x,front+.01,3.19),(.20,.12,.33),steel,.016)
    rod('R7 canopy tension support',(x,front-.02,3.31),(x,far+.06,2.92),.040,rust)
# Dead handpainted shop identity, limited material palette. Housing is non-emissive.
fx=(ax0+ax1)/2;fy=far-.065
box('R7 salvaged horizontal dead sign fascia',(fx,fy,2.96),(ax1-ax0-.17,.075,.24),brown,.014)
for k in range(5):
    x=ax0+.32+k*(ax1-ax0-.64)/4
    for p,q in [((x-.058,fy-.045,3.02),(x+.062,fy-.045,3.02)),((x-.018,fy-.045,3.02),(x-.018,fy-.045,2.89)),((x-.018,fy-.045,2.89),(x+.064,fy-.045,2.93))]:
        rod('R7 faded invented glyph relief',p,q,.011,paper)
# Selected first upper window replaced within exact old bounds, retained mullions/sill, no pasted wall overlay.
ux=(ub[0][0]+ub[1][0])/2
for i,(a,b,m) in enumerate([(ub[0][0],ux-.018,fog),(ux+.018,ub[1][0],glass)]):
    box('R7 selected upper glazing aged pane '+str(i),((a+b)/2,mid(ub,1),mid(ub,2)),(b-a,ub[1][1]-ub[0][1],ub[1][2]-ub[0][2]),m,.005)
# One partial opaque repair insert at lower quarter of one pane would create overlap; instead true two panes remain distinct.
# Bag glare correction: object-specific material clone, original diffuse/normal/UV/neutral face preserved.
def fix_bag():
    assert len(bag.data.polygons)==4482 and bag.data.polygons[3147].material_index==1
    old=bag.material_slots[0].material;neutral=bag.material_slots[1].material
    assert old.name.startswith('Exact Benny Weimer trashbag atlas') and neutral.name.startswith('Exact sole face3147 neutral plastic NO_SCAN')
    m=old.copy();m.name='CC0 R2 trashbag atlas | bounded glare correction';n=m.node_tree.nodes;l=m.node_tree.links;bs=next(q for q in n if q.type=='BSDF_PRINCIPLED')
    raw=bs.inputs['Roughness'].links[0].from_socket;im=raw.node.image
    assert raw.node.type=='TEX_IMAGE' and im.packed_file and im.packed_file.size==2391380 and im.colorspace_settings.name=='Non-Color'
    assert hashlib.sha256(bytes(im.packed_file.data)).hexdigest()=='2276ed89b19ce61da62041f4c3ad386ee672b529c906c569d74a20d1759dbad4'
    assert not bs.inputs['Metallic'].is_linked and abs(bs.inputs['Metallic'].default_value)<1e-6
    def mn(op,x,y=None,z=None):
        q=n.new('ShaderNodeMath');q.operation=op
        for i,v in enumerate([x,y,z]):
            if v is None:continue
            if isinstance(v,bpy.types.NodeSocket):l.new(v,q.inputs[i])
            else:q.inputs[i].default_value=v
        return q.outputs[0]
    rv=mn('MINIMUM',mn('MAXIMUM',raw,0),1);body=mn('MULTIPLY_ADD',rv,.44,.36);damp=mn('MULTIPLY_ADD',rv,.43,.33);base=mn('MULTIPLY_ADD',rv,.31,.48)
    co=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');l.new(co.outputs['Generated'],sep.inputs['Vector']);z=sep.outputs['Z']
    def smooth(a,b):
        q=n.new('ShaderNodeMapRange');q.clamp=True;q.interpolation_type='SMOOTHERSTEP';l.new(z,q.inputs['Value']);q.inputs['From Min'].default_value=a;q.inputs['From Max'].default_value=b;return q.outputs[0]
    def mix(a,b,t):return mn('ADD',a,mn('MULTIPLY',mn('SUBTRACT',b,a),t))
    l.new(mix(mix(base,damp,smooth(.035,.115)),body,smooth(.14,.34)),bs.inputs['Roughness'])
    bag.material_slots[0].link='OBJECT';bag.material_slots[0].material=m;assert bag.material_slots[1].material==neutral
    return {'source_EXR_SHA256':'2276ed89b19ce61da62041f4c3ad386ee672b529c906c569d74a20d1759dbad4','range':[.33,.80],'metallic':0,'object_slot_only':True,'neutral_face_3147_unchanged':True}
bagfix=fix_bag()
# Improve legibility of real overcast plus pale physical interior source. No independent ambient glow emitters.
S.world.node_tree.nodes.get('Background').inputs[1].default_value=1.04
bpy.data.objects['Overcast visible sky aperture'].data.energy=7350;S.view_settings.exposure=.90
def cam(n,loc,target,lens):
    d=bpy.data.cameras.new(n);d.lens=lens;d.clip_end=200;o=bpy.data.objects.new(n,d);V.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
S.camera=cam('R7 true corner L market eye',(10.9,-6.8,1.72),(14.55,-2.27,2.22),26)
bpy.context.view_layer.update();D=bpy.context.evaluated_depsgraph_get()
# Protected bag exact pose/bounds and no new mesh envelope intrusion. Original floor unchanged.
b1=wb(bag);assert max(abs(b0[i][k]-b1[i][k]) for i in range(2) for k in range(3))<1e-6 and bagmat==bag.matrix_world
def positive(a,b,eps=.0001):return all(min(a[1][k],b[1][k])-max(a[0][k],b[0][k])>eps for k in range(3))
for o in C.objects:
    if o.type=='MESH':assert not positive(wb(o),b1),('new mesh intrudes grounded bag',o.name,wb(o),b1)
# Native downward support samples in front threshold, coherent room and new extension, avoid functional counter.
supports=[]
for x,y in [(13.75,-3.02),(14.15,-2.92),(13.88,-2.50),(13.92,-1.55),(14.33,-.75),(14.55,-.61),(14.59,-.61),(15.40,-.66),(16.30,-.62)]:
    hit,loc,n,idx,obj,matrix=S.ray_cast(D,Vector((x,y,.32)),Vector((0,0,-1)),distance=.34)
    assert hit and .135<loc.z<.225 and n.z>.85,(x,y,obj.name if obj else None,list(loc) if hit else None)
    supports.append({'x':x,'y':y,'z':loc.z,'surface':obj.name})
# Floor contact re-check below bag; sample established pocket center within source silhouette.
hit,loc,n,idx,obj,matrix=S.ray_cast(D,Vector((mid(b1,0),mid(b1,1),b1[0][2]-.0005)),Vector((0,0,-1)),distance=.03)
assert hit and obj.name=='R6 worn continuous shop floor' and abs(loc.z-.188)<.002
# New front access conservative top headroom from selected path points; no nav certification.
headroom=[]
for x,y in [(13.75,-3.02),(14.05,-2.93),(13.90,-2.50)]:
    hit,loc,n,idx,obj,matrix=S.ray_cast(D,Vector((x,y,.25)),Vector((0,0,1)),distance=3.4)
    if hit:assert loc.z>=2.20,(x,y,obj.name,loc.z)
    headroom.append({'x':x,'y':y,'first_overhead':loc.z if hit else None,'object':obj.name if hit else None})
assert fphero()==hero_before
stats=[]
for o in C.objects:
    if o.type!='MESH':continue
    e=o.evaluated_get(D);m=e.to_mesh();m.calc_loop_triangles();nt=len(m.loop_triangles);assert nt<17000;stats.append((o.name,nt));e.to_mesh_clear()
report={'status':'ACTUAL R7 DEEPER L MARKET / ART ONLY, NOT AAA','source_sha256':dig(SRC),'hero_geometry_pose_same_fingerprint':hero_before,'old_receiver_front_bounds':[xlo,xhi,front],'actual_old_floor_bounds':fb,'new_room_clear_x':[13.04333,back],'front_opening_width':xhi-xlo,'remaining_left_operator_walk_width':cl-(xlo+.10),'removed_only_named':removed,'kept_upper_shutter_slats':kept,'floor_supports':supports,'headroom':headroom,'bag_bbox_unchanged':b1,'bag_original_support_floor_rechecked':obj.name if False else 'R6 worn continuous shop floor .188','no_new_mesh_AABB_overlaps_bag':True,'bag_glare':bagfix,'new_chunks':len(stats),'new_triangles':sum(v for _,v in stats),'maximum_chunk_triangles':max(v for _,v in stats),'cameras_preserved_and_new_eye':'R7 true corner L market eye','note':'Actual source R7 measured architecture, not provider donor. No engine nav/collision or AAA claim.'}
json.dump(report,open(H/'R7_market_receipt.json','w'),indent=2)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True);print('R7_MARKET_SAVED',len(stats),report['new_triangles'],flush=True)
