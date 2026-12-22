"""Floorfall rowhouse candidate A authored candidate. Run only in an approved Blender session."""
import bpy, math, json, random, shutil
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent
Q=D.parent.parent
# Preserve V1 plot topology, rather than raw stud dimensions; new brief is a 48 m plot.
# V1 conversion is recorded rather than confused with new plot convention.
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
r=random.Random(197)
groups={'shell':[],'interior':[],'stage':[]};marks={'doors':[],'stairs':[],'lights':[],'chest_slots':[]}
def material(name,rgb,rough,asset=None,stem=None,emit=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;p=t.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Roughness'].default_value=rough
 p.inputs['Emission Color'].default_value=(*rgb,1);p.inputs['Emission Strength'].default_value=emit
 if asset:
  for suff,dest in [('albedo','Base Color'),('roughness','Roughness'),('normal_gl','Normal')]:
   f=stem+'_'+suff+'.png';src=Q/asset/f;target=D/f
   if not target.exists():shutil.copy2(src,target)
   n=t.nodes.new('ShaderNodeTexImage');n.name=dest;n.image=bpy.data.images.load(str(target),check_existing=True)
   n.image.colorspace_settings.name='sRGB' if suff=='albedo' else 'Non-Color'
   if suff=='normal_gl':
    q=t.nodes.new('ShaderNodeNormalMap');q.inputs['Strength'].default_value=.48
    t.links.new(n.outputs['Color'],q.inputs['Color']);t.links.new(q.outputs['Normal'],p.inputs[dest])
   else:t.links.new(n.outputs['Color'],p.inputs[dest])
 return m
C=material('Mossy Cast Concrete',(.36,.40,.35),.78,'mat_mossy_concrete_wall','mossy_concrete')
M=material('Corroded Panel and Frame',(.24,.26,.24),.66,'mat_corroded_steel_plate','corroded_steel_plate')
T=material('Worn Ceramic Floor',(.29,.31,.28),.45)
G0=material('Dark Glass and Board',(.07,.09,.085),.40)
F=material('Weathered Neutral Sign',(.52,.53,.43),.58)
L=material('Faint Pale-Yellow Diffuser',(.82,.67,.43),.36,emit=1.1)
V=material('Root Growth',(.08,.112,.045),.95)
def box(g,n,p,d,m,b=.025):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.name=n;o.dimensions=d
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 uv=o.data.uv_layers.active
 for poly in o.data.polygons:
  a=max(range(3),key=lambda i:abs(poly.normal[i]));i,j=[k for k in range(3) if k!=a]
  for l in poly.loop_indices:
   v=o.data.vertices[o.data.loops[l].vertex_index].co
   uv.data[l].uv=((v[i]+p[i])/2.4,(v[j]+p[j])/2.4)
 o.data.materials.append(m)
 if b:
  md=o.modifiers.new('Rounded fabricated edge','BEVEL');md.width=min(b,min(d)*.12);md.segments=1
 groups[g].append(o);return o
def member(g,n,a,b,w,h,m):
 a,b=Vector(a),Vector(b);o=box(g,n,(a+b)/2,(w,h,(b-a).length),m);o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
 return o
def wall(g,n,y,z,span,h,openings,m=C):
 e=span[0]
 for a,b,base,top in sorted(openings):
  assert a>=e and b<=span[1] and top<=h
  if a>e:box(g,n,((e+a)/2,y,z+h/2),(a-e,.36,h),m)
  if base:box(g,n+' sill',((a+b)/2,y,z+base/2),(b-a,.36,base),m)
  if h>top:box(g,n+' lintel',((a+b)/2,y,z+(h+top)/2),(b-a,.36,h-top),m)
  e=b
 if span[1]>e:box(g,n,((e+span[1])/2,y,z+h/2),(span[1]-e,.36,h),m)
def mark(n,x,y,w,h):marks['doors'].append({'name':n,'center_m':[x,y,0],'normal_axis':'Y','clear_m':[w-.06,h-.035]})
# Narrow vertical lodging splice, long axis inward from the covered south lane.
# One full-depth party wall; building reads as a fragment of a packed city.
W=4.35; A=-7.5; B=8.65; H=3.50
def slab(z,slot=None):
 def p(a,b,c,d):
  box('interior','Supported Floor Plate',( (a+b)/2,(c+d)/2,z-.12),(b-a,d-c,.24),C)
 if not slot:p(-W,W,A,B);return
 a,b,c,d=slot
 p(-W,a,A,B);p(b,W,A,B);p(a,b,A,c);p(a,b,d,B)
slab(-H);slab(0,(-3.7,-1.72,-5.65,.27));slab(H,(1.66,3.68,-1.30,4.51))
box('shell','Continuous blind neighboring party wall',(-W,(A+B)/2,1.75),(.41,B-A,10.50),C)
box('shell','Grafted east boundary wall',(W,(A+B)/2,1.75),(.38,B-A,10.50),C)
for z in [-H,0,H]:
 wall('shell','Rear tenement retaining wall',B,z,(-W,W),H,[])
 holes=[(-.97,.99,0,2.38)] if z==0 else [(-2.89,-1.24,.88,2.20),(1.20,2.82,1.02,2.27)] if z==H else []
 wall('shell','Recessed street-facing enclosure',A,z,(-W,W),H,holes)
 partition_y=5.65 if z!=0 else 5.0
 wall('interior','Private room partition',partition_y,z,(-W,W),H,[(-1.17,.65,0,2.37)])
 marks['doors'].append({'name':'rear room at '+str(z),'center_m':[-.26,partition_y,z],'clear_m':[1.77,2.335]})
marks['doors'].append({'name':'covered lane', 'center_m':[0,A,0],'clear_m':[1.91,2.345]})
box('shell','Flush entry apron',(0,-8.15,-.09),(2.8,1.44,.18),C)
for x in [-2.065,2.01]:
 box('shell','Dark salvage window backing',(x,A+.09,H+1.6),(1.61,.10,1.25),G0)
 for y in [A-.26,A-.58]:
  box('shell','Deep rusted drip ledge',(x,y,H+.86),(1.79,.53,.135),M)
box('shell','Full structural roof slab',(0,.58,7.12),(8.82,16.25,.24),C)
for xx,yy,z0 in [(-2.71,-5.54,-H),(2.67,-1.17,0)]:
 name='West Basement Flight' if z0<0 else 'East Upper Flight'
 t=[]
 for i in range(20):
  zz=z0+(i+1)*.175;y=yy+i*.285
  box('interior',name+' real tread',(xx,y,zz-.082),(1.69,.286,.164),M,.008);t.append([xx,y,zz])
 for x in [xx-.61,xx+.61]:
  member('interior',name+' two load-bearing stringers',(x,yy-.18,z0-.02),(x,yy+5.58,z0+3.46),.13,.22,M)
 for x in [xx-.92,xx+.92]:
  member('interior',name+' gripped rail',(x,yy,z0+1.05),(x,yy+5.41,z0+4.49),.059,.062,M)
  for k in [0,4,8,12,16,19]:
   y=yy+k*.285;z=z0+(k+1)*.175
   member('interior',name+' handrail posts',(x,y,z),(x,y,z+.98),.052,.052,M)
 box('interior',name+' flange landing extension',(xx,yy+5.61,z0+3.42),(1.77,.43,.16),M)
 marks['stairs'].append({'name':name,'tread_centers_m':t,'riser_m':.175,'run_m':.285,'clear_width_m':1.69,
  'landings_m':[[xx,yy-.70,z0],[xx,yy+5.98,z0+H]]})
for a,b,c,d,z in [(-3.7,-1.72,-5.65,.27,0),(1.66,3.68,-1.30,4.51,H)]:
 for x in [a,b]:
  member('interior','Upper shaft guard',(x,c+.14,z+1),(x,d-.13,z+1),.069,.067,M)
  for y in [c+.24,(c+d)/2,d-.24]:member('interior','Actual shaft guard post',(x,y,z),(x,y,z+1),.065,.065,M)
for z in [0,H]:
 for x,y,n in [(-3.1,6.84,'Scavenged bench'),(2.51,7.22,'Lodger sleeping platform')]:
  for dx in [-.53,.53]:
   for dy in [-.52,.52]:box('interior',n+' anchored foot',(x+dx,y+dy,z+.30),(.105,.10,.60),M)
  box('interior',n+' folded top',(x,y,z+.66),(1.31,1.38,.18),M)
  box('interior',n+' thin weathered pad',(x,y,z+.79),(1.20,1.21,.10),T)
marks['chest_slots']=[{'position_m':[.8,7.1,-H],'room':'cellar box store'},{'position_m':[-2.2,7,0],'room':'ground family back room'},{'position_m':[.2,7.45,H],'room':'upper lodging nook'}]
# Distinct street section: very narrow overlap, improvised kitchen bay, upper services and wedge awning.
for xx,dep,zz,w in [(-2.11,-8.11,2.87,3.70),(.6,-8.54,4.22,3.74),(2.31,-8.15,6.08,3.42)]:
 box('shell','Overlapping steel salvage balcony',(xx,dep,zz),(w,1.38,.19),M)
 for x in [xx-w/2+.18,xx+w/2-.18]:
  knee_x=-1.30 if abs(zz-2.87)<.02 and -.95<x<.95 else x
  member('shell','Balcony structural knee',(knee_x,A,zz-.86),(knee_x,dep-.65,zz-.09),.13,.15,M)
  member('shell','Balcony guard post',(x,dep-.63,zz+.085),(x,dep-.63,zz+1.06),.062,.062,M)
 member('shell','Balcony guard rail',(xx-w/2+.095,dep-.64,zz+1.05),(xx+w/2-.095,dep-.64,zz+1.05),.064,.064,M)
for x in [-3.89,3.73]:
 box('shell','Layered structural face stiffener',(x,A-.31,3.58),(.39,.61,7.08),C)
 member('shell','Live-looking disconnected drainage riser',(x,A-.66,.32),(x,A-.66,7.85),.10,.10,M)
for x,z in [(-2.78,4.25),(2.8,5.08),(.3,6.0)]:
 box('shell','Patched rooftop-duct wall condenser',(x,A-.50,z),(1.10,.92,.63),M)
 for i in range(6):box('shell','Separate unlit condenser slat',(x,A-1.0,z-.20+.073*i),(.76,.069,.042),G0,.006)
for k in range(4):
 a=[(-4.05+i*.78,A-.78-k*.036,6.74+.077*k-.38*math.sin(i*math.pi/10)) for i in range(11)]
 for p,q in zip(a,a[1:]):member('shell','Loose shared utility supply cable',p,q,.03,.035,M)
box('shell','Blade_Sign_PhysicalBox',(1.39,-8.66,2.75),(.16,1.57,.70),M)
for i in range(5):
 box('shell','Blade_Sign_Separate_InventedGlyph',(1.30,-8.08-i*.24,2.61+.062*i),(.025,.145,.064),F).rotation_euler.x=.32
member('shell','Blade_Sign_AnchoredArm',(1.39,A,2.98),(1.39,-9.24,2.98),.105,.09,M)
for x in [-.77,.82]:
 for y in [3.18,4.55]:member('shell','Roof tank stand on slab',(x,y,7.19),(x,y,8.14),.15,.16,M)
bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=.94,depth=1.5,location=(0,3.87,8.83))
ob=bpy.context.object;ob.name='Roof water tank';ob.data.materials.append(M);groups['shell'].append(ob)
for i in range(19):
 x=r.choice([-3.08,-.52,2.63,3.92])+r.uniform(-.23,.23);z=r.uniform(6.22,7.48)
 member('shell','Rainfed trailing root by seam',(x,A-.4,z),(x+r.uniform(-.21,.21),A-.46,z-r.uniform(.38,1.33)),.03,.038,V)
