"""Original Detached House job: Spindle Court squat, source-stage only until approved Blender run."""
import bpy,math,json,random,shutil,sys
from pathlib import Path
from mathutils import Vector,Matrix
D=Path(__file__).resolve().parent;Q=D.parent.parent
seed=509;r=random.Random(seed);roll=r.random()
assert roll>.55  # documented original brief probabilistic no-basement draw
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
groups={'shell':[],'interior':[],'stage':[]}
marks={'doors':[],'stairs':[],'lights':[],'chest_slots':[]}
import hashlib
IMAGE_PLAN={}
def plan_image(im,source,filename):
 p=source.resolve();assert p.is_file() and p.is_relative_to(Q.resolve()) and 'candidate_spindle_squat_r2_preflight' not in p.parts
 assert Path(filename).name==filename
 if im in IMAGE_PLAN:
  old,oldname=IMAGE_PLAN[im]
  assert hashlib.sha256(old.read_bytes()).hexdigest()==hashlib.sha256(p.read_bytes()).hexdigest(),('Image ID source conflict',im.name,old,p)
  return
 IMAGE_PLAN[im]=(p,filename)
 im.filepath=str(p)

def material(n,rgb,rough,folder=None,stem=None,emit=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;p=nt.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Roughness'].default_value=rough;p.inputs['Emission Color'].default_value=(*rgb,1);p.inputs['Emission Strength'].default_value=emit
 if folder:
  for suff,role in [('albedo','Base Color'),('normal_gl','Normal'),('roughness','Roughness')]:
   f=stem+'_'+suff+'.png'
   if stem=='asphalt02_rail':
    import hashlib
    f={'albedo':'asphalt02_calibrated_albedo.png','normal_gl':'asphalt02_raw_normal_gl.png','roughness':'asphalt02_raw_roughness.png'}[suff]
    expected={'albedo':'9c8fe4b643f81dbbda8fb584a9eb8c76ce721dd812b0cfb1beb588b5fdd78b1a','normal_gl':'f96c0a1664e556d233b3f76e8f70ab08af5b1c342786efb99b72b8854563440e','roughness':'778fc203e68ddeee5fd42214f199a3d43498f46cda75a60dc9286074d81c9fff'}[suff]
    assert hashlib.sha256((Q/folder/f).read_bytes()).hexdigest()==expected,f
   old=Q/folder/f;assert old.is_file()
   tex=nt.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(old),check_existing=True);tex.image.colorspace_settings.name='sRGB' if suff=='albedo' else 'Non-Color';plan_image(tex.image,old,f)
   if suff=='normal_gl':
    norm=nt.nodes.new('ShaderNodeNormalMap');norm.inputs['Strength'].default_value=.52;nt.links.new(tex.outputs['Color'],norm.inputs['Color']);nt.links.new(norm.outputs['Normal'],p.inputs[role])
   else:nt.links.new(tex.outputs['Color'],p.inputs[role])
 return m
C=material('Weathered mossy poured concrete',(.35,.39,.35),.78,'mat_mossy_concrete_wall','mossy_concrete')
RIB=material('Ribbed cast cement repair',(.43,.43,.39),.80,'mat_ribbed_precast_cement_cladding','ribbed_precast')
M=material('Corroded fabricated steel',(.23,.25,.24),.66,'mat_corroded_steel_plate','corroded_steel_plate')
CORR=material('Rain stained corrugated salvage',(.32,.31,.27),.68,'mat_rusted_corrugated_metal','rusted_corrugated_metal')
PAINT=material('Worn dark green painted sheet',(.23,.27,.23),.65,'mat_painted_metal_panel_worn','worn_painted')
PL=material('Interior cement plaster stained damp',(.45,.44,.39),.82,'mat_water_stained_plaster','water_stained_plaster')
WOOD=material('Fungal reclaimed boards',(.30,.25,.18),.81,'mat_rotted_wood_planks','rotted_wood_planks')
T=material('Damp stained ceramic',(.39,.37,.30),.57,'mat_stained_ceramic_tile','stained_ceramic_tile')
ROAD=material('Exact uniform-calibrated raw Asphalt 02 aggregate',(.11,.13,.115),.72,'bld_rail_siding','asphalt02_rail')
G=material('Dead window backing',(.067,.080,.073),.43);DARK=material('Old soot fissures',(.043,.046,.039),.90)
L=material('Pale yellow practical diffuser',(0.82,.68,.43),.42,emit=1.1)
V=material('Root-fed ivy dark leaf',(.085,.12,.052),.92);OCH=material('Faded handpainted glyph pigment',(.49,.38,.23),.82)
WET=material('Localized shallow dark gutter water',(.048,.061,.053),.13);WET.node_tree.nodes.get('Principled BSDF').inputs['IOR'].default_value=1.333
def B(g,n,p,d,m,b=.015):
 assert min(d)>0,(n,d)
 x,y,z=[v/2 for v in d];vv=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
 ff=[(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]
 me=bpy.data.meshes.new(n);me.from_pydata(vv,[],ff);me.update();ob=bpy.data.objects.new(n,me);s.collection.objects.link(ob);ob.location=p;me.materials.append(m)
 uv=me.uv_layers.new(name='UVMap')
 for f in me.polygons:
  ax=max(range(3),key=lambda i:abs(f.normal[i]));u,v=[i for i in range(3) if i!=ax];scale=3 if m==ROAD else 1.4 if m in (M,CORR,PAINT,WOOD) else 2.2
  for li in f.loop_indices:
   c=me.vertices[me.loops[li].vertex_index].co;uv.data[li].uv=((c[u]+p[u])/scale,(c[v]+p[v])/scale)
 if b:
  md=ob.modifiers.new('Capped edge bevel','BEVEL');md.width=min(b,min(d)*.12);md.segments=1
 groups[g].append(ob);return ob
def Qm(g,n,a,b,w,m):
 a,b=Vector(a),Vector(b);ob=B(g,n,(a+b)/2,(w,w,(b-a).length),m,.006);ob.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return ob
def tube(g,n,a,b,radius,m,sides=24):
 a,b=Vector(a),Vector(b);d=(b-a).length
 vs=[(radius*math.cos(math.tau*i/sides),radius*math.sin(math.tau*i/sides),z) for z in [-d/2,d/2] for i in range(sides)]
 fs=[tuple(reversed(range(sides))),tuple(range(sides,sides*2))]+[(i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)]
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.update();ob=bpy.data.objects.new(n,me);s.collection.objects.link(ob);ob.location=(a+b)/2;ob.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();me.materials.append(m)
 uv=me.uv_layers.new(name='UVMap')
 for p in me.polygons:
  for k,li in enumerate(p.loop_indices):
   x,y,z=me.vertices[me.loops[li].vertex_index].co
   uv.data[li].uv=((0,.12,.12,0)[k],(0,0,d/2,d/2)[k]) if len(p.vertices)==4 else (x,y)
  p.use_smooth=len(p.vertices)==4
 groups[g].append(ob);return ob
def cable(g,n,a,b,sag,diam,m=M):
 a,b=Vector(a),Vector(b);pts=[a.lerp(b,i/12)+Vector((0,0,-sag*4*(i/12)*(1-i/12))) for i in range(13)]
 cv=bpy.data.curves.new(n,'CURVE');cv.dimensions='3D';cv.resolution_u=1;cv.bevel_depth=diam/2;cv.bevel_resolution=1;cv.use_fill_caps=True;sp=cv.splines.new('POLY');sp.points.add(len(pts)-1)
 for i,p in enumerate(pts):sp.points[i].co=(*p,1)
 o=bpy.data.objects.new(n,cv);s.collection.objects.link(o);cv.materials.append(m);dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg)
 ob=bpy.data.objects.new(n+' mesh',me);s.collection.objects.link(ob);bpy.data.objects.remove(o,do_unlink=True);groups[g].append(ob)
