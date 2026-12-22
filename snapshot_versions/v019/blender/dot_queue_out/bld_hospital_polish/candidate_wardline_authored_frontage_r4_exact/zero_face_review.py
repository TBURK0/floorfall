import bpy,math,json,hashlib,sys,shutil,numpy as np,bmesh
from pathlib import Path
from functools import lru_cache
from mathutils import Vector
from mathutils.bvhtree import BVHTree
assert '--zero-face-review' in sys.argv
P=Path(__file__).resolve().parent;SRC=P.parent/'candidate_wardline_authored_frontage_r4';root=P.parents[2]
assert not (P/'wardline_polish_shell.fbx').exists() and shutil.disk_usage(P).free>8*2**30
source_pins=json.loads((SRC/'SOURCE_PINS.json').read_bytes());assert all(hashlib.sha256((root/r['path']).read_bytes()).hexdigest()==r['sha256'] for r in source_pins)
a=SRC/'build_wardline_polish.py';g={'__file__':str(a)};exec(compile(a.read_text(encoding='utf8'),str(a),'exec'),g)
s=g['s'];roles=g['roles'];M=g['M'];prod=[(r,o) for r,oo in roles.items() for o in oo if o.type=='MESH'];assert len(prod)>100
# Reduce only repeated donor groups; retain architectural meshes exactly.
old=json.loads((P/'PREFLIGHT.json').read_text())
for r,o in prod:
 if '_eq' not in r or 'wheelchair_01' in o.name:continue
 n=old['counts'][o.name];orig=len(o.data.polygons);o.data.calc_loop_triangles();orig=max(1,len(o.data.loop_triangles))
 # Keep hero pump compressor, generator, and visible covered car more generously.
 f=.58 if any(q in r for q in ('eq172','eq173','eq008')) else .25
 target=max(32,int(n*f))
 if n<=50:continue
 mo=next((m for m in o.modifiers if m.type=='DECIMATE'),None)
 if mo is None:mo=o.modifiers.new('Repeated donor bounded physical LOD','DECIMATE')
 mo.ratio=min(1,max(.002,target/orig))
bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
def coords(o):
 m=o.evaluated_get(deps).data;m.calc_loop_triangles();return [o.matrix_world@v.co for v in m.vertices],[tuple(t.vertices) for t in m.loop_triangles]
geo={o:coords(o) for r,o in prod};bb={o:([min(v[i] for v in vv) for i in range(3)],[max(v[i] for v in vv) for i in range(3)]) for o,(vv,ff) in geo.items()}
def tree(obs):
 v=[];f=[]
 for o in obs:
  vv,ff=geo[o];k=len(v);v.extend(vv);f.extend(tuple(k+i for i in t) for t in ff)
 return BVHTree.FromPolygons(v,f,all_triangles=True) if f else None
