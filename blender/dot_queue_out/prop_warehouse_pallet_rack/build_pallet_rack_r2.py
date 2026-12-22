from pathlib import Path
import json,math,random
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
prior=D.parent/'prop_door_frame_and_broken_door'/'author_door_variants_r5.py'
lib=prior.read_text(encoding='utf-8').split('\nvariants=[',1)[0].replace("out=D/'candidate_r5'","out=D/'stage_r2'").replace(" 'Paint':('mat_peeling_painted_brick','peeling_painted_brick',1.8,.0),\n","")
exec(compile(lib,str(prior),'exec'),globals())
def from_provider(what):
 bpy.ops.import_scene.gltf(filepath=str(D/f'donor_{what}.glb'))
 rec=[]
 for o in list(bpy.context.selected_objects):
  if o.type!='MESH':continue
  rec.append((o.name,[o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],o.data.materials[0].name))
 for o in list(bpy.context.selected_objects):bpy.data.objects.remove(o,do_unlink=True)
 assert rec
 return rec
def clone(out,src,xx,yy,zz,mt,scx=1.0,scz=1.0):
 for name,v,faces,key in src:
  ps=[Vector((x.x*scx+xx,x.y+yy,x.z*scz+zz)) for x in v]
  out.append(part(what_name(name),ps,faces,mt.get(key,mt['metal']),width=0))
def what_name(src):
 return 'Retuned original module '+src
def clean(o):
 bm=bmesh.new();bm.from_mesh(o.data)
 bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='FIXED',ngon_method='EAR_CLIP')
 junk=[f for f in bm.faces if f.calc_area()<=1e-12]
 if junk:bmesh.ops.delete(bm,geom=junk,context='FACES_ONLY')
 bm.to_mesh(o.data);bm.free();o.data.update()
def verify_floor(o,ys):
 v=[o.matrix_world@q.co for q in o.data.vertices]
 return BVHTree.FromPolygons(v,[tuple(p.vertices) for p in o.data.polygons])
