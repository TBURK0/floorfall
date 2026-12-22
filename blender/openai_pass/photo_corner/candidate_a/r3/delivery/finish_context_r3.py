import bpy,sys
from pathlib import Path
from mathutils import Vector
r=Path(sys.argv[-1]);bpy.ops.wm.open_mainfile(filepath=str(r.parent/'refined'/'A_Masonry_Context_R3.blend'))
s=bpy.context.scene;c=next(c for c in s.collection.children if c.name.startswith('Street'))
def box(n,x,y,z,w,d,h,m):
 a=w/2;b=d/2;k=h/2;vs=[(x+i*a,y+j*b,z+l*k) for i,j,l in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);me.update();o=bpy.data.objects.new(n,me);c.objects.link(o);me.materials.append(m);return o
old=next(m for m in bpy.data.materials if m.name.startswith('15'));cap=next(m for m in bpy.data.materials if m.name.startswith('16'));asph=next(m for m in bpy.data.materials if m.name.startswith('11'));paint=next(m for m in bpy.data.materials if m.name.startswith('R3 aged white'))

box('Connected reverse ground extension',(35),-117.4,-.277,160,110,.524,asph)
box('Reverse sidewalk out to contextual curb',(17.65),-118.0,.16,7.3,71.0,.312,next(m for m in bpy.data.materials if m.name.startswith('12')))
for ob in c.objects:
 if ob.name.startswith('Mid-depth interrupted crossing'):ob.location.y+=18.25
lob=next(o for o in s.objects if o.name.startswith('Soft street-end daylight break'))
lob.location.y-=25
lob.rotation_euler=(Vector((38,115,.7))-lob.location).to_track_quat('-Z','Y').to_euler()
# Backed side recess visible at the extreme right: real reveal to a closed shop.
stone=next(m for m in bpy.data.materials if m.name.startswith('03'));sh=next(m for m in bpy.data.materials if m.name.startswith('10'));iron=next(m for m in bpy.data.materials if m.name.startswith('05'))
box('South end wall solid lintel closes roof-to-portal gap',63.55,-31.92,6.22,11.0,1.09,1.44,old)
box('Grounded near left quoin of side recess',58.34,-31.92,2.76,1.04,1.09,5.52,old)
box('Grounded masonry beyond side recess',65.86,-31.92,2.76,6.38,1.09,5.52,old)
box('Actual setback backed muted shutter',61.10,-31.23,2.57,4.62,.27,4.75,sh)
box('Protective bay reveal upper lintel',61.10,-31.99,5.06,4.80,1.15,.37,stone)
box('Small recessed service-door sill',61.10,-32.36,.17,4.70,.78,.34,stone)
for i in range(13):box('Recess metal horizontal ribs on backed leaf',61.10,-31.40,.38+i*.32,4.46,.065,.064,iron)
# A very local overhead broad bounce reaches the real distant crossing.
d=bpy.data.lights.new('Pale distal crossing bounce','AREA');d.energy=11700;d.shape='DISK';d.size=26;d.color=(.96,.97,1)
o=bpy.data.objects.new('Pale distal crossing bounce',d);c.objects.link(o);o.location=(37,160,21);o.rotation_euler=(Vector((37,170,0))-o.location).to_track_quat('-Z','Y').to_euler()
cams={o.name.split(' — ')[-1]:o for o in s.objects if o.type=='CAMERA'}
st=[(next(o for o in s.objects if o.name.startswith('MATCH')), '01_Match_styled'),(cams['reverse'],'03_Player_reverse'),(cams['near curb'],'02_Player_entry')]
s.camera=st[0][0];bpy.ops.wm.save_as_mainfile(filepath=str(r/'A_Masonry_Context_R3.blend'))
for cam,n in st:
 s.camera=cam;s.render.filepath=str(r/(n+'.png'));bpy.ops.render.render(write_still=True)
