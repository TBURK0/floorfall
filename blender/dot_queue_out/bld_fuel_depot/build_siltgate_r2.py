import bmesh
import math,random,json,hashlib,shutil
from pathlib import Path
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
out=D/'candidate_r2'
out.mkdir(exist_ok=True)
source=D/'source'
matspec={
 'Concrete':('mat_mossy_concrete_wall','mossy_concrete',3.0,.0),
 'Worn':('mat_painted_metal_panel_worn','worn_painted',1.0,.34),
 'Steel':('mat_corroded_steel_plate','corroded_steel_plate',2.0,.48),
 'Ribbed':('mat_ribbed_precast_cement_cladding','ribbed_precast',3.0,.0),
 'Panel':('mat_futuristic_composite_wall_panels','futuristic_composite',3.0,.20),
 'Metal':('mat_perforated_and_plate_metal_panels','corrugated',3.0,.32),
 'Plaster':('mat_water_stained_plaster','water_stained_plaster',3.0,.0),
 'Road':('mat_wet_cracked_asphalt','wet_cracked_asphalt',3.0,.02)}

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
 b=ob.modifiers.new('Manufacturing radius and age-softened edges','BEVEL');b.width=width;b.segments=1
 b.affect='EDGES'
 return ob
def dimbox(name,center,dim,mt,rad=.006,seg=3,ang=0):
 x,y,z=[d*.5 for d in dim]
 verts=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
 faces=[(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
 ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
 ob.location=center;ob.rotation_euler.z=ang;ob.data.materials.append(mt)
 # Extra UV layout can use local vertices immediately; explicitly rotate/translate if needed.
 paint_uv(ob,1.33)
 if rad:bevel(ob,rad,1)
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
  if abs((b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x))>1e-8:continue
  p,q,r=[me.vertices[me.loops[i].vertex_index].co for i in ls]
  n=(q-p).normalized();m=(q-p).cross(r-p).normalized().cross(n);start=a.copy()
  uv.data[ls[0]].uv=start;uv.data[ls[1]].uv=start+Vector((.0018,0));uv.data[ls[2]].uv=start+Vector((0,.0018))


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
















# Siltgate Fuel Depot, enclosed dead equipment and guarded upper service.
rng=random.Random(6810);s=bpy_init();m={k:mat(k,k) for k in matspec}
for n,k,r in [('Dark',(.031,.042,.034),.72),('Leaf',(.049,.081,.037),.79),('Water',(.032,.049,.036),.24),('Pale',(.67,.61,.36),.44),('WoodFlat',(.16,.143,.099),.88)]:
 m[n]=darkmat('glow_a' if n=='Pale' else n,k,r)
p=m['Pale'].node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color'].default_value=(.90,.81,.47,1);p.inputs['Emission Strength'].default_value=1.82
G={}; R={}; C=[]; L=[]; PP=[]; T=[]
def B(g,n,p,d,k='Concrete',a=0):
 o=dimbox(n,p,d,m[k],.017,ang=a);paint_uv(o,matspec[k][2] if k in matspec else 1.4,(rng.random()*.6,rng.random()*.6));G.setdefault(g,[]).append(o);return o
def H(g,n,a,b,d=.12,k='Steel'):
 o=beam(n,a,b,d,d,m[k],.008);G.setdefault(g,[]).append(o);return o
def F(g,n,a,b,c,d,z,t=.23,k='Concrete'):return B(g,n,((a+b)/2,(c+d)/2,z-t*.5),(b-a,d-c,t),k)
def W(g,n,ax,x,a,b,z,h,k='Concrete',d=.4):
 return B(g,n,((a+b)/2,x,z+h/2) if ax=='X' else (x,(a+b)/2,z+h/2),(b-a,d,h) if ax=='X' else (d,b-a,h),k)
def portal(g,n,ax,pos,a,b,z,h,ports,k='Concrete'):
 q=a
 for nm,l,r,ht in sorted(ports,key=lambda k:k[1]):
  W(g,n,ax,pos,q,l,z,h,k);W(g,'Deep retained folded head',ax,pos,l,r,z+ht,h-ht,'Steel')
  PP.append({'name':nm,'xyz':[(l+r)/2,pos,z] if ax=='X' else [pos,(l+r)/2,z],'width':r-l,'height':ht});q=r
 W(g,n,ax,pos,q,b,z,h,k)
def lamp(i,p):
 x,y,z=p;name=f'Lantern_{i:02d}_Depot'
 B('i_fixture','Bolted practical steel back', (x,y,z+.101),(.49,.23,.16),'Steel')
 B(name,'Pale low output separate editable lens',p,(.37,.114,.060),'Pale')
 L.append({'mesh':name,'xyz':p,'material':'glow_a','rgb_linear':[.90,.81,.47]})
def stairs(x,y,z,name):
 for j in range(22):
  yy=y+(j+.5)*.326;zz=z+(j+1)*3.84/22
  F('i_stairs','Solid worn cast step and rail notch',x-1.30,x+1.30,yy-.164,yy+.164,zz,.179)
  F('i_stairs','Attached angle-steel low threshold nosing',x-1.28,x+1.28,yy-.158,yy-.104,zz+.007,.024,'Steel')
  T.append({'name':name+'_'+str(j),'p':[x,yy,zz]})
 for xx in (x-1.22,x+1.22):
  a=Vector((xx,y,z+.028));b=Vector((xx,y+7.172,z+3.84))
  H('i_stairs','Continuous stair stringer ties to upper deck',a,b,.137)
  H('i_stairs','Rail along only the safe stair edge',a+Vector((0,0,.95)),b+Vector((0,0,.95)),.068)
  for f in (.08,.28,.47,.67,.88,.98):
   q=a.lerp(b,f);H('i_stairs','Stanchion at stringer post',q,q+Vector((0,0,.95)),.052)
def donor(id,g,p,dim):
 old=set(s.objects)
 path=D.parent.parent/'interiors'/'raw'/id/(id+'_1k.gltf')
 assert path.is_file(),path
 bpy.ops.import_scene.gltf(filepath=str(path))
 nn=[o for o in s.objects if o not in old];obs=[o for o in nn if o.type=='MESH'];assert obs,path
 vv=[o.matrix_world@v.co for o in obs for v in o.data.vertices];lo=[min(v[j] for v in vv) for j in range(3)];hi=[max(v[j] for v in vv) for j in range(3)]
 for o in obs:
  transformed(o,lambda v:Vector([p[j]+(v[j]-(hi[j]+lo[j])*.5)*dim[j]/(hi[j]-lo[j]) for j in range(3)]))
  o.data.materials.clear();o.data.materials.append(m['Worn'])
  for f in o.data.polygons:f.material_index=0
  paint_uv(o,1.7)
  t=triangle_count([o])
  if t>13050:mo=o.modifiers.new('Limit static game asset density','DECIMATE');mo.ratio=12300/t
  G.setdefault(g,[]).append(o)
 for o in nn:
  if o not in obs:bpy.data.objects.remove(o,do_unlink=True)



# Siltgate, quarantined old urban fuel yard. All old equipment is inert scenic geometry.
F('s_ground','Wet yard slab and continuous common threshold',-23.7,23.7,-23.7,23.7,0,.30,'Road')
F('i_floor','Machine room poured interior slab',-20.12,4.0,-8.9,15.86,.016,.18)
for x in (-20,4):
 W('s_walls','Wet coarse panel flank','Y',x,-8.95,15.86,0,4.55,'Ribbed',.37)
W('s_walls','Layered back retaining wall','X',15.82,-20,4,0,4.43,'Concrete')
portal('s_walls','Storefront concrete bays with main door','X',-8.9,-20,4,0,4.32,[('Depot_Entry',-11.25,-7.1,2.62)],'Concrete')
portal('i_rooms','Ground meter room short partition','X',7.08,-20,4.0,.016,3.64,[('Meter_Office',-10.36,-7.77,2.38)],'Plaster')
B('i_rooms','Debris-stained meter bench tucked far along wall',(-15.03,13.6,.54),(4.19,.70,1.05),'Panel')
for x in (-16.65,-15.55,-14.47):
 B('i_rooms','Inert steel case on bench or dead meter bank',(x,13.55,1.34),(.78,.43,.63),'Worn')
F('i_upper','Tall maintenance room partial slab, stair point meets front lip',-19.7,-7.2,.26,14.5,3.84,.24)
for y in (1.04,6,12.19):
 B('s_support','Genuine upper mechanical deck load path',(-7.43,y,1.74),(.48,.57,3.45),'Concrete')
for x in (-19.6,-7.29):
 W('s_upperwalls','Patchwork weathered taller control building side','Y',x,.22,14.54,3.84,3.65,'Panel',.38)
W('s_upperwalls','Continuous upper service elevation','X',14.5,-19.67,-7.2,3.84,3.65,'Concrete')
# This frontage is the upstairs stair opening. The lower face is solid below the stair.
portal('s_head','Upper reinforced open stair head','X',.38,-19.67,-7.20,3.84,3.53,[('Stair_Head',-14.37,-10.24,2.44)],'Panel')
portal('i_upperrooms','Small sleeping/control alcove partition','X',8.15,-19.6,-7.35,3.84,3.52,[('Watch_Room',-14.67,-10.54,2.34)],'Plaster')
stairs(-12.22,-6.89,0,'Control_Stairs')
for x,y in [(-17.3,12.87),(-16.6,11.21)]:
 B('i_watch','Low grounded scavenger bunk edge parked against wall',(x,y,4.01),(1.24,.71,.31),'Worn')
 B('i_watch','Folded old material off player path',(x,y,4.19),(1.1,.61,.16),'WoodFlat')
for a,b,h in [(-20.26,-16.85,8.12),(-16.85,-10.94,7.87),(-10.94,-6.98,7.60)]:
 o=B('s_upperroof','Uneven bolted scrap roof wraps watch block',((a+b)/2,7.15,h),(b-a,15.6,.24),'Metal')
 o.rotation_euler.y=.033
 for x in (a+.13,b-.14):
  H('s_upperroof','Deep roof channel close under envelope',(x,-.62,h-.19),(x,14.94,h-.19),.14)
for y0,y1 in [(-8.99,-6.4),(-6.4,-3.9),(-3.9,.22),(.22,4.8),(4.8,8.6),(8.6,12.0),(12.0,16.0)]:
 B('s_lowroof','Retained lower broken utility roof',(0.5,(y0+y1)/2,4.56),(6.95,y1-y0,.25),'Metal')
# Deep dock shade and perpendicular faded wayfinding plate with four original stroke sets.
for x in (-18.28,-14.93,-5.48,2.15):
 B('s_front','Concrete layered pier coalesces base wall',(x,-9.19,2.1),(.50,.85,4.2),'Ribbed')
 H('s_front','Reinforced wall-side shade knee brace',(x,-9.20,3.3),(x,-11.17,4.25),.15)
for i,(a,b) in enumerate([(-20.13,-12.8),(-12.8,-5.2),(-5.2,4.07)]):
 o=B('s_front','Torn corrugated dock shade supported on structural knees',((a+b)/2,-10.16,4.28),(b-a,2.46,.18),'Worn' if i==1 else 'Metal');o.rotation_euler.x=.045
B('s_blade','Faded non-emissive vertical plate with old rivets',(-6.50,-10.30,3.38),(.13,1.60,2.02),'Worn')
H('s_blade','Blade rigid attachment to loaded wall',(-6.5,-8.83,4.11),(-6.5,-11.10,4.11),.13)
for u,v,w in [(-10.83,4.02,0),(-10.69,3.63,1),(-10.8,3.19,0),(-10.76,2.76,1)]:
 H('s_blade','Original stenciled relief, not lit',(-6.573,u,v),(-6.573,u+.64,v-.070),.036,'Plaster')
 H('s_blade','Original stenciled foot',(-6.573,u+.32+w*.12,v+.07),(-6.573,u+.27,v-.26),.037,'Plaster')
# Salvaged large empty storage drums, conceptual art only (no plumbing design).
def tank(g,x,y,z,r,span):
 for yy in (y-span*.30,y+span*.30):
  B(g,'Old concrete ballast block supports empty display tank',(x,yy,.26),(2.45*r,.96,.52),'Ribbed')
  B(g,'Post-failure support wedge against saddle',(x,yy,.73),(1.37*r,.76,.46),'Steel')
 o=cyl('Salvaged large empty vessel', (x,y,z),r,span,m['Worn'],axis=(0,1,0),n=42);G.setdefault(g,[]).append(o)
 for yy in (y-span*.48,y-span*.28,y+span*.26,y+span*.49):
  o=cyl('External corroded ring doubler',(x,yy,z),r+.035,.095,m['Steel'],axis=(0,1,0),n=42);G[g].append(o)
 for sg in (-1,1):
  v=Vector((x,y+sg*span*.495,z))
  for j in range(5):
   q=v+Vector((0,sg*j*.070,0));o=cyl('Radiused scarred vessel end plate',q,r*(1-.032*j*j),.081,m['Worn' if j%2==0 else 'Steel'],axis=(0,1,0),n=36);G[g].append(o)
tank('s_tanks',14.1,7.47,2.14,1.53,12.12)
tank('s_tanks',18.82,7.91,2.66,1.86,13.93)
donor('small_lpg_tank','s_side_vessel',(14.65,-7.34,1.04),(1.0,1.0,2.08))
donor('modular_industrial_pipes_01','i_dead_pipe',(-18.24,13.3,1.07),(2.38,1.0,2.14))
for y in (-2.88,4.8,14.36,19.17):
 B('s_yardsupport','Slab-housed tall broken yard partition leg',(22.71,y,1.84),(.40,.80,3.67),'Ribbed')
for i,a in enumerate([-6.96,-3.40,.40,4.23,8.11,12.23,16.55]):
 h=[1.34,2.40,2.96,3.51,2.85,2.16,2.67][i]
 B('s_yardpanels','Bent old panel segmentation along edge',(22.86,a+1.76,h*.5),(.29,3.51,h),'Metal')
 H('s_yardpanels','Anchored crude angle mend',(22.8,a,h-.2),(22.8,a+2.95,.49),.085)
for j,y in enumerate((1.01,3.92,6.43,9.17,12.25)):
 B('s_barrier','Low scalloped congestion divider no-access tank strip',(9.22,y,.43),(.43,2.63,.86),'Concrete')
 W('s_barrier','Folded protective top cap','Y',9.22,y-1.2,y+1.2,.86,.12,'Steel',.46)
F('s_water','Dark wet runoff catch at equipment side',16.1,20.1,14.4,20.3,.027,.028,'Water')
# Reclaimed sided upper-level sightline breaks near the yard tanks.
for y in (-3.8,3.8,12.7):
 H('s_details','Angular adjacent service link, wrecked high span',(3.99,y,4.34),(9.0,y,3.72),.19)
 H('s_details','Direct bearing in cast boot',(9,y,.34),(9,y,3.72),.21)
 B('s_details','Faded vent housing connects to mortar-free panel',(3.93,y,3.42),(.70,1.8,.87),'Worn')
 for j in range(5):B('s_details','Grille fins with actual thickness',(4.31,y,3.14+j*.136),(.14,1.54,.04),'Steel')
for k,(x,y,z) in enumerate([(-17.2,-11.32,4.25),(-14.0,-11.28,4.29),(-5.93,-11.30,4.24),(2.91,-11.41,4.22),(22.67,9.41,2.94),(22.83,13.76,2.72),(22.81,17.6,2.89),(-19.55,.50,7.3)]):
 prev=(x,y,z)
 for j in range(1,9):
  q=Vector((x+.16*math.sin(j*.87+k),y-.05,z-j*(.17+.032*(k%3))))
  H('s_growth','Climbing roots visible from physical joint',prev,q,.022,'Leaf')
  for side in (-1,1):
   b=q+Vector((.15*side,-.058,-.17));cc=(q+b)*.5
   G.setdefault('s_growth',[]).append(part('Small irregular patch leaf',[q,cc+Vector((0,-.047,.047)),b,cc-Vector((0,-.052,.041))],[(0,1,2),(0,2,3)],m['Leaf'],width=0))
  prev=q
lamp(1,(-8.99,-8.74,2.48))
lamp(2,(-11.08,2.86,3.52))
lamp(3,(-12.50,8.08,6.00))
lamp(4,(5.09,-8.06,3.38))
for x,y,z,h in [(-8.99,-8.74,2.48,2.71),(-11.08,2.86,3.52,3.86),(-12.5,8.08,6,6.29),(5.09,-8.06,3.38,4.40)]:
 H('i_fixture','Vertical housing pull link to structural slab',(x,y,z+.11),(x,y,h),.071)
R={
 'grade_entry': [[-9.12,-20.0,0],[-9.12,-7.8,.016],[-9.12,-5.95,.016]],
 'meter_office': [[-8.90,-7.70,.016],[-8.90,5.83,.016],[-9.05,9.11,.016],[-8.88,12.96,.016]],
 'upper_control': [[-9.12,-7.76,.016],[-12.22,-7.76,.016],[-12.22,-6.89,.016],[-12.22,.28,3.84],[-12.22,6.80,3.84],[-12.25,10.05,3.84],[-12.27,13.37,3.84]],
 'tanks_view': [[-8.00,-20.99,0],[6.55,-19.23,0],[6.55,-12.00,0],[6.55,0.10,0],[6.55,11.48,0],[6.55,17.84,0]]
}
C=[{'name':'watchroom_cache','xyz':[-12.25,12.90,3.84],'clear':[1.12,1.21]},{'name':'meter_room_cache','xyz':[-8.89,12.59,.016],'clear':[1.12,1.1]},{'name':'disconnected_yard_station','xyz':[6.58,16.7,0],'clear':[1.15,1.14]}]

# Reconstruction history: cheap re-roofing stopped at a real failure,
# and the northlight over the original stair remained fully open.
for i in range(8):
 x=-19.15+i*2.76
 for j,(ya,yb) in enumerate([(-8.91,-6.4),(-6.4,-3.78)]):
  if j==1 and i in (3,4,6):continue
  o=B('s_breach_roof','Saved sheet fastened across sheared old front canopy',(x,(ya+yb)/2,4.66+(i%3)*.071),(2.72,yb-ya+.038,.16),'Metal' if (i+j)%4 else 'Worn')
  o.rotation_euler.x=.042 if (i+j)%4 else -.11
 if i in (0,2,5,7):
  H('s_breach_roof','Broken bay channel extends above washed walls',(x,-8.88,4.52),(x,-3.78,4.51),.18)
  B('s_breach_roof','Retained folded lower bearing seam',(x,-8.93,4.43),(.42,.67,.23),'Steel')
for x,y,z in [(-18.80,-4.1,4.07),(-17.51,-3.98,4.22),(-5.2,-3.93,4.36)]:
 v=[(x-1.1,-5.42,4.66),(x+1.1,-5.45,4.68),(x+.68,y,z),(x-.64,y+.31,z-.16)]
 G.setdefault('s_breach_roof',[]).append(part('Buckled loose edge fixed to intact roof sheet',v,[(0,1,2),(0,2,3)],m['Worn'],width=.007))
for k,(y,h) in enumerate([(-6.93,3.33),(-2.26,3.89),(2.55,3.7),(8.1,3.67),(12.7,3.9)]):
 x=-20.29
 B('s_west_plant','Reclaimed context utility cassette wall-mounted to structural line',(x,y,h),(.56,1.85,.79),'Worn')
 H('s_west_plant','Back rail to authentic parapet support',(-20.01,y,h+.19),(-20.57,y,h+.19),.12)
 for j in range(6):B('s_west_plant','Shadow real louver spacing cuts equipment face',(-20.64,y,h-.29+j*.116),(.093,1.60,.043),'Steel')
 H('s_west_plant','Tapered bent cable housing tag',(-20.66,y,h-.4),(-20.66,y+.39,h-1.10),.056,'Worn')
for i in range(11):
 y=-9.16-rng.random()*.9;x=-17.76+rng.random()*3.56;z=.09+rng.random()*.12
 H('s_rubble','Small beam broken from west pier foot, off main approach',(x,y,z),(x+.25+rng.random()*.34,y+.21,z*.54),.11 if i%2 else .17,'Ribbed')

meshes={}
for n,v in G.items():
 gs=[];q=[];t=0
 for o in v:
  count=triangle_count([o])
  if t+count>13600 and q:gs.append(q);q=[];t=0
  q.append(o);t+=count
 if q:gs.append(q)
 for i,z in enumerate(gs):
  o=merge_role(z,n if len(gs)==1 else n+'_'+str(i+1));clean(o);meshes[o.name]=o
tris={n:triangle_count([o]) for n,o in meshes.items()};assert all(0<t<17000 for t in tris.values())
for kind in ('shell','interior'):
 obs=[o for n,o in meshes.items() if (n.startswith('s_'))==(kind=='shell')]
 bpy.ops.object.select_all(action='DESELECT')
 for o in obs:o.select_set(True)
 bpy.context.view_layer.objects.active=obs[0]
 bpy.ops.export_scene.fbx(filepath=str(out/('siltgate_depot_'+kind+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',path_mode='RELATIVE',embed_textures=False,add_leaf_bones=False)
roll=random.Random(68).random();mf={'units':'meters','unit_scale':1,'axis_up':'Z','plot_m':[48,48],'floor_count':2,'basement':{'chance':.20,'seed':68,'roll':roll,'included':roll<.20},'origin':[0,0,0],'triangles_by_object':tris,'doors':PP,'lights':L,'tread_samples':T,'walking_paths':R,'chest_slots':C}
(out/'manifest.json').write_text(json.dumps(mf,indent=2),encoding='utf8')
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=12;s.cycles.use_denoising=True;s.render.resolution_x=1050;s.render.resolution_y=730;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX'
world=bpy.data.worlds.new('Cool smog');s.world=world;world.use_nodes=True;bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.28,.37,.32,1);bg.inputs[1].default_value=.48
def area(n,p,q,e,w,col):
 d=bpy.data.lights.new(n,'AREA');d.energy=e;d.size=w;d.color=col;o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(q)-o.location).to_track_quat('-Z','Y').to_euler()
area('Cool overcast outside high bay',(10,-27,32),(2,-4,4),29200,30,(.86,.96,.90))

for la in L:
 x,y,z=la['xyz'];area('Attached practical local throw',(x,y,z-.075),(x-.15,y+.92,z-2.62),168,.55,(1,.91,.69))
B('review','Outer wet pavement scene only',(0,0,-.275),(160,160,.057),'Road')
cam=bpy.data.cameras.new('Review');co=bpy.data.objects.new('Review',cam);s.collection.objects.link(co);s.camera=co
def view(fn,p,q,l,ortho=0):
 co.location=p;co.rotation_euler=(Vector(q)-co.location).to_track_quat('-Z','Y').to_euler();cam.type='ORTHO' if ortho else 'PERSP'
 if ortho:cam.ortho_scale=ortho
 else:cam.lens=l
 s.render.filepath=str(out/fn);bpy.ops.render.render(write_still=True)
view('preview_01_street_dock_and_watchtower.png',(-30.5,-31.7,2.02),(-5.23,-0.3,3.71),31)
view('preview_02_tank_yard_and_overlook.png',(34.5,-27.6,16.8),(1.0,3.18,3.47),31)
view('preview_03_meter_office.png',(-9.03,9.91,1.65),(-14.87,13.3,.97),23)
view('preview_04_control_stair.png',(-12.25,-7.31,1.68),(-12.23,.75,4.02),22)
view('preview_05_watch_room_and_route.png',(-11.31,9.69,5.51),(-17,12.8,4.27),23)
for n,o in meshes.items():
 if n.startswith(('s_lowroof','s_upperroof','s_breach_roof','s_tanks')):o.hide_render=True
view('preview_06_top_down_routes.png',(0,0,53),(0,0,0),30,47)
print('SILTGATE68',len(tris),sum(tris.values()),max(tris.values()),flush=True)