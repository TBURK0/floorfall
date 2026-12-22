from pathlib import Path
import json,random,math
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
prior=D.parent/'prop_door_frame_and_broken_door'/'author_door_variants_r5.py'
lib=prior.read_text(encoding='utf-8').split('\nvariants=[',1)[0].replace("out=D/'candidate_r5'","out=D/'stage_r4'").replace(" 'Wood':('mat_rotted_wood_planks','rotted_wood_planks',1.5,.0),\n","").replace(" 'Paint':('mat_peeling_painted_brick','peeling_painted_brick',1.8,.0),\n","")
exec(compile(lib,str(prior),'exec'),globals())
def srcmat(n):
 m=bpy.data.materials.new('Original Poly Haven textured rack '+n);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF'); bs.inputs['Metallic'].default_value=.16
 for k,sock in (('albedo','Base Color'),('normal_gl','Normal'),('roughness','Roughness')):
  p=D/f'shelf_{n}_{k}.png';assert p.is_file(),p
  side=out/p.name
  if not side.exists():shutil.copyfile(p,side)
  image=bpy.data.images.load(str(side),check_existing=True)
  assert tuple(image.size)==(2048,2048)
  if k=='albedo':
   import numpy as np
   rgb=np.empty(2048*2048*4,dtype=np.float32);image.pixels.foreach_get(rgb);rgb=rgb.reshape(2048,2048,4)
   raw=rgb[:,:,:3].copy()
   grey=np.sum(raw*np.array([.2126,.7152,.0722],dtype=np.float32),axis=2)
   redmask=np.clip((raw[:,:,0]-raw[:,:,2]-.024)*5.1,0,.91)
   x=np.arange(2048,dtype=np.float32)[None,:]/2048;y=np.arange(2048,dtype=np.float32)[:,None]/2048
   weather=.5+.24*np.sin(x*36.1+y*11.7)*np.cos(y*29.2-x*8.6)+.21*np.sin(x*8.2+y*51.7)
   damp=np.clip(redmask*(.59+weather*.26),0,1)
   aged=(raw*.44+grey[:,:,None]*.18)*np.array([.89,.93,.89],dtype=np.float32)
   rgb[:,:,:3]=np.clip(raw*(1-damp[:,:,None])+aged*damp[:,:,None],0,1)
   rgb=np.ascontiguousarray(rgb).ravel()
   grade=bpy.data.images.new(f'aged_shelf_{n}_albedo',width=2048,height=2048,alpha=False,float_buffer=False)
   grade.colorspace_settings.name='sRGB';grade.pixels.foreach_set(rgb);grade.update()
   grade.filepath_raw=str(out/f'aged_shelf_{n}_albedo.png');grade.file_format='PNG';grade.save()
   image=bpy.data.images.load(grade.filepath_raw,check_existing=False)
  node=m.node_tree.nodes.new('ShaderNodeTexImage');node.image=image
  if k=='normal_gl':
   normal=m.node_tree.nodes.new('ShaderNodeNormalMap');normal.inputs['Strength'].default_value=.79
   m.node_tree.links.new(node.outputs[0],normal.inputs['Color']);m.node_tree.links.new(normal.outputs[0],bs.inputs[sock])
  else:m.node_tree.links.new(node.outputs[0],bs.inputs[sock])
  image.colorspace_settings.name='sRGB' if k=='albedo' else 'Non-Color'
 return m
def rail(name,a,b,r,mt):
 a,b=Vector(a),Vector(b); return cyl(name,(a+b)/2,r,(b-a).length,mt,b-a,12,.002)
def base_levels(ob):
 vs=[ob.matrix_world@v.co for v in ob.data.vertices]
 fs=[tuple(p.vertices) for p in ob.data.polygons]
 tree=BVHTree.FromPolygons(vs,fs)
 hits=[]
 for i in range(26):
  h=tree.ray_cast(Vector((0,0,2.5-i*.095)),Vector((0,0,-1)),2.65)[0]
  if h is not None and h.z>=.045 and not any(abs(h.z-r)<.06 for r in hits):hits.append(h.z)
 assert len(hits)>=4,hits
 return sorted(hits)
def clean(o):
 bm=bmesh.new();bm.from_mesh(o.data)
 bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='FIXED',ngon_method='EAR_CLIP')
 junk=[f for f in bm.faces if f.calc_area()<=1e-12]
 if junk:bmesh.ops.delete(bm,geom=junk,context='FACES_ONLY')
 bm.to_mesh(o.data);bm.free();o.data.update()
