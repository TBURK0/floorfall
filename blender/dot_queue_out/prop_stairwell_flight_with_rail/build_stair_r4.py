from pathlib import Path
import json, math, random
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
prior=D.parent/'prop_door_frame_and_broken_door'/'author_door_variants_r5.py'
lib=prior.read_text(encoding='utf-8').split('\nvariants=[',1)[0].replace("out=D/'candidate_r5'","out=D/'stage_r4'").replace(" 'Wood':('mat_rotted_wood_planks','rotted_wood_planks',1.5,.0),\n","").replace(" 'Paint':('mat_peeling_painted_brick','peeling_painted_brick',1.8,.0),\n","")
exec(compile(lib,str(prior),'exec'),globals())
def tree(objects):
 vs=[];fs=[]
 for o in objects:
  n=len(vs);m=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
  vs.extend(o.matrix_world@v.co for v in m.vertices)
  fs.extend([tuple(n+i for i in f.vertices) for f in m.polygons])
 return BVHTree.FromPolygons(vs,fs)
def beam(name,a,b,r,mt):
 a=Vector(a);b=Vector(b);d=b-a
 return cyl(name,(a+b)/2,r,d.length,mt,d,12,.002)
manifest=[]
for variant in (0,1):
 random.seed(430+variant)
 scene=bpy_init()
 bpy.ops.import_scene.fbx(filepath=str(D/'donor_polyhaven_fireescape.fbx'),use_manual_orientation=False,global_scale=1)
 donor=next(o for o in scene.objects if o.name.endswith('_stairs'))
 raw=[donor.matrix_world@v.co for v in donor.data.vertices]
 faces=[tuple(f.vertices) for f in donor.data.polygons]
 rawtree=BVHTree.FromPolygons(raw,faces)
 levels={}
 for j in range(630):
  x=-1.55+j*.0047
  h=rawtree.ray_cast(Vector((x,-.16,5)),Vector((0,0,-1)),8)[0]
  if h is not None:levels.setdefault(round(h.z,3),[]).append(x)
 levels=[(z,min(xx),max(xx)) for z,xx in sorted(levels.items()) if len(xx)>8 and z>-.8]
 assert 13<=len(levels)<=17,levels
 for o in list(scene.objects):bpy.data.objects.remove(o,do_unlink=True)
 steel=mat('Rusted steel metal','Steel')
 con=mat('Moss and runoff in concrete tread','Masonry')
 black=mat('Old grouted anchor cement',base=(.074,.074,.051),rough=.88)
 cream=mat('Quiet yellow safety nosing remnants',base=(.22,.191,.097),rough=.83)
 moss=mat('Recessed dark cool moss',base=(.073,.091,.047),rough=.96)
 first=levels[0][1]; last=levels[-1][2]
 run=1.24 if variant==0 else 1.31; rise=.68 if variant==0 else .65
 sign=1 if variant==0 else -1
 zbase=levels[0][0]-.158/rise
 vv=[Vector((sign*(v.y+.16),(v.x-first)*run,(v.z-zbase)*rise)) for v in raw]
 # Recompute face orientation after axis swap. Opposite-handed variant naturally cancels it.
 faces=[f for f in faces if all(-.58<raw[i].y<.30 for i in f)]
 if sign==1:faces=[tuple(reversed(f)) for f in faces]
 used=sorted(set(i for f in faces for i in f));remap={n:i for i,n in enumerate(used)};vv=[vv[i] for i in used];faces=[tuple(remap[i] for i in f) for f in faces]
 carcass=part('Poly Haven original graded stair and its rail steelwork',vv,faces,steel,width=0)
 support=[]
 treads=[]
 ystart=0; rend=(last-first)*run; zlast=(levels[-1][0]-zbase)*rise
 for k,(z,lo,hi) in enumerate(levels):
  here=0 if k==0 else ((lo-first)*run)
  end=((levels[k+1][1]-first)*run) if k+1<len(levels) else rend
  top=(z-zbase)*rise+.025
  mid=(here+end)*.5; depth=end-here
  slab=dimbox('Connected concrete insert tread '+str(k),(0,mid,top-.048),(.756,depth+.009,.094),con,.007,2)
  support.append(slab); treads.append((here,end,top))
  for side in (-1,1):
   tip=side*(.356 if (k+variant)%3 else .33)
   above=top-.012
   rune=cream if k in (0,len(levels)-2) and side==sign else steel
   support.append(dimbox('Dulled nosing corner thread',(tip,here+.026,above),(.047,.042,.023),rune,.0051,2))
   nn=1 if (k+side+variant)%2==0 else 0
   for n in range(nn):
    x=side*random.uniform(.315,.364); y=here+random.uniform(.038,max(.042,depth*.67))
    o=dimbox('Shallow edge spall in captive grout',(x,y,top-.012),(random.uniform(.012,.030),random.uniform(.027,.044),.017),moss if (n+k)%4==0 else black,.004,1,random.uniform(-.35,.35))
    support.append(o)
 landing_len=1.17 if variant==0 else 1.33
 top=treads[-1][2]
 support.append(dimbox('Tied solid upper slab landing',(0,rend+landing_len/2,top-.117),(.94,landing_len+.012,.225),con,.011,4))
 support.append(dimbox('Grounded lower cast starter',(0,-.325,-.085),(.95,.65,.17),con,.009,3))
 for k in (1,4,8,11,14):
  if k>=len(treads):continue
  st,en,h=treads[k];y=(st+en)/2
  for side in (-1,1):
   x=side*.353
   support.append(dimbox('Latch-on stringer fishplate',(x,y,h-.12),(.048,.145,.165),steel,.009,3))
   for q in (-1,1):
    support.append(cyl('Recessed rail bracket hardware',(x+side*.027,y+q*.047,h-.11),.015,.017,steel,(side,0,0),12,.002))
 guard=[]
 for s in (-1,1):
  x=s*.353
  for k in (0,3,6,9,12,14):
   st,en,h=treads[k];y=(st+en)/2
   guard.append(dimbox('Embedded sloped rail shoe',(x,y,h+.008),(.075,.105,.038),steel,.007,3))
   guard.append(beam('Service stair post anchored over steel stringer',(x,y,h+.012),(x,y,h+.86),.022,steel))
  st,en,h=treads[0]; a=(x,(st+en)/2,h+.86)
  st,en,h=treads[-1]; b=(x,(st+en)/2,h+.86)
  guard.append(beam('Service stair continuous sloped handrail',a,b,.023,steel))
  guard.append(beam('Supported midrail',(a[0],a[1],a[2]-.43),(b[0],b[1],b[2]-.43),.012,steel))
  guard.append(beam('Rail short link into landing',b,(s*.44,rend+.075,top+.89),.022,steel))
  guard.append(beam('Chord ties lower stair to extended foot', (s*.353,.10,.095),(s*.353,-.22,.024),.031,steel))
  guard.append(beam('Landing service column',(s*.427,rend+.91*landing_len,.02),(s*.427,rend+.91*landing_len,top-.12),.043,steel))
  guard.append(dimbox('Landing column bolted pad',(s*.427,rend+.91*landing_len,.015),(.142,.152,.03),steel,.008,3))
 for s in (-1,1):
  x=s*.441
  for y in (rend+.053,rend+.51*landing_len,rend+landing_len-.07):
   guard.append(dimbox('Embedded rail cap plate',(x,y,top+.008),(.064,.074,.016),steel,.004,2))
   guard.append(beam('Landing guard upright',(x,y,top),(x,y,top+.93),.020,steel))
  for height in (.43,.89):
   guard.append(beam('Landing guard returns',(x,rend+.021,top+height),(x,rend+landing_len-.067,top+height),.019,steel))
  for y in (rend+.24,rend+.43,rend+.65,rend+.87):
   guard.append(beam('Landing guard infill',(x,y,top+.42),(x,y,top+.88),.010,steel))
 # Well-supported top return and starter; no preview wall exported.
 for s in (-1,1):
  for y in (rend+.46*landing_len,rend+.70*landing_len):
   guard.append(beam('Diagonal landing iron support',(s*.44,y,top-.19),(s*.427,rend+.91*landing_len,top-.65),.028,steel))
 steelwork=merge_role([carcass]+guard,'STEEL_frame_and_guard')
 shells=merge_role(support,'CONCRETE_treads_and_landings')
 obs=steelwork+shells
 floorTree=tree(shells)
 tested=0
 for j in range(125):
  y=-.57+(rend+landing_len+.53)*j/124
  for x in (-.29,-.145,0,.145,.29):
   h=floorTree.ray_cast(Vector((x,y,top+2)),Vector((0,0,-1)),top+3)[0]
   assert h is not None,('route support',variant,y,x)
   tested+=1
 route=[]
 full=tree(obs)
 for st,en,high in treads:
  v=[]
  for x in (-.25,0,.25):
   y=(st+en)*.5
   h=full.ray_cast(Vector((x,y,high+2)),Vector((0,0,-1)),2.08)[0]
   assert h is not None and abs(h.z-high)<.035,(x,y,high,h)
   v.append(round(h.z,4))
  route.append(v)
 tris=triangle_count(obs)
 assert 5000<=tris<=30000,tris
 file=['A_oxide_service_stair','B_damp_maintenance_stair'][variant]
 bpy.ops.object.select_all(action='DESELECT')
 for o in obs:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(file+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',use_mesh_modifiers=True,path_mode='RELATIVE',embed_textures=False,bake_anim=False)
 receipt=dict(variant=file,triangles=tris,donor='modular_fire_escape_stairs',extents_m=surface_stats(obs),clear_sample_width_m=.58,support_grid_count=tested,head_samples=len(treads)*3,land_m=landing_len,tread_series_m=route)
 manifest.append(receipt); print('STAIR_QA',json.dumps(receipt),flush=True)
 dimbox('Stage concrete floor, preview only',(0,1.4,-.146),(6.3,8.6,.29),con,.016,3)
 v=set_camera(scene)
 v('preview_'+('A_entry' if variant==0 else 'B_landing')+'.png',(2.95 if variant==0 else -2.65,-2.54 if variant==0 else 6.65,2.05 if variant==0 else 3.91),(0,1.71 if variant==0 else 2.88,1.18 if variant==0 else 1.45),32)
 if variant==0:
  v('preview_A_close_rail.png',(.93,.46,1.43),(0,1.06,.72),50)
with (out/'manifest.json').open('w',encoding='utf-8') as f:json.dump(manifest,f,indent=2)