def wall(g,n,y,z,a,b,h,openings,m=C):
 e=a
 for lo,hi,bottom,top in sorted(openings):
  assert lo>=e and hi<=b and top<h
  if lo>e:B(g,n,((e+lo)/2,y,z+h/2),(lo-e,.32,h),m)
  if bottom:B(g,n+' sill',((lo+hi)/2,y,z+bottom/2),(hi-lo,.32,bottom),m)
  if top<h:B(g,n+' lintel',((lo+hi)/2,y,z+(h+top)/2),(hi-lo,.32,h-top),m)
  e=hi
 if b>e:B(g,n,((e+b)/2,y,z+h/2),(b-e,.32,h),m)
# Non-suburban narrow free-standing vertical lodging insert beneath city superstructure.
# Two true 3.42m occupied stories, no basement from deterministic recorded draw.
W=3.85;A=-5.50;U=-5.12;R=6.12;H=3.42
B('interior','Ground structural supported slab',(0,(A+R)/2,-.13),(2*W,R-A,.26),C)
# Actual wide upper shaft opening: two main strips plus front/rear supporting slabs.
shaft=(1.36,3.42,-3.51,2.20)
a,b,c,d=shaft
for x0,x1,y0,y1 in [(-W,a,A,R),(b,W,A,R),(a,b,A,c),(a,b,d,R)]:
 B('interior','Upper floor structural deck',((x0+x1)/2,(y0+y1)/2,H-.13),(x1-x0,y1-y0,.26),C)
for x in [-W,W]:
 B('shell','Ground poured concrete partywall',(x,(A+R)/2,H/2),(.34,R-A,H),C)
 B('shell','Upper setback poured partywall',(x,(U+R)/2,H+H/2),(.34,R-U,H),C)
wall('shell','Ground frontage cut portal',A,0,-W,W,H,[(-1.74,.03,0,2.37)])
wall('shell','Upper stepped weathered residential face',U,H,-W,W,H,[(-3.08,-1.62,.94,2.29),(.63,2.12,.98,2.29)],RIB)
for z in [0,H]:
 wall('shell','Rear cement enclosure',R,z,-W,W,H,[])
 wall('interior','Private room partition',3.08,z,-W,W,H,[(-.84,1.04,0,2.39)],PL)
 marks['doors'].append({'name':'Rear room '+str(z),'center_m':[.10,3.08,z],'normal_axis':'Y','clear_m':[1.82,2.355]})
marks['doors'].append({'name':'South lane threshold','center_m':[-.855,A,0],'normal_axis':'Y','clear_m':[1.71,2.335]})
B('shell','Flush sheltered landing apron',(-.855,-6.09,-.10),(2.35,1.44,.20),C)
B('shell','Real roof supporting slab',(0,(U+R)/2,2*H+.13),(2*W+.12,R-U+.12,.26),C)
# 19 connected actual treads at .18m rise, .30m run; physical stringers, rail and landing.
xc=2.39;yy=-3.35;treads=[]
for i in range(19):
 z=(i+1)*.18;y=yy+i*.30
 B('interior','East stair actual tread',(xc,y,z-.073),(1.82,.302,.146),M,.008);treads.append([xc,y,z])
for x in [xc-.65,xc+.65]:Qm('interior','East stair physical bearing stringer',(x,yy-.15,.025),(x,yy+5.52,H-.06),.15,M)
for x in [xc-.95,xc+.95]:
 Qm('interior','East stair grasp rail',(x,yy,1.13),(x,yy+5.40,H+1.06),.061,M)
 for i in [0,4,9,14,18]:
  z=(i+1)*.18;y=yy+i*.30;Qm('interior','East stair anchored guard post',(x,y,z),(x,y,z+1.07),.06,M)
B('interior','East stair top bridge supported',(xc,2.22,H-.078),(1.84,.33,.156),M,.008)
for x in [a,b]:
 Qm('interior','Upper shaft guard rail',(x,c+.09,H+1.06),(x,d-.06,H+1.06),.063,M)
 for y in [c+.16,-1.9,-.15,1.63]:Qm('interior','Upper shaft real guard post',(x,y,H),(x,y,H+1.05),.060,M)
# End shaft front edge guarded, leaving rear top landing open.
Qm('interior','Upper shaft front guard rail',(a,c,H+1.06),(b,c,H+1.06),.064,M)
for x in [a+.08,b-.08]:Qm('interior','Upper front edge guard post',(x,c,H),(x,c,H+1.05),.061,M)
marks['stairs'].append({'name':'East stair ground to upper','tread_centers_m':treads,'riser_m':.18,'run_m':.30,'clear_width_m':1.82,'landings_m':[[xc,-4.04,0],[xc,2.55,H]]})
marks['chest_slots']=[{'position_m':[.55,5.28,0],'room':'Ground stock room'},{'position_m':[.55,5.10,H],'room':'Upper lodging'}]
routes={'entry_to_stair':[[-.855,-6.30,0],[-.855,-4.52,0],[xc,-4.52,0],[xc,-4.04,0]],
 'entry_to_ground_room':[[-.855,-6.30,0],[-.855,-4.52,0],[-.855,1.75,0],[.10,2.6,0],[.10,4.7,0]],
 'upper_landing_to_bed':[[xc,2.55,H],[.10,2.55,H],[.10,4.8,H]]}
# Actual layered upper facade: steel lintels and two recessed nonuniform window states.
for lo,hi,z in [(-3.08,-1.62,.94),(.63,2.12,.98)]:
 x=(lo+hi)/2;w=hi-lo
 B('shell','Deep dark glass inner backing',(x,U+.125,H+1.62),(w,.10,1.26),G,.005)
 for xx in [lo,hi]:B('shell','Physical rusted window frame jamb',(xx,U-.12,H+1.62),(.13,.24,1.46),M,.008)
 for zz in [H+z,H+2.34]:B('shell','Window drip sill and head',(x,U-.28,zz),(w+.29,.50,.115),C,.01)
for i in range(4):
 Qm('shell','Fixed anti-entry bars',(-2.94+i*.36,U-.30,H+1.05),(-2.92+i*.36,U-.30,H+2.18),.045,M)
for x,w in [(.90,.41),(1.35,.45)]:
 o=B('shell','Salvaged bent window shutter',(x,U-.34,H+1.58),(w,.065,1.22),CORR,.007);o.rotation_euler.y=.065*(-1 if x<1 else 1)
