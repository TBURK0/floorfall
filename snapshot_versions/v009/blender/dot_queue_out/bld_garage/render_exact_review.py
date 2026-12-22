"""Exact separately saved native model reviewed; context and camera additions never saved."""
import bpy,math,json,hashlib
from pathlib import Path
from mathutils import Vector,Matrix
p=Path(__file__).resolve().parent;o=p/'review_exact';assert not o.exists();o.mkdir()
a=p/'switchback.blend';manifest=json.loads((p/'manifest.json').read_text());qa=json.loads((p/'reimport.json').read_text())
assert qa['summary']['failure_count']==0
bpy.ops.wm.open_mainfile(filepath=str(a));s=bpy.context.scene;roles={}
spec={k:('', '',v,0) for k,v in {'Concrete':3,'Worn':1,'Steel':2,'Panel':2.4,'Ribbed':2,'Deck':3,'Plaster':2,'Road':3}.items()}
M={k:bpy.data.materials[k] for k in ('Concrete','Worn','Steel','Panel','Ribbed','Deck','Plaster','Road','Dark','Oxide','Chalk','Leaf','Water','Rubber')}
g={'lights':manifest['lights']}
def mesh(role,n,verts,faces,k,rep=None):
 me=bpy.data.meshes.new(n);me.from_pydata(verts,[],faces);me.update()
 ob=bpy.data.objects.new(n,me);s.collection.objects.link(ob);ob.data.materials.append(M[k]);roles.setdefault(role,[]).append(ob)
 uv=me.uv_layers.new(name='Metric');scale=rep or (spec[k][2] if k in spec else 1.0)
 for f in me.polygons:
  j=max(range(3),key=lambda i:abs(f.normal[i]));axes=[i for i in range(3) if i!=j]
  for l in f.loop_indices:
   p=me.vertices[me.loops[l].vertex_index].co;uv.data[l].uv=(p[axes[0]]/scale,p[axes[1]]/scale)
 return ob
