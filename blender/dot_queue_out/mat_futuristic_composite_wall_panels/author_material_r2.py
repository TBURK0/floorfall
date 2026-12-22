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

def src(ch):
 return raw(BASE/'official_inputs'/('MetalPlates016A_2K-PNG_'+ch+'.png'))
C=src('Color');R=src('Roughness')[:,:,0]
L=C@np.array((.2126,.7152,.0722),dtype=np.float32)
# Find a real donor plate interior with no bright trim or heavy panel boundaries.
g=np.linspace(240,1830,15).astype(int)
q=min(((float(L[y-48:y+48,x-48:x+48].mean())+2*float(L[y-48:y+48,x-48:x+48].std()),y,x) for x in g for y in g))
_,Y,X=q
n=2048
ix=np.arange(n);ramp=(ix%192);ix2=np.where(ramp<96,ramp,191-ramp)
donor=L[Y-48+ix2[:,None],X-48+ix2[None,:]]
micro=np.clip(donor-np.median(donor),-.035,.035)
rough_donor=R[Y-48+ix2[:,None],X-48+ix2[None,:]]
u,v=np.meshgrid(np.arange(n,dtype=np.float32)/n,np.arange(n,dtype=np.float32)/n)
tau=np.pi*2
def rect(x,y,hx,hy,soft=.002):
 return np.clip((1-np.maximum(abs(x)/hx,abs(y)/hy))*min(hx,hy)/soft,0,1)
def cyc(x):return (x+.5)%1-.5
slit=np.zeros((n,n),np.float32);head=slit.copy();pits=slit.copy();frame=slit.copy()
z=np.zeros((n,n),np.float32);blue=z.copy()
rng=np.random.default_rng(52)
# Contrasting wall cassettes: broad top field, smaller dark kick panel, removable access face.
for x,y,hx,hy,value in [(.247,.29,.243,.282,.8),(.747,.29,.245,.282,.52),(.12,.722,.116,.143,.69),(.494,.722,.252,.143,.62),(.874,.722,.119,.143,.72),(.247,.935,.243,.062,.45),(.747,.935,.245,.062,.38)]:
 dx,dy=cyc(u-x),cyc(v-y)
 mask=rect(dx,dy,hx,hy,.0034);inset=rect(dx,dy,hx-.012,hy-.012,.004)
 z+=.0041*mask+.0065*inset
 blue+=value*mask
 frame+=np.clip(mask-inset,0,1)
 for sx in (-1,1):
  for sy in (-1,1):
   rho=np.hypot(cyc(u-(x+sx*(hx-.016))),cyc(v-(y+sy*(hy-.016))))
   bump=np.clip((.0041-rho)/.0022,0,1)
   head+=np.clip((.0063-rho)/.0012,0,1)
   z+=.0022*bump
for x,y,hx in [(.775,.408,.125),(.470,.740,.141)]:
 dx=cyc(u-x);dy=cyc(v-y)
 rim=rect(dx,dy,hx,.047,.0029)-rect(dx,dy,hx-.008,.037,.0032)
 frame+=.75*np.clip(rim,0,1);z+=rim*.0028
 for j in range(4):
  a=rect(dx,dy-(j-1.5)*.014,hx-.012,.0044,.0015)
  slit+=a;z-=.0048*a
# Scuffs and gravity runoff are constrained by continuous periodic coordinates.
flow=.50+.20*np.sin(tau*(9*u+.047*np.sin(tau*v)))+.16*np.sin(tau*(17*u+2*v))+.17*np.sin(tau*(23*u-v))
damp=np.clip((flow-.56)*1.8,0,.65)*(np.sin(tau*(v+.19))*.32+.47)
for j in range(92):
 x,y=rng.random(2);a,b=cyc(u-x),cyc(v-y)
 if j%7==0:
  g=rect(a,b+.28*a,rng.uniform(.014,.035),rng.uniform(.0006,.0014),.00068)
 else:
  g=np.clip(1-np.hypot(a,b*.68)/rng.uniform(.00035,.00125),0,1)
 pits=np.maximum(pits,g)
