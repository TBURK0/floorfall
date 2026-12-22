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

N=2048
u,v=np.meshgrid(np.arange(N,dtype=np.float32)/N,np.arange(N,dtype=np.float32)/N)
tau=math.tau
def cyc(a):return (a+.5)%1-.5
def rgb(path):return raw(BASE/'official_inputs'/path)
def pinput(prefix,ch):
 return rgb((('SheetMetal002_2K-PNG_'+{'diff':'Color','rough':'Roughness','nor_gl':'NormalGL','opacity':'Opacity'}[ch]) if prefix=='perforated' else prefix+'_'+ch)+'.png')
def surface(prefix):
 a=pinput(prefix,'diff'); r=pinput(prefix,'rough')[:,:,0]; n=pinput(prefix,'nor_gl')*2-1
 L=a@np.array((.2126,.7152,.0722),dtype=np.float32)
 ox=np.clip((a[:,:,0]-a[:,:,2]-.034)*4.6,0,.78)
 trough=np.clip(.07+.25*np.sin(tau*(6*u+.11*np.sin(tau*v)))+.21*np.sin(tau*(8*u-2*v))+.16*np.cos(tau*(17*u+3*v)),0,.52)
 z=np.zeros_like(L)
 mode={'perforated':0,'diamond':1,'corrugated':2}[prefix]
 for x,y,rx,ry,amp in [(.16,.54,.09,.17,.0032),(.61,.73,.154,.095,.0054),(.85,.29,.084,.123,.0030)]:
  dx=cyc(u-x)/rx;dy=cyc(v-y)/ry
  w=np.clip(1-dx**2-dy**2,0,1)**3
  z-=w*amp*(1.4 if mode==2 else .65)
  trough=np.clip(trough+w*.23,0,.68)
 gy=(np.roll(z,-1,0)-np.roll(z,1,0))*.5*N/2.0
 gx=(np.roll(z,-1,1)-np.roll(z,1,1))*.5*N/2.0
 n[:,:,:2]+=np.stack((-gx,gy),axis=-1)
 n/=np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),.03)
 coat=.84*L+.042
 shade=(coat*(1-.32*trough))[:,:,None]*np.array((.96,1.014,1.026))
 shade+=(a-L[:,:,None])*.33+ox[:,:,None]*np.array((.067,.029,.011))-.025*trough[:,:,None]
 if mode==0:
  src=raw(BASE.parent/'mat_corroded_steel_plate'/'corroded_steel_plate_albedo.png')
  ox2=np.clip((src[:,:,0]-src[:,:,2]-.021)*7.8,0,.70)
  lg=src@np.array((.2126,.7152,.0722),dtype=np.float32)
  shade=.63*shade + .29*lg[:,:,None]*np.array((.93,.955,.91))
  shade += ox2[:,:,None]*np.array((.07,.028,.003))*np.clip(.27+trough[:,:,None],0,.88)
  ox=np.maximum(ox*.67,ox2*.79)
 if mode==2:shade=shade*.94+np.array((.035,.037,.036))
 rough=np.clip((.52+.08*mode)*r+(.22 if mode==0 else .15)+.20*ox+.17*trough,.28,.88)
 metal=np.clip(.80-ox*.53-trough*.39-(.11 if mode==1 else 0),.09,.83)
 files=dict(a=prefix+'_color.candidate.png',n=prefix+'_surface.candidate.png',r=prefix+'_sheen.candidate.png',m=prefix+'_conductance.candidate.png')
 for k,px in [('a',shade),('n',n*.5+.5),('r',rough),('m',metal)]:
  assert px.shape[:2]==(N,N) and np.isfinite(px).all() and px.std()>.014,(prefix,k)
  save(files[k],px)
  e=(float(abs(px[:,0]-px[:,-1]).mean()),float(abs(px[0]-px[-1]).mean()))
  q=(float(abs(px[:,1:]-px[:,:-1]).mean()),float(abs(px[1:]-px[:-1]).mean()))
  print('MATERIAL54',prefix,k,'wrap',e,'adjacent',q,flush=True)
 if mode==0:
  op_path=BASE/'official_inputs/SheetMetal002_2K-PNG_Opacity.png'
  if op_path.is_file():op=pinput(prefix,'opacity')[:,:,0]
  else:
   d=rgb('SheetMetal002_2K-PNG_Displacement.png')[:,:,0]
   op=np.clip((d-.055)*22,0,1)
  assert .045<float((op<.2).mean())<.69 and float((op>.7).mean())>.25
  print('MATERIAL54 holes source opacity:',op_path.is_file(),'area',float((op<.2).mean()),flush=True)
  files['op']=prefix+'_cutout.candidate.png';save(files['op'],op)
 return files
