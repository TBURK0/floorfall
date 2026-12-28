"""R5 street branch, context construction corrections, broad regional material hierarchy.
Source-only until root grants actual Blender slot. Input is exact R4 composition, not material branch.
"""
import bpy,math,random,json,hashlib
from pathlib import Path
from mathutils import Vector
H=Path(__file__).resolve().parent
PRE=H.parent/'R4/Floorfall_A01_Kestrel_Mini_Alley_R4.blend'
assert hashlib.sha256(PRE.read_bytes()).hexdigest()=='dd48c7067bdcb195ed64874201ea5aca598e1796821bb68b198c3e20be71dbf7'
bpy.ops.wm.open_mainfile(filepath=str(PRE));S=bpy.context.scene;R=random.Random(6238)
N=bpy.data.collections['CONTEXT ONLY | neighboring architecture']
G=bpy.data.collections['ALLEY | shared ground & real service connections']
V=bpy.data.collections['REVIEW | sky & cameras']
C=bpy.data.collections.new('R5 | lateral market route, repaired context & roof hierarchy');S.collection.children.link(C)
def material(n,c0,c1,rough=.72,metal=0,scale=1.7,grain=.012):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c0,1);m.use_nodes=True;nn=m.node_tree.nodes;l=m.node_tree.links;p=nn.get('Principled BSDF');p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 geo=nn.new('ShaderNodeNewGeometry');q=nn.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=scale;q.inputs['Detail'].default_value=3;l.new(geo.outputs['Position'],q.inputs['Vector']);ra=nn.new('ShaderNodeValToRGB');ra.color_ramp.elements[0].position=.25;ra.color_ramp.elements[0].color=(*c0,1);ra.color_ramp.elements[1].position=.75;ra.color_ramp.elements[1].color=(*c1,1);l.new(q.outputs['Fac'],ra.inputs[0]);l.new(ra.outputs[0],p.inputs['Base Color'])
 fi=nn.new('ShaderNodeTexNoise');fi.inputs['Scale'].default_value=22;fi.inputs['Detail'].default_value=3;l.new(geo.outputs['Position'],fi.inputs['Vector']);bu=nn.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.30;bu.inputs['Distance'].default_value=grain;l.new(fi.outputs['Fac'],bu.inputs['Height']);l.new(bu.outputs[0],p.inputs['Normal']);return m
m=lambda n:bpy.data.materials[n]
cast=m('Alley patched cement');steel=m('Weathered folded galvanized gray');rust=m('Aged rusty hardware');roof=m('Weathered faded rooftop metal');void=m('Recesses');glass=m('Context aged glazing');asph=m('Asphalt mottled weathered aggregate');joint=m('Dark mossed joint');damp=m('Continuous damp asphalt shoulder');patch=m('Asphalt weathered patch');rubber=m('Alley cable jacket');paper=m('Damp packaging fiber')
mineral=material('R5 broad pale troweled cement repair',(.23,.235,.20),(.43,.41,.34),.82,0,.9,.018)
concrete2=material('R5 coarse cool cement field',(.10,.125,.13),(.24,.27,.25),.76,0,1.2,.027)
enamel=material('R5 weathered faded rust primer',(.075,.045,.026),(.25,.15,.08),.71,.32,1.3,.012)
fogglass=material('R5 dirty blue-gray replacement glass',(.04,.078,.083),(.11,.16,.17),.35,.25,3,.003)
roofroll=material('R5 aged brown bituminous roof',(.044,.05,.048),(.12,.13,.11),.89,0,2.0,.024)
paint=material('R5 weathered mineral paint remnant',(.17,.14,.085),(.35,.30,.18),.86,0,4,.004)
def mesh_obj(n,v,f,mat,c=C):
 me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new(n,me);c.objects.link(o);me.materials.append(mat);return o
