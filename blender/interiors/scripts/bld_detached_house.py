"""detached_house: abandoned suburban 2-storey family house, 1x1 tile (40x40 plot), pitched roof with a cave-in,
porch with collapsed steps, living room + kitchen/dining downstairs, two bedrooms upstairs, straight stair.
Run: blender -b --factory-startup --python-exit-code 3 -P bld_detached_house.py [-- --norender] [-- --fast] [--cams=a,b] [--only=ext,f1,f2,top]
Coordinates: interior x[-13,13] y[-10,12]; F1 floor z=0, F2 floor top z=12, F2 ceiling z=23, roof plate z=24.
Ground z=-1.2. Front (street) = -y.  Plot x,y in [-20,20]; footprint kept inside +-16.
"""
import sys, pathlib, math, random
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import bpy, bmesh
from mathutils import Vector
import ilib as L
import facade as F

ID = "detached_house"
R = random.Random(11)
FAST = "--fast" in sys.argv
Z2, ZC, ZP = 12.0, 23.0, 24.0          # F2 floor top, F2 ceiling, wall plate
GZ = -1.2                              # ground
PITCH = math.radians(30); TP = math.tan(PITCH); CP = math.cos(PITCH); SP = math.sin(PITCH)

L.reset()
L.OUT = L.ROOT
L.TEXOUT = L.ROOT / ID / "_tex"; L.TEXOUT.mkdir(parents=True, exist_ok=True)
sc = bpy.context.scene

# ------------------------------------------------------------------ materials (all dh_ prefixed)
wp_liv = L.mat("dh_wp_liv", "decrepit_wallpaper", over="worn_mossy_plasterwall", over_amt=.4, seed=5, desat=.5, dark=.7, tint=(.93, 1, .93))
wp_hall = L.mat("dh_wp_hall", "peeling_painted_wall", over="worn_mossy_plasterwall", over_amt=.35, seed=8, desat=.5, dark=.72, tint=(.93, 1, .93))
wp_b1 = L.mat("dh_wp_b1", "decrepit_wallpaper", over="peeling_painted_wall", over_amt=.45, seed=18, desat=.45, dark=.66)
wp_b2 = L.mat("dh_wp_b2", "peeling_painted_wall", over="concrete_moss", over_amt=.5, seed=22, desat=.5, dark=.6)
kit_up = L.mat("dh_kit_up", "worn_plaster_wall", over="concrete_moss", over_amt=.22, seed=12, desat=.5, dark=.62)
kit_lo = L.mat("dh_kit_tile", "dirty_tiles", over="concrete_moss", over_amt=.15, seed=13, desat=.45, dark=.62)
siding = L.mat("dh_siding", "concrete_wall_008", over="concrete_moss", over_amt=.1, seed=30, desat=.55, dark=.26, tint=(.82, .95, .84), rough_add=-.1, wet=.8)
tin = L.mat("dh_tin", "rusty_corrugated_iron", over="concrete_moss", over_amt=.15, seed=51, desat=.5, dark=.6, metal=.5)
tin2 = L.mat("dh_tin2", "corrugated_iron_02", seed=52, desat=.6, dark=.55, metal=.5)
signm = L.mat("dh_sign", "rusty_painted_metal", seed=53, desat=.45, dark=.6, metal=.4)
rebar = L.mat("dh_rebar", "rebar_reinforced_concrete", seed=6)
cable = L.mat("dh_cable", "rusty_metal_02", seed=16, desat=.8, dark=.2)
trimm = L.mat("dh_trim", "wood_peeling_paint_weathered", seed=14, dark=.72, desat=.5)
wood = L.mat("dh_wood", "wood_peeling_paint_weathered", seed=44, dark=.5, desat=.55)
roofm = L.mat("dh_roof", "roof_tiles", over="concrete_moss", over_amt=.38, seed=33, desat=.4, dark=.68, tint=(.92, 1, .92))
f_liv = L.mat("dh_floor_liv", "laminate_floor_02", over="concrete_moss", over_amt=.12, wet=.6, seed=3, desat=.5, dark=.62)
f_hall = L.mat("dh_floor_hall", "old_wood_floor", wet=.5, seed=4, desat=.5, dark=.62)
f_kit = L.mat("dh_floor_kit", "old_linoleum_flooring_01", over="damaged_concrete_floor", over_amt=.3, wet=.5, seed=6, desat=.5, dark=.6)
f_b1 = L.mat("dh_floor_b1", "old_wood_floor", over="concrete_moss", over_amt=.1, wet=.4, seed=26, desat=.5, dark=.58)
f_b2 = L.mat("dh_floor_b2", "laminate_floor_02", over="concrete_moss", over_amt=.3, wet=.95, seed=28, desat=.5, dark=.55)
f_porch = L.mat("dh_porch", "dirty_concrete", over="concrete_moss", over_amt=.4, wet=.6, seed=37, desat=.5, dark=.5)
ceil = L.mat("dh_ceil", "worn_plaster_wall", over="peeling_painted_wall", over_amt=.3, seed=2, desat=.5, dark=.5)
conc = L.mat("dh_conc", "dirty_concrete", over="concrete_moss", over_amt=.35, seed=21, dark=.55)
ground = L.mat("dh_ground", "damaged_concrete_floor", over="concrete_moss", over_amt=.5, seed=40, desat=.4, dark=.45, tint=(.88, 1.0, .85), tile=10)
debris = L.mat("dh_debris", "concrete_debris", over="rubble", over_amt=.5, seed=4, desat=.5, dark=.5)
moss_s = [L.decal_mat("dh_moss_a", "concrete_moss", seed=11, fade="bottom", amt=.55),
          L.decal_mat("dh_moss_b", "concrete_moss", seed=19, fade="bottom", amt=.4)]
stain_s = [L.decal_mat("dh_stain_a", "dirty_concrete", seed=12, fade="top", amt=.4, dark=.3),
           L.decal_mat("dh_stain_b", "dirty_concrete", seed=17, fade="top", amt=.55, dark=.35)]
rust_s = L.decal_mat("dh_rust", "rusty_metal_02", seed=22, fade="top", amt=.6, dark=.5)
soot_s = L.decal_mat("dh_soot", "dirty_concrete", seed=61, fade="top", amt=.8, dark=.12)
leaves = L.soft_decal("dh_leaves", "dry_decay_leaves", seed=13, amt=.95, dark=.8)
grime = L.soft_decal("dh_grime", "dirty_concrete", seed=25, amt=.75, dark=.2)
moss_p = L.soft_decal("dh_moss_patch", "concrete_moss", seed=27, amt=1.0, dark=.6)
leaf = L.ivy_mat()
stem = L.prop_mat("weed_plant_02", "weed_plant_02", L._gltf_maps("weed_plant_02")["weed_plant_02"], desat=.4, dark=.6)


# ------------------------------------------------------------------ helpers
def P(aid, loc, **k):
    k.setdefault("budget", 1500)
    return L.prop(aid, loc, **k)


def seg(name, axis, fixed, lo, hi, thick, z0, h, m, ops=(), trim=None, skirt=None, collide=True):
    """Wall segment along x (axis 'x', y=fixed) or y; ops = world (centre, width, bot, top) rel. to z0, clipped to [lo,hi]."""
    a = (lo, fixed) if axis == "x" else (fixed, lo); b = (hi, fixed) if axis == "x" else (fixed, hi)
    o = [(c - w / 2 - lo, w, bt, tp) for c, w, bt, tp in ops if c - w / 2 >= lo - 1e-6 and c + w / 2 <= hi + 1e-6]
    return L.wall(name, a, b, h, thick, m, openings=o, z0=z0, collide=collide, trim=trim, skirting=skirt)


