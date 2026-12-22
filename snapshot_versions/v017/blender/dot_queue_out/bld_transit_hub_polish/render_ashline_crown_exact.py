import bpy,math,random,json,hashlib
from pathlib import Path
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent;ROOT=P.parents[1];REPO=ROOT.parents[1];R=random.Random(61042);groups={};lights=[];doors=[];slots=[]
assert hashlib.sha256((P/'ashline_crown.blend').read_bytes()).hexdigest()=='4b5cfb5a32cbf804cc3b1b9e4185d1666f774a910e09f815158bd61744016661'
assert hashlib.sha256((P/'QA_INDEPENDENT.json').read_bytes()).hexdigest()=='5b8296fcd548423e753762fc6e2d2ed0de8b7c8403bd2f821a210dd2a7a0fb75'
meta=json.loads((P/'manifest.json').read_text());assert json.loads((P/'QA_INDEPENDENT.json').read_text())['pass']
bpy.ops.wm.open_mainfile(filepath=str(P/'ashline_crown.blend'));sc=bpy.context.scene
for m in meta['maps']:assert hashlib.sha256((P/m['file']).read_bytes()).hexdigest()==m['sha256']
def get(n):return bpy.data.materials[n]
C=get('Concrete005 neutral pitted');C2=get('Concrete007 neutral worn');RIB=get('Transit rubbed ribbed concrete');M=get('Transit structural rust steel');PAT=get('Transit reclaimed green panel');CORR=get('Transit old ribbed sheet');GLASS=get('Dark disused station glass');ROAD=get('Actual photo Asphalt02 calibrated');WET=get('Actual recessed rain basin');lights=meta['lights']
V=[(-1,-1,-1),(-1,-1,1),(-1,1,-1),(-1,1,1),(1,-1,-1),(1,-1,1),(1,1,-1),(1,1,1)]
F=[(1,3,2,0),(6,7,5,4),(4,5,1,0),(3,7,6,2),(2,6,4,0),(5,7,3,1)]
def mesh(role,n,verts,faces,m,bevel=0):
 d=bpy.data.meshes.new(n);d.from_pydata(verts,[],faces);d.update();o=bpy.data.objects.new(n,d);sc.collection.objects.link(o);d.materials.append(m)
 uv=d.uv_layers.new(name='UVMap');rep=float(m.get('repeat_m',2.5))
 for f in d.polygons:
  axes=[i for i in range(3) if i!=max(range(3),key=lambda j:abs(f.normal[j]))]
  for li in f.loop_indices:
   v=d.vertices[d.loops[li].vertex_index].co;uv.data[li].uv=(v[axes[0]]/rep+.147,v[axes[1]]/rep+.312)
 if bevel:
  b=o.modifiers.new('Worn bevel','BEVEL');b.width=bevel;b.segments=2;b.limit_method='ANGLE'
 if role!='review':groups.setdefault((role,n),[]).append(o)
 return o
def box(role,n,p,size,m,b=.014):
 assert min(size)>0
 return mesh(role,n,[(p[0]+a*size[0]/2,p[1]+c*size[1]/2,p[2]+d*size[2]/2) for a,c,d in V],F,m,min(b,min(size)*.18))
def beam(role,n,a,b,w,d,m):
 a,b=Vector(a),Vector(b);v=b-a;q=v.to_track_quat('Z','Y');p=(a+b)*.5
 return mesh(role,n,[tuple(p+q@Vector((i*w/2,j*d/2,k*v.length/2))) for i,j,k in V],F,m,min(.005,w*.18,d*.18))
