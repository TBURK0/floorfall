# Stage city canyon: actual recesses, structural bands and supported balconies. Not canonical.
def city(cx,cy,w,dep,h):
 for k in range(round(h/3.35)):
  z=k*3.35;y=cy-dep*.49
  by=cy+dep*.46
  box('ContextBackSpandrel',(cx,by,z+.46),(w,.44,.92),plas,'context')
  box('ContextBackHead',(cx,by,z+2.96),(w,.48,.78),con,'context')
  for dx in (-w*.45,0,w*.45):box('ContextBackJamb',(cx+dx,by,z+1.77),(.43,.51,1.70),rib,'context')
  for dx in (-w*.22,w*.22):
   box('ContextBackDarkRecess',(cx+dx,by-.17,z+1.78),(w*.39,.08,1.50),dark,'context')
   if (k+int(cx))%3==1:box('ContextBackPatchShutter',(cx+dx,by,z+1.78),(w*.38,.12,1.48),corr,'context')
  for dx in (-w*.45,0,w*.45):box('ContextBearingJamb',(cx+dx,y,z+1.68),(.42,.55,3.34),rib,'context')
  box('ContextHeader',(cx,y,z+2.94),(w,.60,.79),con,'context')
  for dx in (-w*.22,w*.22):
   box('ContextSpandrel',(cx+dx,y,z+.46),(w*.40,.51,.92),rib,'context')
   box('ContextRecessedPane',(cx+dx,y+.32,z+1.78),(w*.39,.07,1.51),dark,'context')
   if int(cx+k+dx)%3:box('ContextServiceFan',(cx+dx,y-.28,z+1.47),(.62,.55,.48),panel,'context')
  if k and (k+int(cx))%3:
   box('ContextSupportedBalcony',(cx,y-.57,z+.1),(w*.79,1.08,.20),con,'context')
   for dx in (-w*.31,w*.31):rod('ContextKnee',(cx+dx,y,z-.7),(cx+dx,y-1.06,z+.03),.057,steel,'context')
   for j in range(7):
    x=cx-w*.36+j*w*.12;rod('ContextRailPost',(x,y-1.02,z+.16),(x,y-1.02,z+1.09),.021,steel,'context')
   rod('ContextRail',(cx-w*.36,y-1.02,z+1.09),(cx+w*.36,y-1.02,z+1.09),.03,steel,'context')
  for side in (-1,1):
   xx=cx+side*w*.48
   for i in range(max(2,round(dep/3))):
    yy=cy-dep*.45+i*dep*.86/max(1,round(dep/3)-1)
    box('ContextSideJamb',(xx,yy,z+1.68),(.48,.39,3.35),rib,'context')
    if i+1<max(2,round(dep/3)):
     dd=dep*.86/max(1,round(dep/3)-1);ym=yy+dd*.5
     box('ContextSideSpandrel',(xx,ym,z+.49),(.49,dd-.29,.98),plas,'context')
     box('ContextSideHead',(xx,ym,z+2.96),(.56,dd-.23,.78),con,'context')
     box('ContextRecessOnPartyReturn',(xx-side*.16,ym,z+1.76),(.08,dd-.65,1.5),dark,'context')
     if (i+k)%3==0:box('PatchedSideShutter',(xx+side*.12,ym,z+1.79),(.12,dd-.66,1.45),corr,'context')
     elif (i+k)%3==1:
      box('ContextSideBalconySkirt',(xx+side*.54,ym,z+.20),(.91,dd-.45,.34),rib,'context')
      rod('ContextSideBracket',(xx,ym-.55,z-.55),(xx+side*.84,ym-.55,z+.12),.06,steel,'context')
      rod('ContextSideRail',(xx+side*.89,ym-dd*.35,z+1.10),(xx+side*.89,ym+dd*.35,z+1.10),.035,steel,'context')
for cx,cy,w,dep,h in [(-29,0,9,18,20),(-29,21,10,18,27),(28,0,10,18,24),(29,23,10,18,29),(-17,32,10,8,21),(-5,34,10.5,8,27),(8,36,11,8,30),(20,33,10,10,24),(-16,-36,12,9,25),(-4,-42,11,9,30),(8,-40,11,10,26),(20,-36,10,9,23)]:city(cx,cy,w,dep,h)
slab('ContextStreetRoad',-34,34,-35,-24,-.015,road)
for x in range(-32,33,3):box('ContextFrontCurb',(x,-24.15,-.015),(2.85,.31,.18),rib,'context')
S.world=bpy.data.worlds.new('Cool smogged ambient sky');S.world.use_nodes=True;bg=S.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.22,.30,.30,1);bg.inputs[1].default_value=.42
def area(n,p,t,e,size,c):
 l=bpy.data.lights.new(n,'AREA');l.energy=e;l.size=size;l.color=c;o=bpy.data.objects.new(n,l);S.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
area('External sky glow',(-8,-24,25),(0,-4,5),23500,13,(.83,.93,1));area('Exterior overcast flank',(17,8,21),(0,1,6),9800,12,(.87,.95,.93))
for g in lights:area(g['name']+' actual practical spill',g['xyz'],g['aim'],520,.40,(1,.86,.61))
fog=bpy.data.materials.new('Stage distant atmospheric haze');fog.use_nodes=True;fog['repeat_m']=1.0;t=fog.node_tree;t.nodes.clear();v=t.nodes.new('ShaderNodeVolumePrincipled');v.inputs['Density'].default_value=.013;v.inputs['Color'].default_value=(.23,.29,.26,1);o=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(v.outputs[0],o.inputs['Volume']);box('ContextDistantFog',(0,32,13),(66,18,30),fog,'context')
flush('stage')
S.render.engine='BLENDER_EEVEE';S.eevee.taa_render_samples=24;S.render.threads_mode='FIXED';S.render.threads=2
if hasattr(S.eevee,'use_raytracing'):S.eevee.use_raytracing=True
S.render.resolution_x=640;S.render.resolution_y=360;S.render.resolution_percentage=100;S.view_settings.view_transform='AgX'
cam=bpy.data.objects.new('ReviewCamera',bpy.data.cameras.new('ReviewCamera'));S.collection.objects.link(cam);S.camera=cam

