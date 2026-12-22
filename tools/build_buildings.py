"""Build original survival building archetypes and shared runtime collision data."""
import bpy, json, random, math, copy
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'public/assets/floorfall-buildings'
OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
bpy.context.scene.unit_settings.system='METRIC'
random.seed(42)
materials={}
for name,color in {'cladding':(.62,.68,.70),'paint':(.46,.56,.59),'timber':(.38,.31,.23),'steel':(.43,.52,.59),'tile':(.48,.54,.56),'roof':(.25,.32,.38),'red-pack':(.65,.25,.16),'blue-pack':(.20,.45,.68),'cream-pack':(.77,.72,.54),'lamp':(.63,.85,.91),'concrete':(.43,.46,.48),'hazard':(.80,.60,.15),'rust':(.36,.22,.15),'cargo':(.22,.36,.40)}.items():
    im=bpy.data.images.new(name+' 128px',width=128,height=128)
    pixels=[]
    for py in range(128):
        for px in range(128):
            x,y=px/2,py/2
            grain=random.uniform(.96,1.03)
            if name in ['cladding','paint']:
                grain*=.35 if x<.5 or y<.5 else .72 if x<1.5 or y<1.5 else 1
                if 3<x<4 and (3<y<4 or 60<y<61):grain=.25
                if y>48 and (int(x*3)+int(y))%41<3:grain*=.75
            if name=='tile' and (x<.4 or y<.4): grain=.55
            if name=='timber': grain*=.72+.28*((x+int(3*math.sin(y/9)))%12)/12
            if name in ['steel','roof']: grain*=.65 if x%16<2 else 1
            if name=='paint' and y<17: grain*=.60
            if name=='hazard' and (x+y)%24<10: grain=.15
            if name=='cargo' and (x%24<2 or y%24<2): grain=.45
            if name=='concrete' and (x+y*3)%47<2: grain=.65
            if name.endswith('-pack') and 20<y<40: grain=1.25
            pixels.extend([min(1,c*grain) for c in color]+[1])
    im.pixels=pixels; im.pack()
    m=bpy.data.materials.new(name);m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.95
    if name=='lamp':
        bs.inputs['Emission Color'].default_value=(*color,1)
        bs.inputs['Emission Strength'].default_value=2
    tex=m.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im;tex.interpolation='Closest'
    m.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color']); materials[name]=m

