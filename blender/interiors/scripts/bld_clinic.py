"""Building: abandoned neighbourhood clinic (checklist: 2x2 tiles = 80x80 plot, built 2 floors, no basement).
Run: blender -b --factory-startup --python-exit-code 3 -P bld_clinic.py [-- --norender] [-- --fast] [-- --cams=a,b]
Footprint x[-33,33] y[-30,30] (centre lines of the shell), shell T=1.5. Ground floor top z=0, upper slab top z=12,
roof slab top z=24. Entrance on the south face (y=-30) at x=-10. Stairs climb +y at x 25.5..31.5 from y=3.6.
Prop front direction is -y at yaw 0 (yaw 90 faces +x, 180 faces +y, -90 faces -x).
"""
import sys, pathlib, math, random, json
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import bpy
import numpy as np
from mathutils import Vector
import ilib as L
import facade as F

ID = "clinic"
FAST = "--fast" in sys.argv
NOR = "--norender" in sys.argv
R = random.Random(21)
X0, X1, Y0, Y1 = -33.0, 33.0, -30.0, 30.0
T, TP, H = 1.5, 1.0, 11.0
ZU, ZT, ZR = 12.0, 23.0, 24.0          # upper slab top, upper ceiling underside, roof top
DH = 7.5
XI0, XI1, YI0, YI1 = X0 + T / 2, X1 - T / 2, Y0 + T / 2, Y1 - T / 2     # inner faces of the shell

L.reset(); L.OUT = L.ROOT

# ---------------------------------------------------------------- materials
def soft_decal(name, base, seed, dark=.4, amt=1.0, desat=.3):
    """Soft irregular-edged decal (copy of the corridor version; ilib's blob has visible rectangular edges)."""
    if name in L._mats: return L._mats[name]
    alb, rough, nor = L._texset(base)
    yy, xx = np.mgrid[-1:1:L.TEX * 1j, -1:1:L.TEX * 1j].astype(np.float32)
    rr = np.sqrt(xx ** 2 + yy ** 2) + (L.noise(seed, 3) - .5) * .8 + (L.noise(seed + 1, 14) - .5) * .25
    a = L._ss(.95, .5, rr) * amt * (.55 + .45 * L.noise(seed + 2, 8))
    rgba = np.concatenate([L.grade(alb, desat, dark), a[..., None]], 2)
    pa, ia = L._save(rgba, f"{name}_albedo")
    pr, ir = L._save(np.repeat(rough[..., None], 3, 2), f"{name}_roughness", True)
    pn, inn = L._save(nor, f"{name}_normal", True)
    M = L._material(name, ia, ir, inn, alpha=True)
    M["maps"] = json.dumps({"color": str(pa.relative_to(L.OUT)), "roughness": str(pr.relative_to(L.OUT)), "normal": str(pn.relative_to(L.OUT))})
    M["alpha"] = True; L._mats[name] = M
    return M


facade = L.mat("cl_facade", "concrete_panels", over="dirty_concrete", over_amt=.3, wet=.8, seed=3, desat=.6, dark=.42, tint=(.94, 1.0, .93))
plast = L.mat("cl_plaster", "worn_cracked_plaster", over="peeling_painted_wall", over_amt=.38, seed=5, desat=.55, dark=.6, tint=(.93, 1.0, .92))
dado = L.mat("cl_dado", "long_white_tiles", over="dirty_concrete", over_amt=.35, seed=8, desat=.6, dark=.5, tint=(.92, 1.0, .93))
concr = L.mat("cl_concrete", "concrete_wall_008", over="concrete_moss", over_amt=.35, wet=.4, seed=6, desat=.5, dark=.55, tint=(.9, 1.0, .9))
ceil = L.mat("cl_ceiling", "painted_concrete", over="dirty_concrete", over_amt=.45, seed=2, desat=.5, dark=.55)
fl_wait = L.mat("cl_fl_wait", "floor_tiles_02", over="dirty_concrete", over_amt=.3, wet=.5, seed=13, desat=.6, dark=.55, tint=(.92, 1.0, .92))
fl_lino = L.mat("cl_fl_lino", "old_linoleum_flooring_01", over="concrete_moss", over_amt=.16, wet=.6, seed=4, desat=.6, dark=.55, tint=(.92, 1.0, .92))
fl_tile = L.mat("cl_fl_tile", "dirty_tiles", over="concrete_moss", over_amt=.2, wet=.5, seed=17, desat=.55, dark=.5, tint=(.92, 1.0, .92))
fl_wood = L.mat("cl_fl_wood", "wood_planks_dirt", over="concrete_moss", over_amt=.15, wet=.4, seed=19, desat=.5, dark=.6)
fl_conc = L.mat("cl_fl_conc", "damaged_concrete_floor", over="concrete_moss", over_amt=.25, wet=.6, seed=7, desat=.65, dark=.5, tint=(.9, 1.0, .92))
metal = L.mat("cl_metal", "rusty_metal_02", seed=6, desat=.6, dark=.45, metal=.5, rough_add=.1)
wood = L.mat("cl_wood", "wood_peeling_paint_weathered", seed=9, desat=.5, dark=.55)
boards = L.mat("cl_boards", "wood_planks_dirt", seed=23, desat=.5, dark=.45)
clad = L.mat("cl_clad", "box_profile_metal_sheet", seed=33, desat=.6, dark=.45, metal=.5, wet=.4)
debris = L.mat("cl_debris", "concrete_debris", over="rubble", over_amt=.5, seed=4, desat=.5, dark=.5)
rebarm = L.mat("cl_rebar", "rebar_reinforced_concrete", seed=6)
signm = L.mat("cl_signbd", "peeling_painted_wall", seed=31, desat=.5, dark=.5, tint=(.8, .95, .85))
signg = L.mat("cl_signg", "peeling_painted_wall", seed=32, desat=.45, dark=.55, tint=(.45, .85, .55))
mattress = L.mat("cl_mattress", "decrepit_wallpaper", seed=5, desat=.8, dark=.35, tint=(.9, .95, .85))
counterm = L.mat("cl_counter", "wood_peeling_paint_weathered", seed=14, desat=.55, dark=.5, tint=(.85, 1.0, .9))
groundm = L.mat("cl_ground", "concrete_moss", over="dirty_concrete", over_amt=.4, seed=33, desat=.6, dark=.22)
moss = [L.decal_mat("cl_moss_a", "concrete_moss", seed=11, fade="bottom", amt=.55), L.decal_mat("cl_moss_b", "concrete_moss", seed=19, fade="bottom", amt=.4)]
stain = [L.decal_mat("cl_stain_a", "dirty_concrete", seed=12, fade="top", amt=.45, dark=.3), L.decal_mat("cl_stain_b", "dirty_concrete", seed=17, fade="top", amt=.6, dark=.35)]
grime_d = soft_decal("cl_grime", "dirty_concrete", seed=25, dark=.2, amt=.75)
leaves_d = soft_decal("cl_leaves", "dry_decay_leaves", seed=13, dark=.8, amt=.9)
mossblob = soft_decal("cl_mossblob", "concrete_moss", seed=31, dark=.7, amt=.6, desat=.35)
brickpatch = soft_decal("cl_platepatch", "metal_plate", seed=41, dark=.5, amt=.9, desat=.5)
sheetm = L.mat("cl_sheet", "corrugated_iron_03", over="rusty_metal_02", over_amt=.45, seed=27, desat=.6, dark=.5, metal=.35, tint=(.95, .95, .9))
cloth = L.mat("cl_cloth", "decrepit_wallpaper", seed=7, desat=.85, dark=.45, tint=(.85, .92, .85))
tarp = L.mat("cl_tarp", "decrepit_wallpaper", seed=9, desat=.8, dark=.4, tint=(.7, .9, .95))
markm = L.mat("cl_mark", "rusty_metal_02", seed=12, desat=.5, dark=.55, tint=(1.0, .55, .45))
leaf = L.ivy_mat()
stem = L.prop_mat("weed_plant_02", "weed_plant_02", L._gltf_maps("weed_plant_02")["weed_plant_02"], desat=.4, dark=.6)


