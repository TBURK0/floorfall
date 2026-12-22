import bpy, json, sys, glob, os
src = r"C:\Users\thoma\outside-the-wall\blender\openai_pass\overgrown"
out = {}
for f in sorted(glob.glob(src + r"\*.fbx")):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=f)
    objs = {}
    for o in bpy.context.scene.objects:
        if o.type != 'MESH': continue
        import mathutils
        pts = [o.matrix_world @ mathutils.Vector(c) for c in o.bound_box]
        mn = [min(p[i] for p in pts) for i in range(3)]
        mx = [max(p[i] for p in pts) for i in range(3)]
        mats = [m.name for m in o.data.materials if m]
        objs[o.name] = dict(min=mn, max=mx, mats=mats, tris=sum(len(p.vertices)-2 for p in o.data.polygons))
    out[os.path.basename(f)[:-4]] = objs
json.dump(out, open(r"C:\Users\thoma\outside-the-wall\blender\ov_manifest.json", "w"), indent=1)
print("DONE", {k: len(v) for k, v in out.items()})