colliders=[];buildings=[];fixtures=[];slots=[];ramps=[];platforms=[]
template_objects={};template_records={}
def box(name,loc,size,mat='paint',solid=True):
    # Direct mesh creation avoids a full scene update for every repeated cabinet/panel.
    w,d,h=[v/2 for v in size]
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata([(-w,-d,-h),(w,-d,-h),(w,d,-h),(-w,d,-h),(-w,-d,h),(w,-d,h),(w,d,h),(-w,d,h)],[],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    mesh.update();mesh.uv_layers.new()
    o=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(o);o.location=loc
    o.data.materials.append(materials[mat])
    # World-scaled face projections keep panel and floor sizes consistent.
    uv=o.data.uv_layers.active
    for poly in o.data.polygons:
        axis=max(range(3),key=lambda a:abs(poly.normal[a]))
        axes=[a for a in range(3) if a!=axis]
        for loop in poly.loop_indices:
            v=o.data.vertices[o.data.loops[loop].vertex_index].co
            scale=1/2 if mat in ['cladding','tile','timber','steel','roof','paint','concrete','hazard','rust','cargo'] else 1/max(size)
            uv.data[loop].uv=(v[axes[0]]*scale,v[axes[1]]*scale)
    if solid: collider(loc,size)
    return o
def collider(loc,size):
    # Blender Z-up -> glTF Y-up, with Blender Y becoming negative Z.
    x,y,z=loc;w,d,h=size
    colliders.append(dict(x=x,z=-y,w=w,d=d,yMin=z-h/2,yMax=z+h/2))
def wall(name,x,y,w,d,h,axis,door=None,mat='cladding',door_height=4.8):
    o=box(name,(x,y,h/2),(w,d,h),mat,False)
    if door is None:collider((x,y,h/2),(w,d,h));return
    opening=door
    cut=box('Boolean cutter',(x,y,door_height/2),(opening,.8,door_height) if axis=='x' else (.8,opening,door_height),solid=False)
    mod=o.modifiers.new('True doorway','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cut
    bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cut,do_unlink=True)
    length=w if axis=='x' else d;side=(length-opening)/2
    for sign in [-1,1]:
        offset=sign*(opening/2+side/2)
        collider((x+(offset if axis=='x' else 0),y+(offset if axis=='y' else 0),h/2),(side if axis=='x' else w,side if axis=='y' else d,h))
    collider((x,y,(door_height+h)/2),(opening if axis=='x' else w,opening if axis=='y' else d,h-door_height))
    return o
def shell(name,cx,w,d,h,mat='cladding',floor='tile',front_width=2.4,front_height=4.8,ceiling=True):
    buildings.append(dict(name=name,x=cx,z=0,width=w,depth=d,height=h,entranceWidth=front_width,entranceHeight=front_height,spawn=[cx,1.7,d/2+3]))
    box(name+' floor',(cx,0,-.12),(w+.3,d+.3,.24),floor,False)
    if ceiling:box(name+' ceiling',(cx,0,h+.12),(w+.5,d+.5,.24),'roof')
    wall(name+' south',cx,-d/2,w,.25,h,'x',front_width,mat,front_height)
    wall(name+' north',cx,d/2,w,.25,h,'x',2.4,mat)
    wall(name+' west',cx-w/2,0,.25,d,h,'y',mat=mat)
    wall(name+' east',cx+w/2,0,.25,d,h,'y',mat=mat)
    # Civic retrofit kit: panel framing, service crown, salvaged repairs and dead signage.
    for xx in [cx-w/2,cx+w/2]:
        box('Facade structural spine',(xx,-d/2-.20,h/2),(.32,.35,h),'cargo',False)
        for yy in [-d/2+1,d/2-1]:
            box('Exposed facade channel',(xx+(.16 if xx>cx else -.16),yy,h/2),(.12,.16,h),'roof',False)
    if ceiling:
        for yy in [-d/2,d/2]:box('Roof service parapet',(cx,yy,h+.38),(w+.5,.32,.55),'cargo',False)
        box('Roof air processor',(cx-w/4,0,h+.55),(2.4,2,1),'steel',False)
        for yy in [-.6,0,.6]:box('Air processor louvre',(cx-w/4,yy,h+1.06),(2,.14,.05),'roof',False)
    box('Recessed entry hood',(cx,-d/2-.7,front_height+.25),(front_width+1.3,1.5,.25),'cargo',False)
    box('Entry status strip',(cx,-d/2-1.46,front_height+.24),(front_width*.65,.04,.05),'lamp',False)
    # A stripped service panel exposes the dark substrate and conduit, away from doors.
    sx=cx-w/2-.145
    box('Stripped cladding recess',(sx,1,1.65),(.035,2.3,1.9),'roof',False)
    for yy in [.2,1.2,1.8]:box('Exposed service riser',(sx-.04,yy,1.65),(.08,.08,1.8),'rust',False)
    repair=box('Salvaged cladding repair',(sx-.09,2.8,1.25),(.08,1.25,1.5),'steel',False);repair.rotation_euler.x=.08
    for yy in [-d/2+2,d/2-2]:
        box('Side service belt',(cx+w/2+.15,yy,2.7),(.12,1.6,.18),'cargo',False)

shell('Ranch house',-22,12,10,5.6)
# Living/kitchen circulation loop; sleeping rooms reached through broad apertures.
wall('Bedroom divider',-22,1,12,.18,5.6,'x',4,'paint')
box('Kitchen counter',(-17.2,-3.8,.48),(2.1,.8,.96),'paint')
box('Living sofa',(-26,-2.5,.42),(1,2.4,.84),'timber')
for x in [-25,-19]:
    box('Bed base',(x,3,.28),(1.6,2,.56),'timber')
    box('Mattress',(x,3,.64),(1.6,2,.16),'tile')
box('Porch',(-22,-6,-.1),(4,2,.2),'timber',False)
def rack(x,y,length=4,height=1.45,stock=True):
    collider((x,y,height/2),(.9,length,height))
    for end in [-1,1]:
        box('Rack upright',(x,y+end*(length/2-.05),height/2),(.08,.1,height),'steel',False)
    for z in [.12,.55,.98,1.4]:
        box('Open shelf deck',(x,y,z),(.9,length,.065),'steel',False)
        if stock and z<1.4:
            for i in range(int(length/.6)):
                box('Shelf goods',(x,y-length/2+.35+i*.6,z+.18),(.52,.35,.28),['red-pack','blue-pack','cream-pack'][i%3],False)

shell('Corner shop',0,16,16,5.6)
wall('Stockroom divider',0,4,16,.2,5.6,'x',3.2,'paint')
box('Checkout',(6,-4,.55),(1,3,1.1),'timber')
box('Checkout top',(6,-4,1.14),(1.15,3.1,.08),'cream-pack')
for x in [-4,0,4]:rack(x,-1)
for x in [-6,6]:rack(x,6,2,stock=False)
box('Shop fascia',(0,-8.17,5.15),(7,.12,.45),'red-pack',False)
shell('Warehouse',24,18,14,11.4,mat='steel',floor='concrete',front_width=5.6,front_height=4.8,ceiling=False)
from mathutils import Vector

def beam(name,a,b,thickness=.16,mat='rust'):
    a,b=Vector(a),Vector(b)
    o=box(name,(a+b)/2,(thickness,thickness,(b-a).length),mat,False)
    o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()

# Gabled metal roof, with sealed end triangles and visible steel trusses.
for sign in [-1,1]:
    panel=box('Pitched warehouse roof',(24+sign*4.6,0,7.9),(9.4,14.6,.18),'roof',False)
    panel.rotation_euler.y=sign*math.atan2(1.8,9)
for yy in [-7,7]:
    verts=[(15,yy-.13,7),(33,yy-.13,7),(24,yy-.13,8.8),(15,yy+.13,7),(33,yy+.13,7),(24,yy+.13,8.8)]
    mesh=bpy.data.meshes.new('Gable substrate');mesh.from_pydata(verts,[],[(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)]);mesh.update()
    o=bpy.data.objects.new('Warehouse sealed gable',mesh);bpy.context.collection.objects.link(o);mesh.materials.append(materials['steel'])
    mesh.uv_layers.new()
    for loop in mesh.loops:
        v=mesh.vertices[loop.vertex_index].co;mesh.uv_layers.active.data[loop.index].uv=(v.x/2,v.z/2)
for yy in [-5,0,5]:
    beam('Truss lower chord',(15.2,yy,6.65),(32.8,yy,6.65))
    beam('Truss left rafter',(15.2,yy,6.65),(24,yy,8.55))
    beam('Truss right rafter',(24,yy,8.55),(32.8,yy,6.65))
    for x in [18,21,24,27,30]:
        beam('Truss web',(x,yy,6.65),(24+(x-24)*.65,yy,8.55-abs(x-24)*.14),.10)
beam('Ridge light support',(24,-7,8.65),(24,7,8.65),.15,'steel')

def label(text,loc,size=.45):
    bpy.ops.object.text_add(location=loc,rotation=(math.pi/2,0,0))
    o=bpy.context.object;o.name=text;o.data.body=text;o.data.align_x='CENTER';o.data.size=size;o.data.extrude=.004
    o.data.materials.append(materials['cream-pack'])
    bpy.ops.object.convert(target='MESH')

for o in list(bpy.context.scene.objects):
    if o.name.startswith(('Pitched warehouse roof','Warehouse sealed gable','Truss ','Ridge light support')):o.location.z+=4.4

box('Depot identification backing',(24,-7.18,6.1),(7,.12,.8),'cargo',False)
label('CIVIC FREIGHT / DEPOT 04',(24,-7.26,5.95),.38)
label('RECEIVING',(29.7,-7.16,3.4),.38)

# Grade-level freight receiving: wide powered shutter, bumpers and truck apron.
box('Freight apron',(24,-10,-.10),(12,6,.20),'concrete',False)
for x in [20.95,27.05]:
    box('Loading jamb',(x,-7.2,2.45),(.22,.35,4.9),'rust')
    box('Impact guard',(x,-7.42,.55),(.30,.20,1.1),'hazard')
box('Rolled shutter housing',(24,-7.3,5.1),(6.3,.65,.6),'steel',False)
box('Raised shutter slats',(24,-7.18,4.6),(5.5,.18,.3),'steel',False)
for x in [20,28]:box('Truck guidance stripe',(x,-10,.006),(.10,5,.012),'hazard',False)
for y in [-6,-3,0,3,6]:box('Freight lane marking',(24,y,.008),(.12,1.4,.016),'cream-pack',False)

# Failed cargo scanner: an oversized portal with an empty cargo lane underneath.
for x in [21,27]:box('Scanner portal upright',(x,-4.5,2.2),(.35,.4,4.4),'cargo')
box('Scanner portal bridge',(24,-4.5,4.35),(6.35,.4,.3),'cargo',False)
box('Scanner damaged status panel',(27,-4.76,1.65),(.22,.08,.38),'red-pack',False)
box('Scanner sensor strip',(21.22,-4.5,2),(.05,.25,1.2),'lamp',False)
# Warehouse stock is palletized freight, not grocery products.
for x in [17,20.5]:
    collider((x,1,2.3),(1.5,6,4.6))
    for y in [-1.9,3.9]:
        for xx in [x-.7,x+.7]:box('Pallet rack upright',(xx,y,2.3),(.12,.12,4.6),'rust',False)
    for z in [.18,2.25,4.3]:
        box('Freight rack beam',(x,1,z),(1.5,6,.16),'hazard',False)
        if z<4:
            for y in [-1,1.4,3.4]:
                box('Freight pallet',(x,y,z+.14),(1.35,1.5,.14),'timber',False)
                box('Sealed cargo container',(x,y,z+.83),(1.2,1.3,1.2),'cargo',False)
                box('Container locking band',(x,y,z+1.12),(1.23,.12,.16),'steel',False)
box('Abandoned cargo crate',(16.8,-5.3,.7),(1.8,2,1.4),'cargo')

# Warehouse template: upper maintenance gallery and below-grade service room.
# The two inclined access lanes are deliberately industrial ramps, not ladders.
warehouse=buildings[-1]
warehouse.update(templateId='small_warehouse',floors=2,basements=1)
for b,tid in zip(buildings[:2],['detached_house','corner_store']):b.update(templateId=tid,floors=1,basements=0)
floor=bpy.data.objects.get('Warehouse floor')
cut=box('Basement access cutter',(31.5,-.5,-.12),(2.5,10,.8),solid=False)
mod=floor.modifiers.new('Basement ramp opening','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cut
bpy.context.view_layer.objects.active=floor;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cut,do_unlink=True)
box('Basement floor',(24,0,-5.72),(18,14,.24),'concrete',False)
platforms.append(dict(x=24,z=0,w=18,d=14,y=-5.6))
for x in [15,33]:box('Basement retaining wall',(x,0,-2.8),(.3,14,5.6),'concrete')
for y in [-7,7]:box('Basement retaining wall',(24,y,-2.8),(18,.3,5.6),'concrete')
box('Upper dispatch gallery',(24,5.7,5.5),(17.5,2.6,.2),'steel',False)
platforms.append(dict(x=24,z=-5.7,w=17.5,d=2.6,y=5.6))
box('Upper dispatch console',(27.2,6.1,6.15),(1.1,.65,1.1),'cargo')
for x,y0,y1 in [(28.7,0,5.6),(31.5,0,-5.6)]:
    ramps.append(dict(x=x,width=2.2,z0=5.5,z1=-4.5,y0=y0,y1=y1))
    slope=box('Freight maintenance ramp',(x,-.5,(y0+y1)/2-.08),(2.2,math.hypot(10,y1-y0),.16),'steel',False)
    slope.rotation_euler.x=math.atan2(y1-y0,10)
    for side in [-1,1]:
        for yy in [-5,-2,1,4]:
            z=y0+(yy+5.5)/10*(y1-y0)
            box('Access handrail post',(x+side*1.08,yy,z+.5),(.07,.07,1),'hazard',False)
        beam('Access handrail',(x+side*1.08,-5.5,y0+1),(x+side*1.08,4.5,y1+1),.08,'steel')
        # Tall logical side guards prevent sideways entry or falls from ramps.
        collider((x+side*1.2,-.5,1),(.12,10,10))
        colliders[-1]['walkingGuard']=True
for x in [19.5,31.8]:
    box('Gallery guard rail',(x,4.43,6.2),(7 if x<24 else 1.9,.12,1.2),'steel')
for x in [17,21]:box('Basement power cabinet',(x,5.8,-4.6),(1.5,.8,2),'cargo')
box('Basement work light',(24,1,-.35),(1.3,.4,.08),'lamp',False)
# Ambient light reaches the service room; this additional fixture shares its manifest.
fixtures.append(dict(kind='interior',position=[24,-.65,-1],color='#b3dce7',intensity=65,distance=12))

def reserve(id,building,kind,position,size,chance=1,table='supplies',approach=None):
    slots.append(dict(id=id,buildingId=building,kind=kind,position=position,reservedSize=size,spawnChance=chance,lootTable=table,approach=approach or [position[0],position[1],position[2]+1.5]))

reserve('house-kitchen','detached_house','loot',[-17.2,0,2.3],[1.2,1.4,1.2],approach=[-17.2,0,1])
reserve('shop-stockroom','corner_store','loot',[-3,0,-6],[1.2,1.4,1.2],table='supplies')
reserve('warehouse-receiving','small_warehouse','loot',[25.7,0,1],[1.2,1.4,1.2],table='industrial')
reserve('warehouse-gallery','small_warehouse','loot',[18,5.6,-5.8],[1.2,1.4,1.2],table='technical',approach=[18,5.6,-4.8])
reserve('warehouse-basement','small_warehouse','loot',[19,-5.6,-3],[1.2,1.4,1.2],table='technical')
reserve('warehouse-respawn','small_warehouse','respawn',[26,-5.6,3],[2.2,2.7,2.2],.5,approach=[26,-5.6,4.8])
reserve('warehouse-special','small_warehouse','special',[18,-5.6,3],[1.6,2.2,1.6],.35)

# Template 02: neighborhood clinic, with open triage and a pharmacy gallery.
before_objects=set(bpy.context.scene.objects);before_colliders=len(colliders)
shell('Clinic',0,14,12,11.4,mat='paint',front_width=3.2)
clinic=buildings[-1];clinic.update(templateId='clinic',floors=2,basements=0,z=-24,spawn=[0,1.7,-15])
box('Clinic reception',(-4,-3,.55),(3,.85,1.1),'cargo')
for x in [-4,0]:
    for y in [0,3]:
        box('Treatment bed frame',(x,y,.42),(1.4,2,.20),'steel')
        box('Treatment mattress',(x,y,.60),(1.35,1.95,.16),'cream-pack')
        box('Bed headboard',(x,y+.95,1.0),(1.45,.1,.8),'cargo')
        box('Medical monitor',(x-.9,y+.6,1.1),(.35,.35,.5),'cargo')
    box('Treatment privacy screen',(x+1.2,1.7,1.1),(.08,3,2.2),'paint')
box('Pharmacy upper floor',(-.5,4.5,5.5),(12.5,3,.2),'steel',False)
box('Pharmacy secure cabinet',(-3,5.4,6.7),(2.4,.7,2.2),'cargo')
for x in [-5.6,0]:box('Upper waiting bench',(x,4.5,6.05),(1.8,.7,.9),'timber')
box('Pharmacy gallery rail',(-1.9,2.95,6.2),(9.5,.12,1.2),'steel')
box('Clinic fascia',(0,-6.18,5.15),(6,.12,.7),'cargo',False)
label('CIVIC AID / CLINIC 07',(0,-6.27,5.0),.33)
for x in [-2.8,2.8]:
    box('Medical cross vertical',(x,-6.22,4.2),(.2,.06,.8),'lamp',False)
    box('Medical cross horizontal',(x,-6.24,4.2),(.8,.06,.2),'lamp',False)
# All clinic authoring coordinates are local until placed in its separate lot.
for o in set(bpy.context.scene.objects)-before_objects:o.location.y+=24
for c in colliders[before_colliders:]:c['z']-=24
platforms.append(dict(x=-.5,z=-28.5,w=12.5,d=3,y=5.6))
ramps.append(dict(x=5,width=2.1,z0=-20,z1=-27,y0=0,y1=5.6))
slope=box('Clinic pharmacy access',(5,23.5,2.72),(2.1,math.hypot(7,5.6),.16),'steel',False);slope.rotation_euler.x=math.atan2(5.6,7)
for sign in [-1,1]:
    beam('Clinic ramp handrail',(5+sign*1.03,20,1),(5+sign*1.03,27,6.6),.08,'steel')
    collider((5+sign*1.15,23.5,2),(.1,7,6))
    colliders[-1]['walkingGuard']=True
reserve('clinic-triage','clinic','loot',[-1.5,0,-20.5],[1.2,1.4,1.2],table='supplies')
reserve('clinic-pharmacy','clinic','loot',[1.5,5.6,-29],[1.2,1.4,1.2],table='supplies',approach=[1.5,5.6,-28])
reserve('clinic-recovery','clinic','respawn',[2.5,0,-25],[2.2,2.7,2.2],.65,approach=[2.5,0,-23.2])
reserve('clinic-diagnostic','clinic','special',[-5.5,0,-23],[1.6,2.2,1.6],.35,approach=[-5.5,0,-24.5])

exec(compile((Path(__file__).parent/'build_template_batch.py').read_text(encoding='utf-8'), 'build_template_batch.py', 'exec'),globals())

exec(compile((Path(__file__).parent/'expand_template_yard.py').read_text(encoding='utf-8'), 'expand_template_yard.py', 'exec'),globals())
exec(compile((Path(__file__).parent/'build_civic_batch.py').read_text(encoding='utf-8'), 'build_civic_batch.py', 'exec'),globals())

for s in slots:
    # Thin floor plates keep optional space visibly reserved even when absent.
    x,z,y=s['position'];plate=box('Reserved '+s['id'],(x,-y,z+.006),(s['reservedSize'][0],s['reservedSize'][2],.012),'hazard',False)
    if s['buildingId'] in template_objects:template_objects[s['buildingId']].append(plate)
for b in buildings:
    old_objects=set(bpy.context.scene.objects);first_fixture=len(fixtures)
    cx=b['x'];by=-b['z'];h=b['height']-.4 if b['height']>5 else b['height']
    for yy in [-2,2]:
        if b['templateId']=='small_warehouse':box('Pendant suspension',(cx,yy+by,(h+13.1)/2),(.045,.045,13.1-h),'steel',False)
        elif b['height']>5:box('Light stem',(cx,yy+by,(b['height']+h-.025)/2),(.05,.05,b['height']-h+.025),'steel',False)
        box('Ceiling light housing',(cx,yy+by,h-.1),(1.5,.5,.15),'steel',False)
        box('Ceiling light diffuser',(cx,yy+by,h-.19),(1.35,.4,.04),'lamp',False)
        fixtures.append(dict(kind='interior',position=[cx,h-.45,-yy-by],color='#d6eaff' if b['height']>5 else '#fff0ce',intensity=130 if b['height']>5 else 55,distance=15 if b['height']>5 else 11))
    xx=cx+b['width']/2+1; yy=-b['depth']/2-2+by
    box('Street lamp pole',(xx,yy,2.5),(.16,.16,5),'steel')
    box('Street lamp arm',(xx-.65,yy,4.9),(1.4,.12,.12),'steel',False)
    box('Street lamp head',(xx-1.2,yy,4.78),(.65,.4,.15),'lamp',False)
    fixtures.append(dict(kind='street',position=[xx-1.2,4.5,-yy],color='#ffda96',intensity=90,distance=15))
    if b['templateId'] in template_objects:
        template_objects[b['templateId']].extend(set(bpy.context.scene.objects)-old_objects)
        for f in fixtures[first_fixture:]:
            local=copy.deepcopy(f);local['position'][0]-=b['x'];local['position'][2]-=b['z'];template_records[b['templateId']]['fixtures'].append(local)

# Individual local-origin assets make this batch reusable outside the test yard.
(OUT/'templates').mkdir(exist_ok=True)
for b in buildings:
    tid=b['templateId']
    if tid not in template_objects:continue
    bpy.ops.object.select_all(action='DESELECT')
    selected=template_objects[tid]
    try:
        for o in selected:o.location.x-=b['x'];o.location.y+=b['z'];o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=str(OUT/'templates'/(tid+'.glb')),export_format='GLB',use_selection=True,export_cameras=False,export_lights=False)
    finally:
        for o in selected:o.location.x+=b['x'];o.location.y-=b['z']
    b['templateAsset']='templates/'+tid+'.glb';b['templateManifest']='templates/'+tid+'.json'
    (OUT/b['templateManifest']).write_text(json.dumps(template_records[tid],indent=2))

