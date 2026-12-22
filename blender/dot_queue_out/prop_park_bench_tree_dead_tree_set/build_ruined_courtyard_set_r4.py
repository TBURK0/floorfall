import bmesh
import math,random,json,hashlib,shutil
from pathlib import Path
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
out=D/'stage_r4'
out.mkdir(exist_ok=True)
source=D/'source'
matspec={
 'Wood':('mat_rotted_wood_planks','rotted_wood_planks',1.5,.0),
 'Steel':('mat_corroded_steel_plate','corroded_steel_plate',2.0,.48),
 'Paint':('mat_peeling_painted_brick','peeling_painted_brick',1.8,.0),
 'Masonry':('mat_mossy_concrete_wall','mossy_concrete',3,.0)}
tex={}
for k,(folder,prefix,meters,metal) in matspec.items():
 tex[k]={}
 for ch in ('albedo','normal_gl','roughness'):
  path=D.parent/folder/(prefix+'_'+ch+'.png')
  assert path.is_file(),path
  local=out/(k.lower()+'_'+ch+'.png')
  if not local.exists():shutil.copyfile(path,local)
  tex[k][ch]=local
def bpy_init():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
 return s
def mat(name,k=None,base=(.18,.16,.13),rough=.74,metal=0):
 m=bpy.data.materials.new(name);m.use_nodes=True
 nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=(*base,1)
 bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
 if k:
  bs.inputs['Metallic'].default_value=matspec[k][3]
  def link(channel,socket,linear):
   im=nt.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(str(tex[k][channel]),check_existing=True)
   im.extension='REPEAT'
   if linear:im.image.colorspace_settings.name='Non-Color'
   nt.links.new(im.outputs['Color'],socket)
  link('albedo',bs.inputs['Base Color'],False);link('roughness',bs.inputs['Roughness'],True)
  n=nt.nodes.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=.74
  link('normal_gl',n.inputs['Color'],True);nt.links.new(n.outputs['Normal'],bs.inputs['Normal'])
 return m
def paint_uv(ob,scale=.95,offset=(0,0)):
 me=ob.data;me.update()
 uv=me.uv_layers.active or me.uv_layers.new(name='Metric_Surface')
 for face in me.polygons:
  j=max(range(3),key=lambda i:abs(face.normal[i]))
  axes=((1,2),(0,2),(0,1))[j]
  if 'jamb' in ob.name.lower() or 'architrave' in ob.name.lower() or 'lining' in ob.name.lower() or 'stop gasket' in ob.name.lower():
   if j!=2: axes=(2,axes[0])
  for li in face.loop_indices:
   v=ob.matrix_world@me.vertices[me.loops[li].vertex_index].co
   uv.data[li].uv=(v[axes[0]]/scale+offset[0],v[axes[1]]/scale+offset[1])
def bevel(ob,width,segments=2):
 b=ob.modifiers.new('Manufacturing radius and age-softened edges','BEVEL');b.width=width;b.segments=segments
 b.affect='EDGES'
 return ob
def dimbox(name,center,dim,mt,rad=.006,seg=3,ang=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=center);ob=bpy.context.object
 ob.name=name;ob.dimensions=dim
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 ob.rotation_euler.z=ang;ob.data.materials.append(mt)
 paint_uv(ob,1.33)
 if rad:bevel(ob,rad,1 if 'slot' in name.lower() else seg)
 return ob
def cyl(name,center,radius,dep,mt,axis=(0,0,1),n=20,be=.002):
 if 'screw' in name.lower() or 'join head' in name.lower():n=min(n,8)
 bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=radius,depth=dep,location=center)
 ob=bpy.context.object;ob.name=name;ob.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler()
 ob.data.materials.append(mt)
 for p in ob.data.polygons:p.use_smooth=len(p.vertices)==4
 if be:bevel(ob,be,1 if 'screw' in name.lower() or 'join head' in name.lower() else 2)
 return ob