records={tag:surface(tag) for tag in ('perforated','diamond','corrugated')}
def show(tag,files):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene;s.unit_settings.system='METRIC'
 scale={'perforated':.5,'diamond':.25,'corrugated':1.5}[tag]
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=16;s.cycles.use_denoising=True
 s.render.resolution_x=900;s.render.resolution_y=700;s.render.resolution_percentage=100
 s.world=bpy.data.worlds.new('Dark surrounding hall');s.world.use_nodes=True
 bg=s.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.13,.15,.14,1);bg.inputs[1].default_value=.34
 mat=bpy.data.materials.new(tag+' sheet metal');mat.use_nodes=True; nt=mat.node_tree;bs=nt.nodes['Principled BSDF']
 def input_tex(key,target,linear=False):
  n=nt.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(P/files[key]));n.extension='REPEAT'
  if linear:n.image.colorspace_settings.name='Non-Color'
  nt.links.new(n.outputs['Color'],target)
 input_tex('a',bs.inputs['Base Color']);input_tex('r',bs.inputs['Roughness'],1);input_tex('m',bs.inputs['Metallic'],1)
 n=nt.nodes.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=.80;input_tex('n',n.inputs['Color'],1);nt.links.new(n.outputs['Normal'],bs.inputs['Normal'])
 if 'op' in files:input_tex('op',bs.inputs['Alpha'],1)
 def panel(name,y,w,h,mt):
  me=bpy.data.meshes.new(name);me.from_pydata([(-w*.5,y,0),(w*.5,y,0),(w*.5,y,h),(-w*.5,y,h)],[],[(0,1,2,3)]);me.update()
  o=bpy.data.objects.new(name,me);s.collection.objects.link(o);o.data.materials.append(mt);o.scale=(scale,scale,scale)
  uv=me.uv_layers.new(name='Tile');return me,uv
 me,uv=panel(tag,0,2,2,mat)
 def uvset(lo,hi):
  for lp in me.loops:uv.data[lp.index].uv=((lo,lo),(hi,lo),(hi,hi),(lo,hi))[lp.vertex_index]
 uvset(0,1)
 if 'op' in files:
  bk=bpy.data.materials.new('Nonemissive warm view-through verification panel');bk.use_nodes=True; bk.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.085,.051,.020,1);bk.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.87
  back,_=panel('Only preview backplate stands well behind openings',.17,1.56,2,bk)
 def lamp(name,loc,power,size,color,target):
  d=bpy.data.lights.new(name,'AREA');d.energy=power*scale**2;d.size=size*scale;d.color=color
  o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=Vector(loc)*scale;o.rotation_euler=(Vector(target)*scale-o.location).to_track_quat('-Z','Y').to_euler()
 lamp('Local daylight oblique',(-1.8,-1.09,2.66),295,1.05,(.95,.99,.93),(0,0,1.19))
 lamp('Soft test spill',(2.05,-2.13,1.9),72,2.15,(1,.94,.82),(0,0,1.07))
 cd=bpy.data.cameras.new('Camera');cam=bpy.data.objects.new('Camera',cd);s.collection.objects.link(cam);s.camera=cam
 def render(name,p,t,lens):
  cam.location=Vector(p)*scale;cam.rotation_euler=(Vector(t)*scale-cam.location).to_track_quat('-Z','Y').to_euler();cd.lens=lens
  s.render.filepath=str(P/name);bpy.ops.render.render(write_still=True)
 render('preview_'+tag+'_close.png',(.65,-2.60,1.29),(0,0,1.01),42)
 uvset(-.19,1.81)
 render('preview_'+tag+'_shifted_repeat.png',(.27,-2.86,1.33),(0,0,1.01),42)
for tag,files in records.items():show(tag,files)
