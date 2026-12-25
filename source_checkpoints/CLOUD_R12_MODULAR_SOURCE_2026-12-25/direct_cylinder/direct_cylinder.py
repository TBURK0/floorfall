"""Exploratory source only. Blender 4.3.2 exact legacy calibration; never auto-admit."""
import math,time
import bpy
from mathutils import Vector

class CylinderFactory:
    """One genuine legacy primitive per segment count; direct two rings thereafter.

    Preserve observed ordering, roll phase, outward polygon cycles, cap topology,
    UV coordinates/names/roles, flat polygons and original endpoint transform.
    No guessing defaults or dropping primitive UV.
    """
    def __init__(self):
        if bpy.app.version[:3] != (4,3,2):
            raise RuntimeError("exact Blender 4.3.2 required")
        self.templates = {}
        self.observations = {}

    def template(self, n):
        assert isinstance(n,int) and n >= 3
        if n in self.templates:
            return self.templates[n]
        # At radius=1 and depth=2, local vertices are genuine unit ring coordinates.
        # Observe actual phase/order instead of assuming which of x/y axes starts.
        calibration_start=time.perf_counter()
        old_selected = list(bpy.context.selected_objects)
        old_active = bpy.context.view_layer.objects.active
        bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=1,depth=2,location=(0,0,0))
        o=bpy.context.object; me=o.data
        try:
            v=[tuple(x.co) for x in me.vertices]
            f=[tuple(p.vertices) for p in me.polygons]
            assert len(v)==2*n and len(f)==n+2 and all(not p.use_smooth and p.material_index==0 for p in me.polygons)
            assert all(abs(abs(z)-1)<2e-6 and abs(math.hypot(x,y)-1)<2e-6 for x,y,z in v)
            assert sum(z<0 for x,y,z in v)==n
            caps=[p for p in me.polygons if len(p.vertices)==n and all(v[i][2]*v[p.vertices[0]][2]>0 for i in p.vertices)]
            assert len(caps)==2
            assert all(abs(p.normal.z)>0.99999 and p.normal.z*v[p.vertices[0]][2]>0 for p in caps)
            for p in me.polygons:
                if p in caps: continue
                assert len(p.vertices)==4
                cx=sum(v[i][0] for i in p.vertices)/4
                cy=sum(v[i][1] for i in p.vertices)/4
                assert cx*p.normal.x+cy*p.normal.y>0
            uv=[]
            for layer in me.uv_layers:
                uv.append((layer.name,bool(layer.active_render),[tuple(q.uv)for q in layer.data]))
            assert len(uv)==1 and uv[0][0]=='UVMap' and len(uv[0][2])==len(me.loops)
            me.calc_loop_triangles()
            assert len(me.loop_triangles)==4*n-4
            angles=[math.atan2(y,x) for x,y,z in v if z<0]
            phase=angles[0]
            # Exact phase remains observed coordinates, not reconstructed sin/cos.
            # These two nominal families are diagnostic labels only.
            step=2*math.pi/n
            def phase_error(f):return abs((phase-f+step/2)%step-step/2)
            self.observations[n]={'observed_first_negative_ring_angle_rad':phase,
                'nominal_axis_start_error_rad':phase_error(0),
                'nominal_half_segment_start_error_rad':phase_error(step/2),
                'vertex_count':len(v),'face_count':len(f),'loop_triangle_count':len(me.loop_triangles)}
            self.templates[n]=(v,f,uv)
        finally:
            bpy.data.objects.remove(o,do_unlink=True)
            if me.users==0:bpy.data.meshes.remove(me)
            for q in old_selected:
                if q.name in bpy.context.view_layer.objects:q.select_set(True)
            if old_active and old_active.name in bpy.context.view_layer.objects:
                bpy.context.view_layer.objects.active=old_active
        self.observations[n]["cold_calibration_sec"]=time.perf_counter()-calibration_start
        return self.templates[n]

    def create(self,n,a,b,r,m,col,vertices=16):
        a,b=Vector(a),Vector(b);d=b-a;length=d.length
        assert length>0 and r>0 and col is not None and m is not None
        unit,faces,uv=self.template(vertices)
        # Actual legacy local axis is Z, exact phase/order from real legacy template.
        vv=[(x*r,y*r,z*(length/2)) for x,y,z in unit]
        me=bpy.data.meshes.new(n);me.from_pydata(vv,[],faces);me.update()
        for name,active_render,values in uv:
            layer=me.uv_layers.new(name=name,do_init=False)
            assert layer.name==name and len(layer.data)==len(values)
            for q,value in zip(layer.data,values):q.uv=value
            layer.active_render=active_render
        me.uv_layers.active_index=0
        o=bpy.data.objects.new(n,me);o.location=(a+b)/2
        o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
        me.materials.append(m);col.objects.link(o);return o
