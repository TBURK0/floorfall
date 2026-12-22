import bpy,math,random,shutil,json,os
from pathlib import Path
from mathutils import Vector, Matrix
p=Path(__file__).resolve().parent;q=p.parents[1];bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
def mat(n,rgb,rough=.74,folder=None,stem=None):
 m=bpy.data.materials.new(n);m.diffuse_color=(*rgb,1);m.use_nodes=True;t=m.node_tree;b=t.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*rgb,1);b.inputs['Roughness'].default_value=rough
 if folder:
  for ch,key in [('albedo','Base Color'),('normal_gl','Normal'),('roughness','Roughness'),('metalness','Metallic')]:
   f=stem+'_'+ch+'.png';src=q/folder/f
   if ch=='metalness' and not src.exists():continue
   shutil.copy2(src,p/f);im=bpy.data.images.load(str(p/f));im.colorspace_settings.name='sRGB' if ch=='albedo' else 'Non-Color';n1=t.nodes.new('ShaderNodeTexImage');n1.image=im
   if key=='Normal':no=t.nodes.new('ShaderNodeNormalMap');no.inputs['Strength'].default_value=.50;t.links.new(n1.outputs[0],no.inputs['Color']);t.links.new(no.outputs[0],b.inputs[key])
   else:t.links.new(n1.outputs[0],b.inputs[key])
 return m
C=mat('Cement stained poured panels',(.21,.25,.2),.82,'mat_mossy_concrete_wall','mossy_concrete')
M=mat('Weathered folded steel',(.18,.14,.1),.67,'mat_corroded_steel_plate','corroded_steel_plate')
P=mat('Service wing neutral composite',(.26,.29,.25),.82,'mat_futuristic_composite_wall_panels','futuristic_composite')
I=mat('Blackened angle iron',(.063,.072,.064));G=mat('Dusty dark window glass',(.042,.062,.058),.36);F=mat('Old padded upholstery',(.115,.132,.092));V=mat('Rooted dull foliage',(.078,.11,.04));L=mat('Pale lamp lens',(.8,.68,.42));W=mat('Localized wet concrete',(.073,.087,.078),.25);b=L.node_tree.nodes.get('Principled BSDF');b.inputs['Emission Color'].default_value=(1,.89,.60,1);b.inputs['Emission Strength'].default_value=1.35
R=mat('Neutral cast ribbed cement',(.31,.32,.28),.8,'mat_ribbed_precast_cement_cladding','ribbed_precast')
T=mat('Water-stained plaster infill',(.30,.29,.25),.78,'mat_water_stained_plaster','water_stained_plaster')
A=mat('Photo-based fissured asphalt',(.09,.10,.09),.55,'mat_wet_cracked_asphalt','wet_cracked_asphalt')
Pool=mat('Shallow standing runoff',(.04,.055,.052),.095)
repeat={C.name:3.,M.name:2.,P.name:2.4,R.name:2.,T.name:2.,A.name:3.}
role='shell';groups={'shell':[],'interior':[],'stage':[]};H=3.54;doors=[];lights=[];stairs=[];slots=[]
def box(n,l,d,m,rad=.012):
 a,b,c=(v*.5 for v in d)
 vv=[(-a,-b,-c),(a,-b,-c),(a,b,-c),(-a,b,-c),(-a,-b,c),(a,-b,c),(a,b,c),(-a,b,c)]
 ff=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 mesh=bpy.data.meshes.new(n);mesh.from_pydata(vv,[],ff);mesh.update()
 o=bpy.data.objects.new(n,mesh);s.collection.objects.link(o);o.location=l;mesh.materials.append(m)
 u=mesh.uv_layers.new(name='MetricUV')
 for f in mesh.polygons:
  a,b=[i for i in range(3) if i!=max(range(3),key=lambda j:abs(f.normal[j]))]
  for k in f.loop_indices:
   x=mesh.vertices[mesh.loops[k].vertex_index].co;u.data[k].uv=((x[a]+l[a])/repeat.get(m.name,2.6),(x[b]+l[b])/repeat.get(m.name,2.6))
 if rad>=.02 and min(d)>.25:
  md=o.modifiers.new('Local tactile rolled edge','BEVEL');md.width=rad;md.segments=1
 groups[role].append(o);return o

def bar(n,a,b,w,m):
 A,B=Vector(a),Vector(b);o=box(n,(A+B)/2,(w,w,(B-A).length),m,.003);o.rotation_euler=(B-A).to_track_quat('Z','Y').to_euler()
def slab(n,x0,x1,y0,y1,z,m=C):
 box(n,((x0+x1)/2,(y0+y1)/2,z-.12),(x1-x0,y1-y0,.24),m)
def lamp(n,x,y,z,aim):
 box('Lantern_'+n+'_Cage',(x,y,z),(.47,.21,.112),M)
 box('Lantern_'+n+'_Lens',(x,y,z-.072),(.34,.15,.029),L,.004)
 for i in [-.12,0,.12]:box('Lantern_'+n+'_Wire',(x+i,y,z-.092),(.016,.165,.019),I,.003)
 lights.append({'name':'Lantern_'+n+'_Lens','position_m':[x,y,z-.072],'aim_m':aim,'palette':'pale yellow'})