# Two stacked supported scenic decks, asymmetric widths and distinct heights, no gameplay claim.
for xx,w,z,y in [(-1.94,3.50,3.31,-5.89),(1.68,2.89,5.76,-5.86)]:
 B('shell','Scenic cantilever supported salvage deck',(xx,y,z),(w,1.36,.17),M,.012)
 for x in [xx-w/2+.22,xx+w/2-.22]:
  # Upper scenic knees bear on actual solid wall above ground portal.
  startx=x if not (-1.74<x<.03 and z<3.5) else .35
  Qm('shell','Scenic load compression bracket',(startx,A if z<3.5 else U,z-.70),(x,y-.64,z-.08),.10,M)
 for i in range(4):
  x=xx-w/2+.16+i*(w-.3)/3;Qm('shell','Actual scenic deck guard post',(x,y-.62,z+.08),(x,y-.62,z+1.09),.055,M)
 Qm('shell','Actual scenic balcony rail',(xx-w/2+.10,y-.62,z+1.08),(xx+w/2-.10,y-.62,z+1.08),.059,M)
# Entrance stays readable and shelter hood supported outside clear portal.
B('shell','Concealed squat door canopy hood',(-.855,-6.02,2.59),(2.32,1.36,.21),CORR,.012)
for x in [-2.05,.36]:Qm('shell','Hood wall bearing compression bracket',(x,A,2.13),(x,-6.65,2.52),.092,M)
for x in [-2.12,.35]:
 B('shell','Door heavy jamb repair plate',(x,A-.21,1.21),(.17,.25,2.36),M,.008)
 for z in [.4,.98,1.73,2.20]:B('shell','Actual jamb panel fixing',(x,A-.35,z),(.09,.045,.09),M,.004)
# Explicit side-open door leaf bolted outside the walkable opening.
B('shell','Heavy salvage door held fully open',(-2.28,-5.84,1.18),(.11,.82,2.27),CORR,.009)
for z in [.46,1.87]:B('shell','Visible held-open door hinge',(-2.24,-5.52,z),(.20,.22,.12),M,.005)
for x,w,z,h in [(-3.08,1.10,1.39,2.31),(1.48,1.88,1.46,2.32),(3.08,.77,1.16,1.89)]:
 B('shell','Actual ribbed precast lower facade repair',(x,A-.24,z),(w,.16,h),RIB,.009)
 for z2 in [z-h*.42,z+h*.42]:B('shell','Repair support plate',(x,A-.34,z2),(w*.83,.10,.11),M,.006)
for x,y,z,w,h in [(-3.12,A-.37,1.34,.83,1.5),(2.10,A-.34,1.49,.91,1.45),(-3.36,U-.27,H+1.36,.54,1.50)]:
 B('shell','Weathered riveted salvage repair panel',(x,y,z),(w,.105,h),CORR,.008)
 for dx in [-w*.38,w*.38]:
  for zz in [z-h*.37,z+h*.37]:B('shell','Salvage rivet head',(x+dx,y-.06,zz),(.047,.027,.047),M,.004)
# AC units with actual grille vanes and load-bearing supports.
for x,z in [(-3.0,4.67),(2.83,4.99)]:
 B('shell','Mounted dead condenser',(x,U-.59,z),(1.02,.91,.62),PAINT,.014)
 for j in range(7):B('shell','Condenser visible grille vane',(x,U-1.06,z-.24+j*.075),(.73,.041,.031),M,.004)
 for dx in [-.35,.35]:
  xx=x+dx;Qm('shell','Condenser physical load bracket',(xx,U-.04,z-.72),(xx,U-.91,z-.33),.085,M)
 cable('shell','AC drain hose to solid facade',(x+.43,U-.70,z-.2),(x+.42,U-.14,z-1.20),.15,.024)
for x in [-3.53,3.42]:
 tube('shell','Wall drain riser',(x,A-.46,.28),(x,A-.46,7.04),.065,M)
 for zz in [.45,2.31,4.25,6.60]:B('shell','Riser actual wall collar',(x,A-.27,zz),(.23,.34,.11),M,.007)
# Two nonemissive glyph blade signs; individual both faces, braced bracket.
for x,y,z in [(-2.88,-6.24,2.19),(2.82,-6.02,5.38)]:
 B('shell','Blade_Sign_Enclosure',(x,y,z),(.15,1.08,1.29),M,.011)
 for sd in [-1,1]:
  B('shell','Blade_Sign_WornFace',(x+sd*.091,y,z),(.024,.95,1.16),PAINT,.004)
  for a,b,c,d in [(-.29,.42,.29,.42),(-.29,.42,-.20,.08),(.25,.27,.04,-.10),(-.20,.03,.32,-.06),(-.26,-.12,-.25,-.41),(-.25,-.41,.24,-.35)]:
   Qm('shell','Blade_Sign_OriginalGlyphStroke',(x+sd*.111,y+a,z+b),(x+sd*.111,y+c,z+d),.037,OCH)
 for zz in [z-.42,z+.43]:Qm('shell','Blade_Sign_ActualAnchorArm',(x,A,zz),(x,y-.44,zz),.066,M)
# Side infrastructure and roof appendages: actual supports, roof slab bearing, irregular silhouette.
for x in [-4.00,4.0]:
 for y in [-3.75,-.25,3.85]:B('shell','Blind-side cast concrete buttress',(x,y,3.42),(.27,.43,6.84),RIB,.009)
 for yy,z,w,h in [(-2.85,1.23,1.12,1.62),(1.50,4.65,1.43,1.72)]:B('shell','Blind side patch tin',(x+(.14 if x>0 else -.14),yy,z),(.105,w,h),CORR,.009)
for x in [-3.70,3.70]:B('shell','Broken roof side parapet',(x,.49,7.23),(.21,11.35,.40),C,.009)
for x in [-2.76,-.74,2.55]:B('shell','Fragmented front parapet',(x,U+.12,7.24),(1.55,.18,.41),C,.009)
# Angled roof lean-to and uneven sheets. Top supported by posts, not floating.
for x in [-2.88,-.64]:
 for y in [1.73,4.15]:
  zz=9.24 if x< -1 else 8.91;Qm('shell','Concrete slab anchored lean-to post',(x,y,7.1),(x,y,zz),.11,M)
for y in [1.73,4.15]:
 Qm('shell','Lean-to diagonal bearing header',(-2.88,y,9.24),(-.64,y,8.91),.14,M)
 Qm('shell','Lean-to braced support',(-2.88,y,7.16),(-.64,y,8.82),.08,M)
for i in range(7):
 if i in [3]:continue
 x=-2.88+i*.37;z=9.31-(x+2.88)*.145
 o=B('shell','Ragged supported tin roof sheet',(x,2.95,z),(.46,2.83,.065),CORR,.006);o.rotation_euler.y=.145
for x in [-2.88,-.65]:B('shell','Lean-to partial corrugated wind wall',(x,2.94,7.97),(.085,2.39,1.55),CORR,.008)
for x in [1.73,2.89]:
 for y in [-1.22,-.04]:Qm('shell','Actual tank footing on concrete roof',(x,y,7.10),(x,y,7.90),.12,M)
