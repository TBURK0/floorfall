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
albedo_out='mapA.candidate.png'
norm_out='mapN.candidate.png'
rough_out='mapR.candidate.png'
metal_out='mapM.candidate.png'
a=raw('input_diff.png')
norm=raw('input_nor_gl.png')
r=raw('input_rough.png')[:,:,0]
sourceL=np.sum(a*np.array([.2126,.7152,.0722],dtype=np.float32),axis=-1)
profile=np.median(sourceL,axis=1)
smooth=sum(np.roll(profile,k) for k in range(-3,4))/7
candidates=np.argsort(smooth)
breaks=[]
for row in candidates:
 if all(min(abs(int(row)-c),2048-abs(int(row)-c))>150 for c in breaks):
  if smooth[row] < np.percentile(smooth,11): breaks.append(int(row))
 if len(breaks)>=10:break
breaks=sorted(breaks)
assert len(breaks)>=4,'Photographic board alignment not found'
offsets=[.35,.72,.13,.54,.83,.25,.62,.46,.09,.93]
for j,lo in enumerate(breaks):
 hi=breaks[(j+1)%len(breaks)]
 n=(hi-lo)%2048
 indices=(np.arange(n)+lo)%2048
 shift=int(2048*offsets[j])
 a[indices]=np.roll(a[indices],shift,axis=1)
 norm[indices]=np.roll(norm[indices],shift,axis=1)
 r[indices]=np.roll(r[indices],shift,axis=1)
L=np.sum(a*np.array([.2126,.7152,.0722],dtype=np.float32),axis=-1)
u,v=np.meshgrid(np.arange(2048,dtype=np.float32)/2048,np.arange(2048,dtype=np.float32)/2048)
tau=math.tau
mildew=np.clip(.24+.15*np.sin(tau*(3*u+v+.16*np.cos(tau*v*4)))+.12*np.sin(tau*(11*u+3*v))+.16*np.sin(tau*(3*u+4*v)) + np.clip(np.mean(L)-L,0,.35),0,.67)
fiber=np.clip(.36 + .30*np.sin(tau*(6*u+58*v+.28*np.sin(tau*5*u))) + .27*np.cos(tau*(9*u-127*v)),0,1)
decay=np.clip((mildew-.39)*2.15,0,.44)*(.36+.64*fiber)
a=(L[:,:,None]+(a-L[:,:,None])*.45)*(.92-.32*mildew[:,:,None]-.49*decay[:,:,None])+(mildew*.64+decay*.36)[:,:,None]*np.array([-.025,.006,-.018])
save(albedo_out,a)
save(norm_out,norm)
save(rough_out,np.clip(r*.76+.105+mildew*.12+decay*.19,.40,.98))
print('Detected plank-course split rows:',breaks,flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.unit_settings.system='METRIC'
sc.render.engine='CYCLES';sc.cycles.samples=18;sc.cycles.use_denoising=True
sc.render.resolution_x=1040;sc.render.resolution_y=776;sc.render.resolution_percentage=100
sc.world=bpy.data.worlds.new('Muted ambient');sc.world.color=(.16,.17,.15)
sc.view_settings.view_transform='AgX'
try:
 pref=bpy.context.preferences.addons['cycles'].preferences
 pref.compute_device_type='CUDA'; pref.refresh_devices()
 for dev in pref.devices: dev.use=dev.type=='CUDA'
 if any(i.use for i in pref.devices): sc.cycles.device='GPU'
except Exception as exc: print('CUDA setup fallback:',exc,flush=True)
mat=bpy.data.materials.new('Rotted wood planks • 1.5 metre repeat');mat.use_nodes=True
nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF')
def input_tex(file,socket,noncolor=False):
 n=nt.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(P/file));n.extension='REPEAT'
 if noncolor:n.image.colorspace_settings.name='Non-Color'
 nt.links.new(n.outputs['Color'],socket)
input_tex(albedo_out,bs.inputs['Base Color'])
input_tex(rough_out,bs.inputs['Roughness'],True)
norm=nt.nodes.new('ShaderNodeNormalMap');norm.inputs['Strength'].default_value=.86
input_tex(norm_out,norm.inputs['Color'],True);nt.links.new(norm.outputs['Normal'],bs.inputs['Normal'])
verts=[(-.75,0,0),(.75,0,0),(.75,0,1.5),(-.75,0,1.5)]
mesh=bpy.data.meshes.new('Vertical texture sample');mesh.from_pydata(verts,[],[(0,1,2,3)]);mesh.update()
o=bpy.data.objects.new('1.5 x 1.5 m plank cladding',mesh);sc.collection.objects.link(o);o.data.materials.append(mat)
uv=mesh.uv_layers.new()
for lp in mesh.loops:uv.data[lp.index].uv=((0,0),(1,0),(1,1),(0,1))[lp.vertex_index]
def lamp(name,loc,power,size,color,target):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=color
 o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
lamp('Oblique warm-neutral key',(-2.3,-.96,3.2),235,1.65,(1,.97,.89),(0,0,1.4))
lamp('Neutral readable bounce',(2,-3,2.2),95,2.8,(.91,1,.94),(0,0,1.35))
cd=bpy.data.cameras.new('Camera');cam=bpy.data.objects.new('Camera',cd);sc.collection.objects.link(cam);sc.camera=cam
def render(name,position,target,lens):
 cam.location=position;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cd.lens=lens
 sc.render.filepath=str(P/name)
 try:bpy.ops.render.render(write_still=True)
 except RuntimeError:
  if sc.cycles.device!='GPU':raise
  sc.cycles.device='CPU';bpy.ops.render.render(write_still=True)
render('preview_wood_rot.png',(.37,-1.8,.76),(0,0,.77),48)
for lp in mesh.loops:uv.data[lp.index].uv=((-.2,-.2),(1.8,-.2),(1.8,1.8),(-.2,1.8))[lp.vertex_index]
render('preview_wood_repeat.png',(.22,-1.77,.81),(0,0,.77),39)