records=[]
for k in range(2):
 random.seed(313+k)
 scene=bpy_init()
 comp={s:from_provider(s) for s in ('upright','wire','deck')}
 oxide=mat('Rust spreading along welded beam underside','Steel')
 wood=mat('Water stained pallet deck and planks','Wood')
 dead=mat('Dark old epoxy at hooks',base=(.077,.086,.067),rough=.79,metal=.28)
 yellow=mat('Faded matte ochre safety',base=(.191,.159,.069),rough=.86,metal=.14)
 amber=mat('Dull yellow inscribed face residue',base=(.360,.325,.171),rough=.84)
 moss=mat('Crevice moss in grounded anchor wells',base=(.086,.108,.049),rough=.94)
 con=mat('Backdrop concrete','Masonry')
 mt={'metal':oxide,'accent':yellow,'dark':dead,'surface':wood}
 u=[];b=[];orn=[]
 span=1.35
 bays=1+k
 columns=[(-bays*.5+i)*span for i in range(bays+1)]
 levels=(.61,1.68,2.81) if k==0 else (.52,1.69,2.84)
 for idx,x in enumerate(columns):
  clone(u,comp['upright'],x,0,0,{'metal':dead,'accent':yellow,'dark':oxide},1,1 if k==0 else .94)
  for side in (-1,1):
   yy=side*.477
   u.append(dimbox('Welded wider load pad under upright foot',(x,yy,.010),(.17,.171,.020),oxide,.006,2))
   for off in (-.048,.048) if k==0 else (.051,):
    u.append(cyl('Concrete anchor hex bolt and sleeve',(x+off,yy+.032,.026),.017,.032,oxide,(0,0,1),8,.001))
   if side<0:
    u.append(dimbox('Fork strike guard base',(x,yy-.063,.035),(.164,.16,.063),oxide,.010,3))
    u.append(dimbox('Fork strike guard rounded front',(x+.008*(k>0),yy-.091,.20),(.104,.061,.37),yellow,.011,2))
    for zz in (.09,.26) if k==0 else (.26,):
     u.append(cyl('Replaceable guard bolt',(x,yy-.125,zz),.012,.012,oxide,(0,-1,0),12,.001))
    u.append(dimbox('Pressed repair guard seam',(x-.031,yy-.125,.185),(.011,.015,.23),dead,.002,2,.034))
    # Highly localized weld pitting against the feet, away from picker lanes.
    for j in range(2 if k==0 else 1):
     orn.append(dimbox('Concentrated moss at guard bolt pocket',(x+random.uniform(-.066,.066),yy+random.uniform(-.080,.055),.016),
       (random.uniform(.019,.042),random.uniform(.020,.043),.020),moss,.004,1,random.uniform(-2,2)))
  for side in (-1,1):
   if side>0:continue
   px=x+side*.036
   for j,z in enumerate(levels):
    for yy in (-.466,):
     # Socket plates hug the measured beam endpoint and upright on the existing rack grid.
     orn.append(dimbox('Locking plate wraps true beam connector',(px,yy,z+.056),(.074,.033,.156),oxide,.006,1))
     for zz in (.119,):
      orn.append(cyl('Peened beam locking pin',(px,yy-.018,z+zz),.009,.007,dead,(0,-1,0),8,.001))
 for bay in range(bays):
  center=(columns[bay]+columns[bay+1])*.5
  for j,z in enumerate(levels):
   made='wire' if (j+bay+k)%3==1 else 'deck'
   clone(b,comp[made],center,0,z,mt)
   if made=='deck':
    for xx in (-.39,):
     orn.append(dimbox('Front ledge grafted restraint tab',(center+xx,-.494,z+.099),(.099,.056,.029),oxide,.005,2))
   elif j==1:
    # Keep the original open grid. The bend and clip live outside the deck surface.
    orn.append(dimbox('Wire cradle retainer at repaired front edge',(center+.23,-.501,z+.085),(.185,.046,.043),dead,.008,3))
  orn.append(dimbox('Battered small stock ownership plate near right end',(center+.43,-.505,levels[0]+.043),(.127,.023,.057),dead,.006,3))
  for xx in (0,.018,.037):
   orn.append(dimbox('Ghosts of faded printed marks',(center+.407+xx,-.517,levels[0]+.043),(.009,.003,.017),amber,.001,2))
 groupU=merge_role(u,'UPRIGHT_braced_columns_and_foot_anchors')
 groupB=merge_role(b,'BEAM_and_decks_original_grid')
 groupO=merge_role(orn,'DETAIL_welds_guards_and_hooks')
 obs=groupU+groupB+groupO
 for ob in obs:clean(ob)
 bpy.context.view_layer.update()
 # Anchored foot contact ray at each centerline and each ground pad.
 tt=verify_floor(groupU[0],levels)
 grounded=sum(tt.ray_cast(Vector((x,yy,.078)),Vector((0,0,-1)),.12)[0] is not None for x in columns for yy in (-.477,.477))
 assert grounded==2*len(columns),(grounded,columns)
 # Every front and rear shelf beam’s outboard contact is actually in its upright envelope.
 connections=[]; tBeam=verify_floor(groupB[0],levels)
 for bay in range(bays):
  for z in levels:
   for x in (columns[bay]+.021,columns[bay+1]-.021):
    for y in (-.469,.469):
     ray=tBeam.ray_cast(Vector((x,y,z+.144)),Vector((0,0,-1)),.14)[0]
     connections.append(ray is not None)
 assert all(connections),(connections,levels)
 tris=triangle_count(obs); assert 5000<=tris<=30000,tris
 tag=('A_anchor_bay_wire_and_wood','B_interlocked_double_bay')[k]
 rec=dict(variant=tag,triangles=tris,bays=bays,deck_offsets_m=levels,column_grid_m=columns,ground_contacts=grounded,beam_end_samples=len(connections),extents_m=[[round(f((o.matrix_world@v.co)[i] for o in obs for v in o.data.vertices),5) for i in range(3)] for f in (min,max)])
 records.append(rec);print('PALLET_QA',json.dumps(rec),flush=True)
 bpy.ops.object.select_all(action='DESELECT')
 for o in obs:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(tag+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',use_mesh_modifiers=True,path_mode='RELATIVE',embed_textures=False,bake_anim=False)
 dimbox('Preview warehouse wall',(0,1.08,2.495),(8.8,.25,4.99),con,.02,3)
 dimbox('Preview-only concrete floor',(0,0,-.133),(9,6,.266),con,.022,3)
 view=set_camera(scene)
 for ob in scene.objects:
  if ob.type=='LIGHT':ob.location.z+=.74
 view('preview_'+('A_standalone' if k==0 else 'B_double')+'.png',(2.77 if k==0 else -3.39,-6.15,2.36),(0,0,1.88),35)
 if k:view('preview_B_joint.png',(-.71,-1.60,1.04),(-1.12,-.393,.52),41)
with (out/'manifest.json').open('w',encoding='utf-8') as f:json.dump(records,f,indent=2)