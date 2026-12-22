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

a=raw('official_inputs/diff.png')
n=raw('official_inputs/nor_gl.png')*2-1
r=raw('official_inputs/rough.png')[:,:,0]
d=raw('official_inputs/disp.png')[:,:,0]
scal=2.0
N=2048
u,v=np.meshgrid(np.arange(N,dtype=np.float32)/N,np.arange(N,dtype=np.float32)/N)
T=math.tau
L=a@np.array((.2126,.7152,.0722),dtype=np.float32)
silt=np.clip((np.sin(T*(11*u+.09*np.sin(T*v)))+.72*np.sin(T*(17*u-2*v))+.47*np.sin(T*(23*u+.9*np.sin(T*v)))-.49)*.33,0,.67)
cap=(.56+.36*np.sin(T*(v+.31))) * (.74+.26*np.sin(T*(2*u+v)))
moss=silt*cap*(.34+.66*np.clip((np.median(d)-d)*3+.48,0,1))
def cyc(x):return (x+.5)%1-.5
crack=np.zeros_like(d)
for x,y,length,w,tilt in [(.27,.36,.12,.0014,.19),(.60,.73,.14,.0019,-.31),(.55,.77,.066,.0014,.51),(.784,.31,.074,.0013,-.39)]:
 dx,dy=cyc(u-x),cyc(v-y)
 fall=np.clip(1-abs(dx)/(length*.5),0,1)
 sinu=.0026*np.sin(T*(29*dx+6.7*x))+.00145*np.sin(T*(104*dx+3*y))
 f=np.clip(1-abs(dy-tilt*dx-sinu)/np.maximum(.00045,w*fall),0,1)*fall
 crack=np.maximum(crack,f)
base=(L*.86+.053)[:,:,None]*np.array((.93,.94,.92))+((a-L[:,:,None])*.29)
col=base*(1-.38*moss[:,:,None]-.32*crack[:,:,None])+moss[:,:,None]*np.array((.014,.038,.009))
push=-(.00145*crack+.0028*moss)
dx=(np.roll(push,-1,1)-np.roll(push,1,1))*.5*N/scal
dy=(np.roll(push,-1,0)-np.roll(push,1,0))*.5*N/scal
n[:,:,0]-=dx;n[:,:,1]+=dy
n/=np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),.00001)
rr=np.clip(r*.81+.106+moss*.24+crack*.07+.025*np.sin(T*(4*u+v))+.027*np.sin(T*(7*u-2*v)),.42,.94)
save(albedo_out,col);save(norm_out,n*.5+.5);save(rough_out,rr)
for name,px in [('color',col),('normal',n),('rough',rr)]:
 assert px.shape[:2]==(N,N) and np.isfinite(px).all() and float(np.std(px))>.018
 print('PBR_QA',name,'wrap X/Y',float(abs(px[:,0]-px[:,-1]).mean()),float(abs(px[0]-px[-1]).mean()),'adj X/Y',float(abs(px[:,1:]-px[:,:-1]).mean()),float(abs(px[1:]-px[:-1]).mean()),'range',float(px.min()),float(px.max()),flush=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.unit_settings.system='METRIC'
sc.render.engine='CYCLES';sc.cycles.samples=18;sc.cycles.use_denoising=True
sc.render.resolution_x=1040;sc.render.resolution_y=776;sc.render.resolution_percentage=100
sc.world=bpy.data.worlds.new('Muted ambient');sc.world.color=(.16,.17,.15)
sc.view_settings.view_transform='AgX'
sc.cycles.device='CPU'
mat=bpy.data.materials.new('Ribbed precast cement • two metre repeat');mat.use_nodes=True
nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF')
def input_tex(file,socket,noncolor=False):
 n=nt.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(P/file));n.extension='REPEAT'
 if noncolor:n.image.colorspace_settings.name='Non-Color'
 nt.links.new(n.outputs['Color'],socket)
input_tex(albedo_out,bs.inputs['Base Color'])
input_tex(rough_out,bs.inputs['Roughness'],True)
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
render('preview_precast_cement.png',(.53,-2.1,1.11),(0,0,.99),44)
for lp in mesh.loops:uv.data[lp.index].uv=((-.2,-.2),(1.8,-.2),(1.8,1.8),(-.2,1.8))[lp.vertex_index]
render('preview_precast_repeat.png',(.38,-2.35,1.12),(0,0,1.03),42)

for lp in mesh.loops:uv.data[lp.index].uv=((0,0),(1,0),(1,1),(0,1))[lp.vertex_index]
render('preview_precast_oblique.png',(1.47,-1.52,1.13),(.4,0,1.04),52)