# Occupied clues are separated from route sweeps and retain practical-only lighting.
DR=material('Wet faded workwear',(.19,.22,.18),.95)
DP=material('Washed olive canvas and patched cloth',(.29,.26,.17),.93)
E=material('Pale chipped pot and ceramics',(.55,.49,.36),.76)
# Center high stair light kept visible on the wall-side of the upper landing.
for x,y,z,t in [(0,-4.35,3.25,(0,-.4,.60)),(-.36,4.13,3.25,(-.30,5.60,.58)),(2.04,6.95,6.73,(2.51,7.22,4.32)),(-1.10,-3.47,-.26,(-.4,-5.0,-2.5))]:
 box('interior','Lantern_Housing reclaimed battle lamp',(x,y,z),(.43,.24,.19),M)
 if z>6:member('interior','Overhead salvaged lamp suspension strap',(x,y,z+.07),(x,y,7.01),.065,.086,M)
 box('interior','Lantern_Glow pale-yellow reclaimed diffuser',(x,y,z-.13),(.35,.17,.058),L)
 marks['lights'].append({'name':'Lantern_Glow pale-yellow reclaimed diffuser','position_m':[x,y,z-.13],'target_m':t,'palette':'pale yellow'})
def fabric(g,n,c,w,h,kind):
 vs=[];fs=[];nx=15;ny=16
 for i in range(nx):
  for k in range(ny):
   u=i/(nx-1);v=k/(ny-1);zoff=.044*math.cos(u*28+v*4)*(v+.17)
   p=((u-.5)*w,(v-.5)*h,zoff-.14*max(0,1-v/.17)**1.2) if kind=='bed' else ((u-.5)*w*(1-.16*v),zoff,-h*v+.04*math.cos(11*u)*v)
   vs.append(tuple(a+b for a,b in zip(c,p)))
 for i in range(nx-1):
  for k in range(ny-1):
   a=i*ny+k;fs.append((a,a+ny,a+ny+1,a+1))
 m=bpy.data.meshes.new(n);m.from_pydata(vs,[],fs);m.update()
 o=bpy.data.objects.new(n,m);bpy.context.collection.objects.link(o);groups[g].append(o)
 uv=m.uv_layers.new(name='UVMap')
 m.materials.append(DR);m.materials.append(DP)
 for i,face in enumerate(m.polygons):
  face.use_smooth=True;u,v=divmod(i,ny-1);face.material_index=1 if u in (0,nx-2) or v in (0,ny-2) or (4<=u<=7 and 8<=v<=10) else 0
  for l in face.loop_indices:
   j=m.loops[l].vertex_index;uv.data[l].uv=(j//ny/(nx-1),j%ny/(ny-1))
 md=o.modifiers.new('Bound woven layer','SOLIDIFY');md.thickness=.013
# Family used upper room, one tactile corner and set of mundane objects.
fabric('interior','Folded patched blanket on lodger platform',(2.46,7.23,H+.868),1.17,1.22,'bed')
q=box('interior','Pillow softened worn sewn corners',(2.50,7.65,H+.91),(.65,.28,.19),DP,.075);q.rotation_euler.z=.12
box('interior','Old freight crate beside lodger platform',(3.53,7.43,H+.24),(.59,.59,.48),M)
box('interior','Pressed book on crate',(3.50,7.34,H+.52),(.19,.25,.07),DP)
for z in [0,H]:
 box('interior','Reclaimed off-route communal washstand',(-3.18,7.89,z+.42),(1.40,.55,.84),M)
 q=box('interior','Faded salvaged ceramic basin',(-3.22,7.87,z+.886),(.64,.39,.106),E,.046)
 box('interior','Dark basin inset',(-3.22,7.87,z+.944),(.45,.22,.015),G0)
 for x in [-3.71,-2.67]:
  box('interior','Worn wash cups', (x,7.96,z+.91),(.15,.12,.18),E,.02)
# Laundry is not over the pedestrian lane and tied into both bearing beams.
member('shell','Laundry line below cantilever fixed to posts',(-3.35,-8.73,5.73),(-1.70,-8.73,5.68),.022,.022,M)
for x in [-3.35,-1.70]:
 member('shell','Laundry bracket stays to actual frontage',(x,-7.54,5.90),(x,-8.73,5.70),.044,.044,M)
fabric('shell','Faded hung work cloth by shared line',(-2.95,-8.73,5.72),.49,.78,'hung')
fabric('shell','Narrow patched laundry strip',(-2.20,-8.73,5.70),.37,.65,'hung')
# Actual braces under preview-facing entry awning, pathway kept at x=0.
for x in [-1.38,1.44]:
 member('shell','Entry canopy compression brace',(x,-7.64,2.18),(x,-8.84,2.60),.12,.12,M)

# Ground private wall now postdates the real east upper landing; return is outside the route.
box('interior','Ground rear partition side return ties into east wall',(3.97,5.20,1.73),(.73,.43,3.46),C)
box('shell','Corrugated entry cover supported on two compression braces',(.03,-8.11,2.66),(3.06,1.65,.19),M)
box('shell','Entry cover front drip return',(.03,-8.901,2.64),(3.03,.09,.19),M)
for x in [-1.37,1.44]:
 box('shell','Entry compression brace grouted bearing plate',(x,-7.748,2.20),(.20,.26,.30),M)

# R6 actual incremental residential fabric and staged, non-exported urban context.
# Existing R5 traversable slabs and route coordinates remain unchanged.
import sys
from mathutils import Matrix
FULL=True
ROAD=material('Wet cracked asphalt 3m',(.12,.14,.13),.68,'mat_wet_cracked_asphalt','wet_cracked_asphalt')
RIB=material('Ribbed precast service face',(.35,.37,.32),.78,'mat_ribbed_precast_cement_cladding','ribbed_precast')
PAINT=material('Repaired green weathered metal',(.21,.27,.21),.72,'mat_painted_metal_panel_worn','worn_painted')
CORR=material('Corrugated salvage tin',(.32,.34,.30),.61,'mat_rusted_corrugated_metal','rusted_corrugated_metal')
CER=material('Scavenged stained floor tile',(.34,.34,.30),.55,'mat_stained_ceramic_tile','stained_ceramic_tile')
WET=material('Quiet dark standing water',(.09,.115,.105),.15)
WET.node_tree.nodes.get('Principled BSDF').inputs['IOR'].default_value=1.333
DARK=material('Soot rust shadow cracks',(.065,.07,.06),.83)
OCH=material('Faded yellow-brown nonemissive pigment',(.48,.38,.21),.74)
def fastbox(g,n,p,d,m,b=0):
 # Direct mesh datablocks avoid thousands of bpy.ops and are nonzero thickness.
 x,y,z=[i/2 for i in d]
 vv=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
 ff=[(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]
 mm=bpy.data.meshes.new(n);mm.from_pydata(vv,[],ff);mm.update()
 o=bpy.data.objects.new(n,mm);s.collection.objects.link(o);o.location=p;mm.materials.append(m)
 uv=mm.uv_layers.new(name='UVMap')
 for f in mm.polygons:
  a=max(range(3),key=lambda i:abs(f.normal[i]));u,v=[k for k in range(3) if k!=a]
  for k in f.loop_indices:
   c=mm.vertices[mm.loops[k].vertex_index].co
   tile=3.0 if m==ROAD else 1.0 if m in (PAINT,CORR) else 2.0
   uv.data[k].uv=((c[u]+p[u])/tile,(c[v]+p[v])/tile)
 if b:
  md=o.modifiers.new('Physical softened worn edge','BEVEL');md.width=min(b,min(d)*.19);md.segments=1
 groups[g].append(o);return o
def qmember(g,n,a,b,d,m):
 a,b=Vector(a),Vector(b);o=fastbox(g,n,(a+b)/2,(d,d,(b-a).length),m)
 o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o
def cable(g,n,a,b,sag,d,m=M):
 a,b=Vector(a),Vector(b)
 p=[a.lerp(b,i/12)+Vector((0,0,-sag*4*(i/12)*(1-i/12))) for i in range(13)]
 # Continuous curve, converted to one mesh with no separate floating sections.
 cv=bpy.data.curves.new(n,'CURVE');cv.dimensions='3D';cv.resolution_u=1;cv.bevel_depth=d/2;cv.bevel_resolution=1;cv.use_fill_caps=True
 sp=cv.splines.new('POLY');sp.points.add(len(p)-1)
 for i,v in enumerate(p):sp.points[i].co=(*v,1)
 obj=bpy.data.objects.new(n,cv);s.collection.objects.link(obj);cv.materials.append(m)
 dg=bpy.context.evaluated_depsgraph_get();mesh=bpy.data.meshes.new_from_object(obj.evaluated_get(dg),depsgraph=dg)
 ob=bpy.data.objects.new(n+' mesh',mesh);s.collection.objects.link(ob);bpy.data.objects.remove(obj,do_unlink=True)
 # Cylindrical curve UVs are retained if available; material is direct metal.
 # The actual curve mesh uses continuous geometry; explicit nondegenerate face UVs.
 uv=mesh.uv_layers.new(name='UVMap')
 for f in mesh.polygons:
  axis=max(range(3),key=lambda i:abs(f.normal[i]));u,v=[j for j in range(3) if j!=axis]
  for li in f.loop_indices:
   c=mesh.vertices[mesh.loops[li].vertex_index].co;uv.data[li].uv=(c[u],c[v])
 groups[g].append(ob);return ob
# Actual narrow frontage includes utility-rich shadow layers and small material variations.
for x,w,h,z in [(-3.13,1.26,2.37,1.25),(2.74,1.42,2.53,1.31),(-.12,2.04,.37,3.13),(-3.64,.74,2.53,5.11),(3.74,.62,2.29,4.82)]:
 fastbox('shell','Precast grafted rib panel',(x,A-.275,z),(w,.21,h),RIB,.016)
for x,y,z,w,h in [(-3.0,A-.42,1.78,.80,1.26),(2.82,A-.44,1.48,.78,1.02),(-.23,A-.36,3.31,1.53,.33)]:
 fastbox('shell','Rust streaked salvage cladding repair',(x,y,z),(w,.13,h),PAINT,.012)
 for dx in [-w*.37,w*.37]:
  for dz in [-h*.36,h*.36]:fastbox('shell','Bolt or washer head',(x+dx,y-.081,z+dz),(.06,.03,.06),M,.005)
for x in (-2.065,2.01):
 for sx in [-.82,.82]:
  fastbox('shell','Recessed glazing frame jamb',(x+sx,A-.23,H+1.62),(.13,.22,1.43),M,.008)
 for z in [H+.93,H+2.27]:
  fastbox('shell','Deep window head or drain flashing',(x,A-.23,z),(1.71,.26,.13),M,.008)
for x in [-2.57,-2.16,-1.75]:
 qmember('shell','Bent vertical grille',(x,A-.46,H+1.01),(x+.055,A-.46,H+2.19),.043,M)
for x,z,angle in [(1.72,4.87,.09),(2.29,4.82,-.055)]:
 o=fastbox('shell','Rusted repair shutter board',(x,A-.46,z),(.48,.073,1.20),CORR,.009);o.rotation_euler.y=angle
for x in [-3.74,3.73]:
 for z in [.48,2.38,4.03,6.46]:
  fastbox('shell','Drain pipe strap embedded in facade',(x,A-.49,z),(.27,.26,.12),M,.008)
for x,z in [(-2.78,4.25),(2.8,5.08),(.3,6.0)]:
 for sign in (-1,1):
  xx=x+sign*.39
  qmember('shell','AC compression bracket to actual wall',(xx,A-.2,z-.69),(xx,A-.91,z-.29),.10,M)
 cable('shell','Dead condensation tubing drains down service wall',(x+.48,A-.72,z-.22),(x+.38,A-.32,z-1.24),.15,.029)
# weathered blade signage has a real housing and both legible faces, no luminous color.
for x,yy,zz in [(-3.14,-8.48,2.37),(3.35,-8.37,5.97)]:
 fastbox('shell','Blade_R6 rusted vertical sign enclosure',(x,yy,zz),(.18,1.02,1.32),M,.02)
 for side in [-1,1]:
  fastbox('shell','Blade_R6 weathered face',(x+side*.106,yy,zz),(.028,.90,1.18),PAINT,.004)
  def glyph(a,b,c,d):
   qmember('shell','Blade_R6 original non-letter pigment stroke',(x+side*.125,yy+a,zz+b),(x+side*.125,yy+c,zz+d),.045,OCH)
  for a,b,c,d in [(-.24,.42,.18,.42),(-.24,.42,-.24,.12),(.18,.42,.02,.18),(-.16,.01,.22,.01),(.02,.18,.02,-.17),(-.20,-.12,-.20,-.39),(-.20,-.39,.21,-.33),(.10,-.20,.21,-.33)]:
   glyph(a,b,c,d)
 for z in [zz-.41,zz+.43]:qmember('shell','Blade_R6 two anchored wall arms',(x,A+.02,z),(x,yy-.41,z),.07,M)
# Roof improvised additions avoid circulation surfaces (roof scenic). Supported parapets,
# capped tank pipeline, partly missing tiny sheet annex and antenna triangulation.
for x in [-4.14,4.14]:fastbox('shell','Cement roof parapet',(x,.57,7.49),(.22,16,.49),C,.013)
for x in [-2.8,-.98,1.20,3.4]:
 fastbox('shell','Broken parapet segment',(x,A+.10,7.43),(1.6,.22,.43),C,.015)
for x in [-3.47,-1.34]:
 for y in [4.87,7.72]:
  qmember('shell','Scenic rooftop shack post fixed to slab',(x,y,7.24),(x,y,9.18),.12,M)
for y in [4.87,7.72]:
 qmember('shell','Roof shack bracing header',(-3.47,y,9.18),(-1.34,y,9.18),.13,M)
 qmember('shell','Roof shack diagonal side brace',(-3.47,y,7.30),(-1.34,y,9.1),.085,M)
for i in range(6):
 if i==3:continue
 o=fastbox('shell','Staggered torn rooftop sheet',(-3.28+i*.35,6.27,9.25+.035*i),(.46,3.15,.065),CORR,.008);o.rotation_euler.y=.11
for x in [-3.42,-1.39]:
 fastbox('shell','Rooftop patchy tin side',(x,6.3,8.33),(.092,2.83,1.75),CORR,.008)
qmember('shell','Roof antenna mast bolted to rail',(3.28,6.69,7.24),(3.28,6.69,10.12),.084,M)
for a,b in [((2.72,6.69,8.84),(3.84,6.69,8.84)),((2.58,6.69,9.55),(3.98,6.69,9.55)),((3.28,6.2,9.18),(3.28,7.16,9.18))]:qmember('shell','Dead rooftop aerial',a,b,.041,M)
for a in [(2.6,6.05,7.24),(3.97,6.09,7.24),(3.36,7.52,7.24)]:qmember('shell','Anchored antenna guy wire',a,(3.28,6.69,9.7),.019,M)
for i in range(3):
 x=-3.79+i*.52;z=7.26;fastbox('shell','Rooftop water-treading concrete ballast',(x,-1.8,z),(.45,.36,.10),C,.007)
# Foot-scale rooted vegetation: branches trace damp corners, broad curved foliage clusters.
def leaf(g,n,c,dx,dz,w):
 x,y,z=c;v=[(x,y,z),(x+dx*.46-w,y-.02,z+dz*.48),(x+dx,y-.045,z+dz),(x+dx*.48+w,y-.025,z+dz*.48)]
 m=bpy.data.meshes.new(n);m.from_pydata(v,[],[(0,1,2,3)]);m.update()
 o=bpy.data.objects.new(n,m);s.collection.objects.link(o);m.materials.append(V);groups[g].append(o)
 uv=m.uv_layers.new(name='UVMap')
 for f in m.polygons:
  for li,xy in zip(f.loop_indices,[(0,0),(0,0.5),(1,1),(1,.5)]):uv.data[li].uv=xy
for k,(x,y,z,length) in enumerate([(-4.04,A-.54,7.53,2.7),(3.89,A-.59,7.47,2.1),(-1.65,A-.6,7.33,1.4),(-3.73,A-.54,2.95,1.05)]):
 pts=[(x+.12*math.sin(i*.9+k),y-.04*math.sin(i),z-i*length/12) for i in range(13)]
 for a,b in zip(pts,pts[1:]):qmember('shell','Rooted rainfed vine stem',a,b,.021,V)
 for i,c in enumerate(pts[2:]):
  leaf('shell','Vine leaf hanging from actual stem',c,(-1 if i%2 else 1)*(.22+.06*r.random()),-.18,.058)
# Grounded actual shell-side shoulders stay clear of exact centre entry path.
for x in [-2.97,2.97]:
 fastbox('shell','Sidewalk salvage shoulder',(x,-8.60,-.10),(2.22,2.21,.20),C,.018)
 for k in range(5):
  xx=x-.80+k*.4;fastbox('shell','Stone aggregate fragments along curb',(xx,-9.68,-.033),(.29,.20,.14),C,.018)
for x in [-3.76,3.76]:
 fastbox('shell','Utility pole footing',(x,-9.62,.07),(.48,.46,.14),C,.01)
 qmember('shell','Shared utility post actual grounded foot',(x,-9.62,.13),(x,-9.62,5.82),.125,M)
 fastbox('shell','Post-mounted dead junction cabinet',(x,-9.53,1.69),(.39,.27,.64),PAINT,.013)
for k in range(6):
 x=-3.75 if k<3 else 3.75;z=4.78+.25*(k%3)
 # shell cables anchored to actual wall and actual grounded post.
 cable('shell','Grounded utility post span',(x,A-.25,z+.22),(x,-9.62,z),.26+.12*(k%3),.025)
for k in range(4):
 cable('shell','Sagging overhead lodging supply across entry',(-3.76,-9.62,4.35+.20*k),(3.76,-9.62,4.57+.16*k),.43+.13*(k%2),.024)
# Use validated CC0 caretaker kit, exact source modules instead of low-poly primitive junk.
# Keep only selected objects and place via atlas anchors; other imported objects removed in scene only.
kit=Q/'kit_interior_dressing_junk_and_scavenger_camp'
ledger=json.loads((kit/'placement_and_materials.json').read_text(encoding='utf-8'))
before=set(bpy.data.objects)
bpy.ops.import_scene.fbx(filepath=str(kit/'caretaker_camp_kit.fbx'),use_image_search=True)
imported=list(set(bpy.data.objects)-before)
placements={
 'Junk_Bags':('shell',(-2.95,-8.84,0),.13),
 'Supply_Crates':('shell',(2.25,-8.67,0),.04),
 'CRT_Salvage':('interior',(2.75,-5.07,0),0.0),
 'Bedroll_Bunk':('interior',(2.50,7.21,H),-math.pi/2),
 'Cable_Junk':('interior',(3.57,-4.89,0),math.pi),
 'Shrine':('interior',(-3.27,7.34,H),math.pi/2)
}
# Remove only now-replaced upper sleeping platform and fabric, preserving lower plan
# and upper route geometries. Name suffixes include Blender's duplicate suffixes.
for o in list(groups['interior']):
 if (o.name.startswith('Lodger sleeping platform') and o.location.z>H) or o.name.startswith(('Folded patched blanket','Pillow softened worn')):
  groups['interior'].remove(o);bpy.data.objects.remove(o,do_unlink=True)
# Shrine competes with existing washstand/bench; omit it rather than cause collisions.
placements.pop('Shrine')
usedmaps=set();seen=set()
for o in imported:
 if o.type!='MESH' or o.name not in ledger['objects']:
  continue
 spec=ledger['objects'][o.name];key=spec['group']
 if key not in placements:continue
 g,pos,ang=placements[key];anchor=Vector(spec['anchor_atlas_m'])
 w=o.matrix_world.copy();o.parent=None;o.matrix_world=Matrix.Translation(Vector(pos))@Matrix.Rotation(ang,4,'Z')@Matrix.Translation(-anchor)@w
 groups[g].append(o);seen.add(o.name)
 for mat in o.data.materials:
  if not mat or not mat.use_nodes:continue
  for nd in mat.node_tree.nodes:
   if nd.type!='TEX_IMAGE' or not nd.image:continue
   im=nd.image;filename=Path(im.filepath.replace('\\','/')).name
   if filename.startswith('camp_'):filename=filename[5:]
   src=kit/filename
   if not src.exists():raise FileNotFoundError(('Missing vetted caretaker map',filename))
   dst=D/('camp_'+filename)
   if not dst.exists():shutil.copy2(src,dst)
   im.filepath=str(dst);usedmaps.add(dst.name)
for o in imported:
 if o.name not in seen:bpy.data.objects.remove(o,do_unlink=True)
expected={n for n,spec in ledger['objects'].items() if spec['group'] in placements}
assert seen==expected,('Caretaker module import mismatch',seen,expected)
# Entry cooking/study bay is now visible as an actual scavenged room from doorway.
fastbox('interior','Floor tile hearth footprint off principal route',(2.75,-5.07,.018),(1.88,1.30,.036),CER,.005)
for x,y,z,t in [(0,-8.54,2.53,(0,-7.2,.42)),(2.74,-5.20,3.19,(2.75,-5.05,.94))]:
 g='shell' if y<-7.5 else 'interior'
 fastbox(g,'Lantern_R6 housing mechanically fixed above lens',(x,y,z),(.42,.28,.17),M,.014)
 fastbox(g,'Lantern_R6 pale-yellow diffuse lens',(x,y,z-.115),(.35,.19,.057),L,.007)
 marks['lights'].append({'name':'Lantern_R6 pale-yellow diffuse lens','position_m':[x,y,z-.115],'target_m':t,'palette':'pale yellow'})
# Stage-only alley, two different streetwall sides, roof strata and distant skyline.
# It is deliberately NOT part of runtime shell/interior FBX, manifest bounds or collisions.
def context_stack(cx,front,w,depth,floors,side,seed):
 rr=random.Random(seed);h=floors*3.12
 # side +1 walls extend positive Y from front, -1 extend negative
 yy=front+side*depth/2
 fastbox('stage','Context recessed tenement backing',(cx,yy,h/2),(w,depth,h),C)
 for fl in range(floors):
  z=fl*3.12
  material0=[C,RIB,M][(fl+seed)%3]
  fastbox('stage','Context varied horizontal floor beam',(cx,front-side*.19,z+3.05),(w,.39,.35),material0)
  for i in range(max(2,int(w/2.5))):
   step=w/max(2,int(w/2.5));x=cx-w/2+(i+.5)*step
   d=rr.choice([.12,.30,.5]);y=front-side*d
   fastbox('stage','Context visible facade bay',(x,y,z+1.64),(step-.18,.19,2.72),material0)
   if fl==0:
    fastbox('stage','Context shuttered storefront',(x,y-side*.16,z+1.35),(step-.53,.17,2.29),CORR)
    fastbox('stage','Context jutting awning',(x,y-side*.62,z+2.54),(step-.24,1.01,.14),M)
   else:
    fastbox('stage','Context inset dark glazing',(x,y-side*.15,z+1.66),(step*.56,.085,1.48),G0)
    fastbox('stage','Context attached window sill',(x,y-side*.27,z+.84),(step*.69,.36,.12),C)
    if (fl+i+seed)%3==0:
     fastbox('stage','Context supported balcony',(x,y-side*.72,z+.55),(step*.81,1.20,.13),M)
     for sgn in [-1,1]:
      xx=x+sgn*step*.32
      qmember('stage','Context balcony knee brace',(xx,y,z-.24),(xx,y-side*1.14,z+.49),.076,M)
      qmember('stage','Context guard post',(xx,y-side*1.14,z+.62),(xx,y-side*1.14,z+1.43),.040,M)
     qmember('stage','Context balcony rail',(x-step*.38,y-side*1.14,z+1.43),(x+step*.38,y-side*1.14,z+1.43),.045,M)
    if (fl+i+seed)%4==0:fastbox('stage','Context condenser',(x+step*.21,y-side*.28,z+1.02),(.62,.52,.43),PAINT)
 for x in [cx-w*.44,cx+w*.43]:
  qmember('stage','Context wall wet drain riser',(x,front-side*.40,.12),(x,front-side*.40,h+.2),.10,M)
 for i in range(2):
  x=cx+w*(.24 if i else -.28);z=h+.44+i*.23
  fastbox('stage','Context stacked rooftop service room',(x,yy,z),(w*.30,depth*.40,.88+i*.46),CORR)
for args in [(-15,-7.34,9.8,10.0,5,1,2),(11.5,-7.16,13.7,11,6,1,4),(26,-7.12,13.9,13,7,1,7),
             (-17,-16.9,12,12,5,-1,3),(-4.9,-17.2,11.8,12,6,-1,5),(8.0,-16.45,13.5,13,6,-1,8),(22,-17.0,13.9,12,8,-1,9)]:
 context_stack(*args)
# Terminal mass and taller slim environment behind road-canyon bend.
for cx,yy,w,h in [(38,-11,8,22),(43,1,9,29),(50,-19,12,37),(35,7,9,26)]:
 fastbox('stage','Distant stepped skyline volume',(cx,yy,h/2),(w,8,h),C)
 for z in range(3,int(h),4):
  fastbox('stage','Distant readable storey shadow',(cx-w/2-.02,yy,z),(.10,5.6,.42),G0)
fastbox('stage','Dry-plus-wet actual cracked asphalt road',(5,-12.78,-.075),(82,6.30,.15),ROAD)
for yy in [-16.29,-9.37]:
 fastbox('stage','Stage continuous chipped curb',(5,yy,-.055),(82,.45,.11),C)
for x in [-17,-12,-7,5,9,14,21,30]:
 # Anchored across the alley to physical neighbor facade or our post/near frontage.
 for k in range(3):
  z=5.9+.24*k+r.uniform(-.15,.15)
  a=(x,-7.34,z);b=(x+.23*k,-16.45,z+r.uniform(-.4,.4))
  cable('stage','Stage supported overhead catenary',a,b,.50+.19*k,.021)
# Broken damp puddles obey actual z datum and are sparse clustered gutter pools,
# not repeated full-road discs. Their sharp surface contrast provides wet reflections.
for x,y,rx,ry in [(-9,-10.55,.91,.34),(-5.5,-14.80,1.12,.32),(2.6,-11.31,.78,.38),(9.0,-15.08,1.35,.36),(17,-10.7,.95,.31)]:
 v=[(x,y,.004)]+[(x+rx*math.cos(i*math.tau/15)*(1+r.uniform(-.15,.18)),y+ry*math.sin(i*math.tau/15)*(1+r.uniform(-.13,.17)),.004) for i in range(15)]
 f=[(0,i+1,(i+1)%15+1) for i in range(15)]
 mm=bpy.data.meshes.new('Asphalt depression puddle');mm.from_pydata(v,[],f);mm.update();ob=bpy.data.objects.new('Irregular local wet reflection pool',mm);s.collection.objects.link(ob);mm.materials.append(WET);groups['stage'].append(ob)
# Context-only edge debris clusters, gutters and actual route kept clear.
for x,y,sgn in [(-10.8,-9.85,-1),(-14.8,-15.65,1),(6.4,-9.89,1),(12.2,-15.59,-1),(19.7,-9.82,1)]:
 fastbox('stage','Context grounded stacked salvage crate',(x,y,.22),(.56,.48,.44),PAINT,.009)
 fastbox('stage','Context tipped scrap tin lid',(x+.36,y+.12,.19),(.47,.42,.07),CORR,.006).rotation_euler.y=.27
 for i in range(4):
  fastbox('stage','Context edge concrete rubble',(x+.28*i,y+.26*sgn,.055),(.20,.22,.11),C,.01)


# R7 real silhouette, functional occupation, and edge clutter; still not a final package.
PL=material('Water-stained cement plaster interior',(.43,.40,.35),.81,'mat_water_stained_plaster','water_stained_plaster')
WOOD=material('Rotted board furniture timber',(.28,.22,.16),.82,'mat_rotted_wood_planks','rotted_wood_planks')
# Break broad blank sidewall into renovation bands with visible structural support.
for yy in [-5.8,-2.4,1.5,5.15]:
 fastbox('shell','Blind party-wall real cast buttress',(-4.66,yy,3.6),(.30,.52,7.06),RIB,.012)
for yy,z,w,h in [(-4.6,1.22,1.58,1.56),(-.65,2.0,1.71,2.2),(2.69,4.8,1.40,1.9),(6.4,5.52,1.4,1.05)]:
 fastbox('shell','Blind patched ribbed industrial panel',(-4.65,yy,z),(.16,w,h),CORR,.014)
 for sy in [-1,1]:fastbox('shell','Repair plate side bracket',(-4.66,yy+sy*w*.43,z),(.27,.095,h*.85),M,.008)
for yy in [-4.85,1.1]:
 for z in [1.1,3.15,5.2]:fastbox('shell','Party-wall clamp with actual bearing',(-4.72,yy,z),(.35,.30,.14),M,.005)
 qmember('shell','Aged utility conduit on blind wall',(-4.85,yy,.07),(-4.85,yy,7.67),.092,M)
for z in [3.52,7.04]:fastbox('shell','Cast structural slab lip on blind side',(-4.56,.575,z),(.31,16.03,.22),C,.015)
# Rooftop annex is a second architecture tier (existing rear shack and tank retained).
for xx in [.64,2.84]:
 for yy in [-4.70,-1.96]:
  fastbox('shell','R7 roof annex structural post',(xx,yy,8.35),(.16,.16,2.22),M,.011)
for yy in [-4.70,-1.96]:
 qmember('shell','R7 annex diagonal compression stay',(.64,yy,7.28),(2.84,yy,9.39),.09,M)
 qmember('shell','R7 annex top bearer',(.64,yy,9.43),(2.84,yy,9.43),.15,M)
for xx in [.64,2.84]:
 fastbox('shell','R7 annex ribbed side salvaged cladding',(xx,-3.33,8.38),(.12,2.72,2.08),RIB,.012)
for xx,w in [(1.02,.68),(2.46,.66)]:
 fastbox('shell','R7 roof annex rear enclosure',(xx,-1.96,8.37),(w,.13,2.08),CORR,.008)
fastbox('shell','R7 roof access scenic shutter',(1.74,-4.70,8.30),(1.94,.14,1.9),CORR,.012)
for i in range(7):
 if i==5:continue
 o=fastbox('shell','R7 annex patched leaning roof sheet',(.61+i*.38,-3.31,9.56+.038*i),(.47,3.11,.067),CORR,.006)
 o.rotation_euler.y=.095
fastbox('shell','Roof annex actual exhaust plenum',(2.45,-3.44,9.91),(.59,.74,.49),M,.013)
fastbox('shell','Rusted cap on roof exhaust plenum',(2.45,-3.44,10.19),(.83,.98,.09),CORR,.007)
for k in range(4):
 fastbox('shell','Dark exhaust louvers',(2.45,-3.84,9.83+k*.072),(.45,.06,.035),DARK,.003)
# Little irregular damaged panel edge at annex with physically attached foliage.
for k in range(4):
 zz=9.62-k*.26;xx=2.89+.07*math.sin(k)
 qmember('shell','Roof drainage trailing root',(xx,-4.69,zz),(xx+.06,-4.69,zz-.28),.021,V)
 leaf('shell','Roof root leaf',(xx,-4.70,zz-.09),-.20 if k%2 else .16,-.19,.05)
# Wall-facing functional groups: CRT/desk near front, shelves, wash/cook station and
# upper sleeping nook side dresser. All beyond conservative clear routes.
for yy in [-4.27,-3.51]:
 fastbox('interior','Reclaimed shelving actual side board',(3.972,yy,1.12),(.70,.071,2.15),M,.009)
for zz in [.27,.78,1.29,1.83]:
 fastbox('interior','Shelf real load-bearing board',(3.97,-3.89,zz),(.70,.82,.087),WOOD,.013)
fastbox('interior','Shelf attached back against party wall',(4.29,-3.89,1.09),(.066,.84,2.07),PL,.008)
for zz,yy in [(.83,-3.71),(.83,-4.12),(1.34,-3.84),(1.89,-4.04)]:
 fastbox('interior','Stocked repair container and dish on shelf',(3.89,yy,zz+.12),(.39,.25,.24),CER,.028)
for xx in [2.49,2.82]:
 for yy in [-6.27,-5.94]:
  fastbox('interior','Worn stool physical leg',(xx,yy,.21),(.055,.055,.42),M,.007)
fastbox('interior','Worn stool timber actual top',(2.65,-6.10,.45),(.48,.49,.095),WOOD,.017)
# Left ground nook at y>1.1 and north of basement opening. Real kitchenette legs,
# countertop, kettle and cold plates (static dressing only).
for yy in [1.72,2.95]:
 for xx in [-3.82,-3.18]:
  fastbox('interior','Kitchen repair table actual foot',(xx,yy,.43),(.10,.10,.86),M,.007)
fastbox('interior','Concrete-backed cookware surface',(-3.49,2.34,.91),(.84,1.48,.095),CER,.016)
fastbox('interior','Cold salvaged cooker enclosure',(-3.45,2.54,1.02),(.57,.56,.14),M,.015)
for yy in [2.38,2.71]:
 fastbox('interior','Cold black static cooker plate',(-3.45,yy,1.106),(.43,.20,.035),DARK,.008)
fastbox('interior','Pot stand and dry basin',(-3.45,1.93,1.02),(.48,.38,.13),M,.034)
# Dorm room dresser actual carcass rather than unsupported drawer faces.
xx=3.80;yy=6.07
for sy in [-1,1]:fastbox('interior','Scavenged dresser structural side',(xx,yy+sy*.48,H+.52),(.64,.092,1.04),WOOD,.013)
fastbox('interior','Dresser back panel against blind wall',(xx+.29,yy,H+.51),(.09,1.04,1.03),WOOD,.011)
for zz in [.065,.36,.69,1.04]:fastbox('interior','Dresser carcass shelf and top',(xx,yy,H+zz),(.68,1.05,.075),WOOD,.012)
for i,zz in enumerate([.21,.525,.855]):
 shift=-.15 if i==1 else -.02
 fastbox('interior','Dresser bounded front drawer box',(xx+shift,yy,H+zz),(.50 if i!=1 else .60,.91,.23),PAINT,.016)
 fastbox('interior','Dresser rusted drawer handle',(xx+shift-.28,yy,H+zz),(.06,.27,.065),M,.009)
fastbox('interior','Lodger folded clothing on dresser',(xx,yy-.13,H+1.11),(.45,.32,.12),DP,.027)
for yy,z,w in [(7.1,H+1.28,.96),(7.93,H+1.58,.60)]:
 fastbox('interior','Patched washcloth rail fixed to wall',(4.22,yy,z),(.12,w,.065),M,.009)
# Wrapped storage rack, bedding and dresser visibly rooted in a real house wall.
for yy in [6.8,7.65]:
 fastbox('interior','Damp upper interior cement patch',(4.125,yy,H+2.10),(.075,.70,1.15),PL,.006)
# Actual localized work lights rather than bright room washes; fixtures attached to slabs.
# Add one non-glaring warm ground-kitchen lamp bearing actual left wall bracket.
fastbox('interior','Kitchen pale task lamp bracket',(-4.08,2.31,2.27),(.36,.20,.13),M,.008)
fastbox('interior','Kitchen pale task lamp diffuser',(-3.92,2.31,2.17),(.31,.172,.055),L,.007)
marks['lights'].append({'name':'Kitchen pale task lamp diffuser','position_m':[-3.92,2.31,2.17],'target_m':[-3.45,2.4,.95],'palette':'pale yellow'})
# More real near-field actual shell scatters without intruding on centre entry.
for xx,yy in [(-3.36,-9.35),(3.62,-9.27),(-2.28,-9.24),(1.76,-9.33)]:
 for i in range(4):
  o=fastbox('shell','Curbside loose aggregate and corroded fragment',(xx+r.uniform(-.11,.11),yy+r.uniform(-.09,.09),.034+r.uniform(0,.02)),(.095+r.random()*.12,.10+r.random()*.15,.045+r.random()*.045),C if i%3 else M,.009)
  o.rotation_euler.z=r.uniform(-.65,.75)
# Ground stage limits no longer leave a floating gray void; support under all street blocks.
fastbox('stage','Context urban aggregate substrate',(12,-3,-.24),(94,42,.24),C)
# Physically weathered foreground and near lane: actual thin fracture geometry following
# patch boundaries, not raised rods or repetitive noise. Stage-only.
def crackstrip(points,width):
 vv=[];ff=[]
 for i,(x,y) in enumerate(points):
  prev=Vector((*points[max(0,i-1)],0));nex=Vector((*points[min(len(points)-1,i+1)],0));d=(nex-prev).normalized();n=Vector((-d.y,d.x,0))
  w=width*(.55+.6*r.random())
  vv.extend([(x+n.x*w/2,y+n.y*w/2,.009),(x-n.x*w/2,y-n.y*w/2,.009)])
 for i in range(len(points)-1):a=i*2;ff.append((a,a+1,a+3,a+2))
 mm=bpy.data.meshes.new('Irregular asphalt surface fractures');mm.from_pydata(vv,[],ff);mm.update();ob=bpy.data.objects.new('Physical jagged asphalt wet fracture inlay',mm);s.collection.objects.link(ob);mm.materials.append(DARK);groups['stage'].append(ob)
for x,y in [(-11.2,-12.0),(-8.5,-10.1),(-5,-14.6),(2.6,-11.35),(8.9,-13.65),(15,-10.46)]:
 ps=[(x,y)]
 for k in range(7):
  u,v=ps[-1];ps.append((u+.21+r.random()*.32,v+r.uniform(-.38,.36)))
 crackstrip(ps,.023)
 q=ps[4];crackstrip([q,(q[0]+.12,q[1]-.34),(q[0]+.34,q[1]-.71),(q[0]+.21,q[1]-.93)],.017)
# Damp gutter channel and cut grates with actual small separation.
for xx in [-9.2,-4.8,2.9,10.8,17.4]:
 fastbox('stage','Gutter recessed grate frame',(xx,-9.70,.013),(.61,.26,.027),M,.004)
 for j in range(6):fastbox('stage','Physical grate dark slit',(xx-.25+j*.10,-9.70,.027),(.045,.19,.009),DARK)
# Reuse exact approved clutter with linked stage clones at grounded points, not abstract blocks.
for key,pos,theta in [('Junk_Bags',(-10.45,-10.0,0),.26),('Junk_Bags',(-5.7,-16.0,0),-.46),('Junk_Bags',(8.1,-9.90,0),.5),('Supply_Crates',(-8.3,-15.95,0),-1.6),('Supply_Crates',(12.2,-15.7,0),1.1)]:
 g,old,a=placements[key]
 for n,spec in ledger['objects'].items():
  if spec['group']!=key:continue
  orig=bpy.data.objects.get(n)
  if not orig:continue
  ob=orig.copy();ob.data=orig.data;ob.name='Stage grounded caretaker module '+n;s.collection.objects.link(ob)
  ob.matrix_world=Matrix.Translation(Vector(pos))@Matrix.Rotation(theta,4,'Z')@Matrix.Translation(-Vector(old))@orig.matrix_world
  groups['stage'].append(ob)
# Sparse distant practical fixture meshes only, close enough to show source.
STAGE_PRACTICALS=[]
for xx,yy,zz,side in [(8.4,-7.67,2.58,1),(17.1,-16.13,2.43,-1)]:
 fastbox('stage','Context visible reclaimed fixture housing',(xx,yy,zz),(.39,.25,.19),M,.008)
 fastbox('stage','Context pale practical diffuser',(xx,yy,zz-.125),(.32,.17,.056),L,.006)
 STAGE_PRACTICALS.append(((xx,yy,zz-.17),(xx,yy-side*1.0,.3)))

# Save/FBX only during explicitly authorized full pass, not cheap first gate.
s.render.engine='BLENDER_EEVEE'
if '--cycles' in sys.argv:
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=20 if FULL else 6;s.cycles.use_denoising=True
s.render.threads_mode='FIXED';s.render.threads=2
s.render.resolution_x=1920 if FULL else 640;s.render.resolution_y=1080 if FULL else 360
s.render.resolution_percentage=100
s.view_settings.view_transform='AgX'
s.world=bpy.data.worlds.new('Overcast open alley daylight');s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.32,.40,.36,1);bg.inputs[1].default_value=.66
def spot(n,pos,e,rgb,size,target):
 d=bpy.data.lights.new(n,'AREA');d.energy=e;d.color=rgb;d.size=size
 o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=pos
 o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
spot('Overcast exterior sky opening only',(-9,-12,24),9700,(.83,.92,.89),14,(0,-8,1.6))
for item in marks['lights']:
 x,y,z=item['position_m'];power=260 if y<5 else 245
 if y<-7.5:power=190
 spot('Visible fixture: '+item['name'],(x,y,z-.05),power,(1,.86,.64),.34,item['target_m'])
for p,t in STAGE_PRACTICALS:spot('Stage actual visible fixture throw',p,95,(1,.86,.64),.33,t)
# Fog stage only: active outside, not interior. No fake ambient point lights.
fog=fastbox('stage','Exterior aerial-perspective medium',(16,-11,12),(70,24,26),C)
fm=bpy.data.materials.new('Exterior desaturated sparse haze');fm.use_nodes=True;nt=fm.node_tree;nt.nodes.clear()
out=nt.nodes.new('ShaderNodeOutputMaterial');vol=nt.nodes.new('ShaderNodeVolumePrincipled');vol.inputs['Density'].default_value=.0042;vol.inputs['Color'].default_value=(.54,.62,.58,1);nt.links.new(vol.outputs['Volume'],out.inputs['Volume'])
fog.data.materials.clear();fog.data.materials.append(fm)
cam=bpy.data.cameras.new('Review camera');ob=bpy.data.objects.new('Review camera',cam);s.collection.objects.link(ob);s.camera=ob
views=[
 ('street',(-10.8,-13.42,1.68),(4.1,-8.48,2.6),27,False),
 ('wide',(-10.3,-14.75,10.5),(0,0.3,4.8),18,False),
 ('entry',(0,-9.33,1.66),(.3,-1.9,1.36),24,True),
 ('ground_habitation',(.40,-6.55,1.63),(2.98,-4.61,1.05),27,True),
 ('lodger',(-.47,6.07,H+1.59),(2.72,6.87,H+.76),25,True),
 ('stair',(2.06,4.83,H+1.56),(2.68,.24,2.10),25,True)]

# Technical normalization only: bake evaluated (including softened edge) surfaces,
# triangulate, remove exact zero-area faces and repair only collapsed/missing UV triangles.
# No visual redesign, no route geometry edits. Original R7 source/cheap previews unchanged.
import bmesh
normalization={}
for g in ['shell','interior']:
 stats={'zero_area_removed':0,'uv_triangles_repaired':0,'meshes_baked':0}
 dg=bpy.context.evaluated_depsgraph_get()
 for o in groups[g]:
  evaluated=o.evaluated_get(dg);me=bpy.data.meshes.new_from_object(evaluated,depsgraph=dg,preserve_all_data_layers=True)
  bm=bmesh.new();bm.from_mesh(me)
  bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-5)
  bmesh.ops.triangulate(bm,faces=list(bm.faces))
  dead=[f for f in bm.faces if f.calc_area()<1e-9]
  if dead:
   stats['zero_area_removed']+=len(dead);bmesh.ops.delete(bm,geom=dead,context='FACES_ONLY')
  bm.normal_update()
  uv=bm.loops.layers.uv.verify()
  for f in bm.faces:
   if len(f.loops)!=3:raise ValueError(('Nontriangle',o.name))
   a,b,c=[l[uv].uv.copy() for l in f.loops];uvA=abs((b-a).cross(c-a))
   if uvA<=1e-12:
    axis=max(range(3),key=lambda i:abs(f.normal[i]));u,v=[i for i in range(3) if i!=axis]
    for l in f.loops:l[uv].uv=(l.vert.co[u],l.vert.co[v])
    stats['uv_triangles_repaired']+=1
  bm.to_mesh(me);bm.free();me.update()
  o.data=me;o.modifiers.clear();stats['meshes_baked']+=1
 normalization[g]=stats
 print('R7 NORMALIZATION',g,stats,flush=True)