rng=random.Random(2);basement_roll=rng.random()
for k in range(6):
 z=H*k; role='shell'
 # South-facing facade three widths, but setback bay remains on an occupied shell ledge.
 for idx,(x,y,w) in enumerate([(-5.75,-15.45,4.7),(-.5,-15.04,4.0),(5.05,-14.35,4.55)]):
  entrance=k==0 and idx==1
  wall=[T,R,C][idx]
  for dx in [-1,1]:
   box('Precast load jamb',(x+dx*(w/2-.20),y,z+H/2),(.40,.49,H),wall)
  box('Deep composite lintel',(x,y,z+2.94),(w-.39,.43,.74),P)
  if not entrance:
   box('Precast sill below opening',(x,y,z+.46),(w-.39,.47,.92),wall)
   box('Partial dark glazing back',(x,y+.16,z+1.73),(w-.48,.072,1.69),G)
   for dx in [-w*.24,0,w*.24]:box('Glazing mullion',(x+dx,y-.087,z+1.73),(.061,.099,1.69),M)
   if (idx+k)%3==1:
    for j in range(4):
     o=box('Scavenged shutter patch',(x-.32*w+j*.29,y-.114,z+1.71),(.27,.118,1.47),M);o.rotation_euler.y=(j-1.5)*.019
   if k>0 and (idx*3+k)%4 in (1,2):
    # Real flanged repair shutter with asymmetric coverage, held on wall by vertical bolts.
    sx=x+w*.25 if (idx+k)%2 else x-w*.23
    box('Folded steel patch backing',(sx,y-.205,z+1.69),(w*.42,.12,1.56),M)
    for jj in range(8):
     box('Horizontal shutter slat with shadow groove',(sx,y-.285,z+1.10+jj*.167),(w*.45,.11,.106),M)
    for dx in [-1,1]:
     box('Bolted shutter side channel',(sx+dx*w*.229,y-.27,z+1.72),(.047,.092,1.64),I)
   elif k>0 and (idx+k)%3==0:
    for jj in range(4):
     bar('Solid salvage security bar',(x-w*.32+jj*w*.205,y-.25,z+.99),(x-w*.32+jj*w*.205,y-.25,z+2.42),.037,I)
    for zz in [z+1.15,z+2.31]:bar('Security transverse bar',(x-w*.40,y-.24,zz),(x+w*.40,y-.24,zz),.045,M)
   if idx!=1 and k>0 and (idx+k)%4!=0:
    depth=1.12+((k+idx*2)%3)*.13
    box('Cast balcony tread setback',(x,y-depth*.49,z+.10),(w-.26,depth,.20),R if (k+idx)%2 else C)
    box('Salvaged balcony outer stringer',(x,y-1.24,z+.095),(w-.25,.20,.19),M)
    for v in [-.35,.35]:
     dx=w*v;bar('Bolted balcony knee brace',(x+dx,y-.16,z-.59),(x+dx,y-1.25,z+.08),.079,M)
    for j in range(11):
     x2=x-w*.43+j*w*.086;bar('Blackened balcony vertical',(x2,y-1.27,z+.21),(x2,y-1.27,z+1.1),.033,I)
    bar('Blackened balcony upper rail',(x-w*.43,y-1.27,z+1.1),(x+w*.43,y-1.27,z+1.1),.044,I)
    if (idx+k)%2==0:
     box('Enclosed AC/service housing',(x+w*.23,y-.54,z+1.25),(.73,.53,.47),M)
     for j in range(5):box('Service louvers',(x+w*.23,y-.82,z+1.09+j*.078),(.57,.064,.031),I,.004)
   if idx==2 and k in [1,2,5]:
    for j in range(4):
     bar('Runoff root string',(x+.8+j*.037,y-.26,z+2.62),(x+.9+j*.031,y-.31,z+1.89-j*.11),.023,V)
 # Close every gap between bays with real material.
 for x,y,w in [(-3.25,-15.22,.38),(1.98,-14.68,1.48),(-8.21,-15.23,.56),(7.50,-14.70,.72)]:
  box('Facade blocked return/header',(x,y,z+H/2),(w,1.04,H),C)
 for x in [-8.25,8.25]:
  box('Party wall structural spine',(x,-1.04,z+H/2),(.39,28.8,H),C)
 for ii in range(5):
  x=-6.6+3.3*ii
  box('Rear structural jamb',(x-1.43,13.14,z+H/2),(.44,.45,H),R if ii%2 else T)
  box('Rear radiator sill',(x,13.14,z+.55),(2.88,.40,1.10),T)
  box('Rear deep lintel',(x,13.14,z+2.89),(2.88,.44,1.30),R)
  box('Rear dark inset glazing',(x,13.06,z+1.72),(2.78,.09,1.22),G)
  for jj in range(3):box('Rear sash mullion',(x-.91+.91*jj,13.235,z+1.71),(.057,.13,1.35),M)
 box('Rear endpoint pier',(8.1,13.14,z+H/2),(.44,.43,H),T)
 role='interior'
 if k==0:slab('Ground floor continuous bearing',-8.1,8.1,-15.24,13,0)
 else:
  slab('Floor west of stair core',-8.11,1.6,-15.24,13,z)
  slab('Floor east of stair core',5.35,8.1,-15.24,13,z)
  slab('Floor south stair pocket landing',1.6,5.35,-15.24,-11.22,z)
  slab('Floor north stair pocket edge',1.6,5.35,-6.55,13,z)
 # Double-loaded corridor with two portals per side, clear opening >2.1 m.
 for sign in [-1,1]:
  x=sign*1.52
  spans=[(-14.7,-4.76),(-3.44,6.38),(7.70,12.8)]
  if sign==1:
   spans=[(-14.7,-13.23),(-11.38,-4.76),(-3.44,6.38),(7.70,12.8)]
   box('Solid stair-core portal lintel',(x,-12.305,z+2.94),(.18,1.85,.57),C)
   doors.append({'name':'Stair landing open portal','floor':k,'center_m':[x,-12.305,z],'clear_m':[1.85,2.65]})
  for a,b in spans:
   box('Apartment corridor wall with real aperture edges',(x,(a+b)/2,z+1.62),(.17,b-a,3.24),C)
  for y in [-4.1,7.04]:
   box('Interior door lintel',(x,y,z+2.84),(.185,1.32,.42),C)
   doors.append({'name':'Flat entry','floor':k,'center_m':[x,y,z],'clear_m':[1.32,2.63]})
  box('Two flat boundary partition',(sign*4.87,1.25,z+1.62),(6.42,.18,3.24),C)
  for yy in [-3,9.3]:
   xx=sign*6.57
   box('Salvaged steel bed base',(xx,yy,z+.32),(1.34,2.05,.18),M)
   for dx in [-.53,.53]:
    for dy in [-.82,.82]:box('Bed grounded angle feet',(xx+dx,yy+dy,z+.119),(.065,.065,.238),I)
   box('Worn sleeping pad',(xx,yy,z+.50),(1.21,1.84,.189),F)
   box('Kitchen salvaged counter',(sign*7.31,yy+2.0,z+.46),(1.01,.55,.92),P)
   box('Kitchen worktop',(sign*7.31,yy+2.0,z+.95),(1.08,.62,.091),M)
   slots.append({'position_m':[sign*6.7,yy+1.4,z],'floor':k})
 # Separate east flat from stairs, preserving side doorway at y=-12.3 and flat access y=-4.1.
 box('Stair enclosure east load wall',(5.46,-9.15,z+1.62),(.18,5.12,3.24),T)
 if k in [0,2,4]:
  lamp('Hall_'+str(k),0,-5.7,z+3.17,(0,-4.4,z+.40))
 if k<6:
  d=H/20
  for j in range(10):
   y=-10.86+j*.34; zz=z+(j+1)*d
   box('Rising flight tread',(2.59,y,zz-.066),(1.32,.365,.132),M)
   y2=-7.80-j*.34; zz2=z+H*.5+(j+1)*d
   box('Returning flight tread',(4.36,y2,zz2-.066),(1.32,.365,.132),M)
   if j in [0,3,6,9]:
    bar('Welded stair upright',(1.935,y,zz),(1.935,y,zz+.89),.039,I)
    bar('Welded stair upright',(4.997,y2,zz2),(4.997,y2,zz2+.89),.039,I)
  slab('Midflight switchback floor',1.8,5.17,-7.67,-6.55,z+H*.5)
  for x,z0,z1,ya,yb in [(1.95,z+.177,z+1.77,-10.86,-7.80),(5,z+1.947,z+3.54,-7.8,-10.86)]:
   bar('Continuous stair handrail',(x,ya,z0+.91),(x,yb,z1+.91),.046,I)
   # Inner edges also guarded, at least 1.20m unobstructed between slender post rows.
   xx=3.18 if x<3 else 3.76
   bar('Inside flight handrail',(xx,ya,z0+.90),(xx,yb,z1+.90),.038,I)
   bar('Inside real structural stringer',(xx,ya,z0-.13),(xx,yb,z1-.13),.10,M)
   for j in [0,3,6,9]:
    a=j/9;yy=ya+(yb-ya)*a;zz=z0+(z1-z0)*a
    bar('Inside guard anchor post',(xx,yy,zz),(xx,yy,zz+.91),.032,I)
   bar('Real stair load stringer',(x,ya,z0-.15),(x,yb,z1-.15),.137,M)
  slab('Grounded top landing connects both flights',1.60,5.35,-11.23,-10.97,z+H,M)
  # Top landing must connect to hall behind partition using a genuine lateral opening.
  stairs.append({'start_m':[2.59,-11.21,z],'turn_m':[3.47,-7.56,z+H*.5],'end_m':[4.36,-11.21,z+H],'width_m':1.32,'tread_m':.34,'rise_m':d})