def tube(role,n,pts,r,m,sides=10):
 pts=[Vector(p) for p in pts];vs=[];fs=[]
 for i,p in enumerate(pts):
  q=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized().to_track_quat('Z','Y')
  for j in range(sides):
   a=j*math.tau/sides;vs.append(tuple(p+q@Vector((r*math.cos(a),r*math.sin(a),0))))
 for i in range(len(pts)-1):
  for j in range(sides):fs.append((i*sides+j,i*sides+(j+1)%sides,(i+1)*sides+(j+1)%sides,(i+1)*sides+j))
 fs.extend([tuple(range(sides-1,-1,-1)),tuple((len(pts)-1)*sides+j for j in range(sides))])
 o=mesh(role,n,vs,fs,m)
 if True:
  uv=o.data.uv_layers.active
  arc=[0.]
  for a,b in zip(pts,pts[1:]):arc.append(arc[-1]+(b-a).length)
  for f in o.data.polygons:
   if f.index<(len(pts)-1)*sides:
    i=f.index//sides;j=f.index%sides
    coords=[(j/sides,arc[i]),((j+1)/sides,arc[i]),((j+1)/sides,arc[i+1]),(j/sides,arc[i+1])]
    for li,value in zip(f.loop_indices,coords):uv.data[li].uv=value
   else:
    for li in f.loop_indices:
     j=o.data.loops[li].vertex_index%sides;a=j*math.tau/sides
     uv.data[li].uv=(.5+.45*math.cos(a),.5+.45*math.sin(a))
 for f in o.data.polygons:
  if len(f.vertices)==4:f.use_smooth=True
 return o
def cable(role,n,a,b,sag,r,m=M):
 a,b=Vector(a),Vector(b);tube(role,n,[a.lerp(b,j/20)+Vector((0,0,-sag*math.sin(math.pi*j/20))) for j in range(21)],r,m,8)
def slab(role,n,x0,x1,y0,y1,z,th=.23,m=C):
 if x1-x0>.03 and y1-y0>.03:box(role,n,((x0+x1)/2,(y0+y1)/2,z-th/2),(x1-x0,y1-y0,th),m)
def seg(role,n,axis,dep,a,b,lo,hi,m,t=.23):
 if b-a<.025 or hi-lo<.025:return
 box(role,n,((a+b)/2,dep,(lo+hi)/2) if axis=='X' else (dep,(a+b)/2,(lo+hi)/2),(b-a,t,hi-lo) if axis=='X' else (t,b-a,hi-lo),m)
def opened(role,n,axis,dep,a,b,lo,hi,holes,m,t=.28):
 cursor=a
 for u,v,l,h in sorted(holes):
  assert a-.01<=u<v<=b+.01 and lo-.01<=l<h<=hi+.01 and u>=cursor-.01
  seg(role,n,axis,dep,cursor,u,lo,hi,m,t);seg(role,n,axis,dep,u,v,lo,l,m,t);seg(role,n,axis,dep,u,v,h,hi,m,t);cursor=v
 seg(role,n,axis,dep,cursor,b,lo,hi,m,t)
def rail(role,n,a,b,z):
 a,b=Vector((*a,z)),Vector((*b,z));N=max(1,math.ceil((a-b).length/.72))
 for j in range(N+1):
  p=a.lerp(b,j/N);beam(role,n+'Post',p,p+Vector((0,0,1.02)),.043,.043,M)
 for h in (.15,.55,1.02):beam(role,n+'Rail',a+Vector((0,0,h)),b+Vector((0,0,h)),.042,.045,M)
def lantern(role,n,p,aim,ceiling):
 x,y,z=p;box(role,'Housing_'+n,(x,y,z+.075),(.55,.23,.15),M)
 for dx in (-.18,.18):
  assert ceiling-z>.17;box(role,'LampMount',(x+dx,y,(z+.14+ceiling)/2),(.034,.034,ceiling-z-.14+.002),M,0)
 box(role,n,p,(.47,.15,.019),LIT);lights.append({'mesh':n,'xyz':list(p),'aim':list(aim),'color_rgb':[.82,.70,.45]})



