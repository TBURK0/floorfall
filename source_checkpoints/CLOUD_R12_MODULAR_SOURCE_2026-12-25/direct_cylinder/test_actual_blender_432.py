"""Disposable exact comparison. Must receive explicit --actual-test and empty output."""
import bpy,sys,json,math,time,hashlib,statistics
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mathutils import Vector
from direct_cylinder import CylinderFactory
assert bpy.app.version[:3]==(4,3,2)
args=sys.argv[sys.argv.index('--')+1:]
assert len(args)==2 and args[0]=='--actual-test'
out=Path(args[1]);assert out.is_absolute() and not out.exists() and out.parent.is_dir()
assert not any(p.is_symlink() for p in [out,*out.parents]) and '..' not in out.parts
out.mkdir(exist_ok=False)
factory=CylinderFactory()
col=bpy.data.collections.new('Disposable cylinder equality');bpy.context.scene.collection.children.link(col)
mat=bpy.data.materials.new('Exact same neutral fixture test role')

def legacy(n,a,b,r,m,col,vertices=16):
    a,b=Vector(a),Vector(b);d=b-a
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=r,depth=d.length,location=(a+b)/2)
    o=bpy.context.object;o.name=n;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();o.data.materials.append(m)
    for c in list(o.users_collection):c.objects.unlink(o)
    col.objects.link(o);return o

def clear(os):
    for o in os:
        me=o.data;bpy.data.objects.remove(o,do_unlink=True)
        if not me.users:bpy.data.meshes.remove(me)

def maximum(a,b):
    assert len(a)==len(b)
    return max((max(abs(x-y)for x,y in zip(q,r))for q,r in zip(a,b)),default=0)

def cycle(seq):
    t=tuple(seq)
    return min(t[i:]+t[:i] for i in range(len(t)))

def compare(a,b,case):
    # Actual evaluated world transforms and source mesh data, not analytic expectation.
    bpy.context.view_layer.update()
    ma,mb=a.data,b.data
    va=[tuple(v.co)for v in ma.vertices];vb=[tuple(v.co)for v in mb.vertices]
    wa=[tuple(a.matrix_world@v.co)for v in ma.vertices];wb=[tuple(b.matrix_world@v.co)for v in mb.vertices]
    assert len(va)==len(vb)==2*case[3]
    assert len(ma.polygons)==len(mb.polygons)==case[3]+2
    assert [cycle(p.vertices) for p in ma.polygons]==[cycle(p.vertices) for p in mb.polygons]
    assert [(e.key)for e in ma.edges] == [(e.key)for e in mb.edges] or sorted(e.key for e in ma.edges)==sorted(e.key for e in mb.edges)
    assert [(p.use_smooth,p.material_index)for p in ma.polygons]==[(p.use_smooth,p.material_index)for p in mb.polygons]
    assert list(ma.materials)==list(mb.materials)==[mat]
    assert list(a.users_collection)==list(b.users_collection)==[col]
    assert tuple(a.location)==tuple(b.location) and tuple(a.rotation_euler)==tuple(b.rotation_euler) and tuple(a.scale)==tuple(b.scale)
    assert [(u.name,u.active_render)for u in ma.uv_layers]==[(u.name,u.active_render)for u in mb.uv_layers]
    assert ma.uv_layers.active_index==mb.uv_layers.active_index
    # Face corner order must be exact, not merely equivalent by rotation.
    assert [tuple(p.vertices)for p in ma.polygons]==[tuple(p.vertices)for p in mb.polygons]
    ud=maximum([tuple(u.uv)for u in ma.uv_layers[0].data],[tuple(u.uv)for u in mb.uv_layers[0].data])
    norm=maximum([tuple(p.normal)for p in ma.polygons],[tuple(p.normal)for p in mb.polygons])
    cnorm=maximum([tuple(q.vector)for q in ma.corner_normals],[tuple(q.vector)for q in mb.corner_normals])
    local=maximum(va,vb);world=maximum(wa,wb)
    ma.calc_loop_triangles();mb.calc_loop_triangles()
    assert len(ma.loop_triangles)==len(mb.loop_triangles)==4*case[3]-4
    tri_a=sorted(cycle(t.vertices)for t in ma.loop_triangles)
    tri_b=sorted(cycle(t.vertices)for t in mb.loop_triangles)
    # A different cap diagonal is not silently declared equal. It may be acceptable
    # for a later explicitly different design, but this equivalence experiment HOLDs.
    assert tri_a==tri_b,('actual loop triangle topology differs',case)
    a0,a1=map(Vector,case[:2]);axis=(a1-a0).normalized()
    for vs in (wa,wb):
        pp=[(Vector(v)-a0).dot(axis) for v in vs]
        assert abs(min(pp))<=2e-5 and abs(max(pp)-(a1-a0).length)<=2e-5
    assert local<=2e-6 and world<=2e-5 and ud<=2e-6 and norm<=2e-5 and cnorm<=2e-5,(case,local,world,ud,norm,cnorm)
    return {'case':case,'local_m_max':local,'world_m_max':world,'UV_max':ud,'face_normal_max':norm,'corner_normal_max':cnorm,'triangles':len(tri_a),'source_face_loop_order_equal':True,'actual_triangle_topology_equal':True}