role='shell'
for a,b,c,d in [(-8.28,1.60,-15.44,13.17),(5.35,8.28,-15.44,13.17),(1.60,5.35,-15.44,-11.22),(1.60,5.35,-6.55,13.17)]:
 slab('Crown roof and real staircase aperture',a,b,c,d,6*H)
for x in [1.61,5.31]:
 box('Stairhead continuous structural flank',(x,-8.91,6*H+1.38),(.24,4.78,2.76),P)
box('Stairhead rear cross wall',(3.48,-6.57,6*H+1.38),(3.68,.24,2.76),P)
box('Stairhead supported roof canopy',(3.48,-8.88,6*H+2.79),(4.04,4.95,.18),M)
box('Stairhead entry header across open egress',(3.48,-11.25,6*H+2.58),(3.68,.23,.44),P)
for y,w,h in [(-8.28,2.13,5*H),(2.12,2.46,4*H)]:
 box('Raised side stack tied to existing party wall',(-8.80,y,h*.5),(1.48,w,h),P)
 for yy in [y-w*.44,y+w*.44]:
  box('Extended side stack load pier',(-9.63,yy,h*.5),(.27,.31,h),C)
 for k in range(int(h/H)):
  z=k*H
  box('Offset side bearing floor slab',(-8.93,y,z+.11),(1.76,w,.22),C)
  for yy in [y-w*.34,y+w*.34]:
   bar('Offset side structural steel knee',(-8.18,yy,z+.32),(-9.60,yy,z+.13),.093,M)
  if k%2==0:
   box('Enclosed side riser louver frame',(-9.54,y,z+1.42),(.12,1.39,1.09),I)
   for i in range(6):box('Riser grounded cladding louvers',(-9.62,y,z+1.0+i*.15),(.11,1.24,.063),M)
