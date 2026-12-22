from pathlib import Path
import math,random,json
import bpy,bmesh
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
prior=D.parent/'prop_door_frame_and_broken_door'/'author_door_variants_r5.py'
lib=prior.read_text(encoding='utf-8').split('\nvariants=[',1)[0].replace("out=D/'candidate_r5'","out=D/'stage_r2'").replace(" 'Paint':('mat_peeling_painted_brick','peeling_painted_brick',1.8,.0),\n","")
exec(compile(lib,str(prior),'exec'),globals())
def maps(n):
 m=bpy.data.materials.new('CC0 original crate PBR '+n);m.use_nodes=True
 nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
 for ch,sock in [('albedo','Base Color'),('normal_gl','Normal'),('roughness','Roughness')]:
  p=D/f'crate_{n}_{ch}.png'; side=out/p.name
  if not side.exists():shutil.copyfile(p,side)
  im=bpy.data.images.load(str(side),check_existing=True)
  assert tuple(im.size)==(2048,2048)
  im.colorspace_settings.name='sRGB' if ch=='albedo' else 'Non-Color'
  t=nt.nodes.new('ShaderNodeTexImage');t.image=im
  if ch=='normal_gl':
   f=nt.nodes.new('ShaderNodeNormalMap');f.inputs['Strength'].default_value=.87
   nt.links.new(t.outputs[0],f.inputs['Color']);nt.links.new(f.outputs[0],bs.inputs[sock])
  else:nt.links.new(t.outputs['Color'],bs.inputs[sock])
 return m
def imported(f):
 before=set(bpy.context.scene.objects)
 if f.suffix=='.fbx':bpy.ops.import_scene.fbx(filepath=str(f),use_manual_orientation=False,global_scale=1)
 else:bpy.ops.import_scene.gltf(filepath=str(f))
 return [o for o in bpy.context.scene.objects if o not in before and o.type=='MESH']
def prep(o,m):
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
 bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
 o.data.materials.clear();o.data.materials.append(m)
 return o
def clean(o):
 bm=bmesh.new();bm.from_mesh(o.data)
 bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='FIXED',ngon_method='EAR_CLIP')
 deg=[f for f in bm.faces if f.calc_area()<=1e-12]
 if deg:bmesh.ops.delete(bm,geom=deg,context='FACES_ONLY')
 bm.to_mesh(o.data);bm.free();o.data.update()
def casttree(obs):
 vv=[];ff=[]
 for o in obs:
  n=len(vv);m=o.data
  vv.extend(o.matrix_world@v.co for v in m.vertices)
  ff.extend([tuple(n+i for i in p.vertices) for p in m.polygons])
 return BVHTree.FromPolygons(vv,ff)
def stick(name,a,b,r,mt):
 a,b=Vector(a),Vector(b);return cyl(name,(a+b)*.5,r,(b-a).length,mt,b-a,12,.001)
