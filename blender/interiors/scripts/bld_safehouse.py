"""Building: Safehouse. Survivor fortress in a small brick house: boarded windows, sandbag/corrugated barricade at the door,
ground floor = workshop + living, upper = sleeping, basement = storage. 1x1 tile (40x40 plot).
Run: blender -b --factory-startup --python-exit-code 3 -P bld_safehouse.py [-- --norender] [-- --fast] [--cams=a,b]
Interior clear: x[-13.7,13.7] y[-9.7,9.7]. Brick walls T=1.5 (centre +-14.75 / +-10.75) + 0.3 plaster skin inside.
Levels: basement floor top z=-10, ground floor top z=0, upper floor top z=11.5, upper ceiling underside 21.5. South (y-) = street.
"""
import sys, pathlib, math, random
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import bpy, bmesh, json
import numpy as np
from mathutils import Vector
import ilib as L
import facade as FK

ID = "safehouse"
R = random.Random(11)
FAST = "--fast" in sys.argv
T = 1.5
ZB, ZU = -10.0, 11.5            # basement floor top, upper floor top
ZC = 22.5                       # top of upper ceiling slab (walls end here)
L.reset()
L.OUT = L.ROOT                  # output lands in interiors/safehouse/

# ---------------------------------------------------------------- materials
brick = L.mat("sh_conc_ext", "precast_concrete_wall", over="concrete_moss", over_amt=.2, seed=3, wet=.9, desat=.6, dark=.38, tint=(.92, .97, .93))   # stained cement (name kept)
clad = L.mat("sh_clad", "rusty_painted_metal", seed=31, desat=.6, dark=.5, metal=.4, wet=.5)
panel = L.mat("sh_panel", "concrete_panels", over="dirty_concrete", over_amt=.25, seed=9, desat=.6, dark=.4, wet=.8, tint=(.92, .97, .93))
plast = L.mat("sh_plaster", "worn_mossy_plasterwall", over="peeling_painted_wall", over_amt=.35, seed=5, wet=.3, desat=.5, dark=.68, tint=(.94, 1.0, .93))
fl_g = L.mat("sh_floor_g", "old_wood_floor", seed=4, wet=.5, desat=.45, dark=.55, tint=(.93, 1.0, .92))
fl_u = L.mat("sh_floor_u", "old_wood_floor", seed=9, wet=.2, desat=.4, dark=.62, tint=(.95, 1.0, .93))
conc_w = L.mat("sh_conc_wall", "concrete_wall_008", over="concrete_moss", over_amt=.35, wet=.5, seed=8, desat=.45, dark=.5, tint=(.9, 1.0, .9))
conc_f = L.mat("sh_conc_floor", "damaged_concrete_floor", over="concrete_moss", over_amt=.25, wet=.7, seed=3, desat=.6, dark=.5, tint=(.9, 1.0, .92))
ceilm = L.mat("sh_ceiling", "worn_mossy_plasterwall", over="dirty_concrete", over_amt=.5, seed=2, desat=.5, dark=.5)
planks = L.mat("sh_planks", "weathered_planks", seed=6, desat=.5, dark=.45, tint=(.95, 1.0, .93))
planks_v = [planks, L.mat("sh_planks2", "weathered_planks", seed=26, desat=.55, dark=.32, tint=(.9, 1.0, .88)), L.mat("sh_planks3", "wood_peeling_paint_weathered", seed=27, desat=.5, dark=.4)]
trimm = L.mat("sh_trim", "wood_peeling_paint_weathered", seed=7, desat=.5, dark=.62)
corr = L.mat("sh_corr", "worn_corrugated_iron", seed=10, desat=.55, dark=.6, metal=.5)
roof = L.mat("sh_roof", "corrugated_iron_02", over="rusty_metal_02", over_amt=.35, seed=12, desat=.55, dark=.5, metal=.5)
rust = L.mat("sh_rust", "rusty_metal_02", seed=6, desat=.55, dark=.5, metal=.5)
sandm = L.mat("sh_sand", "hessian_230", over="dirty_concrete", over_amt=.35, seed=14, desat=.6, dark=.62, tint=(.95, 1.0, .85))
ground = L.mat("sh_ground", "garage_floor", over="concrete_moss", over_amt=.5, wet=.4, seed=15, desat=.55, dark=.5, tint=(.9, 1.0, .9))
fnd = L.mat("sh_found", "concrete_wall_008", seed=21, dark=.45, desat=.5)
moss = [L.decal_mat("sh_moss_a", "concrete_moss", seed=11, fade="bottom", amt=.55), L.decal_mat("sh_moss_b", "concrete_moss", seed=19, fade="bottom", amt=.4)]
stain = [L.decal_mat("sh_stain_a", "dirty_concrete", seed=12, fade="top", amt=.4, dark=.3), L.decal_mat("sh_stain_b", "dirty_concrete", seed=17, fade="top", amt=.6, dark=.35)]
grime = L.soft_decal("sh_grime", "dirty_concrete", seed=25, dark=.2, amt=.8)
leaves = L.soft_decal("sh_leaves", "dry_decay_leaves", seed=13, dark=.8, amt=.9)
mossb = L.soft_decal("sh_mossb", "concrete_moss", seed=31, dark=.7, amt=.7)
leaf = L.ivy_mat()
_im = bpy.data.images.get("ivy_leaves_albedo.png")
if _im:
    _a = np.empty(len(_im.pixels), np.float32); _im.pixels.foreach_get(_a); _a = _a.reshape(-1, 4); _a[:, :3] *= .6; _im.pixels.foreach_set(_a.ravel()); _im.update()
    _im.filepath_raw = str(L.TEXOUT / "ivy_leaves_albedo.png"); _im.file_format = "PNG"; _im.save()
stem = L.prop_mat("weed_plant_02", "weed_plant_02", L._gltf_maps("weed_plant_02")["weed_plant_02"], desat=.4, dark=.6)

BUD0 = {"old_bed_frame": 4500, "vintage_day_bed": 3000, "tool_cart": 3500, "portable_generator": 4000, "metal_tool_chest": 3000, "Lantern_01": 2500,
       "vintage_oil_lamp": 2500, "vintage_suitcase": 2500, "metal_jerrycan": 1000, "old_military_crate": 3000, "wooden_barrels_01": 5000,
       "steel_frame_shelves_02": 3500, "wooden_bookshelf_worn": 4000, "plastic_crate_01": 1000, "fern_02": 2000, "weed_plant_02": 1500,
       "cardboard_box_01": 1000, "compost_bags": 2500, "trashbag": 1200, "ammo_box": 1500, "medical_box": 1500, "barrel_stove": 3500,
       "propane_tank": 1500, "metal_toolbox": 1500, "bench_vice_01": 1500, "throw_pillows_01": 2500, "can_rusted": 400, "moss_01": 600,
       "metal_jug": 800, "plastic_bottle_gallon": 700, "wooden_bucket_01": 1500, "sofa_02": 2800, "television_02": 1500, "circuit_board": 1500, "utility_box_02": 1500, "wooden_crate_01": 1800,
       "cement_bag": 800, "barrel_03": 1500, "nettle_plant": 2500, "painted_wooden_chair_01": 800, "wooden_table_02": 800,
       "painted_wooden_cabinet": 2200, "painted_wooden_nightstand": 500, "wooden_ladder": 2500}


BUD = dict(BUD0, fern_02=1100, weed_plant_02=800, nettle_plant=900, steel_frame_shelves_02=1600, old_military_crate=1500, wooden_crate_01=1000,
           metal_jerrycan=500, trashbag=600, barrel_03=700, plastic_crate_01=500, compost_bags=1500, throw_pillows_01=1800, wooden_barrels_01=3500)


def P(aid, loc, **k):
    HERO = ("old_bed_frame", "vintage_day_bed", "tool_cart", "Lantern_01", "vintage_oil_lamp", "portable_generator", "barrel_stove", "bench_vice_01", "medical_box", "ammo_box")
    k.setdefault("budget", int(BUD.get(aid, 2000) * (1.0 if aid in HERO else .45)))
    return L.prop(aid, loc, **k)


# ---------------------------------------------------------------- level tracking (for per-floor top-down renders)
LV = {}
_seen = set(bpy.data.objects)


def mark(name):
    global _seen
    cur = set(bpy.data.objects)
    LV[name] = [o for o in cur - _seen]
    _seen = cur


