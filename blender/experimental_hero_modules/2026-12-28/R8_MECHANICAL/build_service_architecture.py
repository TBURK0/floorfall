"""R8 industrial service layer, exact merged R7 input. Experimental art only.
True upper opening and load-bearing landing, supported horizontal duct with functional mechanical path.
"""
import bpy,sys,math,random,json,hashlib
from pathlib import Path
from mathutils import Vector,Matrix
H=Path(__file__).resolve().parent
PRE=H.parent/'R7_DONOR/Floorfall_R7_Authentic_Facade_Experimental.blend'
assert hashlib.sha256(PRE.read_bytes()).hexdigest()=='dd70689eb218e0a703bc28f39fa154ead6ac2fc0d53341216e9c6dc3e59770c8'
sys.path.insert(0,str(H.parent/'R7_SOURCE'))
from receiver_fit_helper import select_receiver,structural_clip,worldbox,closebox,aabb_overlap
bpy.ops.wm.open_mainfile(filepath=str(PRE));S=bpy.context.scene
C=bpy.data.collections.new('R8 | supported mechanical bay, upper landing & HVAC distribution');S.collection.children.link(C)
V=bpy.data.collections['REVIEW | sky & cameras']
R=random.Random(2876)
def mat(n):return bpy.data.materials[n]
steel=mat('Weathered folded galvanized gray');rust=mat('Aged rusty hardware');cast=mat('Alley patched cement');mineral=mat('R5 broad pale troweled cement repair');rough=mat('R6 close ash cast CC0 wall');teal=mat('R6 salvaged faded petrol enamel');brown=mat('R6 aged brown oxide-coated flashing');rubber=mat('Alley cable jacket');void=mat('Recesses');glow=mat('R4 glow_a warm practical')
def material(n,c0,c1,roughness=.72,metal=0,scale=2.8,grain=.01):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c0,1);m.use_nodes=True;nn=m.node_tree.nodes;l=m.node_tree.links;p=nn.get('Principled BSDF');p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=roughness
 geo=nn.new('ShaderNodeNewGeometry');q=nn.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=scale;q.inputs['Detail'].default_value=3;l.new(geo.outputs['Position'],q.inputs['Vector']);r=nn.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.2;r.color_ramp.elements[0].color=(*c0,1);r.color_ramp.elements[1].position=.78;r.color_ramp.elements[1].color=(*c1,1);l.new(q.outputs['Fac'],r.inputs[0]);l.new(r.outputs[0],p.inputs['Base Color'])
 fi=nn.new('ShaderNodeTexNoise');fi.inputs['Scale'].default_value=24;fi.inputs['Detail'].default_value=2;l.new(geo.outputs['Position'],fi.inputs['Vector']);b=nn.new('ShaderNodeBump');b.inputs['Strength'].default_value=.28;b.inputs['Distance'].default_value=grain;l.new(fi.outputs['Fac'],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal']);return m
galv=material('R8 salvaged zinc duct and perforated plate',(.105,.135,.139),(.31,.33,.30),.48,.68,3.2,.006)
primer=material('R8 brown rust/red oxide seam',(.068,.029,.017),(.24,.105,.047),.68,.42,4,.008)
grating=material('R8 weathered raised traction deck',(.084,.101,.098),(.23,.25,.22),.62,.62,3,.014)
soot=material('R8 localized damp soot under actual attachment',(.028,.035,.025),(.11,.14,.10),.85,0,4.5,.005)
def mesh_obj(n,v,f,m,c=C):
 me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new(n,me);c.objects.link(o);me.materials.append(m)
 if m==rough:
  # Existing R6 CC0 maps packed, preserve explicit material metric UV role on new real structure.
  uv=me.uv_layers.new(name='R5 CC0 metric wall 1.2m')
  for face in me.polygons:
   no=face.normal;a=max(range(3),key=lambda k:abs(no[k]));sg=1 if no[a]>=0 else -1
   for li in face.loop_indices:
    p=me.vertices[me.loops[li].vertex_index].co
    if a==0:u=p.y*sg;v=p.z
    elif a==1:u=-p.x*sg;v=p.z
    else:u=p.x*sg;v=p.y
    uv.data[li].uv=(u/1.2,v/1.2)
 return o
def box(n,loc,dim,m,c=C,b=.022):
 x,y,z=loc;dx,dy,dz=(q*.5 for q in dim);v=[(x+i*dx,y+j*dy,z+k*dz) for i,j,k in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
 o=mesh_obj(n,v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,c)
 if b:
  md=o.modifiers.new('Real edge breaks','BEVEL');md.width=min(b,min(dim)*.22);md.segments=2
 return o
def rod(n,a,b,r,m,c=C,ns=10):
 a,b=Vector(a),Vector(b);e=(b-a).normalized();u=e.cross(Vector((0,0,1)))
 if u.length<.01:u=e.cross(Vector((0,1,0)))
 u.normalize();w=e.cross(u);v=[p+r*(u*math.cos(j*2*math.pi/ns)+w*math.sin(j*2*math.pi/ns)) for p in [a,b] for j in range(ns)]
 return mesh_obj(n,v,[tuple(reversed(range(ns))),tuple(range(ns,2*ns))]+[(j,(j+1)%ns,(j+1)%ns+ns,j+ns) for j in range(ns)],m,c)
def cable(n,pts,r,m):
 d=bpy.data.curves.new(n,'CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=2;d.resolution_u=8;s=d.splines.new('BEZIER');s.bezier_points.add(len(pts)-1)
 for p,v in zip(s.bezier_points,pts):p.co=v;p.handle_left_type=p.handle_right_type='AUTO'
 o=bpy.data.objects.new(n,d);C.objects.link(o);d.materials.append(m);return o
def area(n,loc,target,energy,size,color):
 d=bpy.data.lights.new(n,'AREA');d.energy=energy;d.color=color;d.shape='RECTANGLE';d.size=size;d.size_y=.10;o=bpy.data.objects.new(n,d);C.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
bag=bpy.data.objects['CC0 R2 trashbag placement 1'];bagbb=worldbox(bag)
assert closebox(bagbb,[[13.143790245,.109283060,.189000085],[13.502877235,.424050301,.579999685]],.0001)
# Native measured exact first-floor first-side bay was intentionally HOLD in donor pass (existing drain crosses it).
# It can receive a genuine access opening preserving drain/anchors in solid new wall. No donor pair is destroyed.
sel,field=select_receiver(S,1,0);excluded={o.name for o in sel}
low,high,seats=structural_clip(S,field,1,0,excluded)
xface=field[1][0];xmin=field[0][0];xmid=(xmin+xface)/2;zl=field[0][2];zh=field[1][2]
assert abs(xface-8.8866667)<.003 and abs(zl-3.741)<.003 and high>.89 and -2.95<low<-2.85
# Actual retained slab and ground lintel anchors, checked before geometry edits.
def attach(y,z,xf=xface,allow_setback=.045):
 D=bpy.context.evaluated_depsgraph_get();hit,p,n,ix,o,ma=S.ray_cast(D,Vector((xf+.66,y,z)),Vector((-1,0,0)),distance=1.05)
 if not hit or abs(p.x-xf)>allow_setback or n.x<.88:
  return {'status':'HOLD','wanted_yz':[y,z],'object':o.name if hit else None,'point':list(p) if hit else None,'normal':list(n) if hit else None}
 return {'status':'REAL_SUPPORT','object':o.name,'point':list(p),'normal':list(n)}
landing_y=[-.77,.49]
anchors=[attach(y,z) for y in landing_y for z in [3.60,3.17]]
assert all(q['status']=='REAL_SUPPORT' for q in anchors),anchors
# Remove only exact selected predecessor pieces; original structural frame and old drain stay.
old=[{'name':o.name,'bounds':worldbox(o)}for o in sel]
for o in sel:bpy.data.objects.remove(o,do_unlink=True)
# Real segmented wall partitions, preserve solid seat for original drain y -2.06.
doorlo=-.87;doorhi=.39;doorbot=zl;doortop=6.04
ventlo=-1.75;venthi=-1.03;ventbottom=5.22;venttop=6.16
# Actual wall regions around the separate high vent and service door. No duplicate closed walls behind openings.
def part(n,y0,y1,z0,z1,m=rough):
 assert y1-y0>.015 and z1-z0>.015
 return box(n,(xmid,(y0+y1)/2,(z0+z1)/2),(xface-xmin,y1-y0,z1-z0),m,b=.021)
part('R8 retained drill-side solid wall',low,ventlo,zl,zh)
part('R8 industrial bay vent lower wall',ventlo,venthi,zl,ventbottom)
part('R8 industrial bay vent upper wall',ventlo,venthi,venttop,zh)
part('R8 narrow mechanical partition',venthi,doorlo,zl,zh,mineral)
part('R8 access header true concrete',doorlo,doorhi,doortop,zh)
part('R8 access end return',doorhi,high,zl,zh)
# Actual vent seat/reveals with industrial dark cavity and slanted pressed louvres, not a fake surface on a solid wall.
box('R8 vent recess dark backplate',(xmin+.02,(ventlo+venthi)/2,(ventbottom+venttop)/2),(.05,venthi-ventlo-.04,venttop-ventbottom-.04),void,b=.009)
for yy in [ventlo+.04,venthi-.04]:box('R8 vent galvanized reveal track',(xface-.045,yy,(ventbottom+venttop)/2),(.14,.075,venttop-ventbottom),galv,b=.01)
for zz in [ventbottom+.04,venttop-.04]:box('R8 vent upper and lower reveal',(xface-.045,(ventlo+venthi)/2,zz),(.14,venthi-ventlo,.075),galv,b=.01)
for j in range(10):
 zz=ventbottom+.10+j*.073
 box('R8 folded vent slat',(xface-.005,(ventlo+venthi)/2,zz),(.113,venthi-ventlo-.11,.048),galv,b=.006)
# Actual maintenance door opening and real threshold, empty room behind. Leaf opens inward, not into landing or lane.
for yy in [doorlo+.04,doorhi-.04]:box('R8 deep steel maintenance door jamb',(xface-.065,yy,(doorbot+doortop)/2),(.20,.087,doortop-doorbot),steel,b=.012)
box('R8 full maintenance door head',(xface-.065,(doorlo+doorhi)/2,doortop-.045),(.20,doorhi-doorlo,.09),brown,b=.012)
box('R8 real steel threshold plate',(xface-.03,(doorlo+doorhi)/2,doorbot+.023),(.49,doorhi-doorlo-.08,.046),galv,b=.007)
# The door is hinged at the near side, opens into existing service-level shell (toward -X).
hinge=Vector((xface-.19,doorlo+.10,doorbot+.075));direction=Vector((-.826,.563,0));normal=Vector((.563,.826,0));w=1.06;h=2.12;t=.058
def panel(n,a,b,h,m,thick):
 verts=[a+normal*s*thick*.5+Vector((0,0,zz)) for zz in [0,h] for s in [-1,1]]+[b+normal*s*thick*.5+Vector((0,0,zz)) for zz in [0,h] for s in [-1,1]]
 # indices a low -,+ a high -,+ b low -,+ b high -,+
 return mesh_obj(n,verts,[(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3),(0,1,3,2),(4,6,7,5)],m)
end=hinge+direction*w;door=panel('R8 inward-opened reclaimed teal service door',hinge,end,h,teal,t)
for z in [.26,1.83]:
 a=hinge+Vector((0,0,z-.08));b=hinge+Vector((0,0,z+.08));rod('R8 mechanical door hinge pin',a,b,.032,steel)
for z in [.35,1.88]:
 a=hinge+direction*.08+normal*.043+Vector((0,0,z));b=hinge+direction*(w-.06)+normal*.043+Vector((0,0,z));rod('R8 pressed door reinforcement channel',a,b,.027,steel)
p=hinge+direction*(w-.12)+normal*.065+Vector((0,0,1.15))
rod('R8 real door handle',p,p+direction*.14,.026,steel)
# Grounded structural loading platform with high-clearance landing. Load paths into verified slab edge and lintel below.
deck_x0=xface-.035;deck_x1=9.91;deck_y0=-1.03;deck_y1=.73;deck_z=3.76
box('R8 maintenance landing continuous anti-slip steel pan',((deck_x0+deck_x1)/2,(deck_y0+deck_y1)/2,deck_z),(deck_x1-deck_x0,deck_y1-deck_y0,.115),grating,b=.021)
for y in landing_y:
 # actual beam seats onto old slab. Platform extension carried by two projected steel girders and diagonals.
 box('R8 landing primary projecting steel I-beam seat',((xface+9.80)/2,y,3.615),(9.80-xface+.12,.15,.18),galv,b=.014)
 box('R8 landing beam wall connection plate',(xface+.035,y,3.60),(.14,.30,.24),primer,b=.012)
 box('R8 landing low diagonal wall plate',(xface+.035,y,3.17),(.14,.25,.22),primer,b=.012)
 rod('R8 genuine lower triangular landing strut',(xface+.07,y,3.17),(9.77,y,3.56),.058,galv)
 for zz in [3.12,3.22,3.55,3.65]:rod('R8 landing connection bolt',(xface+.025,y+.076,zz),(xface+.125,y+.076,zz),.018,steel,ns=8)
# Outer edge reinforced channel, slip-resistant raised strips, safety rails. No stair down to lane.
box('R8 landing outer folded edge',(deck_x1,(deck_y0+deck_y1)/2,3.69),(.13,deck_y1-deck_y0+.03,.19),galv,b=.015)
for j in range(7):
 yy=deck_y0+.12+j*(deck_y1-deck_y0-.24)/6
 box('R8 anti-slip transverse deck rib',((deck_x0+deck_x1)/2,yy,deck_z+.065),(deck_x1-deck_x0-.12,.037,.028),steel,b=.005)
for yy in [deck_y0,deck_y1]:
 for xx in [xface+.11,deck_x1-.035]:rod('R8 landing guard edge end post',(xx,yy,deck_z+.06),(xx,yy,4.69),.035,galv)
 rod('R8 landing side guard top',(xface+.11,yy,4.69),(deck_x1-.035,yy,4.69),.046,galv)
 rod('R8 landing side guard intermediate',(xface+.11,yy,4.23),(deck_x1-.035,yy,4.23),.030,steel)
for j in range(5):
 yy=deck_y0+j*(deck_y1-deck_y0)/4;rod('R8 landing outer guard post',(deck_x1-.035,yy,deck_z+.06),(deck_x1-.035,yy,4.69),.034,galv)
rod('R8 landing outer guard top',(deck_x1-.035,deck_y0,4.69),(deck_x1-.035,deck_y1,4.69),.046,galv)
rod('R8 landing outer guard midway',(deck_x1-.035,deck_y0,4.23),(deck_x1-.035,deck_y1,4.23),.031,steel)
# Verify actual deck head/floor after edits: three lateral stations through real access threshold, no arbitrary visibility claim.
bpy.context.view_layer.update()
D=bpy.context.evaluated_depsgraph_get();land_hits=[]
for xx in [9.05,9.35,9.66]:
 for yy in [-.68,-.25,.23]:
  hit,p,n,idx,o,ma=S.ray_cast(D,Vector((xx,yy,5.14)),Vector((0,0,-1)),distance=1.75)
  assert hit and o.name.startswith(('R8 maintenance landing continuous','R8 anti-slip transverse')) and 3.81<=p.z<=3.88,(xx,yy,o.name if hit else None,list(p) if hit else None)
  land_hits.append({'xy':[xx,yy],'support':o.name,'z':p.z})
# Large visible industrial trunk along old residential upper band. Support measured after new field and exact old donor faces.
duct_y0=-1.48;duct_y1=7.92;duct_z=6.58;duct_x=9.25;duct_depth=.37;duct_h=.42
duct_anchors=[attach(y,6.56) for y in [-.60,1.32,4.61,6.86]]
assert all(q['status']=='REAL_SUPPORT' for q in duct_anchors),duct_anchors
# Segment body with real volume, flange collars and connection bolts. Front corners chamfered, gray/brown service-age variation.
breaks=[duct_y0,.64,3.12,5.56,duct_y1]
for j in range(len(breaks)-1):
 a,b=breaks[j:j+2]
 box('R8 folded galvanized horizontal ventilation trunk',(duct_x,(a+b)/2,duct_z),(duct_depth,b-a-.035,duct_h),galv if j!=2 else steel,b=.037)
for yy in breaks[1:-1]:
 box('R8 bolted ventilation flange collar',(duct_x,yy,duct_z),(duct_depth+.09,.09,duct_h+.08),brown,b=.019)
 for zz in [duct_z-.215,duct_z+.215]:
  rod('R8 flange seam fixing fastener',(duct_x+.225,yy-.05,zz),(duct_x+.24,yy+.05,zz),.016,rust,ns=8)
# Real branch from left vent into duct at y−1.39 with lower rise and rectangular elbow. Continuous joined volumes touch actual wall vent.
box('R8 vent outlet short folded duct',(xface+.19,-1.39,5.81),(.40,.66,.32),galv,b=.029)
box('R8 vent outlet transition riser',(duct_x,-1.39,6.11),(.36,.66,.65),galv,b=.035)
box('R8 branch duct seam collar',(duct_x,-1.39,6.38),(.44,.71,.085),primer,b=.016)
# Grounded support saddles/diagonal arms to the four confirmed wall support points. No hanging disconnected object.
for pp in duct_anchors:
 y=pp['point'][1];z=pp['point'][2]
 box('R8 HVAC actual wall anchor plate',(xface+.038,y,z),(.16,.25,.20),primer,b=.014)
 box('R8 HVAC real under-support saddle',(duct_x,y,duct_z-.25),(.48,.17,.095),galv,b=.009)
 rod('R8 duct diagonal supported strut',(xface+.065,y,z-.08),(duct_x+.19,y,duct_z-.246),.038,steel)
 for zz in [z-.056,z+.056]:rod('R8 HVAC wall mounting bolt',(xface+.025,y+.073,zz),(xface+.125,y+.073,zz),.016,steel,ns=8)
# Existing R7 high-mounted riser y4.75 remains untouched. Electrical/control loom physically links nearby duct supports into service distribution.
rod('R8 horizontal service electrical raceway',(xface+.155,-1.42,6.91),(xface+.155,7.81,6.91),.034,rubber)
cable('R8 service junction drop to known R7 high riser',[(xface+.155,4.75,6.91),(xface+.14,4.75,6.72),(xface+.13,4.75,6.49),(xface+.112,4.75,6.32)],.023,rubber)
for y in [-.60,1.32,4.61,6.86]:box('R8 high raceway conduit clip',(xface+.075,y,6.91),(.19,.08,.095),steel,b=.007)
# Reuse original actual A01 modelled AC assembly if genuine full component subset and physical backing can be verified.
# These are original project authored geometry, NOT an official fetched scan. Preserve mesh/materials and rigid pose.
A=bpy.data.collections['A01 | RECLAIMED SERVICE TENEMENT'];prefixes=('AC folded casing','AC fan inset','AC fan ring','AC grille recess','Fan grille spoke','Fan axle','AC right grille fin','AC bracket diagonal')
ac=[]
for o in A.all_objects:
 if o.type!='MESH' or not o.name.startswith(prefixes):continue
 bb=worldbox(o);cx=(bb[0][0]+bb[1][0])/2;cz=(bb[0][2]+bb[1][2])/2
 if abs(cx+1.18*1.15)<.78 and abs(cz-4.36*1.15)<.76:ac.append(o)
expected=[o for o in ac if o.name.startswith('AC folded casing')]
assert len(expected)==1 and len(ac)>=18,(len(ac),[o.name for o in ac])
# source seat at y=-2.85*1.15. Rigid +90 maps source -Y outward to +X.
target_y=-1.40;target_z=4.51
T=Matrix.Translation((xface-2.85*1.15,target_y+1.18*1.15,target_z-4.36*1.15))@Matrix.Rotation(math.pi/2,4,'Z')
ac_anchors=[attach(y,z) for y in [target_y-.25*1.15,target_y+.25*1.15] for z in [target_z-.43,target_z-.26]]
# Source bracket backing must fit actual solid left field. No donor forces through remaining pipe/opening.
proposed=[]
for o in ac:
 bb=worldbox(o,T@o.matrix_world);proposed.append({'name':o.name,'bounds':bb})
ac_outer=bbox=[ [min(q['bounds'][0][i] for q in proposed) for i in range(3)],[max(q['bounds'][1][i] for q in proposed) for i in range(3)]]
assert ac_outer[0][1]>-2.0 and ac_outer[1][1]<-.86 and ac_outer[0][2]>3.78
if all(q['status']=='REAL_SUPPORT' for q in ac_anchors):
 for o in ac:
  cp=o.copy();cp.data=o.data;cp.name='R8 reused original A01 AC | '+o.name;C.objects.link(cp);cp.matrix_world=T@o.matrix_world
 ac_state={'state':'REUSED_EXACT_ORIGINAL_PROJECT_AC_ASSEMBLY','source_names':[o.name for o in ac],'support':ac_anchors,'bbox':ac_outer,'not_third_party_scan':True}
else:ac_state={'state':'HOLD_ORIGINAL_AC_NO_ACTUAL_SUPPORT','support':ac_anchors,'bbox':ac_outer,'source_names':[]}
# Secondary condensate pipe tied to existing old drain with actual visible bracket; only when AC is fitted.
if ac_state['state'].startswith('REUSED'):
 cable('R8 AC condensate line to retained drain',[(9.15,target_y-.30,4.31),(9.06,target_y-.41,4.06),(8.97,-2.05,4.05),(8.94,-2.06,3.88)],.026,rubber)
 box('R8 condensate line junction sleeve',(xface+.045,-2.06,4.04),(.15,.14,.13),primer,b=.012)
# Local causal damp soot below vent outlet, AC condensate, and a pair of real flange/support junctions. Thin physical surface decals on known face fields.
def stain(n,y,z,w,h):
 pts=[]
 for yy,zz in [(-.50,.5),(.45,.45),(.28,.10),(.11,-.52),(-.12,-.80),(-.26,-.34),(-.38,.13)]:
  pts.append((xface+.003,y+w*yy,z+h*zz))
 return mesh_obj(n,pts,[tuple(range(len(pts)))],soot)
stain('R8 vent outlet soot trace',-1.39,5.11,.32,.47)
if ac_state['state'].startswith('REUSED'):stain('R8 AC condensate wet wall streak',target_y-.35,4.10,.22,.42)
stain('R8 supported duct joint local rain trace',4.61,6.22,.21,.47)
# An actual task light mounted above open maintenance threshold, visible pale-yellow emitter/fixture.
box('Lantern_R8 maintenance fixture housing',(xface+.07,(doorlo+doorhi)/2,6.19),(.17,.33,.15),steel,b=.012)
box('Lantern_R8 glow_a visible diffuser',(xface+.17,(doorlo+doorhi)/2,6.15),(.055,.24,.083),glow,b=.008)
area('R8 maintenance actual practical emitter',(xface+.213,(doorlo+doorhi)/2,6.12),(9.44,(doorlo+doorhi)/2,3.88),24,.25,(1,.81,.45))
# Actual physically plausible broader overcast; preserve warm practicals/source cameras, no invisible local light.
S.world.node_tree.nodes.get('Background').inputs[1].default_value=1.32
bpy.data.objects['Overcast visible sky aperture'].data.energy=8500
S.view_settings.exposure=.95
# Camera from route and higher actual viewing angle to show structural layer, not another plain left wall.
def cam(n,loc,aim,lens):
 d=bpy.data.cameras.new(n);d.lens=lens;d.clip_end=200;o=bpy.data.objects.new(n,d);V.objects.link(o);o.location=loc;o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler();return o
cam('R8 service network street eye',(11.47,-6.05,1.75),(9.46,1.65,4.6),24)
cam('R8 service bay upper overview',(12.18,-5.25,4.50),(9.46,3.35,5.2),24)
S.camera=bpy.data.objects['R8 service network street eye'];S.cycles.use_denoising=False;S.render.threads_mode='FIXED';S.render.threads=2
# Actual route AABB guard: no new object geometry enters protected body volume. Old tray/utility remains untouched.
route=[[9.5066666667,-4.63,.20],[12.4233333333,15.2,2.60]]
inventory=[];bad=[]
D=bpy.context.evaluated_depsgraph_get()
for o in C.objects:
 if o.type not in ['MESH','CURVE']:continue
 bb=worldbox(o)
 if aabb_overlap(bb,route):bad.append({'name':o.name,'bbox':bb})
 e=o.evaluated_get(D);mm=e.to_mesh();mm.calc_loop_triangles();inventory.append({'name':o.name,'triangles':len(mm.loop_triangles),'bbox':bb});e.to_mesh_clear()
assert not bad,bad
assert max(q['triangles'] for q in inventory)<17000
assert closebox(worldbox(bag),bagbb,1e-7)
json.dump({'scope':'R8 actual experimental architectural layer, not AAA/runtime pass','source_R7_sha256':hashlib.sha256(PRE.read_bytes()).hexdigest(),'native_receiver_original_removed':old,'source_field':field,'retained_structural_seats':seats,'actual_landing_anchor_rays':anchors,'actual_landing_floor_rays':land_hits,'duct_support_rays':duct_anchors,'original_A01_AC_integration':ac_state,'route_volume_new_AABB_clear':True,'bag_bbox_unchanged':bagbb,'new_inventory':inventory,'new_max_chunk_tris':max(q['triangles'] for q in inventory),'new_total_tris':sum(q['triangles'] for q in inventory),'new_overcast':{'world':1.32,'sky_energy':8500,'exposure':.95},'original_R7_donor_pairs_and_market_not_edited':True},open(H/'manifest_r8_service.json','w'),indent=2)
bpy.ops.wm.save_as_mainfile(filepath=str(H/'Floorfall_R8_Service_Architecture_Experimental.blend'),compress=True)
print('R8_SERVICE_SAVED',len(old),len(anchors),len(land_hits),len(duct_anchors),ac_state['state'],len(inventory),max(q['triangles'] for q in inventory),flush=True)