# Batch static geometry by material to keep the detailed shelves inexpensive.
for mat in materials.values():
    bpy.ops.object.select_all(action='DESELECT')
    group=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.active_material==mat]
    for o in group:o.select_set(True)
    if group:
        bpy.context.view_layer.objects.active=group[0];bpy.ops.object.join()

scene=bpy.context.scene
scene.world.color=(.25,.25,.25)
bpy.ops.object.light_add(type='SUN',location=(0,-10,20));bpy.context.object.data.energy=2
bpy.context.object.rotation_euler=(.4,-.3,-.4)
bpy.ops.object.camera_add(location=(390,-450,360))
from mathutils import Vector
scene.camera=bpy.context.object;scene.camera.rotation_euler=(Vector((0,-130,0))-scene.camera.location).to_track_quat('-Z','Y').to_euler()
scene.render.engine='CYCLES';scene.cycles.samples=4
scene.render.resolution_x=1200;scene.render.resolution_y=700;scene.render.resolution_percentage=100
scene.render.filepath=str(ROOT/'docs/blender/floorfall-buildings-preview.png')
bpy.ops.render.render(write_still=True)
source=ROOT/'docs/blender/floorfall-buildings.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(source))
bpy.ops.export_scene.gltf(filepath=str(OUT/'buildings.glb'),export_format='GLB',use_selection=False,export_cameras=False,export_lights=False)
assert len(buildings)==18 and len(colliders)>30
for b in buildings:
    b['featureSlots']=[{**s,'position':[s['position'][0]-b['x'],s['position'][1],s['position'][2]-b['z']],'approach':[s['approach'][0]-b['x'],s['approach'][1],s['approach'][2]-b['z']]} for s in slots if s['buildingId']==b['templateId']]