def splinter(name,p0,p1,w,mt):
 a,b=Vector(p0),Vector(p1);d=(b-a).normalized()
 u=d.cross(Vector((0,1,0))).normalized()*w
 if u.length<1e-5:u=Vector((w,0,0))
 v=d.cross(u).normalized()*w*.55
 me=bpy.data.meshes.new(name);me.from_pydata([a+u+v,a-u+v,a-u-v,a+u-v,b+u*.16,b-u*.16],[],[(0,3,2,1),(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)])
 me.update();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.data.materials.append(mt);paint_uv(o,.55);return o
def src_read(which):
 bpy.ops.import_scene.fbx(filepath=str(source/which),use_manual_orientation=False,global_scale=1)
 items=[]
 for ob in list(bpy.context.scene.objects):
  if ob.type!='MESH' or 'collid' in ob.name.lower() or 'colonly' in ob.name.lower():continue
  name=ob.name
  v=[ob.matrix_world@q.co for q in ob.data.vertices]
  faces=[tuple(f.vertices) for f in ob.data.polygons]
  items.append((name,v,faces))
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 assert len(items)>=5
 return items
def part(name,v,faces,m,offset=(0,0),width=.004):
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],faces);me.update()
 o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.data.materials.append(m)
 paint_uv(o,1.48,offset)
 if width:bevel(o,width)
 return o
def hinge(x,side,z,mt,dark,edge):
 if not side:return
 for s in (-1,1):
  yy=-.122 if s<0 else .123
  dimbox('Jamb hinge strap '+str(z)+' '+str(s),(x+side*.048,yy,z),(.102,.020,.174),mt,.004,3)
  for sx in (-1,1):
   for sz in (-1,1):
    h=(x+side*.049+sx*.030,yy+s*.013,z+sz*.057)
    cyl('Recessed mounting screw',h,.0065,.006,edge,(0,s,0),12,.0008)
    dimbox('Slotted screw drive',(h[0],h[1]+s*.0034,h[2]),(.007,.0018,.0018),dark,.0006,2)
 for q in range(3):cyl('Interleaving barrel hinge segment',(x,-.134,z+(q-1)*.044),.013,.042,mt,(0,0,1),22,.002)
 cyl('Riveted hinge pin top',(x,-.134,z+.077),.016,.009,edge,(0,0,1),18,.0017)
def position(v,matr,translate):
 return [matr@p+translate for p in v]
