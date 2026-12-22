import sys, bpy, numpy as np, math, zlib, struct, binascii, shutil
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
F=2048;C=1024
def rgba(name):
 im=bpy.data.images.load(str(P/name),check_existing=False);im.colorspace_settings.name='Non-Color'
 arr=np.empty(F*F*4,dtype=np.float32);im.pixels.foreach_get(arr)
 out=arr.reshape(F,F,4)[::-1,:,:].copy();bpy.data.images.remove(im);return out
if '--context-only' not in sys.argv:
 photo=rgba('input_color.png');nor=rgba('input_normalgl.png');rough=rgba('input_roughness.png')[:,:,0]
 a=rgba('input_opacity.png')[:,:,0] if (P/'input_opacity.png').exists() else photo[:,:,3]
 assert np.mean(a>.5)>.01 and np.mean(a<.5)>.04,'Expected actual source alpha channel'
 col=np.zeros((F,F,3),np.float32);normal=np.zeros_like(col);normal[:]=(.5,.5,1)
 rough_out=np.full((F,F),.88,np.float32);mask=np.zeros_like(rough_out)
 for k,(x,y) in enumerate([(0,0),(C,0),(0,C)]):
  rgb=photo[::2,::2,:3];src_a=a[::2,::2];gg=np.sum(rgb*np.array([.2126,.7152,.0722],dtype=np.float32),axis=-1)
  channels=np.array([(.91,1.0,.87),(.85,.89,.72),(.81,.83,.72)])[k]
  col[y:y+C,x:x+C]=(gg[:,:,None]+(rgb-gg[:,:,None])*.53)*channels
  normal[y:y+C,x:x+C]=nor[::2,::2,:3];rough_out[y:y+C,x:x+C]=np.clip(rough[::2,::2]*.71+.17+k*.03,0,1)
  mask[y:y+C,x:x+C]=src_a
 rng=np.random.default_rng(119054)
 m_col=np.zeros((C,C,3),np.float32);h=np.zeros((C,C),np.float32);m_a=np.zeros_like(h)
 for k in range(5400):
  center=float(rng.uniform(0,math.tau));dist=float(rng.random()**.65)*rng.uniform(250,439)
  xx=512+math.cos(center)*dist;yy=524+math.sin(center)*dist*.68
  if ((xx-512)/435)**2+((yy-524)/311)**2>.98:continue
  ang=float(rng.uniform(0,math.tau));rx=float(rng.uniform(4,15));ry=rx*float(rng.uniform(.27,.42))
  ofs=int(math.ceil(rx*1.3));xi,yi=int(xx),int(yy)
  x0,x1=max(0,xi-ofs),min(C,xi+ofs+1);y0,y1=max(0,yi-ofs),min(C,yi+ofs+1)
  U,V=np.meshgrid(np.arange(x0,x1,dtype=np.float32)-xx,np.arange(y0,y1,dtype=np.float32)-yy)
  U,V=U*math.cos(ang)+V*math.sin(ang),-U*math.sin(ang)+V*math.cos(ang)
  t=(U/rx)**2+(V/ry)**2;blade=np.clip((1-t)*4,0,1);depth=blade*(.35+.65*np.cos(U/rx*1.2)**2)*rng.uniform(.08,.42)
  region=(slice(y0,y1),slice(x0,x1));top=depth>=h[region]
  light=np.clip(.61+.48*depth+float(rng.uniform(-.19,.19)),.30,.88)
  proposed=light[:,:,None]*np.array([.26,.33,.19])
  m_col[region]=np.where(top[:,:,None] & (blade[:,:,None]>.03),proposed,m_col[region])
  h[region]=np.maximum(h[region],depth);m_a[region]=np.maximum(m_a[region],blade)
 my,mx=np.gradient(h)
 m=np.stack((-1.8*mx,1.8*my,np.ones_like(h)),axis=-1);m/=np.linalg.norm(m,axis=-1,keepdims=True)
 col[C:,C:]=m_col;normal[C:,C:]=m*.5+.5;rough_out[C:,C:]=np.clip(.92-h*.28,.62,.96);mask[C:,C:]=m_a
 save('mapA.candidate.png',col);save('mapN.candidate.png',normal);save('mapR.candidate.png',rough_out);save('mapO.candidate.png',mask)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.render.engine='CYCLES';sc.cycles.samples=22;sc.cycles.use_denoising=True
sc.cycles.transparent_max_bounces=12
sc.render.resolution_x=1000;sc.render.resolution_y=770;sc.render.resolution_percentage=100
sc.world=bpy.data.worlds.new('Dim exterior');sc.world.use_nodes=True
sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.15,.19,.17,1)
sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.39;sc.view_settings.view_transform='AgX'
try:
 pref=bpy.context.preferences.addons['cycles'].preferences;pref.compute_device_type='CUDA';pref.refresh_devices()
 for dev in pref.devices:dev.use=dev.type=='CUDA'
 if any(d.use for d in pref.devices):sc.cycles.device='GPU'
