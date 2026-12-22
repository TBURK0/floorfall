"""Large official building types: 24 m grid bays and movement-sized circulation."""
CIVIC_RISE=6.4
CIVIC=[
    ('capitol_beacon','Capitol complex',-110,170,3,3,3),
    ('government_office','Government offices',0,170,2,2,3),
    ('hospital','Hospital',110,170,3,2,3),
    ('transit_hub','Transit hub',-110,290,3,2,2),
    ('data_center','Data center',0,290,2,3,3),
    ('city_landmark','Civic archive',110,290,2,3,4),
]

def subtract_region(regions,cut):
    a,b,c,e=cut;result=[]
    for x0,x1,z0,z1 in regions:
        if b<=x0 or a>=x1 or e<=z0 or c>=z1:result.append((x0,x1,z0,z1));continue
        a0,b0,c0,e0=max(a,x0),min(b,x1),max(c,z0),min(e,z1)
        for p in [(x0,a0,z0,z1),(b0,x1,z0,z1),(a0,b0,z0,c0),(a0,b0,e0,z1)]:
            if p[1]>p[0] and p[3]>p[2]:result.append(p)
    return result

def civic_floor(name,w,d,level,atrium):
    height=level*CIVIC_RISE;length=d-12;rx=w/2-5
    slab=box(name+' gallery floor',(0,0,height-.12),(w-.3,d-.3,.24),'concrete',False)
    cuts=[(rx-2.5,rx+2.5,-length/2,length/2)]
    if atrium:cuts.append((-w*.20,w*.20,-d*.22,d*.22))
    regions=[(-(w-.3)/2,(w-.3)/2,-(d-.3)/2,(d-.3)/2)]
    for x0,x1,z0,z1 in cuts:
        cutter=box('Gallery aperture cutter',((x0+x1)/2,-(z0+z1)/2,height-.12),(x1-x0,z1-z0,1),solid=False)
        mod=slab.modifiers.new('Open gallery void','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter
        bpy.context.view_layer.objects.active=slab;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cutter,do_unlink=True)
        regions=subtract_region(regions,(x0,x1,z0,z1))
    for x0,x1,z0,z1 in regions:platforms.append(dict(x=(x0+x1)/2,z=(z0+z1)/2,w=x1-x0,d=z1-z0,y=height,thickness=.24))
    ramps.append(dict(x=rx,width=4,z0=length/2,z1=-length/2,y0=height-CIVIC_RISE,y1=height))
    ramp=box('Broad circulation ramp',(rx,0,height-CIVIC_RISE/2-.10),(4,math.hypot(length,CIVIC_RISE),.2),'steel',False)
    ramp.rotation_euler.x=math.atan2(CIVIC_RISE,length)
    for sign in [-1,1]:
        xx=rx+sign*2.1
        beam('Circulation handrail',(xx,-length/2,height-CIVIC_RISE+1.1),(xx,length/2,height+1.1),.09,'steel')
        for t in [0,.25,.5,.75,1]:
            yy=-length/2+t*length;zz=height-CIVIC_RISE+t*CIVIC_RISE
            box('Handrail support',(xx,yy,zz+.55),(.08,.08,1.1),'steel',False)
    if atrium:
        for sign in [-1,1]:
            box('Atrium edge guard',(sign*w*.20,0,height+.55),(.12,d*.44,1.1),'steel')
            box('Atrium edge guard',(0,sign*d*.22,height+.55),(w*.4,.12,1.1),'steel')
    for x in [-w/2+10,0,w/2-10]:
        for y in [-d/2+10,d/2-10]:
            box('Gallery light',(x,y,height-.29),(2.4,.6,.10),'lamp',False)
            fixtures.append(dict(kind='interior',position=[x,height-.65,-y],color='#d6eaff',intensity=150,distance=22))