seam=(blue<.03).astype(np.float32)
scrape=np.clip(pits,.0,1)
scan=raw(BASE.parent/'mat_corroded_steel_plate'/'corroded_steel_plate_albedo.png')
grain=scan@np.array((.2126,.7152,.0722),dtype=np.float32)
grain-=np.median(grain)
shade=(np.sin(tau*(4*u-3*v))+.75*np.sin(tau*(7*u+6*v))+.35*np.cos(tau*(16*u-7*v)))*.012
edge_damage=(np.clip((abs(grain)-.049)*2.7,0,.16))*(np.minimum(frame+.4*head,1)+.20)
coat=.233+blue*.114+damp*(-.16)+micro*.38+grain*.28+shade+.024*np.sin(tau*(u+2*v))+.015*np.sin(tau*(3*u-4*v))
coat=coat*(1-.61*seam-.73*np.minimum(slit,1))+.045*frame+.10*scrape+.043*np.minimum(head,1)
green=np.array((.918,1.014,1.056),dtype=np.float32)
colors=np.clip(coat[:,:,None]*green+damp[:,:,None]*np.array((.008,.010,-.014))+edge_damage[:,:,None]*np.array((.26,.13,.065)),0,1)
z+=micro*.012-scrape*.0014
gy=(np.roll(z,-1,0)-np.roll(z,1,0))*.5*n/2.4
gx=(np.roll(z,-1,1)-np.roll(z,1,1))*.5*n/2.4
nr=np.stack((-gx,gy,np.ones_like(z)),axis=-1)
nr/=np.linalg.norm(nr,axis=-1,keepdims=True)
rr=np.clip(.44+rough_donor*.12+damp*.25+np.clip(abs(grain)*.25,0,.09)+seam*.14+.14*np.minimum(slit,1)-.22*np.minimum(head,1)-.06*scrape,.24,.92)
mt=np.clip(.115+.09*frame+.52*np.minimum(head,1)+.19*scrape-.07*damp,0,1)
save(albedo_out,colors);save(norm_out,nr*.5+.5);save(rough_out,rr);save(metal_out,mt)
for nam,a in [('albedo',colors),('normal',nr),('roughness',rr),('metal',mt)]:
 assert a.shape[:2]==(2048,2048) and np.isfinite(a).all() and float(a.std())>.013,(nam,a.std())
 edges=[float(abs(a[:,0]-a[:,-1]).mean()),float(abs(a[0]-a[-1]).mean())]
 adj=[float(abs(a[:,1:]-a[:,:-1]).mean()),float(abs(a[1:]-a[:-1]).mean())]
 print('PBR_QA',nam, 'range',float(a.min()),float(a.max()),'wrap',edges,'adjacent_mean',adj,flush=True)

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
mat=bpy.data.materials.new('Weathered modular composite cladding • 2.4m repeat');mat.use_nodes=True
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
verts=[(-1.2,0,0),(1.2,0,0),(1.2,0,2.4),(-1.2,0,2.4)]
mesh=bpy.data.meshes.new('Vertical texture sample');mesh.from_pydata(verts,[],[(0,1,2,3)]);mesh.update()
o=bpy.data.objects.new('2.4 x 2.4 m plate',mesh);sc.collection.objects.link(o);o.data.materials.append(mat)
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
render('preview_composite_wall.png',(.72,-3.60,1.41),(0,0,1.21),42)
for lp in mesh.loops:uv.data[lp.index].uv=((-.2,-.2),(1.8,-.2),(1.8,1.8),(-.2,1.8))[lp.vertex_index]
render('preview_composite_repeat.png',(.22,-3.90,1.34),(0,0,1.23),43)

for lp in mesh.loops:uv.data[lp.index].uv=((0,0),(1,0),(1,1),(0,1))[lp.vertex_index]
render('preview_composite_oblique_detail.png',(1.67,-2.22,1.04),(.50,0,1.12),56)