settle=[];defects=[]
for rec in g['equipment']:
 oo=roles[rec['group']];v=[v for o in oo for v in geo[o][0]];lo=[min(a[i] for a in v) for i in range(3)];hi=[max(a[i] for a in v) for i in range(3)];z=lo[2]
 near=[o for r,o in prod if o not in oo and not ('water' in r.lower() or 'water' in o.name.lower() or 'growth' in r.lower()) and bb[o][1][0]>=lo[0]-.025 and bb[o][0][0]<=hi[0]+.025 and bb[o][1][1]>=lo[1]-.025 and bb[o][0][1]<=hi[1]+.025 and bb[o][1][2]>=z-.20 and bb[o][0][2]<=z+.10]
 T=tree(near);gaps=[]
 if T:
  vv=[a for a in v if a.z<=z+.045]
  for a in vv[::max(1,len(vv)//180)]:
   q,n,i,d=T.ray_cast(Vector((a.x,a.y,a.z+.065)),Vector((0,0,-1)),.265)
   if q is not None and n.z>.15 and abs(q.z-z)<.17:gaps.append(q.z-a.z)
 delta=min(gaps,key=abs) if gaps else None
 if delta is not None and .008<abs(delta)<=.12:
  for o in oo:
   o.location.z+=delta;geo[o]=([a+Vector((0,0,delta)) for a in geo[o][0]],geo[o][1]);bb[o][0][2]+=delta;bb[o][1][2]+=delta
  rec['center'][2]+=delta;rec['base_z']+=delta
 if delta is None or abs(delta)>.12:defects.append([rec['id'],rec['group'],delta,lo,hi])
 settle.append({'group':rec['group'],'measured_low_vertices':len(gaps),'measured_delta':delta,'neighbor_count':len(near)})
bpy.context.view_layer.update()
(P/'ZERO_FACE_SEATING_PREFLIGHT.json').write_text(json.dumps({'settle':settle,'unsupported':defects},indent=2),encoding='utf8')
print('MEASURED_SUPPORT_DEFECTS',len(defects),defects,flush=True)


# Repair only measured source-degenerate faces and UV triangle areas in the reduced donor geometry.
prior=json.loads((P/'LOD_PREFLIGHT.json').read_text());badnames={r[0] for k in ('geo','uvbad') for r in prior[k]}
repaired=[]
for r,o in prod:
 if o.name not in badnames:continue
 deps=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(deps);me=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=deps)
 for mo in list(o.modifiers):o.modifiers.remove(mo)
 o.data=me;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.triangulate(bm,faces=list(bm.faces))
 def world_cross(f):
  a,b,c=[o.matrix_world@v.co for v in f.verts]
  return (b-a).cross(c-a).length
 bad=[f for f in bm.faces if f.calc_area()<5e-11]
 if o.name=='s_r4_growth_eq116_nettle_plant.002':
  # Match demonstrated world-coordinate check precisely, only one actual degenerate.
  bad=[f for f in bm.faces if world_cross(f)<1e-10]
  assert len(bad)==1,(o.name,'exact single measured world-degenerate face required',len(bad))
  assert all(world_cross(f)<1e-10 for f in bad)
  print('EXACT_DEGENERATE_WORLD_CROSS',world_cross(bad[0]),[list(o.matrix_world@v.co) for v in bad[0].verts],flush=True)
 if bad:bmesh.ops.delete(bm,geom=bad,context='FACES')
 count=len(bad);bm.to_mesh(me);bm.free();me.update();me.calc_loop_triangles()
 uv=me.uv_layers.active;assert uv is not None;fix=0
 for t in me.loop_triangles:
  a,b,c=[uv.data[i].uv for i in t.loops]
  if abs((b-a).cross(c-a))>=1e-12 and all(math.isfinite(x) for v in (a,b,c) for x in v):continue
  v0,v1,v2=[me.vertices[i].co for i in t.vertices];u=(v1-v0).normalized();n=(v1-v0).cross(v2-v0).normalized();v=n.cross(u)
  for i,w in zip(t.loops,(v0,v1,v2)):uv.data[i].uv=((w-v0).dot(u)/2,(w-v0).dot(v)/2)
  fix+=1
 repaired.append([o.name,count,fix])
bpy.context.view_layer.update()
(P/'ZERO_FACE_REPAIR_RECEIPT.json').write_text(json.dumps(repaired,indent=2),encoding='utf8')
assert not defects,('measured supports',defects)

p=P
roles=g['roles'];m=g['old_manifest'];deps=bpy.context.evaluated_depsgraph_get();bpy.context.view_layer.update()
V=[];F=[];owner=[];groups={};geo=[];uvbad=[];counts={};bounds={};nodes={}
for role,obs in roles.items():
 for o in obs:
  me=o.evaluated_get(deps).data;me.calc_loop_triangles();u=me.uv_layers.active;v=[o.matrix_world@vv.co for vv in me.vertices]
  bounds[o.name]=[[min(w[i] for w in v) for i in range(3)],[max(w[i] for w in v) for i in range(3)]];counts[o.name]=len(me.loop_triangles)
  groups[o.name]=role;badg=badu=0
  for t in me.loop_triangles:
   q=[v[i] for i in t.vertices]
   if (q[1]-q[0]).cross(q[2]-q[0]).length<1e-10:badg+=1
   if u:
    q=[u.data[i].uv for i in t.loops]
    if abs((q[1]-q[0]).cross(q[2]-q[0]))<1e-12:badu+=1
   else:badu+=1
  if badg:geo.append([o.name,role,badg])
  if badu:uvbad.append([o.name,role,badu])
  if o.get('noncollision_visual') or 'water' in role.lower() or 'water' in o.name.lower():continue
  i=len(V);V.extend(v);F.extend(tuple(i+j for j in t.vertices) for t in me.loop_triangles);owner.extend([o.name]*len(me.loop_triangles))
T=BVHTree.FromPolygons(V,F,all_triangles=True)
def ray(p,d,l):
 q,n,i,t=T.ray_cast(Vector(p),Vector(d),l)
 return q,owner[i] if i is not None else None
fails=[];metrics={}
for name,pts0 in m['walking_paths'].items():
 for direction,pts in (('out',pts0),('back',pts0[::-1])):
  key=name+'_'+direction;low=99;num=0
  for a,b in zip(pts,pts[1:]):
   a=Vector(a);b=Vector(b);f=b-a;H=math.hypot(f.x,f.y);t=Vector((-f.y/H,f.x/H,0));J=math.ceil(H/.13);prior={}
   for j in range(J+1):
    c=a.lerp(b,j/J)
    for off in (-.39,-.195,0,.195,.39):
     x,y,z=c+t*off;ft,fo=ray((x,y,z+.30),(0,0,-1),.61)
     if ft is None or abs(ft.z-z)>=.265:fails.append([key,'floor',[x,y,z],fo]);continue
     h,ho=ray((x,y,ft.z+.034),(0,0,1),4.1);clear=h.z-ft.z if h else 10;low=min(low,clear);num+=1
     if clear<2.1:fails.append([key,'head',[x,y,z],ho,clear])
     for hh in (.43,1.02,1.71):
      pt=Vector((x,y,ft.z+hh));kk=(off,hh)
      if kk in prior:
       dv=pt-prior[kk]
       if dv.length>.003:
        q,o=ray(prior[kk],dv.normalized(),dv.length-.002)
        if q is not None:fails.append([key,'sweep',list(pt),o])
      prior[kk]=pt
  metrics[key]=[num,low]
for t in m['tread_samples']:
 x,y,z=t['p'];ft,o=ray((x,y,z+.192),(0,0,-1),.265)
 if ft is None or abs(ft.z-z)>=.018:fails.append(['tread',t,o,list(ft) if ft else None])
for d in m['doors']:
 x,y,z=d['xyz'];ft,o=ray((x,y,z+.41),(0,0,-1),.75);hit,ho=ray((x,y,z+.08),(0,0,1),4.)
 if not ft or abs(ft.z-z)>=.05 or not hit or hit.z-ft.z<2.1:fails.append(['door',d,o,ho])
out={'routes':metrics,'failures':fails,'geo':geo,'uvbad':uvbad,'counts':counts,'groups':groups,'bounds':bounds}
(P/'ZERO_FACE_LOD_PREFLIGHT.json').write_text(json.dumps(out,indent=2),encoding='utf8');print('LOD_MEASURED',len(fails),len(geo),len(uvbad),sum(counts.values()),max(counts.values()),flush=True)
assert not fails and not geo and not uvbad and sum(counts.values())<=500000,('LOD route or degenerate gate',len(fails),len(geo),len(uvbad),sum(counts.values()))

o=P/'zero_face_eevee';assert not o.exists();o.mkdir();B=g['B'];rod=g['rod'];floor=g['floor'];cable=g['cable'];M=g['M'];s=g['s']
# Physically confined city context outside exact original plot. Adjacent varied masses make a near eye-level canyon.
for a,b,c,d in ((-45,45,-39,-23.78),(-46,-35.6,-23.78,22),(34.9,48,-23.78,22),(-45,48,17.8,36)):
 floor('review','Connecting genuine dark road context',a,b,c,d,0,.24,'WetAsphalt')
for i,(x,w,h,y,dep) in enumerate(((-34,13,23,-32.2,7),(-20,13.8,30,-33.0,8.6),(-4.2,17,19,-34.0,8.2),(13.8,17,28,-33.8,8.6),(30.9,15.5,35,-33.0,8.5),(-25,16,34,26.8,10),(-7.5,16,26,28.0,12),(11.6,18.4,37,27.0,11),(32,16,29,27.5,10))):
 B('review','Layered adjacent cement highrise parcel',(x,y,h*.5),(w,dep,h),'Cement005' if i%3 else 'SootCement');B('review','Context physically stepped roof shoulder',(x+.30,y+.42,h+1.6),(w*.74,dep*.70,3.2),'FadedOlivePanel');yy=y+(dep*.5 if y<0 else -dep*.5);sg=1 if y<0 else -1
 for j in range(int(h/3.84)):
  z=2.15+j*3.84
  if j%2==0:
   B('review','Context layered metal projecting balcony slab',(x,yy+sg*.42,z-1.03),(w*.83,.84,.20),'Steel')
   for xx in (x-w*.35,x+w*.35):rod('review','Actual adjacent projecting balcony knee',(xx,yy,z-1.72),(xx,yy+sg*.75,z-1.08),.057,'Steel')
  for k in range(max(2,int(w/3.0))):
   xx=x-w*.46+(k+.5)*w*.92/max(2,int(w/3.0));ww=1.25+.28*((i+j+k)%3);B('review','Neighbor actual dark inset glazing',(xx,yy+sg*.07,z),(ww,.16,1.48),'DeadHospitalGlass');B('review','Neighbor deep precast window sill',(xx,yy+sg*.19,z-.83),(ww+.18,.38,.13),'Cement007')
   if (i+j+k)%4==0:B('review','Neighbor ward-like service compressor',(xx+.29,yy+sg*.30,z-.40),(.53,.60,.43),'Panel')
# Layered actual right terminal closes R3 blank sightline. Outside exact plot x>=36.2.
for x,y,w,d,h in ((41.7,-10.8,10.8,16.3,28.2),(40.7,7.2,9.0,15.0,35.4),(45.9,-23.1,17.2,7.2,16.8)):
 B('review','Actual right terminal stepped concrete shoulder',(x,y,h*.5),(w,d,h),'SootCement' if h>30 else 'Cement005');B('review','Terminal deep offset upper mechanical shoulder',(x+1.15,y+.55,h+1.85),(w*.76,d*.79,3.7),'FadedOlivePanel');fx=x-w*.5
 for j in range(int(h/3.84)):
  z=2.12+j*3.84
  for k in range(max(2,int(d/3))):
   yy=y-d*.46+(k+.5)*d*.92/max(2,int(d/3));B('review','Terminal recessed dark bay',(fx-.055,yy,z),(.15,1.62,1.46),'DeadHospitalGlass');B('review','Terminal dark projected sill',(fx-.18,yy,z-.86),(.37,1.83,.17),'Steel')
  if j%2==0:B('review','Terminal physically braced service balcony',(fx-.28,y,z-1.11),(.62,d*.77,.18),'FadedOlivePanel')
B('review','Terminal dead healthcare navigation placard',(36.08,-10.1,7.15),(.19,3.3,1.6),'FadedRedBrown')
for j in range(3):rod('review','Terminal worn glyph mark',(35.98,-11.3,7.61-.42*j),(35.98,-8.9,7.42-.42*j),.045,'MedicalMark')
# Distant actual supported service flyover context only, not part of standalone model.
for x in (-42,-22,22,42):B('review','Actual high route over crossing column',(x,21.55,6.0),(1.54,1.55,12.0),'Cement007')
floor('review','City service flyover behind site outside actual export',-47,47,20.2,22.9,12.7,.46,'Ribbed')
for y in (20.45,22.68):rod('review','Anchored context flyover rail',(-46.7,y,13.74),(46.7,y,13.74),.068,'Steel')
for x in range(-45,46,5):
 for y in (20.45,22.68):rod('review','Actual flyover post on deck',(x,y,12.70),(x,y,13.74),.056,'Steel')
fog=bpy.data.materials.new('Far cool green gray smog');fog.use_nodes=True;t=fog.node_tree;t.nodes.clear();u=t.nodes.new('ShaderNodeOutputMaterial');v=t.nodes.new('ShaderNodeVolumePrincipled');v.inputs['Density'].default_value=.006;v.inputs['Color'].default_value=(.38,.44,.39,1);t.links.new(v.outputs['Volume'],u.inputs['Volume']);ob=B('review','Distant bounded air perspective',(0,35,16),(95,22,34),'Dark');ob.data.materials.clear();ob.data.materials.append(fog)
s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=32;s.render.threads_mode='FIXED';s.render.threads=2
if hasattr(s.eevee,'use_raytracing'):s.eevee.use_raytracing=True
s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX'
s.world=bpy.data.worlds.new('Muted cool overcast smog sky');s.world.use_nodes=True;b=s.world.node_tree.nodes.get('Background');b.inputs[0].default_value=(.28,.35,.35,1);b.inputs[1].default_value=.48
def area(n,pos,t,power,size,clr,rect=False):
 d=bpy.data.lights.new(n,'AREA');d.energy=power;d.color=clr;d.shape='RECTANGLE' if rect else 'DISK';d.size=size
 if rect:d.size_y=.18
 ob=bpy.data.objects.new(n,d);s.collection.objects.link(ob);ob.location=pos;ob.rotation_euler=(Vector(t)-ob.location).to_track_quat('-Z','Y').to_euler()
area('Cool natural daylight through exterior sky slot',(-3,-23.5,29),(0,-8,2),28000,23,(.83,.92,.94));area('Actual daylight through retained upper ward oculus',(-20.0,.70,11.42),(-21,2.1,8.3),380,1.65,(.83,.94,.89))
for l in g['old_manifest']['lights']+g['lights']:
 x,y,z=l['xyz'];n=l['mesh'];t=(x,y,z-1.5);pow=165 if 'Canopy' in n else 220
 if 'Triage' in n:t=(x+.35,y+1.3,z-1.5);pow=285
 if 'Isolation' in n or 'WardSupport' in n:t=(x+.2,y-.8,z-1.5);pow=225
 if 'ApronRain' in n:t=(3.8,-22.9,-.06);pow=135
 if 'PumpServiceNew' in n:t=(15.25,11.5,-2.9);pow=190
 area(n+'_matching_visible_source',(x,y,z-.045),t,pow,.43,(1,.88,.65),True)
cam=bpy.data.cameras.new('WardlineReview');co=bpy.data.objects.new('WardlineReview',cam);s.collection.objects.link(co);s.camera=co
for name,pos,t,l in (('street_triage',(-7.3,-24.82,1.68),(0,-16.5,3.65),21),('apron_approach',(1.4,-25.0,1.72),(11.6,-17.5,2.40),23),('facade_detail',(-16.7,-20.7,2.46),(-11.4,-15.10,5.21),28),('roof_wide',(7,-24.2,47.2),(0,0.5,7.0),19),('triage_entry',(0,-14.5,1.67),(3.8,-8.1,1.70),24),('reception_close',(1.7,-12.25,1.56),(4.88,-10.25,1.17),30),('isolation_ward',(-19.8,6.9,9.35),(-28.7,10.25,8.9),23),('stair_route',(-4.6,3.6,2.0),(-.2,6.9,2.6),22),('pump_threshold',(12.1,6.85,-2.16),(15.4,11.85,-2.38),23)):
 if name not in ('reception_close','isolation_ward','pump_threshold'):continue
 co.location=pos;co.rotation_euler=(Vector(t)-co.location).to_track_quat('-Z','Y').to_euler();cam.lens=l;s.render.filepath=str(o/(name+'.png'));bpy.ops.render.render(write_still=True);print('SAVED_WARDLINE_POLISH',name,flush=True)
