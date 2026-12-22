import bpy, numpy as np, math, zlib, struct, binascii, shutil
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
def raw(name):
 im=bpy.data.images.load(str(P/name),check_existing=False)
 im.colorspace_settings.name='Non-Color'
 arr=np.empty(2048*2048*4,dtype=np.float32);im.pixels.foreach_get(arr)
 return arr.reshape(2048,2048,4)[::-1,:,:3].copy()
def save(name,a):
 a=np.ascontiguousarray(np.rint(np.clip(a,0,1)*255),dtype=np.uint8)
 h,w=a.shape[:2]
 def chunk(tag,data):
  v=tag+data;return struct.pack('>I',len(data))+v+struct.pack('>I',binascii.crc32(v)&0xffffffff)
 with (P/name).open('wb') as f:
  f.write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2 if a.ndim==3 else 0,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(b'\0'+x.tobytes() for x in a),5))+chunk(b'IEND',b''))
albedo_out='mapA.candidate.png';norm_out='mapN.candidate.png';rough_out='mapR.candidate.png';trans_out='mapT.candidate.png'
Y,X=np.meshgrid(np.arange(2048,dtype=np.float32)/2048,np.arange(2048,dtype=np.float32)/2048,indexing='ij')
tau=math.tau
fog=np.clip(.34+.16*np.sin(tau*(2*X+Y+.14*np.sin(tau*3*Y)))+.19*np.cos(tau*(2*Y-X))+.08*np.sin(tau*(9*Y+13*X))+.07*np.sin(tau*(31*X+5*Y)),.06,.85)
finger=np.clip(.3+.3*np.sin(tau*(16*X+Y+np.cos(tau*2*Y)))*np.cos(tau*3.0*Y),0,1)
dust=fog*.34+(.22*np.cos(tau*Y)**6)+finger*.055
core=np.zeros_like(X);edges=np.zeros_like(X)
def path(points, weight=1.):
 for k,((s,t),(v,w)) in enumerate(zip(points,points[1:])):
  dx,dy=v-s,w-t
  pr=np.clip(((X-s)*dx+(Y-t)*dy)/(dx*dx+dy*dy),0,1)
  bend=.00052*np.sin(tau*(9*pr+.61*k))*np.sin(math.pi*pr)**2
  d=np.hypot(X-s-pr*dx+bend,Y-t-pr*dy-bend*.8)
  wid=(.00058+.00064*((k*7+3)%11)/11)*weight
  strength=(.72+.28*np.cos(tau*(.17+9.7*X+17.1*Y))**2)
  np.maximum(core, np.exp(-.5*(d/wid)**2)*strength, out=core)
  np.maximum(edges,np.exp(-.5*(d/(wid*4))**2)*strength,out=edges)
ep=(.34,.39)
for line in [
[ep,(.31,.30),(.25,.28),(.22,.18),(.17,.16),(.14,.07)],
[ep,(.40,.38),(.48,.30),(.55,.31),(.59,.25),(.69,.24),(.76,.18),(.90,.17)],
[ep,(.39,.46),(.52,.49),(.56,.56),(.64,.60),(.72,.67),(.90,.70)],
[ep,(.30,.48),(.29,.59),(.24,.63),(.23,.71),(.16,.76),(.15,.88)],
[ep,(.28,.37),(.22,.42),(.17,.40),(.09,.46)],
[(.25,.28),(.30,.24),(.35,.25),(.40,.30),(.48,.30)],
[(.39,.46),(.43,.42),(.42,.35),(.40,.30)],
[(.30,.48),(.34,.54),(.39,.50),(.43,.50),(.52,.49)],
[(.29,.59),(.36,.63),(.46,.63),(.56,.56)],
[(.22,.42),(.20,.49),(.23,.52),(.24,.63)],
[(.64,.60),(.65,.53),(.70,.49),(.75,.43)],
[(.69,.24),(.70,.32),(.74,.35),(.72,.40)]
]:path(line)
strike=np.exp(-.5*((X-ep[0])**2 +(Y-ep[1])**2)*14500)
h=-.073*core+.021*edges-.048*strike
dy,dx=np.gradient(h);n=np.stack((-17*dx,17*dy,np.ones_like(dx)),axis=-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
a=np.array([.69,.75,.71])+dust[:,:,None]*np.array([-.15,-.21,-.19])+core[:,:,None]*np.array([.14,.15,.15])
a-=strike[:,:,None]*.07
save(albedo_out,a);save(norm_out,n*.5+.5)
save(rough_out,np.clip(.062+.54*dust+.42*edges+.22*strike,.075,.94))
save(trans_out,np.clip(.99-.37*dust-.85*core-.62*strike,.06,.99))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.render.engine='CYCLES'
sc.cycles.samples=28;sc.cycles.use_denoising=True;sc.cycles.transparent_max_bounces=8
sc.render.resolution_x=1000;sc.render.resolution_y=770;sc.render.resolution_percentage=100
sc.world=bpy.data.worlds.new('Cool surroundings');sc.world.use_nodes=True
sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.16,.19,.17,1)
sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.35;sc.view_settings.view_transform='AgX'
try:
 pref=bpy.context.preferences.addons['cycles'].preferences;pref.compute_device_type='CUDA';pref.refresh_devices()
 for dev in pref.devices:dev.use=dev.type=='CUDA'
 if any(d.use for d in pref.devices):sc.cycles.device='GPU'
