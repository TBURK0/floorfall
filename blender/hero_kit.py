# Blender 5.2 headless: builds the Kowloon hero-street kit, exports one FBX per piece
# (1 unit = 1 stud, Y up) + manifest.json of sizes, and renders a preview.
# Run: blender -b -P hero_kit.py -- <outdir>
import bpy, bmesh, math, json, sys, random
from mathutils import Vector
out = sys.argv[sys.argv.index("--") + 1]
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def mat(name, rgb, emit=0, rough=0.7, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    return m
M = {
  "wall": mat("wall", (.20,.21,.23), rough=.9), "trim": mat("trim", (.13,.14,.15), rough=.8),
  "metal": mat("metal", (.10,.11,.12), rough=.4, metal=.9), "rust": mat("rust", (.30,.14,.07), rough=.9, metal=.3),
  "glass": mat("glass", (.03,.05,.07), rough=.1), "ac": mat("ac", (.55,.56,.58), rough=.6),
  "warm": mat("warm", (1,.55,.18), emit=6), "cyan": mat("cyan", (.1,.9,1), emit=8),
  "mag": mat("mag", (1,.1,.6), emit=8), "red": mat("red", (1,.05,.03), emit=8),
}
objs = {}
def box(parts, size, loc, m="wall"):
    parts.append(("box", size, loc, m))
def cyl(parts, r, h, loc, m="metal", axis="Z", seg=16):
    parts.append(("cyl", (r, h, axis, seg), loc, m))

def build(name, parts, glow=False):
    """Create a joined object per material group; returns list of objects."""
    made = []
    bymat = {}
    for p in parts: bymat.setdefault(p[3], []).append(p)
    for mname, ps in bymat.items():
        bm = bmesh.new()
        for kind, a, loc, _ in ps:
            if kind == "box":
                r = bmesh.ops.create_cube(bm, size=1.0)
                bmesh.ops.scale(bm, vec=a, verts=r["verts"])
            else:
                rad, h, axis, seg = a
                r = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=rad, radius2=rad, depth=h)
                if axis == "X": bmesh.ops.rotate(bm, verts=r["verts"], cent=(0,0,0), matrix=__import__("mathutils").Matrix.Rotation(math.pi/2,3,"Y"))
                if axis == "Y": bmesh.ops.rotate(bm, verts=r["verts"], cent=(0,0,0), matrix=__import__("mathutils").Matrix.Rotation(math.pi/2,3,"X"))
            bmesh.ops.translate(bm, verts=r["verts"], vec=loc)
        me = bpy.data.meshes.new(name + "_" + mname); bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(name + "_" + mname, me); scene.collection.objects.link(ob)
        ob.data.materials.append(M[mname])
        bev = ob.modifiers.new("b", "BEVEL"); bev.width = 0.05; bev.segments = 2; bev.limit_method = "ANGLE"
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True); bpy.ops.object.modifier_apply(modifier="b"); ob.select_set(False)
        made.append(ob)
    objs[name] = made
    return made

# --- pieces (X across street, Y depth out of the facade (-Y toward street), Z up) --------------
W, H = 8.0, 4.0
# 1. facade bay: wall with recessed window, frame, sill, lintel, mullions, curtain edge
p = []
box(p, (W, .6, H), (0, .3, H/2), "wall")
box(p, (5.6, .5, 2.2), (0, -.05, 2.3), "trim")          # frame boss
box(p, (5.0, .3, 1.7), (0, -.2, 2.3), "glass")           # glass
box(p, (.12, .35, 1.7), (-.9, -.25, 2.3), "metal"); box(p, (.12, .35, 1.7), (.9, -.25, 2.3), "metal")
box(p, (5.0, .35, .1), (0, -.25, 2.3), "metal")
box(p, (6.0, .9, .22), (0, -.45, 1.12), "trim")           # sill
box(p, (6.0, .7, .3), (0, -.35, 3.62), "trim")            # lintel
box(p, (W, .9, .35), (0, -.3, .18), "trim")               # floor band
build("FacadeBay", p)
# 2. balcony with cage
p = []
box(p, (W, .6, H), (0, .3, H/2), "wall")
box(p, (6.4, 2.6, .3), (0, -1.3, .15), "trim")
for x in [-3.1 + i*.62 for i in range(11)]: box(p, (.06, .06, 2.4), (x, -2.55, 1.5), "metal")
box(p, (6.4, .08, .08), (0, -2.55, 2.7), "metal"); box(p, (6.4, .08, .08), (0, -2.55, 1.3), "metal")
for sx in (-3.2, 3.2):
    for y in [-.3 - i*.6 for i in range(4)]: box(p, (.06, .06, 2.4), (sx, y-.1, 1.5), "metal")
