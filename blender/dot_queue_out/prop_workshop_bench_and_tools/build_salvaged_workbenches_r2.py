donor_ids=('bench_vice_01','wooden_hammer_01','flathead_screwdriver')
inp=D/'official_inputs'
for aid in donor_ids:
 maps={}
 for ch,k in (('albedo','_diff_'),('normal_gl','_nor_gl_'),('roughness','_rough_')):
  fs=list((inp/aid/'textures').glob('*'+k+'*'));assert len(fs)==1,(aid,k,fs)
  local=out/(aid+'_'+ch+fs[0].suffix)
  if not local.exists():shutil.copyfile(fs[0],local)
  maps[ch]=local
 tex[aid]=maps;matspec[aid]=('', '',1.0,.13)
def scene_preset():
 s=bpy_init()
 mats={k:pbr(k,k,.45 if k in ('Steel','Worn','Diamond') else 0,.71) for k in ('Steel','Worn','Wood','Masonry','Diamond')}
 for k in donor_ids:mats[k]=pbr(k,k,.18,.63)
 for k,v in {'Seal':(.036,.040,.034),'Cloth':(.082,.085,.061),'Soot':(.055,.054,.041),'Oxide':(.092,.054,.031)}.items():mats[k]=darkmat(k,v,.88)
 return s,mats
def add(g,name,p,d,k='Steel',rad=.007,ang=0):
 g.append(dimbox(name,p,d,m[k],rad,1,ang));return g[-1]
def bolt(g,name,p,axis=(0,0,1),r=.014,k='Steel'):
 o=cyl(name,p,r,.016,m[k],axis,10,.001);g.append(o);return o
def make_stock(g,p,q,w,key='Steel'):
 o=beam('Scavenged angle brace visibly anchored',p,q,w,w,m[key],.008);g.append(o)
def measure(obs):
 vs=[o.matrix_world@q.co for o in obs for q in o.data.vertices]
 return Vector(tuple(min(q[i] for q in vs) for i in range(3))),Vector(tuple(max(q[i] for q in vs) for i in range(3)))
