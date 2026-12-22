import bmesh
import math,random,json,hashlib,shutil
from pathlib import Path
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
out=D/'stage_r2'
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
def geomqa(o):
 bm=bmesh.new();bm.from_mesh(o.data)
 bmesh.ops.triangulate(bm,faces=list(bm.faces))
 bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-8],context='FACES')
 bm.to_mesh(o.data);bm.free();paint_uv(o,1.24);clean(o)
 layer=o.data.uv_layers.active.data
 for f in o.data.polygons:
  i,j,k=f.loop_indices;v=layer[j].uv-layer[i].uv;w=layer[k].uv-layer[i].uv
  if abs(v.x*w.y-v.y*w.x)<1e-9:
   p=layer[i].uv.copy();layer[j].uv=p+Vector((.00014,0));layer[k].uv=p+Vector((0,.00014))
def bolts(pts,mt,name,axis):
 return [cyl(name,pos,.029,.019,mt,axis=axis,n=8,be=.004) for pos in pts]

import numpy as np
for dst,src in (('ivy_albedo','LeafSet029_2K-PNG_Color'),('ivy_normal_gl','LeafSet029_2K-PNG_NormalGL'),('ivy_roughness','LeafSet029_2K-PNG_Roughness'),('ivy_opacity','LeafSet029_2K-PNG_Opacity'),('root_albedo','donor_bark_albedo'),('root_normal_gl','donor_bark_normal_gl'),('root_roughness','donor_bark_roughness')):
 shutil.copyfile(D/(src+'.png'),out/(dst+'.png'))
def age_leaf_tiles():
 target=out/'ivy_albedo.png'
 im=bpy.data.images.load(str(target),check_existing=False)
 arr=np.empty(len(im.pixels),dtype=np.float32);im.pixels.foreach_get(arr)
 p=arr.reshape(-1,4)
 l=p[:,:3]@np.asarray((.239,.685,.076),dtype=np.float32)
 p[:,:3]=(p[:,:3]*.30+l[:,None]*.53)*np.asarray((.88,.91,.76),dtype=np.float32)
 im.pixels.foreach_set(arr);im.filepath_raw=str(target);im.file_format='PNG';im.save();bpy.data.images.remove(im)
age_leaf_tiles()

for k,t in (('Vegetation','ivy'),('Stump','root')):
 matspec[k]=('','',1.0,.0)
 tex[k]={x:out/(t+'_'+x+'.png') for x in ('albedo','normal_gl','roughness')}
def soil_probe_mesh(name,vs,faces,uvs,material):
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],faces);me.update()
 uv=me.uv_layers.new(name='UVMap')
 for poly in me.polygons:
  for li in poly.loop_indices:uv.data[li].uv=uvs[me.loops[li].vertex_index]
  poly.use_smooth=True
 ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);ob.data.materials.append(material)
 return ob
def generate_leaf_cells(mask):
 # Nine source silhouettes. Find a point in each white footprint then shrink to actual alpha.
 h,w=mask.shape;cells=[]
 for row in range(3):
  for col in range(3):
   sx=int(w*col/3);ex=int(w*(col+1)/3);sy=int(h*row/3);ey=int(h*(row+1)/3)
   yy,xx=np.where(mask[sy:ey,sx:ex]>.7)
   x0=sx+int(xx.min());x1=sx+int(xx.max());y0=sy+int(yy.min());y1=sy+int(yy.max())
   cx=x0+.40*(x1-x0);cy=y0+.49*(y1-y0)
   assert mask[int(cy),int(cx)]>.7
   arr=[(cx,cy)]
   for fac in (.53,1.):
    for k in range(26):
     t=k*math.pi*2/26;coord=(cx,cy)
     for r in np.linspace(2,max(x1-x0,y1-y0)*.75,92):
      a=cx+r*math.cos(t);b=cy+r*math.sin(t)
      if not (sx<a<ex-1 and sy<b<ey-1) or mask[int(b),int(a)]<.65: break
      coord=(a,b)
     arr.append((cx+(coord[0]-cx)*fac,cy+(coord[1]-cy)*fac))
   isection=np.where(mask[int(cy),sx:ex]>.69)[0]
   px=sx+int(isection.min())
   cells.append((arr,(x0,x1,y0,y1),(px,cy)))
 return cells