cases=[((0,0,0),(0,0,2.1),.021,16),((1,-5.6,2.24),(1,-5.04,2.55),.022,16),((2,-.30,5.0),(2,-.30,-.1),.025,16),((-3,-.035,7),(-3,.01,7),.019,8),((.8,-5.04,.8),(1.08,-5.04,1.83),.011,12),((65,-7.5,12.1),(65.33,-7.31,11.91),.011,8),((13.1,-5.04,2.2),(15.24,-5.04,2.2),.019,12),((.2,1.1,5.3),(.15,1.2,5.3),.007,16),((48,2.3,9.4),(63.1,2.3,9.4),.025,16),((-3.62,-.151,2.91),(-3.46,-.151,2.91),.010,6),((38.6,2.2,9.2),(38.6,2.2,10.44),.44,24),((38.6,2.2,9.332),(38.6,2.2,9.368),.455,24),((-3.58,1.80,9.84),(-3.58,1.80,11.18),.49,32),((-3.58,1.80,9.91),(-3.58,1.80,9.95),.51,32)]
receipt={'state':'HOLD_UNTIL_ACTUAL_EQUIVALENCE_AND_BENCHMARK','cases':[]}
try:
    for i,c in enumerate(cases):
        a=legacy('Legacy%02d'%i,*c[:3],mat,col,c[3])
        b=factory.create('Direct%02d'%i,*c[:3],mat,col,c[3])
        receipt['cases'].append(compare(a,b,c));clear([a,b])
    # Timings include actual create, collection link, and one view-layer update per batch.
    # Separate cold/warm calibration recorded; use alternating order to limit bias.
    t=time.perf_counter()
    for n in sorted(set(c[3]for c in cases)):factory.template(n)
    receipt['warm_template_query_sec']=time.perf_counter()-t
    modes=[]
    batch=14*len(cases)  # balanced repeated cases; all segment counts represented.
    def run(fn,label):
        start=time.perf_counter();objects=[]
        for i in range(batch):
            c=cases[i%len(cases)]
            objects.append(fn(label+str(i),*c[:3],mat,col,c[3]))
        bpy.context.view_layer.update()
        elapsed=time.perf_counter()-start
        clear(objects);bpy.context.view_layer.update()
        return elapsed
    for i in range(3):
        order=[('legacy',legacy),('direct',factory.create)] if i%2==0 else [('direct',factory.create),('legacy',legacy)]
        modes.append({label:run(fn,label) for label,fn in order})
    med_l=statistics.median(x['legacy']for x in modes);med_d=statistics.median(x['direct']for x in modes)
    receipt.update({'observed_legacy_templates':factory.observations,'benchmark_batch_objects':batch,
       'benchmark_runs_sec':modes,'median_legacy_sec':med_l,'median_direct_sec':med_d,
       'median_speedup':med_l/med_d,'state':'ACTUAL_SCOPED_EQUIVALENCE_PASS' if med_d<med_l else 'HOLD_NO_MEASURED_SPEEDUP',
       'scope':'isolated test; not integrated D4 geometry, render, native or AAA'})
    assert med_d<med_l
except Exception as e:
    receipt.update({'state':'HOLD_ACTUAL_MISMATCH_OR_ERROR','error':repr(e),'observed_legacy_templates':factory.observations})
    raise
finally:
    (out/'ACTUAL_EQUALITY_BENCHMARK.json').write_text(json.dumps(receipt,indent=2)+'\n')