def B(role,n,p,d,k='Concrete',be=.008,tilt=(0,0,0)):
 x,y,z=(v*.5 for v in d);rot=Matrix.Rotation(tilt[2],3,'Z')@Matrix.Rotation(tilt[1],3,'Y')@Matrix.Rotation(tilt[0],3,'X')
 vs=[Vector(p)+rot@Vector((i*x,j*y,l*z)) for i,j,l in ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1))]
 ob=mesh(role,n,vs,[(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],k)
 if be:
  q=ob.modifiers.new('Worn manufacturing edge','BEVEL');q.width=min(be,min(d)*.19);q.segments=1
 return ob
def rod(role,n,p,q,r,k='Steel',nseg=16):
 p=Vector(p);q=Vector(q);ax=(q-p).normalized();u=ax.cross(Vector((0,0,1)))
 if u.length<.001:u=ax.cross(Vector((1,0,0)))
 u.normalize();v=ax.cross(u).normalized();verts=[]
 for o in (p,q):
  for j in range(nseg):
   a=j*math.tau/nseg;verts.append(o+r*(math.cos(a)*u+math.sin(a)*v))
 fs=[tuple(reversed(range(nseg))),tuple(range(nseg,nseg*2))]
 fs.extend((i,(i+1)%nseg,(i+1)%nseg+nseg,i+nseg) for i in range(nseg))
 ob=mesh(role,n,verts,fs,k);layer=ob.data.uv_layers.active.data;tile=spec[k][2] if k in spec else 1
 for f in ob.data.polygons:
  if len(f.vertices)==4:
   for index,l in enumerate(f.loop_indices):
    i=f.index-2;layer[l].uv=((i+(index in (1,2)))*math.tau*r/nseg/tile,(index>=2)*(q-p).length/tile)
   f.use_smooth=True
 return ob
def floor(role,n,a,b,c,d,z,t=.18,k='Concrete'):return B(role,n,((a+b)/2,(c+d)/2,z-t/2),(b-a,d-c,t),k,.004)
def WX(role,n,y,a,b,z0,z1,k='Concrete',th=.25):return B(role,n,((a+b)/2,y,(z0+z1)/2),(b-a,th,z1-z0),k)
def WY(role,n,x,a,b,z0,z1,k='Concrete',th=.25):return B(role,n,(x,(a+b)/2,(z0+z1)/2),(th,b-a,z1-z0),k)

# Low narrow garage nested between tall irregular dense structural neighbors.
B('review','Context actual asphalt lane',(0,-15.6,-.13),(95,7.8,.24),'Road')
for a,b,h in ((-31,-20,15),(-20,-12,21),(12,22,18),(22,33,13),(33,44,23)):
 B('review','Context tall side plot structure',((a+b)/2,.30,h*.5),(b-a,17.1,h),'Concrete')
 B('review','Context supported setback crown',((a+b)/2+.45,1.1,h+1.42),((b-a)*.75,11.1,2.84),'Panel')
 for z in (3.72,7.44,11.16):
  B('review','Context returned slab lip',((a+b)/2,-8.50,z),(b-a,.74,.18),'Worn')
  for x in [a+1.35+k*2.4 for k in range(int((b-a)/2.4))]:
   B('review','Context deep rendered living recess',(x,-8.35,z+1.30),(1.5,.18,1.70),'Dark')
   for xx in (x-.64,x+.64):B('review','Context actual concrete jamb',(xx,-8.62,z+1.30),(.14,.48,1.75),'Ribbed')
 B('review','Context shuttered shop front',((a+b)/2,-8.36,1.26),((b-a)*.56,.23,2.52),'Deck')
 for k in range(18):B('review','Context neighboring ribbed shutter',( (a+b)/2,-8.49,.14+k*.132),((b-a)*.53,.045,.087),'Worn',.003)
for a,b,h in ((-38,-24,18),(-24,-12,17),(-12,0,20),(0,11,14),(11,24,19),(24,39,16)):
 B('review','Context opposing canyon building',((a+b)/2,-25.3,h*.5),(b-a,9.6,h),'Ribbed')
 for z in (3.8,7.6,11.4):
  B('review','Context opposite balcony return',((a+b)/2,-20.35,z),(b-a-.13,.84,.17),'Worn')
  for x in [a+1.5+k*2.65 for k in range(int((b-a)/2.65))]:
   B('review','Context opposite deeply recessed bay',(x,-20.42,z+1.36),(1.45,.17,1.65),'Dark')
   B('review','Context opposite salvaged AC casing',(x,-20.00,z+.48),(.72,.46,.37),'Panel')
 B('review','Context opposite rolling shutter',((a+b)/2,-20.41,1.29),((b-a)*.51,.20,2.58),'Metal' if 'Metal' in M else 'Deck')
# Layered ending frontage, cross bridge, visible overhead wires.
B('review','Context alley terminus mass',(40,-15,8.5),(6.4,12.1,17),'Concrete')
for y in (-19,-16,-13,-10.5):
 B('review','Context terminal shutter opening',(36.72,y,1.29),(.15,2.34,2.58),'Deck')
 for z in (4.38,8.05,11.72):
  B('review','Context terminal dark recess',(36.61,y,z),(.15,1.64,1.52),'Dark')
  B('review','Context terminal projecting sill',(36.40,y,z-.79),(.48,1.82,.13),'Steel')
for x,z in ((-12,7.1),(-2.6,6.7),(5.8,7.1),(16.1,8.2),(27,8.8)):
 for j in range(3):
  pts=[(x+.65*k/18,-8.15-12.1*k/18,z+.12*j-.92*math.sin(math.pi*k/18)) for k in range(19)]
  for a,b in zip(pts,pts[1:]):rod('review','Overhead street cable',a,b,.019,'Dark',10)
# review-only skybridge physically spans lane between neighboring parcels.
for y in (-8.6,-20.6):B('review','Crossing deck bearing into pier',(22.9,y,10.23),(2.6,.85,.31),'Concrete')
B('review','Elevated narrow abandoned utility crossing',(22.9,-14.6,10.63),(2.51,12.6,.32),'Ribbed')
for x in (21.77,24.03):
 rod('review','Skybridge handrail',(x,-20.55,11.66),(x,-8.6,11.66),.047)
 for y in (-20.4,-17.3,-14.1,-10.8,-8.8):rod('review','Handrail post grounded to deck',(x,y,10.79),(x,y,11.66),.035)
# Visible rear secondary lane beyond real service exit, detailed returning wall not empty sky.
B('review','Rear alley road continuously connects outside plot',(0,13.70,-.14),(25,4.0,.25),'Road')
B('review','Rear dark urban wall beyond service exit',(0,16.25,6.32),(24,.72,12.64),'Concrete')
for x in (-9,-6,-3,0,3,6,9):
 B('review','Rear wall old service shutter',(x,15.82,1.33),(2.37,.14,2.66),'Worn')
 for j in range(17):
  B('review','Rear visible corrugated shutter raised lip',(x,15.71,.12+j*.14),(2.30,.065,.073),'Steel')
 for z in (4.35,8.12):
  B('review','Rear upper backing recess',(x,15.76,z),(1.51,.12,1.76),'Dark')
  B('review','Rear real upper window sill',(x,15.56,z-.90),(1.68,.46,.12),'Steel')
# Preserve exact pinned road material; no review-only recolor or roughness changes.
s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=12;s.render.threads_mode='FIXED';s.render.threads=2
if hasattr(s.eevee,'use_raytracing'):s.eevee.use_raytracing=True
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX'
s.world=bpy.data.worlds.new('Cool smoggy overcast sky');s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.238,.31,.28,1);bg.inputs[1].default_value=.44
def area(p,t,e,w,c):
 d=bpy.data.lights.new('ReviewArea','AREA');d.energy=e;d.shape='DISK';d.size=w;d.color=c;ob=bpy.data.objects.new('ReviewArea',d);s.collection.objects.link(ob);ob.location=p;ob.rotation_euler=(Vector(t)-ob.location).to_track_quat('-Z','Y').to_euler()