def leaf(oblist,root,heading,side,rng,cells,material):
 index=rng.randrange(len(cells));arr,(x0,x1,y0,y1),(xStart,yStart)=cells[index]
 longitudinal=Vector(heading).normalized()
 lateral=Vector(side)-longitudinal*Vector(side).dot(longitudinal)
 if lateral.length<=.01:lateral=Vector((0,1,0))
 lateral.normalize(); normal=longitudinal.cross(lateral).normalized()
 length=rng.uniform(.075,.153);width=length*rng.uniform(.73,.98);curve=rng.uniform(.09,.27)
 u=[];v=[]
 for x,z in arr:
  i=(x-xStart)/(x1-x0);j=(z-yStart)/(y1-y0)
  p=Vector(root)+longitudinal*i*length+lateral*j*width+normal*(.006+.046*math.sin(i*math.pi)*curve-(j*j)*width*.36)
  v.append(p);u.append((x/2047,z/2047))
 faces=[(0,1+k,1+(k+1)%26) for k in range(26)]
 for k in range(26):
  i=1+k;j=1+(k+1)%26
  faces.extend(((i,i+26,j+26),(i,j+26,j)))
 oblist.append(soil_probe_mesh('Curved cutout ivy blade',v,faces,u,material))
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
def retained_stump(mt):
 bpy.ops.import_scene.fbx(filepath=str(D/'donor_root_stump.fbx'))
 o=next(o for o in bpy.context.scene.objects if o.name.startswith('tree_stump_01') and o.type=='MESH')
 transformed(o,lambda q:(.81*q.x,.67*q.y,.78*q.z+.060))
 o.data.materials.clear();o.data.materials.append(mt)
 mod=o.modifiers.new('Curvature retaining near-view LOD','DECIMATE');mod.ratio=.20
 bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.modifier_apply(modifier=mod.name)
 return o
