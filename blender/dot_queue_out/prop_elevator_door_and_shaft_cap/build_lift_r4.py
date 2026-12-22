from pathlib import Path
import json,math,random
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
prior=D.parent/'prop_door_frame_and_broken_door'/'author_door_variants_r5.py'
lib=prior.read_text(encoding='utf-8').split('\nvariants=[',1)[0].replace("out=D/'candidate_r5'","out=D/'stage_r4'").replace(" 'Wood':('mat_rotted_wood_planks','rotted_wood_planks',1.5,.0),\n","").replace(" 'Paint':('mat_peeling_painted_brick','peeling_painted_brick',1.8,.0),\n","")
exec(compile(lib,str(prior),'exec'),globals())
def root_positions(o,xyz):
 bpy.context.scene.cursor.location=xyz
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
 bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
def treated(name,source,matl,sx,dy,dx,variant,leaf=0):
 n,base,faces,pivot=source
 ps=[]
 for v in base:
  shift=0
  if variant and leaf:
   u=1-min(1,abs(v.x)*2.4)
   if leaf>0:shift=.010*u*math.exp(-((v.z-1.24)*6.9)**2)
  ps.append(Vector((v.x*sx+dx,v.y+dy+shift,v.z)))
 o=part(name,ps,faces,matl,offset=(.31 if leaf>0 else .12,.22),width=0)
 return o
def ray_tree(obs):
 vs=[];fs=[]
 for o in obs:
  n=len(vs);me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
  vs.extend(o.matrix_world@v.co for v in me.vertices)
  fs.extend([tuple(n+i for i in p.vertices) for p in me.polygons])
 return BVHTree.FromPolygons(vs,fs)
def stroke(name,a,b,r,mt):
 a,b=Vector(a),Vector(b);return cyl(name,(a+b)/2,r,(b-a).length,mt,b-a,12,.0012)
def digit(x,z,y,n,mt):
 segments=[((-.023,.048),(.023,.048)),((.023,.048),(.023,0)),((.023,0),(.023,-.048)),((.023,-.048),(-.023,-.048)),((-.023,-.048),(-.023,0)),((-.023,0),(-.023,.048)),((-.023,0),(.023,0))]
 subset=[0,1,2,3,4,5] if n==0 else [0,1,2,3,6]
 return [stroke('Dull indicator segment',(x+segments[i][0][0],y,z+segments[i][0][1]),(x+segments[i][1][0],y,z+segments[i][1][1]),.0038,mt) for i in subset]
def clean_export_triangles(o):
 import bmesh
 bm=bmesh.new();bm.from_mesh(o.data)
 bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='FIXED',ngon_method='EAR_CLIP')
 junk=[f for f in bm.faces if f.calc_area()<=1e-11]
 if junk:bmesh.ops.delete(bm,geom=junk,context='FACES_ONLY')
 bm.to_mesh(o.data);bm.free();o.data.update()
 print('DEGENERATES_REMOVED',o.name,len(junk),flush=True)