except Exception as exc:print('CUDA setup fallback:',exc,flush=True)
m=bpy.data.materials.new('Dirty cracked glass; etched material');m.use_nodes=True
nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['IOR'].default_value=1.47
def tex(name,inlet,data=False):
 t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(P/name))
 if data:t.image.colorspace_settings.name='Non-Color'
 nt.links.new(t.outputs['Color'],inlet)
tex(albedo_out,bs.inputs['Base Color']);tex(trans_out,bs.inputs['Transmission Weight'],True);tex(rough_out,bs.inputs['Roughness'],True)
nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.74
tex(norm_out,nm.inputs['Color'],True);nt.links.new(nm.outputs['Normal'],bs.inputs['Normal'])
def box(name,loc,scale,color):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);ob=bpy.context.object;ob.name=name;ob.dimensions=scale
 b=bpy.data.materials.new(name);b.diffuse_color=(*color,1);b.use_nodes=True
 b.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*color,1)
 b.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.72
 ob.data.materials.append(b);return ob
bpy.ops.mesh.primitive_plane_add(size=1.25,location=(0,0,1.25),rotation=(math.pi/2,0,0))
ob=bpy.context.object;ob.data.materials.append(m);solid=ob.modifiers.new('6mm display pane','SOLIDIFY');solid.thickness=.006
for x in (-.646,.646): box('Dark sash', (x,0,1.25),(.044,.055,1.293),(.08,.082,.073))
for z in (.604,1.896): box('Dark sill',(0,0,z),(1.34,.075,.044),(.10,.105,.089))
box('Muted room behind pane',(0,1.1,1.2),(3,.1,3),(.13,.145,.125))
for x in (-.36,.33):box('Soft room vertical geometry',(x,.75,1.28),(.12,.10,2),(.19,.20,.17))
def lamp(name,loc,power,size,color,target):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.size=size;d.color=color
 o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
lamp('Diffuse side reflection',(-1.4,-1.4,2.45),68,1.05,(.94,.99,.96),(0,0,1.28))
lamp('Interior pale-yellow fill',(.59,.57,1.88),65,.86,(1,.93,.73),(-.25,.88,1.15))
cd=bpy.data.cameras.new('Camera');c=bpy.data.objects.new('Camera',cd);sc.collection.objects.link(c);sc.camera=c
def render(name,p,t,l):
 c.location=p;c.rotation_euler=(Vector(t)-c.location).to_track_quat('-Z','Y').to_euler();cd.lens=l
 sc.render.filepath=str(P/name)
 try:bpy.ops.render.render(write_still=True)
 except RuntimeError:
  if sc.cycles.device!='GPU':raise
  sc.cycles.device='CPU';bpy.ops.render.render(write_still=True)
render('preview_glass_pane.png',(.32,-2.2,1.40),(0,0,1.23),47)
render('preview_glass_close.png',(.37,-1.03,1.46),(-.13,0,1.32),55)