rec=[]
for k in (0,1):
 random.seed(147+k)
 scene=bpy_init()
 concrete=mat('Wet concrete backdrop','Masonry')
 timber=mat('Rot stained skid and broken edge boards','Wood')
 rust=mat('Oxidized packing joints','Steel')
 stump=mat('Wet blackened forklift tine contact',base=(.066,.060,.041),rough=.94)
 dust=mat('Faded beige painted packing grade',base=(.294,.256,.134),rough=.89)
 moss=mat('Wet moss under skid edge',base=(.089,.110,.051),rough=.92)
 pmesh=prep(imported(D/'donor_pallet.glb')[0],timber)
 paint_uv(pmesh,1.08);pallet=[pmesh]
 # Donor structure is kept. Add split/grain detail at real tine entries and dimensional upper contact points.
 for side in (-1,1):
  foryy=[-.366,.365] if k else [-.369,.367]
  for y in foryy:
   pallet.append(dimbox('Laminated repaired pallet seam block',(side*.549,y,.089),(.083,.132,.105),timber,.009,3))
  for i in range(5):
   y=-.34+i*.168
   for q in (-1,1):
    pallet.append(cyl('Driven rough deck nail',(side*.561,y+q*.022,.179),.0065,.007,rust,(0,0,1),10,.001))
  for j in range(5):
   y=side*random.uniform(.24,.404); x=random.uniform(-.56,-.38) if side<0 else random.uniform(.39,.57)
   if not (k and side<0):continue
   a=(x,y,.169); b=(x+random.uniform(-.049,.032),y+random.uniform(-.044,.032),.176)
   pallet.append(splinter('Short torn plank exposed grain',a,b,random.uniform(.003,.008),timber))
 # Small rough corner patches on the native underside, less than 2 cm.
 for j in range(9):
  x=random.uniform(-.57,.54);y=-.433+random.uniform(-.002,.012)
  pallet.append(dimbox('Water damage bottom contact patch',(x,y,.020+random.uniform(-.012,.017)),
   (random.uniform(.016,.052),.015,random.uniform(.009,.027)),moss if j%3 else stump,.004,2,random.uniform(-.12,.12)))
 body=[]
 lid=[]
 if k==0:
  for n in ('02','01'):
   source=imported(D/f'donor_wooden_crate_{n}.fbx')
   cc=maps(n)
   for o in source:
    o=prep(o,cc); xf=.007 if n=='02' else -.105
    zf=.1848 if n=='02' else .6505
    o.data.transform(Matrix.Translation((xf,.0,zf)))
    if o.name.endswith('_lid'):lid.append(o)
    else:body.append(o)
  # Two physically contacted straps hold the lower box down to the skid.
  for x in (-.323,.334):
   for y in (-.268,.269):
    body.append(dimbox('Flat folded crate tie strap',(x,y,.395),(.031,.016,.386),rust,.003,2))
   lid.append(dimbox('Flat cap packing strap',(x,0,.619),(.031,.501,.011),rust,.004,2))
  for x in (-.489,.494):
   body.append(dimbox('Dull corner protector front',(x,-.267,.253),(.094,.016,.122),rust,.009,3))
 else:
  source=imported(D/'donor_wooden_crate_02.fbx')
  cc=maps('02')
  for o in source:
   o=prep(o,cc)
   if o.name.endswith('_lid'):
    hinge=Vector((0,.230,.395));a=Matrix.Rotation(math.radians(-71),4,'X')
    o.data.transform(Matrix.Translation((-.015,-.039,.177))@Matrix.Translation(hinge)@a@Matrix.Translation(-hinge))
    lid.append(o)
   else:
    o.data.transform(Matrix.Translation((-.015,-.039,.1848)))
    body.append(o)
  for xx in (-.402,.372):
   body.append(dimbox('Repaired hinge backing plate',(xx,.211,.563),(.116,.026,.090),rust,.006,3))
   lid.append(stick('Actual upper lid pin',(xx-.052,.192,.572),(xx+.053,.192,.572),.010,rust))
   lid_transform=Matrix.Translation((-.015,-.039,.177))@Matrix.Translation(Vector((0,.230,.395)))@Matrix.Rotation(math.radians(-71),4,'X')@Matrix.Translation(Vector((0,-.230,-.395)))
   au=lid_transform@Vector((xx+.015,-.058,.407))
   lower=(xx,.184,.515)
   body.append(dimbox('Lower welded lid stay socket',(xx,.195,.515),(.044,.077,.054),rust,.006,3))
   pad=dimbox('Upper plated lid stay fastener',au,(.047,.035,.061),rust,.006,3)
   pad.rotation_euler.x=math.radians(-71)
   lid.append(pad)
   lid.append(stick('Short mechanical open lid brace',lower,au,.0095,rust))
  # Introduce smaller original loose end pieces as evidence of damage, not a pile spread across gameplay.
  t=Vector((.484,-.363,.183))
  for j in range(5):
   base=t+Vector((.016*j,-.007*j,0))
   lid.append(splinter('Grounded torn slat end beside lower closure',base,base+Vector((.054+random.random()*.017,-.018,random.uniform(.02,.041))),.008,timber))
  # Several fractured corners on the retained crate front trim, away from its interior.
  for i in range(6):
   x=.407+i*.019;y=-.291+random.uniform(-.005,.008);z=.232
   body.append(splinter('Short splinter tips against crate end rim',(x,y,z),(x+random.uniform(-.028,.012),y-.009,z+.031),random.uniform(.003,.005),timber))
  panel=dimbox('Scuffed label board remains',(0,-.306,.446),(.104,.014,.041),dust,.003,2,.017)
  body.append(panel)
 pobs=merge_role(pallet,'PALLET_skid_and_repair')
 bobs=merge_role(body,'CRATE_bodies_and_grounded_hardware')
 lobs=merge_role(lid,'LIDS_seated_or_braced_pose')
 obs=pobs+bobs+lobs
 for o in obs:uv_stable(o);clean(o)
 bpy.context.view_layer.update()
 fl=casttree(pobs)
 feet=sum(fl.ray_cast(Vector((x,y,.255)),Vector((0,0,-1)),.30)[0] is not None for x in (-.48,0,.48) for y in (-.30,0,.30))
 assert feet>=6,feet
 pit=None
 if k:
  bt=casttree(bobs+lobs)
  h=bt.ray_cast(Vector((-.107,-.06,1.34)),Vector((0,0,-1)),1.34)[0]
  pit=round(h.z,4) if h else None
  assert pit is not None and .175<pit<.46,('Open crate is not hollow/deep',pit)
 tris=triangle_count(obs);assert 5000<=tris<=30000,tris
 tag=('A_tied_pallet_and_nested_crates','B_broken_skid_open_crate')[k]
 rec.append(dict(variant=tag,triangles=tris,ground_project_z=0.0,extent_m=[[round(f((o.matrix_world@v.co)[j] for o in obs for v in o.data.vertices),4) for j in range(3)] for f in (min,max)],pallet_pads=feet,open_bottom_hit_m=pit))
 print('CRATE_QA',json.dumps(rec[-1]),flush=True)
 bpy.ops.object.select_all(action='DESELECT')
 for o in obs:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(tag+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',use_mesh_modifiers=True,path_mode='RELATIVE',embed_textures=False,bake_anim=False)
 dimbox('Preview wet warehouse floor',(0,.25,-.129),(4.95,4.25,.258),concrete,.013,3)
 dimbox('Preview dark warehouse background',(0,1.22,1.20),(4.5,.25,2.40),concrete,.013,3)
 view=set_camera(scene)
 view('preview_'+('A_lashed' if k==0 else 'B_open')+'.png',(1.65 if k==0 else -1.64,-2.40,1.46),(0,-.04,.402),41)
 if k:view('preview_B_open_detail.png',(.75,-.81,1.44),(.026,-.032,.444),47)
with (out/'manifest.json').open('w',encoding='utf-8') as f:json.dump(rec,f,indent=2)