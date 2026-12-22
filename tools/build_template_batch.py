"""Batch 02; executed in the trusted Blender builder's authoring namespace."""

BATCH=[
    ('safehouse','Safehouse',-40,34,14,16,2),
    ('garage','Garage',-12,34,18,16,1),
    ('workshop','Workshop',18,34,16,14,1),
    ('rowhouse','Rowhouse',48,34,12,16,2),
    ('grocery','Grocery',-40,68,22,18,1),
    ('community_center','Community center',-12,68,22,20,2),
    ('lowrise_apartment','Low-rise apartment',18,68,18,18,3),
    ('industrial_office','Industrial office',48,68,18,16,2),
]

glass=bpy.data.materials.new('weathered glazing');glass.use_nodes=True
glass_bs=glass.node_tree.nodes.get('Principled BSDF')
glass_bs.inputs['Base Color'].default_value=(.23,.38,.42,1)
glass_bs.inputs['Alpha'].default_value=.30;glass_bs.inputs['Roughness'].default_value=.28
glass.diffuse_color=(.23,.38,.42,.30)
materials['glazing']=glass

def facade_window(name,x,y,z,width,height,boarded=False):
    substrate=bpy.data.objects.get(name+' south')
    cut=box('Window cutter',(x,y,z),(width,.8,height),solid=False)
    mod=substrate.modifiers.new('True window aperture','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cut
    bpy.context.view_layer.objects.active=substrate;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cut,do_unlink=True)
    # Glazing is a real barrier, matching the retained wall collision at windows.
    pane=box('Fixed window glazing',(x,y,z),(width,.035,height),'steel',False);pane.data.materials.clear();pane.data.materials.append(glass)
    for sign in [-1,1]:
        box('Window jamb',(x+sign*(width/2+.035),y-.15,z),(.07,.12,height+.18),'steel',False)
        box('Window sill or lintel',(x,y-.15,z+sign*(height/2+.035)),(width+.14,.18,.07),'steel',False)
    box('Window mullion',(x,y-.08,z),(.05,.08,height),'steel',False)
    if boarded:
        for offset in [-.35,0,.35]:box('Salvaged window board',(x,y-.23,z+offset),(width+.15,.10,.16),'timber',False)

def upper_floor(name,w,d,level,stair_x,gallery=False):
    height=level*5.6
    depth=5 if gallery else d-.3
    cy=d/2-depth/2 if gallery else 0
    slab=box(name+' upper slab',(0,cy,height-.1),(w-.3,depth,.2),'steel',False)
    length=d-4
    cutter=box('Upper access cutter',(stair_x,0,height-.1),(2.5,length,.8),solid=False)
    mod=slab.modifiers.new('Access aperture','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter
    bpy.context.view_layer.objects.active=slab;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cutter,do_unlink=True)
    # Export the same rectangular floor minus its access aperture as support regions.
    x0,x1=-(w-.3)/2,(w-.3)/2;z0,z1=-cy-depth/2,-cy+depth/2
    a,b=stair_x-1.25,stair_x+1.25;c,e=-length/2,length/2
    for left,right,front,back in [(x0,a,z0,z1),(b,x1,z0,z1),(a,b,z0,min(c,z1)),(a,b,max(e,z0),z1)]:
        left=max(left,x0);right=min(right,x1)
        if right>left and back>front:platforms.append(dict(x=(left+right)/2,z=(front+back)/2,w=right-left,d=back-front,y=height))
    ramps.append(dict(x=stair_x,width=2.1,z0=length/2,z1=-length/2,y0=height-5.6,y1=height))
    ramp=box(name+' access ramp',(stair_x,0,height-2.88),(2.1,math.hypot(length,5.6),.16),'steel',False)
    ramp.rotation_euler.x=math.atan2(5.6,length)
    for sign in [-1,1]:
        beam('Access handrail',(stair_x+sign*1.04,-length/2,height-4.6),(stair_x+sign*1.04,length/2,height+1),.07,'steel')
        collider((stair_x+sign*1.18,0,height-2.8),(.12,length,5.6*level+5))
        colliders[-1]['walkingGuard']=True
    if gallery:
        box('Assembly balcony guard',(-2.1,d/2-depth, height+.55),(w-7,.12,1.1),'steel')
    else:
        # The void is protected from side entry on each level by the access guards.
        for y in [-2,2]:
            box('Lower floor light',(0,y,height-.18),(1.3,.4,.08),'lamp',False)
            fixtures.append(dict(kind='interior',position=[0,height-.4,-y],color='#fff0ce',intensity=65,distance=12))