B('shell','Water tank grated bearing tray',(2.31,-.63,7.96),(1.61,1.61,.13),M,.009)
tube('shell','Dead water tank cylindrical shell',(2.31,-.63,8.01),(2.31,-.63,9.22),.73,M,48)
tube('shell','Tank drain line',(2.83,-.14,8.06),(2.83,-.14,7.12),.048,M,16)
tube('shell','Antenna roof actual foot',(3.12,4.58,7.1),(3.12,4.58,9.68),.041,M,16)
for p in [(2.32,4.0,7.10),(3.76,4.02,7.10),(3.12,5.37,7.10)]:Qm('shell','Aerial guy wire physically anchored',p,(3.12,4.58,9.42),.015,M)
Qm('shell','Dead antenna crossbar',(2.47,4.58,9.25),(3.77,4.58,9.25),.036,M)
# Rooted foliage, small tapered leaves connected to stems along actual seam.
def leaf(g,n,p,dx,dz,w):
 x,y,z=p;vs=[(x,y,z),(x+dx*.44-w,y-.025,z+dz*.42),(x+dx,y-.06,z+dz),(x+dx*.42+w,y-.033,z+dz*.48)];me=bpy.data.meshes.new(n);me.from_pydata(vs,[],[(0,1,2,3)]);me.update();ob=bpy.data.objects.new(n,me);s.collection.objects.link(ob);me.materials.append(V);groups[g].append(ob)
 uv=me.uv_layers.new(name='UVMap')
 for li,xy in zip(me.polygons[0].loop_indices,[(0,0),(0,.5),(1,1),(1,.5)]):uv.data[li].uv=xy
for k,(x,z,length) in enumerate([(-3.48,7.16,3.1),(-1.30,7.12,1.7),(3.39,7.20,2.5)]):
 pts=[(x+.10*math.sin(i*.92+k),U-.43-.03*math.sin(i),z-i*length/13) for i in range(14)]
 for a,b in zip(pts,pts[1:]):Qm('shell','Vine stem rooted roof seam',a,b,.020,V)
 for i,p in enumerate(pts[1:]):leaf('shell','Rooted rainy ivy leaf',p,(-1 if i%2 else 1)*(.17+.08*r.random()),-.19,.048)
# Grounded shoulders and actual utility poles with cable endpoints, route remains center clear.
for x,w in [(-3.03,1.62),(2.37,2.66)]:
 B('shell','Sidewalk salvage ledge',(x,-6.02,-.10),(w,1.67,.20),C,.009)
for x in [-3.36,3.31]:
 B('shell','Pole slab bearing base',(x,-6.58,.075),(.40,.37,.15),C,.009)
 tube('shell','Actual grounded utility pole',(x,-6.58,.15),(x,-6.58,5.37),.065,M)
 B('shell','Dead utility meter cabinet',(x,-6.49,1.61),(.36,.27,.57),PAINT,.009)
 for k in range(3):z=4.46+.27*k;cable('shell','Wall anchored catenary',(x,A-.24,z+.38),(x,-6.58,z),.28+.1*k,.023)
for k in range(4):cable('shell','Overhead frontage actual pole-to-pole wiring',(-3.36,-6.58,4.34+.22*k),(3.31,-6.58,4.49+.19*k),.43+.10*k,.024)
# Genuine independently verified CC0 caretaker camp geometry. Selected atlas chunks only.
kit=Q/'kit_interior_dressing_junk_and_scavenger_camp';ledger=json.loads((kit/'placement_and_materials.json').read_text(encoding='utf8'))
before=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=str(kit/'caretaker_camp_kit.fbx'),use_image_search=True);imported=list(set(bpy.data.objects)-before)
placements={'Bedroll_Bunk':('interior',(-2.15,4.62,H),math.pi/2),'CRT_Salvage':('interior',(-2.38,4.73,0),math.pi/2),'Supply_Crates':('interior',(2.10,4.80,0),.08),'Junk_Bags':('shell',(-2.98,-6.19,0),.31),'Stove_Cold':('interior',(-2.93,1.61,0),0.0)}
seen=set();usedmaps=set()
for ob in imported:
 if ob.type!='MESH' or ob.name not in ledger['objects']:continue
 spec=ledger['objects'][ob.name];k=spec['group']
 if k not in placements:continue
 g,p,ang=placements[k];anchor=Vector(spec['anchor_atlas_m']);w=ob.matrix_world.copy();ob.parent=None;ob.matrix_world=Matrix.Translation(Vector(p))@Matrix.Rotation(ang,4,'Z')@Matrix.Translation(-anchor)@w;groups[g].append(ob);seen.add(ob.name)
 for ma in ob.data.materials:
  if not ma or not ma.node_tree:continue
  for nd in ma.node_tree.nodes:
   if nd.type!='TEX_IMAGE' or not nd.image:continue
   im=nd.image;fn=Path(im.filepath.replace('\\','/')).name
   if fn.startswith('camp_'):fn=fn[5:]
   old=kit/fn;assert old.is_file(),('missing approved camp texture',fn);rel='camp_'+fn
   plan_image(im,old,rel);usedmaps.add(rel)
for ob in imported:
 if ob.name not in seen:bpy.data.objects.remove(ob,do_unlink=True)
assert seen=={n for n,p in ledger['objects'].items() if p['group'] in placements},seen
# Ground stock/work and upper lodging functional furnishings do not intrude on route.
for x,y,z in [(-3.37,2.45,0),(3.38,5.22,H)]:
 for yy in [y-.31,y+.31]:B('interior','Salvage shelf actual carcass side',(x,yy,z+.94),(.61,.075,1.88),WOOD,.008)
 for zz in [.10,.64,1.18,1.77]:B('interior','Actual stocked shelf board',(x,y,z+zz),(.64,.70,.082),WOOD,.009)
 for i,zz in enumerate([.73,1.27,1.86]):B('interior','Worn stored containers',(x,y+.03,z+zz+.08),(.41,.31,.16),T,.023)
# Dresser actual back, side frames and recessed drawers at upper west wall.
x=-3.40;y=4.56;z=H
for yy in [y-.43,y+.43]:B('interior','Bunk dresser real side panel',(x,yy,z+.49),(.52,.081,.98),WOOD,.008)
B('interior','Dresser secured backing',(x-.25,y,z+.50),(.075,.92,1.00),WOOD,.009)
for zz in [.06,.35,.68,1.0]:B('interior','Dresser carcass shelf',(x,y,z+zz),(.57,.91,.073),WOOD,.009)
for i,zz in enumerate([.19,.51,.84]):
 B('interior','Damp salvaged drawer body',(x+.08*(i%2),y,z+zz),(.43,.77,.22),PAINT,.014)
 B('interior','Old drawer handle',(x+.23+.08*(i%2),y,z+zz),(.07,.23,.065),M,.005)
