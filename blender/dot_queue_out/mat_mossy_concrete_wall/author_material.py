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
a=raw('input_diff.png')
L=np.sum(a*np.array([.2126,.7152,.0722],dtype=np.float32),axis=-1)
m=np.clip((a[:,:,1]-a[:,:,0]+.022)*5+.25,0,1)
a=(L[:,:,None]+(a-L[:,:,None])*.27)*.88 + m[:,:,None]*np.array([-.018,-.004,.006])
save('mossy_concrete_albedo.png',a);shutil.copyfile(P/'input_nor_gl.png',P/'mossy_concrete_normal_gl.png')
r=raw('input_rough.png')[:,:,0];save('mossy_concrete_roughness.png',r*.91+np.where(m>.5,.04,.07))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.unit_settings.system='METRIC'
sc.render.engine='CYCLES';sc.cycles.samples=18;sc.cycles.use_denoising=True
sc.render.resolution_x=1180;sc.render.resolution_y=880;sc.render.resolution_percentage=100
sc.world=bpy.data.worlds.new('Muted ambient');sc.world.color=(.16,.17,.15)
sc.view_settings.view_transform='AgX'
mat=bpy.data.materials.new('Mossy concrete • three metre repeat');mat.use_nodes=True
nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF')
def input_tex(file,socket,noncolor=False):
 n=nt.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(P/file));n.extension='REPEAT'
 if noncolor:n.image.colorspace_settings.name='Non-Color'
 nt.links.new(n.outputs['Color'],socket)
input_tex('mossy_concrete_albedo.png',bs.inputs['Base Color'])
input_tex('mossy_concrete_roughness.png',bs.inputs['Roughness'],True)
norm=nt.nodes.new('ShaderNodeNormalMap');norm.inputs['Strength'].default_value=.86
input_tex('mossy_concrete_normal_gl.png',norm.inputs['Color'],True);nt.links.new(norm.outputs['Normal'],bs.inputs['Normal'])
verts=[(-1.5,0,0),(1.5,0,0),(1.5,0,3),(-1.5,0,3)]
mesh=bpy.data.meshes.new('Vertical texture sample');mesh.from_pydata(verts,[],[(0,1,2,3)]);mesh.update()
o=bpy.data.objects.new('3 x 3 m wall patch',mesh);sc.collection.objects.link(o);o.data.materials.append(mat)
uv=mesh.uv_layers.new()
for lp in mesh.loops:uv.data[lp.index].uv=((0,0),(1,0),(1,1),(0,1))[lp.vertex_index]
def lamp(name,loc,power,size,color,target):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=color
 o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
lamp('Oblique warm-neutral key',(-2.3,-.96,3.2),235,1.65,(1,.965,.90),(0,0,1.4))
lamp('Neutral readable bounce',(2,-3,2.2),95,2.8,(.91,1,.94),(0,0,1.35))
cd=bpy.data.cameras.new('Camera');cam=bpy.data.objects.new('Camera',cd);sc.collection.objects.link(cam);sc.camera=cam
def render(name,position,target,lens):
 cam.location=position;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cd.lens=lens
 sc.render.filepath=str(P/name);bpy.ops.render.render(write_still=True)
render('preview_wall.png',(.55,-3.55,1.59),(0,0,1.52),48)
render('preview_raking_close.png',(.85,-1.66,1.79),(-.3,0,1.45),56)
for lp in mesh.loops: uv.data[lp.index].uv=((-0.30,-0.30),(1.70,-0.30),(1.70,1.70),(-0.30,1.70))[lp.vertex_index]
render('preview_repeat_qa.png',(.32,-3.7,1.59),(0,0,1.52),40)