def pair(name, axis, fixed, lo, hi, z0, h, m_neg, m_pos, ops=(), thick=.8):
    """Interior partition: two half-thickness layers so each room face has its own wallpaper (neg side / pos side)."""
    q = thick / 4
    seg(name + "_n", axis, fixed - q, lo, hi, thick / 2, z0, h, m_neg, ops, trimm, trimm)
    seg(name + "_p", axis, fixed + q, lo, hi, thick / 2, z0, h, m_pos, ops, trimm, trimm)


def prism(name, pts, y0, y1, m, uvf=None, boxuv=True):
    """Extrude a polygon given in (x,z) along y. uvf(face, co) -> (u,v) for explicit UVs."""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new()
    v0 = [bm.verts.new((x, y0, z)) for x, z in pts]; v1 = [bm.verts.new((x, y1, z)) for x, z in pts]
    bm.faces.new(v0); bm.faces.new(v1)
    for i in range(len(pts)):
        j = (i + 1) % len(pts); bm.faces.new((v0[i], v0[j], v1[j], v1[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if uvf:
        for f in bm.faces:
            for l in f.loops: l[uv].uv = uvf(f, l.vert.co)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = L._link(bpy.data.objects.new(name, me)); me.materials.append(m)
    if boxuv: L.STATE["boxuv"].add(ob.name)
    return ob


def roof_panel(name, west, y0, y1, t=.9):
    sg = -1 if west else 1; ext = 15.3
    zu = lambda x: ZP + (14.5 - abs(x)) * TP
    e0 = (sg * ext, zu(ext)); n = (sg * SP, CP)
    e1 = (e0[0] + t * n[0], e0[1] + t * n[1]); rt = (0, zu(0) + t / CP); ru = (0, zu(0))
    pts = [e0, e1, rt, ru] if west else [ru, rt, e1, e0]
    T = L.tile_of("roof_tiles")
    def uvf(f, co):
        if abs(f.normal.y) > .9: return (co.x / T, co.z / T)
        s = co.x * CP * -sg + co.z * SP          # distance along the slope, rising toward the ridge
        return (co.y / T, s / T)
    ob = prism(name, pts, y0, y1, roofm, uvf, boxuv=False)
    ob["ceiling"] = True
    return ob


def strip_wall(name, a, b, side, z0, h, m, gaps=(), off=.1):
    """Decal strip along a wall face, skipping door/window gaps (given as (lo,hi) along the a->b axis, world coords)."""
    ax = 0 if abs(b[0] - a[0]) > abs(b[1] - a[1]) else 1
    lo, hi = sorted((a[ax], b[ax])); x = lo; k = 0
    cuts = sorted(gaps) + [(hi, hi)]
    def mk(p, q, i):
        if q - p < 2: return
        pa = (p, a[1]) if ax == 0 else (a[0], p); pb = (q, a[1]) if ax == 0 else (a[0], q)
        L.strip(f"{name}_{i}", pa, pb, z0, h, m[R.randrange(len(m))] if isinstance(m, list) else m, off=off, side=side)
    for g0, g1 in cuts:
        mk(x, min(g0, hi), k); k += 1; x = max(x, g1)


def cyl(name, p, q, r, m, verts=8, ceiling=False):
    return L.cyl(name, p, q, r, m, verts, ceiling)


def decal_ceiling(name, c, size, m, z, yaw=0):
    ob = L.floor_decal(name, c, size, m, z=z, yaw=yaw); ob.rotation_euler = (math.pi, 0, math.radians(yaw)); return ob


# ------------------------------------------------------------------ ground + foundation + floors
gnd = L.box("ground", (0, 0, GZ - .5), (40, 40, 1), ground, bevel=0)
apron = L.box("apron_render_only", (0, 0, GZ - .55), (200, 200, 1), ground, bevel=0, collide=False); apron["render_only"] = True
for nm, c_, s_ in (("S", (0, -11.2, -.6), (29.4, .8, 1.2)), ("N", (0, 13.2, -.6), (29.4, .8, 1.2)),
                   ("W", (-14.6, 1, -.6), (.8, 24.8, 1.2)), ("E", (14.6, 1, -.6), (.8, 24.8, 1.2))):
    L.box("found_" + nm, c_, s_, conc, bevel=.04, collide=False)
XL, XR, YF, YB = -13.8, 13.8, -10.8, 12.8        # outer extents of the interior-layer shell
L.box("fl_liv", (-7.2, -5.1, -.6), (13.2, 11.4, 1.2), f_liv, bevel=0)
L.box("fl_kit", (-7.2, 6.7, -.6), (13.2, 12.2, 1.2), f_kit, bevel=0)
L.box("fl_hall", (6.6, 1.0, -.6), (14.4, 23.6, 1.2), f_hall, bevel=0)
# ------------------------------------------------------------------ F1 shell
OPS = {
    "S": {1: [(-7, 6.5, 3.5, 8.5), (3, 6, 0, 8)], 2: [(-7, 5, 3.5, 8.5), (3, 5, 3.5, 8.5)]},
    "N": {1: [(-4.5, 5, 4.5, 8.5), (3, 5, 3.5, 8.5)], 2: [(-3, 4, 3.5, 8.5), (3, 5, 3.5, 8.5)]},
    "W": {1: [], 2: [(-5, 5, 3.5, 8.5)]},
    "E": {1: [(9, 4, 3.5, 8.5)], 2: [(3, 4, 3.5, 8.5)]},
}
EXT = {"S": ("x", -11.15, -14.5, 14.5), "N": ("x", 13.15, -14.5, 14.5), "W": ("y", -14.15, -10.8, 12.8), "E": ("y", 14.15, -10.8, 12.8)}
snapF1 = set(sc.objects)
for k, (axis, fx, lo, hi) in EXT.items():
    seg(f"ext{k}_1", axis, fx, lo, hi, .7, 0, 11, siding, OPS[k][1], trimm)
    seg(f"ext{k}_r", axis, fx, lo, hi, .7, 11, 1, siding, [])
    seg(f"ext{k}_2", axis, fx, lo, hi, .7, Z2, 12, siding, OPS[k][2], trimm)
    for f, zc in ((1, 0), (2, Z2)):
        for c, w, bt, tp in OPS[k][f]:
            if bt > 0:
                cc = (c, fx) if axis == "x" else (fx, c)
                L.window(f"win{k}{f}_{c}", (cc[0], cc[1], zc + (bt + tp) / 2), w, tp - bt, 0 if axis == "x" else 90, trimm, depth=1.7, frame=.4, mullions=1)

# interior layers F1 (rooms)
def interior_layers(f, z0, hh):
    OF = lambda k: OPS[k][f]
    mats = {1: dict(Sa=wp_liv, Sb=wp_hall, Na=kit_up, Nb=wp_hall, Wa=wp_liv, Wb=kit_up, E=wp_hall),
            2: dict(Sa=wp_b1, Sb=wp_hall, Na=wp_b2, Nb=wp_hall, Wa=wp_b1, Wb=wp_b2, E=wp_hall)}[f]
    seg(f"iS{f}a", "x", -10.4, XL, -.6, .8, z0, hh, mats["Sa"], OF("S"), trimm, trimm)
    seg(f"iS{f}b", "x", -10.4, -.6, XR, .8, z0, hh, mats["Sb"], OF("S"), trimm, trimm)
    seg(f"iN{f}a", "x", 12.4, XL, -.6, .8, z0, hh, mats["Na"], OF("N"), trimm, trimm)
    seg(f"iN{f}b", "x", 12.4, -.6, XR, .8, z0, hh, mats["Nb"], OF("N"), trimm, trimm)
    seg(f"iW{f}a", "y", -13.4, -10, .6, .8, z0, hh, mats["Wa"], OF("W"), trimm, trimm)
    seg(f"iW{f}b", "y", -13.4, .6, 12, .8, z0, hh, mats["Wb"], OF("W"), trimm, trimm)
    seg(f"iE{f}", "y", 13.4, -10, 12, .8, z0, hh, mats["E"], OF("E"), trimm, trimm)


interior_layers(1, 0, 11)
# partitions F1: x=-1 (living|kitchen vs hall|dining), y=1 (living | kitchen)
pair("p1a", "y", -1, -10, 1, 0, 11, wp_liv, wp_hall, [(-7, 5.5, 0, 8)])
pair("p1b", "y", -1, 1, 12, 0, 11, kit_up, wp_hall, [(6.5, 5.5, 0, 8)])
pair("p2", "x", 1, -13, -1.4, 0, 11, wp_liv, kit_up, [(-5, 5, 0, 8)])
L.box("p2_tb1", (-10.25, 1.43, 1.7), (5.5, .06, 3.4), kit_lo, collide=False, bevel=0)
L.box("p2_tb2", (-1.95, 1.43, 1.7), (1.1, .06, 3.4), kit_lo, collide=False, bevel=0)   # tile band, kitchen face of the y=1 wall

# upper F1 ceiling plaster (under the F2 slab) + stair well
c1a = L.box("ceil1_a", (-3, 1, 11 - .1), (20, 22, .2), ceil, bevel=0, collide=False); c1a["ceiling"] = True
c1b = L.box("ceil1_b", (10, 9.9, 11 - .1), (6, 4.2, .2), ceil, bevel=0, collide=False); c1b["ceiling"] = True

# ------------------------------------------------------------------ stair (hall east side) + F2 slabs
st = L.stair("stair", (10, -9.8), 0, Z2, 90, 6, f_hall, rail_mat=wood, tread=1.6)
L.box("stair_stringer", (13.05, -1.1, 6.0), (.35, 18, 12), trimm, collide=False, bevel=0)  # closed wall-side stringer visual
slabs = L.slab("f2_b1", XL, -.6, YF, .6, Z2, 1, f_b1) + L.slab("f2_b2", XL, -.6, .6, YB, Z2, 1, f_b2, holes=[(-9.2, -4.8, 3.3, 7.6)]) + \
        L.slab("f2_hall", -.6, XR, YF, YB, Z2, 1, f_hall, holes=[(7, 13, -10, 7.8)])
for o in slabs: o["ceiling"] = True
# railing around the stairwell (F2)
for i in range(0, 19):
    y = -9.8 + i * 1.0
    L.box(f"bal_{i}", (7.1, y, Z2 + 1.4), (.28, .28, 2.8), wood, collide=False, bevel=.02)
L.box("bal_rail", (7.1, -1.1, Z2 + 3.0), (.45, 17.8, .4), wood, collide=False, bevel=.03)
L.collider("bal_collider", (7.1, -1.1, Z2 + 1.5), (.4, 17.8, 3))
L.box("bal_gap", (7.1, 4.4, Z2 + 2.2), (.3, .3, .3), wood, collide=False, bevel=0)  # (one baluster missing near the top: rail sags)

snapF2 = set(sc.objects)
# ------------------------------------------------------------------ F2 shell
interior_layers(2, Z2, 11)
pair("q1a", "y", -1, -10, 1, Z2, 11, wp_b1, wp_hall, [(-5, 5, 0, 8)])
pair("q1b", "y", -1, 1, 12, Z2, 11, wp_b2, wp_hall, [(6.5, 5, 0, 8)])
pair("q2", "x", 1, -13, -1.4, Z2, 11, wp_b1, wp_b2, [])
cl2 = L.box("ceil2", (0, 1, ZC + .5), (27.6, 23.6, 1), ceil, bevel=0, collide=False); cl2["ceiling"] = True
L.collider("ceil2_cap", (0, 1, ZC + .5), (27.6, 23.6, 1))
HX, HY = -7.0, 6.0
L.hole(cl2, (HX, HY, ZC + .5), 3.7, seed=7, depth=3.5)

# ------------------------------------------------------------------ flat slab roof: parapet, tin lean-tos, tank, AC, antennas
snapR = set(sc.objects)
for nm, c_, s_ in (("S", (0, -11.1, ZP + 1.2), (29.4, .8, 2.4)), ("N", (0, 13.2, ZP + 1.2), (29.4, .8, 2.4)), ("W", (-14.6, 1, ZP + 1.2), (.8, 24.8, 2.4)), ("E", (14.6, 1, ZP + 1.2), (.8, 24.8, 2.4))):
    pb = L.box("parapet_" + nm, c_, s_, siding, collide=False, bevel=.05); pb["ceiling"] = True
L.hole(L.STATE and bpy.data.objects["parapet_N"], (-9.5, 13.2, ZP + 1.6), 2.2, seed=19, depth=1.5)         # chunk missing from the parapet
sheets = [((3.5, -6, 25.3), (8, 5, .18), 25, .30, .10), ((9, 6.5, 25.5), (7, 4.5, .18), -15, .22, -.12), ((-9.5, -6.5, 25.2), (7.5, 5, .18), 70, -.2, .15),
          ((-1, 9.5, 25.7), (8, 3.6, .18), 5, .35, 0), ((11.5, -9, 25.3), (5, 3.5, .18), 40, .18, .2)]
for i, (c_, s_, yw, rx, ry) in enumerate(sheets):
    sh_ = L.box(f"tin_roof_{i}", c_, s_, tin if i % 2 == 0 else tin2, yaw=yw, collide=False, bevel=.03); sh_.rotation_euler.x = rx; sh_.rotation_euler.y = ry; sh_["ceiling"] = True
    for k, (dx, dy) in enumerate(((-s_[0] / 2.6, -s_[1] / 2.6), (s_[0] / 2.6, s_[1] / 2.6))):          # rebar props holding the sheets up
        cyl(f"tin_leg_{i}_{k}", (c_[0] + dx, c_[1] + dy, ZP), (c_[0] + dx, c_[1] + dy, c_[2] + .2), .13, rebar, 6, True)
tk = cyl("tank_body", (10.2, 5.5, 29.5), (10.2, 5.5, 34.5), 2.5, tin2, 20, True)
cyl("tank_lid", (10.2, 5.5, 34.5), (10.2, 5.5, 34.9), 2.7, tin, 20, True)
for k, (dx, dy) in enumerate(((1.6, 1.6), (-1.6, 1.6), (1.6, -1.6), (-1.6, -1.6))):
    cyl(f"tank_leg_{k}", (10.2 + dx, 5.5 + dy, ZP), (10.2 + dx, 5.5 + dy, 29.6), .22, rebar, 6, True)
cyl("tank_pipe", (10.2, 5.5, 30.5), (10.2, 5.5, 25), .35, tin, 10, True)
cyl("tank_pipe2", (10.2, 7.9, 28), (13.2, 7.9, 28), .3, tin, 10, True)
cyl("tank_drop", (13.2, 7.9, 28), (13.2, 7.9, 14.5), .3, tin, 10, True)
for i, (x, y, h) in enumerate([(-12, -8, 11), (-2, 10.5, 9), (-12.8, 9.0, 7)]):
    cyl(f"antenna_{i}", (x, y, ZP), (x, y, ZP + h), .12, rebar, 6, True)
    cyl(f"antenna_bar{i}", (x - 1.8, y, ZP + h - 1.6), (x + 1.8, y, ZP + h - 1.6), .08, rebar, 6, True)
    cyl(f"antenna_bar2{i}", (x - 1.2, y, ZP + h - 3.4), (x + 1.2, y, ZP + h - 3.4), .08, rebar, 6, True)
for i in range(7):                                         # rebar stubs left sticking out of the slab for a floor that was never built
    b_ = L.box(f"rebar_stub_{i}", (-13.2 + i * 1.1, 11.6, ZP + 1.4), (.12, .12, 3.4), rebar, collide=False, bevel=0); b_["ceiling"] = True
    b_.rotation_euler = (R.uniform(-.3, .3), R.uniform(-.3, .3), 0)
# bolted-on AC units (CC0 exterior_aircon_unit) + rust/soot streaks under each + under every window and the roof edge
AC = [(-11.5, 15.5, "S"), (8.0, 19.0, "S"), (11.8, 12.5, "S"), (13.2, 7.5, "S"), (-6.5, 14.0, "E"), (7.5, 8.0, "E"), (-1.0, 17.5, "W"), (8.0, 15.0, "W")]
for i, (u, z, sd) in enumerate(AC):
    if sd == "S": loc, yw = (u, -12.2, z - 1.55), 0
    elif sd == "E": loc, yw = (15.2, u, z - 1.55), 90
    else: loc, yw = (-15.2, u, z - 1.55), 270
    P("exterior_aircon_unit", loc, yaw=yw, keep=["exterior_aircon_unit_rusted"], budget=700, grime=.5)
    if sd == "S":
        streak = (( u - 1.2, -11.5), (u + 1.2, -11.5), -1)
    elif sd == "E": streak = ((14.5, u - 1.2), (14.5, u + 1.2), -1)
    else: streak = ((-14.5, u - 1.2), (-14.5, u + 1.2), 1)
    L.strip(f"ac_streak_{i}", streak[0], streak[1], z - 9, 9, rust_s if i % 2 else soot_s, off=.09, side=streak[2])
    xx, yy = (loc[0], loc[1] + .6) if sd == "S" else (loc[0] + (-.6 if sd == "E" else .6), loc[1])
    cyl(f"ac_pipe_{i}", (xx, yy, z - 1.4), (xx, yy, z - 7), .12, cable, 6)
for i, (c, zb, ww) in enumerate([(-7, 14.0, 5), (3, 14.0, 5), (-7, 2.8, 6.5), (-3, 3.8, 4)]):       # soot streaks under windows (S wall)
    L.strip(f"win_streak_{i}", (c - ww / 2, -11.5), (c + ww / 2, -11.5), zb - 8 if zb > 5 else zb - 2.8, 8 if zb > 5 else 2.8, soot_s, off=.1, side=-1)
for i, (a_, b_, ax) in enumerate([((-14.5, -10.8), (-14.5, 12.8), "W"), ((14.5, -10.8), (14.5, 12.8), "E")]):
    L.strip(f"roof_soot_{ax}", a_, b_, 15.0, 9.0, soot_s, off=.1, side=1 if ax == "W" else -1)
L.strip("roof_soot_S", (-14.5, -11.5), (14.5, -11.5), 14.0, 10.0, soot_s, off=.12, side=-1)
L.strip("roof_soot_N", (-14.5, 13.5), (14.5, 13.5), 14.0, 10.0, soot_s, off=.12, side=1)
# cable runs + junction boxes (CC0 modular_electric_cables) and a leaning utility pole (modular_electricity_poles)
for k in range(10):
    P("modular_electric_cables", (-1.4, -11.5 - .1, 1.0 + k * 2.0), yaw=0, keep=["cable_double_alt_long"], budget=200)
    P("modular_electric_cables", (-1.8, -11.6, 1.0 + k * 2.0 + 1.0), yaw=0, scale=1.0, keep=["cable_straight_long"], budget=120)
for k, z in enumerate((4.0, 11.0, 18.0)):
    P("modular_electric_cables", (-1.5, -11.7, z), yaw=0, keep=["cable_box_4way"], scale=2.2, budget=300)
P("modular_electricity_poles", (15.4, -13.8, GZ), yaw=0, keep=["preset_01_"], budget=6000, tilt=(0, 6))
# sheet-metal patch panels bolted over the facade
for i, (x, y, z, w, h, yw) in enumerate([(-10.5, -11.5, 6.0, 6, 4.5, 0), (7.5, -11.5, 9.0, 5, 6, 0), (11.5, -11.5, 19.5, 4.5, 3.5, 0), (14.5, -3.5, 12.0, 6, 7, 90), (-14.5, 6.5, 8.0, 7, 5, 90), (5.5, 13.5, 13.0, 8, 5, 0)]):
    pr_ = .3
    pxy = (x, y - .2) if (yw == 0 and y < 0) else ((x, y + .2) if yw == 0 else ((x + (.2 if x > 0 else -.2)), y))
    L.box(f"patch_{i}", (pxy[0], pxy[1], z), (w, pr_, h) if yw == 0 else (pr_, w, h), tin if i % 2 else tin2, collide=False, bevel=.03)
    for bx_, bz_ in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        bb = (bx_ * (w / 2 - .4), 0) if yw == 0 else (0, bx_ * (w / 2 - .4))
        L.box(f"patchbolt_{i}_{bx_}_{bz_}", (pxy[0] + bb[0] + (0 if yw else 0), pxy[1] + bb[1] + (-.2 if (yw == 0 and y < 0) else (.2 if yw == 0 else 0)), z + bz_ * (h / 2 - .4)) if yw == 0 else (pxy[0] + (.2 if x > 0 else -.2), pxy[1] + bb[1], z + bz_ * (h / 2 - .4)), (.35, .12, .35) if yw == 0 else (.12, .35, .35), cable, collide=False, bevel=0)
# (hand-painted blade sign + lantern: see practical lights block below)
# north rebar-and-sheet-metal annex hung off the F2 wall (visual only)
L.box("annex_floor", (-6, 15.0, 11.7), (9.0, 3.0, .35), conc, collide=False, bevel=.03)
for i, x in enumerate((-10.3, -1.7)):
    for k, yy in enumerate((13.9, 16.0)):
        cyl(f"annex_post_{i}_{k}", (x, yy, GZ), (x, yy, 11.9 if k == 0 else 17.8), .18, rebar, 6)
for i, (c_, s_) in enumerate((((-6, 16.3, 15), (9.0, .15, 6.0)), ((-10.6, 15.0, 15), (.15, 3.0, 6.0)), ((-1.4, 15.0, 15), (.15, 3.0, 6.0)))):
    L.box(f"annex_wall_{i}", c_, s_, tin if i != 1 else tin2, collide=False, bevel=.03)
an = L.box("annex_roof", (-6, 15.0, 18.4), (10, 3.8, .15), tin2, collide=False, bevel=.03); an.rotation_euler.x = -.2
cyl("annex_brace1", (-10.3, 16, 12), (-6.5, 16, 17.8), .1, rebar, 6); cyl("annex_brace2", (-1.7, 16, 12), (-5.5, 16, 17.8), .1, rebar, 6)
snapR2 = set(sc.objects)

# ------------------------------------------------------------------ concrete stoop + barricaded door
L.box("stoop", (3, -12.9, -.6), (7.5, 2.6, 1.2), conc, bevel=.05)
sr = L.stair("stoop_stair", (3, -15.6), GZ, 0, 90, 6, conc)
sr["steps"][0].rotation_euler = (.08, .12, 0); L.hole(sr["steps"][0], (2, -15.0, .1), .8, seed=5)
L.rubble("stoop_rub", (5.5, -15.0, GZ), 1.8, 10, debris, seed=77, smin=.25, smax=.9)
# barricade across the doorway (x 0..6): planks + sheet metal, one gap at x 0.4..3.6 left for the player
for i, (x, z, ln, yw, rz) in enumerate([(4.8, 2.0, 2.4, 90, 0), (4.8, 4.2, 2.4, 90, 0), (4.8, 6.4, 2.4, 90, 0)]):
    L.box(f"barr_plank_{i}", (x, -11.2, z), (2.4, .25, .6), wood, collide=False, bevel=.03).rotation_euler.y = 0.08 * (i - 1)
sh = L.box("barr_sheet", (4.9, -11.3, 3.5), (2.2, .12, 7.0), tin2, collide=False, bevel=.02); sh.rotation_euler.y = .05
L.collider("barr_block", (4.9, -11.2, 4.0), (2.4, .5, 8))
for i, (a, b) in enumerate([((0.0, 1.9), (3.9, 5.5)), ((0.2, 6.6), (3.5, 2.0))]):       # crossed planks, one fallen
    cyl(f"barr_cross_{i}", (a[0], -11.3, a[1]), (b[0], -11.3, b[1]), .28, wood, 4)
L.box("scrawl_mark", (-1.6, -11.6, 6.0), (.15, .05, 3.0), conc, collide=False, bevel=0)  # scavenger tally marks next to the door
for i in range(4): L.box(f"tally_{i}", (-1.9 + i * .3, -11.58, 5.0), (.08, .04, 1.6), conc, collide=False, bevel=0)
ang = math.radians(103)
dc = Vector((6.0 + math.cos(ang) * 2.75, -10.2 + math.sin(ang) * 2.75, 4.0))
dr = L.box("front_door", dc, (5.5, .35, 7.7), trimm, yaw=103, collide=False, bevel=.04); dr.rotation_euler.x = math.radians(5)
L.door("front_door", (2, -10.8, 3.75), 3.2, 8, yaw=0, leads_to="street")
L.spawn((3, -7.5, 0), yaw=180)
L.box("door_threshold", (3, -10.8, .1), (6, 1.5, .3), conc, collide=False, bevel=.04)

# ------------------------------------------------------------------ weathering decals
G_S = [(0, 6)]; G_N = []
for f, z0 in ((1, 0), (2, Z2)):
    strip_wall(f"mS{f}", (XL + .8, -10), (XR - .8, -10), 1, z0, 3.0, moss_s, gaps=[(0, 6)] if f == 1 else [], off=.14)
    strip_wall(f"mN{f}", (XL + .8, 12), (XR - .8, 12), -1, z0, 3.0, moss_s, off=.14)
    strip_wall(f"mW{f}", (-13, -10), (-13, 12), -1, z0, 3.0, moss_s, off=.14)
    strip_wall(f"mE{f}", (13, -10), (13, 12), 1, z0, 3.0, moss_s, off=.14)
    strip_wall(f"sN{f}", (XL + .8, 12), (XR - .8, 12), -1, z0 + 5.5, 5.5, stain_s, gaps=[(-7, -2), (.5, 5.5)] if f == 1 else [(-5, -1), (.5, 5.5)], off=.08)
    strip_wall(f"sS{f}", (XL + .8, -10), (XR - .8, -10), 1, z0 + 5.5, 5.5, stain_s, gaps=[(-10.25, -3.75), (0, 6)] if f == 1 else [(-9.5, -4.5), (.5, 5.5)], off=.08)
    strip_wall(f"sW{f}", (-13, -10), (-13, 12), -1, z0 + 5.5, 5.5, stain_s, gaps=[] if f == 1 else [(-7.5, -2.5)], off=.08)
# exterior moss + stains (siding)
strip_wall("xmS", (-14.5, -11.5), (14.5, -11.5), -1, GZ + .1, 2.4, moss_s, gaps=[(-3.6, 9.6)], off=.1)
strip_wall("xmN", (-14.5, 13.5), (14.5, 13.5), 1, GZ + .1, 2.4, moss_s, off=.1)
strip_wall("xmW", (-14.5, -10.8), (-14.5, 12.8), 1, GZ + .1, 2.4, moss_s, off=.1)
strip_wall("xmE", (14.5, -10.8), (14.5, 12.8), -1, GZ + .1, 2.4, moss_s, off=.1)
strip_wall("xsS", (-14.5, -11.5), (14.5, -11.5), -1, 17.0, 7.0, stain_s, gaps=[(-9.5, -4.5), (0.5, 5.5)], off=.09)
strip_wall("xsN", (-14.5, 13.5), (14.5, 13.5), 1, 17.0, 7.0, stain_s, gaps=[(-5, -1), (.5, 5.5)], off=.09)
strip_wall("xsW", (-14.5, -10.8), (-14.5, 12.8), 1, 14.0, 10.0, stain_s, gaps=[(-7.5, -2.5)], off=.09)
# floor soft decals: grime, leaves, moss under the roof hole, standing water
for i, (x, y, w, d_, yw, z) in enumerate([(-8, -3, 8, 6, 20, 0), (3, -4, 7, 5, -10, 0), (-7, 8, 8, 6, 40, 0), (4, 6, 6, 5, 80, 0),
                                            (-6, -4, 8, 6, 10, Z2), (3, 0, 7, 8, 50, Z2), (-6, 6, 9, 8, 0, Z2), (-6, 6, 12, 10, 30, Z2)]):
    L.floor_decal(f"grime_{i}", (x, y, z), (w, d_), grime, z=z + .025 + i * .0004, yaw=yw)
L.floor_decal("leaves_door", (3, -8, 0), (7, 4), leaves, z=.035, yaw=-15)
for i, (x, y, w, d_, yw, z) in enumerate([(-6.8, 9.2, 4.0, 2.6, 10, Z2), (-3.3, 2.4, 2.4, 1.8, -20, Z2), (-6.9, 5.4, 4.2, 3.4, 20, 0),
                                            (-5.2, 7.0, 4.0, 2.4, 70, 0),     # drip-through puddle below (kitchen)
                                            (-10, -3.8, 4, 2.5, 0, 0), (2, -7, 4.5, 2.6, 20, 0), (2.5, 9, 3.5, 2.2, 5, 0), (11, 10.5, 3, 2, 0, 0),
                                            (3.5, -6, 4.0, 2.4, 0, Z2), (-10, -8, 3, 2, 10, Z2)]):
    L.puddle(f"puddle_{i}", (x, y, z), (w, d_), yaw=yw, z=z + .06 + i * .0005)
decal_ceiling("stain_c1", (-6, 6.5), (10, 8), grime, 10.78)
decal_ceiling("stain_c2", (-4, -3), (7, 6), grime, 10.77, yaw=40)
decal_ceiling("stain_c3", (4, 3), (6, 8), grime, 10.77, yaw=-20)
# yard
for i, (x, y, w, d_, yw) in enumerate([(-4, -17, 9, 6, 10), (12, -16, 8, 5, 60), (-16, -3, 6, 10, 90), (16, 6, 6, 9, 20), (-4, 16, 12, 5, 0), (-17, 12, 5, 5, 30)]):
    L.floor_decal(f"yard_moss_{i}", (x, y, GZ), (w, d_), moss_p, z=GZ + .03 + i * .0005, yaw=yw)
for i, (x, y, w, d_, yw) in enumerate([(2, -19, 8, 3, 0), (8, 16.5, 8, 4, 15), (-12, -14, 5, 4, 70)]):
    L.floor_decal(f"yard_leaves_{i}", (x, y, GZ), (w, d_), leaves, z=GZ + .035 + i * .0005, yaw=yw)

# ------------------------------------------------------------------ props: living room (F1)
P("sofa_02", (-6.2, -5.5, 0), yaw=270, collide=True, grime=.5, dark=.7)
P("WoodenTable_01", (-9.8, -5.5, 0), yaw=90, collide=True, grime=.4)
P("vintage_oil_lamp", (-9.8, -5.0, 1.8), yaw=0, budget=1000)
L.light("lamp_living", (-9.8, -5.0, 2.8), power=2600, radius=.3)
P("modern_wooden_cabinet", (-12.1, -5.5, 0), yaw=90, collide=True, scale=(1, 1, 1.0), grime=.6, dark=.62)
P("television_02", (-12.1, -5.0, 2.3), yaw=90, scale=(1.5, 1.5, 1.5), grime=.5)
P("wooden_bookshelf_worn", (-10, -.35, 0), yaw=0, collide=True, grime=.5)
P("potted_plant_01", (-12.2, -9.2, 0), yaw=20, keep=["pot", "stem"], desat=.7, dark=.5, budget=1000)
P("potted_plant_02", (-2.6, -9.3, 0), yaw=70, keep=["pot", "dirt"], desat=.7, dark=.5, budget=1200)
L.rubble("liv_litter", (-4, -8.6, 0), 2.0, 6, debris, seed=91, smin=.2, smax=.6)
# kitchen
P("modern_wooden_cabinet", (-12.0, 6.0, 0), yaw=90, collide=True, scale=(1, 1, 1.32), grime=.6, dark=.62)
P("modern_wooden_cabinet", (-4.5, 11.1, 0), yaw=0, collide=True, scale=(.75, 1, 1.32), grime=.6, dark=.62)
P("electric_stove", (-9.0, 11.0, 0), yaw=0, collide=True, grime=.6, budget=2500)
L.box("worktop_W", (-12.0, 6.0, 3.1), (2.0, 8.1, .26), trimm, collide=False, bevel=.03)
L.box("worktop_N", (-4.55, 11.1, 3.1), (6.2, 2.0, .26), trimm, collide=False, bevel=.03)
L.box("sink_basin", (-4.5, 11.0, 3.2), (2.4, 1.4, .1), conc, collide=False, bevel=0)      # sink = procedural, hero candidate
P("painted_wooden_cabinet", (-12.1, 4.2, 6.2), yaw=90, budget=1000, grime=.6)
P("painted_wooden_cabinet", (-12.1, 8.0, 6.2), yaw=90, budget=1000, grime=.6, tilt=(0, 3))
P("vintage_microwave", (-3.0, 11.0, 3.23), yaw=-8, budget=1000, grime=.5)
P("vintage_electric_kettle", (-9.0, 10.8, 2.9), yaw=40, budget=1000, grime=.5)
#P("potted_plant_02", (-12.2, 10.7, 0), yaw=10, keep=["pot", "dirt"], desat=.7, dark=.5, budget=1200)
L.rubble("kit_litter", (-8, 4.5, 0), 2.2, 8, debris, seed=92, smin=.2, smax=.7)
# dining + hall
P("dining_table", (3.0, 7.5, 0), yaw=90, collide=True, grime=.5, budget=2500)
for i, (x, y, yw, tl) in enumerate([(.4, 5.6, 90, (0, 0)), (.4, 9.4, 90, (0, 0)), (5.8, 5.6, 270, (0, 0)), (5.9, 9.8, 250, (88, 0))]):
    P("dining_chair_02", (x, y, 0 if not tl[0] else .5), yaw=yw, tilt=tl, collide=(not tl[0]), grime=.5, budget=900)
P("vintage_cabinet_01", (4.3, 10.7, 0), yaw=0, collide=True, grime=.6, budget=2500)
P("painted_wooden_cabinet", (.4, -1.2, 0), yaw=90, collide=True, grime=.6, budget=1000)
P("potted_plant_01", (.5, -1.2, 3.9), yaw=0, keep=["pot", "stem"], desat=.7, dark=.5, budget=1000)
L.rubble("hall_litter", (4, -3, 0), 2.4, 8, debris, seed=93, smin=.2, smax=.7)
L.rubble("under_stair", (9.5, 9.5, 0), 2.0, 8, debris, seed=94, smin=.2, smax=.6)

# ------------------------------------------------------------------ props: F2
P("old_bed_frame", (-11.3, -5.2, Z2), yaw=0, collide=True, grime=.6, dark=.65, budget=2200)
P("painted_wooden_nightstand", (-12.0, -9.0, Z2), yaw=90, collide=True, budget=1000, grime=.5)
P("painted_wooden_nightstand", (-12.0, -1.4, Z2), yaw=90, collide=True, budget=1000, grime=.5)
P("vintage_oil_lamp", (-12.0, -1.4, Z2 + 2.1), yaw=0, budget=1000)
L.light("lamp_bed1", (-12.0, -1.4, Z2 + 3.1), power=2200, radius=.3)
P("painted_wooden_cabinet", (-3.0, -9.0, Z2), yaw=180, collide=True, grime=.6, budget=1000)
P("vintage_day_bed", (-9.6, 10.6, Z2), yaw=180, collide=True, grime=.7, dark=.6, wet=.2, budget=2200)
P("vintage_cabinet_01", (-11.9, 5.5, Z2), yaw=90, collide=True, grime=.6, budget=2500)
P("painted_wooden_nightstand", (-4.5, 10.8, Z2), yaw=180, tilt=(0, 0), budget=1000, grime=.6)
P("potted_plant_02", (3.5, -9.2, Z2), yaw=0, keep=["pot", "dirt"], desat=.7, dark=.5, budget=1200)
P("dining_chair_02", (4.0, 3.5, Z2), yaw=150, collide=True, grime=.6, budget=900)
L.rubble("hole_pile", (-7.0, 5.4, 0), 3.4, 46, debris, seed=60, smin=.4, smax=1.8)
L.rubble("hole_pile2", (-7.0, 5.4, .9), 2.2, 20, debris, seed=61, smin=.4, smax=1.3)
L.rubble("hole_lip", (-7.0, 8.4, Z2), 1.6, 10, debris, seed=63, smin=.2, smax=.6)
L.rubble("hole_spill", (-6.0, 3.0, Z2), 1.8, 10, debris, seed=62, smin=.2, smax=.6)
for i, (x, y, yw, rx, ry) in enumerate([(-11, 5.0, 20, .3, .2), (-3.6, 8.2, -30, -.25, .3), (-7.2, 9.4, 70, .2, -.3)]):
    L.box(f"roof_chunk_{i}", (x, y, Z2 + .9 + i * .2), (2.8, 2.0, .35), roofm, yaw=yw, collide=False, bevel=.05).rotation_euler.x = rx
# vines: through the roof hole and in the windows, outside on the facade
for i, (x, y, z, ln) in enumerate([(-9.2, 5.0, ZC, 10.5), (-5.2, 7.2, ZC, 9.0), (-7.5, 8.3, ZC + .5, 11.0), (-6.1, 4.0, ZC, 8.0)]):
    L.vine(f"vine_hole{i}", (x, y, z), ln, leaf, stem, seed=10 + i, sway=1.2, leaves=int(ln * 7))
for i, (x, y, z, ln) in enumerate([(-11.5, -11.9, 21.5, 20), (-5.5, -11.9, 21.5, 12), (9.5, -11.9, 21.5, 15), (13.8, -6, 21.5, 16), (-14.9, 0, 21.5, 18),
                                    (-14.9, 8, 21.5, 14), (-1.5, 13.9, 21.5, 15), (8, 13.9, 21.5, 20)]):
    L.vine(f"vine_ext{i}", (x, y, z), ln, leaf, stem, seed=30 + i, sway=.9, leaves=int(ln * 8), leaf_size=.9)
for i, (x, y, z, ln) in enumerate([(-9.5, -10.4, Z2 + 8.5, 5.5), (-4.6, -10.4, Z2 + 8.3, 6.0), (-10.4, 12.4, 7.8, 5.2)]):
    L.vine(f"vine_win{i}", (x, y + (0.2 if y < 0 else -0.2), z), ln, leaf, stem, seed=50 + i, sway=.6, leaves=int(ln * 8))
# yard overgrowth
for i, (x, y, s) in enumerate([(-10, -14, .9), (-1.5, -13.9, 1.0), (10.5, -12.5, .9), (15, -4, 1.1), (-15, 5, 1.0), (-15.2, -8, .9), (6, 15, 1.0), (-8, 15, .9), (14.8, 11, 1.0), (12, -17, .8), (-6, -17, .9)]):
    P("fern_02", (x, y, GZ), yaw=i * 70, scale=s * 1.5, keep=["fern_02_b", "fern_02_c"], budget=500, wet=.2)
for i, (x, y) in enumerate([(-12, -13), (11, -13.5), (15.5, 0), (-15.5, 10), (0, 15.8), (-15.5, -3), (15, -9)]):
    P("weed_plant_02", (x, y, GZ), yaw=i * 50, scale=1.3, budget=700)
for x, y in [(-9, -13), (7, -17), (-14.5, -6), (14.8, 2), (3, 15.5)]:
    L.rubble(f"yard_lit_{x}", (x, y, GZ), 1.8, 5, debris, seed=int(abs(x)) + 100, smin=.2, smax=.6)


# ---- wedged into the slum: neighbour shell masses either side, tin awnings bridging the gaps, jettied upper room over the street
for sx in (-1, 1):
    aw = L.box(f"awning_{sx}", (sx * 15.6, 1, 19.0), (2.4, 16, .22), tin if sx < 0 else tin2, collide=False, bevel=0); aw.rotation_euler.y = math.radians(sx * 11)
    L.box(f"awning2_{sx}", (sx * 15.6, 4, 9.5), (2.2, 9, .22), tin2 if sx < 0 else tin, collide=False, bevel=0).rotation_euler.y = math.radians(-sx * 7)
    cyl(f"awn_leg_{sx}", (sx * 16.6, -4, GZ), (sx * 16.6, -4, 19.0), .15, rebar, 6)
jet = L.box("jetty", (-7, -13.0, 17.0), (7.4, 3.0, 8.6), tin, collide=False, bevel=.06)
L.box("jetty_slit", (-7, -14.55, 17.5), (4.0, .12, 1.6), cable, collide=False, bevel=0)
L.box("jetty_roof", (-7, -13.0, 21.5), (8.4, 3.8, .2), tin2, collide=False, bevel=0).rotation_euler.x = .1
for k, xx in enumerate((-10.5, -3.5)):
    cyl(f"jetty_post_{k}", (xx, -14.3, GZ), (xx, -14.3, 12.8), .3, rebar, 6)
    cyl(f"jetty_brace_{k}", (xx, -14.3, 6), (xx, -11.5, 12.8), .12, rebar, 6)
L.strip("jetty_streak", (-10.7, -14.6), (-3.3, -14.6), 9.0, 4.0, rust_s, off=.05, side=-1)

# ---- exposed conduit, cable bundles, bedroll, barricade junk
def run(name, pts, r, m):
    for i in range(len(pts) - 1): cyl(f"{name}_{i}", pts[i], pts[i + 1], r, m, 6)
for fl, z0 in ((1, 0), (2, Z2)):
    for j, off in enumerate((0, .35, .7, 1.05)):          # four parallel conduits along the S wall, dropping at the door
        run(f"cond_S{fl}_{j}", [(-12.8, -9.7 - 0, z0 + 9.3 - off * .6), (-1.5, -9.7, z0 + 9.3 - off * .6), (-1.2, -9.7, z0 + 9.3 - off * .6)], .13, cable)
    run(f"cond_E{fl}", [(12.7, -9.6, z0 + 9.6), (12.7, 11.6, z0 + 9.6)], .22, tin2)
    run(f"cond_N{fl}", [(-12.8, 11.7, z0 + 8.6), (-.7, 11.7, z0 + 8.6)], .22, tin2)
def tangle(name, a, b, n, sag, seedv):
    rr = random.Random(seedv)
    for k in range(n):
        pts = [Vector(a).lerp(Vector(b), t) + Vector((rr.uniform(-.5, .5) * t * (1 - t) * 4, rr.uniform(-.5, .5) * t * (1 - t) * 4, -sag * math.sin(t * math.pi))) for t in (0, .25, .5, .75, 1)]
        run(f"{name}_{k}", pts, .09, cable)
tangle("tang_a", (-12.5, -9.5, 10.3), (-1.8, -3.0, 9.6), 5, 2.4, 1)
tangle("tang_b", (1.5, -9.5, 10.3), (6.5, 8.0, 10.2), 4, 2.0, 2)
tangle("tang_c", (-12.5, 11.5, 22.2), (-2, 6.5, 21.8), 5, 2.5, 3)
tangle("tang_d", (0, -9.4, 22.3), (6.5, 9.0, 22.0), 4, 2.0, 4)
tangle("tang_e", (-3.0, -9.5, 4), (-3.0, -3.0, 10.5), 4, 1.2, 5)
# roots through the ceilings / walls
for i, (x, y, z, l_) in enumerate([(-7.5, 5.0, ZC, 9.5), (-3.0, -6.0, 10.9, 6.5), (7.0, 9.0, 10.9, 5.5), (-11.5, 0, 10.9, 6.0)]):
    L.vine(f"root_{i}", (x, y, z), l_, leaf, stem, seed=70 + i, sway=.7, leaves=6)
# bedroll + scavenger camp in the living room, boarded window
L.box("bedroll_mat", (-3.2, -8.6, .15), (5.2, 2.2, .3), wp_hall, yaw=15, collide=False, bevel=.12)
cyl("bedroll_roll", (-5.6, -9.3, .55), (-5.3, -7.7, .55), .55, trimm, 12)
cyl("bedroll_can", (-1.8, -7.4, .1), (-1.8, -7.4, .9), .35, tin2, 10)
for i in range(3): L.box(f"board_win_{i}", (-7 + (i - 1) * 2.1, -9.7, 5.4 + i * .35), (2.2, .2, .7), wood, collide=False, bevel=.03).rotation_euler.y = .05 * (i - 1)
L.box("tarp", (-12.0, 1.0, 9.8), (3.0, 4.0, .08), tin, collide=False, bevel=0).rotation_euler.x = .3
L.note("Front doorway barricaded: gap x 0..3.2 left open (3.2 wide, intentional); stoop stair 2 risers .6 with a broken step, ramp collider.")
L.note("Flat slab roof capped by collider; cave-in + collapsed F2 floor section at x[-9.2,-4.8] y[3.3,7.6] (real hole in slab, rubble pile below). F2 stair well rail at x=7 has a collider. Annex, AC, tank, sign are visual only.")
L.note("Ground floor y[-10,12], stair x[7,13] climbs +y from y=-9.8 to landing y=7.8 at z=12 (n=12, tread 1.6).")


# ------------------------------------------------------------------ canyon: facade-kit tenements either side (render-only, they belong to the neighbouring plots)
snapN = set(sc.objects)
cm = [L.mat("dh_nb_panels", "concrete_panels", over="dirty_concrete", over_amt=.25, seed=9, desat=.6, dark=.38, wet=.8, tint=(.9, .97, .93)),
      L.mat("dh_nb_precast", "precast_concrete_wall", over="concrete_moss", over_amt=.15, seed=19, desat=.6, dark=.33, wet=.9),
      L.mat("dh_nb_plate", "metal_plate", seed=29, desat=.6, dark=.42, metal=.5, wet=.5)]
NL = F.tenement("NL", -48, -16, -8, 26, 5, mat_wall=cm[0], seed=41, street_sides=("S", "E"))
NR = F.tenement("NR", 16, 48, -4, 28, 6, mat_wall=cm[1], seed=42, street_sides=("S", "W"))
NF = F.tenement("NF", -48, 48, 26, 52, 6, mat_wall=cm[2], seed=43, street_sides=("S",))
for w_, side_, fl_ in ((NL, "E", (2, 4)), (NR, "W", (2, 5))):
    f_ = w_.frames[side_]; mid_ = (f_.u0 + f_.u1) / 2
    F.fire_escape("FE_" + w_.name, f_, (mid_ - 7, mid_ + 5), fl_, wins=w_, seed=3)
for w_ in (NL, NR, NF):
    F.balconies("Bal_" + w_.name, w_, density=.2, seed=sum(map(ord, w_.name)) % 97)
    F.ac_units(w_, .3, seed=sum(map(ord, w_.name)) % 77, name="AC_" + w_.name)
    x0_, x1_, y0_, y1_ = w_.bbox; F.roof_clutter("Roof_" + w_.name, x0_, x1_, y0_, y1_, w_.roof_z, seed=sum(map(ord, w_.name)) % 55, density=1.6)
la_ = [(-15.8, y_, z_) for y_, z_ in ((-5, 34), (0, 48), (6, 40), (12, 56), (18, 44), (-2, 30))]
lb_ = [(15.8, y_, z_) for y_, z_ in ((-1, 36), (4, 50), (9, 42), (14, 58), (20, 46), (1, 31))]
F.cables(la_, lb_, sag=3.5, count=12, name="cross", seed=1)
F.cables([(-15.8, -7.5, 44), (-15.8, 8, 52)], [(15.8, -3.5, 40), (15.8, 12, 56)], sag=4, count=6, name="cross2", seed=5)
F.pole("PoleS", (-19, -15, GZ), 34, yaw=0, cable_a=None)
F.cables([(-19, -15, 33)], [(-15.8, -5, 34)], sag=3, count=4, name="drop_l", seed=6)
# practical lights: blade signs with glyphs, a lantern at the barricaded door, warm window glow from the house lamps
F.blade_sign("nl", (-16, 2, 26), height=11, glyph_seed=44, normal=(1, 0, 0), light=250, strength=1.2)
F.blade_sign("nr", (16, 8, 30), height=9, glyph_seed=45, normal=(-1, 0, 0), light=250, strength=1.2)
F.blade_sign("house", (-12.0, -11.5, 16.5), height=11, glyph_seed=46, normal=(0, -1, 0), light=250, strength=1.2)
F.lantern("door", (-1.4, -12.4, 9.0), r=.8, light=120, strength=.9)
for o in set(sc.objects) - snapN:
    if o.type == "MESH" and not o.name.startswith(("Blade_house", "Lantern_door", "modular_electricity", "PoleS")): o["render_only"] = True

# ------------------------------------------------------------------ finalize + tag objects per floor for the per-floor top-down
L.finalize()
sc.update_tag(); bpy.context.view_layer.update()
allobs = set(sc.objects)

if "--norender" not in sys.argv:
    kw = dict(samples=24, res=(960, 540)) if FAST else dict(samples=32, res=(1280, 720))
    for nm, loc, rot, sz, en in (("smog_hole", (HX, HY, 34.0), (0, 0, 0), 7, 3000), ("smog_hole_f1", (HX, HY, 18.0), (0, 0, 0), 5, 1500)):
        L.smog_light(nm, loc, size=sz, power=en)
    # soft smog fill outside each front/back window: render-only big area lights aimed into the house
    def fill(nm, loc, aim, size, en):
        a_ = bpy.data.lights.new(nm, "AREA"); a_.shape = "RECTANGLE"; a_.size = a_.size_y = size; a_.energy = en; a_.color = (.62, .78, .86)
        ob = L._link(bpy.data.objects.new(nm, a_)); ob.location = loc; ob["render_only"] = True; ob.visible_camera = False
        ob.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    fill("fill_S1", (-7, -30, 6), (-7, -8, 4), 9, 9000); fill("fill_N1", (-4.5, 30, 6), (-4.5, 8, 4), 9, 7000)
    fill("fill_S2", (-7, -30, 18), (-7, -8, 16), 9, 8000); fill("fill_N2", (-3, 30, 18), (-3, 8, 16), 9, 6000)
    fill("fill_E1", (30, 9, 6), (8, 6, 4), 9, 5000); fill("fill_hall", (3, -30, 6), (3, -6, 4), 9, 7000)
    for k_, (x_, y_, z_, sz_, en_) in enumerate([(-7, -5, 10.3, 9, 900), (-7, 6.5, 10.3, 9, 1500), (3, 0, 10.3, 9, 900), (3, 8, 10.3, 7, 700), (-7, -5, 22.3, 9, 900), (3, 0, 22.3, 9, 900), (-7, 6.5, 22.3, 9, 1000)]):
        L.smog_light(f"fill_in_{k_}", (x_, y_, z_), size=sz_, power=en_)
    F.fog((0, 6, 30), (200, 160, 120), density=.0015)
    only = [a.split("=")[1].split(",") for a in sys.argv if a.startswith("--only=")]
    only = only[0] if only else ["ext", "f1", "f2", "top"]
    _cf = [a.split("=")[1].split(",") for a in sys.argv if a.startswith("--cams=")]
    _r = L.render
    L.render = lambda room, cams, **k: _r(room, [c for c in cams if not _cf or c[0] in _cf[0]], **k)
    A = dict(ambient_strength=7.0, exposure=1.5)
    if "ext" in only:
        L.render(ID, cams=[("ext_front", (7, -40, 4.5), (-1, -6, 24)), ("ext_porch", (-2, -26, 4.5), (3, -12, 7.0)),
                           ("ext_back", (-14, -22, 4.5), (-30, 12, 22)), ("ext_roof", (14, -30, 40), (-6, 4, 26))], haze=None, ambient_strength=6.0, exposure=1.5, **kw)
    if "f1" in only:
        L.render(ID, cams=[("eye_living", (-2.8, -1.0, 4.5), (-12, -7.5, 3.4)), ("eye_hall", (3, -8.0, 4.5), (4, 6, 6.5)),
                           ("eye_kitchen", (-3.0, 2.8, 4.5), (-11.5, 10.5, 4.0)), ("eye_dining", (-.2, 3.2, 4.5), (5.5, 9.2, 3.6))],
                 avatar=(4.6, -.5), haze=None, **A, **kw)
    if "f2" in only:
        L.render(ID, cams=[("eye_stairtop", (10, 10.2, Z2 + 4.5), (3, -6, Z2 + 3.5)), ("eye_bed1", (-2.6, -4.6, Z2 + 4.5), (-12, -4.5, Z2 + 3.4)),
                           ("eye_hole", (-2.5, 10.2, Z2 + 4.5), (-7, 5.5, Z2 + 10))],
                 avatar=(2.0, 9.0, Z2), haze=None, **A, **kw)
    if "top" in only:
        import os
        def minz(o): return min((o.matrix_world @ Vector(c)).z for c in o.bound_box)
        for tag, zcut in (("F1", 10.5), ("F2", 22.5)):
            for o in sc.objects:
                o.pop("ceiling", None)
                if o.type == "MESH" and minz(o) >= zcut: o["ceiling"] = True
            L.render(ID, cams=[], top=(0, 1, 36), **A, **kw)
            os.replace(L.OUT / ID / f"{ID}_top.png", L.OUT / ID / f"{ID}_top_{tag}.png")
L.export(ID)