# Narrow real stage-only context: contrasting height towers and tight street, never exported.
def district(a,b,y,levels,seed):
 W=b-a
 for k in range(levels):
  z=k*3.5;cnt=max(2,int(W/(2.5+(seed%3)*.24)));sp=W/cnt;holes=[]
  for j in range(cnt):
   x=a+(j+.5)*sp;w=sp*(.54+.07*((j+seed+k)%3));holes.append((x-w/2,x+w/2,z+.76,z+2.72))
  opened('review','ContextFacade','X',y,a,b,z,z+3.5,holes,C if seed%2 else C2,.32)
  for j,(aa,bb,lo,hi) in enumerate(holes):
   x=(aa+bb)/2;box('review','ContextPane',(x,y+.12,(lo+hi)/2),(bb-aa-.06,.10,hi-lo-.12),GLASS)
   for xx in (aa,bb):box('review','ContextJamb',(xx,y-.08,(lo+hi)/2),(.13,.40,hi-lo),RIB)
   box('review','ContextSill',(x,y-.17,lo-.05),(bb-aa+.15,.50,.12),C2)
   if (j+k+seed)%3==0:
    for i in range(5):box('review','ContextBoardedLath',(x,y-.11,lo+.14+i*.33),(bb-aa-.05,.17,.21),CORR)
   if (j+k+seed)%4==0:
    box('review','ContextAC',(x+.20,y-.40,lo+.33),(.61,.49,.49),PAT)
    for xx in (x-.02,x+.42):beam('review','ContextACSeat',(xx,y-.10,lo-.03),(xx,y-.54,lo+.14),.06,.06,M)
  box('review','ContextTransferBeam',((a+b)/2,y-.20,z+3.33),(W,.44,.25),RIB)
  if (k+seed)%3==1:
   slab('review','ContextCageBalcony',a+.28,b-.28,y-.92,y+.07,z,.15,M);rail('review','ContextRail',(a+.28,y-.86),(b-.28,y-.86),z)
   for x in (a+.50,b-.50):beam('review','ContextSupportedKnee',(x,y-.10,z-.65),(x,y-.86,z-.11),.10,.11,M)
 for x in (a+.16,b-.15):box('review','ContextReturns',(x,y+2.35,levels*1.75),(.31,4.70,levels*3.5),C2)
 z=levels*3.5;slab('review','ContextRoof',a,b,y,y+4.7,z,.28,C)
 for j in range(2):
  x=a+(j+.5)*W/2;box('review','ContextRoofPad',(x,y+1.5,z+.12),(1.8,1.36,.24),C2);box('review','ContextRoofPlant',(x,y+1.5,z+.64),(1.64,1.19,.8),PAT)
  for i in range(4):box('review','ContextRoofVent',(x,y+.87,z+.36+i*.15),(1.35,.065,.055),M)
for a,b,y,h,k in [(-49,-35.7,-16.6,6,1),(-34.9,-21.4,18.1,9,2),(-21.2,-6.3,19.4,7,3),(-6.0,7.5,19.1,10,4),(7.8,23.0,20.5,8,5),(23.4,36,18.6,6,6),(36.2,49,-14.9,8,7)]:district(a,b,y,h,k)
# Opposite urban wall tightly closes human-scale street. Hide only for actual full plot overview.
for a,b,h,k in [(-48,-35,7,1),(-34.8,-17,5,2),(-16.7,-.2,8,3),(.1,15.2,6,4),(15.5,32,9,6),(32.3,48,7,7)]:
 pre=set(sc.objects);district(a,b,0,h,k);T=Matrix.Translation((0,-35,0))@Matrix.Rotation(math.pi,4,'Z')
 for o in [o for o in sc.objects if o not in pre]:o.matrix_world=T;o['review_opposite']=True
# Actual scanned cracked road with physical depressions and irregular water surfaces.
basins=[(-11.8,-28.2,1.65,.61),(2.2,-26.48,1.25,.49),(14.8,-31.3,1.82,.51),(-25.5,-31.12,1.22,.54)]
def grade(x,y):
 zz=-.035
 for cx,cy,rx,ry in basins:
  d=((x-cx)/rx)**2+((y-cy)/ry)**2
  if d<1:zz=min(zz,-.035-.082*(1-d))
 return zz
nx=208;ny=47
vv=[(-52+i*.5,-35+j*.27,grade(-52+i*.5,-35+j*.27)) for j in range(ny+1) for i in range(nx+1)];ff=[]
for j in range(ny):
 for i in range(nx):
  a=j*(nx+1)+i;ff.append((a,a+1,a+nx+2,a+nx+1))