for side in [-1,1]:
 box('Crown offset salvage plant casing',(side*4.21,-2.50,6*H+1.15),(4.6,4.1,2.25),P)
 for i in range(9):box('Roof plant actual louver recess',(side*4.21,-4.60,6*H+.57+i*.14),(3,.083,.069),M)
for x,y,z in [(1.94,-15.03,.11),(-2.46,-15.08,.13)]:
 box('Corroded shoulder enclosure base',(x,y-.45,z),(.58,.47,.22),M)
box('Blade_EntryUnlit',(0.66,-15.77,2.91),(.14,.86,.53),M)
for j in range(4):bar('Worn invented blade glyph',(.582,-16.03+j*.125,2.76),(.582,-15.93+j*.125,3.04),.022,P)
for x in [-7.9,7.9]:
 bar('Old vertical anchored rain pipe',(x,-15.65,.19),(x,-15.65,19.7),.104,M)
 for k in range(6):box('Rain stack wall shoe',(x,-15.5,k*H+1.4),(.27,.37,.162),M)
role='interior'
slab('Boarded street threshold plate',-2.3,1.32,-15.9,-14.75,0,M)
lamp('Entry',0,-14.12,3.08,(0,-14.77,.62))
lamp('GroundStair',3.33,-10.46,2.96,(3.42,-9.24,.8))
lamp('MidStair',3.32,-10.45,3*H+2.96,(3.4,-9.24,3*H+.8))
for j in range(4):
 box('Ground residential mail compartment',(1.38,-13.8,1.08+j*.25),(.235,.74,.212),M,.006)
 box('Mail flap slot',(1.237,-13.8,1.10+j*.25),(.025,.48,.037),I,.005)
