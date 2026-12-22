"""bld_grocery: looted neighbourhood supermarket, 2x2 tiles (plot 80x80), ONE floor + back storeroom/office.
Footprint x[-35.7,35.7] y[-29.7,29.7] (outer brick cladding). Street = -y (shopfront). Origin = floor centre.
Run: blender -b --factory-startup --python-exit-code 3 -P bld_grocery.py [-- --norender] [-- --fast] [--cams=a,b]
"""
import sys, pathlib, math, random
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import bpy, numpy as np
from mathutils import Vector
import ilib as L

ID = "grocery"
H, T = 13.0, 1.5                      # clear height, structure wall thickness
XC, YC = 34.65, 28.65                 # wall centre lines (inner faces x=+-33.9, y=+-27.9)
XI, YI = XC - T / 2, YC - T / 2
PY = 14.0                             # partition wall (sales hall | storeroom), thick 1
R = random.Random(11)
FAST = "--fast" in sys.argv

L.reset(); L.OUT = L.ROOT
# ---------------------------------------------------------------- materials
M = L.mat
floor = M("gr_floor", "worn_tile_floor", over="concrete_moss", over_amt=.22, wet=.5, seed=3, desat=.5, dark=.6, tint=(.92, 1.0, .9))
floor2 = M("gr_floor_store", "damaged_concrete_floor", over="concrete_moss", over_amt=.25, wet=.4, seed=4, desat=.5, dark=.55, tint=(.92, 1.0, .9))
wlow = M("gr_wall_low", "painted_concrete", over="concrete_moss", over_amt=.2, seed=5, desat=.45, dark=.7, tint=(.9, 1.0, .9))
wup = M("gr_wall_up", "peeling_painted_wall", over="worn_mossy_plasterwall", over_amt=.4, seed=8, desat=.5, dark=.6, tint=(.9, 1.0, .9))
brick = M("gr_brick", "red_brick_plaster_patch_02", over="concrete_moss", over_amt=.25, seed=9, desat=.5, dark=.6)
ceilc = M("gr_roof", "dirty_concrete", over="concrete_moss", over_amt=.25, seed=2, dark=.55)
ctile = M("gr_ctile", "ceiling_interior", over="dirty_concrete", over_amt=.3, seed=6, desat=.5, dark=.6, tint=(.95, 1.0, .9))
rust = M("gr_rust", "rusty_metal_02", seed=6, desat=.5, dark=.6, metal=.6)
shut = M("gr_shutter_metal", "rusty_metal_shutter", seed=7, desat=.5, dark=.55, metal=.5)
dark = M("gr_dark", "rusty_metal_02", seed=16, desat=.8, dark=.22)
wood = M("gr_wood", "wood_peeling_paint_weathered", seed=12, desat=.5, dark=.6)
debris = M("gr_debris", "concrete_debris", over="rubble", over_amt=.5, seed=4, desat=.5, dark=.5)
rebar = M("gr_rebar", "rebar_reinforced_concrete", seed=6)
curb = M("gr_curb", "concrete_wall_008", seed=21, dark=.5)
ground = M("gr_ground", "dirty_concrete", over="concrete_moss", over_amt=.4, seed=31, dark=.45)
road = M("gr_road", "garage_floor", over="concrete_moss", over_amt=.15, seed=32, dark=.4)
moss = [L.decal_mat("gr_moss_a", "concrete_moss", seed=11, fade="bottom", amt=.5), L.decal_mat("gr_moss_b", "concrete_moss", seed=19, fade="bottom", amt=.35)]
stain = [L.decal_mat("gr_stain_a", "dirty_concrete", seed=12, fade="top", amt=.4, dark=.3), L.decal_mat("gr_stain_b", "dirty_concrete", seed=17, fade="top", amt=.55, dark=.35)]
leaves = L.soft_decal("gr_leaves", "dry_decay_leaves", seed=13, amt=.95, dark=.8)
grime = L.soft_decal("gr_grime", "dirty_concrete", seed=25, amt=.75, dark=.2)
mossf = L.soft_decal("gr_moss_floor", "concrete_moss", seed=27, amt=.9, dark=.65)
_g = L.grade
L.grade = lambda r, d=.35, k=.82, t=(.97, 1.02, .95): _g(r, d, k * .5, t)
leaf = L.ivy_mat()
L.grade = _g
stem = L.prop_mat("weed_plant_02", "weed_plant_02", L._gltf_maps("weed_plant_02")["weed_plant_02"], desat=.4, dark=.6)

BUD = {"steel_frame_shelves_01": 600, "wooden_display_shelves_01": 600, "can_rusted": 100, "long_life_food": 70, "russian_food_cans_01": 60,
       "plastic_bottle_gallon": 100, "cardboard_box_01": 90, "plastic_crate_01": 350, "plastic_crate_02": 300, "wooden_crate_02": 400, "trashbag": 300,
       "industrial_storage_cart": 900, "wicker_basket_01": 350, "caged_hanging_light": 2000, "barrel_03": 700, "metal_office_desk": 2000,
       "painted_wooden_chair_01": 1200, "wooden_bookshelf_worn": 1800, "fern_02": 500, "weed_plant_02": 600, "rollershutter_door": 1100}


import numpy as np
def seed_kit(aid, keep, budget, **weather):
    """Poly Haven kit models (variants/modules laid out in a row): keep only the wanted parts and pre-seed ilib's prototype cache."""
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
    L._proto[(aid, None)] = ob


seed_kit("rollershutter_door", lambda n: n == "rollershutter_door", 1100, grime=.55)


def P(aid, loc, **k):
    k.setdefault("budget", BUD.get(aid, 2000))
    return L.prop(aid, loc, **k)


def cyl(name, p0, p1, r, m, verts=14, ceiling=False):
    return L.cyl(name, p0, p1, r, m, verts, ceiling)


def hole2(ob, center, radius, seed=0, depth=None):
    return L.hole(ob, center, radius, seed=seed, depth=depth)


def cc(ob):
    ob["ceiling"] = True
    return ob


def pick(obs, x=None, y=None):
    for o in obs:
        d = o.dimensions
        if x is not None and abs(o.location.x - x) <= d.x / 2 + .3 and d.x > 1: return o
        if y is not None and abs(o.location.y - y) <= d.y / 2 + .3 and d.y > 1: return o
    return obs[0]


# ---------------------------------------------------------------- shell
def shell_wall(name, a, b, openings=(), up_mat=wup, trim=True, clad=None):
    """Two-band interior wall (lo painted band / up peeling plaster) + optional outer brick cladding (clad=(a2,b2,dc))."""
    lo = L.wall(name + "_lo", a, b, 4.0, T, wlow, openings=openings, trim=rust if trim else None, skirting=curb)
    up = L.wall(name + "_up", a, b, H - 4.0, T, up_mat, openings=[(o, w, max(0, bo - 4), t - 4.0) for o, w, bo, t in openings if t > 4], z0=4.0)
    cl = None
    if clad:
        a2, b2, dc = clad
        cl = L.wall(name + "_clad", a2, b2, H, .3, brick, openings=[(o + dc, w, bo, t) for o, w, bo, t in openings], collide=False)
    return lo, up, cl


# floors
L.box("floor_sales", (0, (-29.7 + PY - .5) / 2, -.5), (71.4, PY - .5 + 29.7, 1), floor, bevel=0)
L.box("floor_store", (0, (PY - .5 + 29.7) / 2, -.5), (71.4, 29.7 - PY + .5, 1), floor2, bevel=0)
# roof slab (ceiling-tagged so the top render sees inside)
roof = cc(L.box("roof", (0, 0, H + .5), (71.4, 59.4, 1), ceilc, bevel=0, collide=False))
HOLE_A, HOLE_B = (16, -2.5, H + .5), (-5, 21, H + .5)
hole2(roof, HOLE_A, 5.4, seed=7, depth=4.2)
hole2(roof, (21.5, 2, H + .5), 2.0, seed=2, depth=1.8)
hole2(roof, HOLE_B, 2.6, seed=9, depth=2.2)
L.collider("roof", (0, 0, H + .5), (71.4, 59.4, 1))

