# blender -b -P templates.py -- <outdir>   Builds full-plot building templates (30x30 footprint, centered), exports FBX + preview.
import bpy, math, sys, random, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citylib as L
from citylib import B
out = sys.argv[sys.argv.index("--") + 1]; os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); scene = bpy.context.scene
for fn, nm in [(L.tex_tenement, "tenement"), (L.tex_corp, "corp"), (L.tex_industrial, "industrial"), (L.tex_concrete, "concrete")]:
    img = (fn)(f"{out}/tex_{nm}.png")
    # reload saved image for materials
for nm in ["tenement", "corp", "industrial", "concrete"]:
    L.mk_mat("tex_" + nm, image=bpy.data.images.load(f"{out}/tex_{nm}.png"), rough=.85)
L.mk_mat("trim", (.12, .12, .13), rough=.9); L.mk_mat("metal", (.07, .075, .08), rough=.45, metal=.9)
L.mk_mat("rust", (.30, .13, .06), rough=.9, metal=.3); L.mk_mat("ac", (.5, .51, .53), rough=.6, metal=.5)
L.mk_mat("shade", (.02, .02, .025), rough=.5)
L.mk_mat("glow_a", (1, .45, .1), emit=7); L.mk_mat("glow_b", (.1, .9, 1), emit=7); L.mk_mat("glow_c", (1, .1, .55), emit=7)
FH = 4.0
N = [(0, 1), (1, 0), (0, -1), (-1, 0)]            # outward normals for faces 0..3

class Mass:
    def __init__(s, cx, cy, w, d, z0, floors): s.cx, s.cy, s.w, s.d, s.z0, s.fl = cx, cy, w, d, z0, floors; s.h = floors * FH
    def face(s, f, u, z, out=0.0):
        nx, ny = N[f]; half = (s.d if f % 2 == 0 else s.w) / 2; tx, ty = ny, -nx
        return (s.cx + nx * (half + out) + tx * u, s.cy + ny * (half + out) + ty * u, s.z0 + z, math.atan2(ty, tx))
    def fw(s, f): return s.w if f % 2 == 0 else s.d

def wall(b, m, mat, base_tex=True):
    b.box(mat, m.cx, m.cy, m.z0, m.w, m.d, m.h)
    b.box("tex_concrete", m.cx, m.cy, m.z0 + m.h, m.w + .8, m.d + .8, .7)          # parapet cap
    b.box("trim", m.cx, m.cy, m.z0 + m.h + .7, m.w - .6, m.d - .6, .35)

def fbox(b, mat, m, f, u, z, width, out, h, off=0.0):
    x, y, zz, rot = m.face(f, u, z, off + out / 2); b.box(mat, x, y, zz, width, out, h, rot)