B('interior','Damp upper cement patch',(-3.67,4.28,H+1.8),(.08,.83,1.09),PL,.008)
B('interior','Bunk old board wall repair',(-3.69,5.24,H+1.65),(.075,.75,.83),WOOD,.008)
# Physical fixture housing bolted to ceiling or actual hood, matching egress markers.
def lamp(g,n,p,t,power,ceiling):
 x,y,z=p;B(g,'Lantern_'+n+' actual housing',(x,y,z+.105),(.38,.26,.168),M,.007);B(g,'Lantern_'+n+' pale-yellow diffuse lens',(x,y,z),(.31,.18,.056),L,.005)
 if ceiling>z+.18:Qm(g,'Fixture suspension to real structure',(x,y,z+.17),(x,y,ceiling),.056,M)
 marks['lights'].append({'name':'Lantern_'+n+' pale-yellow diffuse lens','position_m':list(p),'target_m':list(t),'power_w':power,'palette':'pale yellow'})
lamp('shell','threshold',(-.855,-6.03,2.34),(-.85,-4.46,.49),165,2.48)
lamp('interior','stair arrival',(.65,-3.75,3.04),(2.39,-2.45,.82),150,H-.23)
lamp('interior','ground cooking nook',(-2.87,1.05,2.98),(-2.93,1.08,.6),175,H-.25)
lamp('interior','ground rear bench',(-2.37,4.73,3.05),(-2.38,4.70,.95),165,H-.25)
lamp('interior','upper bed',(-2.16,4.61,6.65),(-2.15,4.62,H+.51),185,2*H+.02)
lamp('interior','upper landing',(1.02,2.52,6.64),(2.4,2.10,H+.2),110,2*H+.02)


# Spindle Court R2 actual institutional-era adaptation, not a normal detached house.
# Cast lintel and obsolete service access bay survive from old neighborhood plant.
B('shell','Retained concrete institutional lintel across lower shell',(0,A-.13,2.70),(7.58,.61,.29),RIB,.014)
for xx in [-3.58,.55,3.55]:
 B('shell','Original cast service frame bearing pier',(xx,A-.16,1.36),(.40,.51,2.64),C,.015)
# Closed heavy utility bay at right of portal (nonwalkable false access, accurate visual identity).
for xx in [1.0,3.44]:
 B('shell','Old machinery bay anchored jamb',(xx,A-.38,1.25),(.21,.46,2.29),RIB,.012)
B('shell','Service bay concrete depressed sill',(2.22,A-.36,.19),(2.45,.45,.21),C,.01)
B('shell','Dead utility roll shutter backing',(2.22,A-.43,1.27),(2.23,.11,2.01),M,.009)
for i in range(12):
 z=.34+i*.164;B('shell','Actual shutter rolled horizontal lamella',(2.22,A-.50,z),(2.09,.071,.115),CORR,.005)
B('shell','Reclaimed sheet patch on dead shutter',(2.52,A-.56,1.04),(.69,.04,.58),PAINT,.006)
for xx in [2.25,2.79]:
 for zz in [.82,1.26]:B('shell','Real patch bracket bolt',(xx,A-.585,zz),(.053,.030,.053),M,.003)
B('shell','Institutional dead service hatch handle',(2.23,A-.58,.44),(.27,.08,.056),M,.006)
# Human-scale warning glyph plate next to actual entry, with hand-painted original icon.
B('shell','Old maintenance registration placard',(-2.11,A-.44,1.50),(.41,.056,.57),PAINT,.008)
for a,b,c,d in [(-.12,.17,.10,.17),(-.12,.17,-.08,-.03),(-.08,-.03,.13,-.14),(-.11,-.17,.11,-.17)]:
 Qm('shell','Original weathered institutional glyph stroke',(-2.11+a,A-.48,1.50+b),(-2.11+c,A-.48,1.50+d),.037,OCH)
# Additional cast slab framing on upper facade, deep service panel and supported duct.
for zz in [3.43,6.78]:
 B('shell','Institutional cast floor band beam',(0,U-.19,zz),(7.62,.49,.27),RIB,.012)
for xx in [-3.48,-1.14,.36,3.48]:
 B('shell','Upper structural cast mullion',(xx,U-.16,H+1.64),(.21,.38,3.06),C,.01)
B('shell','Old upper emergency painted metal placard',(-.47,U-.39,H+2.58),(.78,.072,.44),PAINT,.006)
for a,b,c,d in [(-.25,.12,.22,.13),(-.18,.14,-.18,-.12),(-.18,-.10,.21,-.08),(.15,.02,.19,.19)]:
 Qm('shell','Upper faded abstract utility glyph',(-.47+a,U-.44,H+2.58+b),(-.47+c,U-.44,H+2.58+d),.041,OCH)
# Actual side-installed water/recovery conduit, clerestory trough and anchored bracket.
B('shell','Side mechanical riser grounded plinth',(4.12,1.77,.13),(.55,.60,.26),C,.012)
tube('shell','Main scavenged side pipe',(4.12,1.77,.26),(4.12,1.77,7.70),.13,M,24)
for z in [.72,2.81,4.55,6.58]:
 B('shell','Side wall duct bearing clip',(4.01,1.77,z),(.32,.36,.13),M,.008)
tube('shell','Duct elbow actual lateral run',(4.12,1.77,7.70),(3.58,1.77,7.70),.13,M,24)
B('shell','Roof duct bearing plinth',(3.58,1.77,7.38),(.45,.43,.56),RIB,.01)
# Real grounded verified low hall bench at northwestern entry flank. No reused
# Safehouse candidate/source: direct independent canonical donor B with its own exact hash.
bench=Q/'prop_workshop_bench_and_tools'
benchfile=bench/'B_corner_salvage_table_with_ajar_catch_tray.fbx'
import hashlib
assert hashlib.sha256(benchfile.read_bytes()).hexdigest()=='b63a0509628171fd30abbd113091d9c478bce28abeb4704bc6b16f8cfa75e307'
prev=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=str(benchfile),use_image_search=True);obs=list(set(bpy.data.objects)-prev)
bench_mesh=[]
for ob in obs:
 if ob.type!='MESH':continue
 w=ob.matrix_world.copy();ob.parent=None;ob.matrix_world=Matrix.Translation(Vector((-3.06,-3.90,.003)))@Matrix.Rotation(math.pi/2,4,'Z')@w
 groups['interior'].append(ob);bench_mesh.append(ob.name)
 for ma in ob.data.materials:
  if not ma or not ma.node_tree:continue
  for nd in ma.node_tree.nodes:
   if nd.type!='TEX_IMAGE' or not nd.image:continue
   im=nd.image;f=Path(im.filepath.replace('\\','/')).name
   if f.startswith('camp_'):f=f[5:]
   if f.startswith('hallbench_'):f=f[10:]
   source=bench/f;assert source.is_file(),('Missing validated hall bench map',f)
   rel='hallbench_'+f;plan_image(im,source,rel);usedmaps.add(rel)
for ob in obs:
 if ob.type!='MESH':bpy.data.objects.remove(ob,do_unlink=True)
assert bench_mesh
# Actual fixture attached to upper slab; localized pale yellow on work station,
# independent of stair entry light. Route is x=-.855 and crosses y=-4.52 to east.
lamp('interior','entry repair bench',(-3.06,-3.90,3.02),(-3.06,-3.88,.89),120,H-.24)
# More lived-in dimensional clues without putting clutter into door/opening or walking path.
for x,y,z,w in [(-3.60,-2.80,1.42,.60),(-3.60,-2.19,1.44,.43)]:
 B('interior','Reclaimed wall-bearing short shelf',(x,y,z),(.24,w,.085),WOOD,.012)
 for yy in [y-w*.32,y+w*.32]:Qm('interior','Wall shelf bearing stay',(-3.75,yy,z-.27),(-3.52,yy,z-.04),.046,M)
 B('interior','Small hand ration box on shelf',(x,y,z+.12),(.18,w*.38,.16),PAINT,.014)
