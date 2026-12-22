"""Floorfall boarded building candidate A authored candidate. Run only in an approved Blender session."""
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
  md=o.modifiers.new('Rounded fabricated edge','BEVEL');md.width=b;md.segments=2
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
W=7.2; A=-6.2; B=7.7; H=3.54
def rectfloor(a,b,c,d,z,n='Planar supportive floor segment'):
 box('interior',n,((a+b)/2,(c+d)/2,z-.135),(b-a,d-c,.27),C)
def deck(z,slot=None):
 if not slot:rectfloor(-W,W,A,B,z);return
 a,b,c,d=slot
 for l,h,n,s in [(-W,a,A,B),(b,W,A,B),(a,b,A,c),(a,b,d,B)]:rectfloor(l,h,n,s,z)
deck(-H);deck(0,(-5.80,-3.62,-4.94,.68));deck(H,(3.66,5.83,-3.17,2.46))
box('shell','Continuous portal approach grade',(1.02,-7.05,-.13),(2.8,1.76,.26),C)
for x in [-W,W]:
 box('shell','Full bearing concrete flank',(x,.75,H/2),(.41,13.9,H*3),C)
for z in [-H,0,H]:
 entry=[(.05,1.99,0,2.42)] if z==0 else []
 bay=[(-5.84,-4.16,.83,2.51),(-2.44,-.75,1.01,2.42),(2.94,4.73,.82,2.58)]
 wall('shell','Precast layered street wall',A,z,(-W,W),H,entry+(bay if z>=0 else []))
 wall('shell','Rear service bearing wall',B,z,(-W,W),H,[])
 door=(-1.36,.50)
 wall('interior','Room-corridor anchored partition',4,z,(-W,W),H,[(door[0],door[1],0,2.44)])
 marks['doors'].append({'name':f'Back room {z:+.2f} m','center_m':[-.43,4,z],'axis':'Y','clear_m':[1.82,2.405]})
marks['doors'].append({'name':'Unboarded threshold', 'center_m':[1.02,A,0],'axis':'Y','clear_m':[1.90,2.385]})
for x0,x1,y0,y1 in [(-W,2.95,A,B),(2.95,W,A,4.85),(2.95,W,6.25,B),(6.08,W,4.85,6.25)]:
 box('shell','Damaged supported roof plate',((x0+x1)/2,(y0+y1)/2,7.19),(x1-x0,y1-y0,.22),C)
for p,q in [((2.95,4.85,7.04),(6.08,4.85,7.04)),((2.95,6.25,7.04),(6.08,6.25,7.04)),((2.95,4.85,7.04),(2.95,6.25,7.04)),((6.08,4.85,7.04),(6.08,6.25,7.04))]:
 member('shell','Missing slab exposed reinforcement',p,q,.12,.13,M)
for z in [0,H]:
 for k,(a,b,base,top) in enumerate(bay):
  x=(a+b)/2
  for xx in (a,b):
   box('shell','Deep precast jamb return',(xx,A-.18,z+(base+top)/2),(.19,.62,top-base),C)
  box('shell','Water-shedding deep concrete sill',(x,A-.31,z+base),(b-a+.16,.93,.15),C)
  box('shell','Overhanging chipped steel hood',(x,A-.24,z+top),(b-a+.24,.69,.14),M)
  # Preserve even unobstructed bays as non-play holes, with fall-bar screens from inside.
  for xx in (x-.47,x+.38):
   member('shell','Quiet interior fall-bar screen',(xx,A+.12,z+base+.2),(xx,A+.12,z+top-.2),.052,.052,M)
  levels={0:[.18,.48,.76],1:[.31],2:[.20,.51,.83]}[k] if z==0 else {0:[.3],1:[.19,.47,.79],2:[.52]}[k]
  for i,frac in enumerate(levels):
   p=box('shell','Selective reclaimed metal boards',(x,A-.41,z+base+(top-base)*frac),(b-a+.18,.12,.22),M)
   p.rotation_euler.y=(i-1)*.19
  for dx in [-.69,.68]:
   for fr in levels:box('shell','Board face clamp',(x+dx,A-.49,z+base+(top-base)*fr),(.083,.065,.087),F)
