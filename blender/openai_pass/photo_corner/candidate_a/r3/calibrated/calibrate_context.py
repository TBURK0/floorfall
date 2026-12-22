import bpy, math, sys
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
p=Path(sys.argv[-1]);bpy.ops.wm.open_mainfile(filepath=str(p.parent/'delivery'/'A_Masonry_Context_R3.blend'))
s=bpy.context.scene;c=next(x for x in s.collection.children if x.name.startswith('Street'))
match=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith("MATCH"))
def project(x,y,z):
 uv=world_to_camera_view(s,match,Vector((x,y,z)));return (round(uv.x*2560,2),round((1-uv.y)*1440,2))
def bbox(o):
 pts=[o.matrix_world@Vector(b) for b in o.bound_box];return [(min(v[i] for v in pts),max(v[i] for v in pts)) for i in range(3)]
def center(o):return [sum(x)/2 for x in bbox(o)]
def find(n):return next(o for o in c.objects if o.name.startswith(n))
pre=(project(*center(find('Near lamp off-white reflector'))),project(57.71,-11.8,6.38))
def mat(prefix):return next(m for m in bpy.data.materials if m.name.startswith(prefix))
old=mat('15');stone=mat('03');dark=mat('07');asph=mat('11');paint=mat('R3 aged white')
for o in list(c.objects):
 n=o.name
 if n.startswith(('Dark foreground column and jetline','Human-scale entry inner door','Arched entry left return','Arched entry right return','True deep arch void masonry','Thick projecting arch voussoirs','Opposing shallow recessed door threshold')):
  bpy.data.objects.remove(o,do_unlink=True)
 elif n.startswith(('South end wall','Grounded near left','Grounded masonry beyond','Actual setback backed','Protective bay reveal','Small recessed service','Recess metal horizontal')):
  o.location.y-=4.0
 elif n.startswith(('Near neck folded','Near shielded unenlivened','Near lamp off-white reflector')):
  o.location.z+=4.34
 elif n.startswith('Near round socket'):
  o.location.z+=2.17;o.scale.z*=(13.82-.31+4.34)/(13.82-.31)
 elif n.startswith('Mid-depth interrupted crossing'):
  cen=center(o);o.location.y+=116.0-cen[1];o.location.z+=.037
def mesh(n,v,f,m):
 d=bpy.data.meshes.new(n);d.from_pydata(v,[],f);d.update();o=bpy.data.objects.new(n,d);c.objects.link(o);d.materials.append(m);return o
def box(n,x,y,z,w,d,h,m):
 a=w/2;b=d/2;k=h/2;vs=[(x+i*a,y+j*b,z+l*k) for i,j,l in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
 return mesh(n,vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
face=58.
def wall(n,y0,y1,z0,z1,m,x=face,depth=.64):
 if min(y1-y0,z1-z0,depth)>.004:return box(n,x+depth*.5,(y0+y1)/2,(z0+z1)/2,depth,y1-y0,z1-z0,m)
def curved(n,y0,y1,z0,z1,t0,t1,m,d0,d1):
 vs=[(face+d,y,z) for d in (d0,d1) for y,z in ((y0,z0),(y1,z1),(y1,t1),(y0,t0))]
 return mesh(n,vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
target_arch=2314.0
mid=(57.71-37)*2200/(target_arch-1340)-77
radius=2.02;spring=4.23;up=2.38
u,v=mid-radius,mid+radius; gates=[(-26.5,-17.1,4.65),(-7.6,.8,5.25),(3.1,10.8,4.4)]
wall('Calibrated upper shell extension over close arch',-36,-32,7.0,30.8,old,58,11)
wall('Calibrated near roof cap extension',-36.4,-32.48,30.3,30.8,stone,57.55,.94)
stops=sorted([-36,18,u,v]+[x for a,b,h in gates for x in (a,b)])
for a,b in zip(stops,stops[1:]):
 k=(a+b)/2
 if u<k<v:continue
 h=next((h for a,b,h in gates if a<k<b),0)
 wall('Rebuilt grounded matching wall joints',a,b,h,7,old,58,1.15)
wall('Calibrated dark set-back inner entry leaf',u+.14,v-.14,.25,5.05,dark,60.02,.23)
wall('Calibrated near arch true left reveal',u-.10,u+.09,0,6.1,stone,57.81,2.53)
wall('Calibrated near arch true right reveal',v-.09,v+.10,0,6.1,stone,57.81,2.53)
wall('Calibrated near arch projecting low threshold',u+.1,v-.1,.16,.31,stone,57.29,3.0)
wall('Closed backing behind arch top recess',u+.05,v-.05,4.77,6.65,old,60.50,.29)
for j in range(23):
 a=j*math.pi/23;b=(j+1)*math.pi/23
 l=mid-radius*math.cos(a);r=mid-radius*math.cos(b)
 z0=spring+up*math.sin(a);z1=spring+up*math.sin(b)
 curved('Built thick masonry inner arch surface',l,r,z0,z1,7,7,old,0,2.31)
 curved('Raised shadow-line stone archive trim',l,r,z0,z1,z0+.27,z1+.27,stone,-.29,.12)
# Gritty dull pigment crosses a math-locked contour; local fill does not alter camera or overall exposure.
bs=paint.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.63,.61,.54,1)
for j in range(10):
 x=23.32+j*2.9
 for off,w in ((-.27,.36),(.16,.39)):
  box('Retouched sidewalk approach paint over asphalt',x+off,116.0+(j%3)*.09,.083,w,3.45-(j%4)*.18,.015,paint)
lamp=next(o for o in c.objects if o.name.startswith('Pale distal crossing bounce'))
lamp.location=(37,124,20);lamp.rotation_euler=(Vector((37,116,0))-lamp.location).to_track_quat('-Z','Y').to_euler();lamp.data.energy=3900
bpy.context.view_layer.update()
post=(project(*center(find('Near lamp off-white reflector'))),project(57.71,mid,spring+up+.22),project(37,116,.09))
print('LOCKED_NATIVE_APPROX_PIXELS before_lamp_arch',pre,'after_lamp_arch_crosswalk',post,'right_arch_y',mid,flush=True)
assert 420 < post[0][1] < 530 and abs(post[1][0]-target_arch)<3 and 843 < post[2][1] < 865
cams={o.name.split(' — ')[-1]:o for o in s.objects if o.type=='CAMERA'}
st=[(match,'01_Match_styled'),(cams['reverse'],'03_Player_reverse'),(cams['near curb'],'02_Player_entry')]
s.camera=match;bpy.ops.wm.save_as_mainfile(filepath=str(p/'A_Masonry_Context_R3_Calibrated.blend'))
for cam,n in st:
 s.camera=cam;s.render.filepath=str(p/(n+'.png'));bpy.ops.render.render(write_still=True)
