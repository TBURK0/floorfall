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
 if ob.name.startswith('Mid-depth interrupted crossing'):ob.location.y-=34.25
lob=next(o for o in s.objects if o.name.startswith('Soft street-end daylight break'))
lob.location.y-=25
lob.rotation_euler=(Vector((38,115,.7))-lob.location).to_track_quat('-Z','Y').to_euler()
cams={o.name.split(' — ')[-1]:o for o in s.objects if o.type=='CAMERA'}
st=[(next(o for o in s.objects if o.name.startswith('MATCH')), '01_Match_styled'),(cams['reverse'],'03_Player_reverse'),(cams['near curb'],'02_Player_entry')]
s.camera=st[0][0];bpy.ops.wm.save_as_mainfile(filepath=str(r/'A_Masonry_Context_R3.blend'))
for cam,n in st:
 s.camera=cam;s.render.filepath=str(r/(n+'.png'));bpy.ops.render.render(write_still=True)