def cyl(name, p0, p1, r, m, verts=12):
    return L.cyl(name, p0, p1, r, m, verts)


def tilt(ob, rx=0, ry=0):
    ob.rotation_euler.x += math.radians(rx); ob.rotation_euler.y += math.radians(ry)
    return ob


# ---------------------------------------------------------------- wall builders
def ops(lst, a0, bot_top=None):
    """absolute (centre, width, bot, top) -> ilib openings (offset from a0)."""
    return [(c - w / 2 - a0, w, b, t) for c, w, b, t in lst]


def house_walls(z0, h, O, mat, skin_z0, skin_h, skin_mat, tag, skin_trim=trimm):
    """O = dict S,N,W,E -> list of (centre, width, bottom, top) relative to z0."""
    S_, N_, W_, E_ = O.get("S", []), O.get("N", []), O.get("W", []), O.get("E", [])
    s = {}
    s["S"] = L.wall(f"{tag}_S", (-15.5, -10.75), (15.5, -10.75), h, T, mat, openings=ops(S_, -15.5), z0=z0, trim=trimm)
    s["N"] = L.wall(f"{tag}_N", (-15.5, 10.75), (15.5, 10.75), h, T, mat, openings=ops(N_, -15.5), z0=z0, trim=trimm)
    s["W"] = L.wall(f"{tag}_W", (-14.75, -10), (-14.75, 10), h, T, mat, openings=ops(W_, -10), z0=z0)
    s["E"] = L.wall(f"{tag}_E", (14.75, -10), (14.75, 10), h, T, mat, openings=ops(E_, -10), z0=z0)
    # plaster skin on the inside (skin_trim: casings on the interior face)
    L.wall(f"{tag}_sS", (-14, -9.85), (14, -9.85), skin_h, .3, skin_mat, openings=ops(S_, -14), z0=skin_z0, collide=False, trim=skin_trim, skirting=trimm)
    L.wall(f"{tag}_sN", (-14, 9.85), (14, 9.85), skin_h, .3, skin_mat, openings=ops(N_, -14), z0=skin_z0, collide=False, trim=skin_trim, skirting=trimm)
    L.wall(f"{tag}_sW", (-13.85, -9.7), (-13.85, 9.7), skin_h, .3, skin_mat, openings=ops(W_, -9.7), z0=skin_z0, collide=False, skirting=trimm)
    L.wall(f"{tag}_sE", (13.85, -9.7), (13.85, 9.7), skin_h, .3, skin_mat, openings=ops(E_, -9.7), z0=skin_z0, collide=False, skirting=trimm)
    return s


def side_info(side):
    """(outer face coord, normal pointing OUT, along-axis unit, yaw)."""
    return {"S": (-11.5, (0, -1), (1, 0), 0), "N": (11.5, (0, 1), (1, 0), 0),
            "W": (-15.5, (-1, 0), (0, 1), 90), "E": (15.5, (1, 0), (0, 1), 90)}[side]


def board_window(side, c, w, zb, zt, tag, missing=(), nboards=5, seed=0, inner=False, cover=True):
    """Planks nailed across a window opening (outer face, or inner face), some missing/dislodged."""
    r = random.Random(seed)
    face, n, u, yaw = side_info(side)
    if inner:  # interior face of the plaster skin
        face = {"S": -9.7, "N": 9.7, "W": -13.7, "E": 13.7}[side]; n = (-n[0], -n[1])
    hh = (zt - zb + 1.2) / nboards
    for i in range(nboards):
        if i in missing: continue
        z = zb - .5 + hh * (i + .5) + r.uniform(-.12, .12)
        ln = w + r.uniform(1.0, 1.8) * 1.0
        off = r.uniform(-.35, .35)
        d = .22 + (.06 if i % 2 else 0)
        pos = (u[0] * (c + off) + n[0] * (abs(face) + d / 2 if not inner else 0) , 0, 0)
        if side in "SN":
            p = (c + off, face + n[1] * (d / 2 + .02), z)
        else:
            p = (face + n[0] * (d / 2 + .02), c + off, z)
        b = L.box(f"{tag}_bd{i}", p, (ln, d, hh * .88), r.choice(planks_v), yaw, False, .03)
        tilt(b, 0, r.uniform(-2.5, 2.5) if i not in (0,) else r.uniform(-1.5, 1.5))
        if i == nboards // 2 and r.random() < .8:      # one board hanging by a nail
            tilt(b, 0, r.choice((-9, 8)))
    if cover and not inner:
        cx, cy = (c, 0) if side in "SN" else (0, c)
        if side in "SN":
            L.collider(f"{tag}_blk", (c, face + n[1] * -.75, (zb + zt) / 2), (w, T, zt - zb))
        else:
            L.collider(f"{tag}_blk", (face + n[0] * -.75, c, (zb + zt) / 2), (T, w, zt - zb))
    # vertical cleats
    for k, dxx in enumerate((-w / 2 + .3, w / 2 - .3)):
        if side in "SN":
            p = (c + dxx, face + n[1] * (.42 if not inner else -.0) if not inner else face + n[1] * .25, (zb + zt) / 2)
        else:
            p = (face + n[0] * .42 if not inner else face + n[0] * .25, c + dxx, (zb + zt) / 2)
        if not inner:
            cl = L.box(f"{tag}_cl{k}", p, (.5, .22, zt - zb + 1.4), planks, yaw, False, .03)
            tilt(cl, 0, r.uniform(-1.5, 1.5))


# ---------------------------------------------------------------- sandbags (procedural: no CC0 sandbag on Poly Haven)
def sandbags(name, pts, m, seed=0):
    """Slumped, bevelled boxes (hessian), staggered courses. pts: (x, y, z, yaw)."""
    r = random.Random(seed)
    for i, (x, y, z, yw) in enumerate(pts):
        b = L.box(f"{name}_{i}", (x, y, z + .36), (2.5 * r.uniform(.92, 1.05), 1.35 * r.uniform(.9, 1.1), .72 * r.uniform(.85, 1.05)), m, yw, False, .24)
        b.rotation_euler.x = r.uniform(-.09, .09); b.rotation_euler.y = r.uniform(-.06, .06)


def bag_wall(name, x0, x1, y, layers, m, seed, yaw=0, jitter=.12):
    r = random.Random(seed); pts = []
    for k in range(layers):
        n = int((x1 - x0) / 2.3) + (1 if k % 2 else 0)
        for i in range(n):
            xx = x0 + 1.25 + i * 2.3 + (1.15 if k % 2 else 0) - 1.15
            if xx > x1 + .3: continue
            pts.append((xx + r.uniform(-jitter, jitter), y + r.uniform(-jitter, jitter) + (.0), k * .66, r.uniform(-6, 6) + yaw))
    return sandbags(name, pts, m, seed)