rec=[]
for k in range(2):
 random.seed(2010+k)
 scene=bpy_init()
 bpy.ops.import_scene.gltf(filepath=str(D/'donor_lift.glb'))
 src={}
 for o in scene.objects:
  if o.type=='MESH':
   samples=[o.matrix_world@v.co for v in o.data.vertices]
   src[o.name]=(o.name,samples,[tuple(p.vertices) for p in o.data.polygons],o.matrix_world.translation.copy())
 for o in list(scene.objects):bpy.data.objects.remove(o,do_unlink=True)
 sx=1.08+(.12*k); clear=.98*sx
 steel=mat('Worn brushed steel and iron oxide','Steel')
 con=mat('Locker jamb damp concrete','Masonry')
 seal=mat('Shadowed isolation gasket',base=(.025,.032,.025),rough=.89)
 black=mat('Dead graphite instrument glass',base=(.026,.029,.022),rough=.44,metal=.14)
 amber=mat('Pale yellow dust-covered display trace',base=(.41,.34,.17),rough=.68)
 brass=mat('Old dark anti seize hardware',base=(.155,.109,.063),rough=.74,metal=.29)
 wall=[treated('Original lift architrave',src['lift-door-module_1'],steel,sx,0,0,k),treated('Original concrete jamb',src['lift-door-module_0'],con,sx,.040,0,k),treated('Original dark tracks',src['lift-door-module_2'],seal,sx,0,0,k)]
 for side in (-1,1):
  sideX=side*(clear/2+.037)
  wall+= [dimbox('Deep structural jamb return',(sideX,.135,1.116),(.057,.285,2.19),steel,.009,3),
   dimbox('Isolation strip at plaster return',(sideX+side*.035,-.068,1.155),(.017,.016,2.22),seal,.003,2)]
  if k:
   wall.append(dimbox('Offset repaired pilaster',(side*(.735 if side>0 else .678),.101,1.21),(.22 if side>0 else .12,.277,2.42),con,.019,4))
  for z in (.23,.46,1.76,2.09):
   wall.append(cyl('Countersunk jamb retaining rivet',(sideX,-.087,z),.0095,.007,brass,(0,-1,0),14,.0015))
 wall.append(dimbox('Grounded sill carrier',(0,.016,-.022),(clear+.154,.262,.045),steel,.006,3))
 for q in range(3):
  wall.append(dimbox('Sill milled guide insert',(0,-.066+q*.043,.002),(clear-.019,.012,.011),seal,.002,2))
 # Uneven, physically connected steel cap behind the moving leaf plane.
 cap=[dimbox('Solid shaft cap blockout never an open shaft',(0,.302,1.08),(clear+.154,.18,2.16),steel,.020,4)]
 cap.append(dimbox('Frame-backed support rail',(0,.216,.13),(clear+.09,.054,.095),steel,.009,3))
 cap.append(dimbox('Shaft cap top stay',(0,.204,1.98),(clear+.10,.045,.10),steel,.006,3))
 for side in (-1,1):
  xx=side*(clear/2-.060)
  cap.append(dimbox('Cap load-spreading bolt rail',(xx,.189,1.064),(.084,.13,1.92),steel,.010,3))
  for z in (.25,.59,1.11,1.55,1.96):
   cap.append(cyl('Cap anchor head',(xx,.114,z),.021,.018,brass,(0,-1,0),10,.002))
 if k:
  cap+= [dimbox('Dark gasket below pressed replacement transverse bars',(0,.185,1.24),(clear+.09,.025,.36),seal,.007,3)]
  for zz in (.83,1.065,1.32,1.56):
   cap.append(dimbox('Offset cap reinforcing rib',(0,.145,zz),(clear+.07,.053,.059),steel,.008,3))
 px=.79 if k==0 else .94
 wall.append(dimbox('Connected cast calling station pilaster',(px-.045,.113,1.30),(.33,.269,2.60),con,.013,3))
 wall.append(dimbox('Seated header smoke return',(0,.05,2.204),(clear+.021,.189,.074),steel,.006,3))
 panel=[dimbox('Recessed call station mount flange',(px,-.016,1.26),(.183,.063,.337),con,.016,4),
  dimbox('Call plate brushed rolled front',(px,-.059,1.26),(.148,.029,.29),steel,.019,4),
  dimbox('Shaded operating inset',(px,-.078,1.293),(.105,.014,.185),black,.011,3)]
 for hh in (-.044,.044):
  panel.append(cyl('Push button steel collar',(px,-.094,1.27+hh),.029,.018,steel,(0,-1,0),20,.003))
  panel.append(cyl('Nonblinking dead push button',(px,-.107,1.271+hh),.021,.013,amber if k==0 and hh>0 else black,(0,-1,0),20,.003))
  zz=1.271+hh
  panel.append(stroke('Raised button arrow half',(px-.011,-.116,zz),(px,-.116,zz+(.009 if hh>0 else -.009)),.0019,seal))
  panel.append(stroke('Raised button arrow return',(px,-.116,zz+(.009 if hh>0 else -.009)),(px+.011,-.116,zz),.0019,seal))
 for u in (-1,1):
  for z in (1.139,1.390):
   panel.append(cyl('Call panel black countersunk screw',(px+u*.053,-.079,z),.0066,.008,brass,(0,-1,0),10,.001))
 wall.extend(panel)
 wall.extend([dimbox('Floor indicator rusty perimeter',(0,-.080,2.405),(.297,.050,.139),steel,.015,4),dimbox('Dark floor indicator insert',(0,-.108,2.405),(.24,.011,.098),black,.009,3)])
 wall.extend(digit(0,2.405,-.115,0 if k==0 else 3,amber if k==0 else seal))
 if k:
  wall.append(dimbox('Dedicated closed pocket shell wraps parked leaf',(-clear/2-.17,-.011,1.16),(.307,.175,2.32),con,.012,3))
  for q in range(9):
   loc=1.55+q*.052
   wall.append(dimbox('Crumbly shaft perimeter aggregate',(-.653+random.uniform(-.045,.035),-.067,loc),(random.uniform(.014,.038),.015,.039),seal if q%2 else con,.003,2,random.uniform(-.39,.39)))
 leaves=[]
 for side,sn in ((-1,'left'),(1,'right')):
  orig=src['lift-door-'+sn+'.001']
  dx=(-.249 if side<0 else .081) if k else 0
  o=treated('Original separate '+sn+' sliding leaf',orig,steel,sx,0,dx,k,side)
  parts=[o]
  mid=side*.258*sx+dx
  parts.append(dimbox('Low pitted leaf kick defense',(mid,-.050,.215),(.461*sx,.025,.21),steel,.009,3))
  for i in range(5):
   xx=mid+(-.154+i*.077)*sx
   parts.append(cyl('Flush kickplate stud',(xx,-.066,.138),.006,.005,brass,(0,-1,0),10,.001))
  if k and side>0:
   parts.append(dimbox('Scarred local plate under gouge',(mid+.025,-.066,1.02),(.183,.014,.158),black,.007,3))
   for z in (.951,1.087):
    parts.append(cyl('Local plate raised plug',(mid+.085,-.077,z),.009,.009,steel,(0,-1,0),10,.001))
  leaves+=merge_role(parts,'SLIDE_'+sn.upper()+'_separate_pose')
  root_positions(leaves[-1],(mid,-.015,0))
 wrappers=merge_role(wall,'FIXED_architrave_tracks_call_station')
 caps=merge_role(cap,'CAP_full_depth_blocker')
 obs=wrappers+caps+leaves
 for o in obs:clean_export_triangles(o)
 bpy.context.view_layer.update()
 bv=ray_tree(caps);rays=0
 for ix in range(-5,6):
  for j in range(1,12):
   hit=bv.ray_cast(Vector((ix*clear/12,-.04,j*.179)),Vector((0,1,0)),.60)[0]
   assert hit is not None,(ix,j,k)
   rays+=1
 tris=triangle_count(obs);assert 5000<=tris<=30000,tris
 tag=['A_sealed_service_lift','B_capped_jammed_lift'][k]
 print('LIFT_QA',tag,tris,rays,surface_stats(obs),flush=True)
 bpy.ops.object.select_all(action='DESELECT')
 for o in obs:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(tag+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',use_mesh_modifiers=True,path_mode='RELATIVE',embed_textures=False,bake_anim=False)
 rec.append(dict(variant=tag,triangles=tris,extents_m=surface_stats(obs),cap_blocker_rays=rays,opening_plane_width_m=round(clear,3),undelivered=['animation','ship collision','host wall']))
 for s in (-1,1):
  dimbox('Recessed preview-only adjacent corridor',((1.42 if s>0 else -1.14),.35,1.30),(1.06,.56,2.60),con,.008,3)
 dimbox('Preview-only corridor grade',(0,0,-.12),(5.50,5.65,.22),con,.011,3)
 v=set_camera(scene)
 v('preview_'+('A_landing' if k==0 else 'B_jammed_reveal')+'.png',(1.82 if k==0 else -1.62,-3.22,1.58),(.04,.03,1.27),38)
 if k==1:v('preview_B_cap_detail.png',(.43,-1.52,1.24),(-.07,.14,1.17),52)
with (out/'manifest.json').open('w',encoding='utf-8') as f:json.dump(rec,f,indent=2)