(OUT/'manifest.json').write_text(json.dumps(dict(buildings=buildings,colliders=colliders,fixtures=fixtures,slots=slots,navigation=dict(ramps=ramps,platforms=platforms,holes=[dict(x=31.5*PLAN_SCALE,z=.5*PLAN_SCALE,w=2.5*PLAN_SCALE,d=10*PLAN_SCALE)],roofs=[dict(axis='x',cross=0,width=14.6*PLAN_SCALE,coord0=15*PLAN_SCALE,coord1=24*PLAN_SCALE,y0=11.4,y1=13.2),dict(axis='x',cross=0,width=14.6*PLAN_SCALE,coord0=24*PLAN_SCALE,coord1=33*PLAN_SCALE,y0=13.2,y1=11.4)]),bounds=dict(minX=-180,maxX=180,minZ=-80,maxZ=350),eyeHeight=1.72,playerRadius=.36,provenance='Original procedural Blender geometry; H1Z1 circulation study and Hyper Scape-inspired civic sci-fi adaptation, no extracted assets. 128px embedded textures.',source='floorfall-buildings.blend'),indent=2))
print('Exported',len(colliders),'colliders;', (OUT/'buildings.glb').stat().st_size,'bytes')
exec(compile((Path(__file__).parent/'export_template_sources.py').read_text(encoding='utf-8'), 'export_template_sources.py', 'exec'),globals())

