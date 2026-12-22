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
F=2048
def rgba(name):
 im=bpy.data.images.load(str(P/name),check_existing=False);im.colorspace_settings.name='Non-Color'
 arr=np.empty(F*F*4,dtype=np.float32);im.pixels.foreach_get(arr)
 out=arr.reshape(F,F,4)[::-1,:,:].copy();bpy.data.images.remove(im);return out
src=rgba('input_color.png');norm=rgba('input_normalgl.png')[:,:,:3];rough=rgba('input_roughness.png')[:,:,0]
a=rgba('input_opacity.png')[:,:,0] if (P/'input_opacity.png').exists() else src[:,:,3]
assert np.mean(a>.5)>.02 and np.mean(a<.5)>.05,'Expected semitransparency from Fence001'
u,v=np.meshgrid(np.arange(F,dtype=np.float32)/F,np.arange(F,dtype=np.float32)/F)
tau=math.tau
f=np.clip(.42+.17*np.sin(tau*(4*u+v))+.22*np.cos(tau*(2*u-7*v))+.12*np.sin(tau*(12*u+16*v))+.09*np.cos(tau*(51*u+79*v)),0,1)
y=np.sum(src[:,:,:3]*np.array([.2126,.7152,.0722],dtype=np.float32),axis=-1)
alb=(src[:,:,:3]*.55+y[:,:,None]*.45)*(.7-.20*f[:,:,None])+f[:,:,None]*np.array([.14,.065,.022])
save('mapA.candidate.png',alb);save('mapN.candidate.png',norm);save('mapR.candidate.png',np.clip(rough*.65+.12+.29*f,.24,.97));save('mapO.candidate.png',a)
g=np.clip(f**1.45,0,1)
ring=np.exp(-((np.sin(tau*(v*9+.5*u))**2)*15))*.054
axial=np.sin(tau*(u*2+v*39))*.013 + .007*np.cos(tau*(15*u-61*v))
h=ring*3.5+axial*1.8+.07*g
dx=(np.roll(h,-1,1)-np.roll(h,1,1))*.5
dy=(np.roll(h,-1,0)-np.roll(h,1,0))*.5
rb=np.stack((-22*dx,22*dy,np.ones_like(h)),axis=-1);rb/=np.linalg.norm(rb,axis=-1,keepdims=True)
c=np.array([.23,.21,.19])+g[:,:,None]*np.array([.20,.085,.030])+axial[:,:,None]*.41
save('rba.candidate.png',c);save('rbn.candidate.png',rb*.5+.5);save('rbr.candidate.png',np.clip(.49+.38*g,.25,.94))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.render.engine='CYCLES';sc.cycles.samples=22;sc.cycles.use_denoising=True
sc.cycles.transparent_max_bounces=12
sc.render.resolution_x=1000;sc.render.resolution_y=770;sc.render.resolution_percentage=100
sc.world=bpy.data.worlds.new('Overcast');sc.world.use_nodes=True
sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.14,.18,.16,1)
sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.45;sc.view_settings.view_transform='AgX'
sc.cycles.device='CPU'
def mat(name,p,alpha=None):
 m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
 bs.inputs['Metallic'].default_value=.38 if alpha else .31
 def tx(file,socket,data=False):
  t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(P/file));t.extension='REPEAT'
  if data:t.image.colorspace_settings.name='Non-Color'
  nt.links.new(t.outputs['Color'],socket)
 tx(p[0],bs.inputs['Base Color']);tx(p[2],bs.inputs['Roughness'],True)
 n=nt.nodes.new('ShaderNodeNormalMap');nt.links.new(n.outputs['Normal'],bs.inputs['Normal']);tx(p[1],n.inputs['Color'],True)
 if alpha:tx(alpha,bs.inputs['Alpha'],True)
 return m
mist=mat('Rusting wire cutout',['mapA.candidate.png','mapN.candidate.png','mapR.candidate.png'],'mapO.candidate.png')
rbm=mat('Oxidized ribbed reinforcement finishes',['rba.candidate.png','rbn.candidate.png','rbr.candidate.png'])
bpy.ops.mesh.primitive_plane_add(size=1.4,location=(-.36,.0,.78),rotation=(math.pi/2,0,0))
pane=bpy.context.object;pane.data.materials.append(mist)
for i in range(3):
 length=.78+.16*i;rad=.014+i*.002;sides=28;n=200
 verts=[];faces=[];facesUV=[]
 for row in range(n+1):
  v=row/n;z=v*length-length*.5
  for j in range(sides):
   u=j/sides;theta=math.tau*u
   pulse=math.exp(-14*math.sin(math.tau*(9*z/.21+.5*u))**2)
   rr=rad+.00135*pulse
   verts.append((rr*math.cos(theta),rr*math.sin(theta),z))
 for row in range(n):
  for j in range(sides):
   a0=row*sides+j;a1=row*sides+(j+1)%sides;u=j/sides;uu=(j+1)/sides
   faces.append((a0,a1,a1+sides,a0+sides))
   v=row/n*length/.21;vv=(row+1)/n*length/.21
   facesUV.append(((u,v),(uu,v),(uu,vv),(u,vv)))
 faces.append(tuple(reversed(range(sides))));facesUV.append([(0,0)]*sides)
 faces.append(tuple(range(n*sides,(n+1)*sides)));facesUV.append([(0,0)]*sides)
 mesh=bpy.data.meshes.new('Measured rib-profile sample');mesh.from_pydata(verts,[],faces);mesh.update()
 rod=bpy.data.objects.new('Physically ribbed rebar preview rod',mesh);sc.collection.objects.link(rod)
 rod.location=(.6+i*.13,-.14+.09*i,length*.5+.02);rod.rotation_euler.y=(i-1)*.09;mesh.materials.append(rbm)
 uvs=mesh.uv_layers.new()
 for q,uv in zip(mesh.polygons,facesUV):
  if len(uv)==4:q.use_smooth=True
  for ii,c in zip(q.loop_indices,uv):uvs.data[ii].uv=c
bpy.ops.mesh.primitive_plane_add(size=5,location=(0,0,-.01));gr=bpy.context.object
g=bpy.data.materials.new('Neutral brown-gray ground');g.diffuse_color=(.18,.19,.15,1);gr.data.materials.append(g)
def lamp(name,loc,power,size,color,target):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.size=size;d.color=color
 o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
lamp('Overcast key',(-1.0,-2,2.5),130,1.8,(.96,.99,.93),(0,0,.75))
lamp('Warm grazing metal cue',(2,-.6,1.75),80,.8,(1,.90,.76),(.67,0,.55))
cd=bpy.data.cameras.new('Camera');c=bpy.data.objects.new('Camera',cd);sc.collection.objects.link(c);sc.camera=c
def render(name,p,target,lens):
 c.location=p;c.rotation_euler=(Vector(target)-c.location).to_track_quat('-Z','Y').to_euler();cd.lens=lens;sc.render.filepath=str(P/name)
 try:bpy.ops.render.render(write_still=True)
 except RuntimeError:
  if sc.cycles.device!='GPU':raise
  sc.cycles.device='CPU';bpy.ops.render.render(write_still=True)
render('preview_wire_and_rebar.png',(1.19,-3.15,1.10),(.05,0,.80),46)
render('preview_rebar_close.png',(1.09,-1.05,.79),(.72,-.04,.66),52)