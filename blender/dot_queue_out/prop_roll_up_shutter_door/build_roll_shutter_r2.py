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
 return [obj]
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

import bmesh
matspec['Shutter']=('','',1,.60);tex['Shutter']={}
for ch in ('albedo','normal_gl','roughness'):
 name='shutter_'+ch+'.png';q=out/name;shutil.copyfile(D/name,q);tex['Shutter'][ch]=q
import numpy as np
def grade(src,dst,tint,bolted=False):
 im=bpy.data.images.load(str(src),check_existing=False);w,h=im.size
 v=np.empty(w*h*4,dtype=np.float32);im.pixels.foreach_get(v);rgba=v.reshape(h,w,4);rgb=rgba[:,:,:3]
 l=rgb.mean(axis=2); g=np.asarray(tint,dtype=np.float32)
 x=np.arange(w,dtype=np.float32)[None,:]/w;z=np.arange(h,dtype=np.float32)[:,None]/h
 runoff=np.clip((.52-z)*.41+.10*np.sin(x*76+z*.38)*np.sin(x*59),0,.34)
 rgb[:]=(l[:,:,None]*.78+rgb*.22)*g[None,None,:]*(1-runoff[:,:,None])
 im.pixels.foreach_set(v);im.filepath_raw=str(dst);im.file_format='PNG';im.save();bpy.data.images.remove(im)
p=out/'original_shutter_faded_albedo.png';grade(D/'shutter_albedo.png',p,[.55,.49,.367]);tex['Shutter']['albedo']=p
p=out/'formed_sheet_albedo.png';grade(tex['Steel']['albedo'],p,[.77,.73,.58]);matspec['Sheet']=('','',1,.42);tex['Sheet']=dict(tex['Steel']);tex['Sheet']['albedo']=p
def b(n,p,d,m,e=.008,s=2):return dimbox(n,p,d,m,e,1 if e<.004 else s)
def cyc(n,p,r,h,m,axis=(0,0,1),N=17):
 o=cyl(n,p,r,h,m,axis=axis,n=N,be=.001);paint_uv(o,.56);return o
def get_core(k,mt):
 old=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=str(D/'donor_rollershutter.fbx'),use_anim=False)
 oo=[o for o in set(bpy.data.objects)-old if o.type=='MESH']
 o=next(x for x in oo if x.name=='rollershutter_door')
 for x in oo:
  if x!=o:bpy.data.objects.remove(x,do_unlink=True)
 w=o.matrix_world.copy();o.parent=None;o.data.transform(w);o.matrix_world=Matrix.Identity(4)
 if k:
  m=bmesh.new();m.from_mesh(o.data);remove=[x for x in m.faces if all(abs(v.co.x)<.506 and v.co.z<2.102 for v in x.verts)]
  bmesh.ops.delete(m,geom=remove,context='FACES')
  m.to_mesh(o.data);m.free()
 o.data.transform(Matrix.Diagonal((1.92,1.19,1.18,1)))
 o.data.materials.clear();o.data.materials.append(mt)
 o.name='Unbranded donor roll up channel and casing'
 return o
def curved_slat(n,xl,xr,y,z,w,h,m,k,roll=.0):
 # Shallow corrugated pressure-rolled metal profile with true lamination thickness.
 pyz=[(-.012,-.48),(-.021,-.33),(-.023,-.13),(-.019,.05),(-.013,.31),(-.012,.48),(.004,.48),(.008,.34),(.009,-.35),(.003,-.49)]
 vv=[];fs=[]
 for dx in (xl,(xl+xr)*.5,xr):
  dent=(.009*k*math.exp(-((dx-.20)/.63)**2))
  for u,wz in pyz:vv.append((dx,y+u+dent,z+h*wz+roll*dx))
 for i in range(2):
  j=i*len(pyz)
  for l in range(len(pyz)):
   f=(l+1)%len(pyz);fs.append((j+l,j+f,j+len(pyz)+f,j+len(pyz)+l))
 fs.append(tuple(range(len(pyz)-1,-1,-1)));fs.append(tuple(2*len(pyz)+l for l in range(len(pyz))))
 o=part(n,vv,fs,m,width=.0012)
 paint_uv(o,2.64,(.468,0))
 return o