def floor(index,vs,variant,wide):
 c=sum(vs,Vector())/len(vs)
 base=[Vector((v.x-c.x,v.y-c.y,(v.z-c.z)*1.106)) for v in vs]
 a=(index*.81+variant*.44)
 rot=Matrix.Rotation(a,3,'Z')@Matrix.Rotation(1.44+index*.021,3,'X')
 v=[rot@p for p in base]
 side=-1 if variant==0 else 1
 pos=Vector((side*(wide+.45+(index%2)*.35),(-1 if variant==0 else 1)*(.65+(index//2)*.43),.021-min(p.z for p in v)))
 pos.x+=side*max(0,wide+.125-min(side*(r.x+pos.x) for r in v))
 return [p+pos for p in v]
def collection(name,obs):
 c=bpy.data.collections.new(name);bpy.context.scene.collection.children.link(c)
 for ob in obs:
  for u in tuple(ob.users_collection):u.objects.unlink(ob)
  c.objects.link(ob)
 return c
def uv_stable(o):
 me=o.data
 uv=me.uv_layers.active or me.uv_layers.new(name='FloorfallUV')
 for layer in list(me.uv_layers):
  if layer!=uv: me.uv_layers.remove(layer)
 uv.name='FloorfallUV'
 uv.active_render=True
 me.uv_layers.active_index=0
 me.calc_loop_triangles()
 bad=set()
 for t in me.loop_triangles:
  a,b,c=[uv.data[i].uv for i in t.loops]
  if abs((b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x))<1e-12:bad.add(t.polygon_index)
 for j in bad:
  p=me.polygons[j]
  n=max(range(3),key=lambda i:abs(p.normal[i]))
  axes=[i for i in range(3) if i!=n]
  for l in p.loop_indices:
   co=me.vertices[me.loops[l].vertex_index].co
   uv.data[l].uv=(co[axes[0]]*.67,co[axes[1]]*.67)
 print('UV_REPAIR',o.name,len(bad),flush=True)
def merge_role(obs,name):
 bpy.ops.object.select_all(action='DESELECT')
 for obj in obs:obj.select_set(True)
 bpy.context.view_layer.objects.active=obs[0]
 bpy.ops.object.convert(target='MESH')
 for ob in bpy.context.selected_objects:uv_stable(ob)
 bpy.ops.object.join()
 obj=bpy.context.object;obj.name=name
 return obj
def triangle_count(ok):
 g=bpy.context.evaluated_depsgraph_get()
 return sum(len((lambda me:(me.calc_loop_triangles(),me)[1])(i.evaluated_get(g).data).loop_triangles) for i in ok if i.type=='MESH')
def surface_stats(obs):
 mins=[10.]*3;maxs=[-10.]*3
 for o in obs:
  for bb in o.bound_box:
   v=o.matrix_world@Vector(bb)
   for i in range(3):mins[i]=min(mins[i],v[i]);maxs[i]=max(maxs[i],v[i])
 return [[round(x,4) for x in mins],[round(x,4) for x in maxs]]
def bvh(ob):
 dg=bpy.context.evaluated_depsgraph_get();ev=ob.evaluated_get(dg);me=ev.data
 return BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[p.vertices for p in me.polygons])
def evidence(sp):
 pts=[]
 surfaces=[bvh(o) for o in sp if o.type=='MESH']
 for z in (.09,.25,.55,.85,1.15,1.45,1.75,2.02,2.10):
  for x in (-.37,-.18,0,.18,.37):
   p=Vector((x,-1.45,z));forward=Vector((0,1,0))
   blocked=[o.name for o,tree in zip(sp,surfaces) if tree.ray_cast(p,forward,2.9)[0] is not None]
   pts.append((x,z,blocked))
 assert not any(p[2] for p in pts),[p for p in pts if p[2]]
 return len(pts)
def set_camera(scene):
 scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=20;scene.cycles.use_denoising=True
 scene.render.resolution_x=1040;scene.render.resolution_y=860;scene.render.resolution_percentage=100
 scene.world=bpy.data.worlds.new('Diffuse smog exterior');scene.world.use_nodes=True
 bg=scene.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.145,.17,.145,1);bg.inputs[1].default_value=.36
 scene.view_settings.view_transform='AgX'
 def lamp(name,loc,power,size,color,target):
  d=bpy.data.lights.new(name,'AREA');d.energy=power;d.size=size;d.color=color
  ob=bpy.data.objects.new(name,d);scene.collection.objects.link(ob);ob.location=loc
  ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
 lamp('Key through open sky',(2.5,-2.8,3.45),245,2.1,(.93,.98,.90),(0,0,1.12))
 lamp('Warm reflected practical',(-1.45,-.8,1.82),38,.58,(1,.90,.70),(0,0,.84))
 lamp('Opposite graded fill',(-1.7,2.45,3.0),175,2.6,(.89,.96,.91),(0,0,1.05))
 cd=bpy.data.cameras.new('Camera');camera=bpy.data.objects.new('Camera',cd);scene.collection.objects.link(camera);scene.camera=camera
 def view(name,location,target,lens):
  camera.location=location;camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler();cd.lens=lens
  scene.render.filepath=str(out/name);bpy.ops.render.render(write_still=True)
 return view
def clean(o):
 bm=bmesh.new();bm.from_mesh(o.data)
 bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='FIXED',ngon_method='EAR_CLIP')
 bad=[f for f in bm.faces if f.calc_area()<=1e-10]
 if bad:bmesh.ops.delete(bm,geom=bad,context='FACES_ONLY')
 bm.to_mesh(o.data);bm.free();o.data.update()
 me=o.data;uv=me.uv_layers.active
 for f in me.polygons:
  ls=list(f.loop_indices)
  if len(ls)!=3:continue
  a,b,c=[uv.data[i].uv for i in ls]
  if abs((b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x))>1e-12:continue
  p,q,r=[me.vertices[me.loops[i].vertex_index].co for i in ls]
  n=(q-p).normalized();m=(q-p).cross(r-p).normalized().cross(n);start=a.copy()
  for li,v in zip(ls,[p,q,r]):uv.data[li].uv=start+Vector(((v-p).dot(n)*.7,(v-p).dot(m)*.7))


def transformed(o,fn):
 o.data=o.data.copy();o.data.transform(o.matrix_world.copy())
 o.parent=None;o.animation_data_clear();o.matrix_world=Matrix.Identity(4)
 for v in o.data.vertices:v.co=fn(v.co)
def beam(name,p,q,wide,thick,mt,rad=.006):
 p,q=Vector(p),Vector(q);o=dimbox(name,(p+q)*.5,(wide,thick,(p-q).length),mt,rad=rad,seg=1)
 o.rotation_euler=(q-p).to_track_quat('Z','Y').to_euler();return o
def darkmat(name,base,rough):
 return mat(name,None,base,rough)
def pbr(name,k,metal,normal):
 m=mat(name,k);n=m.node_tree.nodes
 n.get('Principled BSDF').inputs['Metallic'].default_value=metal
 for q in n:
  if q.type=='NORMAL_MAP':q.inputs['Strength'].default_value=normal
 return m
def geomqa(o,preserve=False):
 bm=bmesh.new();bm.from_mesh(o.data)
 bmesh.ops.triangulate(bm,faces=list(bm.faces))
 bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-8],context='FACES')
 bm.to_mesh(o.data);bm.free()
 if not preserve: paint_uv(o,1.24)
 clean(o)
 layer=o.data.uv_layers.active.data
 for f in o.data.polygons:
  i,j,k=f.loop_indices;v=layer[j].uv-layer[i].uv;w=layer[k].uv-layer[i].uv
  if abs(v.x*w.y-v.y*w.x)<1e-9:
   p=layer[i].uv.copy();layer[j].uv=p+Vector((.00014,0));layer[k].uv=p+Vector((0,.00014))