def box(n,loc,dim,mat,c=C,b=.025):
 x,y,z=loc;dx,dy,dz=(q*.5 for q in dim);v=[(x+i*dx,y+j*dy,z+k*dz) for i,j,k in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
 o=mesh_obj(n,v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat,c)
 if b:
  md=o.modifiers.new('Edge break','BEVEL');md.width=min(b,min(dim)*.22);md.segments=1
 return o
def rod(n,a,b,r,mat,c=C,ns=10):
 a,b=Vector(a),Vector(b);e=(b-a).normalized();u=e.cross(Vector((0,0,1)))
 if u.length<.01:u=e.cross(Vector((0,1,0)))
 u.normalize();w=e.cross(u);v=[p+r*(u*math.cos(j*2*math.pi/ns)+w*math.sin(j*2*math.pi/ns)) for p in [a,b] for j in range(ns)]
 return mesh_obj(n,v,[tuple(reversed(range(ns))),tuple(range(ns,2*ns))]+[(j,(j+1)%ns,(j+1)%ns+ns,j+ns) for j in range(ns)],mat,c)
def area(n,loc,target,energy,size,color):
 ld=bpy.data.lights.new(n,'AREA');ld.energy=energy;ld.color=color;ld.shape='DISK';ld.size=size;o=bpy.data.objects.new(n,ld);C.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
def bounds(o):
 vv=[o.matrix_world@v.co for v in o.data.vertices];return [min(v[i] for v in vv) for i in range(3)],[max(v[i] for v in vv) for i in range(3)]
# Fix coplanar side/return strips of retained context. Keep slab edges and exact nonoverlapping wall intervals.
# Original context heights 3.6*n; floor slabs span z_i±.14. Wall fill rebuilt from z_i+.14 to z_(i+1)-.14.
split=[];removed=[]
for o in list(N.objects):
 if o.name.startswith('North attached service wing'):
  removed.append(o.name);bpy.data.objects.remove(o,do_unlink=True);continue
 if o.type!='MESH' or not ('structural party return' in o.name or 'rear shell' in o.name or 'Cross-street structural side wall' in o.name or 'Cross-street rear enclosing wall' in o.name):continue
 lo,hi=bounds(o);step=3.42 if o.name.startswith('Cross-street') else 3.6
 total=hi[2]-lo[2];nf=round(total/step)
 if abs(total-nf*step)>.035 or nf<2:continue
 xy=[(lo[i]+hi[i])*.5 for i in range(2)];size=[hi[i]-lo[i] for i in range(2)];oldname=o.name;oldmat=o.data.materials[0]
 bpy.data.objects.remove(o,do_unlink=True)
 half=.125 if step==3.42 else .14
 for flooridx in range(nf):
  a=flooridx*step+half+.001;b=(flooridx+1)*step-half-.001
  box('Separated '+oldname,(*xy,(a+b)*.5),(*size,b-a),oldmat,N,.02)
 split.append({'object':oldname,'floors':nf,'interval_half_slab':half,'source_interval':[lo[2],hi[2]]})
assert len(removed)>100 and len(split)>10,(len(removed),len(split))
# Open one exact measured bay of original north wing, preserving its first/third footprint and existing R4 Midshop + bridge attachments.
front=-3.16;rear=9.04;fh=3.6;x0=4.73;x3=17.2;bay=(x3-x0)/3;x1=x0+bay;x2=x0+2*bay
assert abs(x1-8.88667)<.005 and abs(x2-13.04333)<.005
# Build two edge-connected real shells, actual slab intervals, side-facing branch openings. Different floor counts and roof forms.
def wing(tag,left,right,nf,branchside,midshop):
 w=right-left;cx=(left+right)*.5;dep=rear-front
 for i in range(nf+1):
  box(tag+' structural slab',(cx,(front+rear)*.5,i*fh),(w,dep,.28),cast,C,.022)
 for i in range(nf):
  lo=i*fh+.141;hi=(i+1)*fh-.141
  # rear sheet stops against slabs, no coplanar intersection.
  box(tag+' back partition',(cx,rear-.13,(hi+lo)*.5),(w,.26,hi-lo),concrete2,C,.015)
  # side return away from branch solid, branch wall 3 true punched bays.
  opposite=left+.13 if branchside==1 else right-.13
  branch=right-.13 if branchside==1 else left+.13
  box(tag+' shared party-side partition',(opposite,(front+rear)*.5,(hi+lo)*.5),(.26,dep,hi-lo),cast,C,.015)
  for j in range(3):
   dy=dep/3;y=front+(j+.5)*dy;winw=dy-.72;winh=1.43 if (i+j)%2 else 1.63;z=i*fh+1.78
   a=z-winh*.5;b=z+winh*.5
   # exact non-overlapping cement fields around real branch-side hole.
   box(tag+' branch side spandrel',(branch,y,(lo+a)*.5),(.26,dy-.01,a-lo),mineral if i==1 and j==0 else cast,C,.012)
   box(tag+' branch side lintel',(branch,y,(b+hi)*.5),(.26,dy-.01,hi-b),cast,C,.012)
   for s in [-1,1]:
    box(tag+' branch side jamb',(branch,y+s*(dy+winw)*.25,z),(.26,(dy-winw)*.5-.007,winh),concrete2,C,.012)
   box(tag+' branch side inset glazing',(branch-branchside*.17,y,z),(.035,winw-.06,winh-.08),fogglass if (i+j)%3==0 else glass,C,.005)
   for sy in [-1,1]:box(tag+' branch side track',(branch+branchside*.08,y+sy*winw*.48,z),(.12,.073,winh),steel,C,.006)
   box(tag+' branch side mullion',(branch+branchside*.08,y,z),(.12,.062,winh),steel,C,.006)
   box(tag+' branch side sill',(branch+branchside*.20,y,a),(.36,winw+.17,.11),mineral,C,.015)
  # street-facing single full bay. Preserve exact midshop opening width and location.
  bw=w-.42;z=i*fh+1.62;Hh=2.18 if i==0 else (1.65 if i%2 else 1.40)
  a=z-Hh*.5;b=z+Hh*.5
  for zz,h,mat in [(lo,a-lo,mineral if i==2 else cast),(b,hi-b,concrete2 if i==1 else cast)]:
   if h>0:box(tag+' street aperture cement field',(cx,front,zz+h/2),(bw,.30,h),mat,C,.014)
  for x in [left+.18,right-.18]:
   box(tag+' street-side cast column segment',(x,front,(hi+lo)*.5),(.36,.48,hi-lo),cast,C,.02)
  if i==0:
   if midshop:
    # R4 existing recess/counter and canopy remain; upper shutter remnants only.
    for k in range(11,15):box(tag+' retained upper slats',(cx,front-.11,a+.12+k*.132),(bw-.13,.082,.10),steel,C,.005)
   else:
    box(tag+' street service door dark recessed backing',(cx,front+.21,z),(bw-.06,.035,Hh),void,C,.006)
    for k in range(15):box(tag+' street reclaimed shutter',(cx-.63,front-.10,a+.12+k*.132),(bw*.54,.08,.10),enamel,C,.005)
    box(tag+' street half door boarded panel',(cx+bw*.27,front-.065,z),(bw*.39,.08,Hh-.08),roof,C,.012)
  else:
   box(tag+' upper inset glazing',(cx,front+.20,z),(bw-.07,.04,Hh-.08),fogglass if i%3==1 else glass,C,.005)
   for xx in [cx-bw*.46,cx-bw*.18,cx+bw*.17,cx+bw*.46]:box(tag+' outer frame mullion',(xx,front-.084,z),(.052,.15,Hh),steel,C,.007)
   box(tag+' upper window projecting sill',(cx,front-.22,a),(bw+.13,.36,.12),mineral,C,.015)
  box(tag+' street slab edge fascia',(cx,front-.03,i*fh),(w,.50,.28),cast,C,.025)
 # roof edge coping and actual low repair structures with distinct silhouette.
 z=nf*fh
 for x in [left+.13,right-.13]:box(tag+' parapet side wall',(x,(front+rear)*.5,z+.32),(.26,dep,.58),cast,C,.025)
 for y in [front+.13,rear-.13]:box(tag+' parapet end',(cx,y,z+.32),(w,.26,.58),cast,C,.025)
 for x in [left+.13,right-.13]:box(tag+' parapet side coping',(x,(front+rear)*.5,z+.65),(.38,dep+.04,.12),mineral,C,.015)
 for y in [front+.13,rear-.13]:box(tag+' parapet end coping',(cx,y,z+.65),(w+.04,.38,.12),mineral,C,.015)
 py=rear-2.6;pw=w*.68
 box(tag+' small rooftop machinery housing',(cx,py,z+.82),(pw,3.2,1.52),roof if midshop else enamel,C,.033)
 for j in range(9):
  xx=cx-pw*.46+j*pw*.115
  box(tag+' distinct rooftop corrugated sheet',(xx,py,z+1.65),(pw*.105,3.43,.075),steel if j!=5 else rust,C,.008)
 for sy in [-1,1]:
  rod(tag+' rooftop drip pipe',(cx+sy*.64,py-1.4,z+.10),(cx+sy*.64,py-.38,z+.50),.05,rust)
 # obvious utility service layer grounded to side jambs, not random clutter
 xx=right+.035 if branchside==1 else left-.035
 rod(tag+' branch drain vertical',(xx,front+1.1,.40),(xx,front+1.1,z+.10),.065,steel)
 for i in range(nf):
  zz=fh*i+1.0
  box(tag+' drain brace',(xx,front+1.1,zz),(.22,.20,.11),rust,C,.012)
# exact extents around new branch; Midshop lies x5.04..8.57, bridge at x15.7 anchors to right wing.
wing('Near branch retained bay',x0,x1,3,1,True)
wing('Far branch retained bay',x2,x3,5,-1,False)
# Remove only the raised A sidewalk/curb geometry occupying branch x1..x2; reconstruct partial edge pieces preserving materials and exact originally covered bounds.
carved=[]
for o in list(G.objects):
 if not o.name.startswith(('A planted sidewalk slab','A drain edge curb')):continue
 lo,hi=bounds(o)
 if hi[0]<=x1 or lo[0]>=x2:continue
 mat0=o.data.materials[0];old=o.name;carved.append({'object':old,'bounds':[lo,hi]});bpy.data.objects.remove(o,do_unlink=True)
 for a,b in [(lo[0],min(hi[0],x1)),(max(lo[0],x2),hi[0])]:
  if b-a>.04:box('Retained sidewalk termination '+old,((a+b)/2,(lo[1]+hi[1])/2,(lo[2]+hi[2])/2),(b-a,hi[1]-lo[1],hi[2]-lo[2]),mat0,G,.018)
assert len(carved)>=4
# Real short north route with a turn onto wider service area. Clear corridor between raised edges >3.0 common units.
route_y0=-4.63;route_y1=15.2
# Existing subgrade already covers this; new beyond original to avoid sky-visible slivers.
box('North branch continuous road extension',((x1+x2)*.5,19.0,-.20),(15.2,8.0,.40),asph,C,.016)
for side,xx in [(-1,x1+.53),(1,x2-.53)]:
 for i in range(9):
  y=-2.92+1.95*i
  box('North branch curb segment',(xx,y,.102),(.18,1.92,.204),mineral,C,.032)
 # narrow continuation pedestrian edge, open route between
 for i in range(8):
  y=-2.31+2.0*i
  box('North branch side pedestrian strip',(xx+side*.30,y,.09),(.45,1.95,.18),cast,C,.018)
# lower branch gutters, irregular localized puddle and grated repair at mouth below curb.
for xx in [x1+.67,x2-.67]:
 for j in range(3):
  py=.75+j*3.2;pts=[]
  for k in range(18):
   a=2*math.pi*k/18;q=.80+.14*math.sin(5*a+j);pts.append((xx+.115*q*math.cos(a),py+.68*q*math.sin(a),.014))
  mesh_obj('Branch localized damp low spot',pts,[tuple(range(len(pts)))],damp,C)
box('Branch threshold drain bed',((x1+x2)*.5,-3.92,.025),(x2-x1-.62,.23,.05),void,C,.008)
for j in range(15):
 xx=x1+.46+j*(x2-x1-.91)/14
 box('Branch threshold grate cast slot bar',(xx,-3.92,.058),(.064,.225,.065),steel,C,.008)
# Create actual branch distant return at y16.8 with setback tower. Route reaches y16.4 and can turn both ways.
ret_y=16.8;rx0=x1-.8;rx1=x2+4.0;rw=rx1-rx0;rc=(rx0+rx1)*.5;rd=6.1
for i in range(4):
 box('Branch market return slab',(rc,ret_y+rd*.5,i*fh),(rw,rd,.28),cast,C,.025)
for i in range(3):
 zz=i*fh;lo=zz+.141;hi=zz+fh-.141
 for x in [rx0+.13,rx1-.13]:box('Branch market return party segment',(x,ret_y+rd*.5,(lo+hi)*.5),(.26,rd,hi-lo),concrete2,C,.018)
 box('Branch market return back segment',(rc,ret_y+rd-.13,(lo+hi)*.5),(rw,.26,hi-lo),concrete2,C,.018)
 for j in range(2):
  bw=rw*.5;cx2=rx0+(j+.5)*bw;w1=bw-.42;h=2.1 if i==0 else 1.46;z=zz+1.64;a=z-h*.5;b=z+h*.5
  box('Branch market return pierced spandrel',(cx2,ret_y,(lo+a)*.5),(w1,.3,a-lo),mineral if j==0 else cast,C,.02)
  box('Branch market return pierced lintel',(cx2,ret_y,(b+hi)*.5),(w1,.3,hi-b),cast,C,.02)
  for x in [rx0+j*bw+.18,rx0+(j+1)*bw-.18]:box('Branch market return cast pier segment',(x,ret_y,(hi+lo)*.5),(.36,.48,hi-lo),cast,C,.02)
  box('Branch market return inset glass',(cx2,ret_y+.24,z),(w1-.08,.04,h-.07),fogglass if j else void,C,.008)
  box('Branch market return window mullion',(cx2,ret_y-.10,z),(.08,.16,h),steel,C,.006)
  if i==0 and j==0:
   for k in range(14):box('Branch market aged roller shutter',(cx2,ret_y-.11,a+.11+k*.139),(w1-.12,.084,.11),enamel,C,.006)
box('Branch return rooftop setback',(rc+1.1,ret_y+3.4,12.6),(rw*.68,3.7,3.3),roof,C,.03)
box('Branch return rooftop slab coping',(rc+1.1,ret_y+3.4,14.3),(rw*.73,3.9,.16),steel,C,.025)
# Warm visible practical at lateral turn (context building, not attached to hero). Its actual recessed fixture shows in new camera.
cx=(x1+x2)*.5
mglow=bpy.data.materials['R4 glow_a warm practical']
box('Lantern_Branch fixture housing',(cx+1.4,ret_y-.22,2.79),(.45,.17,.15),steel,C,.02)
box('Lantern_Branch glow_a diffuser',(cx+1.4,ret_y-.34,2.76),(.32,.052,.085),mglow,C,.008)
area('Branch return physical warm practical',(cx+1.4,ret_y-.41,2.73),(cx+1.4,ret_y-1.65,.25),35,.26,(1,.78,.44))
# Add exposed party-wall material/roof service story where roof judge identified blank left stack ends.
# Existing retained north farther/near wings use actual side partitions, not new coplanar overlays.
for x,sgn,fy,by,nf,tag in [(-20.5,-1,-3.16,6.24,3,'Near wing west'),(17.3,-1,-3.40,10.6,7,'Far tower west')]:
 for z in [3.6,7.2]:
  if z>=nf*fh:continue
  # narrow folded structural panel with explicit edge trim, differentiated scale rather than repeat flat slab.
  box(tag+' patched side service panel',(x+sgn*.11,fy+1.22,z+.84),(.15,1.60,1.54),mineral,C,.02)
  for yy in [fy+.56,fy+1.88]:box(tag+' panel fixing trim',(x+sgn*.20,yy,z+.84),(.08,.075,1.56),rust,C,.007)
 rod(tag+' side exposed drain',(x+sgn*.11,fy+2.14,.25),(x+sgn*.11,fy+2.14,nf*fh+.10),.068,steel)
 for i in range(nf):box(tag+' drain wall fixing',(x+sgn*.07,fy+2.14,i*fh+1.2),(.25,.18,.10),rust,C,.012)
 # existing roof face edge coping added where visible plain slab, different roof lines.
 z=nf*fh
 box(tag+' exposed roof return parapet',(x+sgn*.03,(fy+by)/2,z+.31),(.26,by-fy,.57),cast,C,.02)
 box(tag+' roof return weather coping',(x+sgn*.03,(fy+by)/2,z+.64),(.38,by-fy+.06,.10),mineral,C,.014)
# Rework bridge visual girder by physically added alternating diagonals through exposed lower truss gap.
bx=15.7;ya=-3.16;yb=-12.35;deck=7.2
# Existing bridge solid girder is broad dark slab; new light steel underside truss is outside face plane and reads supported.
for xx in [bx-1.16,bx+1.16]:
 rod('Service bridge lower visible tension chord',(xx,yb,deck-.60),(xx,ya,deck-.60),.055,steel)
 for j in range(8):
  yy=yb+(ya-yb)*j/8;end=yb+(ya-yb)*(j+1)/8
  rod('Visible bridge diagonal tension member',(xx,yy,deck-.61),(xx,end,deck-.15),.051,steel)
# New view shows actual side route, a little higher roof view sees both branch and street.
def cam(n,loc,target,lens):
 o=bpy.data.objects.new(n,bpy.data.cameras.new(n));V.objects.link(o);o.data.lens=lens;o.data.clip_end=200;o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
cam('R5 branch foreground eye',(-5.1,-6.95,1.67),(10.6,-2.6,2.35),26)
cam('R5 branch junction eye',(4.9,-6.40,1.73),(11.1,7.2,2.30),28)
cam('R5 rooftop grid reveal',(-20,-13,28.5),(12.2,-2.0,8.6),23)
S.camera=bpy.data.objects['R5 branch foreground eye']
S.cycles.samples=16;S.cycles.use_denoising=False;S.render.threads_mode='FIXED';S.render.threads=2

# Bind verified original CC0 bare-cast wall scan only to newly authored coarse cool cement context role.
# No edits to either hero material library; B separately reviews hero-specific material pass.
RAW=H.parents[1]/'r16e_material_restore/rough_concrete_subset/verified_subset'
receipt=json.loads((RAW/'VERIFIED_ROUGH_CONCRETE_SUBSET_RECEIPT.json').read_text())
assert receipt['state']=='EXACT_CC0_ROUGH_CONCRETE_WALL_SOURCE_RESTORED_NOT_ART'
expected={'diff':'1c20c0ae8622ff673f6ed76a282f07427fdaaf8c0c073558013fa5c5f3ddbf1f','nor_gl':'1200234476b95161bda8deff98015b9308bce10da0f76edb9fc3e9e750c1fe40','rough':'04f4400516249b79da9ef25d0567f4d9142da431152096ed99b5fab68cd4eca5'}
imgs={}
for role,sha in expected.items():
 path=RAW/receipt['roles'][role]['file'];assert hashlib.sha256(path.read_bytes()).hexdigest()==sha
 img=bpy.data.images.load(str(path),check_existing=True);assert tuple(img.size)==(2048,2048)
 img.colorspace_settings.name='sRGB' if role=='diff' else 'Non-Color';img.pack();imgs[role]=img
bound=[]
for o in C.objects:
 if o.type!='MESH' or concrete2 not in o.data.materials[:]:continue
 uvl=o.data.uv_layers.new(name='R5 CC0 metric wall 1.2m')
 for f in o.data.polygons:
  n=f.normal;axis=max(range(3),key=lambda k:abs(n[k]));sign=1 if n[axis]>=0 else -1
  for li in f.loop_indices:
   pt=o.data.vertices[o.data.loops[li].vertex_index].co
   if axis==0:u=pt.y*sign;v=pt.z
   elif axis==1:u=-pt.x*sign;v=pt.z
   else:u=pt.x*sign;v=pt.y
   uvl.data[li].uv=(u/1.2,v/1.2)
 bound.append(o.name)
assert bound
nt=concrete2.node_tree;nodes=nt.nodes;links=nt.links;bs=nodes.get('Principled BSDF')
old=bs.inputs['Base Color'].links[0].from_socket;uv=nodes.new('ShaderNodeUVMap');uv.uv_map='R5 CC0 metric wall 1.2m';texs={}
for role,img in imgs.items():
 t=nodes.new('ShaderNodeTexImage');t.image=img;t.label='CC0 Poly Haven rough_concrete '+role;t.extension='REPEAT';links.new(uv.outputs['UV'],t.inputs['Vector']);texs[role]=t
mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='MIX';mix.inputs[0].default_value=.72;links.new(old,mix.inputs[1]);links.new(texs['diff'].outputs['Color'],mix.inputs[2]);links.new(mix.outputs[0],bs.inputs['Base Color'])
nm=nodes.new('ShaderNodeNormalMap');nm.space='TANGENT';nm.uv_map='R5 CC0 metric wall 1.2m';nm.inputs['Strength'].default_value=.26;links.new(texs['nor_gl'].outputs['Color'],nm.inputs['Color']);links.new(nm.outputs['Normal'],bs.inputs['Normal']);links.new(texs['rough'].outputs['Color'],bs.inputs['Roughness'])
scan_scope={'source':'https://polyhaven.com/a/rough_concrete','license':'CC0 1.0','scope':'New R5 context coarse cement role only; not original heroes or other material roles','packed_unchanged_roles':expected,'objects':bound,'physical_repeat_common_units':1.2,'normal_strength':.26}

D=bpy.context.evaluated_depsgraph_get();stats=[]
for o in C.objects:
 if o.type not in ['MESH','CURVE']:continue
 e=o.evaluated_get(D);me=e.to_mesh();me.calc_loop_triangles();stats.append((o.name,len(me.loop_triangles)));e.to_mesh_clear()
assert max(t for _,t in stats)<17000
json.dump({'scope':'R5 experimental, no AAA/game-ready','input_sha':hashlib.sha256(PRE.read_bytes()).hexdigest(),'new_context_count':len(stats),'new_context_triangles':sum(t for _,t in stats),'new_max_chunk_tris':max(t for _,t in stats),'removed_exact_north_wing_context_count':len(removed),'partitioned_coplanar_old_return_objects':split,'carved_exact_stage_sidewalk_pieces':carved,'new_branch_bounds_x':[x1,x2],'clear_branch_width_design':x2-x1-1.24,'bridge_support_retained':True,'original_hero_collections_not_edited':True,'actual_cc0_wall_binding':scan_scope},open(H/'manifest_r5.json','w'),indent=2)
bpy.ops.wm.save_as_mainfile(filepath=str(H/'Floorfall_A01_Kestrel_Mini_Alley_R5.blend'),compress=True)
print('R5_SAVED',len(removed),len(split),len(carved),len(stats),max(t for _,t in stats),flush=True)