def gable(name, x, m):
    """Brick triangle filling the roof end above the wall: base z=ZC y+-11.5, apex at ridge."""
    zr = ZC + 11.5 * math.tan(math.radians(30)) - .15
    bm = bmesh.new()
    pts = [(-11.5, ZC), (11.5, ZC), (0, zr)]
    vs = [[bm.verts.new((x + dx, y, z)) for (y, z) in pts] for dx in (-.75, .75)]
    bm.faces.new(vs[0][::-1]); bm.faces.new(vs[1])
    for i in range(3):
        j = (i + 1) % 3
        bm.faces.new((vs[0][i], vs[0][j], vs[1][j], vs[1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = L._link(bpy.data.objects.new(name, me)); me.materials.append(m); L.STATE["boxuv"].add(ob.name)
    return ob


# ================================================================ BASEMENT
L.box("b_floor", (0, 0, ZB - .5), (31, 23, 1), conc_f, bevel=0)
bw = lambda n, a, b, ops_=(): L.wall(n, a, b, 10.0, T, conc_w, openings=ops_, z0=ZB)
bw("bw_S", (-15.5, -10.75), (15.5, -10.75)); bw("bw_N", (-15.5, 10.75), (15.5, 10.75))
bw("bw_W", (-14.75, -10), (-14.75, 10)); bw("bw_E", (14.75, -10), (14.75, 10))
# concrete band and a support beam + column
L.box("b_beam", (0, 0, -1.7), (29, 1.6, 1.4), fnd, bevel=.05, collide=False)
L.box("b_col", (-1.5, 0, -5.6), (1.5, 1.5, 8.9), fnd, bevel=.04)
L.box("b_col2", (7.0, -6.5, -5.6), (1.2, 1.2, 8.9), fnd, bevel=.04)
# pipes along the basement ceiling
for i, (yy, rr, zz) in enumerate(((-8.0, .45, -2.4), (-7.0, .3, -2.2), (8.3, .5, -2.5))):
    cyl(f"b_pipe{i}", (-13.9, yy, zz), (13.9, yy, zz), rr, rust, 14)
mark("basement_shell")

# ================================================================ GROUND FLOOR SHELL
OG = {"S": [(-7, 5.2, 0, 7.6), (3, 5, 3.5, 8.0), (10, 5, 3.5, 8.0)],
      "N": [(-8, 5, 3.5, 8.0), (10, 5, 3.5, 8.0)],
      "W": [(-3, 5, 3.5, 8.0)],
      "E": [(-8, 4, 3.5, 8.0), (4, 5, 3.5, 8.0)]}
house_walls(0, ZU, OG, panel, 0, 10.5, plast, "g")
L.slab("g_slab", -14, 14, -10, 10, 0, 1.0, fl_g, holes=[(7.7, 13.7, -6.0, 9.7)])
mark("ground_shell")

# ================================================================ UPPER FLOOR SHELL
OU = {"S": [(-9, 5, 3.5, 8.0), (0, 5, 3.5, 8.0), (9, 5, 3.5, 8.0)],
      "N": [(-8, 5, 3.5, 8.0), (3, 5, 3.5, 8.0), (10, 5, 3.5, 8.0)],
      "W": [(-3, 5, 3.5, 8.0)],
      "E": [(-4, 5, 3.5, 8.0), (5, 4, 3.5, 8.0)]}
house_walls(ZU, ZC - ZU, OU, clad, ZU, 10.0, plast, "u")
L.slab("u_slab", -14, 14, -10, 10, ZU, 1.0, fl_u, holes=[(-14, 5.5, 3.6, 9.7)])
# partition: bedroom west / room east, door at y=-2.5
L.wall("u_part", (7.0, -9.7), (7.0, 3.6), 10.0, .6, plast, openings=[(4.2, 5, 0, 7.6)], z0=ZU, trim=trimm, skirting=trimm)
mark("upper_shell")

# ---------------------------------------------------------------- stairs
# ground -> upper: along north wall, climbs +x
su = L.stair("st_up", (-13.2, 6.7), 0.0, ZU, 0, 6.0, fl_g, rail_mat=None, tread=1.7, max_rise=1.0)
# guard rail along the open (south) edge of the stairwell hole on the upper floor, and at the west end
def guard(name, a, b, z, m=trimm, collide_h=3.4):
    a, b = Vector((*a, 0)), Vector((*b, 0)); d = b - a; Lg = d.length; u = d.normalized(); yaw = math.degrees(math.atan2(u.y, u.x))
    c = (a + b) / 2
    L.box(f"{name}_top", (c.x, c.y, z + 3.0), (Lg, .35, .3), m, yaw, False, .04)
    L.box(f"{name}_mid", (c.x, c.y, z + 1.7), (Lg, .22, .22), m, yaw, False, .03)
    n = max(2, int(Lg / 3.0) + 1)
    for i in range(n + 1):
        p = a + u * (Lg * i / n)
        L.box(f"{name}_p{i}", (p.x, p.y, z + 1.55), (.4, .4, 3.1), m, yaw, False, .04)
    L.collider(name, (c.x, c.y, z + collide_h / 2), (Lg, .5, collide_h), yaw)


guard("g_up_s", (-13.7, 3.55), (5.5, 3.55), ZU)
# ground -> basement: stair along east wall, climbs -y from the basement
sb = L.stair("st_bs", (10.7, 9.2), ZB, 0.0, 270, 6.0, conc_f, rail_mat=None, tread=1.7, max_rise=1.0)
guard("g_bs_w", (7.6, -6.0), (7.6, 9.7), 0.0)
mark("stairs")

# ================================================================ ROOF
ZE = ZC - (12.8 - 11.5) * math.tan(math.radians(30))
panel_len = 12.8 / math.cos(math.radians(30)); zmid = ZE + 12.8 * math.tan(math.radians(30)) / 2
ceil_up = L.box("ceil_up", (0, 0, ZC - .5), (28, 20, 1), ceilm, bevel=0, collide=True)
# roof collapse over the east bedroom (smog daylight shaft)
def roof_zy(y): return ZC
HX, HY = 9.5, -5.0
L.hole(ceil_up, (HX, HY, ZC - .5), 2.3, seed=6, depth=2.3)
# bent roof sheet hanging into the hole
for o in (ceil_up,): o["ceiling"] = True
mark("roof")

# ================================================================ EXTERIOR
yard = [("yS", (0, -15.75, -6), (40, 8.5, 12)), ("yN", (0, 15.75, -6), (40, 8.5, 12)), ("yW", (-17.75, 0, -6), (4.5, 23, 12)), ("yE", (17.75, 0, -6), (4.5, 23, 12))]
for n_, c_, s_ in yard:
    L.box(n_, c_, s_, ground, bevel=0)
# foundation band + step + door furniture
for sy in (-1, 1):
    L.box(f"found_{sy}", (0, sy * 11.55, 1.0), (31.4, .3, 2.0), fnd, bevel=.05, collide=False)
for sx in (-1, 1):
    L.box(f"foundx_{sx}", (sx * 15.55, 0, 1.0), (.3, 22.8, 2.0), fnd, bevel=.05, collide=False)
L.box("door_step", (-7, -12.3, .35), (6.2, 1.6, .7), fnd, bevel=.06)
L.box("door_step2", (-7, -13.4, .15), (6.6, 1.2, .3), fnd, bevel=.06, collide=False)
# front door, ajar (procedural planked door: hero-modelling candidate)
hinge = (-9.45, -11.0)
dr = L.box("front_door", (hinge[0] + 2.0 * math.cos(math.radians(-70)) * 0 + 0.9, hinge[1] - 1.95, 3.8), (.5, 4.2, 7.4), rust, 0, False, .04)
dr.location = (hinge[0] - 1.0, hinge[1] - 2.2, 3.8); dr.rotation_euler.z = math.radians(-70 + 90 + 0)
L.collider("door_leaf", (hinge[0] - 1.0, hinge[1] - 2.2, 3.8), (.35, 4.2, 7.4), -70 + 90)
# window sills outside + drip stains handled later; exterior chimney-less. Downspouts + gutters
# stove flue to the roof (stove at 4,-3 on the ground floor)
FX, FY = 4.0, -3.0
cyl("flue", (FX, FY, 2.6), (FX, FY, ZC + 7.8), .55, rust, 14)
cyl("flue_collar", (FX, FY, roof_zy(FY) - .2), (FX, FY, roof_zy(FY) + .5), .85, rust, 14)
cyl("flue_cap", (FX, FY, ZC + 7.6), (FX, FY, ZC + 8.0), .8, rust, 12)
L.collider("flue_u", (FX, FY, ZU + 5), (1.2, 1.2, 10))
# boarded windows
BW = []
k = 0
for side, lst, z0, miss in (("S", OG["S"], 0, {}), ("N", OG["N"], 0, {}), ("W", OG["W"], 0, {}), ("E", OG["E"], 0, {}),
                            ("S", OU["S"], ZU, {9: (0, 1, 2)}), ("N", OU["N"], ZU, {}), ("W", OU["W"], ZU, {}), ("E", OU["E"], ZU, {})):
    for c, w, b, t in lst:
        if t > 7.7 and b >= 3.0:
            k += 1; BW.append((side, c, w, z0 + b, z0 + t, miss.get(c, ())))
            board_window(side, c, w, z0 + b, z0 + t, f"bw{k}", missing=miss.get(c, ()), nboards=5, seed=k)
            if k % 2 == 0:
                board_window(side, c, w, z0 + b, z0 + t, f"bwi{k}", nboards=3, seed=k + 50, inner=True, cover=False)
mark("exterior_shell")

# ---------------------------------------------------------------- front door barricade (outside): sandbag chicane + corrugated sheets
sandbags_pts = []
bag_wall("sb_left", -16.0, -10.6, -13.8, 3, sandm, 1)
bag_wall("sb_right", -3.6, 1.2, -13.4, 3, sandm, 2)
L.collider("sb_left", (-13.3, -13.8, 1.0), (5.6, 1.6, 2.0)); L.collider("sb_right", (-1.2, -13.4, 1.0), (5.0, 1.6, 2.0))
bag_wall("sb_front", -13.4, -11.0, -15.6, 2, sandm, 3, yaw=90)
# corrugated sheets leaning on the wall each side of the door + one across the left window gap
for i, (x, y, yw, lean, wd) in enumerate(((-11.8, -11.95, 0, 14, 3.6), (-2.2, -11.95, 0, 11, 3.9), (-0.3, -11.9, 0, 17, 3.2))):
    s = L.box(f"cs_{i}", (x, y - 0.1, 4.0), (wd, .14, 7.8), corr, yw, False, .02)
    s.rotation_euler.x = math.radians(-lean); s.location.y = y - math.sin(math.radians(lean)) * 3.0
    s.location.z = 3.9 * math.cos(math.radians(lean)); s.rotation_euler.z = math.radians(R.uniform(-3, 3))
L.collider("cs_block", (-12, -12.3, 3.5), (3.8, 1.2, 7))
L.collider("cs_block2", (-1.8, -12.3, 3.5), (6, 1.2, 7))
mark("barricade")

# ================================================================ GROUND FLOOR CONTENTS
# workbench along the west wall (procedural frame + planks; vice/tools are scans)
wb_x = -12.4
L.box("wb_top", (wb_x, -2.5, 3.0), (2.5, 10.4, .35), planks, bevel=.05)
for i, (yy) in enumerate((-7.4, -2.5, 2.4)):
    L.box(f"wb_leg{i}a", (wb_x - .9, yy, 1.5), (.35, .35, 3.0), trimm, collide=False, bevel=.03)
    L.box(f"wb_leg{i}b", (wb_x + .9, yy, 1.5), (.35, .35, 3.0), trimm, collide=False, bevel=.03)
L.box("wb_shelf", (wb_x, -2.5, 1.0), (2.3, 10.2, .25), planks, collide=False, bevel=.04)
P("bench_vice_01", (wb_x + .3, -7.2, 3.17), yaw=90, scale=1.3)
P("metal_toolbox", (wb_x, -5.2, 3.17), yaw=95)
P("ammo_box", (wb_x - .4, -3.6, 3.17), yaw=100, scale=1.0)
P("ammo_box", (wb_x + .1, -3.0, 3.17), yaw=70, scale=1.0)
P("medical_box", (wb_x, -1.2, 3.17), yaw=85, scale=1.2)
P("can_rusted", (wb_x - .6, 0.4, 3.17), yaw=0); P("can_rusted", (wb_x + .1, 0.9, 3.17), yaw=0)
lan = P("Lantern_01", (wb_x + .2, 1.9, 3.17), yaw=0, scale=1.5)
L.light("lantern_ground", (wb_x + .3, 1.9, 4.1), power=8000, radius=.3, bulb_offset=(0, 0, 0))
P("propane_tank", (wb_x - .2, 2.9 - .0, 0), yaw=0, collide=True, scale=.9)
for i, (yy, yw) in enumerate(((-7.0, 20), (-6.2, -30), (-4.9, 80))):
    P("metal_jerrycan", (wb_x - .3, yy, 1.12), yaw=yw, grime=.5)
P("plastic_crate_01", (wb_x + .3, -.5, 0), yaw=90, collide=True); P("plastic_crate_01", (wb_x + .3, -.5, .9), yaw=75)
P("tool_cart", (-8.8, -5.8, 0), yaw=90, collide=True)
P("metal_tool_chest", (-12.4, 5.1 - 1.7, 0), yaw=90, collide=True) if False else None
P("portable_generator", (-4.0, -8.0, 0), yaw=180, collide=True, grime=.5)
P("cement_bag", (-2.5, -8.4, 0), yaw=70, grime=.5); P("cement_bag", (-2.9, -7.8, .55), yaw=15, grime=.5)
P("wooden_crate_01", (-1.2, -8.3, 0), yaw=5, collide=True); P("old_military_crate", (-0.3, -6.6, 0), yaw=90, collide=True)
# living: barrel stove, sofa, table, chairs, shelves
P("barrel_stove", (FX, FY, 0), yaw=0, collide=True, scale=1.0)
L.box("stove_pad", (FX, FY, .08), (4.2, 4.2, .16), fnd, collide=False, bevel=.04)
P("wooden_bookshelf_worn", (12.7, -8.1, 0), yaw=90, collide=True)
P("painted_wooden_cabinet", (6.7, 8.0, 0), yaw=270, collide=True) if False else None
P("steel_frame_shelves_02", (5.9, 5.0, 0), yaw=90, collide=True, scale=(1.0, 1.0, .9))
P("television_02", (10.5, -8.4, 0), yaw=180, scale=1.0) if False else None
for i, (x, y) in enumerate(((-8.8, 1.5), (-6.5, -1.0), (2, 3), (12, -3.5))):
    P("moss_01", (x, y, 0), yaw=i * 90, scale=1.6)
# under-stair storage + tools
P("wooden_crate_01", (-9.8, 3.0, 0), yaw=0, collide=True); P("plastic_crate_01", (-6.5, 3.0, 0), yaw=20, collide=True)
P("metal_tool_chest", (-3.2, 3.0, 0), yaw=0, collide=True)
P("trashbag", (-11.4, 5.2, 0), yaw=40); P("trashbag", (-9.5, 5.0, 0), yaw=-20, scale=.85)
# pull-chain socket (dead) over the bench
P("pull_chain_light_socket", (wb_x + .3, -2.5, 8.6), yaw=0, grime=.5)
# stove pipe elbow clutter: ash bucket
P("wooden_bucket_01", (FX + 2.2, FY + 1.3, 0), yaw=0, collide=True)
# decals ground
L.floor_decal("gd_grime0", (-8, -2, 0), (9, 7), grime, z=.03, yaw=10)
L.floor_decal("gd_grime1", (4, -5, 0), (8, 6), grime, z=.031, yaw=-30)
L.floor_decal("gd_leaves0", (-7, -9.0, 0), (6, 3.5), leaves, z=.034, yaw=5)
L.floor_decal("gd_leaves1", (11, -8, 0), (5, 3.5), leaves, z=.035, yaw=40)
L.floor_decal("gd_mossb0", (13, 7, 0), (4, 4), mossb, z=.036, yaw=20) if False else None
for i, (x, y, w, d_, yw) in enumerate(((-5.5, -6.2, 4.5, 2.4, 10), (10.5, -7.2, 3.5, 2.2, 40), (1.8, 4.8, 3.5, 2.0, 0))):
    L.puddle(f"gd_pud{i}", (x, y, 0), (w, d_), yaw=yw, z=.04 + i * .0004)
mark("ground_props")

# ================================================================ UPPER FLOOR CONTENTS
z = ZU
P("old_bed_frame", (-9.0, -5.2, z), yaw=0, collide=True, grime=.6)
# mattress & bedding on the bed: flat boxes (hero candidate: proper mattress + blanket)
L.box("mattress", (-9.0, -5.2, z + 1.55), (2.8, 6.0, .7), sandm, 0, False, .25).data.polygons  # lumpy mattress
P("throw_pillows_01", (-9.0, -7.6, z + 1.9), yaw=0, scale=.9)
P("painted_wooden_nightstand", (-6.6, -8.4, z), yaw=0, collide=True)
oil = P("vintage_oil_lamp", (-6.6, -8.4, z + 2.0), yaw=0, scale=1.15)
L.light("oil_lamp_upper", (-6.6, -8.4, z + 3.4), power=5400, radius=.25)
P("vintage_suitcase", (-12.2, -2.0, z), yaw=90, collide=True, scale=.9)
P("cardboard_box_01", (-12.2, 2.0, z), yaw=95, collide=True)
P("compost_bags", (-11.0, -8.8, z), yaw=0, scale=.8)   # bundled bedding / clothes
P("painted_wooden_cabinet", (-3.6, -9.0, z), yaw=0, collide=True)
P("wooden_ladder", (-13.1, -6.6, z), yaw=90) if False else None
P("old_military_crate", (-0.5, 8.2, z), yaw=90, collide=True)
# east room
P("vintage_day_bed", (11.1, -4.8, z), yaw=90, collide=True, grime=.6)
P("throw_pillows_01", (11.2, -7.0, z + 1.8), yaw=90, scale=.8)
P("metal_jug", (9.0, -8.9, z), yaw=0); P("plastic_bottle_gallon", (9.7, -9.0, z), yaw=20)
P("wooden_crate_01", (12.5, 1.6, z), yaw=90, collide=True)
P("fern_02", (HX + 1, HY - .5, z), yaw=20, scale=.8, wet=.2); P("weed_plant_02", (HX - 1, HY, z), yaw=70)
for i, (x, y) in enumerate(((HX, HY), (HX + 1.5, HY + 2.2), (HX - 2.5, HY + 1.0))):
    P("moss_01", (x, y, z), yaw=i * 60, scale=1.6)
L.puddle("up_pud0", (HX, HY, z), (6.0, 5.0), yaw=10, z=ZU + .04)
L.floor_decal("up_leaves", (HX + 1, HY + .5, z), (7, 5), leaves, z=ZU + .045, yaw=30)
L.floor_decal("up_grime", (-7, -2, z), (9, 6), grime, z=ZU + .03, yaw=10)
L.floor_decal("up_grime2", (4, 6.5, z), (6, 5), grime, z=ZU + .031, yaw=10)
P("trashbag", (4.0, 8.4, z), yaw=20)
# ivy dropping in through the ceiling hole
for i, (x, y, ln) in enumerate(((HX - 1.0, HY + .8, 7.5), (HX + 1.4, HY - .6, 5.5), (HX, HY + 1.2, 9.0))):
    L.vine(f"up_vine{i}", (x, y, ZC), ln, leaf, stem, seed=i + 5, leaves=int(ln * 7), sway=1.0)
mark("upper_props")

# ================================================================ BASEMENT CONTENTS
z = ZB
P("steel_frame_shelves_02", (-13.0, -7.6, z), yaw=90, collide=True, scale=(1.0, 1.0, 1.05))
P("steel_frame_shelves_02", (-13.0, -4.6, z), yaw=90, collide=True, scale=(1.0, 1.0, 1.05))
P("steel_frame_shelves_02", (-13.0, -1.6, z), yaw=90, collide=True, scale=(1.0, 1.0, 1.05))
P("steel_frame_shelves_02", (-13.0, 1.4, z), yaw=90, collide=True, scale=(1.0, 1.0, 1.05))
for i in range(4):
    for lv, (aid, dz) in enumerate((("plastic_bottle_gallon", 2.6), ("can_rusted", 4.8))):
        pass
for i, yy in enumerate((-7.6, -4.6, -1.6, 1.4)):
    P("plastic_bottle_gallon", (-13.0, yy + .3, z + 2.35), yaw=i * 40); P("metal_jug", (-13.0, yy - .4, z + 2.35), yaw=0)
    P("cardboard_box_01", (-13.0, yy, z + 4.55), yaw=90, scale=.7) if i % 2 == 0 else P("can_rusted", (-13.0, yy, z + 4.55), yaw=0)
P("wooden_barrels_01", (-4.5, -8.0, z), yaw=0, collide=True, scale=.8)
P("barrel_03", (-9.0, 8.0, z), yaw=20, collide=True); P("barrel_03", (-6.7, 8.4, z), yaw=80, collide=True)
P("barrel_03", (-7.6, 6.2, z), yaw=140, collide=True)
P("wooden_crate_01", (-2.0, 8.4, z), yaw=0, collide=True); P("wooden_crate_01", (-2.0, 8.4, z + 1.25), yaw=25)
P("old_military_crate", (1.8, 8.3, z), yaw=0, collide=True); P("old_military_crate", (1.8, 8.3, z + 1.05), yaw=15)
P("plastic_crate_01", (4.8, 8.5, z), yaw=90, collide=True); P("plastic_crate_01", (4.6, 7.2, z), yaw=80, collide=True)
P("metal_jerrycan", (-12.4, 8.5, z), yaw=20, collide=True); P("metal_jerrycan", (-11.4, 8.3, z), yaw=-40)
P("wooden_bucket_01", (-11.6, 6.4, z), yaw=0, collide=True)
P("cement_bag", (-14 + 1.2 + 0, 5.6, z), yaw=90, grime=.5); P("cement_bag", (-12.6, 5.4, z + .6), yaw=60, grime=.5)
P("compost_bags", (4.5, -8.0, z), yaw=170, scale=.8)
for i, (x, y) in enumerate(((0, -4.5), (-5, 2), (3, 2.5), (-9, -2.5))):
    L.puddle(f"b_pud{i}", (x, y, z), (5.5 - i * .6, 3.5), yaw=i * 40, z=z + .04 + i * .0004)
L.floor_decal("b_grime0", (-3, -4, z), (10, 7), grime, z=z + .03, yaw=10)
L.floor_decal("b_grime1", (6, 2, z), (8, 6), grime, z=z + .031, yaw=-40)
L.floor_decal("b_mossb", (10, -7, z), (5, 4), mossb, z=z + .035, yaw=15)
for i, (x, y) in enumerate(((-3, 2), (2.5, -3.2), (9.5, -9.2))):
    P("moss_01", (x, y, z), yaw=i * 90, scale=1.6)
mark("basement_props")

# ================================================================ EXTERIOR DRESSING
for i, (x, y, s) in enumerate(((-17.5, -13.2, 1.1), (3.5, -13.0, 1.0), (14, -13.0, 1.0), (16.8, -4, .9), (-17.6, 3, 1.0), (7, 13.5, 1.0), (-8, 13.5, 1.1), (16.5, 8, 1.0))):
    P("fern_02", (x, y, 0), yaw=i * 70, scale=s, wet=.2)
for i, (x, y) in enumerate(((-4.7, -13.2), (-1, -12.8), (8, -12.9), (-16.6, -6), (-16.5, 8), (16.6, 2), (0, 12.9), (12, 13))):
    P("weed_plant_02", (x, y, 0), yaw=i * 50, scale=1.2)
for i, (x, y) in enumerate(((-6, -13.3), (15.9, 5.5))):
    P("nettle_plant", (x, y, 0), yaw=i * 77)
for i, (x, y) in enumerate(((-14.2, -11.6), (5.5, -11.8), (-15.8, -2), (-8, 11.8))):
    P("moss_01", (x, y, 0), yaw=i * 90, scale=2.0)
# rain barrel + jerrycans at the downspout, scrap
P("barrel_03", (-15.7, -13.7, 0), yaw=0, collide=True); P("metal_jerrycan", (-17.0, -12.3, 0), yaw=30); P("metal_jerrycan", (-17.3, -11.5, 0), yaw=-20)
P("old_military_crate", (14.6, -13.6, 0), yaw=10, collide=True); P("wooden_crate_01", (17.6, -12.8, 0), yaw=-25, collide=True)
P("trashbag", (9, -14, 0), yaw=40); P("trashbag", (-17.5, 6, 0), yaw=70)
for i, (x, y, w, d_, yw) in enumerate(((-6.5, -17.5, 8, 4, 10), (8, -16.5, 7, 3, -20), (-1, -14.8, 5, 3, 5), (16, -9, 4, 6, 80))):
    L.floor_decal(f"x_grime{i}", (x, y, 0), (w, d_), grime, z=.03 + i * .001, yaw=yw)
for i, (x, y, w, d_, yw) in enumerate(((-6.8, -16.0, 5.5, 2.6, 15), (6, -17.5, 6, 3, 40), (-14, -17, 5, 3, 0), (17, -3, 3, 6, 80))):
    L.puddle(f"x_pud{i}", (x, y, 0), (w, d_), yaw=yw, z=.04 + i * .0004)
for i, (x, y, w, d_, yw) in enumerate(((-12, -15, 7, 4, 20), (11, -15.5, 6, 3.5, -30), (16.5, 9, 4, 6, 70), (-16.6, 7, 3.5, 6, 100))):
    L.floor_decal(f"x_leaves{i}", (x, y, 0), (w, d_), leaves, z=.034 + i * .001, yaw=yw)
# wall decals: moss rising from the ground, stains below the eave
random.seed(3)
for side, (a, b, sg) in {"S": ((-15.5, -11.5), (15.5, -11.5), -1), "N": ((-15.5, 11.5), (15.5, 11.5), 1)}.items():
    x = a[0]
    while x < b[0] - 2:
        ln = min(R.uniform(5, 11), b[0] - x)
        if R.random() > .2:
            L.strip(f"xm_{side}{int(x)}", (x, a[1]), (x + ln, a[1]), 0, R.uniform(2.2, 4.2), moss[R.randrange(2)], off=.1, side=(1 if side == "N" else -1) * -1 * -1)
        x += ln + R.uniform(0, 3)
    x = a[0]
    while x < b[0] - 2:
        ln = min(R.uniform(6, 13), b[0] - x)
        L.strip(f"xs_{side}{int(x)}", (x, a[1]), (x + ln, a[1]), ZC - R.uniform(4, 7), 7.0, stain[R.randrange(2)], off=.1, side=(1 if side == "N" else -1) * -1 * -1)
        x += ln + R.uniform(0, 3)
for i_, (c_, w_, b_, t_) in enumerate(OG["S"][1:] + OU["S"]):
    z_b = (3.5 if i_ < 2 else ZU + 3.5)
    L.strip(f"sill_stain{i_}", (c_ - w_ / 2 - .3, -11.5), (c_ + w_ / 2 + .3, -11.5), z_b - 5.0, 5.0, stain[i_ % 2], off=.12, side=-1)
# interior stains / moss near the roof hole and under windows
L.strip("in_moss_S", (-13.7, -9.7), (13.7, -9.7), 0, 2.4, moss[1], off=.2, side=1)
L.strip("in_stain_S", (-13.7, -9.7), (13.7, -9.7), 7.5, 3.0, stain[0], off=.2, side=1)
L.strip("in_moss_W", (-13.7, 9.7), (-13.7, -9.7), 0, 2.2, moss[0], off=.2, side=-1) if False else None
L.strip("up_stain_E", (13.7, -9.7), (13.7, 3.6), ZU + 5, 5.0, stain[1], off=.2, side=1)
L.strip("b_moss_N", (-13.9, 9.9 - .4), (13.9, 9.9 - .4), ZB, 4.0, moss[0], off=.1, side=1) if False else None
# ivy climbing/hanging on the facade from the roof edge
for i, (x, ln) in enumerate(((-15.2, 19), (-14.2, 15), (-13.3, 12), (-12.6, 17), (6.5, 9), (14.8, 13))):
    L.vine(f"fa_vine{i}", (x, -12.15, ZE - .3), ln, leaf, stem, seed=20 + i, leaves=int(ln * 9), sway=.7)
for i, (y, ln) in enumerate(((-6, 12), (2, 15), (8, 10))):
    L.vine(f"fa_vineE{i}", (15.9, y, ZE + .5), ln, leaf, stem, seed=40 + i, leaves=int(ln * 9), sway=.7)
mark("exterior_dress")

# ================================================================ SLUM CONTEXT (THEME.md): wedged between tenement shells, stacked improvised additions
conc_n = L.mat("sh_conc_n", "concrete_wall_008", over="concrete_moss", over_amt=.4, wet=.6, seed=33, desat=.5, dark=.38, tint=(.88, 1.0, .88))
darkm = L.mat("sh_dark", "rusty_metal_02", seed=41, desat=.8, dark=.12, metal=.3)
paint = L.mat("sh_paint", "peeling_painted_wall", seed=44, desat=.6, dark=.8)
WALLZ = 62.0
# flanking tenement shells built with facade.py (windows, shopfronts, pilasters, ACs, cables)
tw_mats = [L.mat("sh_tw0", "concrete_panels", over="dirty_concrete", over_amt=.3, seed=19, desat=.6, dark=.38, wet=.8), L.mat("sh_tw1", "metal_plate", seed=29, desat=.6, dark=.42, metal=.5, wet=.5),
           L.mat("sh_tw2", "worn_plaster_wall", over="dirty_concrete", over_amt=.4, seed=39, desat=.6, dark=.35, wet=.8)]
TW = [FK.tenement("TW", -50, -20, -24, 24, 3, mat_wall=tw_mats[0], seed=3, street_sides=("E",), side_faces=("S",)),
      FK.tenement("TE", 20, 50, -24, 24, 3, mat_wall=tw_mats[1], seed=5, street_sides=("W",), side_faces=("S",)),
      FK.tenement("TN", -50, 50, 22, 48, 3, mat_wall=tw_mats[2], seed=7, street_sides=("S",), side_faces=())]
for w_ in TW[:2]: FK.ac_units(w_, .1, seed=sum(map(ord, w_.name)), name=f"AC_{w_.name}")
L.collider("tn_Wc", (-35, 0, 20), (30, 48, 60)); L.collider("tn_Ec", (35, 0, 20), (30, 48, 60)); L.collider("tn_Nc", (0, 35, 20), (100, 26, 60))
FK.cables([(-20.3, y_, 30 + y_ % 7) for y_ in (-18, -6, 6, 16)], [(20.3, y_, 29 + y_ % 5) for y_ in (-16, -4, 8, 18)], sag=3.5, count=7, name="alley_cab", seed=2)
FK.blade_sign("alleyW", (-20.0, -13.0, 14.0), height=8, glyph_seed=41, normal=(1, 0, 0), light=250, strength=1.2)
FK.blade_sign("houseS", (12.5, -11.5, ZU + 4.0), height=7, glyph_seed=43, normal=(0, -1, 0), light=0, strength=1.0)
FK.lantern("door", (-3.2, -13.2, 9.0), r=.8, light=120, strength=.9)
# wet street strip along the front
asph = L.mat("sh_asphalt", "worn_asphalt", over="asphalt_02", over_amt=.35, wet=1.0, seed=4, desat=.4, dark=.38, rough_add=-.2)
L.box("street", (0, -42, -1.0), (100, 44, 2.0), asph, bevel=0)
L.box("kerb", (0, -19.7, .2), (100, .8, .8), fnd, collide=False, bevel=.05)
for i, (x_, y_, w_, d_, yw_) in enumerate(((-8, -26, 12, 5, 5), (14, -30, 10, 4, -8), (-26, -38, 14, 5, 3), (28, -24, 8, 4, 12), (2, -46, 16, 6, 0))):
    L.puddle(f"st_pud{i}", (x_, y_, 0), (w_, d_), yaw=yw_, z=.05 + i * .0004)
# corrugated awning bridging the alleys overhead, with sag and holes of light
for sx in (-1, 1):
    aw = L.box(f"awning_{sx}", (sx * 17.9, 0, ZC + 6), (4.6, 36, .25), corr, collide=False, bevel=0); aw.rotation_euler.y = math.radians(sx * -5)
    for k in range(4):
        L.box(f"awn_beam{sx}{k}", (sx * 17.9, -14 + k * 9.5, ZC + 5.5), (5, .35, .5), rust, collide=False, bevel=0)
# roof: parapet, patched tin, stacked illegal extension shack, water tank, AC units, rebar sprouting
L.wall("parapet_S", (-15.5, -11.0), (15.5, -11.0), 3.0, 1.2, brick, z0=ZC, collide=False)
L.wall("parapet_N", (-15.5, 11.0), (15.5, 11.0), 3.0, 1.2, brick, z0=ZC, collide=False)
for sx in (-1, 1): L.box(f"parapet_E{sx}", (sx * 14.9, 0, ZC + 1.5), (1.2, 22, 3.0), brick, collide=False, bevel=.03)
for i, (x, y, w, d_, yw) in enumerate(((-9, -5, 9, 6, 8), (4, 5, 8, 7, -12), (11, -6, 6, 5, 20))):
    t_ = L.box(f"roof_patch{i}", (x, y, ZC + .2), (w, d_, .2), corr if i % 2 else roof, yw, False, 0)
shx, shy = -4.0, 3.0                      # shack on the roof (2nd extension), crooked walls of salvaged sheet
for i, (c_, s_, yw) in enumerate(((( shx, shy - 4.5, ZC + 4.2), (13.0, .3, 8.4), 2), ((shx, shy + 4.5, ZC + 4.2), (13.0, .3, 8.4), -1),
                                  ((shx - 6.5, shy, ZC + 4.2), (.3, 9.0, 8.4), 3), ((shx + 6.5, shy, ZC + 4.2), (.3, 9.0, 8.4), -2))):
    b = L.box(f"shack_w{i}", c_, s_, corr if i % 2 == 0 else planks_v[1], yw, False, 0); b.rotation_euler.x += math.radians(R.uniform(-2, 2))
L.box("shack_door", (shx + 6.6, shy + 1.5, ZC + 3.4), (.4, 3.2, 6.6), darkm, collide=False, bevel=0)
sr = L.box("shack_roof", (shx, shy, ZC + 9.1), (15, 11.5, .3), corr, collide=False, bevel=0); sr.rotation_euler.y = math.radians(7); sr.rotation_euler.x = math.radians(-3)
for i, (x, y) in enumerate(((shx - 7.2, shy - 5.2), (shx + 7.2, shy - 5.2), (shx - 7.2, shy + 5.2), (shx + 7.2, shy + 5.2), (shx + 3, shy - 5.2), (-13, -9), (13, -9), (-13, 9), (13, 9), (10.5, 2))):
    cyl(f"rebar{i}", (x, y, ZC), (x + R.uniform(-.4, .4), y + R.uniform(-.4, .4), ZC + R.uniform(6, 15)), .16, rust, 6)
# water tank on stilts + AC units + dish junk
cyl("tank", (9.5, 6.5, ZC + 6.5), (9.5, 6.5, ZC + 11.5), 3.0, rust, 24); cyl("tank_cap", (9.5, 6.5, ZC + 11.5), (9.5, 6.5, ZC + 12.0), 2.4, rust, 24)
for i, (dx, dy) in enumerate(((-2.3, -2.3), (2.3, -2.3), (-2.3, 2.3), (2.3, 2.3))):
    cyl(f"tank_leg{i}", (9.5 + dx, 6.5 + dy, ZC), (9.5 + dx, 6.5 + dy, ZC + 6.5), .2, rust, 6)
cyl("tank_pipe", (9.5, 6.5, ZC + 6.5), (9.5, 11.0, ZC + 3.0), .3, rust, 8)
cyl("tank_drop", (9.5, 11.0, ZC + 3.0), (9.5, 11.6, 3.5), .3, rust, 8)
for i, (x, z_) in enumerate(((-12.5, ZU + 9), (-3.5, 9.5), (13, ZU + 9.5))):
    L.box(f"ac{i}", (x, -12.3, z_), (3.4, 1.7, 2.6), rust, collide=False, bevel=.06)
    cyl(f"ac_fan{i}", (x, -13.2, z_), (x, -13.35, z_), 1.0, darkm, 16)
    L.box(f"ac_br{i}", (x, -11.9, z_ - 1.7), (3.0, 1.1, .2), rust, collide=False, bevel=0)
# conduit + cable bundles across the facade, tangled sagging runs, junction boxes
def sag(name, a, b, drop, r=.13, m=darkm, n=8):
    a, b = Vector(a), Vector(b)
    pts = [a.lerp(b, i / n) - Vector((0, 0, drop * math.sin(math.pi * i / n))) for i in range(n + 1)]
    for i in range(n): cyl(f"{name}_{i}", pts[i], pts[i + 1], r, m, 6)
for k, (z_, dz) in enumerate(((5.0, 0), (5.7, .3), (6.2, 0), (ZU + 6.0, .4), (ZU + 6.6, 0))):
    for j in range(2):
        sag(f"cond{k}{j}", (-15.0, -11.75 - .2 * j, z_ + .35 * j), (15.0, -11.75 - .2 * j, z_ + .35 * j + dz), 1.2 + .5 * j, .17 if j == 0 else .1, rust if j == 0 else darkm)
for i, x in enumerate((-15.0, -13.9, 14.4)):
    cyl(f"vcond{i}", (x, -11.9, 2.0), (x, -11.9, ZE + 2.5), .22, rust, 8)
for i, (x, z_) in enumerate(((-15, 7), (14.4, 6.5), (-6.0, ZU + 6.2))):
    L.box(f"jbox{i}", (x, -11.85, z_), (1.4, .6, 1.8), rust, collide=False, bevel=.04)
sag("drop_a", (-8.5, -12.0, ZU + 7), (-6.5, -13.5, 3.0), 1.0, .12); sag("drop_b", (-8.2, -12.0, ZU + 7), (-9.5, -12.8, 1.0), .8, .1)
# hand-painted vertical sign (faded) + scavenger markings (pale painted X / arrow / tally boxes)
L.box("sign_v", (-15.0, -12.3, ZU + 3), (1.0, .35, 9.5), paint, collide=False, bevel=.02)
for k in range(6):
    L.box(f"sign_mk{k}", (-15.0, -12.55, ZU + 7.4 - k * 1.45), (.7, .08, .9), darkm if k % 2 else rust, collide=False, bevel=0)
for i, (x, z_, yw) in enumerate(((-11.5, 7.0, 45), (-11.5, 7.0, -45))):
    L.box(f"mark_x{i}", (x, -11.58, z_), (3.4, .06, .45), sandm, yw, False, 0)
for k in range(5): L.box(f"tally{k}", (-2.4 + k * .45, -11.58, 7.6), (.12, .06, 1.6), sandm, collide=False, bevel=0)
L.box("tally_s", (-1.2, -11.58, 8.2), (2.6, .06, .12), sandm, -35, False, 0)
# steel-plate door armour: welded plates, bars, bolt rows, pass-slot
L.box("door_frame_plate", (-7, -11.55, 3.9), (6.6, .35, 8.2), rust, collide=False, bevel=.05)
for k, zz in enumerate((1.0, 3.0, 5.0, 7.0)): L.box(f"door_bar{k}", (-7, -11.85, zz), (6.8, .2, .35), darkm, collide=False, bevel=0)
for sx in (-1, 1):
    for k in range(9): cyl(f"bolt{sx}{k}", (-7 + sx * 3.1, -11.78, .6 + k * .9), (-7 + sx * 3.1, -11.95, .6 + k * .9), .12, darkm, 6)
mark("slum")

# ================================================================ GROUND FLOOR: bunker-flat dressing (THEME.md)
for i, (x, y, yw) in enumerate(((0.5, 1.6, 8), (-2.3, 2.5, -14), (7.2, -3.0, 70))):
    L.box(f"bedroll_mat{i}", (x, y, .16), (3.0, 6.0, .3), sandm, yw, False, .1)
    L.box(f"bedroll_blk{i}", (x, y + .2, .4), (2.7, 5.0, .26), paint, yw, False, .1)
    rl = cyl(f"bedroll_roll{i}", (x - 1.2, y + 3.4, .62), (x + 1.2, y + 3.4, .62), .6, sandm, 14); rl.rotation_euler.z = math.radians(yw)
    L.collider(f"bedroll_c{i}", (x, y, .3), (3, 6, .6), yw)
P("throw_pillows_01", (0.5, 3.6, .4), yaw=6, scale=.8)
# crates, jerrycans, salvaged tech junk
P("old_military_crate", (8.2, -8.6, 0), yaw=0, collide=True); P("old_military_crate", (8.2, -8.6, 1.05), yaw=12)
P("metal_jerrycan", (10.4, -9.0, 0), yaw=30); P("metal_jerrycan", (10.9, -8.2, 0), yaw=-40); P("metal_jerrycan", (11.6, -9.1, 0), yaw=70)
P("wooden_crate_01", (12.2, -4.6, 0), yaw=90, collide=True)
P("television_02", (12.2, -4.6, 1.2), yaw=-90, scale=1.1); P("circuit_board", (12.9, -6.3, 0), yaw=-90, scale=2.0, budget=1500)
P("utility_box_02", (13.3, -2.2, 3.6), yaw=90, scale=1.2, grime=.6); P("utility_box_01", (13.3, -1.2, 5.6), yaw=90, grime=.6)
P("television_02", (6.1, -9.0, 0), yaw=180, scale=1.0)
# steel door seen from inside: frame plate, cross-bars on brackets, bolt rows
L.box("in_door_plate", (-7, -9.45, 3.9), (6.6, .22, 8.0), rust, collide=False, bevel=.04)
for k, zz in enumerate((2.0, 4.0, 6.2)):
    L.box(f"in_bar{k}", (-7, -9.1, zz), (7.4, .35, .45), darkm, collide=False, bevel=.03)
for sx in (-1, 1):
    L.box(f"in_brk{sx}", (-7 + sx * 3.5, -9.35, 4.1), (.5, .5, 5.0), darkm, collide=False, bevel=.03)
# steel plate welded over the S window (c=3) on the inside
L.box("in_win_plate", (3, -9.55, 5.8), (6.2, .25, 5.6), rust, collide=False, bevel=.04)
for sx in (-1, 1):
    for k in range(4): cyl(f"in_wbolt{sx}{k}", (3 + sx * 2.8, -9.4, 3.8 + k * 1.3), (3 + sx * 2.8, -9.25, 3.8 + k * 1.3), .13, darkm, 6)
# junction boxes + cable bundles slung along the ceiling
for i, (x, y, z_) in enumerate(((13.4, -6.0, 8.2), (-13.4, -9.0, 8.4), (-2.0, -9.5, 8.6), (13.4, -9.0, 7.2))):
    L.box(f"in_jb{i}", (x, y, z_), (1.4, .6, 1.8) if abs(x) > 5 else (1.8, .6, 1.4), rust, 90 if abs(x) > 5 else 0, False, .04)
for j, (z_, r_) in enumerate(((9.1, .16), (9.6, .1), (8.6, .12))):
    sag(f"in_cab{j}", (-13.3, -9.35, z_), (13.3, -9.35, z_ + .3), 1.0 + .4 * j, r_)
sag("in_cabW", (-13.3, -9.0, 8.8), (-13.3, 3.4, 8.8), 1.1, .14); sag("in_cabE", (13.3, -9.0, 8.2), (13.3, -2.5, 8.6), 1.0, .14)
sag("in_cabX", (13.2, -6.0, 8.2), (4.0, -3.0, 7.0), 1.3, .1); sag("in_cabX2", (4.0, -3.0, 7.0), (-2.0, -9.4, 8.6), 1.5, .1)
# scavenger marks on the interior plaster
for k in range(5): L.box(f"in_tally{k}", (-3.4 + k * .45, -9.6, 6.6), (.12, .06, 1.5), sandm, collide=False, bevel=0)
L.box("in_tally_s", (-2.3, -9.6, 7.2), (2.6, .06, .12), sandm, -35, False, 0)
for i, yw in enumerate((45, -45)): L.box(f"in_mark_x{i}", (11.5, -9.6, 6.0), (3.2, .06, .4), sandm, yw, False, 0)
mark("ground_dress")

# ================================================================ finish
L.spawn((-7.0, -6.0, 0), yaw=90)
L.door("front_door", (-7, -10.75, 3.8), 5.2, 7.6, yaw=0, leads_to="street")
L.note("Basement stair: ground-floor hole x[7.7,13.7] y[-6,9.7]; stair climbs -y from the basement (bottom y=9.2). Upper stair along north wall climbs +x, upper hole x[-14,5.5] y[3.6,9.7].")
L.note("Boarded window openings are blocked by colliders (visual boards have none). Front door leaf is ajar; barricade colliders leave x[-9.7,-4.4] clear at the door.")
L.note("Roof hole over the east bedroom is capped by ceiling collider; exterior yard colliders are 2-stud boxes. Basement has no lit lamp (dark; only the lantern light leaks down).")
for _o in bpy.data.objects:
    for _m in _o.modifiers:
        if _m.type == "BEVEL": _m.segments = 1
L.finalize()

if "--norender" not in sys.argv:
    def ob_area(nm, loc, rot, size, en, col=(.72, .84, .72), shape="RECTANGLE"):
        a_ = bpy.data.lights.new(nm, "AREA"); a_.shape = shape
        if shape == "RECTANGLE": a_.size, a_.size_y = size
        else: a_.size = size
        a_.energy = en; a_.color = col
        o = L._link(bpy.data.objects.new(nm, a_)); o.location = loc; o.rotation_euler = rot; o["render_only"] = True
        return o
    # smog daylight outside every boarded window (slits of light between planks)
    for i, (side, c, w, zb, zt, _m) in enumerate(BW):
        face, n, u, yaw = side_info(side)
        d = 3.2
        if side == "S": loc, rot = (c, face - d, (zb + zt) / 2), (math.radians(90), 0, 0)
        elif side == "N": loc, rot = (c, face + d, (zb + zt) / 2), (math.radians(-90), 0, 0)
        elif side == "W": loc, rot = (face - d, c, (zb + zt) / 2), (0, math.radians(-90), 0)
        else: loc, rot = (face + d, c, (zb + zt) / 2), (0, math.radians(90), 0)
        ob_area(f"smogwin{i}", loc, rot, (w, zt - zb), 2600 + (1100 if side == "S" else 0), col=(.62, .82, .88))
    ob_area("smog_roofhole", (HX, HY, ZC + 12), (0, 0, 0), 5.0, 6000, col=(.62, .82, .88), shape="DISK")
    ob_area("smog_sky", (0, 0, 90), (0, 0, 0), (120, 120), 22000, col=(.62, .82, .88))
    ob_area("smog_basement", (10.7, 3, -3.2), (0, 0, 0), (5, 9), 900)
    for i_, (bx, by) in enumerate(((-8, -4), (0, 4), (8, -5))):
        ob_area(f"smog_b{i_}", (bx, by, -2.3), (0, 0, 0), (9, 7), 1400)     # light down the stairwell (render-only)
    kw = dict(samples=24, res=(960, 540)) if FAST else {}
    CAMS = [("ext_street", (7, -42, 4.5), (-1, 0, 15.0)),
            ("ext_door", (-6, -20, 4.5), (-6, -11.5, 4.0)),
            ("g_entry", (-7, -9.0, 4.5), (-1, 4.5, 3.8)),
            ("g_workshop", (-6.5, -1.0, 4.5), (-13, -5, 3.0)),
            ("g_living", (-1, -8.5, 4.5), (8.5, 1.5, 3.6)),
            ("g_stairs", (4, 0.5, 4.5), (-8, 7, 5.0)),
            ("u_bed", (2, 0, ZU + 4.5), (-10, -6, ZU + 3.0)),
            ("u_hole", (4, 1.5, ZU + 4.5), (9.5, -5, ZU + 3.0)),
            ("u_stairs", (8.5, 7.0, ZU + 4.5), (-6, 7, ZU + 3.0)),
            ("b_main", (11, -8.5, ZB + 4.5), (-8, 4, ZB + 3.5)),
            ("b_shelves", (-3, 5, ZB + 4.5), (-13, -3, ZB + 3.5)),
            ("b_stairs", (2.5, 7.5, ZB + 4.5), (10.5, 0, ZB + 4.5))]
    only = [a.split("=")[1].split(",") for a in sys.argv if a.startswith("--cams=")]
    if only: CAMS = [c for c in CAMS if c[0] in only[0]]
    AV = {"ext_street": (-14, -17.5), "ext_door": (-12.5, -16.5), "g_entry": (2.0, -4.0), "g_workshop": (-9.0, -8.8), "g_living": (6.0, 4.0), "g_stairs": (-3, 1.5),
          "u_bed": (-4, -8, ZU), "u_hole": (11, -1, ZU), "u_stairs": (-3, 6.5, ZU + 5.5), "b_main": (0, 3, ZB), "b_shelves": (-6, -6, ZB), "b_stairs": (-3, 2, ZB)}
    for lab, loc, look in CAMS:
        L.render(ID, cams=[(lab, loc, look)], samples=kw.get("samples", 32), res=kw.get("res", (1280, 720)), ambient=(.06, .08, .085), ambient_strength=4.5, exposure=1.6, avatar=AV.get(lab))
    if not only or any(c.startswith("top") for c in only[0]):
        def hide(*names):
            for o in bpy.data.objects:
                if o.get("ceiling"): o["ceiling"] = False
            for nm in names:
                for o in LV[nm]:
                    try:
                        if o.type == "MESH": o["ceiling"] = True
                    except ReferenceError:
                        pass
        # note: render() hides objects flagged ceiling; per-floor top-downs
        hide("roof", "upper_shell", "upper_props", "exterior_shell", "barricade", "exterior_dress", "stairs") if False else None
        for label, names in (("top_upper", ("roof", "slum")), ("top_ground", ("roof", "slum", "upper_shell", "upper_props")), ("top_basement", ("roof", "slum", "upper_shell", "upper_props", "ground_shell", "ground_props", "ground_dress"))):
            hide(*names)
            L.render(ID + "", cams=[], top=(0, 0, 40), samples=kw.get("samples", 32), res=kw.get("res", (1100, 1100)), ambient_strength=4.5, exposure=1.5)
            src = L.OUT / ID / f"{ID}_top.png"
            if src.exists(): src.replace(L.OUT / ID / f"{ID}_{label}.png")
L.export(ID)
