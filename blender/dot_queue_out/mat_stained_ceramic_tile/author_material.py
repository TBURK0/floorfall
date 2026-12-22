import bpy, numpy as np, math, zlib, struct, binascii, shutil, os, traceback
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
 with (P/name).open('xb') as f:
  f.write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2 if a.ndim==3 else 0,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(b'\0'+x.tobytes() for x in a),5))+chunk(b'IEND',b''))
albedo_out='mapA.candidate.png';norm_out='mapN.candidate.png';rough_out='mapR.candidate.png'
a=raw('input_diff.png')
L=np.sum(a*np.array([.2126,.7152,.0722],dtype=np.float32),axis=-1)
r=raw('input_rough.png')[:,:,0]
u,v=np.meshgrid(np.arange(2048,dtype=np.float32)/2048,np.arange(2048,dtype=np.float32)/2048)
tau=math.tau
dark=np.clip(.49+.24*np.sin(tau*(2*u+v+.13*np.cos(tau*3*v)))+.13*np.cos(tau*(4*u-3*v))+.13*np.sin(tau*(5*u+7*v)),0,1)
stain=np.clip((dark-.53)*1.02,0,.38)
a=(L[:,:,None]+(a-L[:,:,None])*.60)*(.91-.41*stain[:,:,None])+stain[:,:,None]*np.array([-.014,.014,-.016])
save(albedo_out,a);shutil.copyfile(P/'input_nor_gl.png',P/norm_out)
save(rough_out,np.clip(r*.75+.095+stain*.16,.17,.94))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.unit_settings.system='METRIC'
sc.render.engine='CYCLES';sc.cycles.samples=20;sc.cycles.use_denoising=True
sc.render.resolution_x=1040;sc.render.resolution_y=770;sc.render.resolution_percentage=100
sc.world=bpy.data.worlds.new('Muted overcast');sc.world.use_nodes=True
sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.21,.24,.23,1)
sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.38
sc.view_settings.view_transform='AgX'
try:
 pref=bpy.context.preferences.addons['cycles'].preferences
 pref.compute_device_type='CUDA'; pref.refresh_devices()
 for dev in pref.devices: dev.use=dev.type=='CUDA'
 if any(i.use for i in pref.devices): sc.cycles.device='GPU'
except Exception as exc: print('CUDA setup fallback:',exc,flush=True)
mat=bpy.data.materials.new('Stained ceramic tiles • 2 m repeat');mat.use_nodes=True
nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF')
def tex(file,inlet,data=False):
 im=nt.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(str(P/file));im.extension='REPEAT'
 if data: im.image.colorspace_settings.name='Non-Color'
 nt.links.new(im.outputs['Color'],inlet)
tex(albedo_out,bs.inputs['Base Color'])
tex(rough_out,bs.inputs['Roughness'],True)
n=nt.nodes.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=.92
tex(norm_out,n.inputs['Color'],True);nt.links.new(n.outputs['Normal'],bs.inputs['Normal'])
bpy.ops.mesh.primitive_plane_add(size=6)
o=bpy.context.object;o.name='Six metre tile variation test';o.data.materials.append(mat)
for q in o.data.uv_layers.active.data:q.uv=(.19+q.uv.x*3,.31+q.uv.y*3)
def lamp(name,loc,power,w,h,color,target):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='RECTANGLE';d.size=w;d.size_y=h;d.color=color
 o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
lamp('Cloud break highlight',(-1.9,3.2,2.1),240,1.6,3.6,(.94,.99,.96),(0,0,0))
lamp('Minimal warm fill',(3,-1.5,3.6),75,3,3,(1,.94,.81),(0,0,0))
cd=bpy.data.cameras.new('Camera');cam=bpy.data.objects.new('Camera',cd);sc.collection.objects.link(cam);sc.camera=cam
def render(name,p,t,lens):
 cam.location=p;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler();cd.lens=lens
 sc.render.filepath=str(P/name)
 try:bpy.ops.render.render(write_still=True)
 except RuntimeError:
  if sc.cycles.device!='GPU':raise
  sc.cycles.device='CPU';bpy.ops.render.render(write_still=True)
render('preview_ceramic_low.png',(.72,-1.64,.88),(-.13,.54,0),39)
render('preview_ceramic_repeat.png',(1.42,-1.5,2.9),(-.18,.28,0),32)