area((-5,-14,18),(0,-8,2.5),22000,18,(.83,.94,.87))
# Physically open skylight floods car bay, natural sky—not invisible artificial glow.
area((-4.60,-.45,8.80),(-4.60,-.35,.8),2800,2.20,(.83,.91,.86))
for la in g['lights']:
 x,y,z=la['xyz'];target=(x,y+.40,z-1.60)
 if 'Workbench' in la['mesh']:target=(-8.45,-3.40,1.0)
 area((x,y,z-.075),target,235,.82,(1,.86,.61))
cam=bpy.data.cameras.new('ReviewCamera');co=bpy.data.objects.new('ReviewCamera',cam);s.collection.objects.link(co);s.camera=co
for name,p,t,l in (('street',(-6.90,-18.9,1.68),(1.80,-7.5,3.35),18),('wide',(0,-19.15,2.48),(0,-4.0,3.24),19),('curb_detail',(3.15,-11.50,1.25),(4.45,-10.70,.02),35),('repair_threshold',(.95,-10.72,1.66),(-3.90,-1.05,1.43),23),('repair_detail',(-6.85,-5.88,1.64),(-8.45,-3.53,1.13),29),('parts_room',(6.60,-4.22,1.68),(7.88,3.07,1.4),24),('roof_crown',(0,-19.0,14.9),(0,1,4.30),29)):
 co.location=p;co.rotation_euler=(Vector(t)-co.location).to_track_quat('-Z','Y').to_euler();cam.lens=l
 s.render.filepath=str(o/('preview_r2_'+name+'.png'));bpy.ops.render.render(write_still=True);print('SAVED_GARAGE',name,flush=True)