except Exception as exc:print('CUDA setup fallback:',exc,flush=True)
m=bpy.data.materials.new('Ivy age variants and moss cluster atlas');m.use_nodes=True
nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
def tx(file,socket,data=False):
 t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(P/file));t.extension='CLIP'
 if data:t.image.colorspace_settings.name='Non-Color'
 nt.links.new(t.outputs['Color'],socket)
tx('mapA.candidate.png',bs.inputs['Base Color']);tx('mapR.candidate.png',bs.inputs['Roughness'],True);tx('mapO.candidate.png',bs.inputs['Alpha'],True)
n=nt.nodes.new('ShaderNodeNormalMap');nt.links.new(n.outputs['Normal'],bs.inputs['Normal']);tx('mapN.candidate.png',n.inputs['Color'],True)
bs.inputs['Subsurface Weight'].default_value=.05
def card(name,p,s,angle,cell,sub=None):
 bpy.ops.mesh.primitive_plane_add(size=s,location=p,rotation=(math.pi/2,0,0))
 ob=bpy.context.object;ob.name=name;ob.rotation_euler.rotate_axis('Z',angle);ob.data.materials.append(m)
 for uv in ob.data.uv_layers.active.data:
  x,y=(0,.5) if cell==0 else ((.5,.5) if cell==1 else ((0,0) if cell==2 else (.5,0)))
  if sub is None: uv.uv=(x+.001+uv.uv.x*.498,y+.001+uv.uv.y*.498)
  else:
   u,v=sub
   uv.uv=(x+u/6+.002+uv.uv.x*.1626,y+v/6+.002+uv.uv.y*.1626)
 return ob
for i in range(4):card('Atlas quadrant '+str(i),((i%2)*.28-.14,0,.34-(i//2)*.28),.251,0,i)
def lamp(name,loc,power,size,color,target):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.size=size;d.color=color
 o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
lamp('Weak pale daylight',(-.6,-.75,.98),27,.73,(.97,.99,.93),(0,0,.22))
lamp('Muted fill',(.48,-.53,.5),8,.58,(1,.96,.85),(0,0,.25))
cd=bpy.data.cameras.new('Camera');c=bpy.data.objects.new('Camera',cd);sc.collection.objects.link(c);sc.camera=c
def render(name,p,target,lens):
 c.location=p;c.rotation_euler=(Vector(target)-c.location).to_track_quat('-Z','Y').to_euler();cd.lens=lens;sc.render.filepath=str(P/name)
 try:bpy.ops.render.render(write_still=True)
 except RuntimeError:
  if sc.cycles.device!='GPU':raise
  sc.cycles.device='CPU';bpy.ops.render.render(write_still=True)
if '--context-only' not in sys.argv:
 render('preview_atlas_cards.png',(.02,-1.0,.22),(0,0,.20),48)
for ob in list(sc.objects):
 if ob.type=='MESH':bpy.data.objects.remove(ob,do_unlink=True)
stem=bpy.data.materials.new('Subdued olive woody stem');stem.use_nodes=True
stem.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.101,.104,.060,1)
def branch(points):
 data=bpy.data.curves.new('Trailing ivy stem','CURVE');data.dimensions='3D';data.bevel_depth=.0023;data.bevel_resolution=3
 spl=data.splines.new('POLY');spl.points.add(len(points)-1)
 for i,p in enumerate(points):spl.points[i].co=(*p,1)
 ob=bpy.data.objects.new('Attached vine stems',data);sc.collection.objects.link(ob);ob.data.materials.append(stem)
for k in range(3):
 points=[]
 for i in range(11):
  side=(i%2)*2-1
  x=(k-1)*.123+.041*math.sin(i*.51+k*1.9); y=-.012*k-.008*math.cos(i*.7+k)
  z=.67-i*.054+.035*math.sin(k)
  points.append((x,y,z))
  j=(i*7+k*4)%9; col=j%3; row=2-j//3
  ang=(.49*math.sin(i*.98+k)+(.15 if side>0 else math.pi))
  card('Individually cropped ivy leaf',(x+side*.033,y-.008,z+.012),.103+.012*math.sin(i*1.3),ang,(i+k)%3,(col,row))
 branch(points)
for i in range(4):card('Overlapping lower moss',(-.17+i*.11,-.014*i,.081),.23,(i%3-1)*.16,3)
render('preview_foliage_context.png',(.20,-.95,.41),(0,-.03,.35),41)