box(p, (6.4, 2.6, .08), (0, -1.3, 2.75), "metal")        # cage roof
box(p, (2.2, .4, 2.2), (-3.0, .05, 1.5), "glass"); 
build("BalconyCage", p)
# 3. shopfront with rolling shutter + awning
p = []
box(p, (W, .6, 5.0), (0, .3, 2.5), "wall")
box(p, (.7, .9, 5.0), (-3.6, -.45, 2.5), "trim"); box(p, (.7, .9, 5.0), (3.6, -.45, 2.5), "trim")
box(p, (6.4, .5, 3.2), (0, -.1, 1.7), "glass"); box(p, (6.6, .8, .5), (0, -.3, 3.55), "metal")
for i in range(9): box(p, (.04, .1, 3.0), (-3.2 + i*.8, -.25, 1.6), "metal")
box(p, (7.2, 2.8, .12), (0, -1.5, 4.1), "rust")           # awning plane
for x in (-3.5, 3.5): box(p, (.1, .1, 1.0), (x, -2.8, 3.55), "metal")
build("Shopfront", p)
# 4. cornice/parapet
p = []
box(p, (W, 1.0, 1.2), (0, -.1, .6), "trim"); box(p, (W, 1.5, .25), (0, -.35, 1.3), "trim"); box(p, (W, .3, .6), (0, .35, 1.75), "wall")
build("Cornice", p)
# 5. water tank on legs
p = []
cyl(p, 1.6, 3.4, (0, 0, 3.4), "rust", "Z", 20)
cyl(p, 1.7, .25, (0, 0, 2.0), "metal", "Z", 20); cyl(p, 1.7, .25, (0, 0, 4.2), "metal", "Z", 20)
cyl(p, 1.0, .3, (0, 0, 5.2), "rust", "Z", 20)
for sx in (-1.2, 1.2):
    for sy in (-1.2, 1.2): box(p, (.2, .2, 3.0), (sx, sy, 1.5), "metal")
box(p, (2.4, .1, .1), (0, 0, 1.4), "metal")
build("WaterTank", p)
# 6. AC unit
p = []
box(p, (2.2, 1.6, 1.6), (0, 0, .8), "ac"); cyl(p, .6, .2, (0, -.85, .8), "metal", "Y", 16)
for z in (.4, .8, 1.2): box(p, (1.3, .05, .06), (0, -.9, z), "metal")
box(p, (2.4, 1.8, .12), (0, 0, -.06), "metal")
build("ACUnit", p)
# 7. blade sign: frame, plate, glow tube
p = []
box(p, (.9, 1.0, 8.0), (0, 0, 4), "trim"); box(p, (.3, .3, 7.4), (0, -.55, 4), "metal"); box(p, (1.4, .3, .3), (0, .35, 7.6), "metal")
build("BladeSign", p)
g = []
box(g, (.15, .15, 7.6), (-.45, -.7, 4), "cyan"); box(g, (.15, .15, 7.6), (.45, -.7, 4), "cyan")
box(g, (1.05, .15, .15), (0, -.7, 7.8), "cyan"); box(g, (1.05, .15, .15), (0, -.7, .2), "cyan")
build("BladeSign_glow", g)
# 8. fire escape
p = []
box(p, (3.0, 1.6, .12), (0, -.8, 0), "metal"); box(p, (3.0, 1.6, .12), (0, -.8, 4), "metal")
for x in (-1.4, 1.4): box(p, (.05, .05, 1.1), (x, -1.6, .6)); 
for i in range(8): box(p, (2.4, .6, .08), (0, -.5 - i*.18, .3 + i*.5), "metal")
for i in range(10): box(p, (.06, .06, 1.1), (1.45, -1.6, .6 + i*.0), "metal") if False else None
box(p, (3.0, .06, .06), (0, -1.6, 1.1), "metal"); box(p, (3.0, .06, 1.1), (0, -1.6, 4.5), "metal") if False else None
build("FireEscape", p)
# 9. rooftop dish + antennas
p = []
cyl(p, .08, 5, (0, 0, 2.5), "metal", "Z", 8); cyl(p, .08, 3.5, (.9, .2, 1.8), "metal", "Z", 8); cyl(p, .08, 7, (-.8, -.2, 3.5), "metal", "Z", 8)
box(p, (.5, .5, .5), (0, 0, .25), "metal"); box(p, (2.4, .1, .1), (0, 0, 4.2), "metal"); box(p, (1.6, .1, .1), (-.8, -.2, 6.2), "metal")
cyl(p, 1.0, .1, (1.8, .8, 2.2), "ac", "Y", 20)
build("Antennas", p)
# 10. lantern
p = []
cyl(p, .35, .8, (0, 0, 0), "rust", "Z", 12); cyl(p, .1, .5, (0, 0, .6), "metal", "Z", 8)
build("Lantern", p)
g = []; cyl(g, .3, .6, (0, 0, 0), "warm", "Z", 12)
build("Lantern_glow", g)

