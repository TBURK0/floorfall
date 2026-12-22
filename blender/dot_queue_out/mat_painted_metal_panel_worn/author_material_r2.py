import bpy, numpy as np, math, zlib, struct, binascii, shutil
from pathlib import Path
from mathutils import Vector
BASE=Path(__file__).resolve().parent
P=BASE/'stage_r2'
P.mkdir(exist_ok=True)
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


A=raw(BASE/'official_inputs/diff.png')
R=raw(BASE/'official_inputs/rough.png')[:,:,0]
Nrm=raw(BASE/'official_inputs/nor_gl.png')*2-1
D=raw(BASE/'official_inputs/disp.png')[:,:,0]
N=2048
u,v=np.meshgrid(np.arange(N,dtype=np.float32)/N,np.arange(N,dtype=np.float32)/N)
T=math.tau
def cyc(a):return (a+.5)%1-.5
def sq(dx,dy,w,h,q=.003):
 return np.clip((1-np.maximum(abs(dx)/w,abs(dy)/h))*min(w,h)/q,0,1)
def segment(x,y,x0,y0,x1,y1,w):
 aa=x1-x0;bb=y1-y0
 t=np.clip(((x-x0)*aa+(y-y0)*bb)/(aa**2+bb**2),0,1)
 return np.clip((w-np.hypot(x-x0-t*aa,y-y0-t*bb))/max(.001,w*.19),0,1)
L=A@np.array((.2126,.7152,.0722),dtype=np.float32)
oxide=np.clip((A[:,:,0]-A[:,:,2]-.032)*7.1,0,.88)
pan=np.zeros_like(L);lip=np.zeros_like(L);steel=np.zeros_like(L);dist=np.zeros_like(L);h=np.zeros_like(L)
for x,y,wide,high,p in [(.248,.415,.244,.405,.86),(.748,.415,.245,.405,.57),(.248,.901,.244,.090,.62),(.748,.901,.245,.090,.65)]:
 dx,dy=cyc(u-x),cyc(v-y)
 box=sq(dx,dy,wide,high); recessed=sq(dx,dy,wide-.014,high-.016,.0045)
 pan+=p*box; lip+=np.clip(box-recessed,0,1)
 h+=.0027*box+.0037*recessed
 for sx,sy in ((-1,1),(1,1),(-1,-1),(1,-1)):
  uu=u-(x+sx*(wide-.021));vv=v-(y+sy*(high-.034))
  rho=np.hypot(cyc(uu),cyc(vv))
  b=np.clip((.0075-rho)/.002,0,1)
  steel=np.maximum(steel,b);h+=b*.0018
  angle=vv+.48
  motion=np.clip((vv+.006)/.044,0,1)*np.clip((.39-vv)/.21,0,1)
  flow=np.clip((.023-abs(cyc(uu)-.0038*np.sin(T*(2.8*angle+sx))))/.021,0,1)*motion
  dist=np.maximum(dist,flow)
# Original faceless service-crew glyph, not a stock font or Latin lettering.
ink=np.zeros_like(L)
x,y=cyc(u-.70),cyc(v-.50)
arc=np.clip((.006-abs(np.hypot(x*.84,y*1.13)-.079))/.002,0,1)
angle=np.arctan2(y*1.13,x*.84)
ink=np.maximum(ink,arc*((angle>.18)&(angle<3.39)&((angle<1.45)|(angle>1.72))))
for x0,y0,x1,y1,w in [(-.076,-.029,-.032,-.065,.007),(0,-.071,.043,-.102,.007),(.044,-.102,.072,-.070,.007),(-.008,-.020,.021,-.020,.011),(-.027,.022,.0,.006,.006),(.026,.044,.052,.064,.005)]:
 ink=np.maximum(ink,segment(x,y,x0,y0,x1,y1,w))
x,y=cyc(u-.245),cyc(v-.187)
for x0,y0,x1,y1,w in [(-.073,-.012,-.025,.045,.006),(-.025,.045,.026,.018,.006),(.026,.018,.070,.056,.006),(-.036,-.049,-.003,-.027,.004),(.027,-.037,.051,-.014,.005)]:
 ink=np.maximum(ink,segment(x,y,x0,y0,x1,y1,w)*.68)
