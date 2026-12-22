import bpy,math,random,json,hashlib
from pathlib import Path
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent;ROOT=P.parents[1];R=random.Random(902);groups={};lights=[];doors=[];slots=[]
assert hashlib.sha256((P/'needle_court.blend').read_bytes()).hexdigest()=='1f841e9774753bd7ea7d809337a213c4c9204dce3657ca45223aeb2637440977'
assert hashlib.sha256((P/'QA_INDEPENDENT.json').read_bytes()).hexdigest()=='80fb4be9e24fcac37c080e500ac7b31ee0cd1acea9908380afc300024bc3c359'
M0=json.loads((P/'manifest.json').read_text());assert json.loads((P/'QA_INDEPENDENT.json').read_text())['pass']
bpy.ops.wm.open_mainfile(filepath=str(P/'needle_court.blend'));sc=bpy.context.scene
for m in M0['maps']:assert hashlib.sha256((P/m['file']).read_bytes()).hexdigest()==m['sha256']
def get(n):return bpy.data.materials[n]
C=get('Damp cast concrete');RIB=get('Ribbed precast cement');M=get('Oxidized steel');CORR=get('Rusted corrugation');PAT=get('Reclaimed painted panel');GLASS=get('Dead glass');ROAD=get('Court Asphalt02 dark damp aggregate');WET=get('Shallow rainwater basin');lights=M0['lights'];Y0=-11.8;Y1=11.8;H=3.52;CX=-4.42;N=5.50
def donor(role,group,target,rot=0):
 assert role=='review' and group=='Junk_Bags'
 d=next(d for d in M0['donor_mesh_placements'] if 'Junk_Bags' in d['tag'])
 for old in [o for o in sc.objects if o.name.startswith(d['tag']+'_')]:
  ob=old.copy();ob.data=old.data.copy();ob.name='ReviewJunk_'+old.name;sc.collection.objects.link(ob);ob.location=Vector(target)-Vector(d['at'])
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


def district(a,b,y,levels,seed):
 W=b-a
 for k in range(levels):
  z=k*3.45
  cnt=max(2,int(W/(2.3+(seed%3)*.17)));sp=W/cnt;holes=[]
  for j in range(cnt):
   x=a+(j+.5)*sp;w=sp*(.58+.08*((j+seed)%3));lo=z+.79;hi=z+2.60
   holes.append((x-w/2,x+w/2,lo,hi))
  opened('review','DistrictCastWall','X',y,a,b,z,z+3.45,holes,C,.30)
  for j,(aa,bb,lo,hi) in enumerate(holes):
   x=(aa+bb)/2;box('review','DistrictDarkPane',(x,y+.10,(lo+hi)/2),(bb-aa-.06,.08,hi-lo-.10),GLASS)
   for xx in (aa,bb):box('review','DistrictDeepJamb',(xx,y-.07,(lo+hi)/2),(.15,.44,hi-lo),RIB)
   box('review','DistrictSill',(x,y-.19,lo-.08),(bb-aa+.17,.54,.14),C)
   if (j+k+seed)%4==0:
    for i in range(6):box('review','DistrictShutterLath',(x,y-.12,lo+.16+i*.25),(bb-aa-.07,.14,.19),CORR)
   if (j+k+seed)%5==1:
    box('review','DistrictAC',(x+.30,y-.43,lo+.35),(.54,.50,.47),PAT)
    for xx in (x+.12,x+.47):beam('review','DistrictACBracket',(xx,y-.13,lo-.04),(xx,y-.60,lo+.17),.05,.05,M)
  box('review','DistrictTransferBand',((a+b)/2,y-.24,z+3.27),(W,.49,.22),RIB)
  if (k+seed)%3==1:
   edge=y-.95;slab('review','DistrictServiceGallery',a+.30,b-.24,edge,y+.08,z,.16,M);rail('review','DistrictRail',(a+.30,edge),(b-.24,edge),z)
   for x in (a+.46,b-.39):beam('review','DistrictBalconyTie',(x,y-.12,z-.71),(x,edge+.08,z-.14),.10,.10,M)
 for x in (a+.14,b-.15):
  box('review','DistrictReturns',(x,y+2.65,levels*1.725),(.28,5.3,levels*3.45),C)
  tube('review','DistrictRiser',[(x,y-.36,.2),(x,y-.36,levels*3.45)],.045,M,8)
 z=levels*3.45;slab('review','DistrictRoof',a,b,y,y+5.3,z,.24,C)
 for j in range(2):
  x=a+(j+.5)*W/2;box('review','DistrictRoofPad',(x,y+1.48,z+.11),(2.02,1.8,.22),C);box('review','DistrictRoofMachine',(x,y+1.48,z+.63),(1.71,1.40,.82),PAT)
  for i in range(4):box('review','DistrictVentLath',(x,y+.74,z+.35+i*.15),(1.42,.08,.065),M)

