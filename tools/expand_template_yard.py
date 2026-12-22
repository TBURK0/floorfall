"""Broaden existing layouts in plan; furniture and player heights stay unchanged."""
from mathutils import Matrix

PLAN_SCALE=1.25
stretch=Matrix.Diagonal((PLAN_SCALE,PLAN_SCALE,1,1))
bpy.context.view_layer.update()
for obj in bpy.context.scene.objects:
    before=obj.matrix_world.copy();after=before.copy();after.translation=stretch@before.translation
    # Bake the nonuniform stretch into vertices so rotated ramps retain exact slopes.
    if obj.type=='MESH':obj.data.transform(after.inverted()@stretch@before);obj.data.update()
    obj.matrix_world=after

def broaden(record):
    for key in ['colliders','platforms']:
        for part in record.get(key,[]):
            for axis in ['x','z','w','d']:part[axis]*=PLAN_SCALE
    for ramp in record.get('ramps',[]):
        for key in ['x','width','z0','z1']:ramp[key]*=PLAN_SCALE
    for slot in record.get('slots',[]):
        for key in ['position','approach','reservedSize']:
            for axis in [0,2]:slot[key][axis]*=PLAN_SCALE
    for fixture in record.get('fixtures',[]):
        for axis in [0,2]:fixture['position'][axis]*=PLAN_SCALE

broaden(dict(colliders=colliders,platforms=platforms,ramps=ramps,slots=slots,fixtures=fixtures))
for record in template_records.values():
    broaden(record)
    for axis in [0,2]:record['bounds'][axis]*=PLAN_SCALE;record['spawn'][axis]*=PLAN_SCALE
    record['floorHeight']=5.6
for building in buildings:
    for key in ['x','z','width','depth','entranceWidth']:building[key]*=PLAN_SCALE
    for axis in [0,2]:building['spawn'][axis]*=PLAN_SCALE
    building['floorHeight']=5.6
bpy.context.view_layer.update()
checked=0
for obj in bpy.context.scene.objects:
    if 'access ramp' not in obj.name and not obj.name.startswith(('Freight maintenance ramp','Clinic pharmacy access')):continue
    ramp=min((r for r in ramps if abs(r['x']-obj.location.x)<.01),key=lambda r:abs((r['y0']+r['y1'])/2-obj.location.z))
    heights=[(obj.matrix_world@v.co).z for v in obj.data.vertices]
    assert min(heights)>=min(ramp['y0'],ramp['y1'])-.25 and max(heights)<=max(ramp['y0'],ramp['y1'])+.25,'ramp geometry/nav mismatch: '+obj.name
    checked+=1
assert checked==len(ramps),'all resized ramps audited'