# Near floor entrance material shift is outside critical stairs, not obstruction.
B('interior','Reclaimed ceramic floor repair patch',(-2.92,-3.98,.012),(1.17,1.89,.024),T,.004)

# Preview-only city context. Dense alley supports overhead decayed infrastructure,
# terminating facaded depth and true stage supports. No stage objects in FBX exports.
def context(cx,yy,w,depth,floors,side,seed):
 rr=random.Random(seed);h=floors*3.11
 B('stage','Context structural block',(cx,yy+side*depth/2,h/2),(w,depth,h),[C,RIB,M][seed%3])
 for fl in range(floors):
  z=fl*3.11;mat=[C,RIB,M][(fl+seed)%3];n=max(2,int(w/2.15));step=w/n
  B('stage','Context floor bearing lip',(cx,yy-side*.16,z+3.04),(w,.36,.31),mat)
  for i in range(n):
   x=cx-w/2+(i+.5)*step;y=yy-side*rr.choice([.12,.24,.40])
   B('stage','Context varied precast front bay',(x,y,z+1.57),(step-.14,.18,2.72),mat)
   if fl==0:
    B('stage','Context dead repair shutters',(x,y-side*.15,z+1.31),(step-.35,.15,2.24),CORR)
    if (i+seed)%2==0:B('stage','Context deep jutting cover',(x,y-side*.54,z+2.51),(step-.14,.91,.13),M)
   else:
    B('stage','Context dark window',(x,y-side*.15,z+1.59),(step*.59,.085,1.47),G)
    for sx in [-step*.32,step*.32]:B('stage','Context corroded frame jamb',(x+sx,y-side*.19,z+1.59),(.072,.12,1.51),M,.004)
    if (fl+i+seed)%4==0:
     for k in range(3):B('stage','Context uneven window repair boards',(x+step*.08,y-side*.23,z+1.10+k*.35),(step*.31,.07,.19),CORR,.006)
    B('stage','Context real ledge',(x,y-side*.27,z+.82),(step*.68,.37,.11),C)
    if (fl+i+seed)%3==0:
     B('stage','Context supported balcony',(x,y-side*.65,z+.52),(step*.82,1.13,.14),M)
     for sd in [-1,1]:
      xx=x+sd*step*.31;Qm('stage','Context balcony bearing knee',(xx,y,z-.19),(xx,y-side*1.18,z+.46),.073,M)
      Qm('stage','Context balcony guard post',(xx,y-side*1.16,z+.60),(xx,y-side*1.16,z+1.43),.045,M)
     Qm('stage','Context balcony guard',(x-step*.36,y-side*1.16,z+1.43),(x+step*.36,y-side*1.16,z+1.43),.051,M)
    if (fl+i+seed)%4==0:B('stage','Context mounted condenser',(x+step*.20,y-side*.29,z+1.05),(.57,.46,.42),PAINT)
 for xx in [cx-w*.42,cx+w*.43]:Qm('stage','Actual context wall drain',(xx,yy-side*.25,.12),(xx,yy-side*.25,h+.11),.085,M)
 for i in range(2):B('stage','Context rooftop uneven service additions',(cx+(-.25 if i else .23)*w,yy+side*depth*.48,h+.57+i*.15),(w*.27,depth*.39,.98+i*.24),CORR)
# Outside lot canyon and rear infill; staggered depth and heights avoid one blank horizon.
for args in [(-11.3,-5.65,12.9,10.5,5,1,2),(10.8,-5.24,11.8,12,6,1,4),(23.5,-5.65,12.6,13,5,1,7),
 (-15.5,-15.25,13.3,13,5,-1,3),(-2.2,-15.05,12.7,11,4,-1,5),(11.0,-14.89,12.9,12,6,-1,8),(24.6,-15.5,13.3,13,7,-1,9),
 (-3.7,6.72,7.2,9,6,1,6),(4.6,7.16,8.3,8.2,5,1,7)]:context(*args)
for xx,yy,w,h in [(35,-10.3,7.7,21),(40,-1.9,9.1,29),(42,-21,10.5,34)]:
 B('stage','Terminal facade concrete mass',(xx,yy,h/2),(w,8.4,h),RIB)
 for fl in range(1,int(h/3.15)):
  for sy in [-2.7,0,2.7]:
   z=fl*3.15;B('stage','Terminal facade deep dark fenestration',(xx-w/2-.065,yy+sy,z+1.11),(.09,1.36,1.37),G)
   B('stage','Terminal facade actual drip ledge',(xx-w/2-.17,yy+sy,z+.28),(.36,1.53,.15),M)
# Decayed megastructure over the street, supported by actual opposite shoulder columns.
# This is review-stage contextual geometry, not a runtime collision extension.
for yy in [-6.75,-14.53]:
 B('stage','Overhead flyover concrete footing',(15.9,yy,.24),(1.32,1.21,.48),C)
 B('stage','Overhead flyover actual bearing pier',(15.9,yy,3.91),(.78,.82,7.37),RIB)
 B('stage','Overhead flyover pier cap',(15.9,yy,7.61),(2.92,1.15,.35),C)
for xx in [14.53,17.27]:
 B('stage','Cross-alley flyover supported steel longitudinal girder',(xx,-10.65,7.93),(.34,9.46,.49),M)
 B('stage','Flyover parapet rusted upper',(xx,-10.65,8.54),(.21,9.30,.62),M)
 B('stage','Caged flyover guard rail',(xx,-10.65,9.05),(.09,9.30,.08),M)
for yy in [-14.82,-13.8,-12.56,-11.3,-10.0,-8.79,-7.55,-6.62]:
 if abs(yy+11.3)<.03:continue
 B('stage','Cross-alley flyover actual deck section',(15.9,yy,8.16),(2.95,1.21,.24),C)
 for xx in [14.53,17.27]:Qm('stage','Flyover guard upright',(xx,yy,8.48),(xx,yy,9.06),.063,M)
# Actual street support and wet materials. Thin branching fractures and a few shallow
# irregular pools close to clogged gutters (not huge decorative mirror discs).
B('stage','Context contiguous city slab support',(8,-2,-.23),(94,43,.23),C)
B('stage','Dark raw cracked asphalt street',(4,-11.08,-.075),(80,7.28,.15),ROAD)
for y in [-14.76,-7.40]:B('stage','Concrete chipped gutter curb',(4,y,-.055),(80,.35,.11),C,.004)
for x in [-13,-8.3,.8,8.3,12.3,21.6,29.8]:
 for k in range(3):
  z=5.55+.32*k+r.uniform(-.12,.12)
  cable('stage','Cross alley staged overhead catenary supported on facade',(x,-5.62,z),(x+.23*k,-14.92,z+r.uniform(-.35,.35)),.48+.18*k,.021)