mesh('review','ActualContextWetAsphalt',vv,ff,ROAD)
for x,y,rx,ry in basins:
 v=[(x,y,-.067)]
 for j in range(37):
  a=j*math.tau/37;g=.65+.12*math.sin(5*a)+.07*math.sin(11*a);v.append((x+rx*g*math.cos(a),y+ry*g*math.sin(a),-.067))
 mesh('review','ActualRecessedRainPool',v,[(0,i+1,1+(i+1)%37) for i in range(37)],WET)
slab('review','BackContextLithicStreet',-52,52,17.1,23.0,-.03,.2,ROAD)
# Keep separate scene context; no unknown off-scene lighting except cool sky.
def area(p,t,E,size,c,name):
 d=bpy.data.lights.new(name,'AREA');d.energy=E;d.shape='DISK';d.size=size;d.color=c;o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
area((0,-25,37),(0,-15,3),14500,15,(.73,.83,.85),'OvercastOpening')
area((10,6,35),(0,5,3),8500,13,(.84,.91,.89),'DistantOvercast')
for l in lights:
 p=l['xyz'];t=l['aim'];area((p[0],p[1],p[2]-.06),t,8 if 'DyingAmber' in l['mesh'] else 460 if 'TrussPlatform' in l['mesh'] else 310 if 'PumpService' in l['mesh'] else 270 if 'Arrival_' in l['mesh'] else 235 if 'UpperTransfer' in l['mesh'] else 210 if 'Ticket' in l['mesh'] else 80 if 'NewViaduct' in l['mesh'] else 155,.42,(1,.86,.60),'Review_'+l['mesh'])
if sc.world is None:sc.world=bpy.data.worlds.new('ReviewWorld')
sc.world.use_nodes=True;b=sc.world.node_tree.nodes.get('Background');b.inputs[0].default_value=(.13,.19,.19,1);b.inputs[1].default_value=.19
fog=bpy.data.materials.new('Review cool humidity');fog.use_nodes=True;nd=fog.node_tree.nodes;lk=fog.node_tree.links
for n in list(nd):nd.remove(n)
o=nd.new('ShaderNodeOutputMaterial');v=nd.new('ShaderNodeVolumeScatter');v.inputs['Color'].default_value=(.58,.70,.67,1);v.inputs['Density'].default_value=.0032;v.inputs['Anisotropy'].default_value=.16;lk.new(v.outputs[0],o.inputs['Volume'])
haze=box('review','ReviewHousingHumidity',(0,-5,17),(115,80,55),fog,0)
cam=bpy.data.objects.new('ReviewCamera',bpy.data.cameras.new('ReviewCamera'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.clip_end=175
sc.render.engine='BLENDER_EEVEE';sc.eevee.taa_render_samples=24;sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.render.resolution_percentage=100
for n,p,t,lens in [('street_eye',(-13.1,-32.8,1.68),(-1.0,-16.5,5.1),21),('clock_viaduct',(-35.1,-33.6,1.70),(-25.1,-19.0,9.5),19),('wide_plot',(44,-56,35),(0,0,6.6),30),('ticket_threshold',(.04,-17.35,1.67),(0.35,-9.3,1.80),24),('ticket_counter',(-7.5,-7.8,1.68),(-10.2,-11.75,1.13),25),('near_platform',(6.17,-1.43,5.51),(-17.4,3.48,5.19),23),('transfer_stairs',(6.53,-7.84,3.26),(6.53,-2.9,4.8),23),('pump_route',(4.43,4.72,-2.15),(12.25,10.9,-2.48),24)]:
 haze.hide_render=n in ('ticket_threshold','ticket_counter','near_platform','transfer_stairs','pump_route')
 for ob in sc.objects:
  if ob.get('review_opposite'):ob.hide_render=n=='wide_plot'
 f=P/('preview_polish_exact_'+n+'.png');assert not f.exists();cam.location=p;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;sc.render.filepath=str(f);bpy.ops.render.render(write_still=True);print('ACTUAL',f,flush=True)