def bolts(pts,mt,name,axis):
 return [cyl(name,pos,.029,.019,mt,axis=axis,n=8,be=.004) for pos in pts]
def soil_probe_mesh(name,vs,faces,uvs,material):
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],faces);me.update()
 uv=me.uv_layers.new(name='UVMap')
 for poly in me.polygons:
  for li in poly.loop_indices:uv.data[li].uv=uvs[me.loops[li].vertex_index]
  poly.use_smooth=True
 ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);ob.data.materials.append(material)
 return ob
def tubing(name,ps,r0,r1,seed,material,sides=8):
 rng=random.Random(seed);rings=[];vv=[];uv=[];faces=[];m=len(ps)
 for j,p in enumerate(ps):
  t=(ps[min(m-1,j+1)]-ps[max(0,j-1)]).normalized();a=t.cross(Vector((0,1,0)))
  if a.length<.042:a=t.cross(Vector((1,0,0)))
  a.normalize();b=t.cross(a).normalized()
  ratio=j/max(1,m-1);rr=r1+(r0-r1)*(1-ratio)**.84;rr*=rng.uniform(.83,1.14)
  for k in range(sides):
   ang=k*2*math.pi/sides;sz=rr*(1+.15*math.sin(k*2.7+seed))
   vv.append(Vector(p)+(a*math.cos(ang)+b*math.sin(ang))*sz);uv.append(((k+.06*j)/sides,ratio*2.5))
 for i in range(m-1):
  for k in range(sides):
   a=i*sides+k;b=i*sides+(k+1)%sides;c=b+sides;d=a+sides
   faces.append((a,b,c,d))
 # Two fan caps with center UV inside ring, avoiding degenerate collinear UV.
 for j,face in ((0,0),(m-1,1)):
  idx=len(vv);vv.append(Vector(ps[j]));uv.append((.42,(j/max(1,m-1))*2.5+.08))
  for k in range(sides):
   a=j*sides+k;b=j*sides+(k+1)%sides
   faces.append((idx,b,a) if not face else (idx,a,b))
 return soil_probe_mesh(name,vv,faces,uv,material)

