import bpy, math, random, json, hashlib
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent;A=P.parent/'candidate_lanternstep_technical_r5';b=A/'lantern_step_hotel.blend'
assert Path(bpy.data.filepath).resolve()==b.resolve()
assert hashlib.sha256(b.read_bytes()).hexdigest()=='9f5150fcb0fbeac805c4a5ecc793ad77f56daf936693c6bca7665b31b54ae95a'
sc=bpy.context.scene;groups={};rng=random.Random(773)
C=bpy.data.materials['Moss in poured concrete'];M=bpy.data.materials['Weathered blackened galvanised steel'];PANEL=bpy.data.materials['Patched systems composite'];DEAD=bpy.data.materials['Deep smoke glass'];lights=json.loads((A/'manifest.json').read_text())['lights']
ROAD=bpy.data.materials.new('Review-only known wet passage aggregate');ROAD.use_nodes=True
nt=ROAD.node_tree;pr=nt.nodes.get('Principled BSDF')
for key,dest in [('albedo','Base Color'),('normal_gl','Normal'),('roughness','Roughness')]:
 n=nt.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(A/('wet_cracked_asphalt_'+key+'.png')),check_existing=True);assert tuple(n.image.size)==(2048,2048);n.image.colorspace_settings.name='sRGB' if key=='albedo' else 'Non-Color'
 if key=='normal_gl':
  q=nt.nodes.new('ShaderNodeNormalMap');q.inputs['Strength'].default_value=.29;nt.links.new(n.outputs['Color'],q.inputs['Color']);nt.links.new(q.outputs[0],pr.inputs[dest])
 else:nt.links.new(n.outputs['Color'],pr.inputs[dest])

yf=-7.8
V=[(-1,-1,-1),(-1,-1,1),(-1,1,-1),(-1,1,1),(1,-1,-1),(1,-1,1),(1,1,-1),(1,1,1)]
F=[(1,3,2,0),(6,7,5,4),(4,5,1,0),(3,7,6,2),(2,6,4,0),(5,7,3,1)]
def mesh(role,n,v,f,mt,b=.016):
 d=bpy.data.meshes.new(n);d.from_pydata(v,[],f);d.update();o=bpy.data.objects.new(n,d);sc.collection.objects.link(o);d.materials.append(mt)
 uv=d.uv_layers.new(name='UVMap')
 for p in d.polygons:
  a,c=[j for j in range(3) if j!=max(range(3),key=lambda j:abs(p.normal[j]))]
  for j in p.loop_indices:
   v=d.vertices[d.loops[j].vertex_index].co;uv.data[j].uv=(v[a]*.44+.32,v[c]*.44+.17)
 if b:
  mod=o.modifiers.new('Small weathered edge','BEVEL');mod.width=b;mod.segments=2
 if role in ('shell','interior'):groups.setdefault((role,n.split('__')[0]),[]).append(o)
 return o
def box(role,n,p,size,mt,b=.016):
 o=mesh(role,n,[(a*size[0]/2,c*size[1]/2,d*size[2]/2) for a,c,d in V],F,mt,b);o.location=p;return o
def beam(role,n,a,b,w,d,mt):
 a,b=Vector(a),Vector(b);o=box(role,n,(a+b)*.5,(w,d,(b-a).length),mt,.006);o.rotation_euler=(b-a).to_track_quat('-Z','Y').to_euler();return o

def seg(role,n,axis,dep,a,b,lo,hi,mt,thick=.20):
 if b-a<.026 or hi-lo<.026:return
 return box(role,n,((a+b)/2,dep,(lo+hi)/2) if axis=='X' else (dep,(a+b)/2,(lo+hi)/2),(b-a,thick,hi-lo) if axis=='X' else (thick,b-a,hi-lo),mt)
def openings(role,n,axis,dep,a,b,lo,hi,holes,mt,t=.22):
 cursor=a
 for u,v,l,h in sorted(holes):
  seg(role,n,axis,dep,cursor,u,lo,hi,mt,t)
  seg(role,n,axis,dep,u,v,lo,l,mt,t);seg(role,n,axis,dep,u,v,h,hi,mt,t);cursor=v
 seg(role,n,axis,dep,cursor,b,lo,hi,mt,t)