def sills(b, m, f, rng, skip_ground=True):
    bays = max(1, int(m.fw(f) // 8))
    for fl in range(1 if skip_ground else 0, m.fl):
        for k in range(bays):
            u = (k - (bays - 1) / 2) * 8
            fbox(b, "trim", m, f, u, fl * FH + .62, 6.4, .7, .28)                      # sill
            fbox(b, "trim", m, f, u, fl * FH + 3.05, 6.4, .45, .3)                     # lintel

def balcony(b, m, f, u, fl, rng):
    z = fl * FH
    fbox(b, "trim", m, f, u, z, 6.2, 2.6, .3)
    for k in range(5): fbox(b, "metal", m, f, u - 3 + k * 1.5, z + .3, .08, .08, 2.2, 2.45)   # front posts
    fbox(b, "metal", m, f, u, z + 2.45, 6.2, .1, .1, 2.5); fbox(b, "metal", m, f, u, z + 1.3, 6.2, .08, .08, 2.5)
    for sgn in (-1, 1):
        for k in range(3): fbox(b, "metal", m, f, u + sgn * 3.05, z + .3, .08, .08, 2.2, .3 + k * 1.0)
        fbox(b, "metal", m, f, u + sgn * 3.05, z + 2.45, .1, 2.5, .1, 0)
    if rng.random() < .5: fbox(b, "shade", m, f, u, z + 2.5, 6.4, 2.6, .12, 0)            # cage roof

def ac(b, m, f, u, fl):
    fbox(b, "ac", m, f, u, fl * FH + .1, 2.1, 1.5, 1.4, .3); fbox(b, "shade", m, f, u, fl * FH + .2, 1.5, .25, 1.0, 1.75)
    fbox(b, "metal", m, f, u, fl * FH - .1, 2.4, 1.6, .15, .1)

def pipe(b, m, f, u, rng):
    x, y, z, rot = m.face(f, u, 0, .45); b.cyl("rust", x, y, m.z0, .3, m.h, 8)
    for k in range(int(m.fl / 2)): x2, y2, z2, _ = m.face(f, u, k * 2 * FH + 1.5, .45); b.cyl("metal", x2, y2, z2, .4, .35, 8)

def neon_sign(b, m, f, u, z, w, h, rng, plate=True):
    fbox(b, "metal", m, f, u, z, w, .5, h, .3)
    fbox(b, "glow_a", m, f, u, z, w, .15, .18, .85); fbox(b, "glow_a", m, f, u, z + h - .18, w, .15, .18, .85)
    fbox(b, "glow_a", m, f, u - w / 2 + .09, z, .18, .15, h, .85); fbox(b, "glow_a", m, f, u + w / 2 - .09, z, .18, .15, h, .85)
    cells = max(2, int(w // 2.2)); cw = (w - .8) / cells
    for c in range(cells):
        ux = u - w / 2 + .4 + (c + .5) * cw; g = "glow_b" if rng.random() < .6 else "glow_c"
        for _ in range(rng.randint(2, 4)):
            if rng.random() < .5: fbox(b, g, m, f, ux + rng.uniform(-cw * .3, cw * .3), z + .5 + rng.random() * (h - 1.4), cw * .7, .12, .16, .75)
            else: fbox(b, g, m, f, ux + rng.uniform(-cw * .3, cw * .3), z + .5, .16, .12, rng.uniform(1, h - 1), .75)

def roof_junk(b, m, rng, shanty=True):
    top = m.z0 + m.h + 1.05
    for _ in range(rng.randint(3, 6) if shanty else 1):
        x = m.cx + rng.uniform(-m.w / 2 + 3, m.w / 2 - 3); y = m.cy + rng.uniform(-m.d / 2 + 3, m.d / 2 - 3)
        s = (rng.uniform(3, 6.5), rng.uniform(3, 6.5), rng.uniform(2.4, 3.6)); r = rng.uniform(0, .5)
        b.box("rust" if rng.random() < .6 else "metal", x, y, top, s[0], s[1], s[2], r); b.box("trim", x, y, top + s[2], s[0] + .6, s[1] + .6, .25, r)
        if rng.random() < .5: b.box("glow_a", x, y - s[1] / 2 - .05, top + 1, 1.0, .12, .8, r)
    x = m.cx + rng.uniform(-6, 6); y = m.cy + rng.uniform(-6, 6)
    b.cyl("rust", x, y, top + 2.5, 1.6, 3.4, 12); b.cyl("metal", x, y, top + 5.9, 1.0, .5, 12)
    for sx in (-1.2, 1.2):
        for sy in (-1.2, 1.2): b.box("metal", x + sx, y + sy, top, .2, .2, 2.5)
    for _ in range(3): b.cyl("metal", m.cx + rng.uniform(-10, 10), m.cy + rng.uniform(-10, 10), top, .08, rng.uniform(5, 12), 6)

def ground_shops(b, m, rng, faces=(0, 1, 2, 3)):
    for f in faces:
        bays = max(1, int(m.fw(f) // 8))
        for k in range(bays):
            u = (k - (bays - 1) / 2) * 8
            fbox(b, "shade", m, f, u, 0, 6.6, .3, 3.4, 0)                                   # shop opening
            fbox(b, "metal", m, f, u, 3.4, 7, .5, .6, 0)                                    # shutter box
            fbox(b, "glow_a" if rng.random() < .5 else "glow_b", m, f, u + rng.uniform(-2, 2), .8, rng.uniform(1.5, 3.5), .12, rng.uniform(.6, 1.6), .3)
            tilt = rng.random() < .6
            if tilt: fbox(b, "rust" if rng.random() < .5 else "trim", m, f, u, 3.8, 7.4, 2.4, .18, 0)
            for sx in (-3.6, 3.6): fbox(b, "trim", m, f, u + sx, 0, .8, 1.0, 3.8, 0)

def tenement(rng, p):
    b = B(p["name"]); F = p["floors"]
    A = Mass(0, 0, rng.uniform(26, 29), rng.uniform(24, 28), .6, F); wall(b, A, "tex_tenement")
    masses = [A]
    if p.get("annex"):
        fl = max(3, F // 2); w, d = rng.uniform(11, 15), rng.uniform(9, 12)
        sx, sy = rng.choice([-1, 1]), rng.choice([-1, 1])
        Bm = Mass(sx * (A.w / 2 - w / 2 + 1.5), sy * (A.d / 2 - d / 2 + 1.5), w, d, .6, fl)
        Bm.cx = max(-15 + w / 2, min(15 - w / 2, Bm.cx)); Bm.cy = max(-15 + d / 2, min(15 - d / 2, Bm.cy)); wall(b, Bm, "tex_tenement"); masses.append(Bm)
    if p.get("overhang"):                                                                    # cantilever slab at floor 3
        b.box("trim", A.cx, A.cy, .6 + 3 * FH - .3, A.w + 2.4, A.d + 2.4, .6)
    for m in masses:
        for f in range(4):
            sills(b, m, f, rng)
            bays = max(1, int(m.fw(f) // 8))
            for fl in range(1, m.fl):
                for k in range(bays):
                    u = (k - (bays - 1) / 2) * 8
                    r = rng.random()
                    if r < p["balc"]: balcony(b, m, f, u, fl, rng)
                    elif r < p["balc"] + p["ac"]: ac(b, m, f, u + rng.uniform(-1.5, 1.5), fl)
            for _ in range(p["pipes"]): pipe(b, m, f, rng.uniform(-m.fw(f) / 2 + 1, m.fw(f) / 2 - 1), rng)
        ground_shops(b, m, rng)
    for f in rng.sample(range(4), 2): neon_sign(b, A, f, rng.uniform(-6, 6), rng.randint(2, 4) * FH + 1, rng.uniform(5, 9), rng.uniform(3, 4.5), rng)
    roof_junk(b, A, rng)
    return b

def corp(rng, p):
    b = B(p["name"]); F = p["floors"]; w = rng.uniform(22, 26)
    base = Mass(0, 0, 28, 28, .6, 3); b.box("tex_concrete", 0, 0, .6, 28, 28, 3 * FH); b.box("trim", 0, 0, .6 + 3 * FH, 29, 29, .6)
    for f in range(4):
        for k in range(-3, 4): fbox(b, "glow_b", base, f, k * 3.6, .2, .25, .2, 3 * FH - .4, 0)
    tiers = p["tiers"]; z = .6 + 3 * FH + .6; cur = w
    for t in range(tiers):
        fl = max(4, int(F / tiers)); m = Mass(rng.uniform(-1, 1), rng.uniform(-1, 1), cur, cur, z, fl)
        b.box("tex_corp", m.cx, m.cy, z, m.w, m.d, m.h)
        for f in range(4):
            for k in (-1, 1): fbox(b, "trim", m, f, k * m.fw(f) / 2 * .5, 0, .5, .8, m.h, 0)    # fins
            fbox(b, "glow_b", m, f, 0, m.h * .5, 1.0, .25, m.h * .45, .1)
        for e in range(0, fl, 3): b.box("glow_b" if p["hue"] == "b" else "glow_c", m.cx, m.cy, z + e * FH, m.w + .5, m.d + .5, .22)
        z += m.h; b.box("trim", m.cx, m.cy, z, m.w + 1, m.d + 1, .6); z += .6; cur *= .78
    b.cyl("metal", 0, 0, z, .6, 22, 8); b.box("glow_c", 0, 0, z + 22, 1.2, 1.2, 1.2)
    top = Mass(0, 0, w, w, .6 + 3 * FH + .6, F)
    neon_sign(b, base, rng.randint(0, 3), 0, 6.5, 12, 5, rng)
    return b

def fabplant(rng, p):
    b = B(p["name"]); h = Mass(0, -6, 28, 16, .6, p["floors"]); wall(b, h, "tex_industrial")
    for k in range(5): b.box("trim", -11.2 + k * 5.6, -6, .6 + h.h + .7, .5, 16.6, 1.6, 0)
    for k in range(p["stacks"]):
        x = -10 + k * 20 / max(1, p["stacks"] - 1); hh = rng.uniform(18, 30)
        b.cyl("rust", x, 8, .6, 1.9, hh, 12); b.cyl("glow_a", x, 8, .6 + hh, 2.1, .5, 12)
        for q in range(3): b.cyl("metal", x, 8, .6 + hh * (.25 + q * .25), 2.1, .4, 12)
    for t in range(p["tanks"]):
        x = -9 + t * 18; r = rng.uniform(4.2, 5.4); hh = rng.uniform(9, 14)
        b.cyl("rust", x, 8.5, .6, r, hh, 16); b.cyl("glow_a", x, 8.5, .6 + hh * .6, r + .15, .4, 16); b.cyl("metal", x, 8.5, .6 + hh, r - .5, 1.0, 16)
    for k in range(3):                                                                         # pipe rack
        z = 2.5 + k * 1.2; b.box("rust", 0, 1.8, z, 26, .5, .5); b.box("metal", 0, 2.6, z, 26, .4, .4)
    for x in (-12, -4, 4, 12): b.box("metal", x, 2.2, .6, .5, 1.6, 6.5)
    for k in range(4): fbox(b, "shade", h, 2, (k - 1.5) * 6.5, 0, 4.4, .3, 4.4, 0); fbox(b, "glow_a", h, 2, (k - 1.5) * 6.5, 4.8, 3.6, .15, .3, .2)
    neon_sign(b, h, 2, 0, 6.5, 10, 3.5, rng)
    return b

def arcade(rng, p):
    b = B(p["name"]); F = p["floors"]; gap = 7
    mA = Mass(0, -(gap / 2 + 9.5), 29, 19, .6, F); mB = Mass(0, gap / 2 + 9.5, 29, 19, .6, F)
    wall(b, mA, "tex_tenement"); wall(b, mB, "tex_tenement")
    b.box("trim", 0, 0, .6 + 2 * FH, 29, gap + 1, .6)                                         # bridge over lane
    for k in range(-4, 5): b.cyl("glow_a", k * 3.4, 0, 6.6, .5, .8, 8)                          # lanterns
    for m in (mA, mB):
        for f in (0, 1, 2, 3):
            sills(b, m, f, rng)
            bays = max(1, int(m.fw(f) // 8))
            for fl in range(1, m.fl):
                for k in range(bays):
                    u = (k - (bays - 1) / 2) * 8; r = rng.random()
                    if r < p["balc"]: balcony(b, m, f, u, fl, rng)
                    elif r < p["balc"] + .3: ac(b, m, f, u, fl)
        ground_shops(b, m, rng)
        roof_junk(b, m, rng)
    for k in range(-3, 4): b.box("trim", k * 4.4, 0, .6, .7, .7, 6.4)
    neon_sign(b, mA, 0, 0, 7, 12, 4, rng)
    return b

TEMPLATES = {
 "Tenement": (tenement, [dict(floors=10, annex=1, overhang=1, balc=.35, ac=.35, pipes=2), dict(floors=13, annex=0, overhang=0, balc=.2, ac=.5, pipes=3), dict(floors=8, annex=1, overhang=0, balc=.5, ac=.2, pipes=1)]),
 "CorpTower": (corp, [dict(floors=24, tiers=3, hue="b"), dict(floors=30, tiers=4, hue="c"), dict(floors=20, tiers=2, hue="b")]),
 "FabPlant": (fabplant, [dict(floors=2, stacks=3, tanks=0), dict(floors=3, stacks=2, tanks=2), dict(floors=2, stacks=0, tanks=3)]),
 "MarketArcade": (arcade, [dict(floors=5, balc=.3), dict(floors=7, balc=.2), dict(floors=4, balc=.4)]),
}
sel_views = ["Tenement1", "Tenement2", "CorpTower1", "FabPlant2", "MarketArcade1"]
if "--only" in sys.argv: sel = sys.argv[sys.argv.index("--only") + 1].split(",")
else: sel = list(TEMPLATES)
built, report, gx = {}, {}, 0
def gx_off(nm): return list(TEMPLATE_ORDER).index(nm) * 45
for T in sel:
    gen, vars_ = TEMPLATES[T]
    for vi, p in enumerate(vars_):
        p = dict(p); p["name"] = f"{T}{vi + 1}"
        rng = random.Random(hash(p["name"]) & 0xffff + 7)
        rng = random.Random(sum(ord(c) * (i + 3) for i, c in enumerate(p["name"])))
        b = gen(rng, p); objs = b.build(scene); built[p["name"]] = objs; report[p["name"]] = {"tris": b.tris(), "meshes": len(objs)}
        for o in objs: o.location.x += gx
        bpy.context.view_layer.update(); gx += 45
TEMPLATE_ORDER = list(built)
print(json.dumps(report))
mani = {}
for nm, objs in built.items():
    mani[nm] = {}
    for o in objs:
        vs = [o.matrix_world @ v.co for v in o.data.vertices]; k = o.name
        mani[nm][k] = [[min(v[i] for v in vs) - (0 if i != 0 else gx_off(nm)) for i in range(3)] + [max(v[i] for v in vs) - (0 if i != 0 else gx_off(nm)) for i in range(3)]]
json.dump(mani, open(f"{out}/manifest.json", "w"))
# export per template (move back to origin first)
gx = 0
for name, objs in built.items():
    for o in objs: o.location.x -= 0
for i, (name, objs) in enumerate(built.items()):
    for o in objs: o.location.x -= i * 45
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.fbx(filepath=f"{out}/{name}.fbx", use_selection=True, axis_up="Y", axis_forward="-Z", path_mode="COPY", embed_textures=True, apply_unit_scale=True)
    for o in objs: o.location.x += i * 45
# preview: all templates in a row, three-quarter view, night
def light(kind, loc, e, col, size=1):
    d = bpy.data.lights.new("l", kind); d.energy = e; d.color = col
    if kind == "SUN": d.angle = .5
    o = bpy.data.objects.new("l", d); o.location = loc; scene.collection.objects.link(o); return o
bpy.ops.mesh.primitive_plane_add(size=1200, location=(0, 0, 0)); g = bpy.context.object; L.mk_mat("ground", (.025, .027, .035), rough=.25); g.data.materials.append(L.MATS["ground"])
sun = light("SUN", (0, 0, 50), 1.2, (.5, .6, 1)); sun.rotation_euler = (math.radians(55), 0, math.radians(30))
for i in range(len(built)):
    light("POINT", (i * 45 - 12, -26, 5), 12000, (1, .3, .5)); light("POINT", (i * 45 + 12, 26, 5), 12000, (.2, .9, 1))
w = bpy.data.worlds.new("w"); scene.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.03, .04, .07, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); scene.collection.objects.link(cam); scene.camera = cam
scene.render.engine = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items if "EEVEE" in e.identifier][0]
scene.render.resolution_x, scene.render.resolution_y = 1500, 1000; scene.view_settings.view_transform = "AgX"
names = list(built)
def shot(name, idx, dist=48, h=16, tz=14, ang=35):
    cx = idx * 45
    cam.location = (cx + dist * math.sin(math.radians(ang)), -dist * math.cos(math.radians(ang)), h); tgt.location = (cx, 0, tz); cam.data.lens = 32
    scene.render.filepath = f"{out}/view_{name}.png"; bpy.ops.render.render(write_still=True)
tgt = bpy.data.objects.new("t", None); scene.collection.objects.link(tgt)
c = cam.constraints.new("TRACK_TO"); c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
for nm in sel_views:
    shot(nm, names.index(nm), **({"dist": 70, "h": 30, "tz": 28} if nm.startswith("Corp") else {}))