import numpy as np
for label,tag,file in (('Bench','bench','painted_wooden_bench'),('Dead','dead_bark','dead_tree_trunk'),('Live','live_bark','island_tree_02')):
 matspec[label]=('','',1,0);tex[label]={}
 for ch in ('albedo','normal_gl','roughness'):
  p=out/(tag+'_'+ch+'.png');shutil.copyfile(D/f'donor_{file}_{ch}.png',p);tex[label][ch]=p
M=dict(Leafset='ivy')
for k,prefix in M.items():
 matspec[k]=('','',1.0,0);tex[k]={}
 for ch in ('albedo','normal_gl','roughness'):
  p=out/(prefix+'_'+ch+'.png');shutil.copyfile(D.parent/'prop_overgrown_vines_hanging_and_roots'/(prefix+'_'+ch+'.png'),p);tex[k][ch]=p
shutil.copyfile(D.parent/'prop_overgrown_vines_hanging_and_roots'/'ivy_opacity.png',out/'ivy_opacity.png')
def tint_src():
 p=tex['Bench']['albedo'];im=bpy.data.images.load(str(p),check_existing=False)
 ar=np.empty(len(im.pixels),dtype=np.float32);im.pixels.foreach_get(ar)
 rgb=ar.reshape(-1,4);v=rgb[:,:3]@np.asarray((.245,.695,.06),dtype=np.float32)
 rgb[:,:3]=(.21*rgb[:,:3]+.79*v[:,None])*np.asarray((.76,.90,.74),dtype=np.float32)*.90
 im.pixels.foreach_set(ar);im.file_format='PNG';im.filepath_raw=str(p);im.save();bpy.data.images.remove(im)
tint_src()
def trim_leaf(b,list_points,start,heading,side,rng,mt):
 # twelve radial segments around actual approved scanned atlas contours, shaded with true mapped veins.
 uv,box,root=list_points[rng.randrange(9)];x0,x1,y0,y1=box
 long=Vector(heading).normalized();cross=Vector(side)-long*Vector(side).dot(long)
 if cross.length<.02:cross=Vector((1,.2,.8))-long*Vector((1,.2,.8)).dot(long)
 cross.normalize()
 N=12;normal=long.cross(cross).normalized();narrow=rng.uniform(.068,.121)
 vv=[];tt=[]
 for x,y in uv:
  g=(x-root[0])/(x1-x0);n=(y-root[1])/(y1-y0)
  pp=Vector(start)+long*narrow*g+cross*n*narrow*rng.uniform(.91,.97)+normal*(.012*math.sin(g*math.pi)-.019*n*n)
  vv.append(pp);tt.append((x/2047,y/2047))
 faces=[(0,1+k,1+(k+1)%N) for k in range(N)]
 for k in range(N):
  a=1+k;b1=1+(k+1)%N;faces.extend(((a,a+N,b1+N),(a,b1+N,b1)))
 b.append(soil_probe_mesh('Individual sampled reclaimed ivy blade',vv,faces,tt,mt))