# ---------------------------------------------------------------- prop helpers
def seed_kit(aid, keep, budget, **weather):
    """Kit asset with variants side by side: keep only the wanted nodes and pre-seed ilib's prototype cache."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(next((L.RAW / aid).glob("*.gltf"))))
    newn = [o.name for o in bpy.data.objects if o not in before]
    for n in newn:
        o = bpy.data.objects[n]
        if o.type == "MESH" and not keep(n): bpy.data.objects.remove(o)
    new = [bpy.data.objects[n] for n in newn if n in bpy.data.objects]
    meshes = [o for o in new if o.type == "MESH"]
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes: o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    if len(meshes) > 1: bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    for n in newn:
        if n in bpy.data.objects and n != ob.name: bpy.data.objects.remove(bpy.data.objects[n])
    ob.scale = [x * L.S for x in ob.scale]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    vs = np.array([v.co[:] for v in ob.data.vertices]); lo, hi = vs.min(0), vs.max(0)
    ob.data.transform(__import__("mathutils").Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2])))
    tris = sum(len(q.vertices) - 2 for q in ob.data.polygons)
    if tris > budget:
        md = ob.modifiers.new("dec", "DECIMATE"); md.ratio = budget / tris
        bpy.ops.object.modifier_apply(modifier="dec")
    maps = L._gltf_maps(aid)
    for slot in ob.material_slots:
        base = slot.material.name.split(".")[0] if slot.material else next(iter(maps))
        slot.material = L.prop_mat(aid, base if base in maps else next(iter(maps)), maps[base] if base in maps else next(iter(maps.values())), **weather)
    ob.name = f"proto_{aid}"; ob.hide_render = ob.hide_viewport = True
    ob.users_collection[0].objects.unlink(ob)
    L._proto[aid] = ob


seed_kit("metal_trash_can", lambda n: n.startswith("metal_trash_can") and "rust" not in n and "lid" not in n, 450, grime=.6)
seed_kit("vintage_crutches_01", lambda n: n.endswith("crutch01"), 300, grime=.4)
BUD = {"old_bed_frame": 550, "vintage_day_bed": 1500, "wheelchair_01": 1300, "drawer_cabinet": 350, "painted_wooden_cabinet_02": 700,
       "metal_office_desk": 700, "sofa_02": 1600, "wooden_table_02": 400, "plastic_monobloc_chair_01": 380, "SchoolChair_01": 380,
       "caged_hanging_light": 1200, "fern_02": 220, "weed_plant_02": 140, "moss_01": 150, "trashbag": 300, "clipboard": 80,
       "medical_box": 120, "fire_alarm": 250, "mounted_fluorescent_lights": 80, "vintage_crutches_01": 300, "metal_trash_can": 450}


def P(aid, loc, yaw=0.0, **k):
    k.setdefault("budget", BUD.get(aid, 3000))
    if aid in ("mounted_fluorescent_lights",): k.setdefault("keep", ["_a"])
    loc = tuple(loc) + (0.0,) * (3 - len(loc))
    return L.prop(aid, loc, yaw, **k)


# ---------------------------------------------------------------- geometry helpers
def cyl(name, p0, p1, r, m, verts=14, ceiling=False):
    return L.cyl(name, p0, p1, r, m, verts, ceiling)


def hpick(obs, p, ax):
    """Wall span object whose long axis (local x) covers coordinate p along world axis ax (0=x,1=y)."""
    return next(o for o in obs if o.dimensions[0] > 1.5 and abs(o.location[ax] - p) <= o.dimensions[0] / 2)


def ops_c(c_w_bot_top, a0):
    return [(c - w / 2 - a0, w, b, t) for c, w, b, t in c_w_bot_top]


SHELL = {}


def shell_wall(side, z0, h, wins, tag):
    """Shell wall on one side at floor z0. wins: [(centre, width, bot, top)] along the wall."""
    if side in "SN":
        y = Y0 if side == "S" else Y1
        a, b = (X0 - T / 2, y), (X1 + T / 2, y); a0 = a[0]
    else:
        x = X0 if side == "W" else X1
        a, b = (x, Y0 + T / 2), (x, Y1 - T / 2); a0 = a[1]
    obs = L.wall(f"sh{side}{tag}", a, b, h, T, facade, openings=ops_c(sorted(wins), a0), z0=z0)
    SHELL[(side, tag)] = obs
    return obs


def lining(side, z0, doors, tag):
    """Tiled dado on the inner face of a shell wall (4 studs high), so the exterior stays plaster."""
    d = .125 + T / 2
    if side == "S": a, b, a0 = (XI0, Y0 + d), (XI1, Y0 + d), XI0
    elif side == "N": a, b, a0 = (XI0, Y1 - d), (XI1, Y1 - d), XI0
    elif side == "W": a, b, a0 = (X0 + d, YI0), (X0 + d, YI1), YI0
    else: a, b, a0 = (X1 - d, YI0), (X1 - d, YI1), YI0
    L.wall(f"lin{side}{tag}", a, b, 4.0, .25, dado, openings=ops_c(sorted(doors), a0), z0=z0, collide=False)


def part(name, a, b, doors, z0=0.0, w=5):
    """Interior partition: tiled dado band 0-4 + plaster band above, casings on the openings. doors: [(centre, width)]."""
    ax = 0 if abs(b[0] - a[0]) > abs(b[1] - a[1]) else 1
    ops = [(c - dw / 2 - a[ax], dw, 0, DH) for c, dw in doors]
    L.wall(name + "_lo", a, b, 4.0, TP, dado, openings=ops, z0=z0, trim=metal)
    L.wall(name + "_up", a, b, H - 4, TP, plast, openings=[(o, dw, 0, t - 4) for o, dw, bo, t in ops], z0=z0 + 4)


NRM = {"S": (0, -1), "N": (0, 1), "W": (-1, 0), "E": (1, 0)}


def window_set(side, c, z0, w=5, bot=4.5, top=8.5, board=None):
    """Frame, sill, lintel and (usually) planks nailed across the outside of one opening."""
    nx, ny = NRM[side]; yaw = 0 if side in "SN" else 90
    line = (Y0 if side == "S" else Y1) if side in "SN" else (X0 if side == "W" else X1)
    def pos(t, n):   # t along wall, n outward from the wall centre line
        return (c + t, line + n) if side in "SN" else (line + n, c + t)
    def bx(nm, t, n, zc, sx, sd, sz, m, bev=0, **kw):
        p = pos(t, n * (1 if side in "NE" else -1)); return L.box(f"{nm}", (p[0], p[1], z0 + zc), (sx, sd, sz), m, yaw, False, bev, **kw)
    hh = top - bot; zm = (bot + top) / 2; fr = .4
    bx(f"{side}{int(c)}{int(z0)}_ft", 0, .15, top - fr / 2, w, .9, fr, metal)
    bx(f"{side}{int(c)}{int(z0)}_fb", 0, .15, bot + fr / 2, w, .9, fr, metal)
    bx(f"{side}{int(c)}{int(z0)}_fl", -w / 2 + fr / 2, .15, zm, fr, .9, hh, metal)
    bx(f"{side}{int(c)}{int(z0)}_fr", w / 2 - fr / 2, .15, zm, fr, .9, hh, metal)
    bx(f"{side}{int(c)}{int(z0)}_fm", 0, .15, zm, fr * .6, .6, hh, metal)
    bx(f"{side}{int(c)}{int(z0)}_sill", 0, T / 2 + .25, bot - .2, w + 1.4, 1.2, .4, concr, .03)
    bx(f"{side}{int(c)}{int(z0)}_head", 0, T / 2 + .1, top + .25, w + 1.0, .9, .5, concr, .03)
    if board is None: board = R.random() < .78
    if board:
        n = R.choice([2, 3, 3, 4]); zs = sorted(R.sample([bot + .5, bot + 1.4, bot + 2.3, bot + 3.1, bot + 3.7], n))
        for i, zc in enumerate(zs):
            p = pos(R.uniform(-.3, .3), (T / 2 + .2 + i * .02) * (1 if side in "NE" else -1))
            ob = L.box(f"{side}{int(c)}{int(z0)}_pl{i}", (p[0], p[1], z0 + zc), (w + R.uniform(.4, 1.6), .22, R.uniform(.8, 1.05)), boards, yaw, False, 0)
            ob.rotation_euler.y = math.radians(R.uniform(-7, 7))


def wdecal(name, side, c, zc, size, m, off=.05):
    nx, ny = NRM[side]; yaw = {"S": 0, "E": 90, "N": 180, "W": -90}[side]
    line = (Y0 if side == "S" else Y1) if side in "SN" else (X0 if side == "W" else X1)
    p = (c, line + ny * (T / 2 + off), zc) if side in "SN" else (line + nx * (T / 2 + off), c, zc)
    bpy.ops.mesh.primitive_plane_add(size=1, location=p)
    ob = bpy.context.active_object; ob.name = name; ob.scale = (size[0], size[1], 1)
    ob.rotation_euler = (math.radians(90), 0, math.radians(yaw)); ob.data.materials.append(m)
    return ob


def floor_box(name, x0, x1, y0, y1, z, m, thick=1.0, collide=True):
    return L.box(name, ((x0 + x1) / 2, (y0 + y1) / 2, z - thick / 2), (x1 - x0, y1 - y0, thick), m, bevel=0, collide=collide)


def rubble(name, c, r, k, seed, smin=.4, smax=1.8):
    return L.rubble(name, c, r, k, debris, seed=seed, smin=smin, smax=smax)


def fixture(name, x, y, z, dead_tilt=0.0, along="x"):
    """Dead fluorescent strip: housing box + scanned tube, hung under the ceiling."""
    yaw = 0 if along == "x" else 90
    h = L.box(name, (x, y, z), (4.4, .9, .35), metal, yaw, False, 0); h["ceiling"] = True
    h.rotation_euler.x = math.radians(dead_tilt)
    t = P("mounted_fluorescent_lights", (x, y, z - .35), yaw=yaw, scale=1.4); t["ceiling"] = True


# ---------------------------------------------------------------- ground (render only) + exterior apron
g = L.box("ground", (0, 0, -.55), (420, 420, 1), groundm, bevel=0, collide=False); g["render_only"] = True
floor_box("apron", -24, 4, -44, Y0 - T / 2, 0, concr, collide=True)
floor_box("apron_walk", 4, 30, -36, Y0 - T / 2, 0, concr, thick=.6, collide=True)

# ---------------------------------------------------------------- floors, slabs
# ground floor finishes (collidable slabs, top at 0)
floor_box("fl_wait", X0, 12, Y0, -6, 0, fl_wait)
floor_box("fl_admin", 12, X1, Y0, -6, 0, fl_wood)
floor_box("fl_corr", X0, X1, -6, 2, 0, fl_lino)
floor_box("fl_er1", X0, -13, 2, Y1, 0, fl_tile)
floor_box("fl_er2", -13, 5, 2, Y1, 0, fl_tile)
floor_box("fl_er3", 5, 17, 2, Y1, 0, fl_conc)
floor_box("fl_stair", 17, X1, 2, Y1, 0, fl_conc)
STAIR_HOLE = (25.5, X1 - T / 2, 2.6, 22.3)
slabU = L.slab("slabU", X0 - T / 2, X1 + T / 2, Y0 - T / 2, Y1 + T / 2, ZU, 1.0, ceil, holes=[STAIR_HOLE])
for o in slabU: o["ceiling"] = True
roof = L.box("roof", (0, 0, ZT + .5), (X1 - X0 + T, Y1 - Y0 + T, 1.0), concr, bevel=0); roof["ceiling"] = True
L.hole(roof, (X0 + 5.5, Y1 - 5.5, ZT + .5), 6.6, seed=4, depth=4.5)
# upper-floor finishes (visual only: the slab above already collides)
def fin(name, x0, x1, y0, y1, m):
    return L.box(name, ((x0 + x1) / 2, (y0 + y1) / 2, ZU + .04), (x1 - x0, y1 - y0, .08), m, bevel=0, collide=False)
fin("uf_ward", X0, 12, Y0, -6, fl_lino)
fin("uf_office", 12, X1, Y0, -6, fl_wood)
fin("uf_corr", X0, X1, -6, 2, fl_wait)
fin("uf_n1", X0, -13, 2, Y1, fl_wood)
fin("uf_staff", -13, 5, 2, Y1, fl_tile)
fin("uf_store", 5, 17, 2, Y1, fl_conc)
fin("uf_st1", 17, 25.5, 2, Y1, fl_conc)
fin("uf_st2", 25.5, X1, 22.3, Y1, fl_conc)

# ---------------------------------------------------------------- shell walls + windows
GW = {"S": [-26, -19, 3, 19, 27], "N": [-23, -4, 11, 25], "W": [-19, -2, 10, 22], "E": [-12, -22, -2, 12, 22]}
UW = {"S": [-29, -23, 3, 9, 19, 27], "N": [-19, -4, 11, 25], "W": [-19, -2, 10], "E": [-12, -22, -2, 12, 24]}
WB, WT = 4.5, 8.5
for floor, z0, W in (("g", 0.0, GW), ("u", ZU, UW)):
    for side in "SNWE":
        wins = [(c, 5, WB, WT) for c in W[side]]
        if side == "S" and floor == "g": wins.append((-10, 8, 0, 9.0))
        shell_wall(side, z0, H, wins, floor)
        lining(side, z0, [(-10, 8, 0, 9.0)] if (side == "S" and floor == "g") else [], floor)
        for c in W[side]:
            window_set(side, c, z0, board=(None))

# upper-wall collapse bites at the NW corner (roof corner has partly fallen in)
L.hole(hpick(SHELL[("N", "u")], -29, 0), (-29, Y1, ZU + 8.2), 4.3, seed=13, depth=3.0)
L.hole(hpick(SHELL[("W", "u")], 24, 1), (X0, 24, ZU + 8.6), 4.0, seed=14, depth=3.0)
# slab band between floors on the outside, plinth, cornice, parapet
for nm, c, s in (("plS", (0, Y0 - T / 2 - .25, .6), (X1 - X0 + T + .6, .5, 1.2)), ("plN", (0, Y1 + T / 2 + .25, .6), (X1 - X0 + T + .6, .5, 1.2)),
                 ("plW", (X0 - T / 2 - .25, 0, .6), (.5, Y1 - Y0 + T, 1.2)), ("plE", (X1 + T / 2 + .25, 0, .6), (.5, Y1 - Y0 + T, 1.2))):
    L.box(nm, c, s, concr, bevel=.08, collide=False)
for nm, c, s in (("coS", (0, Y0 - T / 2 - .2, ZU - .5), (X1 - X0 + T + .4, .4, 1.0)), ("coN", (0, Y1 + T / 2 + .2, ZU - .5), (X1 - X0 + T + .4, .4, 1.0)),
                 ("coW", (X0 - T / 2 - .2, 0, ZU - .5), (.4, Y1 - Y0 + T, 1.0)), ("coE", (X1 + T / 2 + .2, 0, ZU - .5), (.4, Y1 - Y0 + T, 1.0))):
    L.box(nm, c, s, concr, bevel=.06, collide=False)
for nm, c, s in (("paS", (0, Y0, ZR + 1.2), (X1 - X0 + T, .9, 2.4)), ("paE", (X1, 0, ZR + 1.2), (.9, Y1 - Y0 + T, 2.4)),
                 ("paN", (7, Y1, ZR + 1.2), (X1 - X0 - 14 + T, .9, 2.4)), ("paW", (X0, -6.5, ZR + 1.2), (.9, Y1 - Y0 - 13.0 + T, 2.4))):
    p = L.box(nm, c, s, concr, bevel=.08, collide=False)
    # parapet is built in front of the cornice line: ceiling-tag so the top-down render sees in
    p["ceiling"] = True

# ---------------------------------------------------------------- entrance: canopy, doors, sign
L.box("canopy", (-10, Y0 - T / 2 - 3.0, 10.4), (14, 6.0, .8), concr, bevel=.1, collide=False)
L.box("canopy_post1", (-16.4, Y0 - T / 2 - 5.2, 5.2), (.9, .9, 10.4), concr, bevel=.1)
bp = L.box("canopy_post2", (-3.6, Y0 - T / 2 - 5.2, 4.2), (.9, .9, 8.4), concr, bevel=.1, collide=False)   # snapped half way, canopy sags there
bp.rotation_euler.x = math.radians(7); bp.location.y -= .6
sag = L.box("canopy_sag", (-5.5, Y0 - T / 2 - 4.6, 9.1), (3.6, 1.0, .9), concr, yaw=0, bevel=.1, collide=False)
for nm, x in (("L", -14.3), ("R", -5.7)):
    L.box(f"ent_jamb{nm}", (x, Y0 - .05, 4.6), (.5, T + .5, 9.2), metal, bevel=.04, collide=False)
L.box("ent_head", (-10, Y0 - .05, 9.25), (8.9, T + .5, .55), metal, bevel=.04, collide=False)
d1 = L.box("ent_leaf1", (-12.2, Y0 - 3.0, 3.7), (3.9, .28, 7.4), wood, yaw=-62, bevel=.03, collide=False)     # one leaf hanging open
d2 = L.box("ent_leaf2", (-7.2, Y0 - 3.6, .5), (7.2, .28, 3.6), wood, yaw=18, bevel=.03, collide=False)         # other lies fallen
d2.rotation_euler.y = math.radians(-16)
L.door("door_entrance", (-10, Y0, 3.75), 8, 9.0, yaw=0, leads_to="street")
F.blade_sign("clinic", (-18.5, Y0 - T / 2, 15.0), height=12, glyph_seed=7, normal=(0, -1, 0), light=200, strength=1.2)

# ---------------------------------------------------------------- partitions (ground)
part("g_corrS", (X0, -6), (X1, -6), [(-8, 8), (24, 5)])
part("g_corrN", (X0, 2), (X1, 2), [(-23, 5), (-3, 5), (11, 5), (28.5, 6)])
# x=12 wall between waiting room and admin: reception pass-through window (y -24..-15, z 3.5..7) + door (y -13..-8)
L.wall("g_x12_lo", (12, Y0), (12, -6), 4.0, TP, dado, openings=[(6, 9, 3.5, 4.0), (17, 5, 0, 4.0)])
L.wall("g_x12_up", (12, Y0), (12, -6), H - 4, TP, plast, openings=[(6, 9, 0, 3.0), (17, 5, 0, DH - 4)], z0=4.0)
for nm, y, z, sy, sz in (("rw_sill", -19.5, 3.35, 10.2, .3), ("rw_head", -19.5, 7.2, 10.2, .3)):
    L.box(nm, (11.3, y, z), (.5, sy, sz), metal, bevel=.03, collide=False)
for nm, y in (("rw_l", -24.3), ("rw_r", -14.7)):
    L.box(nm, (11.3, y, 5.3), (.5, .4, 4.0), metal, bevel=.03, collide=False)
for nm, y, z, sy, sz in (("rd_l", -13.2, 3.75, .45, 7.5), ("rd_r", -7.8, 3.75, .45, 7.5), ("rd_h", -10.5, 7.7, 5.9, .45)):
    L.box(nm, (12, y, z), (TP + .3, sy, sz), metal, bevel=.04, collide=False)
part("g_er1", (-13, 2), (-13, Y1), [(8, 5)])
part("g_er2", (5, 2), (5, Y1), [(14, 5)])
part("g_stw", (17, 2), (17, Y1), [])
L.door("door_corr_waiting", (-8, -6, 3.75), 8, DH, 0, "waiting")
L.door("door_stairs", (28.5, 2, 3.75), 6, DH, 0, "stairwell")

# ---------------------------------------------------------------- partitions (upper)
part("u_corrS", (X0, -6), (X1, -6), [(-20, 6), (2, 5), (24, 5)], ZU)
part("u_corrN", (X0, 2), (X1, 2), [(-23, 5), (-4, 5), (11, 5), (21.5, 5)], ZU)
part("u_x12", (12, Y0), (12, -6), [(-12, 5)], ZU)
part("u_n1", (-13, 2), (-13, Y1), [(8, 5)], ZU)
part("u_stf", (5, 2), (5, Y1), [(14, 5)], ZU)
part("u_stw", (17, 2), (17, Y1), [(26, 5)], ZU)

# reception counter (x just west of the x=12 wall), top at z=3.5, window opening above
L.box("cnt_body", (9.4, -19.0, 1.7), (3.4, 11.4, 3.4), counterm, bevel=.06)
L.box("cnt_top", (9.1, -19.0, 3.55), (4.6, 12.2, .3), concr, bevel=.05, collide=False)
L.box("cnt_kick", (7.55, -19.0, .3), (.2, 11.4, .6), metal, bevel=.02, collide=False)
L.box("cnt_end", (9.1, -24.4, 1.9), (4.6, 1.0, 3.8), counterm, bevel=.06, collide=False)

# stair shaft (ground) + stringer wall
st = L.stair("st", (28.5, 3.6), 0.0, ZU, 90, 6.0, concr, rail_mat=metal)
L.box("st_stringer", (31.9, 12.9, 6.0), (.75, 19.4, 12.0), concr, bevel=.05)
L.box("st_riser", (28.5, 3.2, .5), (6.0, .6, 1.0), concr, bevel=.04, collide=False)
# upper balustrade around the stair hole (west edge)
L.box("ub_rail_w", (25.25, 12.45, ZU + 1.8), (.5, 19.7, 3.6), plast, bevel=.05)
L.box("ub_cap_w", (25.25, 12.45, ZU + 3.75), (.8, 19.7, .3), metal, bevel=.03, collide=False)
for i, y in enumerate(np.arange(3.4, 22.3, 3.4)):
    L.box(f"ub_post{i}", (25.25, y, ZU + 2.0), (.7, .7, 4.0), metal, bevel=.03, collide=False)
L.collider("stair_hole_edge_s", (28.5, 2.9, ZU + 2.0), (7, .6, 4.0))
L.door("door_upper_stairs", (21.5, 2, ZU + 3.75), 5, DH, 0, "stairwell_upper")
L.spawn((-10, Y0 - 9, 0), yaw=90)

# ---------------------------------------------------------------- structure + services (ceilings)
for x in (-24, -12, 0):    # waiting room beams
    b = L.box(f"beam_w{x}", (x, -18, H - .5), (1.6, 23.5, 1.0), concr, bevel=.05, collide=False); b["ceiling"] = True
for x in range(-26, 33, 12):   # corridor beams
    b = L.box(f"beam_c{x}", (x, -2, H - .5), (1.6, 7.6, 1.0), concr, bevel=.05, collide=False); b["ceiling"] = True
cyl("pipe_c1", (-31.5, -4.2, H - 1.6), (31.5, -4.2, H - 1.6), .4, metal, 14, True)
cyl("pipe_c2", (-31.5, 0.6, H - 1.1), (4, 0.6, H - 1.1), .25, metal, 10, True)
cyl("pipe_c2b", (4, 0.6, H - 1.1), (6.5, 0.6, H - 3.4), .25, metal, 10, True)    # sheared, hanging
for x in (-24, -12, 0, 12, 24):
    for yy in (-4.2,):
        cyl(f"rod_{x}", (x, yy, H - 1.2), (x, yy, H - 1.0), .08, metal, 6, True)
fixture("fx_w1", -26, -12, H - .55); fixture("fx_w2", -26, -24, H - .55, 8); fixture("fx_w3", 0, -12, H - .55, -6)
fixture("fx_c1", -22, -2, H - .55); fixture("fx_c2", 6, -2, H - .55, 14); fixture("fx_c3", 22, -2, H - .55, 0)
fixture("fx_a1", 22, -18, H - .55, 0, "y"); fixture("fx_e1", -23, 16, H - .55, 0, "y"); fixture("fx_e2", -4, 16, H - .55, 5, "y")
fixture("fx_u1", -20, -18, ZT - .55); fixture("fx_u2", -2, -18, ZT - .55, 9); fixture("fx_u3", 22, -18, ZT - .55)
fixture("fx_u4", -2, -2, ZT - .55, -5); fixture("fx_u5", 20, -2, ZT - .55, 0); fixture("fx_u6", -4, 16, ZT - .55, 0, "y")

# fallen stuff in the corridor + lit lamps (2 only)
la = P("caged_hanging_light", (-8, -17, H - 2.5), grime=.4); la["ceiling"] = True
L.light("lamp_waiting", (-8, -17, H - 2.0), power=5200, radius=.6)
lb = P("caged_hanging_light", (22, 22, ZT - 2.5), grime=.4); lb["ceiling"] = True
L.light("lamp_upper_stair", (22, 22, ZT - 2.0), power=4600, radius=.6)

# ---------------------------------------------------------------- props: ground floor
# waiting room chair rows facing the counter (+x)
ypos = [-26.5, -22.5, -18.5, -14.5, -10.5]
for rx, tag in ((-27.0, "a"), (-20.5, "b")):
    for i, y in enumerate(ypos):
        if R.random() < .35: continue
        tip = R.random() < .12
        P("plastic_monobloc_chair_01", (rx + R.uniform(-.3, .3), y + R.uniform(-.3, .3), .9 if tip else 0), yaw=90 + R.uniform(-9, 9) + (R.uniform(-60, 60) if tip else 0),
          tilt=((0, 70) if tip else (0, 0)), collide=not tip, grime=.8, dark=.5, desat=.5)
P("wooden_table_02", (-13, -24.5), yaw=10, collide=True, grime=.5)
P("clipboard", (-13.2, -24.2, 2.65), yaw=35); P("medical_box", (-12.2, -25.0, 2.65), yaw=-10)
P("clipboard", (-22, -8.2, 0), yaw=70); P("clipboard", (-4.5, -13.5, 0), yaw=-140)
P("sofa_02", (-3.0, -27.7), yaw=180, collide=True, grime=.6)
P("metal_trash_can", (-31, -8.0), yaw=20, collide=True, grime=.6)
P("metal_trash_can", (-17, -9.5, .95), yaw=-30, tilt=(0, 75), grime=.6)
P("fire_alarm", (-1, -6.58, 5.2), yaw=0, scale=2.2)
P("fire_alarm", (-22, Y0 + T / 2 + .35, 5.2), yaw=180, scale=2.2)
# admin office behind the reception window
for dx, tag in ((18, "d1"), (28.5, "d2")):
    P("metal_office_desk", (dx, -23), yaw=0, collide=True, grime=.5)
    P("SchoolChair_01", (dx + R.uniform(-.6, .6), -26.2), yaw=180 + R.uniform(-30, 30), grime=.5)
P("clipboard", (17, -22.8, 2.65), yaw=20); P("clipboard", (28, -22.9, 2.65), yaw=-50); P("medical_box", (30, -23.2, 2.65), yaw=5)
for i, y in enumerate((-9.5, -17.5)):
    P("drawer_cabinet", (31.4, y), yaw=-90, collide=True, grime=.5)
P("painted_wooden_cabinet_02", (14.0, -28.0), yaw=0, collide=True, grime=.5)
P("metal_trash_can", (14, -8.5), yaw=0, collide=True, grime=.6)
# corridor
P("wheelchair_01", (-20, -2.5), yaw=40, collide=True, grime=.5)
P("old_bed_frame", (8, -2.0), yaw=90, collide=True, grime=.5)
for x, y in ((-28, 1.2), (-27.2, 1.3)):
    P("vintage_crutches_01", (x, y, 0.0), yaw=0, tilt=(-14, 0) if x < -27.5 else (-10, 6))
for i, (x, y) in enumerate(((-6, -4), (15, 0), (22, -3), (-14, 0), (30, -4))):
    P("medical_box", (x, y, 0), yaw=i * 70); P("clipboard", (x + 1.6, y + .8, 0), yaw=i * 55 + 20)
P("trashbag", (-31, -5), yaw=70); P("trashbag", (30, .5), yaw=-30, scale=.8)
# exam rooms
P("old_bed_frame", (-22, 25.5), yaw=0, collide=True, grime=.5)
P("painted_wooden_cabinet_02", (-31.0, 13), yaw=90, collide=True, grime=.5)
P("metal_office_desk", (-20, 8), yaw=0, collide=True, grime=.5); P("SchoolChair_01", (-20.4, 5.2), yaw=180 + 20, grime=.5)
P("clipboard", (-19, 8.2, 2.65), yaw=15)
P("metal_trash_can", (-14.5, 4.2), yaw=0, collide=True, grime=.6)
P("vintage_day_bed", (-4, 25.5), yaw=0, collide=True, grime=.5)
P("drawer_cabinet", (-11.7, 14), yaw=90, collide=True, grime=.5)
P("wheelchair_01", (0, 9), yaw=205, collide=True, grime=.5)
P("medical_box", (-6, 10, 0), yaw=10); P("clipboard", (-3, 12, 0), yaw=-60)
P("painted_wooden_cabinet_02", (6.8, 11), yaw=90, collide=True, grime=.5)
P("painted_wooden_cabinet_02", (6.8, 19), yaw=90, collide=True, grime=.5)
P("drawer_cabinet", (15.5, 22), yaw=-90, collide=True, grime=.5)
for i, (x, y) in enumerate(((10, 6), (11, 15), (12, 26), (9, 24))):
    P("medical_box", (x, y, 0), yaw=i * 80)
P("metal_trash_can", (10, 28), yaw=0, collide=True, grime=.6)
# stairwell + under-stair
for i, (x, y, s) in enumerate(((19.5, 5, .9), (20.5, 12, 1.0), (22, 20, .8))):
    P("fern_02", (x, y, 0), yaw=i * 70, scale=s, wet=.2)
P("weed_plant_02", (19, 18, 0), yaw=30); P("trashbag", (18.5, 25, 0), yaw=40)

# ---------------------------------------------------------------- props: upper floor
Z = ZU + .08
def bed(x, y, yaw, mat_=True, **k):
    P("old_bed_frame", (x, y, Z), yaw=yaw, collide=True, grime=.5)
    if mat_:
        m = L.box(f"mat_{x:.0f}_{y:.0f}", (x, y, Z + 1.55), (2.7, 5.7, .8), mattress, yaw, False, .12)
for x in (-28, -20, -12, -4, 4):       # south row: head to the south wall (yaw 180 puts head at -y)
    if x == -12: continue
    bed(x, -25.7, 180 + R.uniform(-3, 3), mat_=R.random() < .8)
for x in (-28, -12, -7):
    bed(x, -9.8, R.uniform(-3, 3), mat_=R.random() < .8)
bed(-3, -16, 70, False)                # dragged out and abandoned
P("wheelchair_01", (-10, -18.5, Z), yaw=25, collide=True, grime=.5)
P("vintage_day_bed", (8.5, -25.5, Z), yaw=180, collide=True, grime=.5)
for i, (x, y) in enumerate(((-18, -20), (-2, -10), (-24, -14), (6, -14))):
    P("medical_box", (x, y, Z), yaw=i * 90 + 10); P("clipboard", (x + 1.4, y - .6, Z), yaw=i * 40)
P("metal_trash_can", (10, -8.3, Z), yaw=0, collide=True, grime=.6)
P("vintage_crutches_01", (-31.4, -17, Z + .5), yaw=90, tilt=(0, -12))
# upper office
for dx in (18, 27.5):
    P("metal_office_desk", (dx, -22, Z), yaw=0, collide=True, grime=.5)
    P("SchoolChair_01", (dx + R.uniform(-.6, .6), -25.3, Z), yaw=180 + R.uniform(-25, 25), grime=.5)
P("clipboard", (17, -21.8, Z + 2.65), yaw=-20); P("medical_box", (29, -22.2, Z + 2.65), yaw=15)
P("painted_wooden_cabinet_02", (31.0, -10), yaw=-90, collide=True, grime=.5)
P("drawer_cabinet", (31.4, -15), yaw=-90, collide=True, grime=.5)
P("trashbag", (22, -9, Z), yaw=10)
# N1 office (roof corner fell in)
P("metal_office_desk", (-22, 8, Z), yaw=0, collide=True, grime=.5); P("SchoolChair_01", (-22.5, 5.2, Z), yaw=190, grime=.5)
P("painted_wooden_cabinet_02", (-31.0, 11, Z), yaw=90, collide=True, grime=.5)
P("clipboard", (-21, 8.2, Z + 2.65), yaw=30)
# staff room
P("sofa_02", (-4, 27.7, Z), yaw=0, collide=True, grime=.6)
P("wooden_table_02", (-4, 15, Z), yaw=0, collide=True, grime=.5)
for i, (x, y, yw) in enumerate(((-6.5, 15, 90), (-1.5, 15, -90), (-4, 12.5, 0), (-4, 17.6, 180))):
    P("plastic_monobloc_chair_01", (x, y, Z), yaw=yw + R.uniform(-15, 15), tilt=(0, 0), collide=False, grime=.5)
P("medical_box", (-3.2, 15.4, Z + 2.65), yaw=40); P("clipboard", (-4.6, 14.4, Z + 2.65), yaw=-30)
P("metal_trash_can", (3.8, 4.2, Z), yaw=0, collide=True, grime=.6)
# storage
P("painted_wooden_cabinet_02", (6.8, 13, Z), yaw=90, collide=True, grime=.5)
P("painted_wooden_cabinet_02", (6.8, 21, Z), yaw=90, collide=True, grime=.5)
for i, (x, y) in enumerate(((10, 7), (12, 14), (10, 25), (14, 27))):
    P("medical_box", (x, y, Z), yaw=i * 77)
# upper stair landing plants
for i, (x, y, s) in enumerate(((19.5, 6, .9), (21, 25, 1.0), (30, 27, .9))):
    P("fern_02", (x, y, Z), yaw=i * 55, scale=s, wet=.2)
P("weed_plant_02", (19, 14, Z), yaw=20); P("weed_plant_02", (28, 28, Z), yaw=80)

# ---------------------------------------------------------------- roof-corner collapse (upper NW)
CX, CY = -27.5, 24.0
fallen = L.box("fallen_slab", (CX + 1, CY - 1, Z + 2.4), (9.0, 6.0, .9), concr, yaw=25, bevel=.1, collide=False)
fallen.rotation_euler.x = math.radians(13); fallen.rotation_euler.y = math.radians(-8)
fallen2 = L.box("fallen_slab2", (CX + 6, CY - 5.2, Z + 1.0), (4.6, 3.4, .8), concr, yaw=-40, bevel=.1, collide=False)
fallen2.rotation_euler.x = math.radians(-9)
L.collider("collapse_pile", (CX + 1, CY - 1, Z + 1.6), (9.0, 6.4, 3.2))
for i, (dx, dy, rr, k, zz) in enumerate(((0, 0, 5.5, 60, 0), (1.5, -1.5, 4.0, 40, 1.0), (-.5, 1, 2.6, 22, 2.0), (6, -4, 2.4, 20, 0), (-4, -2, 3, 26, 0), (-1, -6, 3.2, 22, 0))):
    rubble(f"col_rub_{i}", (CX + dx, CY + dy, Z + zz), rr, k, 90 + i, .5, 2.0)
for i, (dx, dy, l, rx, ry) in enumerate(((-1.5, 1, 4.4, .5, .3), (2, -1, 3.6, -.3, .4), (.5, 2.5, 3.0, .2, -.6), (-3, -2, 4.0, -.5, .2))):
    b = L.box(f"col_rebar_{i}", (CX + dx, CY + dy, ZT - 1.0), (.22, .22, l), rebarm, collide=False, bevel=0)
    b.rotation_euler = (rx, ry, 0)
beam = L.box("col_beam", (CX + 5, CY + 3.5, ZT - 2.2), (9.5, 1.3, 1.1), concr, yaw=-35, bevel=.1, collide=False)
beam.rotation_euler.y = math.radians(19)
for i, (dx, dy, l) in enumerate(((-4.6, 3.5, 7), (4.2, 2.0, 9), (-2, -3.6, 6), (5, -2, 8), (0, 5.2, 5))):
    L.vine(f"cvine_{i}", (CX + dx, CY + dy, ZT + .6), l, leaf, stem, seed=i + 40, leaves=int(l * 5), sway=1.4)
L.floor_decal("col_leaves", (CX + 2, CY - 1, Z + .02), (13, 10), leaves_d, z=Z + .025, yaw=15)
L.floor_decal("col_moss", (CX + 6, CY - 4, Z + .02), (9, 7), mossblob, z=Z + .03, yaw=70)
L.puddle("col_pud1", (CX + 8, CY - 6.5, Z), (4.5, 3.0), yaw=20, z=Z + .045)
L.puddle("col_pud2", (CX - 3.5, CY - 7, Z), (3.2, 2.4), yaw=-20, z=Z + .047)
for i, (dx, dy, s) in enumerate(((-4, -3, 1.0), (4, -7, .9), (-2.5, 4.5, 1.0), (8, 2, .8))):
    P("fern_02", (CX + dx, CY + dy, Z), yaw=i * 60, scale=s, wet=.3, budget=350)
P("weed_plant_02", (CX + 6, CY + 2, Z), yaw=10); P("weed_plant_02", (CX - 5, CY - 1, Z), yaw=70)
P("moss_01", (CX + 5, CY - 3, Z), yaw=40, scale=1.8); P("moss_01", (CX - 2, CY + 5, Z), yaw=110, scale=1.6)

# ---------------------------------------------------------------- decals: interior weathering
GRIME = {"g": [(-24, -16, 12, 8), (-8, -24, 9, 6), (5, -12, 8, 6), (20, -18, 10, 8), (-25, 0, 10, 5), (0, -2, 12, 5), (26, 0, 9, 5), (-23, 16, 10, 9), (-5, 18, 11, 9), (11, 14, 7, 12)],
         "u": [(-20, -16, 12, 9), (-2, -20, 10, 7), (20, -16, 11, 8), (-18, 0, 12, 5), (14, -2, 10, 5), (0, 14, 10, 9), (12, 18, 7, 9), (22, 14, 5, 9)]}
for fl, zz in (("g", .0), ("u", Z)):
    for i, (x, y, w, d, ) in enumerate(GRIME[fl]):
        L.floor_decal(f"grime_{fl}{i}", (x, y, zz), (w, d), grime_d, z=zz + .03 + i * .0004, yaw=R.uniform(-60, 60))
PUD = {"g": [(-10, -26, 6, 3.4), (-22, -12, 5, 3), (8, -22, 5.5, 3), (-1, -2, 6, 2.8), (22, 0, 5, 2.4), (-31, -1, 2.6, 4.2), (-21, 22, 4, 3), (0, 22, 4.5, 3), (13, 9, 3.4, 3), (24, 12, 4, 5)],
       "u": [(-16, -12, 5, 3), (4, -22, 4.5, 3), (18, -15, 4, 3), (-14, -2, 5, 2.4), (24, 14, 4, 4)]}
for fl, zz in (("g", .0), ("u", Z)):
    for i, (x, y, w, d) in enumerate(PUD[fl]):
        L.puddle(f"pud_{fl}{i}", (x, y, zz), (w, d), yaw=R.uniform(-40, 40), z=zz + .04 + i * .0004)
for i, (x, y, w, d) in enumerate(((-10, -28, 8, 4), (-31, -25, 4, 6), (-18, -3, 6, 4), (26, 10, 5, 5))):
    L.floor_decal(f"leaf_g{i}", (x, y, 0), (w, d), leaves_d, z=.036 + i * .0004, yaw=R.uniform(-50, 50))
for i, (x, y, w, d) in enumerate(((-3, -24, 7, 5), (20, 4, 5, 5), (-28, 20, 6, 6))):
    L.floor_decal(f"mossf_g{i}", (x, y, 0), (w, d), mossblob, z=.042 + i * .0004, yaw=R.uniform(-50, 50))
for i, (x, y, w, d) in enumerate(((-26, -8, 6, 5), (8, -6, 6, 4), (22, 22, 6, 6))):
    L.floor_decal(f"mossf_u{i}", (x, y, Z), (w, d), mossblob, z=Z + .042 + i * .0004, yaw=R.uniform(-50, 50))
# rubble litter
for i, (x, y) in enumerate(((-30, -20), (-14, -28), (3, -9), (-28, 1), (20, -2), (-24, 20), (-8, 8), (12, 5), (20, -25), (-28, -22), (4, -22))):
    rubble(f"litter_g{i}", (x, y, 0), 2.2, 5, 200 + i, .2, .7)
for i, (x, y) in enumerate(((-25, -10), (0, -8), (20, -12), (-16, 0), (10, 12), (-6, 22))):
    rubble(f"litter_u{i}", (x, y, Z), 2.2, 5, 260 + i, .2, .7)
# moss + damp streaks on the interior wall faces (dado)
for fl, z0 in (("g", 0.0), ("u", ZU)):
    for nm, a, b, sd in ((f"s{fl}", (XI0, YI0 + .25), (XI1, YI0 + .25), 1), (f"n{fl}", (XI0, YI1 - .25), (XI1, YI1 - .25), -1)):
        x = a[0]
        while x < b[0] - 6:
            ln = R.uniform(6, 14)
            if R.random() > .35:
                L.strip(f"imoss_{nm}_{int(x)}", (x, a[1]), (min(x + ln, b[0]), a[1]), z0, R.uniform(2.2, 4.0), moss[R.randrange(2)], off=.05, side=sd)
            L.strip(f"istn_{nm}_{int(x)}", (x, a[1]), (min(x + ln, b[0]), a[1]), z0 + H - R.uniform(4, 6), 6, stain[R.randrange(2)], off=.05, side=sd)
            x += ln + R.uniform(0, 5)
    for nm, x, sd in ((f"w{fl}", XI0 + .25, 1), (f"e{fl}", XI1 - .25, -1)):
        y = YI0
        while y < YI1 - 6:
            ln = R.uniform(6, 14)
            if R.random() > .35:
                L.strip(f"imoss_{nm}_{int(y)}", (x, y), (x, min(y + ln, YI1)), z0, R.uniform(2.2, 4.0), moss[R.randrange(2)], off=.05, side=-sd)
            L.strip(f"istn_{nm}_{int(y)}", (x, y), (x, min(y + ln, YI1)), z0 + H - R.uniform(4, 6), 6, stain[R.randrange(2)], off=.05, side=-sd)
            y += ln + R.uniform(0, 5)

# ---------------------------------------------------------------- exterior weathering + overgrowth
def ext_strip(name, side, c0, c1, z0, h, m):
    if side == "S":   a, b, sd = (c0, Y0 - T / 2), (c1, Y0 - T / 2), -1
    elif side == "N": a, b, sd = (c0, Y1 + T / 2), (c1, Y1 + T / 2), 1
    elif side == "W": a, b, sd = (X0 - T / 2, c0), (X0 - T / 2, c1), 1
    else:             a, b, sd = (X1 + T / 2, c0), (X1 + T / 2, c1), -1
    # a->b runs +x (S/N) or +y (W/E); left normal of +x is +y, of +y is -x
    sd = {"S": -1, "N": 1, "W": 1, "E": -1}[side]
    return L.strip(name, a, b, z0, h, m, off=.04, side=sd)


for side, ext in (("S", (X0, X1)), ("N", (X0, X1)), ("W", (Y0, Y1)), ("E", (Y0, Y1))):
    lo, hi = ext; pos = lo
    k = 0
    while pos < hi - 4:
        ln = min(R.uniform(7, 16), hi - pos)
        ext_strip(f"xmoss_{side}{k}", side, pos, pos + ln, 0, R.uniform(3.5, 7.5), moss[k % 2])
        ext_strip(f"xstn_{side}{k}", side, pos, pos + ln, ZR - R.uniform(5, 8) - 11 * (k % 2), 8, stain[(k + 1) % 2])
        ext_strip(f"xmoss2_{side}{k}", side, pos + 2, pos + ln - 1, ZU, R.uniform(2.5, 5), moss[(k + 1) % 2]) if R.random() > .5 else None
        pos += ln + R.uniform(0, 3); k += 1
# rain streaks under every window
for floor, z0, W in (("g", 0.0, GW), ("u", ZU, UW)):
    for side in "SNWE":
        for c in W[side]:
            ext_strip(f"xsk_{side}{int(c)}{floor}", side, c - 2.2, c + 2.2, z0 + WB - 5.4, 5.4, stain[R.randrange(2)])
# cladding plates / patched panels (soft alpha)
for i, (side, c, zc, w, h) in enumerate((("S", -27, 14, 6, 4.5), ("S", 15, 19, 7, 5), ("S", 24, 7, 6, 4), ("W", -14, 17, 6, 5), ("W", 18, 8, 6, 4.5),
                                         ("E", 6, 16, 6, 5), ("E", -17, 8, 5, 4), ("N", 0, 9, 7, 5), ("N", -14, 20, 6, 4.5), ("N", 22, 15, 6, 4))):
    wdecal(f"plate_{i}", side, c, zc, (w, h), brickpatch)
for i, (side, c, zc, w, h) in enumerate((("S", 0, 16, 9, 6), ("W", 4, 20, 10, 6), ("E", 17, 18, 9, 6), ("N", 8, 18, 10, 6), ("S", 29, 14, 8, 6))):
    wdecal(f"xmossb_{i}", side, c, zc, (w, h), mossblob)
# facade vines (climbing growth hangs from the cornice)
VS = {"S": (-32, 32), "N": (-32, 32), "W": (-28, 28), "E": (-28, 28)}
vi = 0
for side in "SNWE":
    lo, hi = VS[side]; c = lo + R.uniform(0, 4)
    while c < hi:
        line = (Y0 - T / 2 - .35 if side == "S" else Y1 + T / 2 + .35) if side in "SN" else (X0 - T / 2 - .35 if side == "W" else X1 + T / 2 + .35)
        p = (c, line) if side in "SN" else (line, c)
        l = R.uniform(8, 16)
        L.vine(f"xvine_{vi}", (p[0], p[1], ZR - .6 - R.uniform(0, 3)), l, leaf, stem, seed=60 + vi, leaves=int(l * 5), sway=.5)
        vi += 1; c += R.uniform(6, 11)
# overgrowth at the base: ferns, weeds, moss tufts along every face + broken apron
for side in "SNWE":
    for i in range(3):
        c = R.uniform(-30, 30) if side in "SN" else R.uniform(-27, 27)
        off = T / 2 + R.uniform(.9, 2.6)
        p = (c, (Y0 - off if side == "S" else Y1 + off)) if side in "SN" else ((X0 - off if side == "W" else X1 + off), c)
        kind = R.choice(["fern_02", "fern_02", "moss_01"])
        P(kind, (p[0], p[1], 0), yaw=R.uniform(0, 360), scale=R.uniform(.9, 1.6) if kind != "fern_02" else R.uniform(.9, 1.3), budget=350 if kind != "moss_01" else 300)
for i, (x, y) in enumerate(((-18, -36), (-6, -38), (0, -34), (10, -34))):
    P(R.choice(["fern_02", "weed_plant_02"]), (x, y, 0), yaw=R.uniform(0, 360), scale=R.uniform(.9, 1.3), budget=350)
for i, (x, y) in enumerate(((-20, -40), (-4, -36), (-12, -42), (8, -34), (16, -35))):
    rubble(f"apron_rub_{i}", (x, y, 0), 2.6, 7, 300 + i, .3, 1.2)
    L.floor_decal(f"apron_leaf_{i}", (x, y + 2, 0), (7, 5), leaves_d, z=.03 + i * .0004, yaw=R.uniform(-60, 60))
    L.floor_decal(f"apron_moss_{i}", (x + 3, y, 0), (6, 4), mossblob, z=.04 + i * .0004, yaw=R.uniform(-60, 60))
L.puddle("apron_pud1", (-9, -38, 0), (7, 4.5), yaw=10, z=.05); L.puddle("apron_pud2", (-2, -33, 0), (4, 2.6), yaw=-20, z=.052)
L.puddle("entry_pud", (-10, -26, 0), (6, 3.2), yaw=0, z=.05)
# roof corner: debris + hanging rebar visible from outside too
for i, (dx, dy) in enumerate(((3, -2), (-2, 3))):
    rubble(f"roof_rub_{i}", (X0 + 6 + dx, Y1 - 6 + dy, ZR), 3.2, 14, 340 + i, .4, 1.6)

# ================================================================ THEME PASS: improvised megaslum triage
def hang_cable(name, a, b, sway=1.0, n=7, r=.12, m=None):
    a, b = Vector(a), Vector(b); pts = []
    for i in range(n + 1):
        t = i / n
        pts.append(a.lerp(b, t) + Vector((math.sin(t * 3.1) * sway, math.sin(t * 2.3) * sway * .5, -math.sin(t * math.pi) * abs(sway) * .8)))
    for i in range(n):
        cyl(f"{name}_{i}", pts[i], pts[i + 1], r, m or metal, 6)


def drip_stand(x, y, z, yaw=0):
    cyl(f"ds_pole_{x:.0f}_{y:.0f}", (x, y, z + .2), (x, y, z + 5.6), .07, metal, 6)
    for k in range(3):
        a = math.radians(yaw + k * 120)
        cyl(f"ds_leg_{x:.0f}_{y:.0f}_{k}", (x, y, z + .25), (x + math.cos(a) * 1.1, y + math.sin(a) * 1.1, z + .05), .06, metal, 5)
    cyl(f"ds_bar_{x:.0f}_{y:.0f}", (x - .6, y, z + 5.6), (x + .6, y, z + 5.6), .06, metal, 5)
    L.box(f"ds_bag_{x:.0f}_{y:.0f}", (x + .45, y, z + 4.9), (.5, .15, .9), cloth, bevel=.04, collide=False)
    cyl(f"ds_tube_{x:.0f}_{y:.0f}", (x + .45, y, z + 4.4), (x + .8, y + .3, z + 2.2), .02, cable_m, 4)


cable_m = L.mat("cl_cable", "rusty_metal_02", seed=16, desat=.8, dark=.2)


def curtain(name, x, y, z0, w, h, yaw=0, tear=0.0):
    rail_h = z0 + h
    c = L.box(name, (x, y, z0 + h / 2 - tear / 2), (w, .06, h - tear), cloth, yaw, False, 0)
    c.rotation_euler.y = math.radians(R.uniform(-2, 2))
    ux, uy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cyl(name + "_rail", (x - ux * w / 2, y - uy * w / 2, rail_h + .1), (x + ux * w / 2, y + uy * w / 2, rail_h + .1), .05, metal, 6)


def xmark(name, x, y, z, yaw, sz=2.6):
    for k, ang in enumerate((45, -45)):
        b = L.box(f"{name}_{k}", (x, y, z), (sz, .12, .32), markm, yaw, False, 0)
        b.rotation_euler.y = math.radians(ang)


# --- stacked illegal extensions on the facade: sheet-metal rooms on braces, roof shack, tank, AC units
def ext_room(name, cx, cy, cz, sx, sy, sz, braces_to, yaw=0):
    L.box(name, (cx, cy, cz), (sx, sy, sz), sheetm, yaw, False, .08)
    L.box(name + "_roof", (cx, cy, cz + sz / 2 + .15), (sx + .8, sy + .8, .3), sheetm, yaw, False, 0).rotation_euler.x = math.radians(R.uniform(-4, 4))
    L.box(name + "_win", (cx + R.uniform(-1, 1), cy - sy / 2 - .02 if yaw == 0 else cy, cz + .3), (2.6, .12, 1.9) if yaw == 0 else (.12, 2.6, 1.9), cable_m, 0, False, 0)
    for k, bxx in enumerate((-sx / 2 + 1, sx / 2 - 1)):
        a = (cx + bxx, cy, cz - sz / 2); b = (cx + bxx, braces_to, cz - sz / 2 - 5.5)
        cyl(f"{name}_br{k}", a, b, .22, metal, 8)
        cyl(f"{name}_pst{k}", a, (a[0], a[1], cz - sz / 2 - 6.5), .18, metal, 8)


ext_room("xr_s1", 20, Y0 - T / 2 - 3.2, ZU + 5.0, 13, 6.4, 7.5, Y0 - T / 2)
ext_room("xr_s2", 5.5, Y0 - T / 2 - 2.6, ZU + 4.2, 6.5, 5.2, 6.0, Y0 - T / 2)
L.box("xr_e1", (X1 + T / 2 + 3.2, -8, ZU + 4.8), (6.4, 13, 7.0), sheetm, 0, False, .08)
L.box("xr_e1_roof", (X1 + T / 2 + 3.2, -8, ZU + 8.5), (7.2, 13.8, .3), sheetm, 0, False, 0).rotation_euler.y = math.radians(6)
for k, yy in enumerate((-12.5, -3.5)):
    cyl(f"xr_e1_br{k}", (X1 + T / 2 + 3.2, yy, ZU + 1.3), (X1 + T / 2, yy, ZU - 4.5), .22, metal, 8)
    cyl(f"xr_e1_pst{k}", (X1 + T / 2 + 5.4, yy, ZU + 1.3), (X1 + T / 2 + 5.4, yy, 0), .18, metal, 8)
# conduit bundles + sagging cable runs down the facades
for i, (side, c) in enumerate((("S", -31.0), ("S", 30.5), ("E", 25.0), ("W", -22.0), ("N", 14.0), ("S", -1.0))):
    nx, ny = NRM[side]; line = (Y0 if side == "S" else Y1) if side in "SN" else (X0 if side == "W" else X1)
    for k in range(4):
        d = (k % 2 - .5) * .5; e = (k // 2 - .5) * .5
        p = (c + d, line + ny * (T / 2 + .4 + e * .5)) if side in "SN" else (line + nx * (T / 2 + .4 + e * .5), c + d)
        cyl(f"cond_{i}_{k}", (p[0], p[1], .5), (p[0], p[1], ZR + 1), .12 + .05 * (k % 2), cable_m if k % 2 else metal, 6)
for i, (x0, x1, z0, z1) in enumerate(((-30, -8, 18, 17), (6, 32, 20, 17.5), (-14, 12, 16.5, 20))):
    hang_cable(f"xcab_{i}", (x0, Y0 - T / 2 - .6, z0), (x1, Y0 - T / 2 - .6, z1), sway=1.0, n=8, r=.15, m=cable_m)
# tarps
for i, (x, z0, w, h) in enumerate(((-4.5, 14.8, 5, 5), (7.5, 14, 4, 6))):
    t = L.box(f"tarp_{i}", (x, Y0 - T / 2 - .5, z0 + h / 2), (w, .08, h), tarp, 0, False, 0); t.rotation_euler.x = math.radians(R.uniform(-3, 5))
# scavenger markings
for i, (x, y, z, yw) in enumerate(((-3, Y0 - T / 2 - .06, 6.0, 0), (-17.5, Y0 - T / 2 - .06, 6.5, 0), (-8, -6.58, 5.5, 0), (24, 2.58, 5.5, 180), (-13.6, 16, 5.5, 90),
                                   (12.55, -10, 5.0, 90))):
    xmark(f"mark_{i}", x, y, z, yw)

# --- interior: privacy curtains, drip stands, sheet-metal cells, bedrolls, barricade, conduit + cable bundles
for x in (-24, -16, -8, 0):   # ward south row cells
    curtain(f"cur_w{x}", x, -25.0, Z + 1.6, 7.6, 7.2 if x != -8 else 4.6, 90 if False else 0, tear=0)
for x in (-24, -8):
    curtain(f"cur_wn{x}", x, -10.0, Z + 1.6, 7.6, 7.2, 0)
for x in (-20, -4):
    curtain(f"cur_cr{x}", x, 16.0, 1.6, 9.0, 7.2, 0) if x < 0 else None
curtain("cur_er1", -22, 17.0, 1.6, 9.0, 7.0, 0); curtain("cur_er2", -4, 19.0, 1.6, 9.0, 4.4, 0, tear=0)
for i, (x, y) in enumerate(((-26, -22.5), (-15, -22.5), (-6, -22.5), (-10, -13), (-26, 12.2), (-5, 21), (-20, 21.5))):
    drip_stand(x, y, Z if i < 4 else 0, i * 40)
for i, (x, y, w, yaw) in enumerate(((-14, -14, 9, 90), (-3, -22, 8, 0), (-18, -4.8, 7, 0), (14, -27, 7, 90), (21, 4.3, 5, 0), (20, 8, 8, 90))):
    sh = L.box(f"cell_{i}", (x, y, 3.8), (w, .35, 7.6), sheetm, yaw, True, .04)
    sh.rotation_euler.y = math.radians(R.uniform(-2.5, 2.5))
    cyl(f"cell_post_{i}", (x + (w / 2 * math.cos(math.radians(yaw))), y + (w / 2 * math.sin(math.radians(yaw))), 0), (x + (w / 2 * math.cos(math.radians(yaw))), y + (w / 2 * math.sin(math.radians(yaw))), 8.2), .18, rebarm, 6)
for i, (x, y, yaw, z) in enumerate(((-30, -20, 80, 0), (-28, -14, 100, 0), (13.5, 20, 10, 0), (9, 12, 70, 0), (22, -14, 30, Z), (-30, 20, 0, Z))):
    L.box(f"bedroll_{i}", (x, y, z + .3), (2.6, 5.4, .6), mattress, yaw, False, .15)
    L.box(f"bedroll_tarp_{i}", (x + .3, y, z + .65), (2.3, 4.2, .06), tarp, yaw + 5, False, 0)
# barricade at the entrance: dragged-in bed, tilted cabinet, sheet panel
P("old_bed_frame", (-12.2, -26.6, .6), yaw=75, tilt=(0, -18), collide=False, grime=.7)
P("drawer_cabinet", (-6.6, -26.2, 1.2), yaw=20, tilt=(0, 78), collide=False, grime=.7)
L.box("barr_sheet", (-8.7, -25.2, 3.3), (4.5, .3, 6.2), sheetm, 20, False, .03).rotation_euler.y = math.radians(8)
L.collider("barricade", (-9.5, -26.2, 3.0), (6.0, 2.4, 6.0))
# conduit + cable bundles along the corridor walls and ceilings
for z0_, tag in ((0.0, "g"), (ZU, "u")):
    for k, (yy, zz) in enumerate(((1.85, 8.6), (1.85, 9.1), (-5.85, 8.4))):
        cyl(f"cd_{tag}{k}", (-31.5, yy, z0_ + zz), (31.5, yy, z0_ + zz), .12 + .04 * (k % 2), cable_m, 6, True)
    for k, (x, yy) in enumerate(((-24, -4.5), (-8, 1.0), (10, -3.0), (24, 0.5))):
        hang_cable(f"drop_{tag}{k}", (x, yy, z0_ + H - .8), (x + 1.2, yy + .6, z0_ + 3.2 + k), sway=1.1, n=6, r=.13, m=cable_m)
for k in range(3):
    hang_cable(f"swag_{k}", (-31.5, -17 + k * 1.2, H - .9), (10.5, -16 + k * 1.2, H - .9), sway=1.6, n=10, r=.12, m=cable_m)
    hang_cable(f"swagu_{k}", (-31.5, -17 + k * 1.2, ZT - .9), (10.5, -16 + k * 1.2, ZT - .9), sway=1.6, n=10, r=.12, m=cable_m)
# flooded ground floor: wide standing water over most of the waiting room, corridor and rooms
for i, (x, y, w, d) in enumerate(((-14, -18, 40, 22), (0, -2, 58, 6.5), (-23, 16, 18, 24), (-4, 16, 16, 24), (11, 15, 10, 22), (22, -18, 16, 20), (26, 12, 12, 17))):
    L.puddle(f"flood_{i}", (x, y, 0), (w, d), yaw=R.uniform(-4, 4), z=.18 + i * .003)


# ================================================================ FACADE KIT PASS (brick-free, canyon context)
K = F.kit()
FACE = {"S": F.Face("S", Y0 - T / 2, X0, X1, 14, 11), "N": F.Face("N", Y1 + T / 2, X0, X1, 14, 11),
        "W": F.Face("W", X0 - T / 2, Y0, Y1, 14, 11), "E": F.Face("E", X1 + T / 2, Y0, Y1, 14, 11)}
_n0 = len(L.STATE["lights"])


def render_only(fn):
    before = set(bpy.data.objects); r = fn()
    for o in bpy.data.objects:
        if o not in before: o["render_only"] = True
    return r


# cornice dentils, pilasters, string course, metal cladding panels
CA = F.Acc("cl_trim"); CB = F.Acc("cl_clad")
for side, Fc in FACE.items():
    ulen = Fc.u1 - Fc.u0
    for uu in np.arange(Fc.u0 + 1, Fc.u1 - 2, 1.7):
        CA.fbox(Fc, K["trim"], uu, uu + .7, 0, .7, ZT - .9, ZT - .05)
    for c in np.linspace(Fc.u0 + 1, Fc.u1 - 2.8, int(ulen / 15) + 1):
        CA.fbox(Fc, K["trim"], c, c + 1.8, 0, .6, 0, ZT)
    CA.fbox(Fc, K["trim"], Fc.u0 - .3, Fc.u1 + .3, 0, .9, ZU - .4, ZU + .5)
    for _ in range(int(ulen / 18)):
        c = R.uniform(Fc.u0 + 2, Fc.u1 - 9); z = R.choice((ZU + 1.0, 1.0, ZU + 9.0)); w = R.uniform(5, 8)
        CB.fbox(Fc, clad, c, c + w, 0, .25, z, z + R.uniform(3, 4.5))
        for j in range(int(w / 1.4)): CB.fbox(Fc, K["rust"], c + j * 1.4, c + j * 1.4 + .15, .25, .45, z, z + 3.0)
CA.flush(); CB.flush()
# AC units on the real window grid
WINS = F.Windows(); WINS.name = "clinic"
for floor, z0, W in (("g", 0.0, GW), ("u", ZU, UW)):
    for side in "SNWE":
        for c in W[side]:
            WINS.append(dict(face=FACE[side], u=c, z0=z0 + WB, z1=z0 + WT, w=5, floor=1 if z0 == 0 else 2, col=0, state="open", used=False, cw=8))
F.ac_units(WINS, .22, seed=4, name="AC_clinic")
# roof clutter (kept off the collapsed NW corner), cables to a pole, lit window panes, entrance lantern
F.roof_clutter("Roof_clinic", -16, X1, Y0, Y1, ZR, seed=3, density=1.0)
atts = F.pole("Pole_clinic", (-22, -39, 0.0), 30, yaw=0)
F.cables([(-26, Y0 - T / 2 - .6, 19), (-12, Y0 - T / 2 - .6, 21), (4, Y0 - T / 2 - .6, 17), (-30, Y0 - T / 2 - .6, 14), (-6, Y0 - T / 2 - .6, 20)], atts, sag=2.2, count=8, name="cl_drop", seed=2)
LA = F.Acc("Window_lit_clinic"); LA.alias[F.emit_mat(L.LAMP, 3.0).name] = "Window_lit_clinic"
for side, c, z0 in (("S", 3, 0.0), ("S", 9, ZU), ("E", 12, ZU)):
    LA.fbox(FACE[side], F.emit_mat(L.LAMP, 3.0), c - 2.1, c + 2.1, -1.1, -1.0, z0 + WB + .4, z0 + WT - .4)
LA.flush()
F.lantern("cl_entry", (-10, Y0 - T / 2 - 3.2, 8.6), r=.8, hang=1.5, light=120)
# canyon context (render-only): neighbour tenements + wet street strip along x in front of the clinic
for nm, a, b, c, d, fl, sd, sf in (("nbW", -88, -39, -36, 36, 6, ("E",), ("S", "N")), ("nbE", 39, 88, -36, 36, 5, ("W",), ("S", "N")),
                                    ("nbN", -88, 88, 40, 78, 7, ("S",), ("W", "E")), ("nbS", -88, 88, -118, -62, 6, ("N",), ("W", "E"))):
    render_only(lambda: F.tenement(nm, a, b, c, d, fl, seed=sum(map(ord, nm)) % 90, street_sides=sd, side_faces=sf))
def _street():
    before = set(bpy.data.objects)
    F.street("Street", -7, 7, -96, 96, seed=3, cars=[(2, 30, 98, "wreck")])
    new = [o for o in bpy.data.objects if o not in before]
    emp = bpy.data.objects.new("rot", None); L._link(emp); emp.rotation_euler.z = -math.pi / 2; emp.location = (0, -52, 0)
    for o in new: o.parent = emp
    bpy.context.view_layer.update()
    for o in new:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    bpy.data.objects.remove(emp)
render_only(_street)
del L.STATE["lights"][_n0 + 1:]   # keep only the practical lights of the clinic itself (blade lamp counted before _n0)

L.note("Footprint x[-33,33] y[-30,30]; entrance south at x=-10. Ground floor z=0, upper floor z=12, roof z=24. No basement.")
L.note("Stair: ground x[25.5,31.5] y3.6..22.3 climbing +y, landing at z=12 (hole x[25.5,32.25] y[2.6,22.3] in the upper slab, balustrade on the west edge).")
L.note("Roof/NW corner collapse: roof slab + two wall bites; fallen_slab pile collider at upper NW (x -27, y 24) blocks y[21,27].")
L.note("Window openings are open (no glass), boarded on the outside; the player cannot pass: windows are 4.5 above the floor.")

L.finalize()

# ---------------------------------------------------------------- render
def flag_upper(on):
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or o.get("render_only"): continue
        z = min(v.co.z for v in o.data.vertices) + o.location.z if o.data.vertices else 0
        if on and z >= 11.4: o["ceiling"] = True
        elif not on and o.get("ceiling") and z < ZT - 0.5 and not o.name.startswith(("roof", "paS", "paN", "paE", "paW")):
            o["ceiling"] = False


if not NOR:
    def SM(nm, loc, size, power, rot=None):
        o = L.smog_light(nm, loc, size=size, power=power, color=(.6, .78, .85))
        if rot: o.rotation_euler = rot
        return o
    # render-only smog daylight: fill under ceilings, shafts through the roof hole and the boarded windows
    for nm, x, y, z, sz, pw in (("sf_wait", -10, -18, H - .6, (28, 18), 7000), ("sf_adm", 22, -18, H - .6, (16, 16), 2200), ("sf_cor1", -16, -2, H - .6, (24, 5), 2600),
                                ("sf_cor2", 16, -2, H - .6, (24, 5), 2600), ("sf_er1", -23, 16, H - .6, (14, 20), 3200), ("sf_er2", -4, 16, H - .6, (12, 20), 2400),
                                ("sf_er3", 11, 16, H - .6, (8, 20), 1400), ("sf_stw", 28, 14, H - .6, (8, 14), 1800), ("sf_stw2", 21, 14, ZT - .6, (6, 22), 1800),
                                ("sf_uw", -10, -18, ZT - .6, (34, 18), 6200), ("sf_uo", 22, -18, ZT - .6, (16, 16), 2200),
                                ("sf_uc1", -16, -2, ZT - .6, (24, 5), 2600), ("sf_uc2", 16, -2, ZT - .6, (24, 5), 2600),
                                ("sf_un1", -23, 16, ZT - .6, (14, 20), 2600), ("sf_ust", -4, 16, ZT - .6, (12, 20), 2400), ("sf_usto", 11, 16, ZT - .6, (8, 20), 1400)):
        SM(nm, (x, y, z), sz, pw)
    SM("sf_roofhole", (X0 + 5.5, Y1 - 5.5, 46), 15, 62000)
    kw = dict(samples=24, res=(960, 540)) if FAST else {}
    only = [a.split("=")[1].split(",") for a in sys.argv if a.startswith("--cams=")]
    def cams(lst):
        return [c for c in lst if not only or c[0] in only[0]]
    EXT = cams([("ext_street", (-78, -52, 4.5), (-4, -30, 13)), ("ext_entrance", (-14, -50, 4.5), (-10, -30, 9)), ("ext_corner", (66, -52, 4.5), (10, -28, 12))])
    GRD = cams([("eye_entry", (-10, -27, 4.5), (-8, -6, 4.2)), ("eye_waiting", (-29, -27, 4.5), (8, -16, 4.3)), ("eye_corr", (-30, -2, 4.5), (30, -1, 4.3)),
                ("eye_er1", (-13.5, 6, 4.5), (-24, 24, 3.6)), ("eye_stair_up", (28.5, 3.0, 4.5), (28.5, 22, 11)), ("eye_admin", (13.5, -9, 4.5), (24, -24, 4.0))])
    UPP = cams([("eye_ward", (-31, -8, 16.6), (4, -26, 15.5)), ("eye_collapse", (-12, 9, 16.6), (-28, 24, 17)), ("eye_ucorr", (-30, -2, 16.6), (30, -1, 16.3)),
                ("eye_landing", (22, 8, 16.6), (24, 28, 17)), ("eye_uoffice", (13.5, -9, 16.6), (26, -24, 16))])
    fog = F.fog((0, -40, 45), (420, 340, 200), .003); fm = fog.data.materials[0].node_tree.nodes["Volume Scatter"].inputs["Density"]
    if EXT:
        sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 7; sun.color = (.8, .92, .95); sun.angle = math.radians(4)
        so = bpy.data.objects.new("sun", sun); L._link(so); so.rotation_euler = Vector((.3, .55, -.8)).to_track_quat("-Z", "Y").to_euler(); so["render_only"] = True
        fm.default_value = .003
        L.render(ID, EXT, samples=kw.get("samples", 48), res=kw.get("res", (1280, 720)), avatar=(-5, -48), ambient=(.55, .68, .72), ambient_strength=1.3, exposure=1.3)
        bpy.data.objects.remove(so)
    fm.default_value = .0005
    if GRD:
        flag_upper(True)
        L.render(ID, GRD, top=(0, 0, 112) if (not only or "top_g" in only[0]) else None, avatar=(-17, -17), ambient_strength=5.0, exposure=1.5, haze=None, **kw)
        flag_upper(False)
        import os
        tp = L.OUT / ID / f"{ID}_top.png"
        if tp.exists(): os.replace(tp, L.OUT / ID / f"{ID}_top_ground.png")
    if UPP:
        L.render(ID, UPP, top=(0, 0, 112) if (not only or "top_u" in only[0]) else None, avatar=(-18, -12, ZU), ambient_strength=5.0, exposure=1.5, haze=None, **kw)
        import os
        tp = L.OUT / ID / f"{ID}_top.png"
        if tp.exists(): os.replace(tp, L.OUT / ID / f"{ID}_top_upper.png")
L.export(ID)