def cache(tid,id,x,z,y=0,kind='loot',chance=1,table='supplies',approach=None):
    reserve(tid+'-'+id,tid,kind,[x,y,z],[2.2,2.7,2.2] if kind=='respawn' else [1.6,2.2,1.6] if kind=='special' else [1.2,1.4,1.2],chance,table,approach)

def bed(x,y,z=0):
    box('Bed frame',(x,y,z+.35),(1.5,2,.3),'timber')
    box('Mattress',(x,y,z+.57),(1.45,1.95,.14),'cream-pack')
    box('Bed head',(x,y+.98,z+.8),(1.55,.08,.75),'cargo')

def desk(x,y,z=0):
    box('Desk cabinet',(x,y,z+.4),(1.6,.75,.8),'cargo')
    box('Obsolete workstation',(x,y+.15,z+1.05),(.65,.18,.45),'roof')

for tid,name,origin_x,origin_z,w,d,levels in BATCH:
    print('Building template:',tid,flush=True)
    old_objects=set(bpy.context.scene.objects)
    counts=[len(a) for a in [colliders,platforms,ramps,slots,fixtures]]
    tall=tid in ['garage','workshop','grocery','community_center']
    h=11.4 if levels==2 else 17.0 if levels==3 else 6.5 if tall else 5.6
    front=10 if tid=='garage' else 4.8 if tid=='workshop' else 4 if tid in ['grocery','community_center'] else 2.4
    shell(name,0,w,d,h,mat='steel' if tid in ['garage','workshop'] else 'cladding',floor='concrete' if tid in ['garage','workshop'] else 'tile',front_width=front,front_height=4.8)
    b=buildings[-1];b.update(templateId=tid,floors=levels,basements=0)
    stair_x=w/2-1.6
    for level in range(1,levels):upper_floor(name,w,d,level,stair_x,tid=='community_center')
    box(name+' sign backing',(0,-d/2-.3,5.15),(min(w-1,8),.12,.40),'cargo',False)
    label(name.upper()+' / CIVIC 08',(0,-d/2-.38,5.05),.25)
    for level in range(1,levels):
        box('Facade floor ribbon',(0,-d/2-.2,level*5.6),(w+.3,.22,.18),'cargo',False)
    if tid in ['garage','workshop']:
        for x in [-w/2+2,w/2-2]:facade_window(name,x,-d/2,4.35,2,1)
    elif tid=='grocery':
        for x in [-7,7]:facade_window(name,x,-d/2,1.8,5.6,1.5)
    elif tid=='community_center':
        for x in [-7,7]:facade_window(name,x,-d/2,2.2,3,2)
    elif tid=='industrial_office':
        for level in range(levels):
            for x in [-5,5]:facade_window(name,x,-d/2,level*5.6+1.6,4.4,2.1)
        for x in [-7.4,-2.6,2.6,7.4]:
            box('Office curtain-wall fin',(x,-d/2-.35,h/2),(.18,.48,h),'cargo',False)
        box('Office cantilever crown',(0,-d/2-.4,h+.55),(w+1,1.2,.35),'steel',False)
        box('Disconnected civic billboard',(-w/2-.3,-2,4),(.28,3,1.5),'roof',False)
        for y in [-3,0,3]:box('Office exposed data trunk',(-w/2-.21,y,h/2),(.12,.12,h),'cargo',False)
    else:
        for level in range(levels):
            for x in [-w/2+2.2,w/2-2.2]:facade_window(name,x,-d/2,level*5.6+1.6,1.7,1.3,tid=='safehouse' and level==0)

    if tid=='safehouse':
        for x in [-4,-2]:
            bed(x,2);bed(x,2,1.6)
        box('Ration kitchen',(-4.6,-3,.5),(2.5,.8,1),'cargo')
        for x in [-5.5,-4.5]:box('Shelter battery bank',(x,5,1),(.7,.8,2),'steel')
        for x in [-2,2]:box('Salvaged entry barricade',(x,-6.2,.6),(1.5,.5,1.2),'timber')
        desk(-3,4,5.6)
        beam('Shelter antenna mast',(-4,3,h),(-4,3,h+2),.12,'steel')
        beam('Shelter antenna crossbar',(-5,3,h+1.6),(-3,3,h+1.6),.08,'steel')
        cache(tid,'kitchen',-2.8,4.6,approach=[-2.8,0,3.1])
        cache(tid,'stores',-2.8,-5)
        cache(tid,'radio',-.5,-5,5.6,table='technical')
        cache(tid,'recovery',1,1.5,kind='respawn',chance=.65)
        cache(tid,'communications',-4,-2,5.6,kind='special',chance=.35)
    elif tid=='garage':
        # Center pier divides the oversized aperture into two physical service bays.
        box('Garage bay pier',(0,-d/2,1.9),(.3,.35,3.8),'rust')
        b['spawn'][0]=-2.5
        for x in [-4.2,-1.8]:box('Hydraulic lift stanchion',(x,0,1.5),(.25,.35,3),'hazard')
        box('Raised vehicle chassis',(-3,0,1.25),(1.8,3.6,.35),'cargo')
        box('Vehicle cabin',(-3,.4,1.85),(1.65,1.7,.9),'steel')
        box('Vehicle windshield',(-3,-.48,1.95),(1.4,.05,.55),'roof',False)
        for x in [-4,-2]:
            for y in [-1.2,1.2]:
                bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=.35,depth=.22,location=(x,y,1.05),rotation=(0,math.pi/2,0))
                bpy.context.object.name='Utility vehicle tire';bpy.context.object.data.materials.append(materials['roof'])
        box('Vehicle service control',(5,2,1),(.7,.5,2),'cargo')
        box('Mechanic tool bench',(-6,5,.5),(3,.85,1),'steel')
        cache(tid,'tools',-6,2,table='industrial')
        cache(tid,'parts',-3,-5.5,table='industrial')
        cache(tid,'charging',5,-4,table='technical',approach=[3.5,0,-4])
        cache(tid,'diagnostics',5,5,kind='special',chance=.35)
    elif tid=='workshop':
        for x in [-5,4]:box('Heavy repair bench',(x,2,.5),(2.8,1,1),'steel')
        box('Lathe bed',(-5,2,1.15),(2.2,.65,.35),'rust')
        for x in [-5.8,-4.2]:box('Lathe headstock',(x,2,1.5),(.35,.65,.5),'steel')
        beam('Lathe work spindle',(-5.6,2,1.5),(-4.4,2,1.5),.13,'steel')
        box('Robot repair pedestal',(4,2,1.3),(.6,.6,.6),'cargo')
        beam('Seized robot upper arm',(4,2,1.5),(4,2,2.7),.22,'rust')
        beam('Seized robot forearm',(4,2,2.7),(3,1.4,2.2),.18,'steel')
        box('Tool pegboard',(-7.8,2,1.9),(.1,3,1.3),'cargo',False)
        for y in [1,2,3]:box('Hung tool',(-7.65,y,1.9),(.12,.12,.7),'steel',False)
        cache(tid,'bench',-5,.5,table='industrial');cache(tid,'spares',4,.5,table='industrial');cache(tid,'cabinet',-3,-5,table='technical')
        cache(tid,'machine-control',4,5,kind='special',chance=.35,approach=[2.5,0,5])
    elif tid=='rowhouse':
        box('Living sofa',(-3,-3,.45),(1,2.3,.9),'timber')
        box('Ration kitchen',(-3,4,.5),(2.6,.8,1),'cargo')
        bed(-2,3,5.6);desk(-3,-3,5.6)
        for x in [-5.9,5.9]:box('Party wall buttress',(x,0,h/2),(.2,d,h),'paint',False)
        cache(tid,'pantry',-2,0);cache(tid,'bedroom',-3,0,5.6);cache(tid,'cupboard',0,-5,5.6)
        cache(tid,'ration-terminal',0,-5,kind='special',chance=.35)
    elif tid=='grocery':
        for x in [-7,-3,1,5]:rack(x,0,6)
        for x in [-8,-5,4]:
            box('Cold case',(x,7,1.15),(2.4,.9,2.3),'cargo')
            box('Dark refrigerator doors',(x,6.5,1.2),(2.1,.05,1.8),'roof',False)
            box('Cold case light',(x,6.45,2.15),(2.1,.06,.06),'lamp',False)
        for x in [-7,-3,3]:box('Checkout bank',(x,-5,.6),(1.3,1.8,1.2),'cargo')
        cache(tid,'receiving',-7,-5);cache(tid,'cold-chain',1,-7);cache(tid,'checkout',6,5)
        cache(tid,'refrigeration',8,-6,kind='special',chance=.35)
    elif tid=='community_center':
        box('Assembly stage',(0,7,.18),(10,3,.36),'timber')
        box('Public information display',(-6,9.75,2.2),(4.8,.12,2),'cargo',False)
        label('CIVIC ASSEMBLY / RATIONS',(-6,9.65,2),.22)
        for x in [-5,4]:
            for y in [-4,0,3]:box('Assembly bench',(x,y,.4),(3,.7,.8),'timber')
        box('Aid kitchen',(-8,7,.5),(2.5,1,1),'steel')
        cache(tid,'aid',-8,-5);cache(tid,'kitchen',-6,-7);cache(tid,'balcony',-5,-8,5.6,approach=[-5,5.6,-6.7])
        cache(tid,'recovery',7,1,kind='respawn',chance=.55)
        cache(tid,'public-terminal',7,-7,kind='special',chance=.35)
    elif tid=='lowrise_apartment':
        for y in [0,5.6,11.2]:
            # Two open homes flank the shared circulation rather than tiny closets.
            for x in [-2,2]:
                first=len(colliders);partition=wall('Apartment entry partition',x,0,.15,12,5.3,'y',2.4,'paint')
                partition.location.z+=y
                for c in colliders[first:]:c['yMin']+=y;c['yMax']+=y
            bed(-5,3,y);box('Apartment kitchenette',(-5,-3,y+.5),(2.2,.75,1),'cargo')
            bed(4,3,y);box('Resident desk',(4,-3,y+.4),(1.7,.7,.8),'timber')
        for x in [-5,-4,-3]:box('Lobby mailbox',(x,-7.5,1.1),(.65,.4,.8),'steel')
        cache(tid,'lobby',-5,5.5,approach=[-3.5,0,5.5]);cache(tid,'home-2',-5,0,5.6);cache(tid,'home-3',4,0,11.2)
        cache(tid,'utility',4,5.5,kind='special',chance=.35)
    elif tid=='industrial_office':
        for z in [0,5.6]:
            for x in [-5,-1,3]:
                for y in [-2,3]:desk(x,y,z)
        for y in [-3,0,3]:box('Records cabinet',(-7.8,y,1),(.75,1.5,2),'cargo')
        for z in [0,5.6]:
            display_x=-4.5 if z==0 else 0
            box('Operations display frame',(display_x,7.72,z+1.9),(3.8,.18,1.8),'steel',False)
            box('Dead dispatch display',(display_x,7.60,z+1.9),(3.5,.04,1.45),'roof',False)
            for x in [-7.6,7.6]:box('Office cable raceway',(x,1,z+2.8),(.12,12,.16),'cargo',False)
        for y in [-3,3]:beam('Roof communications aerial',(-5,y,h),(-5,y,h+1.4),.12,'steel')
        cache(tid,'records',-5,5.5);cache(tid,'dispatch',-1,-5,approach=[-2.5,0,-5]);cache(tid,'control',-4,0,5.6,table='technical',approach=[-2.5,5.6,0])
        cache(tid,'communications',3,-5,5.6,kind='special',chance=.35,approach=[1.5,5.6,-5])

    # Translate the authored template and all gameplay evidence together.
    print('Finished template:',tid,flush=True)
    template_objects[tid]=list(set(bpy.context.scene.objects)-old_objects)
    template_records[tid]=copy.deepcopy(dict(id=tid,name=name,bounds=[w,h,d],spawn=b['spawn'],floors=levels,basements=0,colliders=colliders[counts[0]:],platforms=platforms[counts[1]:],ramps=ramps[counts[2]:],slots=slots[counts[3]:],fixtures=fixtures[counts[4]:]))
    for o in template_objects[tid]:o.location.x+=origin_x;o.location.y-=origin_z
    for c in colliders[counts[0]:]:c['x']+=origin_x;c['z']+=origin_z
    for p in platforms[counts[1]:]:p['x']+=origin_x;p['z']+=origin_z
    for r in ramps[counts[2]:]:r['x']+=origin_x;r['z0']+=origin_z;r['z1']+=origin_z
    for s in slots[counts[3]:]:
        for key in ['position','approach']:s[key][0]+=origin_x;s[key][2]+=origin_z
    for f in fixtures[counts[4]:]:f['position'][0]+=origin_x;f['position'][2]+=origin_z
    b['x']=origin_x;b['z']=origin_z;b['spawn'][0]+=origin_x;b['spawn'][2]+=origin_z