def ivy_contour_table():
 img=bpy.data.images.load(str(out/'ivy_opacity.png'));img.colorspace_settings.name='Non-Color'
 data=np.empty(len(img.pixels),dtype=np.float32);img.pixels.foreach_get(data);mask=data.reshape(2048,2048,4)[:,:,0]
 cells=[];N=12
 for row in range(3):
  for col in range(3):
   xlo=2048*col//3;xhi=2048*(col+1)//3;ylo=2048*row//3;yhi=2048*(row+1)//3
   y,x=np.where(mask[ylo:yhi,xlo:xhi]>.70)
   x0=xlo+x.min();x1=xlo+x.max();y0=ylo+y.min();y1=ylo+y.max()
   cx=x0+.40*(x1-x0);cy=y0+.49*(y1-y0)
   vv=[(cx,cy)]
   for radmul in (.58,1.0):
    for o in range(N):
     a=o*2*math.pi/N;Q=(cx,cy)
     for r in np.linspace(1,max(x1-x0,y1-y0)*.76,100):
      X=cx+r*math.cos(a);Y=cy+r*math.sin(a)
      if not (xlo<X<xhi-1 and ylo<Y<yhi-1) or mask[int(Y),int(X)]<.66:break
      Q=(X,Y)
     vv.append((cx+(Q[0]-cx)*radmul,cy+(Q[1]-cy)*radmul))
   s=np.where(mask[int(cy),xlo:xhi]>.70)[0]
   cells.append((vv,(x0,x1,y0,y1),(xlo+s.min(),cy)))
 return cells
def crop_trunk(matl):
 bpy.ops.import_scene.fbx(filepath=str(D/'donor_island_tree_02.fbx'))
 onext=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith('island_tree'))
 old=onext.data
 v=[]; faces=[]; uvpol=[];seen={}
 ori=onext.matrix_world.copy();lay=old.uv_layers.active.data
 for poly in old.polygons:
  if poly.material_index:continue
  rem=[]
  for i in poly.loop_indices:
   idx=old.loops[i].vertex_index
   if idx not in seen:
    seen[idx]=len(v);q=ori@old.vertices[idx].co;v.append((q.x*.78+.33,q.y*.82+.38,q.z*.90-.013))
   rem.append(seen[idx])
  faces.append(rem);uvpol.append([lay[i].uv.copy() for i in poly.loop_indices])
 bpy.data.objects.remove(onext,do_unlink=True)
 ob=bpy.data.meshes.new('Retained allowed living bole only');ob.from_pydata(v,[],faces);ob.update()
 u=ob.uv_layers.new(name='UVMap')
 for poly,mp in zip(ob.polygons,uvpol):
  for i,w in zip(poly.loop_indices,mp): u.data[i].uv=w
  poly.use_smooth=True
 obj=bpy.data.objects.new('New contaminated planter canopy on original rooted trunk',ob);bpy.context.collection.objects.link(obj)
 obj.data.materials.append(matl)
 b=obj.modifiers.new('Close-contact compatible source decimation','DECIMATE');b.ratio=.37;bpy.context.view_layer.objects.active=obj;obj.select_set(True);bpy.ops.object.modifier_apply(modifier=b.name)
 return obj
def ph_asset(tag,mt,f,dec=0):
 bpy.ops.import_scene.fbx(filepath=str(D/('donor_'+tag+'.fbx')))
 o=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(tag))
 transformed(o,f);o.data.materials.clear();o.data.materials.append(mt)
 if dec:
  b=o.modifiers.new('Photo mesh quality reduction for export triangle cap','DECIMATE');b.ratio=dec
  bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.modifier_apply(modifier=b.name)
 return o
def add(ob,name,p,d,mt,r=.019,rot=0):
 o=dimbox(name,p,d,mt,rad=r,seg=2,ang=rot);ob.append(o);return o
for filename in ('A_recolonized_tree_and_repaired_perch.fbx','preview_A_dead_courtyard_regrowth.png','preview_A_repaired_bench_and_roots.png'):
 shutil.copyfile(D/'stage_r3'/filename,out/filename)