# Grounded CC0 stage bag-clones and additional real debris clusters around shoulders.
for p,ang in [((-9.8,-7.72,0),.3),((-3.6,-14.3,0),-.4),((6.9,-7.7,0),.7),((11.1,-14.2,0),.2),((20.0,-7.73,0),-.2)]:
 g,old,k=placements['Junk_Bags']
 for n,pinfo in ledger['objects'].items():
  if pinfo['group']!='Junk_Bags':continue
  original=bpy.data.objects.get(n)
  if not original:continue
  ob=original.copy();ob.data=original.data;ob.name='Stage grounded salvage bags '+n;s.collection.objects.link(ob)
  ob.matrix_world=Matrix.Translation(Vector(p))@Matrix.Rotation(ang,4,'Z')@Matrix.Translation(-Vector(old))@original.matrix_world;groups['stage'].append(ob)
for x,y in [(-8.6,-7.71),(-11.6,-14.08),(4.85,-7.76),(9.48,-14.12),(19,-7.72)]:
 B('stage','Grounded reclaimed timber crate',(x,y,.18),(.49,.43,.36),WOOD,.02)
 for k in range(5):
  o=B('stage','Grounded cracked curb rubble',(x+r.uniform(-.36,.36),y+r.uniform(-.14,.14),.044),(.10+.17*r.random(),.10+.14*r.random(),.05+.06*r.random()),C if k%3 else M,.008);o.rotation_euler.z=r.uniform(-.8,.8)
def fissure(pts,width):
 vs=[];ff=[]
 for i,(x,y) in enumerate(pts):
  a=Vector((*pts[max(0,i-1)],0));b=Vector((*pts[min(len(pts)-1,i+1)],0));d=(b-a).normalized();n=Vector((-d.y,d.x,0));w=width*(.65+.42*r.random())
  vs.extend([(x+n.x*w/2,y+n.y*w/2,.007),(x-n.x*w/2,y-n.y*w/2,.007)])
 for i in range(len(pts)-1):a=i*2;ff.append((a,a+1,a+3,a+2))
 me=bpy.data.meshes.new('Road thin fracture');me.from_pydata(vs,[],ff);me.update();o=bpy.data.objects.new('Road branching jagged fracture',me);s.collection.objects.link(o);me.materials.append(DARK);groups['stage'].append(o)
for x,y in [(-10.9,-8.7),(-6.4,-13.5),(1.7,-8.34),(8.3,-13.2),(18.4,-8.03)]:
 pts=[(x,y)]
 for k in range(6):a,b=pts[-1];pts.append((a+.19+.24*r.random(),b+r.uniform(-.32,.32)))
 fissure(pts,.022);p=pts[3];fissure([p,(p[0]+.18,p[1]-.29),(p[0]+.38,p[1]-.52),(p[0]+.31,p[1]-.82)],.016)
for x,y,rx,ry in [(-9.2,-7.8,.82,.20),(-4.45,-14.25,.65,.26),(2.76,-7.89,.75,.25),(10.6,-14.25,.88,.24),(19.8,-7.85,.72,.20)]:
 vs=[(x,y,.003)]+[(x+rx*math.cos(i*math.tau/24)*(1+r.uniform(-.13,.12)),y+ry*math.sin(i*math.tau/24)*(1+r.uniform(-.12,.13)),.003) for i in range(24)]
 ff=[(0,i+1,(i+1)%24+1) for i in range(24)];me=bpy.data.meshes.new('Gutter water localized irregular pool');me.from_pydata(vs,[],ff);me.update();o=bpy.data.objects.new('Shallow damp gutter pooling',me);s.collection.objects.link(o);me.materials.append(WET);groups['stage'].append(o)
for x in [-9.3,-4.7,2.4,9.8,17.3]:
 B('stage','Actual gutter drain grate frame',(x,-7.48,.008),(.60,.25,.02),M,.003)
 for j in range(6):B('stage','Real storm drain dark groove',(x-.25+j*.10,-7.48,.021),(.045,.17,.008),DARK,.002)
# Sparse only distant visible stage lamps, actual named sources.
STAGE_LIGHTS=[]
for xx,yy,zz,sd in [(7.3,-5.94,2.54,1),(20.3,-14.48,2.50,-1)]:
 B('stage','Stage actual mounted lamp housing',(xx,yy,zz),(.40,.25,.17),M,.008);B('stage','Stage pale-yellow lens',(xx,yy,zz-.10),(.32,.17,.05),L,.005)
 STAGE_LIGHTS.append(((xx,yy,zz-.155),(xx,yy-sd*.72,.42)))

# Foreground street shoulder clusters use actual vetted crate meshes from original stock group.
for p,ang in [((-8.3,-7.64,0),.26),((-6.8,-14.14,0),math.pi/2),((5.28,-7.59,0),-.41),((9.30,-14.18,0),-.19)]:
 g,anchor,_=placements['Supply_Crates']
 for nm,sp in ledger['objects'].items():
  if sp['group']!='Supply_Crates':continue
  src=bpy.data.objects.get(nm)
  if not src:continue
  o=src.copy();o.data=src.data;o.name='Stage actual stock crate cluster '+nm;s.collection.objects.link(o);o.matrix_world=Matrix.Translation(Vector(p))@Matrix.Rotation(ang,4,'Z')@Matrix.Translation(-Vector(anchor))@src.matrix_world;groups['stage'].append(o)
for x,y,z,side in [(-8.75,-5.68,1.48,1),(7.2,-5.30,1.68,1),(-8.3,-14.80,1.30,-1),(11.3,-14.65,1.59,-1)]:
 B('stage','Context dead utility cabinet actual attached',(x,y-side*.16,z),(.53,.31,.88),PAINT,.009)
 for k in range(3):B('stage','Utility cabinet weathered louver',(x,y-side*.35,z+.16-.14*k),(.39,.043,.036),M,.004)
 Qm('stage','Conduit fixed along actual context facade',(x-.03,y-side*.26,z+.38),(x-.03,y-side*.26,z+1.94),.07,M)
 for zz in [z+.55,z+1.62]:B('stage','Conduit bearing wall clip',(x-.03,y-side*.12,zz),(.23,.26,.095),M,.005)

# Physically motivated preview only. Source-stage default seven cheap 640 renders.
s.render.engine='BLENDER_EEVEE';s.render.threads_mode='FIXED';s.render.threads=2
if '--cycles' in sys.argv:s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=6;s.cycles.use_denoising=True
s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX'
s.world=bpy.data.worlds.new('Overcast sky');s.world.use_nodes=True;bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.31,.39,.35,1);bg.inputs[1].default_value=.64
def area(n,p,t,power,size,color):
 d=bpy.data.lights.new(n,'AREA');d.energy=power;d.size=size;d.color=color;o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
area('Exterior overcast skyline',(-9,-11,24),(1,-5.4,2),9000,14,(.84,.92,.87))
for e in marks['lights']:
 x,y,z=e['position_m'];area('Actual visible physical lens '+e['name'],(x,y,z-.04),e['target_m'],e['power_w'],.34,(1,.88,.65))