def prop(aid,p,spin,tilt=0,ratio=.78):
 before=set(bpy.context.scene.objects)
 bpy.ops.import_scene.fbx(filepath=str(inp/aid/(aid+'_2k.fbx')))
 others=[o for o in bpy.context.scene.objects if o not in before]
 obs=[o for o in others if o.type=='MESH'];assert obs
 for o in obs:
  transformed(o,lambda v:v)
  for i in range(len(o.data.materials)):o.data.materials[i]=m[aid]
  if not o.data.materials:o.data.materials.append(m[aid])
 for o in others:
  if o not in obs:bpy.data.objects.remove(o,do_unlink=True)
 bpy.context.view_layer.update()
 a,b=measure(obs)
 elong=max(range(3),key=lambda i:(b-a)[i])
 rot=Matrix.Rotation(spin,3,'Z')@Matrix.Rotation(tilt,3,'X')
 if aid!='bench_vice_01' and elong==2:rot=rot@Matrix.Rotation(math.pi*.5,3,'Y')
 center=(a+b)*.5
 for o in obs:
  for v in o.data.vertices:v.co=rot@(v.co-center)
  o.data.update()
 bpy.context.view_layer.update();a,b=measure(obs)
 off=Vector((p[0]-(a.x+b.x)*.5,p[1]-(a.y+b.y)*.5,p[2]-a.z))
 for o in obs:
  for v in o.data.vertices:v.co+=off
  o.data.update()
  if ratio<.99:
   mod=o.modifiers.new('Retain donor UV and trim tiny hidden backing faces','DECIMATE');mod.ratio=ratio
 bpy.context.view_layer.update()
 if len(obs)>1:
  o=merge_role(obs,aid+' arranged static')
 else:
  o=obs[0];bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');uv_stable(o)
 o.name=aid+' grounded retained source tool'
 # Recheck world floor after FBX input transforms and decimation
 a,b=measure([o]);o.location+=Vector((p[0]-(a.x+b.x)*.5,p[1]-(a.y+b.y)*.5,p[2]-a.z))
 bpy.context.view_layer.update()
 if aid=='bench_vice_01':
  bpy.context.view_layer.update()
  geom=BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[u.vertices for u in o.data.polygons])
  sample=[geom.ray_cast(Vector((p[0]+dx,p[1]+dy,p[2]-.30)),Vector((0,0,1)),1)[0] for dx in (-.035,0,.035) for dy in (0,.045,.075)]
  seats=sorted(v.z for v in sample if v is not None)
  assert len(seats)>=4,('Vice body seating not found',seats)
  o.location.z += p[2]-seats[len(seats)//3]
  bpy.context.view_layer.update()
 return o
def chipped_top(g,width,depth,z,start_y,rng):
 for j in range(5):
  p=start_y+j*depth/5;dy=depth/5-.008
  L=width*(1.0 if j!=0 else .99)
  path=[(-L/2,p+.012),(-L/2+.042,p),(-.355,p),(-.334,p+.014 if j in (0,4) else p+.003),(-.305,p-.007),(.314,p),(.36,p+.015 if j in (0,4) else p+.001),(L/2-.053,p),(L/2,p+.029),(L/2,p+dy-.037),(.31,p+dy),(-L/2+.05,p+dy),(-L/2,p+dy-.018)]
  n=len(path)
  v=[(x,y,z-.087) for x,y in path]+[(x,y,z-(.012 if i in (3,7) and j==0 else 0)) for i,(x,y) in enumerate(path)]
  faces=[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
  o=part('Salvaged chipped long-grain bench board',v,faces,m['Wood'],offset=(rng.random(),rng.random()),width=.006)
  paint_uv(o,1.21,(rng.random(),rng.random()))
  g.append(o)
def tray(g,x,y,z,w,d):
 add(g,'Shallow chipped utility catch tray floor',(x,y,z),(w,d,.044),'Worn')
 for ys in (-1,1):add(g,'Folded catch tray front/back rim',(x,y+ys*d*.49,z+.033),(w,.019,.087),'Steel')
 for xs in (-1,1):add(g,'Folded catch tray short end',(x+xs*w*.49,y,z+.034),(.019,d,.088),'Steel')
def cloth(g,p,sc):
 x,y,z=p
 pts=[]
 for j in range(8):
  for k in range(9):
   xx=(k-4)*sc/8;yy=(j-3.5)*sc*.85/7
   zz=z+.014*math.sin(k*.9+j*.43)+.008*math.sin(j*1.8+k*.41)
   zz+=.012*math.sin(k*.8)**2
   pts.append((x+xx+.005*math.sin(j*k),y+yy+.008*math.cos(j*k),zz))
 f=[(j*9+k,j*9+k+1,(j+1)*9+k+1,(j+1)*9+k) for j in range(7) for k in range(8)]
 o=part('Oily folded cloth stranded on repair deck',pts,f,m['Cloth'],width=0);mod=o.modifiers.new('Used cloth edge thickness','SOLIDIFY');mod.thickness=.003;g.append(o)
def settle(g,x,y,h=.025):
 add(g,'Damp ground bearing plate on existing slab',(x,y,h),(.220,.218,.056),'Masonry',.017)
 add(g,'Shallow seated foot under bench post',(x,y,.075),(.183,.166,.038),'Steel',.011)
 for d in (-.06,.06):bolt(g,'Worn floor anchor cap',(x+d,y,.101),r=.012)
def save(s,tag,roles,views):
 for o in roles:clean(o)
 count=triangle_count(roles);assert 5000<=count<30000,(tag,count,[(o.name,triangle_count([o])) for o in roles])
 bpy.ops.object.select_all(action='DESELECT')
 for o in roles:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(tag+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',apply_unit_scale=True,path_mode='RELATIVE')
 doc={'triangles':count,'bounds':surface_stats(roles),'emission':[]}
 v=set_camera(s);s.render.resolution_x=790;s.render.resolution_y=653;s.cycles.samples=17;s.cycles.device='CPU'
 dimbox('Preview floor excludes actual assembly',(0,0,-.114),(90,90,.22),m['Masonry'],0)
 for o in s.objects:
  if o.type=='LIGHT':o.location*=.91;o.data.energy*=.83;o.data.size*=.91
 for a in views:v(*a)
 return doc
d={}
s,m=scene_preset();g=[];misc=[]
rng=random.Random(580)
for x in (-.86,.86):
 for y in (-.30,.30):
  settle(g,x,y);add(g,'Heavy square hollow post capped under bench',(x,y,.505),(.111,.105,.86),'Steel',.012)
  if x<0:make_stock(g,(x,y,.42),(x*.59,y,.89),.103)
for y in (-.30,.30):
 add(g,'Longitudinal apron below heavy top',(0,y,.874),(1.94,.086,.136),'Steel')
 add(g,'Lower shelf resting rail',(0,y,.308),(1.788,.065,.093),'Steel')
for x in (-.83,.83):add(g,'End cap and interrupted lower frame',(x,0,.326),(.095,.593,.099),'Steel')
for j in range(4):
 y=-.243+j*.153;add(g,'Old slatted feet-level storage ledge',(0,y,.346),(1.64,.145,.053),'Wood',.008)
chipped_top(g,2.045,.730,.995,-.365,rng)
for x in (-.875,-.307,.406,.887):
 for y in (-.279,.245):bolt(g,'Dented working surface fixing flush with tabletop',(x,y,.994),r=.011)
add(g,'Spliced bent board reinforcement behind front fascia',(-.547,-.366,.844),(.689,.055,.177),'Worn')
for dx in (-.264,.268):
 for dz in (-.049,.049):bolt(g,'Dark spool apron repair plate stud',(-.547+dx,-.402,.85+dz),(0,1,0),.015)
tray(misc,.633,.18,1.015,.557,.294)
tray(misc,-.05,.063,.378,.612,.342)
for j in range(6):
 x=.48+.041*j;y=.15+.068*math.sin(j*3.2)
 bolt(misc,'Random retired washers in contained tray',(x,y,1.044),r=.018+(.006*(j%2)),k='Steel')
cloth(misc,(.02,-.043,1.018),.296)
vice=prop('bench_vice_01',(-.706,-.253,.991),-.115,ratio=.68)
hammer=prop('wooden_hammer_01',(.08,.165,.990),.57,ratio=.88)
driver=prop('flathead_screwdriver',(.451,-.163,.990),1.182,ratio=.86)
roles=[merge_role(g,'A_workbench_frame_slats_and_real_seams'),merge_role(misc,'A_lost_hardware_and_grounded_accessory_trays'),vice,hammer,driver]
tag='A_corner_repair_bench_vice_and_hand_tools'
d[tag]=save(s,tag,roles,[('preview_A_salvaged_workbench_overview.png',(3.22,-3.94,2.23),(0,0,.70),51),('preview_A_grounded_vice_hammer_and_scored_top.png',(-1.46,-1.97,1.77),(-.32,-.06,1.078),55)])
s,m=scene_preset();g=[];misc=[]
rng=random.Random(912)
for x in (-.70,.70):
 for y in (-.283,.283):
  settle(g,x,y);add(g,'Low flat furnace-service desk foot',(x,y,.438),(.097,.102,.713),'Steel',.012)
  if x>0:make_stock(g,(x,y,.27),(x*.44,y,.76),.082)
for y in (-.251,.251):
 add(g,'Bench substitute rail with visible diagonal brace',(0,y,.754),(1.557,.078,.117),'Steel')
 add(g,'Raised lip below low drawer side',(0,y,.317),(1.428,.079,.083),'Steel')
chipped_top(g,1.66,.64,.863,-.32,rng)
add(g,'Recycled perforated-service wall backboard ledge',(0,.249,1.022),(1.53,.107,.295),'Diamond',.014)
for x in (-.63,.63):
 add(g,'Short independent vertical angle behind backboard',(x,.292,1.002),(.078,.092,.332),'Steel')
 for zz in (.9,1.132):bolt(g,'Fastener through reused tool backstop panel',(x,.18,zz),(0,1,0),.016)
tray(misc,.42,-.105,.716,.496,.405)
add(misc,'Ajar lost lower service tray handle',(.42,-.336,.761),(.18,.043,.037),'Steel')
for j in range(9):
 x=.25+j*.035;y=-.125+.062*math.sin(j*3.5)
 bolt(misc,'Unsorted hardware left in ajar tray',(x,y,.75),r=.013+(.003*(j%3)))
cloth(misc,(.25,.012,.886),.31)
add(misc,'Old clamp mounting plate still attached to desktop',(-.492,.093,.883),(.31,.193,.045),'Steel',.006)
hammer=prop('wooden_hammer_01',(-.266,-.132,.857),-.57,ratio=.82)
driver=prop('flathead_screwdriver',(.586,.081,.857),-.88,ratio=.84)
roles=[merge_role(g,'B_low_flat_repair_table_and_plate_backstop'),merge_role(misc,'B_ajar_catch_tray_pile_and_stained_cloth'),hammer,driver]
tag='B_corner_salvage_table_with_ajar_catch_tray'
d[tag]=save(s,tag,roles,[('preview_B_low_hall_workbench_overview.png',(2.68,-3.46,1.87),(.0,0,.67),48),('preview_B_ajar_tray_and_old_hand_tools.png',(-1.38,-2.15,1.34),(.14,-.03,.80),50)])
(out/'manifest.json').write_text(json.dumps({'static scenery only':True,'unit':'m','up':'Z','assets':d},indent=2))
print('WORKBENCH58_GEOMETRY',d,flush=True)