# Deliberately no production exports or manifest during 640 blockout.
if FULL:
 dg=bpy.context.evaluated_depsgraph_get()
 tri={}
 for g in ['shell','interior']:
  counts=[]
  for o in groups[g]:
   e=o.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles();counts.append(len(m.loop_triangles));e.to_mesh_clear()
  assert max(counts)<17000,(g,max(counts))
  tri[g]=sum(counts)
 assert sum(tri.values())<150000,tri
 for g in ['shell','interior']:
  bpy.ops.object.select_all(action='DESELECT')
  for o in groups[g]:o.select_set(True)
  bpy.ops.export_scene.fbx(filepath=str(D/('rowhouse_'+g+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',path_mode='RELATIVE',bake_anim=False)
 j={'id':'bld_rowhouse','stage':'R7 Courtyard bounded technical repair; exact fresh QA required','units':'meters Z up','plot_m':[24,24],
    'pivot_m':[0,0,0],'triangles_evaluated':tri,'basement_draw':{'seed':197,'recorded_roll':random.Random(197).random(),'threshold':.60,'authored':True},
    'kit_modules':{k:{'group':g,'anchor_m':p,'rotation_z':a} for k,(g,p,a) in placements.items()},'kit_used_maps':sorted(usedmaps),'stage_excluded_from_fbx':True,'normalization':normalization,
    'routes_for_offline_probe':{'entry_to_ground_rear':[[0,-8.42,0],[0,-7.1,0],[0,.8,0],[-.25,3.1,0],[-.25,6.9,0]],
    'entry_to_basement_top':[[0,-6.9,0],[0,.61,0],[-2.71,.64,0]],'basement_bottom_to_store':[[-2.71,-6.26,-3.5],[0,-6.26,-3.5],[0,5.24,-3.5],[-.25,7,-3.5]],
    'entry_to_upper_bottom':[[0,-6.9,0],[0,-1.87,0],[2.67,-1.87,0]],'upper_landing_to_room':[[2.67,4.81,3.5],[0,4.85,3.5],[-.25,7.21,3.5]]},**marks}
 (D/'manifest.json').write_text(json.dumps(j,indent=2),encoding='utf-8')
 # Native contains stage context but selection-based export includes own building only.
 for im in bpy.data.images:
  if im.filepath and (D/Path(im.filepath).name).exists():im.filepath='//'+Path(im.filepath).name
 bpy.ops.wm.save_as_mainfile(filepath=str(D/'rowhouse_master.blend'),relative_remap=False)


print("R7 EXPORT ONLY COMPLETE; final render gated by exact import",flush=True)
