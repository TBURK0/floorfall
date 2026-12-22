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
L=np.sum(a*np.array([.2126,.7152,.0722],dtype=np.float32),axis=-1)
oxide=np.clip((a[:,:,0]-a[:,:,2]-.028)*6.5,.02,1)
u,v=np.meshgrid(np.arange(2048,dtype=np.float32)/2048,np.arange(2048,dtype=np.float32)/2048)
field=np.clip(.22+.15*np.sin(math.tau*(2*u+v))+.17*np.cos(math.tau*(3*u-2*v))+.22*oxide,0,.68)
a=(L[:,:,None]+(a-L[:,:,None])*.41)*(.88-.15*field[:,:,None])+oxide[:,:,None]*np.array([.018,-.008,-.020])
save(albedo_out,a)
n=raw('input_nor_gl.png')*2-1
pits=oxide-(np.roll(oxide,4,0)+np.roll(oxide,-4,0)+np.roll(oxide,4,1)+np.roll(oxide,-4,1))*.25
gy,gx=np.gradient(pits*.62)
n[:,:,:2]+=np.stack((-3.9*gx,3.9*gy),axis=-1)
n/=np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),.02)
save(norm_out,n*.5+.5)
r=raw('input_rough.png')[:,:,0]
save(rough_out,np.clip(r*.44+.13+.31*oxide,.22,.91))
save(metal_out,np.clip((1-oxide)**1.65*.88,.04,.88))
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
mat=bpy.data.materials.new('Corroded steel plate • two metre repeat');mat.use_nodes=True
nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF')
def input_tex(file,socket,noncolor=False):
 n=nt.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(P/file));n.extension='REPEAT'
 if noncolor:n.image.colorspace_settings.name='Non-Color'
 nt.links.new(n.outputs['Color'],socket)
input_tex(albedo_out,bs.inputs['Base Color'])
input_tex(rough_out,bs.inputs['Roughness'],True)
input_tex(metal_out,bs.inputs['Metallic'],True)
norm=nt.nodes.new('ShaderNodeNormalMap');norm.inputs['Strength'].default_value=.86
input_tex(norm_out,norm.inputs['Color'],True);nt.links.new(norm.outputs['Normal'],bs.inputs['Normal'])
verts=[(-1.0,0,0),(1.0,0,0),(1.0,0,2),(-1.0,0,2)]
mesh=bpy.data.meshes.new('Vertical texture sample');mesh.from_pydata(verts,[],[(0,1,2,3)]);mesh.update()
o=bpy.data.objects.new('2 x 2 m plate',mesh);sc.collection.objects.link(o);o.data.materials.append(mat)
uv=mesh.uv_layers.new()
for lp in mesh.loops:uv.data[lp.index].uv=((0,0),(1,0),(1,1),(0,1))[lp.vertex_index]
def lamp(name,loc,power,size,color,target):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=color
 o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
lamp('Oblique warm-neutral key',(-1.8,-1.16,2.64),275,1.18,(1,.97,.89),(0,0,1.4))
lamp('Neutral readable bounce',(2,-3,2.2),95,2.8,(.91,1,.94),(0,0,1.35))
cd=bpy.data.cameras.new('Camera');cam=bpy.data.objects.new('Camera',cd);sc.collection.objects.link(cam);sc.camera=cam
def render(name,position,target,lens):
 cam.location=position;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cd.lens=lens
 sc.render.filepath=str(P/name)
 try:bpy.ops.render.render(write_still=True)
 except RuntimeError:
  if sc.cycles.device!='GPU':raise
  sc.cycles.device='CPU';bpy.ops.render.render(write_still=True)
render('preview_corroded_plate.png',(.53,-2.1,1.11),(0,0,.99),44)
for lp in mesh.loops:uv.data[lp.index].uv=((-.2,-.2),(1.8,-.2),(1.8,1.8),(-.2,1.8))[lp.vertex_index]
render('preview_corroded_repeat.png',(.38,-2.35,1.12),(0,0,1.03),42)