def sensor(o):
 m=o.data;m.calc_loop_triangles()
 return BVHTree.FromPolygons([o.matrix_world@p.co for p in m.vertices],[tuple(p.vertices) for p in m.loop_triangles],all_triangles=True)
def count(obs):
 for o in obs:o.data.calc_loop_triangles()
 return sum(len(o.data.loop_triangles) for o in obs)
rec=[]
for k in (0,1):
 s=bpy_init();random.seed(908+k)
 original=mat('Muted original industrial shutter channel source','Shutter')
 sheet=mat('Coherent mild gallery moisture streak / no repeated atlas','Sheet')
 steel=mat('Dulled oxidized bead sheet metal','Steel')
 seal=mat('Rolled assembly old backing channel',base=(.068,.059,.046),rough=.84)
 warm=mat('Dark scuffed touch handles and plate',base=(.147,.117,.071),rough=.88,metal=.22)
 concrete=mat('Preview concrete silhouette reference','Masonry')
 plate=mat('Polymer old hatched dry gasket',base=(.039,.049,.045),rough=.94)
 base=get_core(k,original)
 tracks=[base];curtain=[]
 for side in (-1,1):
  x=side*.990
  tracks.append(b('Physically enclosed deep roll wicket jamb',(x,.019,1.248),(.082,.173,2.495),original,.010,3))
  tracks.append(b('Riveted access darker track runner',(x-side*.022,-.073,1.249),(.032,.033,2.492),steel,.007,3))
  tracks.append(b('Side track visibly seated rear retaining lip',(x+side*.035,.089,1.249),(.034,.029,2.492),steel,.009,3))
  for q in range(13):
   z=.108+.190*q
   tracks.append(cyc('Riveted mount head embedded into runner',(x+side*.008,-.093,z),.008,.005,steel,(0,-1,0),N=9))
  for z in (.927,1.57):
   tracks.append(b('Local narrow repair bracket into original lintel track',(x+side*.038,-.049,z),(.067,.061,.143),steel,.008,2))
 tracks.append(b('Backed transom above the rolled cavity and continuous edge housing',(0,-.018,2.784),(2.124,.290,.138),original,.016,4))
 tracks.append(b('Upper cover folded real outer shell belly',(0,-.154,2.673),(2.094,.175,.244),original,.015,4))
 for side in (-1,1):
  x=.990*side
  tracks.append(cyc('Actual end drum bearing cover under header',(x,-.093,2.614),.110,.044,steel,(1,0,0),N=27))
 tracks.append(b('Faint relief back enamel where hanger plates mate',(0,.136,2.639),(2.101,.049,.308),seal,.010,3))
 low=(.030 if not k else 2.14)
 span=2.508-low;n=(40 if not k else 6);h=span/n
 for j in range(n):
  z=low+h*(j+.5)
  curtain.append(curved_slat('Interlocking formed lipped horizontal sheet slat',-.953,.953,-.021,z,1.906,h,steel if j in (2,20,32) else sheet,k,.004 if k else .011*math.exp(-((z-.38)/.54)**2)))
 # Bottom strike bar engages inside both guides; the A closed variant has a positive ground overlap.
 curtain.append(b('Actual retained lower kick rail and stopping bar',(0,-.029,low), (1.904,.072,.059),steel,.011,3))
 for xx in (-.635,.633):
  curtain.append(b('Low shutter pull backing anchor plate',(xx,-.074,low+.098),(.144,.030,.084),warm,.009,3))
  curtain.append(b('Raised stationary shutter pull handle',(xx,-.092,low+.100),(.097,.032,.036),steel,.012,3))
  for r in (-.053,.052):
   curtain.append(cyc('Screws mount pull plate to actual slat',(xx+r,-.095,low+.101),.006,.005,steel,(0,-1,0),N=8))
 if not k:
  curtain.append(b('Grounded lower weather strip actual physical stop',(0,-.020,.012),(1.891,.084,.026),plate,.003,2))
  for x in (-.74,-.479,.592,.746):
   curtain.append(b('Scuff zone lips across old forklift height',(x,-.048,.293+.012*random.random()),(.121,.012,.040),warm,.003,2))
 else:
  for zz in (2.605,2.663):
   curtain.append(cyc('Visibly coiled metal around axle inside end housing',(0,-.032,zz),.087,1.834,steel,(1,0,0),N=44))
  for x in (-.846,.829):curtain.append(cyc('Fixed captured lower safety stop',(x,-.069,low+.007),.027,.044,steel,(0,1,0),N=13))
 fixed=merge_role(tracks,'SHUTTER_guides_rollers_and_header')
 movable=merge_role(curtain,'SHUTTER_curtain_raised_static' if k else 'SHUTTER_curtain_closed_static')
 obs=fixed+movable
 for o in obs:uv_stable(o);clean(o)
 n0=count(obs);nroles=[count([o]) for o in obs]
 assert 5000<=n0<=30000,nroles
 route=[]
 mesh=obs[0];buf=[];ff=[]
 for o in obs:
  m=o.data;m.calc_loop_triangles()
  t0=len(buf);buf+= [o.matrix_world@v.co for v in m.vertices]
  ff+=[tuple(t0+j for j in t.vertices) for t in m.loop_triangles]
 tt=BVHTree.FromPolygons(buf,ff,all_triangles=True)
 for x in (-.76,-.51,-.25,0,.25,.51,.76):
  for z in (.055,.315,.612,.911,1.25,1.561,1.91,2.055):
   hit=tt.ray_cast(Vector((x,-.6,z)),Vector((0,1,0)),1.1)[0]
   if k:assert hit is None,(k,x,z,hit)
   else:assert hit is not None,(k,x,z)
   route.append([x,z,None if hit is None else round(hit.y,6)])
 for ss in (-1,1):
  for z in (.397,1.115,1.842):
   h0=tt.ray_cast(Vector((.994*ss,-.6,z)),Vector((0,1,0)),1.1)[0]
   assert h0 is not None
 name='B_roll_shutter_raised' if k else 'A_roll_shutter_closed'
 rec.append(dict(id=name,triangles=nroles,opening_rays=route));print('SHUTTER',name,nroles,'actual opening rays',len(route),flush=True)
 bpy.ops.object.select_all(action='DESELECT')
 for o in obs:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',use_mesh_modifiers=True,path_mode='RELATIVE',embed_textures=False,bake_anim=False)
 # Clearance/preview staging is real but never exported. The floor stays flush with grade.
 for side in (-1,1):b('Tactile backdrop wall jamb only',(side*2.087,.180,2.09),(2.100,.484,4.18),concrete,.012,3)
 b('Review lintel only',(0,.178,3.555),(2.125,.487,1.44),concrete,.013,3)
 b('Review approach ground only',(0,0,-.118),(5.8,6.9,.235),concrete,.008,3)
 b('Review deeper wall only',(0,1.931,1.573),(5,.267,3.146),concrete,.009,3)
 v=set_camera(s)
 v('preview_'+('B_raised_clear_frame' if k else 'A_closed_ribbed_frame')+'.png',(2.05 if k else -1.96,-4.30,1.66),(0,0,1.40),37)
 if k:v('preview_B_real_header_track_detail.png',(.93,-1.68,1.85),(.557,-.021,2.47),48)
(out/'manifest.json').write_text(json.dumps(rec,indent=2))