# export
manifest = {}
for name, lst in objs.items():
    bpy.ops.object.select_all(action="DESELECT")
    for o in lst: o.select_set(True)
    bb = [o.matrix_world @ Vector(c) for o in lst for c in o.bound_box]
    mn = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
    mx = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
    manifest[name] = {"size": [round(mx.x-mn.x,3), round(mx.z-mn.z,3), round(mx.y-mn.y,3)]}  # studs x,y,z (Y up)
    bpy.context.view_layer.objects.active = lst[0]
    bpy.ops.export_scene.fbx(filepath=f"{out}/{name}.fbx", use_selection=True, axis_up="Y", axis_forward="-Z", global_scale=1.0, apply_unit_scale=True)
json.dump(manifest, open(f"{out}/manifest.json", "w"), indent=1)

# preview scene: street of instanced pieces
def inst(name, loc, rot=0, sc=1):
    for o in objs[name]:
        c = o.copy(); c.data = o.data; scene.collection.objects.link(c)
        c.hide_render = False; c.hide_viewport = False; c.location = (loc[0], loc[1], loc[2]); c.rotation_euler = (0, 0, rot); c.scale = (sc,)*3
for o in [o for l in objs.values() for o in l]: o.hide_render = True; o.hide_viewport = True
def building(x0, y0, floors, flip=False):
    rot = math.pi if flip else 0
    for bay in range(4):
        bx = x0 + (bay - 1.5) * W * (-1 if flip else 1)
        inst("Shopfront", (bx, y0, 0), rot)
        for f in range(1, floors):
            kind = random.choice(["FacadeBay", "FacadeBay", "BalconyCage"])
            inst(kind, (bx, y0, 1 + f * H), rot)
            if random.random() < .35: inst("ACUnit", (bx + random.uniform(-2,2), y0 - (1.2 if not flip else -1.2), 1.4 + f*H), rot)
        inst("Cornice", (bx, y0, 1 + floors * H), rot)
    inst("WaterTank", (x0 + 4, y0 + (3 if not flip else -3), 1 + floors*H + 1.2), rot)
    inst("Antennas", (x0 - 6, y0, 1 + floors*H + 1.2), rot)
    inst("BladeSign", (x0 - 12 if not flip else x0 + 12, y0 - (1.2 if not flip else -1.2), 5 + random.randint(0, 2)*H), rot)
    inst("BladeSign_glow", (x0 - 12 if not flip else x0 + 12, y0 - (1.2 if not flip else -1.2), 5 + random.randint(0, 2)*H), rot)
for i, f in enumerate([9, 14, 11, 17]): building(-48 + i * 32, 18, f)
for i, f in enumerate([12, 8, 16, 10]): building(-48 + i * 32, -18, f, True)
# ground
bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, 0)); gp = bpy.context.object
gm = mat("road", (.03,.03,.04), rough=.12, metal=.0); gp.data.materials.append(gm)
# lanterns + sign lights
for x in range(-60, 70, 12):
    for ly in (0,):
        inst("Lantern", (x, ly, 6)); inst("Lantern_glow", (x, ly, 6))
# lights
def light(kind, loc, energy, color, size=3):
    d = bpy.data.lights.new("l", kind); d.energy = energy; d.color = color
    if kind == "AREA": d.size = size
    o = bpy.data.objects.new("l", d); o.location = loc; scene.collection.objects.link(o)
for x, c in [(-40,(1,.1,.6)),(-10,(.1,.9,1)),(25,(1,.5,.15)),(50,(1,.1,.6))]:
    light("POINT", (x, 0, 8), 40000, c); light("POINT", (x+6, 0, 3), 15000, c)
w = bpy.data.worlds.new("w"); scene.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.02,.03,.05,1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); scene.collection.objects.link(cam); scene.camera = cam
cam.location = (-78, -2, 2.4); cam.rotation_euler = (math.radians(90), 0, math.radians(-90)); cam.data.lens = 22
scene.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE_NEXT"
scene.render.resolution_x, scene.render.resolution_y = 1600, 900
scene.render.filepath = f"{out}/preview.png"
scene.view_settings.view_transform = "AgX"
bpy.ops.render.render(write_still=True)
