import math, random, sys, bpy
from pathlib import Path
from mathutils import Vector
r=Path(sys.argv[-1]); src=r.parent/'r2'/'refined'/'A_Masonry.blend'
bpy.ops.wm.open_mainfile(filepath=str(src))
s=bpy.context.scene
context=next(c for c in s.collection.children if c.name.startswith("Street"))
hero=next(c for c in s.collection.children if c.name.startswith("Hero"))
rng=random.Random(97)
initial={o.name:(len(o.data.vertices),len(o.data.polygons),tuple(o.location)) for o in hero.objects}
def mesh(name,v,f,m):
 d=bpy.data.meshes.new(name);d.from_pydata(v,[],f);d.update();o=bpy.data.objects.new(name,d);context.objects.link(o)
 if m is not None:d.materials.append(m)
 return o
def box(n,x,y,z,a,b,c,m):
 vs=[(x+i*a/2,y+j*b/2,z+k*c/2) for i,j,k in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
 return mesh(n,vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
def bar(n,a,b,w,m):
 a,b=Vector(a),Vector(b);o=box(n,0,0,0,w,w,(b-a).length,m);o.location=(a+b)*.5;o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o
def mat(prefix):return next(m for m in bpy.data.materials if m.name.startswith(prefix))
def finish(n,c,q,metal=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=q;bs.inputs['Metallic'].default_value=metal;return m
asph=mat('11');pav=mat('12');stone=mat('03');iron=mat('05');teal=mat('06');dark=mat('07');roof=mat('16');old=mat('15');shutter=mat('10');brick=mat('02')
wetasph=finish('R3 dark wet spot, not blanket wet',(.043,.048,.048),.23,.02);puddle=finish('R3 clear pale water in select shallow gutters',(.072,.091,.100),.10,.05);fade=finish('R3 aged white pedestrian crossing pigment',(.38,.37,.35),.78);mid=finish('R3 old pedestrian sidewalk, dark neutral',(.19,.189,.166),.81)
bs=asph.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.060,.063,.062,1);bs.inputs['Roughness'].default_value=.67
# Only touch the preview-only context collection. Hero materials are not altered.
def world_bounds(ob):
 vs=[ob.matrix_world@Vector(b) for b in ob.bound_box];return [(min(v[i] for v in vs),max(v[i] for v in vs)) for i in range(3)]
old_right=("Repeating contextual party wall","Deep shade on opposite sash","Window ledge opposite","Opposite continuous cornice")
old_shop=("Opposite simple sign","Opposite muted store","Opposite pulled steel","Opposite darker shutter","Shadowed narrow opposing","Opposing door shallow","Opposing stone portal","Opposing doorway carved","Opposing wall traditional")
for ob in list(context.objects):
 n=ob.name
 if n.startswith(old_shop+("Quiet faded worn crossing","Human-scale street lamp","Gently curved lamp neck","Hooded diffuse lamp","Daytime non-emissive aged","Irregular wet gutter reflection","Tapered damp stain","Overlapping distinct distant masonry","Distinct roof cap at street end")):
  bpy.data.objects.remove(ob,do_unlink=True);continue
 if n.startswith(("Tank ","Recognizable next-building","Following masonry mezzanine setback")):
  if n.startswith("Following masonry"):bpy.data.objects.remove(ob,do_unlink=True);continue
  ob.location.x+=9.0;ob.location.y+=20.0;ob.location.z-=2.65
 if n.startswith(old_right):
  bounds=world_bounds(ob);cx=sum(bounds[0])/2;cy=sum(bounds[1])/2
  if cx>45 and cy<15:
   # Replace nearest massive wall with grouped plinths and real opening.
   bpy.data.objects.remove(ob,do_unlink=True);continue
  if cx>45:ob.location.x+=3.1
# The close right facade faces -X; wall thickness built around actual curved negative space.
face=58.0
def R(n,y0,y1,z0,z1,m,x=face,depth=.64):
 if y1-y0>.004 and z1-z0>.004:return box(n,x+depth/2,(y0+y1)/2,(z0+z1)/2,depth,y1-y0,z1-z0,m)
def curved_right(n,y0,y1,z0,z1,top0,top1,m,d0,d1):
 vs=[(face+d,y,z) for d in (d0,d1) for y,z in ((y0,z0),(y1,z1),(y1,top1),(y0,top0))]
 return mesh(n,vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
midy=-11.8;radius=2.02;spring=4.23;up=2.05
door=(midy-radius,midy+radius)
gates=[(-26.5,-17.1,4.65,shutter),(-7.6,.8,5.25,teal),(3.1,10.8,4.4,shutter)]
R('Near right brick roof body',-32,18,7.0,30.8,old,58,11)
R('Near right deep rear shop internal plane',-32,18,0,7.0,brick,63.1,4.4)
R('Near right cornice shadow projection',-32.5,18.2,30.3,30.8,stone,57.55,.94)
stops=[-32]+[i for a,b,*_ in gates for i in (a,b)]+list(door)+[18]
for y0,y1 in zip(sorted(stops),sorted(stops)[1:]):
 y=(y0+y1)*.5
 if door[0]<y<door[1]:continue
 gate=next((d for d in gates if d[0]<y<d[1]),None)
 R('Dark foreground column and jetline',y0,y1,gate[2] if gate else 0,7.0,old,58.0,1.12)
for a,b,h,m in gates:
 R('Deep varied rolling shop door',a,b,.2,h,m,59.22,.19)
 R('Solid thick right shop lintel',a-.16,b+.16,h-.07,h+.31,stone,57.72,1.22)
 R('Simple old business fascia',a+.02,b-.02,h+.45,h+1.02,teal,57.74,.29)
 for z in [j*.26+.36 for j in range(int((h-.36)/.26))]:
  R('Varying thin shop gate slat',a+.1,b-.16,z,z+.052,iron,59.12,.11)
R('Human-scale entry inner door',door[0]+.19,door[1]-.19,.21,5.01,dark,60.12,.25)
R('Arched entry left return',door[0]-.14,door[0]+.10,0,6.0,stone,57.8,2.74)
R('Arched entry right return',door[1]-.10,door[1]+.14,0,6.0,stone,57.8,2.74)
for j in range(21):
 a=j*math.pi/21;b=(j+1)*math.pi/21
 y0=midy-radius*math.cos(a);y1=midy-radius*math.cos(b)
 z0=spring+up*math.sin(a);z1=spring+up*math.sin(b)
 curved_right('True deep arch void masonry',y0,y1,z0,z1,7.0,7.0,old,0,2.32)
 curved_right('Thick projecting arch voussoirs',y0,y1,z0,z1,z0+.29+.12*math.sin(a),z1+.29+.12*math.sin(b),stone,-.29,.12)
for i in range(3):R('Opposing shallow recessed door threshold',door[0]+.13,door[1]-.13,.31*i,.14+.15*i,stone,57.09+.50*i,.42) if i<2 else None
for a in (-29,-22,-14,-5,5,13):
 for z in (9.2,16.3,23.2):
  shade=teal if (a+int(z))%3 else dark
  R('Foreground recessed dark shutter silhouette',a,a+3.1,z,z+3.4,shade,57.88,.13)
  R('Foreground human-scale upper stone sill',a-.14,a+3.24,z-.20,z+.04,stone,57.62,.6)
  if (a+int(z))%2:R('Foreground faint opening mullion',a+1.50,a+1.63,z,z+3.4,iron,57.77,.15)
box('Full opposing sidewalk strip in shade',(55.1),41,.155,5.80,170,.31,mid)
box('Continuous opposing curb nose',52.12,41,.122,.21,170,.36,pav)
for yy in range(-42,126,6):box('Opposing shade sidewalk historic seams',55.00,yy,.312,5.70,.066,.007,stone)
# One fixture on near right. Shape rather than bloom anchors scale.
bar('Near round socket post in shadow',(53.4,-22,.31),(53.4,-22,13.82),.15,teal)
p=[(53.4,-22,13.82),(53.3,-22,14.19),(53.02,-22,14.48),(52.55,-22,14.67),(51.84,-22,14.74)]
for a,b in zip(p,p[1:]):bar('Near neck folded into fixture',a,b,.112,teal)
box('Near shielded unenlivened lamp head',51.66,-22,14.69,.60,.31,.18,teal)
box('Near lamp off-white reflector skin',51.58,-22,14.59,.42,.26,.038,stone)
# Paint spans the road near the inferred cross-street aperture, not the hero curb.
for j in range(10):
 x=23.32+j*2.9
 for off,w in ((-.27,.37),(.16,.42)):
  box('Mid-depth interrupted crossing pigment',x+off,147.8+j%3*.043,-.003,w,3.30-(j%4)*.19,.018,fade)
# A cross street laterally opens behind foreground runs; far continuous wall pieces overlap off center, preserving diffuse light in opening.
box('Cross street lateral slab',38,151,-.245,155,10.0,.45,asph)
for x,y,w,h in ((15,175,18,22),(29,186,16,19),(53,187,16,25),(65,171,23,23),(5,166,16,27)):
 box('Distant aperture side masonry',x,y,h*.5,w,9,h,old)
 box('Far thin parapet',x-.7,y+.4,h+.33,w-.55,7,.66,stone)
box('Distant low wall under open pale sky',41,204,4,22,10,8,old)
# Reverse-only enclosure beyond the through path, so no second authored block and no altered hero footprint.
for x,y,w,h in ((-3,-39,29,18),(0,-64,27,24),(54,-40,17,25),(59,-62,25,21),(47,-89,25,15),(8,-89,24,18)):
 box('Reverse context quiet street wall',x,y,h*.5,w,12,h,old)
 box('Reverse walls cap',x,y,h+.23,w+.26,12.2,.46,stone)
 for z in (5.5,11.4):
  for j in (-1,0,1):
   xx=x+j*w*.23
   box('Reverse contextual deep dark windows',xx,y+6.02,z,w*.14,.13,2.76,dark)
# Irregular wet puddles only at gutters with occasional traces of worn asphalt elsewhere.
def smear(n,x,y,r,span,m):
 z=-.012;verts=[(x,y,z)]+[(x+math.cos(a)*r*rng.uniform(.71,1.17),y+math.sin(a)*span*rng.uniform(.69,1.25),z) for a in [math.tau*j/13 for j in range(13)]]
 mesh(n,verts,[(0,i,1+(i%13)) for i in range(1,14)],m)
for j in range(38):
 x=(21.93 if j%2 else 51.94)+rng.uniform(-.75,.76);y=rng.uniform(-46,125)
 smear('Selective dark irregular gutter patch',x,y,rng.uniform(.16,.65),rng.uniform(.46,1.4),wetasph)
 if j%3==0:smear('Thin pale gray puddle core',x,y,.16+rng.random()*.19,.19+rng.random()*.43,puddle)
for j in range(72):
 x=rng.uniform(22,51);y=rng.uniform(-46,112);smear('Sparse abrasion on dry asphalt',x,y,rng.uniform(.045,.24),rng.uniform(.09,.30),mid if j%3==0 else wetasph)
# Deliberate low daylight from the upper left; leave right in shade and use pale soft sky farther on.
sun=next(o for o in s.objects if o.name.startswith('Soft directional'));sun.data.energy=2.34;sun.data.color=(1,.88,.73)
light=bpy.data.lights.new('Soft street-end daylight break','AREA');light.energy=6300;light.shape='DISK';light.size=33;light.color=(.89,.94,1)
lo=bpy.data.objects.new('Soft street-end daylight break',light);context.objects.link(lo);lo.location=(45,168,27);lo.rotation_euler=(Vector((39,125,1))-lo.location).to_track_quat('-Z','Y').to_euler()
assert initial=={o.name:(len(o.data.vertices),len(o.data.polygons),tuple(o.location)) for o in hero.objects}
s.cycles.samples=10
cams={o.name.split(' — ')[-1]:o for o in s.objects if o.type=='CAMERA'}
staged=[(next(o for o in s.objects if o.name.startswith('MATCH')), '01_Match_styled'),(cams['reverse'],'03_Player_reverse'),(cams['near curb'],'02_Player_entry')]
s.camera=staged[0][0]
bpy.ops.wm.save_as_mainfile(filepath=str(r/'A_Masonry_Context_R3.blend'))
for camera,n in staged:
 s.camera=camera;s.render.filepath=str(r/(n+'.png'));bpy.ops.render.render(write_still=True)