records=[]
for variant in (0,1):
 s=bpy_init();rng=random.Random(7782+variant)
 ivy=pbr('Photometric ivy leaves with measured surface grain','Vegetation',0,.55)
 stem=pbr('Wet fibrous stems','Stump',0,.28)
 rootmat=pbr('Photometric stump cortex and roots','Stump',0,.56)
 ob=[];leaves=[];anchors=[]
 maskim=bpy.data.images.load(str(out/'ivy_opacity.png'));maskim.colorspace_settings.name='Non-Color'
 data=np.empty(maskim.size[0]*maskim.size[1]*4,dtype=np.float32);maskim.pixels.foreach_get(data)
 cells=generate_leaf_cells(data.reshape(maskim.size[1],maskim.size[0],4)[:,:,0])
 if variant==0:
  for n,(x,ln) in enumerate([(-.96,2.27),(-.73,2.85),(-.57,1.84),(-.31,2.07),(.11,1.46),(.35,2.17),(.56,2.58),(.79,1.88),(.93,1.44)]):
   depth=.021+n*.018;z=3.06-.061*(n%3)
   path=[]
   for j in range(39):
    t=j/38
    path.append(Vector((x+(.09+.015*n)*math.sin(9*t+n)*t+(.21 if n%2 else -.17)*t*t,-depth-(.06+.021*n)*math.sin(2.7*t)**2,z-ln*t)))
   anchors.append(tuple(path[0]))
   ob.append(tubing('Unequal rooted axial curtain stem',path,rng.uniform(.0085,.016),.002,71+n,stem,sides=8))
   for i in [2,3,4,6,8,11,14,17,20,22,26,30,33,36]:
    if rng.random()<.19+i*.004:continue
    p=path[i];q=p+Vector(((-1 if (i+n)%2 else 1)*rng.uniform(.044,.091),-rng.uniform(.009,.073),rng.uniform(-.061,.038)))
    ob.append(tubing('Short continuous petiole',[p,(p+q)*.5,q],.0048,.0023,i+n,stem,sides=5))
    leaf(leaves,q,(q-p).normalized()+Vector((rng.uniform(-.26,.26),-.19,-.38)),(rng.uniform(-.4,.4),.1,1),rng,cells,ivy)
    if rng.random()<.44 and i<31:
     v=q+Vector((-.06 if n%2 else .08,-.055,-.07))
     ob.append(tubing('Perimeter rooted terminal',[p,q,v],.0055,.0019,i+2*n,stem,5));leaf(leaves,v,(v-q).normalized(),(.07,.25,1),rng,cells,ivy)
 else:
  ob.append(retained_stump(rootmat))
  for n,angle in enumerate((-2.92,-2.15,-1.42,-.78,-.24,.55,1.14,1.75,2.46)):
   base=Vector((math.cos(angle)*.12,math.sin(angle)*.13,.18+rng.uniform(0,.065)))
   end=rng.uniform(.72,1.18);path=[]
   for k in range(23):
    t=k/22;theta=angle+.23*t*math.sin(t*7+n)
    x=base.x+t*math.cos(theta)*end;y=base.y+t*math.sin(theta)*end
    z=.011+base.z*(1-t)**3+.085*(.5+.5*math.sin(t*13+n))*(1-t)
    path.append(Vector((x,y,z)))
   ob.append(tubing('Tapered pavement gripping exposed root',path,rng.uniform(.045,.088),.005,35+n,stem))
   for index in (5,9,13,17):
    p=path[index];a=angle+(-.62 if index%2 else .82)
    q=Vector((p.x+.29*math.cos(a),p.y+.32*math.sin(a),.017+rng.uniform(.0,.029)))
    ob.append(tubing('Forked secondary rooting toe',[p,(p+q)*.5+Vector((0,0,.028)),q],.022,.0024,57+index*n,stem,sides=6))
    if index<=13:
     dst=q+Vector((rng.uniform(-.028,.065),rng.uniform(-.06,.059),rng.uniform(.038,.095)))
     ob.append(tubing('Leaf petiole at grounded root',[q,(q+dst)*.5,dst],.005,.0018,19+index*n,stem,sides=5))
     leaf(leaves,dst,(rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(-.12,.64)),(0,1,.35),rng,cells,ivy)
 for o in ob+leaves:clean(o)
 a=merge_role(ob,'Hanging anchored stems' if not variant else 'Stump and ground engaging woody roots')
 b=merge_role(leaves,'Curved opaque silhouettes of ivy leaves')
 models=[a,b];tag=('A_ivy_curtain_for_concrete_ledge','B_root_intrusion_and_ivy_clumps')[variant]
 for o in bpy.context.selected_objects:o.select_set(False)
 for o in models:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(tag+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_up='Z',axis_forward='-Y',path_mode='RELATIVE',bake_anim=False)
 inf=dict(tag=tag,triangles=[triangle_count([o]) for o in models],bounds=surface_stats(models),mount_anchors_m=anchors,leaf_count=len(leaves));records.append(inf);print('VINE42',inf,flush=True)
 stone=pbr('Preview aged historical concrete','Masonry',0,.4)
 dimbox('Preview concrete sidewalk only',(0,0,-.103),(4000,4000,.20),stone,0)
 view=set_camera(s)
 s.render.resolution_percentage=76
 if variant==0:
  dimbox('Preview compatible concrete wall behind leaves',(0,.36,1.49),(3.1,.36,3.0),stone,.026)
  dimbox('Preview supported parapet with anchor shade',(0,.024,3.067),(3.06,.48,.25),stone,.035)
  for o in s.objects:
   if o.type=='LIGHT':o.location.z+=.63
  view('preview_A_hanging_wall',(3.89,-5.5,3.52),(0,0,1.61),52)
  view('preview_A_leaf_surface',(.99,-1.43,2.38),(-.37,-.10,2.07),60)
 else:
  for xy,ang in [((.48,-.43),.38),((-.5,.42),-.47),((.42,.57),-.34)]:
   x,y=xy; dimbox('Preview fractured slab off plant',(x,y,-.050),(.45,.67,.101),stone,.018,ang=ang)
  view('preview_B_rootsprawl',(2.4,-2.86,1.68),(0,0,.18),51)
  view('preview_B_bark_and_petiole',(1.59,-1.57,.80),(.055,-.071,.17),64)
 (out/'manifest.json').write_text(json.dumps(records,indent=2))
