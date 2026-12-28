"""Source-only finishing helper for exact unit-scale donor placement. No Blender open/save/render.
Darker neutral broad concrete and localized lower sill runoff; structural utility retrofit only after native support check.
"""
import bpy,math
from mathutils import Vector
def age_donor_wall(obj,variant='large'):
    """Clone only donor neutral broad front material. Leave original source geometry/UV/other slots untouched."""
    slots=[i for i,m in enumerate(obj.data.materials) if m and m.name.startswith('DONOR neutral ash cement rebind')]
    if len(slots)!=1:raise RuntimeError('Expected exact one neutral donor front slot '+obj.name)
    i=slots[0];src=obj.data.materials[i]
    # shared mesh data can have material slot bindings; require unique data to avoid propagating edits.
    if obj.data.users!=1:obj.data=obj.data.copy()
    m=src.copy();m.name='R7 aged cool donor cast | '+variant+' | '+obj.name
    obj.data.materials[i]=m
    n=m.node_tree.nodes;l=m.node_tree.links;bs=next(x for x in n if x.bl_idname=='ShaderNodeBsdfPrincipled')
    old=bs.inputs['Base Color'].links[0].from_socket;oldnode=old.node
    assert oldnode.bl_idname=='ShaderNodeMixRGB' and oldnode.blend_type=='MULTIPLY'
    oldnode.inputs[0].default_value=1.0
    rgb=(.38,.42,.47) if variant=='large' else (.44,.46,.48)
    oldnode.inputs[2].default_value=(*rgb,1)
    # local generated-coordinate runoff only in lower wall band below real inset window; mild directional weather.
    tc=n.new('ShaderNodeTexCoord');mapping=n.new('ShaderNodeVectorMath');mapping.operation='MULTIPLY';mapping.inputs[1].default_value=(6.3,1,.31);l.new(tc.outputs['Generated'],mapping.inputs[0])
    noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=2.2;noise.inputs['Detail'].default_value=2.1;l.new(mapping.outputs[0],noise.inputs['Vector'])
    streak=n.new('ShaderNodeMapRange');streak.clamp=True;streak.inputs['From Min'].default_value=.28;streak.inputs['From Max'].default_value=.49;streak.inputs['To Min'].default_value=1;streak.inputs['To Max'].default_value=0;l.new(noise.outputs['Fac'],streak.inputs['Value'])
    sep=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Generated'],sep.inputs[0])
    lower=n.new('ShaderNodeMapRange');lower.clamp=True;lower.inputs['From Min'].default_value=.17;lower.inputs['From Max'].default_value=.42;lower.inputs['To Min'].default_value=1;lower.inputs['To Max'].default_value=0;l.new(sep.outputs['Z'],lower.inputs['Value'])
    mul=n.new('ShaderNodeMath');mul.operation='MULTIPLY';l.new(streak.outputs['Result'],mul.inputs[0]);l.new(lower.outputs['Result'],mul.inputs[1])
    weak=n.new('ShaderNodeMath');weak.operation='MULTIPLY';weak.inputs[1].default_value=.5;l.new(mul.outputs[0],weak.inputs[0])
    mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';l.new(weak.outputs[0],mix.inputs[0]);l.new(old,mix.inputs[1]);mix.inputs[2].default_value=(.45,.52,.48,1);l.new(mix.outputs[0],bs.inputs['Base Color'])
    return {'object':obj.name,'slot':i,'old':src.name,'new':m.name,'linear_multiplier':rgb,'weather_scope':'lower band only, original scan/normal/roughness preserved'}
def box(name,center,dims,material,collection):
    x,y,z=center;dx,dy,dz=(v*.5 for v in dims)
    verts=[(x+i*dx,y+j*dy,z+k*dz) for i,j,k in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);me.update()
    o=bpy.data.objects.new(name,me);collection.objects.link(o);me.materials.append(material);return o
def rod(name,a,b,r,material,collection,n=12):
    a,b=Vector(a),Vector(b);e=(b-a).normalized();u=e.cross(Vector((0,0,1)))
    if u.length<.01:u=e.cross(Vector((0,1,0)))
    u.normalize();w=e.cross(u);verts=[p+r*(u*math.cos(i*2*math.pi/n)+w*math.sin(i*2*math.pi/n)) for p in (a,b) for i in range(n)]
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(name,me);collection.objects.link(o);me.materials.append(material);return o
def add_measured_utility(scene,collection,*,face_x=8.8866667,bay_joint_y=4.9733333):
    """Narrow high-mounted industrial retrofit along existing structural bay joint.
    Requires native ray support at each actual bracket. Holds if any attachment missing.
    No floor-level intrusion or original utility relocation.
    """
    deps=bpy.context.evaluated_depsgraph_get()
    witness=[]
    for z in [2.05,3.85,5.45,7.45,8.65]:
        origin=Vector((face_x+.45,bay_joint_y,z))
        hit,loc,norm,idx,obj,mx=scene.ray_cast(deps,origin,Vector((-1,0,0)),distance=.70)
        if not hit or abs(loc.x-face_x)>.045 or norm.x<.80:
            return {'status':'HOLD_MISSING_ACTUAL_BRACKET_SURFACE','z':z,'object':obj.name if hit else None,'x':float(loc.x) if hit else None}
        witness.append({'z':z,'support':obj.name,'point':list(loc),'normal':list(norm)})
    steel=bpy.data.materials['Weathered folded galvanized gray'];rust=bpy.data.materials['Aged rusty hardware'];retrofit_x=face_x+.105;y=bay_joint_y
    rod('R7 actual anchored service riser',(retrofit_x,y,1.92),(retrofit_x,y,8.84),.055,steel,collection)
    rod('R7 high cable protective conduit',(retrofit_x+.02,y+.17,2.15),(retrofit_x+.02,y+.17,8.84),.027,rust,collection)
    for q in witness:
        z=q['z'];box('R7 actual service wall saddle',(face_x+.035,y,z),(.17,.23,.12),rust,collection)
    # Utility switch box at high shoulder level, not protruding into ground lane.
    box('R7 raised utility switch housing',(face_x+.095,y,2.18),(.17,.31,.36),steel,collection)
    return {'status':'ADDED_VERIFIED_ACTUAL_SUPPORTS','support_rays':witness,'route_note':'No floor contact or curb change; outer x<9.09, curb inner x9.5067'}