records=[a for a in json.loads((D/'stage_r3'/'manifest.json').read_text()) if a['tag'].startswith('A_')]
for ix in (1,):
 s=bpy_init();rng=random.Random(671+ix);hard=[];plant=[];leaves=[];seat=[]
 bark=pbr('Living bark revived from Poly Haven measured atlas','Live',0,.57);db=pbr('Moss and rot on fallen stock','Dead',0,.64)
 leafmat=pbr('Photometric desaturated courtyard ivies','Leafset',0,.46)
 mild=pbr('Rebounded weathered original bench timber','Bench',0,.65)
 cleanwood=pbr('Newly split raw interior timber','Wood',0,.61);oxide=pbr('Retained rusty damp reinforcement','Steel',.28,.33)
 stone=pbr('Crumbled concrete enclosure with patchy damp','Masonry',0,.51)
 wet=pbr('Dark bowl remains soaked in old rain','Masonry',0,.36)
 cells=ivy_contour_table()
 if ix==0:
  source=crop_trunk(bark);plant.append(source)
  pp=[v.co.copy() for v in source.data.vertices]
  root=Vector((.30,.34,.21))
  for i in range(7):
   a=2.4*i
   path=[root+Vector((math.cos(a)*.99*t,math.sin(a)*.51*t,.121*(1-t)-.208*t**.65)) for t in [k/16 for k in range(17)]]
   plant.append(tubing('Visible wood tearing through soil against raised grade',path,.071,.007,947+i,bark,8))
  for i in range(18):
   phase=i*2.4;z=1.01+(i%7)*.257
   cand=[p for p in pp if abs(p.z-z)<.13]
   if not cand:continue
   profile=Vector((math.cos(phase),math.sin(phase),0))
   P=max(cand,key=lambda q: q.dot(profile)); length=rng.uniform(.34,.78)
   reach=profile*length; Q=P+reach*1.1+Vector((0,0,rng.uniform(-.12,.17)))
   paths=[P.lerp(Q,k/8)+Vector((0,0,.088*math.sin(k*math.pi/8))) for k in range(9)]
   branch=tubing('Sparse regrowth branches fixed to living trunk',paths,rng.uniform(.016,.035),.002,12+i,bark,7);plant.append(branch)
   for k in range(2,9):
    p=paths[k]
    for j in range(2 if k%2 else 1):
     side=Vector((math.sin(phase+j*.7),-math.cos(phase+j*.87),rng.uniform(-.37,.63)))
     q=p+side*rng.uniform(.054,.17); mid=p.lerp(q,.55)+Vector((0,0,.03))
     plant.append(tubing('Thin living attached leaf stem',[p,mid,q],.0026,.00115,i+k+j,bark,5))
     trim_leaf(leaves,cells,q,side,(.02,.4,.8),rng,leafmat)
  # Not a park bench beside a lawn: a damaged bench repurposed beside the damaged concrete tree well.
  seat.append(ph_asset('painted_wooden_bench',mild,lambda q:(q.x-1.50+.041*q.z, q.y-.57, q.z-.030)))
  for j in range(4):
   x=-1.96+j*.264
   add(seat,'Rough cut salvaged seat board replacement',(x,-.67,.407),(.258,.148,.038),cleanwood,.008,.081*(j%2))
  add(seat,'Unequal cast backing bracket',(-1.08,-.294,.553),(.035,.069,.479),oxide,.009,-.12)
  add(seat,'Retained broken back rest with plate',(-1.70,-.279,.748),(.765,.084,.094),cleanwood,.021,.033)
  for x in (-1.97,-1.40):seat+=bolts([(x,-.328,.745)],oxide,'Salvaged fasteners for damaged backing',(0,-1,0))
  for x,y,w,l,z in [(-.44,.62,.34,1.03,.2),(.55,.72,1.3,.27,.18),(.99,-.11,.21,.85,.17),(.02,-.23,.77,.20,.11)]:
   add(hard,'Split patch of concrete planter not a closed decorative ring',(x,y,z*.42),(w,l,z),stone,.037,(-.10 if x<0 else .04))
  add(hard,'Sodden eroded soil bed visible through broken planter',(0,.23,.059),(1.46,.93,.118),wet,.061,.038)
 else:
  def f(q):
   x,y,z=q; return (x*.87+.1,y*1.15+.14+.08*math.sin(x*1.12), z*.99+.012)
  plant.append(ph_asset('dead_tree_trunk',db,f,.145))
  for j in range(7):
   t=j/6; a=2.39996*j;p=Vector((-.83+t*.33,.16,.162+.040*math.sin(j)))
   q=p+Vector((.31*math.cos(a),.58*math.sin(a),.10+.24*t))
   v=(p+q)*.5+Vector((0,0,.071))
   plant.append(tubing('Root ball snapped branch with unpainted fibers',[p,p.lerp(v,.51),v,v.lerp(q,.53),q],.052,.009,j+34,db,8))
   for k in range(2):
    qq=q+Vector((.129*math.cos(a+k),.177*math.sin(a+k),.130+.05*k))
    plant.append(tubing('Split snapped dormant dry tip',[v,v.lerp(qq,.6),qq],.020,.005,j+k,db,6))
  # Salvaged bench piled into the collapsed planter; no fake tended lawn.
  for j in range(5):
   x=.17+j*.171;y=-.592+.13*(j%2);z=.093+.074*math.sin(j*.61)
   add(seat,'Recovered heavily cut bench slat among chunks',(x,y,z),(.42,.088,.037),cleanwood,.012,.34+j*.21)
  for x,y in ((.28,-.61),(.99,-.57)):
   add(seat,'Stripped old bench footing',(x,y,.119),(.16,.347,.196),oxide,.021)
  for x,y,z,w,l in [(-1.10,-.24,.194,.51,.28),(-.79,.36,.24,.28,.58),(.41,.49,.167,.71,.18),(1.04,.37,.184,.28,.42)]:
   add(hard,'Battered grounded slabs at collapsed tree well',(x,y,z*.42),(w,l,z),stone,.037,-.066)
  for n in range(15):
   a=2.4*n;r=.60+.057*(n%7);x=-.38+math.cos(a)*r;y=.16+math.sin(a)*r*.59
   p=(x,y,-.008);q=(x+.065*math.cos(a),y+.062*math.sin(a),.054+.023*math.cos(n))
   plant.append(tubing('Sparse fixed creeping ivies alongside deadwood',[Vector(p),.5*(Vector(p)+Vector(q)),Vector(q)],.0045,.0015,n,db,6))
   trim_leaf(leaves,cells,q,(.44*math.cos(a),.79*math.sin(a),.15),(.02,.31,.91),rng,leafmat)
 for o in plant+seat+hard+leaves:clean(o)
 models=[merge_role(plant,'Rooted authored woods and actual donor bark mesh'),merge_role(leaves,'Individual real ivy silhouette crown blades'),merge_role(seat,'Settled salvaged bench remnants'),merge_role(hard,'Original fractured courtyard planter sections')]
 geomqa(models[2],preserve=True);geomqa(models[3])
 tag=('A_recolonized_tree_and_repaired_perch','B_fallen_log_and_collapsed_planter')[ix]
 for o in bpy.context.selected_objects:o.select_set(False)
 for o in models:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(tag+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_up='Z',axis_forward='-Y',path_mode='RELATIVE',bake_anim=False)
 points=[o.matrix_world@q.co for o in models for q in o.data.vertices];bounds=[[round(fn(q[j] for q in points),4) for j in range(3)] for fn in (min,max)]
 inf=dict(tag=tag,triangles=[triangle_count([o]) for o in models],bounds=bounds,leaf_count=len(leaves));records.append(inf);print('PARK47',inf,flush=True)
 dimbox('Preview-only damp courtyard slab',(0,0,-.103),(4000,4000,.2),pbr('Damp host floor','Masonry',0,.41),rad=0)
 view=set_camera(s);s.render.resolution_percentage=76
 if not ix:
  view('preview_A_dead_courtyard_regrowth',(5,-5.7,3.15),(-.26,.26,1.28),48)
  view('preview_A_repaired_bench_and_roots',(-2.75,-2.28,1.36),(-.90,-.15,.40),54)
 else:
  view('preview_B_dead_tree_in_concrete',(3.11,-3.66,2.23),(-.12,.0,.33),50)
  view('preview_B_deadwood_cortex_and_slats',(1.77,-1.62,1.12),(-.21,-.036,.23),58)
 (out/'manifest.json').write_text(json.dumps(records,indent=2))