rec=[]
for i,n in enumerate(('01','02')):
 random.seed(823+i)
 scene=bpy_init()
 bpy.ops.import_scene.fbx(filepath=str(D/f'source_{n}.fbx'),use_manual_orientation=False,global_scale=1)
 body=next(o for o in scene.objects if o.type=='MESH')
 bpy.ops.object.select_all(action='DESELECT');body.select_set(True);bpy.context.view_layer.objects.active=body
 bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
 body.data.materials.clear();body.data.materials.append(srcmat(n));body.name='BODY_PolyHaven_intact_load_surfaces'
 bpy.context.view_layer.update(); heights=base_levels(body)
 print('SHELF_LEVELS',n,heights,flush=True)
 w=max(v.co.x for v in body.data.vertices)
 xedge=w-.031;yedge=.218
 # A minimal outboard warp below the lowest board and opposite scar against upper outer post. Preserve tile UVs and all shelf planes.
 for v in body.data.vertices:
  q=v.co
  if abs(q.x)<w-.048:continue
  if i and q.z>.12 and abs(q.y)>yedge:
   q.x+=math.copysign(.012,q.x)*math.exp(-((q.z-.9)*5.0)**2)*(1 if q.y<0 else .55)
 body.data.update()
 steel=mat('Oxidized hand-cut reinforcement plate','Steel')
 black=mat('Dark bracket seam residue',base=(.052,.057,.046),rough=.92)
 soil=mat('Deep dust and bonding residue',base=(.094,.079,.050),rough=.93)
 brass=mat('Old dead fastener',base=(.176,.133,.074),rough=.79,metal=.46)
 concrete=mat('Preview floor','Masonry')
 add=[]
 for s in (-1,1):
  for yy in (-yedge,yedge):
   x=s*xedge
   add.append(dimbox('Sheet steel ground contact shoe',(x,yy,.009),(.085,.075,.018),steel,.006,3))
   for zz in (.098,1.913 if i==0 else 1.62):
    add.append(dimbox('Replaced gusset angle at leg',(x,yy,.021+zz),(.061,.086,.112),steel,.006,3))
    for fz in (-.026,.030):
     add.append(cyl('Gusset screw pin',(x,yy+math.copysign(.047,yy),zz+.021+fz),.011,.008,brass,(0,1,0),12,.002))
  for k,z in enumerate(heights):
   if (i+k)%4==3:continue
   xx=s*(w-.052);cy=-.227
   add.append(dimbox('Localized soldered lower ledge flake',(xx,cy,z-.036),(.075,.024,.059),steel,.008,3))
   add.append(cyl('Ledge peened rivet at repair',(xx,cy-.016,z-.028),.009,.006,brass,(0,-1,0),12,.001))
 # Back-of-rack bracing stops at the shelf frame, never encroaches front access.
 y=.23
 a=(-xedge,y,.265); b=(xedge,y,1.88 if i==0 else 1.70)
 add.append(rail('Old bracing tie against uprights',a,b,.012,steel))
 if i==0:
  add.append(rail('Opposite diagonal mechanical bracing tie',(xedge,y,.31),(-xedge,y,1.84),.0105,steel))
 else:
  for k in (0,2):
   z=heights[k]-.028
   add.append(dimbox('Replacement compact drawer front',(0,-.233,z-.055),(w*1.39,.032,.118),steel,.011,4))
   h=z-.055
   add.append(dimbox('Drawer shallow captive steel tray floor',(0,-.015,h-.049),(w*1.40,.403,.025),steel,.004,3))
   add.append(dimbox('Drawer shallow captive rear flange',(0,.173,h), (w*1.40,.024,.10),steel,.004,3))
   for ds in (-1,1):
    add.append(dimbox('Drawer folded flank return',(ds*w*.680,-.017,h),(.024,.400,.101),steel,.006,3))
    add.append(dimbox('Fixed bracket rail attaching tray to rack',(ds*w*.84,-.012,h-.039),(.082,.432,.025),steel,.004,3))
   add.append(dimbox('Recess pull backing',(0,-.253,z-.043),(.161,.016,.043),black,.006,3))
   for s in (-1,1):add.append(dimbox('Mechanical pull stand off',(s*.063,-.272,z-.043),(.019,.045,.015),steel,.004,3))
   add.append(rail('Drawer pull tactile carrier',(-.068,-.291,z-.043),(.068,-.291,z-.043),.009,steel))
 # Keep stained corners close to existing backing rather than fill the compartments.
 for k,z in enumerate(heights[:3]):
  for j in range(5):
   p=(random.choice((-1,1))*w*random.uniform(.59,.88),.154+random.uniform(-.02,.05),z+.001)
   add.append(dimbox('Small embedded paint chip near rear corner',p,(random.uniform(.009,.023),random.uniform(.013,.040),.0026),soil if j%3 else black,.001,2,random.uniform(-.2,.2)))
 acc=merge_role(add,'DETAIL_bolted_structural_repair')
 obs=[body]+acc
 for ob in obs:
  uv_stable(ob);clean(ob)
 bpy.context.view_layer.update()
 t=triangle_count(obs);assert 5000<=t<=30000,t
 name=('A_wide_maintenance_rack','B_narrow_service_shelf')[i]
 bpy.ops.object.select_all(action='DESELECT')
 for o in obs:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',use_mesh_modifiers=True,path_mode='RELATIVE',embed_textures=False,bake_anim=False)
 rec.append(dict(variant=name,triangles=t,bounds_m=surface_stats(obs),measured_shelf_heights_m=heights))
 print('RACK_QA',json.dumps(rec[-1]),flush=True)
 dimbox('Concrete preview floor not rack',(0,0,-.115),(5.02,4.12,.222),concrete,.009,3)
 dimbox('Concrete preview backing not rack',(0,.53,1.35),(4.05,.28,2.7),concrete,.010,3)
 view=set_camera(scene)
 view('preview_'+('A_wide' if i==0 else 'B_narrow')+'.png',(1.72 if i==0 else -1.36,-3.42,1.65),(0,.01,1.07),40)
 if i:view('preview_B_detail.png',(.59,-.98,.82),(.03,-.20,.40),55)
with (out/'manifest.json').open('w',encoding='utf-8') as f:json.dump(rec,f,indent=2)