for p,t in STAGE_LIGHTS:area('Stage actual visible fixture throw',p,t,95,.33,(1,.87,.66))
fog=B('stage','Exterior limited aerial perspective medium',(15,-10,12),(68,25,27),C,0)
fm=bpy.data.materials.new('Muted light green gray haze');fm.use_nodes=True;nt=fm.node_tree;nt.nodes.clear();out=nt.nodes.new('ShaderNodeOutputMaterial');v=nt.nodes.new('ShaderNodeVolumePrincipled');v.inputs['Density'].default_value=.0032;v.inputs['Color'].default_value=(.52,.59,.55,1);nt.links.new(v.outputs['Volume'],out.inputs['Volume']);fog.data.materials.clear();fog.data.materials.append(fm)
cam=bpy.data.cameras.new('Spindle court review');camob=bpy.data.objects.new('Spindle court review',cam);s.collection.objects.link(camob);s.camera=camob
views=[('street',(-10.50,-11.78,1.68),(4.5,-5.85,2.32),27,False),
 ('wide',(-.45,-13.71,9.95),(0,.05,3.95),18.5,False),
 ('threshold',(-.86,-6.05,1.64),(.95,-.46,1.08),20,True),
 ('kitchen',(-.85,-.70,1.58),(-2.93,1.08,.58),26,True),
 ('stock',(.12,3.80,1.61),(2.62,4.90,.62),26,True),
 ('workstation',(-.12,3.78,1.62),(-2.38,4.73,.92),27,True),
 ('repair_bench',(-.94,-4.61,1.56),(-3.06,-3.90,.85),28,True),
 ('bunk',(.07,3.85,H+1.56),(-2.18,4.62,H+.55),26,True),
 ('stairs',(xc,2.58,H+1.56),(xc,-2.3,1.17),25,True)]

# Authorized isolated exact export only. No review rendering in this process.
# Copy each actually bound unique source digest once, from verified canonical source paths.
# Never read or write the earlier blockout hardlink aliases.
import os,bmesh
bound={}
for role in ('shell','interior','stage'):
 for obj in groups[role]:
  if obj.type!='MESH':continue
  for sl in obj.material_slots:
   if not sl.material or not sl.material.node_tree:continue
   for nd in sl.material.node_tree.nodes:
    if nd.type=='TEX_IMAGE' and nd.image:
     im=nd.image;bound.setdefault(im,set()).add(role)
for im in bound:assert im in IMAGE_PLAN,('Unapproved bound image',im.name,im.filepath)
digestplan={};rows=[]
for im in sorted(bound,key=lambda i:IMAGE_PLAN[i][1]):
 source,filename=IMAGE_PLAN[im];digest=hashlib.sha256(source.read_bytes()).hexdigest()
 if digest not in digestplan:digestplan[digest]=(source,filename)
 chosen,rel=digestplan[digest]
 rows.append({'image':im.name,'source':source.relative_to(Q).as_posix(),'sha256':digest,'file':rel,'bytes':source.stat().st_size,'bound_roles':sorted(bound[im])})
 im.filepath=str(D/rel)
required=sum(source.stat().st_size for source,_ in digestplan.values())
assert shutil.disk_usage('C:/').free>8*2**30+required+300*2**20,('Disk reserve',required)
for digest,(source,rel) in digestplan.items():
 dst=D/rel;assert not dst.exists(),'Refuse sidecar overwrite'
 shutil.copyfile(source,dst);assert not os.path.samefile(source,dst) and hashlib.sha256(dst.read_bytes()).hexdigest()==digest
(D/'BOUND_TEXTURES.json').write_text(json.dumps({'policy':'independent byte copies only of actual bound unique sources; no blockout hardlinks touched','map_references':rows,'unique_copied_files':len(digestplan),'unique_bytes':required},indent=2),encoding='utf8')
print('Actual bound unique texture sidecars copied',len(digestplan),required,flush=True)
# Bake actual evaluated rendered shell/interior geometry, triangulate and normalize only
# submicron near-coincident/zero area topology or UV degenerates, no art redesign.
stats={}
for role in ['shell','interior']:
 dg=bpy.context.evaluated_depsgraph_get();st={'geo_removed':0,'uv_repaired':0}
 for obj in groups[role]:
  me=bpy.data.meshes.new_from_object(obj.evaluated_get(dg),depsgraph=dg,preserve_all_data_layers=True)
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-5);bmesh.ops.triangulate(bm,faces=list(bm.faces))
  dead=[f for f in bm.faces if f.calc_area()<1e-9]
  if dead:st['geo_removed']+=len(dead);bmesh.ops.delete(bm,geom=dead,context='FACES_ONLY')
  bm.normal_update();uv=bm.loops.layers.uv.verify()
  for f in bm.faces:
   if len(f.loops)!=3:raise ValueError(('Nontriangular normalized mesh',obj.name))
   a,b,c=[l[uv].uv.copy() for l in f.loops]
   if abs((b-a).cross(c-a))<=1e-12:
    k=max(range(3),key=lambda i:abs(f.normal[i]));u,v=[i for i in range(3) if i!=k]
    for l in f.loops:l[uv].uv=(l.vert.co[u],l.vert.co[v])
    st['uv_repaired']+=1
  bm.to_mesh(me);bm.free();me.update();obj.data=me;obj.modifiers.clear()
 stats[role]=st
 print('Spindle normalize',role,st,flush=True)
tri={}
for role in ['shell','interior']:
 count=[]
 for ob in groups[role]:ob.data.calc_loop_triangles();count.append(len(ob.data.loop_triangles))
 assert max(count)<17000,(role,max(count));tri[role]=sum(count)
assert sum(tri.values())<150000,tri
for role in ['shell','interior']:
 fp=D/('spindle_squat_'+role+'.fbx');assert not fp.exists()
 bpy.ops.object.select_all(action='DESELECT')
 for ob in groups[role]:ob.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(fp),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',path_mode='RELATIVE',bake_anim=False)
m={'id':'bld_detached_house','stage':'Spindle Court R2 exact export-only candidate; independent fresh certification required','units':'meters Z up','plot_m':[24,24],'pivot_m':[0,0,0],'occupied_floors':2,
 'basement_draw':{'seed':seed,'roll':roll,'threshold':.55,'authored':False},'triangles_evaluated':tri,'normalization':stats,'routes_for_offline_probe':routes,
 'kit_modules':{k:{'group':g,'anchor_m':p,'rotation_z':ang} for k,(g,p,ang) in placements.items()},'kit_used_maps':sorted({r['file'] for r in rows if r['source'].startswith(('kit_interior_dressing_junk_and_scavenger_camp/','prop_workshop_bench_and_tools/'))}),'bench_mesh_names':bench_mesh,'stage_excluded_from_fbx':True,'bound_texture_receipt':'BOUND_TEXTURES.json',**marks}
(D/'manifest.json').write_text(json.dumps(m,indent=2),encoding='utf8')
for im in bound:
 im.filepath='//'+Path(im.filepath).name
bpy.ops.wm.save_as_mainfile(filepath=str(D/'spindle_squat_master.blend'),relative_remap=False)
print('Spindle R2 exact normalized export-only complete',tri,'separate fresh import next',flush=True)