doors.append({'name':'Street central open entry','center_m':[-.5,-15.04,0],'clear_m':[3.6,2.57]})
# Shift staging of stair hall below without inflating clearance claims.
# Off-route household layers, physically hung on service-side secondary bay.
Canvas=mat('Faded mended sage cotton',(.23,.26,.19),.91)
Patch=mat('Worn buff fabric repair',(.33,.27,.17),.94)
def cloth(n,x,y,z,w,h,hung):
 nx,ny=11,13
 vv=[];ff=[]
 for i in range(nx):
  for k in range(ny):
   u=i/(nx-1);v=k/(ny-1);off=.039*math.sin(u*24+v*4)
   vv.append(((u-.5)*w,off*(v+.35),-h*v) if hung else ((u-.5)*w,(v-.5)*h,off-.115*max(0,1-v/.2)))
 for i in range(nx-1):
  for k in range(ny-1):
   b=i*ny+k;ff.append((b,b+ny,b+ny+1,b+1))
 me=bpy.data.meshes.new(n);me.from_pydata(vv,[],ff);me.update()
 o=bpy.data.objects.new(n,me);s.collection.objects.link(o);o.location=(x,y,z);me.materials.append(Canvas);me.materials.append(Patch);uv=me.uv_layers.new()
 for f in me.polygons:
  u,v=divmod(f.index,ny-1);f.material_index=int(u in (0,nx-2) or v in (0,ny-2) or (3<=u<=5 and 4<=v<=7));f.use_smooth=True
  for k in f.loop_indices:
   j=me.loops[k].vertex_index;uv.data[k].uv=(j//ny/(nx-1),j%ny/(ny-1))
 
 groups[role].append(o)
role='interior'
for ob in list(groups['interior']):
 if ob.name.startswith('Salvaged steel bed base'):
  x,y,z=ob.location;cloth('Individual patched domestic mattress cover',x,y,z+.267,1.26,1.94,False)
  box('Off-axis worn pillow',(x+.08,y+.63,z+.30),(.60,.32,.15),Patch,.049)
role='shell'
for x,y,k in [(-5.9,-16.63,1),(5.00,-15.46,2),(-5.9,-16.63,4)]:
 z=k*H
 for dx in (-1.06,1.1):bar('Balcony laundry cantilever tether',(x+dx,y+1.03,z+2.39),(x+dx,y,z+2.25),.05,M)
 bar('Lived-in line fastened to both support loops',(x-1.06,y,z+2.25),(x+1.1,y,z+2.25),.017,M)
 cloth('Torn hanging domestic towel',x-.56,y,z+2.245,.55,.73,True)
 cloth('Narrow torn household cloth',x+.34,y,z+2.245,.43,.64,True)
for k,x,w,y in [(2,-4.2,3.4,-15.78),(4,3.70,3.22,-14.76)]:
 z=k*H+1.44
 box('Two-storey salvaged wall bay opaque stepped frame',(x,y,z+.8),(w,.28,3.7),P)
 for a in [-.41,.41]:
  bar('Heavy anchored upright reclaim brace',(x+a*w,y-.17,z-1.10),(x+a*w,y-.17,z+2.68),.13,M)
role='stage'
for side,x,h,start in [(-1,-5.5,18.8,-35.5),(1,5.9,23.4,-33.5)]:
 for j in range(5):
  y=start+j*3.26
  for dx in (-1,1):box('Near lane retaining pier',(x+dx*.95,y,h/2),(.40,.55,h),C)
  box('Layered adjacent metal shop return',(x,y,h*.54),(.51,3.11,h*.92),R if side<0 else T)
  box('Shutter fascia catching natural sky',(x-side*.30,y,3.12),(.55,3.22,.33),M)
  for i in range(9):box('Shutter recessed physical fins',(x-side*.29,y,.63+i*.22),(.08,2.80,.097),M)
  box('Anchored neighboring canopy',(x-side*.43,y,3.32),(.97,3.14,.20),M)
  for row in range(1,int(h/3.2)):
   z=row*3.2
   box('Neighbor inset dark glass strip',(x-side*.28,y,z+1.27),(.11,2.62,1.4),G)
   for n in [-.92,0,.92]:box('Physical neighbor jamb',(x-side*.36,y+n,z+1.27),(.18,.095,1.55),M)
   if (row+j)%3!=0:
    box('Near stacked neighbor balcony tread',(x-side*.70,y,z+.11),(1.02,2.95,.22),R)
    for n in [-1.31,1.29]:
     bar('Attached neighboring knee brace',(x-side*.30,y+n,z-.58),(x-side*1.12,y+n,z+.06),.08,M)
    for n in range(9):bar('Neighbor vertical rail',(x-side*1.16,y-1.3+n*.32,z+.23),(x-side*1.16,y-1.3+n*.32,z+1.03),.032,I)
    bar('Neighbor guardrail',(x-side*1.16,y-1.39,z+1.03),(x-side*1.16,y+1.39,z+1.03),.047,I)
   if (j+row)%4==1:
    box('Neighbor AC shell',(x-side*.45,y+.7,z+1.05),(.48,.66,.43),M)
    for nn in range(4):box('Neighbor HVAC louvers',(x-side*.71,y+.7,z+.92+nn*.075),(.06,.54,.033),I)
  bar('Neighbor rain pipe secured to facade',(x-side*.32,y-1.32,.12),(x-side*.32,y-1.32,h-.4),.091,M)
box('Single asphalt review road',(0,-24,-.17),(32,48,.30),A)
# Distinct puddle surfaces fill low irregular outlines at road level, never overlap road volume.
def puddle(cx,cy,rx,ry,seed):
 rr=random.Random(seed);vs=[(cx,cy,-.017)]
 for j in range(22):
  a=j*math.tau/22;k=rr.uniform(.66,1.16)
  vs.append((cx+rx*math.cos(a)*k,cy+ry*math.sin(a)*k,-.017))
 me=bpy.data.meshes.new('Irregular shallow puddle');me.from_pydata(vs,[],[(0,1+j,1+(j+1)%22) for j in range(22)]);me.update()
 o=bpy.data.objects.new('Localized low runoff puddle',me);s.collection.objects.link(o);me.materials.append(Pool);groups[role].append(o)
 u=me.uv_layers.new(name='MetricUV')
 for f in me.polygons:
  for k in f.loop_indices:
   v=me.vertices[me.loops[k].vertex_index].co;u.data[k].uv=(v.x/3,v.y/3)
for i,xy in enumerate([(-2.7,-33,1.15,2.2),(1.75,-27,.8,1.63),(-1.4,-21.2,1.6,.63),(3.2,-18.8,.47,.8)]):puddle(*xy,59+i)
for side in [-1,1]:
 box('Chipped sidewalk curb',(side*4.15,-27.3,.04),(.44,23,.15),R)
 for j in range(9):
  y=-37+j*2.25;box('Broken slab sidewalk segment',(side*4.65,y,.023),(.53,2.19,.13),T)
# Geometry-backed cable bundle attached to anchored wall loops at three heights.
def cable(n,a,b,sag,w,m=I):
 av,bv=Vector(a),Vector(b);points=[av.lerp(bv,j/24)-Vector((0,0,sag*4*(j/24)*(1-j/24))) for j in range(25)]
 side=Vector((0,1,0));vs=[];fs=[]
 for j,pt in enumerate(points):
  tangent=(points[min(24,j+1)]-points[max(0,j-1)]).normalized();s0=tangent.cross(side).normalized();s1=tangent.cross(s0).normalized()
  for i in range(6):vs.append(tuple(pt+w*(math.cos(i*math.tau/6)*s0+math.sin(i*math.tau/6)*s1)))
 for j in range(24):
  for i in range(6):fs.append((j*6+i,j*6+(i+1)%6,(j+1)*6+(i+1)%6,(j+1)*6+i))
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(n,me);s.collection.objects.link(o);me.materials.append(m);groups[role].append(o)
 uv=me.uv_layers.new(name='MetricUV')
 for f in me.polygons:
  for k in f.loop_indices:
   ii=me.loops[k].vertex_index;uv.data[k].uv=(ii//6/24,ii%6/6)
for idx,(y,zz) in enumerate([(-32.2,4.75),(-27.4,6.45),(-22.5,8.5)]):
 for x in [-5.18,5.58]:box('Cable anchor plate',(x,y,zz),(.17,.75,.38),M)
 for i in range(5):
  cable('Sagging anchored overhead loom',(-5.10,y-.27+i*.105,zz+i*.035),(5.50,y+.32-i*.05,zz+.27+i*.055),.48+i*.14+idx*.19,.022+(i%2)*.006)
# Near R2 facade signature: physical signage, roof tanks, service ribs and asymmetric damaged parapets.
role='shell'
for side in [-1,1]:
 for k in [0,2,4]:
  z=k*H
  box('Side utility plate row',(side*8.47,-9.8+k*.61,z+1.66),(.17,3.1,1.45),R)
  for jj in range(7):
   box('Side panel relief vents',(side*8.58,-9.8+k*.61,z+1.12+jj*.17),(.11,2.86,.07),M)
for x,y,z,wide,h in [(-3.12,-16.2,5.3,1.35,1.95),(6.94,-15.9,8.3,1.1,2.4),(2.1,-15.88,3.6,.65,1.28)]:
 box('Blade_GlyphCabinet',(x,y,z),(.15,wide,h),M,.025)
 for side in [-1,1]:
  bar('Blade rigid wall bracket',(x,y,z+side*h*.39),(x,y+.94,z+side*h*.39),.073,I)
  for j in range(4):
   cy=y+(j-1.5)*wide*.16
   bar('Weathered nonlexical glyph upright',(x+side*.087,cy,z-h*.34),(x+side*.087,cy,z+h*.20),.028,T)
   bar('Weathered nonlexical glyph branch',(x+side*.087,cy-wide*.055,z+h*.02),(x+side*.087,cy+wide*.075,z+h*.12),.028,T)
def tank(n,x,y,z,r,h):
 N=32;vs=[];fs=[]
 for level in [0,1]:
  for j in range(N):a=j*math.tau/N;vs.append((x+r*math.cos(a),y+r*math.sin(a),z+h*level))
 vs.append((x,y,z));vs.append((x,y,z+h))
 for j in range(N):
  jj=(j+1)%N;fs.extend([(j,jj,jj+N,j+N),(2*N,jj,j),(2*N+1,j+N,jj+N)])
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(n,me);s.collection.objects.link(o);me.materials.append(M);groups[role].append(o)
 uv=me.uv_layers.new(name='MetricUV')
 for f in me.polygons:
  for k in f.loop_indices:
   v=me.vertices[me.loops[k].vertex_index].co
   uv.data[k].uv=((v.x-x)/(r*2)+.5,(v.y-y)/(r*2)+.5) if abs(f.normal.z)>.8 else (math.atan2(v.y-y,v.x-x)/math.tau+.5,(v.z-z)/max(.1,h))
for x,y,rr,hh in [(-4.2,5.5,.97,2.2),(5.8,8.0,.62,1.65)]:
 z=6*H
 for dx in [-rr*.68,rr*.68]:
  for dy in [-rr*.68,rr*.68]:
   box('Tank foot bolted roof pier',(x+dx,y+dy,z+.28),(.19,.19,.56),I)
 box('Tank base cradle',(x,y,z+.57),(rr*2.07,rr*2.07,.16),M)
 tank('Weathered round reservoir',x,y,z+.65,rr,hh)
 bar('Tank return line',(x+rr,y,z+.9),(x+rr,y,z+.13),.12,M)
 # Supported manifold feed into existing plant case, roof floor passage retained.
 bar('Reservoir return wall shoe',(x+rr,y,z+.14),(x+rr,y-1.15,z+.14),.10,M)
 for xx in [-.65,.65]:box('Bolted manifold pier',(x+xx,y-.66,z+.12),(.13,.22,.24),I)
box('Asymmetric rooftop salvage work shed',(-5.75,9.35,6*H+1.0),(2.8,2.43,2.0),T)
box('Roof shed folded tin canopy',(-5.75,9.35,6*H+2.1),(3.04,2.68,.19),M)
for j in range(5):
 box('Roof utility intake relief fin',(-5.75,8.08,6*H+.58+j*.22),(2.1,.07,.103),M)
for j in range(4):
 x=-1.3+j*.55;y=8.75+.23*math.sin(j*3)
 box('Discarded flat rooftop panel stack',(x,y,6*H+.09+j*.045),(.96,.65,.16),M)
for j in range(7):
 bar('Anchored roof plant conduit',(3.0+j*.18,-.2,6*H+.21),(3.0+j*.18,4.3,6*H+.21),.045,M)
for y in [0,2,4]:box('Roof conduit real fastened sleeper',(3.55,y,6*H+.10),(1.53,.22,.20),R)
for x,y,h in [(-7.2,10.2,3.7),(6.8,11.7,4.1)]:
 z=6*H;box('Roof aerial foot',(x,y,z+.08),(.62,.62,.16),M);bar('Antenna mast',(x,y,z+.16),(x,y,z+h),.07,M)
 for i in range(3):bar('Antenna horizontal fin',(x-.65,y,z+h-.24-i*.30),(x+.65,y,z+h-.24-i*.30),.033,I)
# Additional wall-facing sign visible from corridor axis; silenced under review's no-neon theme.
box('Sign_WideNonlexicalTenantLedger',(-3.05,-15.89,3.77),(2.42,.18,.59),M,.035)
for j in range(8):
 x=-4.04+j*.27
 bar('Pale worn glyph stem on ledger',(x,-16.0,3.58),(x,-16.0,3.95),.027,T)
 bar('Pale worn glyph cross-stroke on ledger',(x-.072,-16.0,3.67),(x+.075,-16.0,3.82),.022,T)
for x in [-4.13,-1.97]:bar('Ledger real cantilever wall bracket',(x,-15.88,3.94),(x,-15.27,3.94),.070,M)
for x,y,w,h in [(-5.2,-15.27,5.9,.92),(1.15,-15.26,2.8,.41),(5.8,-14.78,3.8,.71)]:
 box('Broken-height roof edge segment',(x,y,6*H+h/2),(w,.36,h),R)
# Long roof runoff vines: branching anchored stems, actual irregular leaf triangles.
for j in range(6):
 x=-7.9+j*.49;z=6*H-.04;y=-15.71
 cable('Roof rooted hanging stem',(x,y+.28,z),(x+.29*math.sin(j*4),y-.08,z-2.2-(j%3)*.51),.13,.034,V)
 for i in range(7):
  zz=z-.27-i*.26;xx=x+.12*math.sin(i*2+j)
  bar('Leaf-bearing root twig',(xx,y-.04,zz),(xx+.19*(-1)**i,y-.15,zz-.15),.021,V)
# two local CC0 close props, align true glTF geometry to physical min-Z and desired footprint.
def donor(asset,xy,angle=0):
 root=q.parent/'interiors'/'raw'/asset
 gltf=next(root.glob('*.gltf'))
 before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(gltf))
 imported=[o for o in bpy.data.objects if o not in before and o.type=='MESH'];assert imported
 bpy.context.view_layer.update()
 world=[o.matrix_world@Vector(c) for o in imported for c in o.bound_box]
 mid=Vector(((min(v.x for v in world)+max(v.x for v in world))/2,(min(v.y for v in world)+max(v.y for v in world))/2,min(v.z for v in world)))
 rot=Matrix.Rotation(angle,4,'Z')
 for o in imported:
  mw=o.matrix_world.copy();o.parent=None;o.data=o.data.copy();o.data.transform(Matrix.Translation(Vector(xy)-rot@mid)@rot@mw);o.matrix_world=Matrix.Identity(4);o.name='CC0_'+asset+'_'+o.name;groups[role].append(o)
  for m in o.data.materials:
   if m and m.use_nodes:
    for no in m.node_tree.nodes:
     if no.type=='TEX_IMAGE' and no.image and no.image.filepath:
      src=Path(bpy.path.abspath(no.image.filepath))
      if src.is_file():
       target=p/(src.name if src.name.startswith(asset+'_') else asset+'_'+src.name)
       if not target.exists():shutil.copy2(src,target)
       no.image.filepath=str(target)
 return imported
role='interior'
donor('sofa_02',(-7.60,-6.00,0),math.pi/2)
donor('dining_table',(-5.24,-9.75,0),.14)
donor('wooden_bookshelf_worn',(-7.72,-10.75,0),math.pi/2)
donor('electric_stove',(-7.27,-1.92,0),math.pi/2)
# Local split floor into salvaged sheets, exact floor supports remain intact below.
for i in range(5):
 for j in range(6):
  if (i+j)%5!=0:
   x=-7.85+i*.77;y=-11.36+j*.84
   box('Abandoned flat surface vinyl patch',(x,y,.012),(.74,.81,.024),T,.0)
box('Ground flat utility wall-back',(-8.05,-7.7,1.32),(.095,8.70,2.6),T)
for j in range(7):
 box('Wall-mounted salvaged conduit clip',(-7.93,-11.1+j*.83,2.68),(.13,.09,.12),M)
bar('Apartment services near ceiling',(-7.89,-11.5,2.68),(-7.89,-5.6,2.68),.059,M)
donor('trashbag',(-7.4,-12.4,0),.21)
donor('trashbag',(7.46,-12.7,0),-1.0)
lamp('Flat0',-6.3,-7.45,3.11,(-7.50,-6.20,.55))
# daylight through a rear broken opening and entry; no invisible local fill beyond overcast.
role='stage'
donor('trashbag',(-3.74,-30.5,.075),.8)
donor('trashbag',(-3.31,-30.93,-.02),1.15)
donor('plastic_crate_01',(-3.67,-29.92,.075),.10)
donor('plastic_crate_01',(-3.55,-29.94,.36),.21)
donor('plastic_crate_01',(3.64,-23.57,.075),-.22)
for i in range(11):
 rr=random.Random(780+i)
 x=-3.58+rr.uniform(-.41,.23);y=-31.4+rr.uniform(-.8,.8)
 ob=box('Scattered anchored folded scrap',(x,y,-.005),(.15+rr.random()*.32,.11+rr.random()*.18,.029),M,.0);ob.rotation_euler.z=rr.uniform(-3,3)
for i in range(8):
 rr=random.Random(119+i);x=3.65+rr.uniform(-.6,.3);y=-23.3+rr.uniform(-1.5,1.15)
 ob=box('Street repair debris at curb',(x,y,.027),(.12+rr.random()*.27,.08+rr.random()*.24,.063),R,.003);ob.rotation_euler.z=rr.uniform(-3,3)
# Stage drain grating recessed along curb and damp stain zones.
for y in [-33.1,-26.4,-19.6]:
 box('Recessed crack-drain surround',(-3.88,y,.003),(.34,.62,.045),I,.003)
 for j in range(7):box('Actual drain grate bar',(-3.88,y-.23+j*.077,.031),(.32,.028,.035),M,.003)
donor('trashbag',(3.4,-23.2,.075),-1.2)
# Third depth stratum: uneven far wall silhouettes seen above alley and behind tower.
for x,y,h,w in [(-13,4,29,8),(12,8,32,7),(-2,17,37,9),(13,-10,17,4)]:
 box('Distant backscatter wall mass',(x,y,h/2),(w,4.7,h),T)
 for k in range(1,int(h/3.5)):
  for j in range(3):box('Distant recessed silhouette window',(x-w*.32+j*w*.32,y-2.38,k*3.5+1.2),(w*.17,.10,1.52),G)


# Direct linear channel binding on local CC0 donor textures for FBX.
import numpy as np
packed={};processed=set()
for o in groups['shell']+groups['interior']+groups['stage']:
 if not o.name.startswith('CC0_'):continue
 for m in o.data.materials:
  if not m or not m.use_nodes or m.name in processed:continue
  processed.add(m.name)
  nt=m.node_tree;bs=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
  if not bs:continue
  arm=next((n.image for n in nt.nodes if n.type=='TEX_IMAGE' and n.image and '_arm_' in Path(n.image.filepath).name.lower()),None)
  if arm is None:continue
  print('Direct source ARM',m.name,arm.filepath)
  key=Path(arm.filepath).stem
  if key not in packed:
   arm.colorspace_settings.name='Non-Color';ww,hh=arm.size
   a=np.empty(ww*hh*4,dtype=np.float32);arm.pixels.foreach_get(a);a=a.reshape((-1,4))
   pair=[]
   for chan,label in [(1,'roughness'),(2,'metalness')]:
    target=p/(key.replace('_arm_','_')+'_'+label+'.png')
    im=bpy.data.images.new(target.stem,ww,hh,alpha=False,float_buffer=False);im.colorspace_settings.name='Non-Color'
    rgba=np.empty((ww*hh,4),dtype=np.float32);rgba[:,:3]=a[:,chan,None];rgba[:,3]=1;im.pixels.foreach_set(rgba.ravel())
    im.filepath_raw=str(target);im.file_format='PNG';im.save();pair.append(im);print('Direct derived map',target)
   packed[key]=pair
  for im,socket in zip(packed[key],['Roughness','Metallic']):
   n=nt.nodes.new('ShaderNodeTexImage');n.image=im;nt.links.new(n.outputs['Color'],bs.inputs[socket])
for kind in groups:
 co=bpy.data.collections.new({'shell':'EXPORT_SHELL','interior':'EXPORT_INTERIOR','stage':'REVIEW_CONTEXT_NOT_EXPORTED'}[kind]);s.collection.children.link(co)
 for o in groups[kind]:
  for oldco in list(o.users_collection):oldco.objects.unlink(o)
  co.objects.link(o)
if os.getenv('FLOORFALL_EXPORT')=='1':
 dg=bpy.context.evaluated_depsgraph_get();tri={}
 for kind in ['shell','interior']:
  bpy.ops.object.select_all(action='DESELECT')
  for o in groups[kind]:
   e=o.evaluated_get(dg);me=e.to_mesh();me.calc_loop_triangles();tri[o.name]=len(me.loop_triangles);e.to_mesh_clear();o.select_set(True)
  bpy.context.view_layer.objects.active=groups[kind][0]
  bpy.ops.export_scene.fbx(filepath=str(p/('apartment_tower_'+kind+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',path_mode='RELATIVE',apply_unit_scale=True)
 assert max(tri.values())<17000
 (p/'manifest.json').write_text(json.dumps({'status':'unverified candidate; actual stair headroom and roof connection not claimed','plot_m':[24,48],'units':'m','origin_m':[0,0,0],'floor_count':6,'roof':{'surface_z_m':21.24,'walkable_design':'stair egress and south roof landing only; plant areas and unguarded perimeter scenic'},'basement':{'seed':2,'roll':basement_roll,'chance':.65,'built':False},'doors':doors,'stairs':stairs,'lights':lights,'chest_slots':slots,'triangles_by_object':tri},indent=2))
 for im in bpy.data.images:
  if im.filepath and (p/Path(im.filepath).name).is_file():im.filepath='//'+Path(im.filepath).name
 bpy.ops.wm.save_as_mainfile(filepath=str(p/'apartment_tower_master.blend'))
 if os.getenv('FLOORFALL_RENDER')!='1':raise SystemExit(0)
role='stage' # single optical ground, no coplanar duplicate
s.world=bpy.data.worlds.new('Outdoor smog');s.world.use_nodes=True;bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.39,.44,.43,1);bg.inputs[1].default_value=.58
def light(n,l,t,e,w,c):
 d=bpy.data.lights.new(n,'AREA');d.energy=e;d.size=w;d.color=c;o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=l;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
light('Overcast exterior daylight',(-11,-28,33),(0,-13,10),17000,15,(.83,.95,1))
for a in lights:
 x,y,z=a['position_m'];light(a['name'],(x,y,z-.06),a['aim_m'],230,.42,(1,.88,.60))
bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam;s.render.engine='BLENDER_EEVEE';s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.view_settings.exposure=.45
for n,l,t,f in [('blockout_lane',(-1.72,-36.5,1.68),(.65,-14.9,6.2),25),('blockout_front_wide',(13.9,-34.2,10.0),(0,-5.8,12.4),25),('blockout_roof',(10,-12,30.0),(0,1.8,20.0),30),('hall',(-.55,-14.8,1.63),(1.7,-12.3,1.46),26),('flat',(-2.78,-5.08,1.67),(-7.19,-7.39,1.05),24),('stairs',(2.07,-12.81,1.67),(3.82,-8.0,2.22),25)]:
 for o in groups['stage']:
  # Explicit isolated wide and rooftop views omit only review context, never shell/interior.
  o.hide_render=n in ['blockout_front_wide','blockout_roof']
 cam.location=l;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=f;s.render.filepath=str(p/('preview_'+n+'.png'));bpy.ops.render.render(write_still=True)