for tid,name,ox,oz,gx,gz,levels in CIVIC:
    print('Building large template:',tid,flush=True)
    objects_before=set(bpy.context.scene.objects)
    counts=[len(a) for a in [colliders,platforms,ramps,slots,fixtures]]
    w,d=gx*24,gz*24;h=levels*CIVIC_RISE+.2
    shell(name,0,w,d,h,front_width=12,front_height=6)
    building=buildings[-1]
    building.update(templateId=tid,floors=levels,basements=0,floorHeight=CIVIC_RISE,gridSpan=[gx,gz],gridMeters=24)
    atrium=tid!='data_center'
    for level in range(1,levels):civic_floor(name,w,d,level,atrium)
    if atrium:
        for x in [-w*.20,w*.20]:
            for y in [-d*.22,d*.22]:box('Atrium structural column',(x,y,h/2),(.6,.6,h),'steel')
    # Readable structural bays rather than one undifferentiated warehouse box.
    for x in range(-int(w/2)+12,int(w/2),24):
        if abs(x)<7:continue
        for y in [-d/2+.5,d/2-.5]:box('Civic structural pier',(x,y,h/2),(.8,1,h),'steel')
    for level in range(levels):
        for x in [-w/2+8,w/2-8]:facade_window(name,x,-d/2,level*CIVIC_RISE+3.2,9,3.5)
        box('Civic facade floor band',(0,-d/2-.3,level*CIVIC_RISE+.3),(w,.35,.3),'cargo',False)
    box('Civic identification frame',(0,-d/2-.45,6.9),(18,.25,1.2),'cargo',False)
    label(name.upper()+' / CIVIC AUTHORITY',(0,-d/2-.60,6.6),.55)
    # The central lane stays eight metres wide and clear from front to rear.
    for y in range(-int(d/2)+8,int(d/2)-7,8):
        for x in [-4,4]:box('Evacuation route edge',(x,y,.012),(.12,3,.024),'cream-pack',False)
    for level in range(levels):
        y0=level*CIVIC_RISE
        if tid=='capitol_beacon':
            for x in [-25,-17]:
                for y in [-12,-3,6]:box('Assembly seating bank',(x,y,y0+.45),(5,1.4,.9),'cargo')
            box('Public address desk',(-21,18,y0+.6),(9,1.8,1.2),'steel')
            box('Dead civic broadcast panel',(-21,d/2-.25,y0+3),(12,.18,3),'roof',False)
        elif tid=='government_office':
            for x in [-15,12.5]:
                for y in [-11,10]:
                    box('Public service counter',(x,y,y0+.6),(5,1.2,1.2),'cargo')
                    for dx in [-1,1]:desk(x+dx,y+2,y0)
            for y in [-12,0,12]:box('Government records bank',(-w/2+.8,y,y0+1.5),(1.2,5,3),'steel')
        elif tid=='hospital':
            for x in [-26,-18,18,26]:
                for y in [-8,8]:
                    box('Treatment frame',(x,y,y0+.5),(1.7,3,.5),'steel')
                    box('Treatment mattress',(x,y,y0+.83),(1.6,2.9,.16),'cream-pack')
                    box('Medical telemetry',(x+1.5,y+1,y0+1.2),(.5,.5,1.5),'cargo')
            for x in [-13,13]:box('Medical services spine',(x,d/2-1,y0+2),(5,1,4),'cargo')
        elif tid=='transit_hub':
            if level==0:
                for x in [-22,20]:
                    for dx in [-1,1]:box('Transit guide rail',(x+dx,0,.05),(.15,d-10,.1),'steel',False)
                    box('Abandoned transit carriage',(x,0,1.5),(4,24,2.8),'cargo')
                    box('Transit carriage window strip',(x-2.04,0,2),(.04,20,1),'roof',False)
                    box('Platform canopy',(x,0,5.5),(7,30,.3),'steel')
                    for y in [-13,13]:box('Platform canopy pier',(x+3,y,2.7),(.4,.4,5.4),'steel')
            else:
                for x in [-20,-12,10]:box('Fare machine bank',(x,-d/2+10,y0+1.2),(2,1.2,2.4),'cargo')
            for y in [-12,12]:box('Passenger bench',(-9,y,y0+.45),(4,1.1,.9),'timber')
        elif tid=='data_center':
            for x in [-16,-8,8,16]:
                for y in [-20,-10,0,10,20]:
                    box('Server cabinet',(x,y,y0+1.7),(1.8,3.2,3.4),'roof')
                    for dz in [.8,1.5,2.3]:box('Unpowered server tray',(x,y-1.64,y0+dz),(1.6,.08,.3),'steel',False)
                    box('Server indicator',(x+.5,y-1.70,y0+2.9),(.12,.04,.09),'red-pack',False)
            for x in [-12,12]:box('Cooling plant cabinet',(x,d/2-2,y0+2),(4,2,4),'steel')
            box('Overhead cable bus',(0,0,y0+5.7),(2,d-4,.35),'cargo',False)
        else:
            for x in [-17,14]:
                for y in [-18,-7,8,20]:
                    box('Civic archive stack',(x,y,y0+1.5),(2,5,3),'cargo')
                    for z in [.5,1.1,1.7,2.3]:box('Archive record drawer',(x-1.04,y,y0+z),(.08,4.7,.4),'steel',False)
            for y in [-d/2+12,d/2-12]:box('Archive consultation desk',(-6,y,y0+.5),(5,1.2,1),'timber')
        # Former fire/utility infrastructure, with stripped covers and powerless displays.
        box('Stripped utility cabinet',(-w/2+.35,4,y0+2),(.5,2.5,3),'roof',False)
        for y in [3.3,4,4.7]:beam('Exposed civic riser',(-w/2+.65,y,y0+.7),(-w/2+.65,y,y0+3.2),.09,'rust')
    if tid=='capitol_beacon':
        tower_center=(h+65)/2
        box('Sealed capitol relay tower',(0,d/2-10,tower_center),(10,10,65-h),'cargo')
        for x in [-5.4,5.4]:box('Beacon vertical emitter',(x,d/2-15.2,tower_center),(.35,.3,65-h),'lamp',False)
        box('Beacon service crown',(0,d/2-10,64),(16,16,2),'steel',False)
        building['landmarkHeight']=65
    if tid=='hospital':
        for x in [-18,18]:
            box('Hospital cross upright',(x,-d/2-.3,9),(.45,.12,3),'lamp',False)
            box('Hospital cross arm',(x,-d/2-.35,9),(3,.12,.45),'lamp',False)
    # Reserve before future dressing: six caches distributed across the floor routes.
    cache(tid,'front-west',-w/2+7,d/2-7)
    cache(tid,'front-east',w/2-12,d/2-7)
    cache(tid,'rear-stores',-w/2+7,-d/2+7)
    cache(tid,'upper-west',-w/2+7,d/2-7,CIVIC_RISE)
    cache(tid,'upper-east',w/2-12,d/2-7,CIVIC_RISE,table='technical')
    cache(tid,'top-records',-w/2+7,-d/2+7,(levels-1)*CIVIC_RISE,table='technical')
    cache(tid,'control',-6,-d/2+7,kind='special',chance=.5)
    if tid!='data_center':cache(tid,'recovery',-w/2+7,0,kind='respawn',chance=.8 if tid=='hospital' else .5)
    if tid=='hospital':cache(tid,'upper-recovery',-w/2+7,0,CIVIC_RISE,kind='respawn',chance=.6)
    # Authored fixture grid keeps the scale readable while the runtime uses its fixed light pool.
    for x in range(-int(w/2)+12,int(w/2),24):
        for y in range(-int(d/2)+12,int(d/2),24):
            box('Civic ceiling diffuser',(x,y,h-.07),(3,1.2,.12),'lamp',False)
            fixtures.append(dict(kind='interior',position=[x,h-.5,-y],color='#c8e9f1',intensity=240,distance=30))
    owned=list(set(bpy.context.scene.objects)-objects_before)
    record=copy.deepcopy(dict(id=tid,name=name,bounds=[w,building.get('landmarkHeight',h),d],roofHeight=h,spawn=building['spawn'],floors=levels,basements=0,floorHeight=CIVIC_RISE,gridSpan=[gx,gz],gridMeters=24,colliders=colliders[counts[0]:],platforms=platforms[counts[1]:],ramps=ramps[counts[2]:],slots=slots[counts[3]:],fixtures=fixtures[counts[4]:]))
    template_objects[tid]=owned;template_records[tid]=record
    for obj in owned:obj.location.x+=ox;obj.location.y-=oz
    for c in colliders[counts[0]:]:c['x']+=ox;c['z']+=oz
    for p in platforms[counts[1]:]:p['x']+=ox;p['z']+=oz
    for r in ramps[counts[2]:]:r['x']+=ox;r['z0']+=oz;r['z1']+=oz
    for s in slots[counts[3]:]:
        for key in ['position','approach']:s[key][0]+=ox;s[key][2]+=oz
    for f in fixtures[counts[4]:]:f['position'][0]+=ox;f['position'][2]+=oz
    building['x']=ox;building['z']=oz;building['spawn'][0]+=ox;building['spawn'][2]+=oz
    print('Finished large template:',tid,flush=True)