speck=(.29*np.sin(T*(31*u+39*v))+.17*np.cos(T*(113*u-92*v))+.22*np.sin(T*(44*u+17*v))+.24*np.sin(T*(7*u-6*v)))
paint_loss=np.clip((oxide+.33*dist+.17*abs(speck))*.93,0,.94)
mark=ink*np.clip(1-paint_loss*1.27,0,.81)*np.clip(.63+speck*.59+(D-np.median(D))*.38,.06,.87)
dark=np.where(pan>.035,1.,.51)
coat=(.79*L+.040+.035*pan)[:,:,None]*np.array((.94,1.022,.982))+.21*(A-L[:,:,None])
coat=coat*dark[:,:,None]*(1-.22*dist[:,:,None]-.21*oxide[:,:,None])
coat+=oxide[:,:,None]*np.array((.047,.017,-.003))+steel[:,:,None]*np.array((.070,.069,.059))+.025*lip[:,:,None]
tone=np.array((.405,.379,.293))
with_ink=coat*(1-.52*mark[:,:,None])+mark[:,:,None]*tone*.52
h-=paint_loss*.00081
gx=(np.roll(h,-1,1)-np.roll(h,1,1))*.5*N
gy=(np.roll(h,-1,0)-np.roll(h,1,0))*.5*N
Nrm[:,:,:2]+=np.stack((-gx,gy),axis=-1)
Nrm/=np.maximum(np.linalg.norm(Nrm,axis=-1,keepdims=True),.005)
rough=np.clip(.55*R+.15+.21*paint_loss+.15*dist-.17*steel,.27,.93)
metal=np.clip(.14+.56*steel+.30*oxide-.11*dist,.048,.76)
def edge_fix_y(a,band=28):
 delta=(a[-1]-a[0])*0.5
 weights=(.5+.5*np.cos(np.arange(band,dtype=np.float32)/(band-1)*np.pi))
 fac=weights[:,None] if a.ndim==2 else weights[:,None,None]
 a[:band]+=fac*delta
 a[-band:]-=fac[::-1]*delta
 return a
rough=edge_fix_y(rough)
metal=edge_fix_y(metal)
coat=edge_fix_y(coat)
with_ink=edge_fix_y(with_ink)
save(albedo_out,with_ink);save(norm_out,Nrm*.5+.5);save(rough_out,rough);save(metal_out,metal)
save('mapB.candidate.png',coat)
assert 0.001 < float((mark>.12).mean()) < .051
print('VALID_MARK_COVERAGE',float((mark>.12).mean()),flush=True)
for name,A in [('color',with_ink),('unmarked',coat),('normal',Nrm),('rough',rough),('metallic',metal)]:
 assert A.shape[:2]==(2048,2048) and np.isfinite(A).all() and A.std()>.017
 print('WORN55',name,'wrap',float(abs(A[:,0]-A[:,-1]).mean()),float(abs(A[0]-A[-1]).mean()),'adjacent',float(abs(A[:,1:]-A[:,:-1]).mean()),float(abs(A[1:]-A[:-1]).mean()),flush=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.unit_settings.system='METRIC'
sc.render.engine='CYCLES';sc.cycles.samples=18;sc.cycles.use_denoising=True
sc.render.resolution_x=1040;sc.render.resolution_y=776;sc.render.resolution_percentage=100
sc.world=bpy.data.worlds.new('Muted ambient');sc.world.color=(.16,.17,.15)
sc.view_settings.view_transform='AgX'
sc.cycles.device='CPU'
mat=bpy.data.materials.new('Weathered painted access panel • one metre repeat');mat.use_nodes=True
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
verts=[(-.5,0,0),(.5,0,0),(.5,0,1),(-.5,0,1)]
mesh=bpy.data.meshes.new('Vertical texture sample');mesh.from_pydata(verts,[],[(0,1,2,3)]);mesh.update()
o=bpy.data.objects.new('1 x 1 m painted plate',mesh);sc.collection.objects.link(o);o.data.materials.append(mat)
uv=mesh.uv_layers.new()
for lp in mesh.loops:uv.data[lp.index].uv=((0,0),(1,0),(1,1),(0,1))[lp.vertex_index]
def lamp(name,loc,power,size,color,target):
 d=bpy.data.lights.new(name,'AREA');d.energy=power*.25;d.shape='DISK';d.size=size*.5;d.color=color
 o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=Vector(loc)*.5;o.rotation_euler=(Vector(target)*.5-o.location).to_track_quat('-Z','Y').to_euler()
lamp('Oblique warm-neutral key',(-1.8,-1.16,2.64),275,1.18,(1,.97,.89),(0,0,1.4))
lamp('Neutral readable bounce',(2,-3,2.2),95,2.8,(.91,1,.94),(0,0,1.35))
cd=bpy.data.cameras.new('Camera');cam=bpy.data.objects.new('Camera',cd);sc.collection.objects.link(cam);sc.camera=cam
def render(name,position,target,lens):
 cam.location=Vector(position)*.5;cam.rotation_euler=(Vector(target)*.5-cam.location).to_track_quat('-Z','Y').to_euler();cd.lens=lens
 sc.render.filepath=str(P/name)
 try:bpy.ops.render.render(write_still=True)
 except RuntimeError:
  if sc.cycles.device!='GPU':raise
  sc.cycles.device='CPU';bpy.ops.render.render(write_still=True)
render('preview_worn_painted_face.png',(.53,-2.1,1.11),(0,0,.99),44)
for lp in mesh.loops:uv.data[lp.index].uv=((-.2,-.2),(1.8,-.2),(1.8,1.8),(-.2,1.8))[lp.vertex_index]
render('preview_worn_painted_repeat.png',(.38,-2.35,1.12),(0,0,1.03),42)

for lp in mesh.loops:uv.data[lp.index].uv=((0,0),(1,0),(1,1),(0,1))[lp.vertex_index]
render('preview_worn_painted_oblique.png',(1.47,-1.52,1.13),(.4,0,1.04),52)
input_tex('mapB.candidate.png',bs.inputs['Base Color'])
render('preview_blank_worn_panel.png',(.48,-2.01,1.15),(0,0,1.0),42)