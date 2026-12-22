import bpy, math, random, os
from mathutils import Vector
from math import sin,cos,pi
D=os.path.dirname(os.path.abspath(__file__))
R=random.Random(9153)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
groups={}
dims={}
def mat(n,c,r=.8,metal=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=metal
 return m
brick=[]
for i in range(12):
 f=.77+i*.042
 brick.append(mat('Fired brick %02d'%i,(.26*f,.119*f,.075*f)))
mortar=mat('Recessed umber mortar',(.13,.091,.067))
stone=mat('Sooty limestone trim',(.33,.292,.233))
stone2=mat('Ochre upper edge',(.204,.162,.116))
metal=mat('Oxidized iron',(.061,.075,.072),.63,.62)
zinc=mat('Old galvanized shutter',(.19,.197,.169),.72,.38)
glass=mat('Dusty dim glass',(.101,.128,.128),.47,.26)
dark=mat('Recess darkness',(.045,.045,.038))
cement=mat('Sidewalk concrete',(.235,.229,.201))
asphalt=mat('Road asphalt',(.086,.096,.095),.75)
puddle=mat('Still rainwater',(.096,.120,.121),.22,.08)
context=mat('Reticent backdrop',(.13,.128,.111))
watermark=mat('Damp curb base',(.119,.124,.103))
def group(name):
 return groups.setdefault(name,[[],[],[]])
def convex(name,verts,faces,ma):
 v,f,mi=group(name); base=len(v);v.extend(verts); f.extend(tuple(base+j for j in face) for face in faces);mi.extend([ma]*len(faces))
def box(name,x0,x1,y0,y1,z0,z1,m):
 if min(x1-x0,y1-y0,z1-z0)<.006:return
 convex(name,[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
def members(name,A,B,t,m):
 A,B=Vector(A),Vector(B);Q=(B-A).normalized();U=Q.cross(Vector((0,0,1)))
 if U.length<.01:U=Q.cross(Vector((0,1,0)))
 U.normalize();V=Q.cross(U);U*=t/2;V*=t/2
 vv=[tuple(q+a*U+b*V) for q in (A,B) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
 convex(name,vv,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
def xyz(side,u,z,d=0): return (14+d,u,z) if side=='east' else (u,-14-d,z)
def wbox(n,s,a,b,h,j,d0,d1,ma):
 if s=='east': box(n,14+d0,14+d1,a,b,h,j,ma)
 else:box(n,a,b,-14-d1,-14-d0,h,j,ma)
# Each visible wall is materially continuous, segmented only where a genuine opening punches through it.
eopts=[(c,2.47,24.9,(32.1 if c<0 else 31.9),1.9) for c in (-9.4,3.1)]
eopts +=[(c,1.74,z,z+3.65,0) for c in (-9.4,3.1) for z in (8.1,13.75,19.45)]
eopts +=[(c,2.42,1.08,5.7,0) for c in (-6.1,6.7)]
sopts=[(c,1.27,z,z+3.57,0) for c in (-10.0,-3.1,4,10.3) for z in (9.7,15.7,21.55,27.25)]
sopts +=[(c,2.01,.66,5.85,0) for c in (-9.2,-2.2,6)]
def opening_width(o,z):
 c,w,lo,hi,arch=o
 if z<=lo or z>=hi:return 0
 if arch and z>hi-arch:return w*math.sqrt(max(0,1-((z-hi+arch)/arch)**2))
 return w
def run(lo,hi,subtract):
 if hi<=lo:return
 x=lo
 for a,b in sorted(subtract):
  a,b=max(a,lo),min(b,hi)
  if b<=a:continue
  if a>x:yield x,a
  x=max(x,b)
  if x>=hi:return
 if x<hi:yield x,hi
def facade(side, opts):
 bounds=sorted(set([0,34]+[t for o in opts for t in (o[2],o[3])]+[o[3]-o[4]+o[4]*i/11 for o in opts if o[4] for i in range(12)]))
 for h,j in zip(bounds,bounds[1:]):
  gaps=[]
  for o in opts:
   qw=opening_width(o,(h+j)*.5)
   if qw:gaps.append((o[0]-qw,o[0]+qw))
  for a,b in run(-14,14,gaps):wbox('Hero_'+side+'_wall',side,a,b,h,j,-.69,-.07,mortar)
 # Thin solid facing, with geometry mortar depth, staggered bond, recessed rain variations.
 course=.295; pitch=.72
 for q in range(math.ceil(34/course)):
  h=q*course
  if h>33.95:break
  j=min(34,h+course-.023)
  gg=[]
  for o in opts:
   test=opening_width(o,(h+j)/2)
   if test:gg.append((o[0]-test,o[0]+test))
  for k in range(40):
   aa=-14+(k-(q%2)*.5)*pitch+.012; bb=aa+pitch-.031
   for a,b in run(max(-14,aa),min(14,bb),gg):
    if b-a>.05:
     shade=R.randrange(3,11)
     if h<1.2 or (side=='east' and abs((a+b)/2-11.9)<.34 and h<22.2):shade=R.randrange(1,5)
     wbox('Hero_'+side+'_brick_%02d'%(q//11),side,a,b,h+.01,j,-.08,R.uniform(-.005,.039),brick[shade])
 for w,c in ((0.06,6.26),(.12,12.55),(.12,23.65),(.34,33.5),(.48,33.84)):
  wbox('Hero_'+side+'_trim',side,-14,14,c,c+.25,-.075,w,stone if w<.34 else stone2)
 for c,u,lo,hi,arch in opts:
  n='Hero_'+side+'_openings'
  wbox(n,side,c-u-.19,c+u+.19,lo-.15,lo+.055,-.1,.25,stone)
  wbox(n,side,c-u-.10,c-u+.045,lo,hi-arch,-.52,.12,stone)
  wbox(n,side,c+u-.045,c+u+.10,lo,hi-arch,-.52,.12,stone)
  if arch:
   for j in range(18):
    a,b=pi*j/18,pi*(j+1)/18
    def xy(th,off):
     return (c+(u+off)*cos(th),hi-arch+(arch+off)*sin(th))
    a0,b0=xy(a,0),xy(b,0);a1,b1=xy(a,.24),xy(b,.24)
    convex(n,[xyz(side,*pt,d) for d in (-.53,.24) for pt in (a0,b0,b1,a1)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],stone)
   for j in range(12):
    h=hi-arch+j*arch/12; q=opening_width((c,u,lo,hi,arch),h+.005)
    wbox(n,side,c-q,c+q,h,h+arch/12,-.57,-.49,glass)
  else:wbox(n,side,c-u-.13,c+u+.13,hi-.04,hi+.19,-.12,.23,stone)
  wbox(n,side,c-u+.04,c+u-.04,lo+.03,hi-arch,-.6,-.495,glass if lo>6.2 else (zinc if side=='east' else dark))
  if lo>6.2:
   for p in (-1,0,1):
    wbox(n,side,c+p*(u-.12)-.045,c+p*(u-.12)+.045,lo+.13,hi-arch-.045,-.49,-.39,metal)
   wbox(n,side,c-u+.08,c+u-.08,lo+(hi-lo)*.49,lo+(hi-lo)*.49+.085,-.49,-.39,metal)
  elif side=='east':
   for i in range(20):
    h=lo+i*(hi-lo)/20
    wbox(n,side,c-u+.11,c+u-.11,h,h+.061,-.495,-.38,zinc)
facade('east',eopts);facade('south',sopts)
box('Hero_inboard',-14,13.42,13.3,14,0,33.86,mortar);box('Hero_inboard',-13.7,-13.3,-14,14,0,34,mortar)
box('Hero_roof',-12.9,14.29,-14.28,14,32.6,33.23,dark)
box('Hero_roof',-5.4,4.8,2.9,8.75,33.2,36,context)
box('Hero_roof',-5.58,4.96,2.68,8.91,35.8,36.1,stone2)
# Upper fire stair: steel grating platforms, attached ledger, structurally legible diagonal stair flights.
n='Hero_egress'
for deck in (8.1,13.78,19.46,25.2):
 box(n,14.18,15.98,-11.4,9.2,deck-.18,deck,metal)
 for y in (-11.4,-4.4,.1,4.6,9.2):
  members(n,(14.02,y,deck-1.06),(15.93,y,deck-.13),.086,metal)
 for y in [-11.30+i*.33 for i in range(61)]:
  members(n,(15.94,y,deck),(15.94,y,deck+1.02),.041,metal)
 members(n,(15.94,-11.42,deck+1.04),(15.94,9.22,deck+1.04),.077,metal)
 if deck>8.2:
  for k in range(17):
   f=k/17; y=-9+f*10.6; h=deck-5.66+f*5.66
   box(n,14.28,15.71,y,y+.39,h,h+.08,metal)
  for x in (14.29,15.68):
   members(n,(x,-9,deck-5.73),(x,1.6,deck-.07),.13,metal)
   members(n,(x,-9,deck-4.76),(x,1.6,deck+.9),.07,metal)
for y in (-12.2,10.45):
 members('Hero_plumbing',(14.14,y,1.1),(14.14,y,32.17),.15,metal)
# Route and context are separate exports, not part of the <=30 stud hero lot.
box('Site_road',-35,87,-65,158,-.28,-.10,asphalt)
for i in range(-10,20):
 y=i*4.2
 for j in range(2):
  box('Site_paving',14.1+j*2.73,16.81+j*2.73,y+.018,y+4.18,-.12,.06+R.uniform(-.01,.01),cement)
 box('Site_paving',19.53,19.97,y+.03,y+4.177,-.16,.096,stone)
 box('Site_paving',19.97,20.04,y+.04,y+4.16,-.14,-.018,watermark)
for i in range(12):
 x=-13+i*2.74
 box('Site_paving',x,x+2.71,-20,-14.23,-.12,.068,cement)
 box('Site_paving',x,x+2.71,-20.40,-20,-.16,.089,stone)
for i in range(36):
 y=R.uniform(-36,83); x=R.uniform(20.25,40); size=R.uniform(.33,1.95);pts=[]
 for j in range(10):
  a=j*pi/5;sc=R.uniform(.53,1.22);pts.append((x+cos(a)*size*sc,y+sin(a)*size*1.45*sc,-.093))
 convex('Site_puddles',pts,[tuple(range(10))],puddle)
for idx,(z,h) in enumerate([(-82,31),(-62,34),(-42,32),(-22,35),(-2,31),(18,33),(38,30),(58,32),(78,28)]):
 xa=43.5+(idx%3)*1.25
 box('Context_street',xa,xa+16,z,z+20.5,-.13,h,context)
 box('Context_street',xa-.3,xa+16.3,z-.1,z+20.7,h-.5,h+.18,stone2)
 for q in range(3):
  y=z+2.3+q*5.8
  for zz in (6.8,12.3,17.8,23.3):
   if zz+3<h:
    box('Context_street',xa-.13,xa-.01,y,y+2.4,zz,zz+3,glass)
    box('Context_street',xa-.24,xa-.01,y-.14,y+2.52,zz-.13,zz+.04,stone2)
 if z>13: box('Context_street',-12,-.9,z,z+17,-.1,h-5,context)
for q in range(12):
 x=-12+q*8.0;y=112+(q%4)*4;h=11+q*7%18
 if 26<x<46:continue
 box('Context_haze',x,x+10.5,y,y+17,-.2,h,context)
 box('Context_haze',x+1.6,x+8.1,y+2,y+15,h,h+2.5,context)
# Build native named mesh chunks and material slots.
hero=[]
for name,(v,f,mis) in groups.items():
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(v,[],f);mesh.update()
 slots=list(dict.fromkeys(mis))
 for m in slots:mesh.materials.append(m)
 for i,ma in enumerate(mis):mesh.polygons[i].material_index=slots.index(ma)
 ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob)
 if name.startswith('Hero_'):hero.append(ob)
 mesh.calc_loop_triangles()
 assert len(mesh.loop_triangles)<17000,(name,len(mesh.loop_triangles))
assert max(v.co.x for ob in hero for v in ob.data.vertices)-min(v.co.x for ob in hero for v in ob.data.vertices)<=30.0
bpy.context.preferences.filepaths.save_version=0
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=2560;scene.render.resolution_y=1440;scene.render.resolution_percentage=50
scene.world.color=(.18,.18,.18)
world=scene.world;world.use_nodes=True; world.node_tree.nodes.get('Background').inputs[0].default_value=(.39,.47,.51,1);world.node_tree.nodes.get('Background').inputs[1].default_value=.43
scene.view_settings.view_transform='AgX'
def camera(name,loc,at,lens):
 c=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,c);scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(at)-o.location).to_track_quat('-Z','Y').to_euler();c.lens=lens;c.clip_end=400;return o
cam=camera('Photo_Locked',(37,-77,13.5),(37,100,13.5),30.9375)
cam.data.shift_x=-.0234375;cam.data.shift_y=-.0078125
eye=camera('Player_Eye',(25,-21,5.3),(11,0,8),26.686)
rev=camera('Player_Reverse',(26,22,5.3),(12,1,7.5),26.686)
bpy.ops.object.light_add(type='SUN',location=(22,13,35)); sun=bpy.context.object;sun.rotation_euler=Vector((-0.52,-.62,-.60)).to_track_quat('-Z','Y').to_euler();sun.data.energy=2.45;sun.data.angle=.23;sun.data.color=(1,.914,.82)
# Foreground fill avoids matching a silhouette by blacking out all detail.
bpy.ops.object.light_add(type='AREA',location=(34,-25,19)); area=bpy.context.object;area.rotation_euler=(Vector((9,0,12))-area.location).to_track_quat('-Z','Y').to_euler();area.data.energy=1250;area.data.shape='DISK';area.data.size=22
fog=bpy.data.materials.new('Light street haze');fog.use_nodes=True
fn=fog.node_tree.nodes;fn.clear();fv=fn.new('ShaderNodeVolumeScatter');fv.inputs['Color'].default_value=(.59,.65,.65,1);fv.inputs['Density'].default_value=.0035;fv.inputs['Anisotropy'].default_value=.16
fo=fn.new('ShaderNodeOutputMaterial');fog.node_tree.links.new(fv.outputs[0],fo.inputs['Volume'])
bpy.ops.mesh.primitive_cube_add(size=1,location=(24,65,28));fvobj=bpy.context.object;fvobj.name='Atmosphere volume';fvobj.scale=(165,310,58);fvobj.data.materials.append(fog)
scene.camera=cam
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D,'Corner_B.blend'),compress=True)
bpy.ops.object.select_all(action='DESELECT')
for ob in hero:ob.select_set(True)
bpy.context.view_layer.objects.active=hero[0]
bpy.ops.export_scene.fbx(filepath=os.path.join(D,'Corner_B_Hero.fbx'),use_selection=True,apply_unit_scale=True,object_types={'MESH'},path_mode='STRIP')
bpy.ops.export_scene.gltf(filepath=os.path.join(D,'Corner_B_Hero.glb'),use_selection=True,export_format='GLB',export_materials='EXPORT')
for camera_obj,out in ((cam,'B_Matched_Locked'),(eye,'B_Player_Eye'),(rev,'B_Player_Reverse')):
 scene.camera=camera_obj;scene.render.filepath=os.path.join(D,out+'.png');bpy.ops.render.render(write_still=True)
clay=mat('Clay control',(.42,.40,.36)); layer=scene.view_layers[0];layer.material_override=clay
scene.camera=cam;scene.render.filepath=os.path.join(D,'B_Clay.png');bpy.ops.render.render(write_still=True)