# S shopfront. x ranges (centre-line offset from -35.4)
WIN = [(-33, 12, 3, 10), (-19, 10, 3, 10), (6, 8, 3, 10), (27, 6, 3, 10)]     # x0, w, bot, top
DOORS = (-5, 8, 0, 9)
SHUT = (15, 10, 0, 10)
sopen = sorted([(x + 35.4, w, bo, t) for x, w, bo, t in WIN + [DOORS, SHUT]])
s_lo, s_up, s_cl = shell_wall("S", (-35.4, -YC), (35.4, -YC), sopen, clad=((-35.7, -YC - .9), (35.7, -YC - .9), .3))
# N back wall: loading roller x[-16,-6], back door x[0,5]
nopen = sorted([(-16 + 35.4, 10, 0, 9), (0 + 35.4, 5, 0, 8)])
n_lo, n_up, n_cl = shell_wall("N", (-35.4, YC), (35.4, YC), nopen, clad=((-35.7, YC + .9), (35.7, YC + .9), .3))
w_lo, w_up, w_cl = shell_wall("W", (-XC, -YC + .75), (-XC, YC - .75), [], clad=((-XC - .9, -29.7), (-XC - .9, 29.7), 0))
e_lo, e_up, e_cl = shell_wall("E", (XC, -YC + .75), (XC, YC - .75), [], clad=((XC + .9, -29.7), (XC + .9, 29.7), 0))
# partition sales | storeroom (doors x[-24,-18] swing, x[12,22] wide)
popen = [(-24 + 34.65, 6, 0, 8), (12 + 34.65, 10, 0, 9.5)]
p_lo = L.wall("P_lo", (-XC, PY), (XC, PY), 4.0, 1.0, wlow, openings=popen, trim=rust, skirting=curb)
p_up = L.wall("P_up", (-XC, PY), (XC, PY), H - 4, 1.0, wup, openings=[(o, w, 0, t - 4) for o, w, b_, t in popen], z0=4.0)
# blast hole through the east wall (both bands + cladding) toward the lot
for part, (cy, r, sd) in ((e_lo, (-10, 3.3, 21)), (e_up, (-10, 3.3, 21)), (e_cl, (-10, 3.3, 21))):
    hole2(pick(part, y=cy), (XC, cy, 3.6), r, seed=sd, depth=2.4)
# shutter at back loading bay and shopfront
for nm, c in (("shop_shutter", (20, -YC, 3.6)),):
    sh = P("rollershutter_door", c, budget=1200, grime=.55)
    sh.scale = (2.78, 1.0, 1.0)                      # 10 wide x 8 tall slat panel, half raised: 3.6 stud gap beneath
L.collider("shutter_front", (20, -YC, 2.0), (10, .8, 4.0))     # blocked: only the lowest 4 studs; upper gap is wall-hidden
sh2 = P("rollershutter_door", (-11, YC, 0), budget=1200, grime=.6); sh2.scale = (2.78, 1.0, 1.1)
L.collider("shutter_back", (-11, YC, 4.5), (10, .8, 9))
L.box("shutter_front_dark", (20, -YC + 3.2, 5), (10, 1, 10), wup, bevel=0, collide=False)   # unlit gap behind the half-raised shutter
L.box("shutter_hood", (20, -YC - .15, 10.4), (11.5, 1.2, 1.1), shut, bevel=.05, collide=False)