def stairs(x,y,z,n):
 samples=[]
 for i in range(20):
  zz=z+(i+1)*.177; yy=y+i*.272
  box('interior',n+' formed tread',(x,yy,zz-.081),(1.81,.273,.162),M,.008);samples.append([x,yy,zz])
 for q in [x-.68,x+.68]:
  member('interior',n+' load-bearing stringer',(q,y-.17,z-.03),(q,y+5.30,z+3.48),.15,.19,M)
 for q in [x-.96,x+.96]:
  member('interior',n+' grip',(q,y,z+1.15),(q,y+5.15,z+4.52),.069,.072,M)
  for i in [0,4,8,12,16,19]:
   yy=y+i*.272;zz=z+(i+1)*.177
   member('interior',n+' base-mounted spindle',(q,yy,zz),(q,yy,zz+.95),.061,.062,M)
 box('interior',n+' top bridge',(x,y+5.50,z+H-.09),(1.90,.50,.18),M)
 marks['stairs'].append({'name':n,'path_m':samples,'riser_m':.177,'tread_m':.272,'width_m':1.81,'landings_m':[[x,y-.58,z],[x,y+5.95,z+H]]})
stairs(-4.71,-4.87,-H,'Basement utility stair')
stairs(4.75,-3.10,0,'Upper living bay stair')
for a,b,c,d,z in [(-5.80,-3.62,-4.94,.68,0),(3.66,5.83,-3.17,2.46,H)]:
 for x in [a,b]:
  member('interior','Deck edge guard against shaft',(x,c+.20,z+.98),(x,d-.15,z+.98),.069,.064,M)
  for y in [c+.24,(c+d)/2,d-.16]:member('interior','Guard legs',(x,y,z),(x,y,z+.99),.071,.070,M)
for x,y,z,n in [(-5.6,6.3,-H,'Utility bench'),(4.78,6.36,0,'Displaced house counter'),(-4.97,6.25,H,'Sleeping niche')]:
 for dx in [-.69,.69]:
  for dy in [-.31,.31]:box('interior',n+' support',(x+dx,y+dy,z+.33),(.10,.10,.66),M)
 box('interior',n+' older worn plane',(x,y,z+.71),(1.65,1.01,.14),T)
 marks['chest_slots'].append({'room':n,'position_m':[x,y-1.29,z]})
for x,y,z in [(1.02,-4.98,3.23),(-.49,5.1,3.23),(0,5.65,6.76)]:
 box('interior','Lantern_Housing visible shade',(x,y,z),(.57,.22,.18),M)
 box('interior','Lantern_Glow separate pale diffuser',(x,y,z-.115),(.42,.102,.03),L)
 marks['lights'].append({'name':'Lantern_Glow separate pale diffuser','position_m':[x,y,z-.115],'palette':'pale yellow'})
# One jury-rigged upper landing, and a patched shell instead of uniform dressing.
for x in [-6.6,5.9]:
 box('shell','Continuous facade pilaster',(x,A-.28,3.6),(.36,.67,7.07),C)
 member('shell','Clipped dark drainage pipe',(x-.28,A-.69,.45),(x-.28,A-.69,7.74),.108,.114,M)
for x,w,z in [(-4.91,3.6,3.40),(3.66,4.75,2.95),(4.19,3.6,6.52)]:
 box('shell','Layered reconstructed weather hood',(x,A-.83,z),(w,1.46,.20),M)
 for dx in [-w*.38,w*.38]:
  member('shell','Structural repair bracket',(x+dx,A,z-.72),(x+dx,A-1.49,z-.08),.128,.17,M)
for x,z in [(-5.3,5.18),(4.62,5.35)]:
 box('shell','Salvage service cassette',(x,A-.62,z),(1.28,1.03,.70),M)
 for j in range(6):box('shell','Dead service cassette fan bars',(x,A-1.16,z-.23+j*.078),(.83,.055,.042),G0,.006)
