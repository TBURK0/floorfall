import bpy,sys
from pathlib import Path
from mathutils import Vector
r=Path(sys.argv[-1]);bpy.ops.wm.open_mainfile(filepath=str(r.parent/'A_Masonry_Context_R3.blend'))
s=bpy.context.scene;c=next(c for c in s.collection.children if c.name.startswith('Street'))
def box(n,x,y,z,w,d,h,m):
 a=w/2;b=d/2;k=h/2;vs=[(x+i*a,y+j*b,z+l*k) for i,j,l in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);me.update();o=bpy.data.objects.new(n,me);c.objects.link(o);me.materials.append(m);return o
old=next(m for m in bpy.data.materials if m.name.startswith('15'));cap=next(m for m in bpy.data.materials if m.name.startswith('16'));asph=next(m for m in bpy.data.materials if m.name.startswith('11'));paint=next(m for m in bpy.data.materials if m.name.startswith('R3 aged white'))
for o in c.objects:
 if o.name.startswith('Reverse '):o.location.y-=49
 if o.name.startswith('Mid-depth interrupted crossing'):o.location.z+=.035
# Stair tower extends next contextual wall just enough to carry the now correctly registered tank.
box('Real next-block stair tower carries tank',15.13,75.6,14.65,8.45,9.15,29.30,old)
box('Real load-bearing roof deck under tank feet',16.14,75.5,30.53,6.72,7.30,2.47,cap)
box('Rear asphalt to visual infinity minus the open sky gap',42,209,-.285,160,106,.52,asph)
# Isolate paint from ground-plane coplanar wrinkles and keep strokes clearly contrasting.
bs=paint.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.48,.46,.39,1)
cams={o.name.split(' — ')[-1]:o for o in s.objects if o.type=='CAMERA'}
st=[(next(o for o in s.objects if o.name.startswith('MATCH')), '01_Match_styled'),(cams['reverse'],'03_Player_reverse'),(cams['near curb'],'02_Player_entry')]
s.camera=st[0][0];bpy.ops.wm.save_as_mainfile(filepath=str(r/'A_Masonry_Context_R3.blend'))
for cam,n in st:
 s.camera=cam;s.render.filepath=str(r/(n+'.png'));bpy.ops.render.render(write_still=True)