# shop windows: frames (some mullions kicked out), no glass (smashed)
for i, (x0, w, bo, to) in enumerate(WIN):
    parts = L.window(f"win{i}", (x0 + w / 2, -YC, (bo + to) / 2), w, to - bo, 0, rust, depth=.9, frame=.4, mullions=max(1, int(w // 3.5)))
    for p in parts:
        if p.name.endswith(("_m2", "_m3")) and R.random() < .55:
            bpy.data.objects.remove(p)
# entrance: double door frame + two broken leaves hanging
L.window("door_frame", (-1, -YC, 4.5), 8, 9, 0, rust, depth=.9, frame=.45, mullions=1)
for k, (dx, yw, tl) in enumerate(((-3.3, 70, 8), (1.9, -25, -4))):
    dl = L.box(f"door_leaf{k}", (dx, -YC + 1.7, 3.9), (3.3, .35, 7.4), rust, yaw=yw, collide=False, bevel=.05)
    dl.rotation_euler.x = math.radians(tl)
L.door("door_front", (-1, -YC, 4.5), 8, 9, yaw=0, leads_to="street")
L.door("door_back", (2.5, YC, 4), 5, 8, yaw=0, leads_to="back_lot")
L.door("door_loading", (-11, YC, 4.5), 10, 9, yaw=0, leads_to="back_lot_roller_closed")
L.door("door_partition_a", (-21, PY, 4), 6, 8, yaw=0, leads_to="storeroom")
L.door("door_partition_b", (17, PY, 4.5), 10, 9.5, yaw=0, leads_to="storeroom")
# fascia sign board hanging askew + cornice chunks
fa = L.box("fascia", (-14, -YC - 1.2, 11.6), (37, .5, 2.8), shut, bevel=.08, collide=False)
fa.rotation_euler = (0, math.radians(1.6), 0)
fb = L.box("fascia_b", (11, -YC - 1.2, 11.2), (15, .5, 2.6), shut, yaw=0, bevel=.08, collide=False)
fb.rotation_euler = (math.radians(7), 0, math.radians(-2))
L.box("fascia_post_a", (-32, -YC - .9, 11.0), (.6, 1, 3), rust, collide=False)
# parapet with a missing stretch
for nm, c, s in (("par_S1", (-22, -29.4, 14.7), (28, 1, 1.4)), ("par_S2", (28, -29.4, 14.7), (15, 1, 1.4)), ("par_N", (0, 29.2, 14.7), (70, 1, 1.4)),
                 ("par_W", (-35.2, 0, 14.7), (1, 58, 1.4)), ("par_E1", (35.2, -14, 14.7), (1, 28, 1.4)), ("par_E2", (35.2, 22, 14.7), (1, 14, 1.4))):
    cc(L.box(nm, c, s, brick, bevel=.05, collide=False))
L.rubble("par_rubble", (6, -27.5, 0), 4, 22, debris, seed=70, smin=.3, smax=1.2)

# ---------------------------------------------------------------- suspended ceiling (grid + tiles, many missing)
ZC = 11.5
for xe in range(-34, 35, 4):                                 # T-bars along y
    cc(L.box(f"tbar_x{xe}", (xe, (-28 + 13.5) / 2, ZC + .1), (.25, 41.5, .3), rust, collide=False, bevel=0))
for ye in list(range(-28, 13, 4)):
    cc(L.box(f"tbar_y{ye}", (0, ye, ZC + .1), (68, .25, .3), rust, collide=False, bevel=0))
for ix, xe in enumerate(range(-34, 34, 4)):
    for iy, ye in enumerate(range(-28, 12, 4)):
        c = (xe + 2, ye + 2)
        if math.hypot(c[0] - HOLE_A[0], c[1] - HOLE_A[1]) < 9.5: continue
        if R.random() < .72: continue
        t = cc(L.box(f"ctile_{ix}_{iy}", (*c, ZC - .05), (3.85, 3.85, .22), ctile, collide=False, bevel=0))
        if R.random() < .28:
            t.rotation_euler = (math.radians(R.uniform(-9, 9)), math.radians(R.uniform(-9, 9)), 0); t.location.z -= .5
# plenum: ductwork + a pipe run above the grid
cc(L.box("duct_a", (0, -9.5, 12.2), (68, 2.2, 1.0), rust, collide=False, bevel=.05))
cc(L.box("duct_b", (-12, 3, 12.2), (2.2, 28, 1.0), rust, collide=False, bevel=.05))
cyl("plenum_pipe", (-33.5, -20, 12.5), (33.5, -20, 12.5), .35, rust, 12, True)
# dead troffers + 2 live hanging caged lights only
for i, (x, y) in enumerate(((-26, -20), (-6, -22), (-22, 2), (-6, 4), (30, -22), (28, 8), (4, 9), (12, -20))):
    tf = cc(L.box(f"troffer{i}", (x, y, ZC - .3), (4.2, 1.3, .35), dark, collide=False, bevel=.03))
    if i in (2, 5): tf.rotation_euler = (math.radians(35), 0, math.radians(R.uniform(-10, 10))); tf.location.z -= 1.2
# bent hanging T-bar and sagging tile at the collapse edge
tb = cc(L.box("tbar_hang", (-4 + 16, -2.5 - 7.5, ZC - 1.2), (.25, 7, .3), rust, collide=False, bevel=0)); tb.rotation_euler.x = math.radians(35)
tt = cc(L.box("tile_hang", (16 - 4.6, -2.5 + 8.4, ZC - 1.9), (3.8, 3.8, .2), ctile, collide=False, bevel=0)); tt.rotation_euler = (math.radians(55), 0, math.radians(8))

# ---------------------------------------------------------------- lamps (2 lit)
la = cc(P("caged_hanging_light", (-12, -8, 8.6), grime=.4)); cyl("chain_a", (-12, -8, 11.5), (-12, -8, 10.2), .08, dark, 6, True)
L.light("lamp_hall", (-12, -8, 9.2), power=5200, radius=.6)
lb = cc(P("caged_hanging_light", (-21, 20, 9.4), grime=.4)); cyl("chain_b", (-21, 20, 13), (-21, 20, 11.1), .08, dark, 6, True)
L.light("lamp_store", (-21, 20, 10), power=4200, radius=.6)
for nm, loc, sz, en in (("smog_collapse", (16, -2.5, H + 3.5), 6, 6500), ("smog_small", (21.5, 2, H + 3), 3, 2200), ("smog_store", (-5, 21, H + 3), 3.5, 3000)):
    s_ = L.smog_light(nm, loc, size=sz, power=en)

# ---------------------------------------------------------------- shelving aisles (rows run N-S, double sided)
SH_W, SH_D = 3.66, 1.68
def shelf_levels():
    return (.55, 2.25, 3.95, 5.65)


CANS = [("can_rusted", None, 1.0), ("long_life_food", ["beans"], 1.0), ("long_life_food", ["tomatoes"], 1.0), ("long_life_food", ["milk"], 1.0),
        ("russian_food_cans_01", ["can_cond"], 2.6), ("plastic_bottle_gallon", None, 1.0), ("cardboard_box_01", None, .5)]


def stock(cx, cy, zl, yaw, n, span=1.4, along="y"):
    """Few leftover goods on one shelf plank (looted: sparse, knocked over, some fallen below)."""
    for _ in range(n):
        aid, keep, sc = R.choice(CANS)
        o = R.uniform(-span, span); d = R.uniform(-.4, .4)
        x, y = (cx + d, cy + o) if along == "y" else (cx + o, cy + d)
        tilt = (R.choice((0, 0, 0, 90)), 0)
        kw = dict(keep=keep) if keep else {}
        P(aid, (x, y, zl + (.2 if tilt[0] else 0)), yaw=R.uniform(0, 360), scale=sc, tilt=tilt, grime=.5, **kw)


def row(name, x, y0, n, side_missing=(), gap=None, topple=()):
    """Double-sided gondola: two back-to-back shelf runs along y at x+-.9. n modules, indices in side_missing are looted away."""
    for side in (-1, 1):
        for k in range(n):
            y = y0 + SH_W * (k + .5) + R.uniform(-.7, .7)
            if gap and gap[0] < y < gap[1]: continue
            if (side, k) in side_missing: continue
            sx = x + side * (SH_D / 2 + .05) + R.uniform(-.5, .5)
            yaw = (90 if side == 1 else 270) + R.uniform(-7, 7)
            if (side, k) in topple:                                         # fallen forward onto the aisle
                P("steel_frame_shelves_01", (sx + side * 3.3, y, .85), yaw=yaw, tilt=(0, side * 82), scale=.1 * np.array([1, 1, 1]), grime=.5)
                L.collider(f"shelf_fallen_{name}_{side}_{k}", (sx + side * 3.5, y, 1.7), (7.1, SH_W, 3.4))
                continue
            P("steel_frame_shelves_01", (sx, y, 0), yaw=yaw, scale=.1, collide=True, grime=.8, dark=.35, desat=.55)
            for zl in shelf_levels():
                if R.random() < .62:
                    stock(sx + side * .05, y, zl + .1, yaw, R.randint(2, 3), along="y")


ROWS = [("B", -11.5, -14.5, 6, {(-1, 0), (1, 3), (1, 4)}, None, {(-1, 3), (1, 1), (1, 5)}),
        ("C", 10, -14.5, 6, {(1, 5), (-1, 1)}, None, {(1, 0), (-1, 3)}),
        ("D", 22, -14.5, 6, {(-1, 4)}, (-6.5, 1.5), {(-1, 1), (1, 2)})]
# P() has a 'scale' that must be a float or tuple - fix numpy usage below
for nm_, x_, y0_, n_, miss_, gap_, top_ in ROWS:
    row(nm_, x_, y0_, n_, miss_, gap_, top_)
# end-cap crates + a leaning shelf (domino) at row C
P("steel_frame_shelves_01", (10.9, 12.4, 1.2), yaw=90, tilt=(0, 0), scale=.1)
# wall shelving (wooden display units) along W and E walls
for i in range(8):
    y = -9 + i * 3.7
    if i in (3, 6): continue
    P("wooden_display_shelves_01", (-XI + .75, y, 0), yaw=0, collide=True, grime=.85, dark=.38, desat=.6)
    for zl in (1.5, 2.7, 4.0):
        if R.random() < .5: stock(-XI + .8, y, zl + .1, 0, R.randint(1, 3), span=1.2)
for i in range(7):
    y = -2 + i * 3.7
    if i == 0: continue
    P("wooden_display_shelves_01", (XI - .75, y, 0), yaw=180, collide=True, grime=.5)
    for zl in (1.5, 2.7, 4.0):
        if R.random() < .5: stock(XI - .8, y, zl + .1, 0, R.randint(1, 3), span=1.2)

# ---------------------------------------------------------------- checkouts (3 lanes) near the entrance
def checkout(cx, cy, yaw=0, tag=""):
    # lane runs along y, 7 long x 3 wide
    L.box(f"co_body{tag}", (cx, cy, 1.6), (3.0, 7.0, 3.2), wood, collide=True, bevel=.05)
    L.box(f"co_top{tag}", (cx, cy, 3.3), (3.3, 7.3, .22), rust, collide=False, bevel=.03)
    L.box(f"co_belt{tag}", (cx + .45, cy - .4, 3.5), (1.5, 4.6, .18), dark, collide=False, bevel=.03)
    L.box(f"co_till{tag}", (cx - .75, cy + 2.4, 4.2), (1.3, 1.3, 1.5), dark, collide=False, bevel=.06)
    L.box(f"co_screen{tag}", (cx - .75, cy + 2.4, 5.4), (1.0, .2, .9), dark, yaw=12, collide=False, bevel=.03)
    L.box(f"co_divider{tag}", (cx + 1.55, cy - 1.0, 4.0), (.15, 2.2, 1.3), rust, collide=False, bevel=.02)
    for dy in (-3.4, 3.4):
        cyl(f"co_post{tag}{dy}", (cx - 1.9, cy + dy, 0), (cx - 1.9, cy + dy, 3.6), .12, rust, 8)


P("industrial_storage_cart", (-8, -24, 0), yaw=30, scale=.85, collide=True, grime=.8, dark=.4)
P("industrial_storage_cart", (4.6, -18, 1.3), yaw=170, scale=.85, tilt=(0, 78), grime=.8, dark=.4)
L.collider("cart_fallen", (4.6, -18, 1.8), (4.5, 3.5, 3.6))

# ---------------------------------------------------------------- collapse (aisle between rows C and D)
slabA = L.box("slab_fallen_a", (16.5, -2, 2.3), (7.5, 4.2, .9), ceilc, yaw=-20, collide=False, bevel=.12); slabA.rotation_euler.x = .24
slabB = L.box("slab_fallen_b", (13.4, 3.5, 1.7), (4.2, 3, .8), ceilc, yaw=40, collide=False, bevel=.12); slabB.rotation_euler.y = -.3
L.collider("collapse_pile", (16, -2, 1.8), (9, 6.5, 3.6))
for i, (cx, cy, r, k, z) in enumerate([(16, -2.5, 4.2, 70, 0), (16.5, -2, 3.0, 40, .8), (15.5, -2.3, 1.9, 18, 1.6), (13.5, 3.0, 2.4, 22, 0),
                                       (19, -5.5, 2.4, 24, 0), (10.5, -5, 1.6, 12, 0)]):
    L.rubble(f"pile_{i}", (cx, cy, z), r, k, debris, seed=40 + i, smin=.5, smax=2.0)
L.rubble("pile_spill", (16, 2.6, 0), 3.4, 18, debris, seed=71, smin=.2, smax=.7)
L.rubble("pile_spill2", (15, -8, 0), 2.8, 14, debris, seed=72, smin=.2, smax=.6)
for i, (x, y, rx, ry) in enumerate([(14.8, -3.5, .5, .3), (17.9, -1.0, -.4, .35), (16.4, -4.2, .3, -.6), (19.3, -3.0, -.5, .2)]):
    b = L.box(f"rebar_{i}", (x, y, 3.8), (.2, .2, 4.4), rebar, collide=False, bevel=0); b.rotation_euler = (rx, ry, 0)
L.puddle("puddle_big", (16, -2.5, 0), (13, 9.5), yaw=10, z=.05)
L.puddle("puddle_b", (15, 5.5, 0), (6, 4), yaw=-30, z=.052)
L.floor_decal("moss_collapse", (16, -3, 0), (16, 12), mossf, z=.03, yaw=0)
L.floor_decal("leaves_collapse", (14, 3, 0), (10, 6), leaves, z=.035, yaw=15)
for i, (x, y, l) in enumerate([(11.8, -5.0, 8.5), (14.2, 1.5, 7.0), (19.8, -.6, 9.4), (20.5, -4.4, 6.5), (13, -.5, 5.5), (18, 2.4, 7.2)]):
    L.vine(f"vine_{i}", (x, y, H + .3), l, leaf, stem, seed=i + 3, leaves=int(l * 8), sway=1.4)
for i, (x, y, s) in enumerate([(12.0, -.5, 1.0), (19.5, -.2, .9), (14.5, -6.5, 1.1), (20.2, 5, .8)]):
    P("fern_02", (x, y, .15), yaw=i * 70, scale=s, budget=500, wet=.2)

# ---------------------------------------------------------------- floor clutter: scattered goods, spills, trash
for cx, cy, r, n in ((-16, -12, 6, 12), (0, -19, 8, 14), (-3, -4, 6, 8), (28, -20, 5, 9), (4, 8, 6, 7), (26, 8, 5, 6), (-28, 4, 4, 5)):
    for _ in range(n):
        aid, keep, sc = R.choice(CANS)
        a = R.uniform(0, 6.283); d = r * math.sqrt(R.random())
        kw = dict(keep=keep) if keep else {}
        P(aid, (cx + d * math.cos(a), cy + d * math.sin(a), 0), yaw=R.uniform(0, 360), scale=sc, tilt=(R.choice((0, 90)), 0), grime=.5, **kw)
for x, y in ((-30, -26.7), (24, -26), (6, 11), (31, -4), (-4, 12), (-17, 8)):
    P("trashbag", (x, y, 0), yaw=R.uniform(0, 360), scale=R.uniform(.8, 1.1))
for x, y, z, yw in ((-33, -26, 0, 5), (-33, -24.7, 0, 20), (-32.7, -25.4, .85, 40)):
    P("plastic_crate_01", (x, y, z), yaw=yw, collide=z == 0)
for x, y, yw in ((5.5, -14.5, 25), (7.8, -13, -40)):
    P("plastic_crate_02", (x, y, 0), yaw=yw, collide=True)
for i, (x, y, w, d_, yw) in enumerate([(-25, -4, 9, 5, 20), (-8, -22, 8, 4, -15), (4, -10, 10, 5, 70), (28, -14, 9, 6, 5), (-28, 8, 6, 6, 0), (30, 10, 8, 6, 30)]):
    L.floor_decal(f"grime_{i}", (x, y, 0), (w, d_), grime, z=.025 + i * .0004, yaw=yw)
for i, (x, y, w, d_, yw) in enumerate([(-7, -26, 5.5, 3, 15), (-19, -1, 4.5, 3, 40), (28.5, -5, 6, 3.5, -10), (-2, 9, 4, 2.4, 70), (-27, -16, 3.5, 2.4, 0)]):
    L.puddle(f"puddle_{i}", (x, y, 0), (w, d_), yaw=yw, z=.04 + i * .0004)
L.floor_decal("leaves_door", (-1, -24, 0), (8, 5), leaves, z=.034, yaw=-10)
L.rubble("glassy_litter", (-1, -25.3, 0), 3.2, 10, debris, seed=88, smin=.15, smax=.5)
for x, y in ((-24, -26.8), (-14, -26.8), (-12, 12.6), (28, 12.6), (-33, -8), (33, 8)):
    L.rubble(f"litter_{x}_{y}", (x, y, 0), 1.8, 6, debris, seed=int(abs(x * 3 + y)) + 90, smin=.2, smax=.6)
for i, (x, y) in enumerate(((-33, -20), (-31, 11), (31, -26), (33, 0), (-9, 12.8))):
    P("fern_02", (x, y, 0), yaw=i * 70, scale=.9, budget=500, wet=.2)

# ---------------------------------------------------------------- back storeroom
sx0, sx1 = -XI, 21.2       # open stock area x[-33.9, 21.2]; office x[22.2,33.9]
def pallet(name, cx, cy, yaw=0, z=0, tilt=0):
    cy_ = math.cos(math.radians(yaw)); sy_ = math.sin(math.radians(yaw))
    def at(dx, dy, dz, sx, sy, sz, tag):
        b = L.box(f"{name}_{tag}", (cx + dx * cy_ - dy * sy_, cy + dx * sy_ + dy * cy_, z + dz), (sx, sy, sz), wood, yaw=yaw, collide=False, bevel=0)
        return b
    for dy in (-1.45, 0, 1.45):
        at(0, dy, .25, 4.0, .45, .4, f"s{dy}")
    for dx in (-1.7, -.6, .6, 1.7):
        at(dx, 0, .55, .45, 3.3, .12, f"b{dx}")
    for dx in (-1.7, 0, 1.7):
        at(dx, 0, .08, .5, 3.3, .12, f"t{dx}")
    L.collider(name, (cx, cy, z + .3), (4.0, 3.3, .6), yaw)


def stack(cx, cy, yaw, layers=2, mix=("cardboard_box_01",)):
    pallet(f"pal_{cx:.0f}_{cy:.0f}", cx, cy, yaw)
    for l in range(layers):
        for dx, dy in ((-.9, -.7), (.9, -.7), (-.9, .7), (.9, .7)):
            if R.random() < .15: continue
            aid = R.choice(mix)
            ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            P(aid, (cx + dx * ca - dy * sa, cy + dx * sa + dy * ca, .6 + l * 1.05), yaw=yaw + R.uniform(-12, 12), scale=(1.0, 1.0, 1.0))
    L.collider(f"stack_{cx:.0f}_{cy:.0f}", (cx, cy, 1.4), (4.1, 3.4, 2.6), yaw)


stack(-30, 18, 0, 2); stack(-30, 22.5, 5, 1); stack(-24, 24, 90, 2); stack(-8, 17.5, 0, 2, ("cardboard_box_01", "wooden_crate_02"))
stack(2, 24, 15, 1, ("plastic_crate_02",)); stack(10, 18, -8, 2)
pf = L.box("pal_fallen_leans", (-14.5, 22.4, 1.2), (4.0, 3.3, .3), wood, yaw=20, collide=False, bevel=0); pf.rotation_euler.y = .4
for i, (x, y, yw) in enumerate(((-17.5, 17, 20), (-18.5, 18.1, 80), (4, 18.5, 40), (-9.2, 24.6, 10), (9.5, 24.5, 70), (-26.5, 18, 30))):
    P("cardboard_box_01", (x, y, 0), yaw=yw, collide=True)
for i, (x, y) in enumerate(((-33, 18), (-32.2, 20.6), (20.5, 26.6))):
    P("barrel_03", (x, y, 0), yaw=i * 50, collide=True, grime=.5)
for i, (x, y, yw) in enumerate(((-3.6, 20.3, 30), (14.5, 25.5, 10), (-23, 20.5, 90))):
    P("wooden_crate_02", (x, y, 0), yaw=yw, collide=True)
# steel racking along the north wall: west run + east run
for k in range(4):
    P("steel_frame_shelves_01", (-31.5 + k * SH_W, YI - .95, 0), yaw=180, collide=True, scale=.1, grime=.5)
    for zl in shelf_levels():
        if R.random() < .6: P("cardboard_box_01", (-31.5 + k * SH_W + R.uniform(-.9, .9), YI - .95, zl + .1), yaw=R.uniform(-10, 10) + 90 * R.randrange(2))
for k in range(2):
    P("steel_frame_shelves_01", (7.5 + k * SH_W, YI - .95, 0), yaw=180, collide=True, scale=.1, grime=.5)
    for zl in shelf_levels():
        if R.random() < .55: P("plastic_crate_02", (7.5 + k * SH_W + R.uniform(-.8, .8), YI - .95, zl + .1), yaw=R.uniform(-10, 10))
L.rubble("store_rub", (-5, 21, 0), 3.2, 30, debris, seed=95, smin=.3, smax=1.4)
L.puddle("puddle_store", (-5, 20.5, 0), (7, 5), yaw=25, z=.05)
L.floor_decal("leaves_store", (-4, 22, 0), (8, 6), leaves, z=.034, yaw=-30)
L.puddle("puddle_store2", (12, 16.5, 0), (4.5, 2.6), yaw=0, z=.05)
for i, (x, l) in enumerate([(-6.5, 8.0), (-3.4, 6.5), (-5.2, 9.0)]):
    L.vine(f"svine_{i}", (x, 21 + (i - 1) * 1.1, H + .3), l, leaf, stem, seed=i + 30, leaves=int(l * 8), sway=1.2)
for i, (x, y) in enumerate(((-7, 19), (-3, 23), (-2.5, 20.5))):
    P("fern_02", (x, y, .15), yaw=i * 60, scale=.9, budget=500, wet=.2)
# office (NE corner): walls, door, desk/chair/bookshelf
L.wall("off_S", (22.2, 17), (34.5, 17), H, 1.0, wup, openings=[(3, 5, 0, 7.8)], trim=rust, skirting=curb)
L.wall("off_W", (22.2, 17.5), (22.2, 28), H, 1.0, wup, trim=rust, skirting=curb)
L.door("door_office", (27.7, 17, 3.9), 5, 7.8, yaw=0, leads_to="office")
P("metal_office_desk", (29.5, 24.5, 0), yaw=180, collide=True, grime=.5)
P("painted_wooden_chair_01", (29.3, 22.6, 0), yaw=-70, grime=.6, tilt=(0, 0))
P("wooden_bookshelf_worn", (24.0, 27.1, 0), yaw=180, collide=True, grime=.5)
L.rubble("office_rub", (31.5, 20, 0), 2, 8, debris, seed=97, smin=.2, smax=.6)
L.floor_decal("office_stain", (28, 22, 0), (8, 6), grime, z=.03, yaw=30)

# ---------------------------------------------------------------- weathering strips on interior faces + exterior
def wall_dec(prefix, a, b, side, gaps, hmoss=(1.8, 3.4), seedn=0, ext=False, h=H):
    x = 0.0; Lw = (Vector((*b, 0)) - Vector((*a, 0))).length; u = (Vector((*b, 0)) - Vector((*a, 0))).normalized()
    while x < Lw - 2:
        ln = min(R.uniform(5, 12), Lw - x); p0 = Vector((*a, 0)) + u * x; p1 = p0 + u * ln
        if not any(g0 < x + ln / 2 < g1 for g0, g1 in gaps) and R.random() > .25:
            L.strip(f"{prefix}_m{int(x)}", (p0.x, p0.y), (p1.x, p1.y), 0, R.uniform(*hmoss), moss[R.randrange(2)], off=.12 if not ext else .08, side=side)
        x += ln + R.uniform(0, 3)
    x = 0.0
    while x < Lw - 2:
        ln = min(R.uniform(6, 14), Lw - x); p0 = Vector((*a, 0)) + u * x; p1 = p0 + u * ln
        if not any(g0 < x + ln / 2 < g1 for g0, g1 in gaps):
            L.strip(f"{prefix}_s{int(x)}", (p0.x, p0.y), (p1.x, p1.y), h - R.uniform(4, 6.5), 6.5, stain[R.randrange(2)], off=.05, side=side)
        x += ln + R.uniform(0, 3)


def offs(*ranges, base):   # x ranges -> distance-from-a gaps
    return [(a - base, b - base) for a, b in ranges]


wall_dec("iS", (-XI, -YI), (XI, -YI), 1, offs((-33, -21), (-19, -9), (-5, 3), (6, 14), (15, 25), (27, 33), base=-XI))
wall_dec("iN", (-XI, YI), (XI, YI), -1, offs((-16, -6), (0, 5), base=-XI))
wall_dec("iW", (-XI, -YI), (-XI, YI), -1, [])
wall_dec("iE", (XI, -YI), (XI, YI), 1, [(14, 20)])
wall_dec("iP", (-XI, PY - .5), (XI, PY - .5), -1, [(10, 16), (46, 58)], h=H)
wall_dec("iP2", (-XI, PY + .5), (XI, PY + .5), 1, [(10, 16), (46, 58)], h=H)
# exterior: moss up from the pavement, stain streaks, cracked cladding
wall_dec("xS", (-35.7, -29.78), (35.7, -29.78), -1, offs((-33, -21), (-19, -9), (-5, 3), (6, 14), (15, 25), (27, 33), base=-35.7), hmoss=(2, 4.5), ext=True)
wall_dec("xN", (-35.7, 29.78), (35.7, 29.78), 1, offs((-16, -6), (0, 5), base=-35.7), hmoss=(2, 4.5), ext=True)
wall_dec("xW", (-35.78, -29.7), (-35.78, 29.7), 1, [], hmoss=(2, 4.5), ext=True)
wall_dec("xE", (35.78, -29.7), (35.78, 29.7), -1, [(14, 22)], hmoss=(2, 4.5), ext=True)

# ---------------------------------------------------------------- exterior lot (render-only; city supplies real ground)
for nm, c, s, m_ in (("ext_walk", (0, -35, -.55), (150, 10, .9), ground), ("ext_road", (0, -63, -.6), (200, 46, .8), road), ("ext_side", (-42, 0, -.55), (14, 62, .9), ground),
                     ("ext_side2", (42, 0, -.55), (14, 62, .9), ground), ("ext_back", (0, 36, -.55), (100, 12, .9), ground)):
    g = L.box(nm, c, s, m_, bevel=0, collide=False); g["render_only"] = True
for x, y, s in ((-30, -31.5, 1.3), (-8, -31, 1.4), (4, -31.5, 1.1), (28, -31, 1.4), (-34.5, -31, 1.2), (36.5, -22, 1.4), (36.8, 10, 1.3)):
    P("fern_02", (x, y, 0), yaw=R.uniform(0, 360), scale=s, budget=500, wet=.2)
for x, y in ((-18, -32), (12, -31.5), (33, -31), (-36.8, 5), (-36.5, -15)):
    P("weed_plant_02", (x, y, 0), yaw=R.uniform(0, 360), scale=1.2)
for x, y, yw, tl in ((-6.5, -33.5, 20, (0, 0)), (-2, -32.6, 70, (0, 0)), (32.5, -33, 40, (0, 0))):
    P("trashbag", (x, y, 0), yaw=yw)
P("industrial_storage_cart", (-14, -34, 0), yaw=75, scale=.85, tilt=(0, 0), collide=False)
P("industrial_storage_cart", (36.5, -34, .7), yaw=20, scale=.85, tilt=(80, 0))
P("barrel_03", (-34.5, -33.4, 0), yaw=20, collide=False)
P("plastic_crate_01", (24, -32.6, 0), yaw=15); P("plastic_crate_01", (23.8, -32.5, .9), yaw=40)
for x, y in ((-33, -31.7), (-9, -32), (7, -31.8), (30, -31.2)):
    L.rubble(f"xrub_{x}", (x, y, 0), 2.4, 12, debris, seed=int(abs(x)) + 120, smin=.25, smax=.9)
L.floor_decal("x_leaves", (2, -33, 0), (22, 5), leaves, z=-.08 + .12, yaw=3)

# ---------------------------------------------------------------- THEME: looted warren of stalls (west block), barricade, tarps, signs, marks
tarp = M("gr_tarp", "peeling_painted_wall", over="concrete_moss", over_amt=.3, seed=44, desat=.7, dark=.38, tint=(.8, .95, .75))
signb = M("gr_signboard", "peeling_painted_wall", seed=45, desat=.7, dark=.42, tint=(.95, .95, .85))


def panel(name, c, size, m=shut, yaw=0, rx=0, ry=0, collide=True):
    b = L.box(name, c, size, m, yaw=yaw, collide=collide, bevel=0)
    b.rotation_euler.x = rx; b.rotation_euler.y = ry
    return b


def tarp_sheet(name, c, size, rx=0, ry=0, yaw=0):
    t = cc(panel(name, c, size, tarp, yaw=yaw, rx=rx, ry=ry, collide=False))
    return t


def sign(x, y, z, yaw=0, h=6.0, w=1.7):
    """Hand-painted vertical sign: faded board + crude dark glyph bars (geometry only, no emission)."""
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    panel(f"sign_{x:.0f}_{y:.0f}_{z:.0f}", (x, y, z + h / 2), (w, .18, h), signb, yaw=yaw, collide=False)
    k = int(h // 1.2)
    for i in range(k):
        gw = w * R.uniform(.35, .7); gz = z + h - .7 - i * (h - 1.0) / k
        ox = R.uniform(-.15, .15)
        panel(f"glyph_{x:.0f}_{y:.0f}_{i}_{z:.0f}", (x + ca * ox + sa * .12, y + sa * ox - ca * .12 * -1 * 0 + (.12 * ca), gz), (gw, .06, .28), dark, yaw=yaw, collide=False)
        if R.random() < .5:
            panel(f"glyphv_{x:.0f}_{y:.0f}_{i}_{z:.0f}", (x + ca * ox + sa * .12, y + sa * ox + .12 * ca, gz - .3), (.22, .06, .7), dark, yaw=yaw, collide=False)


def xmark(x, y, z, yaw=0, s=1.6):
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    for sg in (-1, 1):
        b = panel(f"xm_{x:.0f}_{y:.0f}_{z:.0f}_{sg}", (x, y, z), (s, .07, .22), rust, yaw=yaw, collide=False)
        b.rotation_euler.y = sg * .75


def tally(x, y, z, yaw=0, n=5):
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    for i in range(n):
        d = (i - n / 2) * .35
        panel(f"tal_{x:.0f}_{y:.0f}_{z:.0f}_{i}", (x + ca * d, y + sa * d, z), (.1, .07, 1.1), rust, yaw=yaw, collide=False)


def hang(name, a, b, sag=1.2, n=7, r=.1):
    a, b = Vector(a), Vector(b)
    pts = [a.lerp(b, i / n) - Vector((0, 0, sag * math.sin(math.pi * i / n))) for i in range(n + 1)]
    for i in range(n):
        cyl(f"{name}_{i}", pts[i], pts[i + 1], r, dark, 6, True)


# spine of sheet-metal partitions at x=-22 (gaps 5.2 wide stay open = stall entrances)
PAN = [(-27.0, -21.5, 9.0), (-16.3, -10.5, 8.0), (-5.3, .5, 9.5), (5.7, 12.0, 8.5)]
for i, (y0, y1, h_) in enumerate(PAN):
    ln = y1 - y0
    panel(f"spine_a{i}", (-22, (y0 + y1) / 2, h_ / 2), (.3, ln, h_), shut, collide=True)
    panel(f"spine_b{i}", (-22.3, (y0 + y1) / 2 + R.uniform(-.6, .6), h_ / 2 - .6 + 1), (.2, ln * .45, h_ - 1.2), rust, collide=False, ry=R.uniform(-.03, .03))   # patched lap
    for k in range(int(ln // 2.2)):
        panel(f"spine_post{i}_{k}", (-21.8, y0 + .8 + k * 2.2, h_ / 2 - .3), (.22, .35, h_ - .4), rust, collide=False)
# stall dividers
for i, (y, x0, x1, h_) in enumerate(((-13.4, -33.9, -27, 8), (-1.8, -33.9, -26.5, 8.5), (8, -33.9, -27.5, 7.5))):
    panel(f"div{i}", ((x0 + x1) / 2, y, h_ / 2), (x1 - x0, .25, h_), shut if i != 1 else wood, collide=True)
# improvised counters facing the aisle: crate legs + plank top + sheet front
for i, cy in enumerate((-24.2, -13.4, -2.4, 8.8)):
    ln = 5.0
    panel(f"ctr_top{i}", (-19.2, cy, 3.5), (2.3, ln, .22), wood, collide=False, ry=R.uniform(-.02, .02))
    panel(f"ctr_front{i}", (-18.0, cy, 1.7), (.15, ln - .4, 3.2), shut, collide=False)
    L.collider(f"ctr{i}", (-19.2, cy, 1.7), (2.4, ln, 3.5))
    for dy in (-ln / 2 + .6, ln / 2 - .6):
        P("wooden_crate_02" if i % 2 else "plastic_crate_02", (-19.4, cy + dy, 0), yaw=90 + R.uniform(-15, 15), grime=.8, dark=.45)
    for dd in range(R.randint(3, 6)):
        aid, keep, sc = R.choice(CANS)
        kw = dict(keep=keep) if keep else {}
        P(aid, (-19.4 + R.uniform(-.7, .7), cy + R.uniform(-2, 2), 3.65), yaw=R.uniform(0, 360), scale=sc, tilt=(R.choice((0, 0, 90)), 0), grime=.7, dark=.5, **kw)
    tarp_sheet(f"ctr_tarp{i}", (-19.5, cy, 9.0 - (i % 2) * .6), (6.5, 5.5, .08), rx=R.uniform(-.18, .18), ry=R.uniform(.1, .3))
    hang(f"ctr_cab{i}", (-22, cy - 2.5, 11.4), (-17, cy + 2.5, 10.8), sag=1.6)
# stall shutters half-down in two gaps (blocked below by a collider), third gap and fourth stay open
for gy, k in ((-18.9, 0), (3.1, 1)):
    sh_ = P("rollershutter_door", (-22, gy, 4.4), grime=.8, yaw=90); sh_.scale = (1.45, 1.0, .85)
    L.collider(f"stallshut{k}", (-22, gy, 2.2), (.8, 5.2, 4.4))
# bedrolls, nests and rotted piles inside stalls
for bx, by, yw in ((-29, -18, 20), (-30, 3, -30)):
    panel(f"bed_mat{bx}", (bx, by, .18), (3.4, 6.5 if False else 5.2, .36), tarp, yaw=yw, collide=False)
    cyl(f"bed_roll{bx}", (bx + 1.2, by - 2.3, .65), (bx + 1.2, by + 2.3, .65), .55, tarp, 10)
    L.rubble(f"bed_junk{bx}", (bx - 1.5, by + 3, 0), 1.8, 8, debris, seed=int(abs(bx)) + 5, smin=.2, smax=.6)
    tarp_sheet(f"leanto{bx}", (bx - 1, by, 6.2), (5.5, 6.5, .08), rx=.0, ry=.35, yaw=yw)
for i, (x, y) in enumerate(((-30, -24), (-27.5, -9), (-28.5, -5), (-31, 9), (-29, 12.5))):
    for _ in range(4):
        aid, keep, sc = R.choice(CANS); kw = dict(keep=keep) if keep else {}
        P(aid, (x + R.uniform(-1.4, 1.4), y + R.uniform(-1.4, 1.4), 0), yaw=R.uniform(0, 360), scale=sc, tilt=(90, 0), grime=.9, dark=.4, **kw)
    P("trashbag", (x + 1.2, y - 1.2, 0), yaw=R.uniform(0, 360), scale=1.0)
# hanging tarps + cable bundles across the main hall
for i, (x, y, w_, d_, rx, ry) in enumerate(((-8, -14, 7, 6, .15, .1), (6, -22, 6, 5.5, -.12, .2), (-1, 4, 6, 6, .1, -.15), (28, -4, 6, 6, .2, .1))):
    tarp_sheet(f"htarp{i}", (x, y, 9.4), (w_, d_, .08), rx=rx, ry=ry)
for i, (a, b) in enumerate((((-14, -24, 11.4), (-3, -6, 11.0)), ((-3, -24, 11.4), (8, 2, 11.0)), ((30, -22, 11.4), (22, 9, 11.0)), ((-33, 10, 11.4), (-14, -6, 11.0)))):
    hang(f"hb{i}", a, b, sag=2.4, r=.14)
    hang(f"hb{i}b", (a[0] + .4, a[1], a[2] - .3), (b[0] + .4, b[1], b[2] - .3), sag=2.8, r=.1)
# barricade over the wide partition door (x12..22, y14): sheet, planks, crates, a toppled shelf
panel("bar_sheet", (17, PY - 1.2, 3.5), (9.5, .3, 7.0), shut, yaw=0, collide=False, rx=-.08)
for i in range(6):
    panel(f"bar_plank{i}", (13 + i * 1.8, PY - 1.7, 3.6), (.4, .2, 7.8), wood, collide=False, ry=R.uniform(.7, 1.0) * (1 if i % 2 else -1))
P("steel_frame_shelves_01", (17, PY - 2.4, 1.0), yaw=0, tilt=(70, 0), scale=.1, grime=.9)
for i, x in enumerate((13, 15.5, 18, 20.5)):
    P("wooden_crate_02", (x, PY - 3.2, 0 if i % 2 == 0 else 1.5), yaw=90 + R.uniform(-20, 20), grime=.8, dark=.45)
L.collider("barricade", (17, PY - 1.8, 4.0), (10, 3.2, 8.0))
xmark(17, PY - 1.45, 5.2, 0, 2.4)
# signs and scavenger marks
sign(-17.5, -27.6, 5.0, 0, 6.5); sign(-8, -27.6, 5.5, 0, 5.5); sign(-22.4, -5, 4.5, 90, 5.0); sign(6, 13.0, 5.0, 0, 6.0)
sign(-31, 13.1, 4.5, 0, 6.0); sign(33.5, 6, 4.5, 270, 5.5)
xmark(-4, -27.55, 6.5, 0); xmark(-33.7, -12, 5.0, 90, 1.8); xmark(9.5, 13.52, 6.0, 0, 1.8)
tally(-33.7, 0, 4.5, 90); tally(-3.4, -27.55, 4.2, 0, 4); tally(33.7, -20, 5.5, 90, 6)
# exterior: sheet awning over the entrance, AC units, roof tank + tin shack, facade signs, cable runs
panel("awning", (-1, -31.4, 9.8), (11, 3.8, .14), shut, collide=False, rx=.3)
for dx in (-5.8, 3.8):
    cyl(f"awn_post{dx}", (dx, -32.9, 0), (dx, -32.9, 8.6), .18, rust, 8)
sign(-7, -30.2, 3.5, 0, 7.5, 1.9); sign(4.5, -30.2, 4.0, 0, 6.5, 1.6); sign(26, -30.2, 3.5, 0, 7.5, 1.6)
for i, (y, z) in enumerate(((-21, 8.5), (-7, 9.0), (6, 8.2), (19, 8.8))):
    panel(f"ac{i}", (36.9, y, z), (1.9, 3.4, 2.6), dark, collide=False); panel(f"ac_br{i}", (36.5, y, z - 1.6), (1.4, 3.6, .2), rust, collide=False)
    cyl(f"ac_pipe{i}", (36.9, y, z + 1.3), (36.9, y, 13.2), .15, rust, 8)
    hang(f"ac_cab{i}", (36.5, y, z + .4), (36.5, y + 5, z + 1.0), sag=.9, r=.09)
cyl("tank", (-20, 14, 14), (-20, 14, 18.5), 2.4, rust, 18, True)
for dx, dy in ((-1.6, -1.6), (1.6, -1.6), (-1.6, 1.6), (1.6, 1.6)):
    cyl(f"tank_leg{dx}{dy}", (-20 + dx, 14 + dy, 14), (-20 + dx, 14 + dy, 13.8), .2, rust, 6)
panel("tin_shack_w1", (24, 18, 16.0), (8, .2, 4.0), shut, collide=False); panel("tin_shack_w2", (24, 24, 16.0), (8, .2, 4.0), shut, collide=False)
panel("tin_shack_roof", (24, 21, 18.2), (9, 7.5, .18), rust, collide=False, rx=.2)
for i, (a, b) in enumerate((((-30, -30.3, 12.8), (-16, -30.3, 9.6)), ((6, -30.3, 12.8), (22, -30.3, 9.0)))):
    hang(f"fc{i}", a, b, sag=1.5, r=.15); hang(f"fc{i}b", (a[0], a[1], a[2] - .4), (b[0], b[1], b[2] - .4), sag=1.9, r=.1)

# ---------------------------------------------------------------- entrance warren pass
def sign_f(x, y, z, h=7.0, w=1.8):    # glyphs on the -y face (toward the street / entrance viewer)
    panel(f"signf_{x:.0f}_{z:.0f}", (x, y, z + h / 2), (w, .18, h), signb, collide=False)
    for i in range(5):
        gz = z + h - .8 - i * (h - 1.2) / 5; gw = w * R.uniform(.4, .75)
        panel(f"signfg_{x:.0f}_{i}", (x + R.uniform(-.15, .15), y - .12, gz), (gw, .06, .3), dark, collide=False)
        if R.random() < .6: panel(f"signfv_{x:.0f}_{i}", (x + R.uniform(-.2, .2), y - .12, gz - .35), (.24, .06, .75), dark, collide=False)


# east spine of stalls (x=7.8) with counters; gaps 5 wide
for i, (y0, y1, h_) in enumerate(((-26.5, -19.5, 8.5), (-14.0, -6.5, 9.0))):
    panel(f"espine{i}", (7.8, (y0 + y1) / 2, h_ / 2), (.3, y1 - y0, h_), shut, collide=True)
    panel(f"espine_p{i}", (7.5, (y0 + y1) / 2 + .5, h_ / 2 + .3), (.2, (y1 - y0) * .5, h_ - 1.5), rust, collide=False)
    cy = (y0 + y1) / 2
    panel(f"ector_top{i}", (5.8, cy, 3.5), (2.2, 5.0, .22), wood, collide=False)
    panel(f"ector_front{i}", (4.75, cy, 1.7), (.15, 4.6, 3.2), shut, collide=False)
    L.collider(f"ector{i}", (5.8, cy, 1.7), (2.3, 5.0, 3.5))
    P("wooden_crate_02", (6.0, cy - 2.0, 0), yaw=90, grime=.8, dark=.45); P("plastic_crate_02", (6.0, cy + 2.0, 0), yaw=80, grime=.8, dark=.45)
    tarp_sheet(f"etarp{i}", (5.0, cy, 8.8), (6.5, 5.6, .08), rx=R.uniform(-.2, .2), ry=-.25)
    for _ in range(4):
        aid, keep, sc = R.choice(CANS); kw = dict(keep=keep) if keep else {}
        P(aid, (5.8 + R.uniform(-.7, .7), cy + R.uniform(-2, 2), 3.65), yaw=R.uniform(0, 360), scale=sc, tilt=(R.choice((0, 90)), 0), grime=.7, dark=.5, **kw)
sign_f(7.2, -17.0, 1.5, 7.5, 1.9)
# chicane barricade narrowing the entry (walkable gap kept ~5.5)
panel("chic_sheet_w", (-6.2, -21.5, 3.4), (.3, 5.0, 6.8), shut, yaw=-20, collide=True)
for i in range(4): panel(f"chic_pl_w{i}", (-5.4, -23.2 + i * 1.5, 3.6), (.35, .2, 7.0), wood, collide=False, ry=(.5 if i % 2 else -.5))
P("wooden_crate_02", (-6.0, -19.2, 0), yaw=50, grime=.8, dark=.45); P("plastic_crate_02", (-6.4, -18.4, 0), yaw=10, grime=.8, dark=.45)
panel("chic_sheet_e", (4.0, -14.8, 3.4), (.3, 4.5, 6.8), shut, yaw=25, collide=True)
panel("chic_barrel", (3.4, -12.9, 1.5), (1.8, 1.8, 3.0), rust, collide=True)
P("barrel_03", (3.2, -16.7, 0), yaw=30, collide=True, grime=.8); P("steel_frame_shelves_01", (3.6, -12.0, .85), yaw=90, tilt=(0, 80), scale=.1, grime=.9)
sign_f(-1.5, -9.0, 0.5, 8.0, 2.0); panel("sign_post_a", (-1.5, -9.1, 4.0), (.3, .3, 8.2), rust, collide=True)
# low tarps + cable bundles over the entry hall
for i, (x, y, w_, d_, rx, ry) in enumerate(((-2, -16, 8, 6, .2, .12), (0, -6, 9, 6, -.18, .1), (-3, 5, 8, 6, .12, -.2))):
    tarp_sheet(f"etarp_h{i}", (x, y, 8.0 - i * .3), (w_, d_, .08), rx=rx, ry=ry)
for i, (a, b) in enumerate((((-6, -27, 9.5), (4, -4, 8.5)), ((3, -27, 9.2), (-4, 8, 8.2)), ((-12, -12, 10), (8, -10, 8.8)))):
    hang(f"elow{i}", a, b, sag=2.2, r=.13); hang(f"elow{i}b", (a[0] + .5, a[1], a[2] - .3), (b[0] + .5, b[1], b[2] - .3), sag=2.6, r=.09)
# scavenger bedroll near the entry + junk piles + leaf litter
panel("bed_mat_e", (-9.5, -21.5, .18), (3.4, 5.4, .36), tarp, yaw=-15, collide=False)
cyl("bed_roll_e", (-8.0, -23.8, .65), (-8.0, -19.2, .65), .55, tarp, 10)
tarp_sheet("leanto_e", (-10.5, -21.5, 6.0), (5.5, 6.5, .08), ry=.35, yaw=-15)
for cx, cy, r, n in ((-3, -20, 5, 14), (1, -12, 6, 14), (-6, -6, 5, 10)):
    for _ in range(n):
        aid, keep, sc = R.choice(CANS); kw = dict(keep=keep) if keep else {}
        a = R.uniform(0, 6.283); d = r * math.sqrt(R.random())
        P(aid, (cx + d * math.cos(a), cy + d * math.sin(a), 0), yaw=R.uniform(0, 360), scale=sc, tilt=(R.choice((0, 90, 90)), 0), grime=.8, dark=.45, **kw)
for x, y, rr in ((-3, -18, 3.5), (2, -10, 3.8), (-5, -4, 3.0), (6, -22, 3.0)):
    L.rubble(f"entry_rub{x}", (x, y, 0), rr, 14, debris, seed=int(abs(x * 7 + y)) + 150, smin=.2, smax=.8)
for i, (x, y, w_, d_, yw) in enumerate(((-2, -14, 12, 10, 20), (-1, -3, 10, 8, -25), (0, -23, 11, 6, 5))):
    L.floor_decal(f"entry_leaves{i}", (x, y, 0), (w_, d_), leaves, z=.036 + i * .0004, yaw=yw)
L.spawn((-1, -24.5, 0), yaw=0)
L.note("Single storey sales hall + back storeroom + NE office; no mezzanine, no basement. Front shutter + back shutter are fixed (collider-blocked); entries: main door x[-5,3], back door x[0,5] (N), windows have 3-stud sills (climb-through).")
L.note("Roof collapse over the aisle between rows C and D: pile collider at (16,-2). Roof collider sits at z 13-14 (not walkable at the hole - holes are visual: walk around).")
L.note("ext_* ground slabs are render_only (stripped at export); the city generator supplies the pavement/road.")

# ---------------------------------------------------------------- finalize, render, export
L.finalize()
if "--norender" not in sys.argv:
    # window daylight through the shopfront: area lights outside facing +y (render only)
    for nm, x in (("day_w1", -27), ("day_w2", -14), ("day_w3", 10), ("day_w4", 30)):
        a_ = bpy.data.lights.new(nm, "AREA"); a_.shape = "RECTANGLE"; a_.size = 9; a_.size_y = 6; a_.energy = 3200; a_.color = (.72, .84, .72)
        o_ = L._link(bpy.data.objects.new(nm, a_)); o_.location = (x, -36, 6.5); o_.rotation_euler = (math.radians(90), 0, 0); o_["render_only"] = True
    kw = dict(samples=24, res=(960, 540)) if FAST else {}
    CAMS = [("ext", (46, -60, 4.5), (-4, -28, 6.5)),
            ("eye_entrance", (-1, -26, 4.5), (4, 12, 4.8)),
            ("eye_checkout", (-6, -12, 4.5), (-27, -22, 3.5)),
            ("eye_aisle", (16, -15, 4.5), (16, 10, 4.2)),
            ("eye_collapse", (30, -10, 4.5), (15, -2, 6.0)),
            ("eye_store", (-21, 11.5, 4.5), (-14, 26, 4.0)),
            ("eye_office", (22, 20, 4.5), (31, 25, 4.0)),
            ("eye_shopfront_in", (0, 8, 4.5), (-3, -28, 5.5))]
    only = [a.split("=")[1].split(",") for a in sys.argv if a.startswith("--cams=")]
    if only: CAMS = [c for c in CAMS if c[0] in only[0]]
    L.render(ID, cams=CAMS, top=(0, 0, 76), avatar=(10.5, -21), ambient_strength=3.2, exposure=.85, **kw)
L.export(ID)