for x in [-.9,5.5]:
 box('shell','Blade_Sign unlit weathered substrate',(x,A-.95,2.84),(.15,1.63,.69),M)
 member('shell','Blade_Sign steel wall bracket',(x,A,3.05),(x,A-1.69,3.05),.106,.11,M)
 for j in range(4):box('shell','Blade_Sign worn invented glyph',(x-.084,A-.41-j*.26,2.73+j*.07),(.034,.145,.057),F).rotation_euler.x=.49
for i in range(21):
 x=r.choice([-.4,1.77,3.12,6.14])+r.uniform(-.23,.23);z=r.uniform(6.12,7.31)
 member('shell','Growth rooted in failed cap joint',(x,A-.24,z),(x+r.uniform(-.26,.26),A-.29,z-r.uniform(.38,1.75)),.034,.031,V)
for k in range(4):
 pts=[(-6.8+i*1.22,A-.47-k*.032,6.1+.06*k-.39*math.sin(i*math.pi/11)) for i in range(12)]
 for a,b in zip(pts,pts[1:]):member('shell','Sagging dead cable harness',a,b,.033,.032,M)
box('stage','Preview grade',(0,-5,-.245),(34,36,.40),C)
s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True
s.render.resolution_x=1152;s.render.resolution_y=768;s.render.resolution_percentage=100
def export(g):
 bpy.ops.object.select_all(action='DESELECT')
 for o in groups[g]:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(D/('boarded_'+g+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',path_mode='RELATIVE',bake_anim=False)
dg=bpy.context.evaluated_depsgraph_get()
tri={}
for g in ['shell','interior']:
 total=0
 for o in groups[g]:
  e=o.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles();total+=len(m.loop_triangles);e.to_mesh_clear()
 tri[g]=total
assert sum(tri.values())<150000,tri
for g in ['shell','interior']:export(g)
j={'id':'bld_boarded_building','stage':'candidate not promoted','units':'meters Z up','plot_m':[24,24],
   'pivot_m':[0,0,0],'triangles_evaluated':tri,'basement_draw':{'seed':197,'recorded_roll':random.Random(197).random(),'threshold':.70,'authored':True},
   'routes_for_offline_probe':{'entry_to_room':[[1.02,-7.55,0],[1.02,-5.7,0],[0,-2.1,0],[-.43,3.4,0],[-.43,6.1,0]],
   'ground_to_basement_top':[[1.02,-5.7,0],[0,.97,0],[-4.71,1.06,0]],'ground_to_upper_foot':[[1.02,-5.7,0],[1.02,-3.71,0],[4.75,-3.71,0]],
   'upper_to_room':[[4.75,2.85,3.54],[-.43,3.1,3.54],[-.43,5.2,3.54]],'basement_to_room':[[-4.71,-5.47,-3.54],[-.43,-5.47,-3.54],[-.43,5.3,-3.54]]},**marks}
(D/'manifest.json').write_text(json.dumps(j,indent=2),encoding='utf-8')
for im in bpy.data.images:
 if im.filepath:im.filepath='//'+Path(im.filepath).name
bpy.ops.wm.save_as_mainfile(filepath=str(D/'boarded_master.blend'))
s.world=bpy.data.worlds.new('Muted open skylight');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[1].default_value=.55
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.34,.42,.39,1)
def spot(pos,e,rgb,size,target):
 bpy.ops.object.light_add(type='AREA',location=pos);o=bpy.context.object;o.data.energy=e;o.data.color=rgb;o.data.size=size
 o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
spot((-8,-14,15),1750,(.84,.93,.90),8,(0,A,2))
for item in marks['lights']:
 x,y,z=item['position_m'];spot((x,y,z-.055),95,(1,.85,.61),.56,(x,y,z-1))
bpy.ops.object.camera_add();s.camera=bpy.context.object
for tag,pos,target,lens in [('street',(-13,-19,5.5),(0,-5.2,3.4),40),('threshold',(1.02,-6.96,1.64),(.1,-.35,1.41),28)]:
 s.camera.location=pos;s.camera.rotation_euler=(Vector(target)-s.camera.location).to_track_quat('-Z','Y').to_euler();s.camera.data.lens=lens
 s.render.filepath=str(D/('preview_'+tag+'.png'));bpy.ops.render.render(write_still=True)