# Stage-only distinct terminal masses and tight contextual side canyons.
for a,b,y,h,k in [(-27,-15,-11.1,5,1),(14.8,27,-10.6,6,4),(-24,-11,16.8,7,5),(-10.7,2.8,18.3,5,7),(3.0,16.9,18.3,8,8),(17.1,28,16.5,6,10)]:district(a,b,y,h,k)
slab('review','DistantTerminalWalkway',-8.4,9.8,15.6,17.2,11.5,.31,M)
for x in (-8.3,9.6):beam('review','TerminalBridgeKnee',(x,16.8,10.4),(x+(1.1 if x<0 else -1.1),16.8,11.3),.17,.16,M)
rail('review','TerminalBridgeGuard',(-8.2,15.72),(9.6,15.72),11.5)
for a,b,h,k in [(-28,-15,5,2),(-14.7,-2,7,5),(-1.8,11,6,8),(11.3,25,7,9)]:
 pre=set(sc.objects);district(a,b,0,h,k);q=Matrix.Translation((0,-25.5,0))@Matrix.Rotation(math.pi,4,'Z')
 for ob in [ob for ob in sc.objects if ob not in pre]:ob.matrix_world=q;ob['review_opposite']=True
slab('review','ContextStreet',-41,41,-25.0,Y0-1.45,-.035,.22,ROAD);slab('review','ContextBackLane',-30,30,Y1,18.4,-.035,.22,ROAD)
for x,y in [(-17.2,-13.35),(17.2,-13.2),(-8.5,-24.0),(13.0,-24.0)]:donor('review','Junk_Bags',(x,y,-.035))
def area(p,t,E,size,c,name):
 d=bpy.data.lights.new(name,'AREA');d.energy=E;d.shape='DISK';d.size=size;d.color=c;o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
area((0,-14.2,28),(0,.0,3.1),10500,13,(.76,.86,.88),'OvercastOpening')
area((0,12.8,27),(0,7,3),7400,11,(.83,.90,.84),'DistantSkyOpening')
for l in lights:
 x,y,z=l['xyz'];area((x,y,z-.035),l['aim'],155 if 'Kitchen' in l['mesh'] or 'RepairRoom' in l['mesh'] else 125 if 'StairLanding' in l['mesh'] else 78 if 'Admission' in l['mesh'] else 115,.45,(1,.87,.61),'Preview_'+l['mesh'])
sc.world.use_nodes=True;bg=sc.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.12,.20,.20,1);bg.inputs[1].default_value=.22
fog=bpy.data.materials.new('Review green-grey humidity');fog.use_nodes=True;nd=fog.node_tree.nodes;lk=fog.node_tree.links
for n in list(nd):nd.remove(n)
o=nd.new('ShaderNodeOutputMaterial');v=nd.new('ShaderNodeVolumeScatter');v.inputs['Color'].default_value=(.59,.70,.68,1);v.inputs['Density'].default_value=.0027;v.inputs['Anisotropy'].default_value=.15;lk.new(v.outputs[0],o.inputs['Volume'])
haze=box('review','ReviewHumidity',(0,0,12),(87,64,45),fog,0)
cam=bpy.data.objects.new('ReviewCamera',bpy.data.cameras.new('ReviewCamera'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.clip_end=140
sc.render.engine='BLENDER_EEVEE';sc.eevee.taa_render_samples=24;sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.render.resolution_percentage=100
for n,p,t,lens in [('street_eye',(.52,-15.6,1.68),(-.28,-.2,4.4),23),('inner_court',(.13,-9.5,1.68),(.10,8.65,3.0),22),('wide_plot',(-33,-37,29),(0,0,7.2),26),('kitchen',(-9.15,-5.85,1.80),(-11.55,-10.1,1.11),25),('repair_room',(9.60,-8.90,1.65),(12.80,-10.25,.95),25),('private_flat',(-9.10,-2.92,H+1.72),(-12.1,-.18,H+.76),24),('bridge_route',(-4.0,8.65,H+1.68),(3.9,8.65,H+1.65),24),('stair_route',(CX,N+.45,H+1.68),(CX,1.75,H-.20),23)]:
 haze.hide_render=n in ('kitchen','repair_room','private_flat','stair_route')
 for o in sc.objects:
  if o.get('review_opposite'):o.hide_render=(n=='wide_plot')
 f=P/('preview_r2_exact_'+n+'.png');assert not f.exists()
 cam.location=p;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;sc.render.filepath=str(f);bpy.ops.render.render(write_still=True);print('ACTUAL',f,flush=True)