nd=ROAD.node_tree.nodes;lk=ROAD.node_tree.links;sock=nd.get('Principled BSDF').inputs['Roughness'];old=sock.links[0].from_socket;q=nd.new('ShaderNodeMapRange');q.inputs['To Min'].default_value=.48;q.inputs['To Max'].default_value=.73;lk.new(old,q.inputs['Value']);lk.new(q.outputs[0],sock)
road=box('review','WornAsphaltSurround',(0,-9,-.19),(90,56,.17),ROAD,0)
for j in range(len(road.data.loops)):
 q=road.matrix_world@road.data.vertices[road.data.loops[j].vertex_index].co;road.data.uv_layers.active.data[j].uv=(q.x/3.8,q.y/3.8)
for x in range(-31,33,2):
 box('review','FormedCurb',(x,yf-2.17,-.057),(1.87,.25,.18),C)
for x,y,w,h in [(-24,1.8,8.8,13.8),(23,1.4,8.7,16.3),(35,.6,9.1,20.2),(-35,2.9,9.4,17.1)]:
 for i in range(round(h/3.6)):
  z=i*3.6
  # True frontage voids, dark backing behind the solid jambs rather than projecting stickers.
  gaps=[(x-2.23,x-.85,z+.93,z+2.56),(x+.43,x+1.76,z+.93,z+2.56)]
  openings('review','JoinedNeighborWall','X',yf+.59,x-w/2,x+w/2,z,z+3.6,gaps,C,.58)
  box('review','NeighborShadowBacking',(x,yf+1.58,z+1.76),(w-.09,.13,3.47),PANEL)
  for dx in (-1.54,1.09):box('review','NeighborRealSill',(x+dx,yf+.26,z+.96),(1.61,.47,.13),M)
 box('review','NeighborGroundedReturn',(x+w/2,yf+3.71,h*.5),(.50,6.20,h),C)
for x,z in [(-31,16),(-22,21),(18,11),(30,14)]:
 box('review','OpposingNarrowContext',(x,-24.7,z*.5),(8.5,5.9,z),C)
 for j in range(3):box('review','OccludingOppositeGroundedBands',(x,-21.66,3+j*3.36),(8.1,.24,.21),PANEL)
def area(p,t,E,sz,c):
 d=bpy.data.lights.new('ReviewArea','AREA');d.energy=E;d.shape='DISK';d.size=sz;d.color=c
 o=bpy.data.objects.new('ReviewArea',d);sc.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
area((-10,-16,25),(0,-6,7.6),17200,12,(.80,.94,1.0));area((20,5.8,20),(1,0,9),7200,16,(.85,.95,.91))
for g in lights:
 x,y,z=g['xyz'];area((x,y,z-.034),(x,y+.48,z-1.86),103,.44,(1,.89,.64))
sc.world.use_nodes=True;bg=sc.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.19,.24,.24,1);bg.inputs[1].default_value=.40
o=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'));sc.collection.objects.link(o);sc.camera=o
sc.render.engine='BLENDER_EEVEE';sc.render.threads_mode='FIXED';sc.render.threads=2;sc.eevee.taa_render_samples=12
sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.render.resolution_percentage=100

for n,p,t,lens in [
 ('street_eye',(-7.1,-16.13,1.68),(-.31,-6.84,4.09),23),
 ('wide_curbs_and_silhouette',(-18.16,-34.50,9.80),(-.36,-2.0,10.60),24),
 ('detail_lobby_threshold',(2.66,-12.30,1.64),(-.09,-7.9,2.54),28),
 ('lobby_decision',(-7.31,-6.55,1.68),(2.5,-3.44,1.62),23),
 ('stair_normal_eye',(5.09,-4.89,1.67),(7.04,1.12,2.57),24)]:
 out=P/f'preview_{n}.png';
 if out.exists(): continue
 o.location=p;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler();o.data.lens=lens;sc.render.filepath=str(out);bpy.ops.render.render(write_still=True);print('VERIFIED REVIEW',out,flush=True)

