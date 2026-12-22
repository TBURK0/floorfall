"""Room: FabHall_Ruin - derelict fabrication-plant machine hall, 64 x 44 studs, walls 24 high, pitched steel-truss roof
with two collapsed sections, mezzanine, overhead crane, half-open roller shutter.
Run: blender -b --factory-startup --python-exit-code 3 -P room_fabhall.py [-- --norender] [-- --fast]
"""
import sys, pathlib, math, random, json
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import bpy, bmesh
from mathutils import Vector, Matrix
import ilib as L

# ilib workaround: glTF materials without a colour texture (hanging_industrial_lamp glass) crash prop_mat -> reuse main colour map
_gm = L._gltf_maps
def _gm2(a):
    m = _gm(a); f = next((v["color"] for v in m.values() if v["color"]), None)
    for v in m.values():
        if not v["color"]: v["color"] = f
    return m
L._gltf_maps = _gm2

ROOM = "FabHall_Ruin"
X0, X1, Y0, Y1 = -32, 32, -22, 22      # interior extents
T = 1.6                                # wall thickness
EZ, RISE, HW = 24.0, 5.0, 22.0         # eave height, ridge rise, half span (y)
SL = math.atan(RISE / HW)              # roof pitch
LOW = 17.0                             # brick lower wall height
COLX = [-28 + 8 * k for k in range(8)] # column / truss grid (x)
rz = lambda t: EZ + (HW - abs(t)) * RISE / HW     # roof underside z at |y| = t
random.seed(7)
FAST = "--fast" in sys.argv

L.reset()
# ------------------------------------------------------------------ materials
floor = L.mat("fh_floor", "hangar_concrete_floor", over="garage_floor", over_amt=.12, wet=.4, tile=10, seed=3, desat=.5, dark=1.6, tint=(.93, 1.0, .92))
brick = L.mat("fh_brick", "red_brick", over="concrete_moss", over_amt=.3, wet=.3, seed=5, desat=.62, dark=.82, tint=(.92, 1.0, .92))
upper = L.mat("fh_upper", "factory_wall", over="concrete_moss", over_amt=.28, seed=8, desat=.5, dark=.8, tint=(.93, 1.0, .93))
conc = L.mat("fh_conc", "concrete_wall_008", over="dirty_concrete", over_amt=.4, seed=9, desat=.5, dark=.8)
steel = L.mat("fh_steel", "rusty_metal_02", seed=2, desat=.55, dark=.8, tint=(.93, 1.0, .92), metal=.3)
roofm = L.mat("fh_roof", "rusty_metal_sheet", over="rusty_metal_02", over_amt=.3, seed=4, desat=.55, dark=.78, tint=(.93, 1.0, .92), metal=.3)
grate = L.mat("fh_grate", "metal_grate_rusty", seed=6, dark=.65, metal=.3)
shut = L.mat("fh_shutter", "rusty_metal_shutter", seed=7, desat=.5, dark=.62, metal=.3)
debris = L.mat("fh_debris", "concrete_debris", over="rubble", over_amt=.5, seed=4, dark=.7)
moss_strip = L.decal_mat("fh_moss_strip", "concrete_moss", seed=11, fade="bottom", amt=.55)
stain_strip = L.decal_mat("fh_stain_strip", "dirty_concrete", seed=12, fade="top", amt=.4, dark=.32)
leaf = L.ivy_mat()
stem = L.prop_mat("weed_plant_02", "weed_plant_02", L._gltf_maps("weed_plant_02")["weed_plant_02"], desat=.4, dark=.6)


# ------------------------------------------------------------------ soft floor decals (ilib blob decals fill their quad -> hard edges)
def soft_decal(name, base, seed, dark=.7, cover=.5, rough_mul=1.0, strength=1.0, desat=.3):
    if name in L._mats: return L._mats[name]
    alb, rough, nor = L._texset(base)
    n = L.noise(seed, 5) * .65 + L.noise(seed + 3, 22) * .35
    yy, xx = np.mgrid[-1:1:L.TEX * 1j, -1:1:L.TEX * 1j].astype(np.float32)
    r = np.sqrt(xx ** 2 + yy ** 2) + (L.noise(seed + 9, 4) - .5) * .7
    a = L._ss(1.0, .35, r) * L._ss(.28, .58, n + (cover - .5)) * strength
    rgba = np.concatenate([L.grade(alb, desat, dark), a[..., None].astype(np.float32)], 2)
    pa, ia = L._save(rgba, f"{name}_albedo")
    pr, ir = L._save(np.repeat((rough * rough_mul)[..., None], 3, 2), f"{name}_roughness", True)
    pn, inn = L._save(nor, f"{name}_normal", True)
    M = L._material(name, ia, ir, inn, alpha=True)
    M["maps"] = json.dumps({"color": str(pa.relative_to(L.OUT)), "roughness": str(pr.relative_to(L.OUT)), "normal": str(pn.relative_to(L.OUT))})
    M["alpha"] = True; L._mats[name] = M
    return M

mossf = soft_decal("fh_mossfloor", "concrete_moss", 17, dark=.7, cover=.5)
oil = soft_decal("fh_oil", "dirty_concrete", 19, dark=.14, cover=.55, rough_mul=.45)
grime = soft_decal("fh_grime", "dirty_concrete", 23, dark=.3, cover=.4, strength=.75)
leaves = soft_decal("fh_leaves", "dry_decay_leaves", 13, dark=.8, cover=.45)

# ------------------------------------------------------------------ helpers
def B(name, c, s, m, yaw=0.0, col=False, bev=0, ceil=False, rot=None):
    ob = L.box(name, c, s, m, yaw, col, bev)
    if rot is not None: ob.rotation_euler = rot
    if ceil: ob["ceiling"] = True
    return ob


def beam(name, p0, p1, w, h, m, roll=0.0, ceil=True):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    ob = L.box(name, (p0 + p1) / 2, (d.length, w, h), m, collide=False, bevel=0)
    R = d.to_track_quat("X", "Z").to_matrix()
    if roll: R = R @ Matrix.Rotation(roll, 3, "X")
    ob.rotation_euler = R.to_euler()
    if ceil: ob["ceiling"] = True
    return ob


def cyl(name, p0, p1, r, m, seg=12, ceil=False):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=r, depth=d.length, location=(p0 + p1) / 2)
    ob = bpy.context.active_object; ob.name = name
    ob.rotation_euler = d.to_track_quat("Z", "X" if abs(d.y) > abs(d.x) else "Y").to_euler()
    ob.data.materials.append(m); L.STATE["boxuv"].add(ob.name)
    if ceil: ob["ceiling"] = True
    return ob


def wall_strips(a, b, side, z0, h, m, gaps=(), tag="s"):
    """decal strips along a wall face, skipping gaps (door openings) given as (s0, s1) distances from a"""
    a, b = Vector(a), Vector(b); u = (b - a).normalized(); Lw = (b - a).length; x = 0.0; i = 0
    for g0, g1 in sorted(gaps) + [(Lw, Lw)]:
        if g0 - x > 1: L.strip(f"{tag}_{i}", a + u * x, a + u * g0, z0, h, m, side=side)
        x = g1; i += 1


def column(x, y, name):
    h = 22.9; s = 1 if y > 0 else -1
    for k, (dy, sy) in enumerate([(-.4, .2), (.4, .2)]):
        B(f"{name}_fl{k}", (x, y + dy, h / 2), (1.3, sy, h), steel, ceil=True)
    B(f"{name}_web", (x, y, h / 2), (.24, .7, h), steel, ceil=True)
    B(f"{name}_base", (x, y, .2), (2.0, 1.7, .4), steel)
    B(f"{name}_cap", (x, y, h + .15), (1.7, 1.5, .3), steel, ceil=True)
    L.collider(name, (x, y, h / 2), (1.3, 1.0, h))


def frame(x, brk=None):
    """roof truss in the YZ plane at x. brk=(side, cut): that half is collapsed inside |y|<cut."""
    ch = EZ - .7
    for s in (-1, 1):
        cut = brk[1] if (brk and brk[0] == s) else 0.0
        a = (x, s * 22.4, rz(22.4) - .35); b = (x, s * max(cut, 0), rz(cut) - .35)
        beam(f"raf_{x}_{s}", a, b, .5, .7, steel)
        if not cut:
            continue
        # collapsed: chord stub + bent bit dangling from it
        beam(f"chordstub_{x}_{s}", (x, s * 21.8, ch), (x, s * (cut + 3), ch), .5, .7, steel)
        beam(f"chordbent_{x}_{s}", (x, s * (cut + 3), ch), (x, s * (cut - 1), ch - 5.5), .5, .7, steel, roll=.2)
    for s in (-1, 1):
        cut = brk[1] if (brk and brk[0] == s) else 0.0
        if not cut:
            beam(f"diagA_{x}_{s}", (x, s * 21.0, ch), (x, s * 11, rz(11) - .35), .35, .35, steel)
            beam(f"diagB_{x}_{s}", (x, s * 11, ch), (x, 0, rz(0) - .35), .35, .35, steel)
            beam(f"post_{x}_{s}", (x, s * 11, ch), (x, s * 11, rz(11) - .35), .35, .35, steel)
        elif cut < 11:
            beam(f"diagA_{x}_{s}", (x, s * 21.0, ch), (x, s * 11, rz(11) - .35), .35, .35, steel)
    if not brk:
        beam(f"chord_{x}", (x, -21.8, ch), (x, 21.8, ch), .5, .7, steel)
        beam(f"king_{x}", (x, 0, ch), (x, 0, rz(0) - .35), .35, .35, steel)
    else:
        s = -brk[0]; beam(f"chord_{x}", (x, s * 21.8, ch), (x, s * 2, ch), .5, .7, steel)


def sheet(name, cx, w, a, b, side, jit=True, phi=0.0):
    """roof sheet covering |y| from a (outer/eave) to b (inner/ridge). phi: extra hang-down angle about the inner edge."""
    th = SL + phi
    Ls = (a - b) / math.cos(SL)
    if phi:
        ymid = b + Ls / 2 * math.cos(th); zc = rz(b) + .22 - Ls / 2 * math.sin(th)
    else:
        ymid = (a + b) / 2; zc = rz(ymid) + .22
    jz = random.uniform(-.06, .06) if jit and not phi else 0
    ob = B(name, (cx, side * ymid, zc + jz), (w, Ls, .14), roofm, ceil=True)
    ob.rotation_euler = (-side * th + (random.uniform(-.01, .01) if jit else 0), random.uniform(-.012, .012) if jit else 0, 0)
    return ob


def gable(name, x, m):
    bm = bmesh.new(); pts = [(-22.0, EZ), (22.0, EZ), (0, EZ + RISE - .5)]
    f0 = [bm.verts.new((x - T / 2, y, z)) for y, z in pts]; f1 = [bm.verts.new((x + T / 2, y, z)) for y, z in pts]
    bm.faces.new(f0); bm.faces.new(f1[::-1])
    for i in range(3):
        j = (i + 1) % 3; bm.faces.new((f0[i], f0[j], f1[j], f1[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = L._link(bpy.data.objects.new(name, me)); me.materials.append(m); L.STATE["boxuv"].add(ob.name)
    ob["ceiling"] = True
    return ob


# ------------------------------------------------------------------ shell: floor + walls
B("floor", (0, 0, -.5), (X1 - X0 + 2 * T, Y1 - Y0 + 2 * T, 1), floor, col=True)

DOOR_X = -24.0
a_s, b_s = (X0 - T, Y0 - T / 2), (X1 + T, Y0 - T / 2)
a_n, b_n = (X0 - T, Y1 + T / 2), (X1 + T, Y1 + T / 2)
doff = DOOR_X - (X0 - T) - 2.5
L.wall("wall_S", a_s, b_s, LOW, T, brick, openings=[(doff, 5, 0, 8)], trim=conc)
L.wall("wall_N", a_n, b_n, LOW, T, brick)
westw = L.wall("wall_W", (X0 - T / 2, Y0), (X0 - T / 2, Y1), LOW, T, brick)
SH_W, SH_TOP = 11.5, 16.8
L.wall("wall_E", (X1 + T / 2, Y0), (X1 + T / 2, Y1), LOW, T, brick, openings=[(22 - SH_W / 2, SH_W, 0, SH_TOP)], trim=conc)
L.hole(westw[0], (X0 - T / 2, -8, 5.2), 3.0, seed=21)           # blast breach: visual only
WIN = [(cx, 6.0) for cx in range(-24, 25, 8)]
def win_ops(x_a):
    return [(cx - w / 2 - x_a, w, 1.3, 5.7) for cx, w in WIN]
L.wall("wall_S_up", a_s, b_s, 7, T, upper, openings=win_ops(X0 - T), z0=LOW, trim=conc, collide=False)
L.wall("wall_N_up", a_n, b_n, 7, T, upper, openings=win_ops(X0 - T), z0=LOW, trim=conc, collide=False)
L.wall("wall_W_up", (X0 - T / 2, Y0), (X0 - T / 2, Y1), 7, T, upper, openings=[(11 - 3, 6, 1.3, 5.7), (33 - 3, 6, 1.3, 5.7)], z0=LOW, trim=conc, collide=False)
L.wall("wall_E_up", (X1 + T / 2, Y0), (X1 + T / 2, Y1), 7, T, upper, openings=[(11 - 3, 6, 1.3, 5.7), (33 - 3, 6, 1.3, 5.7)], z0=LOW, trim=conc, collide=False)
# upper walls hold up the roof, so add wall colliders only at floor level (the lower wall) -> nothing to walk into above 17.
g_w = gable("gable_W", X0 - T / 2, upper); L.hole(g_w, (X0 - T / 2, 2, 26.6), 2.6, seed=33)
gable("gable_E", X1 + T / 2, upper)

# window mullions: bent / missing bars, no glass
for sgn, yc in ((-1, Y0 - T / 2), (1, Y1 + T / 2)):
    for i, (cx, w) in enumerate(WIN):
        z0, z1 = LOW + 1.3, LOW + 5.7
        B(f"mull_h_{sgn}_{i}", (cx, yc, (z0 + z1) / 2 + random.uniform(-.2, .3)), (w - .1, .28, .24), steel)
        for k, dx in enumerate((-1.0, 1.1)):
            if random.random() < .65:
                hh = random.uniform(2.0, z1 - z0 - .1); top = random.random() < .5
                B(f"mull_v_{sgn}_{i}_{k}", (cx + dx, yc, (z1 - hh / 2) if top else (z0 + hh / 2)), (.24, .28, hh), steel)
        B(f"sill_drip_{sgn}_{i}", (cx, yc - sgn * .05, z0 - .02), (w + 1.0, T + .2, .22), conc)

# columns (against the long walls), runway beams + corbels
for k, x in enumerate(COLX):
    for s in (-1, 1):
        column(x, s * 21.45, f"col_{k}_{s}")
RUN_Y, RUN_Z = 18.4, 20.0
for s in (-1, 1):
    B(f"runway_{s}", (0, s * RUN_Y, RUN_Z), (64, .9, 1.2), steel, ceil=True)
    B(f"rail_{s}", (0, s * RUN_Y, RUN_Z + .7), (64, .26, .24), steel, ceil=True)
    for k, x in enumerate(COLX):
        B(f"corbel_{s}_{k}", (x, s * 19.8, RUN_Z - .6), (.7, 3.2, .8), steel, ceil=True)

# ------------------------------------------------------------------ roof
for x in COLX:
    brk = None
    if x == -12: brk = (-1, 14.0)
    if x == 20: brk = (1, 3.5)
    frame(x, brk)
# purlins (per bay so collapsed bays can be left without them)
LINES = [22.2, 16.5, 11.0, 5.5]
nopurl = {(-1, 1, -20), (-1, 1, -12), (-1, 2, -20), (-1, 2, -12), (1, 1, 12), (1, 1, 20), (1, 2, 12), (1, 2, 20)}
for s in (-1, 1):
    for j, ya in enumerate(LINES):
        for k in range(8 + 1):
            xa, xb = (-32.8 if k == 0 else COLX[k - 1]), (32.8 if k == 8 else COLX[k])
            if k in (0, 8): xa, xb = (-32.8, COLX[0]) if k == 0 else (COLX[-1], 32.8)
            if (s, j, xa) in nopurl: continue
            z = rz(ya) + .02
            beam(f"purlin_{s}_{j}_{k}", (xa, s * ya, z), (xb, s * ya, z), .42, .5, steel, roll=-s * SL)
for s in (-1, 1):  # ridge beam
    beam(f"ridge_{s}", (-32.8, 0, rz(0) - .1), (32.8, 0, rz(0) - .1), .5, .5, steel)

SW = 66.8 / 16
cxs = [-33.4 + SW * (i + .5) for i in range(16)]
edges = [23.9, 16.5, 11.0, 5.5, 0.0]
hang = {(-1, 1, 3): .52, (-1, 1, 6): .85, (-1, 2, 5): 1.1, (1, 1, 11): .7, (1, 2, 13): 1.2, (1, 1, 13): .35}
omit = {(-1, 3, 14), (1, 0, 1), (-1, 0, 9), (1, 3, 2), (1, 0, 10)}
for s in (-1, 1):
    for j in range(4):
        for i, cx in enumerate(cxs):
            key = (s, j, i)
            inA = s == -1 and j in (1, 2) and 3 <= i <= 6
            inB = s == 1 and j in (1, 2) and 11 <= i <= 13
            if key in hang:
                sheet(f"sheet_h_{s}_{j}_{i}", cx, SW - .06, edges[j], edges[j + 1], s, phi=hang[key]); continue
            if inA or inB or key in omit: continue
            sheet(f"sheet_{s}_{j}_{i}", cx, SW - .06, edges[j], edges[j + 1], s)

# fallen roof debris on the floor (visual + low colliders)
def fallen_sheet(name, c, tx, ty, yaw, size=(SW - .06, 5.64)):
    yr = math.radians(yaw); ux, uy = -math.sin(yr), math.cos(yr)       # creased in two halves so it reads as crumpled
    for k, sg in enumerate((-1, 1)):
        cc = (c[0] + ux * sg * 1.35, c[1] + uy * sg * 1.35, c[2] + sg * .3 * (1 if tx > 0 else -1))
        B(f"{name}_{k}", cc, (size[0], size[1] / 2 - .05, .14), roofm, yaw=yaw, rot=(tx + sg * .22, ty, yr))
    L.collider(name, (c[0], c[1], 1.0), (size[0] * .85, size[1] * .85, 2.0), yaw)
fallen_sheet("fall_a1", (-12.0, -10.5, 1.5), .28, .10, 25)
fallen_sheet("fall_a2", (-7.8, -7.6, 1.0), -.20, .18, -40)
fallen_sheet("fall_a3", (-16.6, -8.0, 1.2), .15, -.25, 70)
fallen_sheet("fall_b1", (17.0, 9.2, 1.4), -.25, .12, -20)
fallen_sheet("fall_b2", (21.5, 11.5, 1.0), .22, -.2, 55)
beam("fall_raf_a", (-16.0, -15.5, .5), (-5.0, -4.5, 3.4), .5, .7, steel, ceil=False)
beam("fall_chord_a", (-13.0, -13.0, .6), (-21.5, -12.2, .5), .5, .7, steel, ceil=False)
beam("fall_raf_b", (13.0, 15.5, .5), (22.0, 6.0, 2.9), .5, .7, steel, ceil=False)
beam("fall_purlin_b", (14.0, 4.0, .4), (22.0, 3.0, .6), .42, .5, steel, ceil=False)
beam("fall_purlin_a1", (-4.0, -14.0, .4), (-10.0, -15.5, 1.6), .42, .5, steel, ceil=False)
for n, (p0, p1) in {"a": ((-17, -4.5, .3), (-16.2, 3.0, .6))}.items():
    beam(f"fall_purlin_a2", p0, p1, .42, .5, steel, ceil=False)
L.collider("fall_raf_a_col", (-10.5, -10.0, 1.2), (12.0, 1.0, 2.4), 45)

L.rubble("rubble_A", (-12, -9.5, 0), 5.8, 60, debris, seed=3, smin=.5, smax=2.0)
L.rubble("rubble_A2", (-11, -8.5, 0), 9.5, 22, debris, seed=9, smin=.2, smax=.7)
L.rubble("rubble_B", (18, 9.5, 0), 5.8, 50, debris, seed=5, smin=.5, smax=1.9)
L.rubble("rubble_B2", (18, 9, 0), 9.5, 20, debris, seed=13, smin=.2, smax=.7)
L.rubble("rubble_breach", (X0 + 2.0, -8, 0), 3.8, 26, debris, seed=17, smin=.3, smax=1.2)
for i, cx in enumerate((-16, -8, 8, 24)):
    L.rubble(f"rubble_win{i}", (cx, Y1 - 1.2 if i % 2 else Y0 + 1.2, 0), 2.2, 7, debris, seed=30 + i, smin=.2, smax=.6)

# vines hanging from the roof holes
for i, (x, y, l) in enumerate([(-19, -16.3, 11), (-16, -16.4, 13.5), (-12.5, -16.2, 9), (-8, -16.4, 12), (-5.5, -16.3, 8),
                               (-15.5, -5.7, 9), (-11, -5.5, 14), (-7, -5.6, 7.5), (14.5, 16.3, 10.5), (18, 16.4, 13.5), (22.5, 16.2, 9),
                               (14, 5.7, 8), (19.5, 5.6, 14), (24, 5.7, 10.5), (-3.2, -9.5, 6), (12.8, 10, 6.5)]):
    z0 = rz(y) - .1
    a, b = L.vine(f"vine_{i}", (x, y, z0), l, leaf, stem, seed=i + 3, leaves=int(l * 9), sway=1.5, leaf_size=1.0)
    a["ceiling"] = False

# ------------------------------------------------------------------ mezzanine along the north wall
MZ_Z, MY0, MY1, MX0, MX1 = 10.0, 15.0, 22.0, -29.0, 12.0
B("mezz_deck", ((MX0 + MX1) / 2, (MY0 + MY1) / 2, MZ_Z - .25), (MX1 - MX0, MY1 - MY0, .5), grate)
for yy in (MY0 + .3, MY1 - .3, 18.5):
    B(f"mezz_beam_{yy:.0f}", ((MX0 + MX1) / 2, yy, MZ_Z - .9), (MX1 - MX0, .5, .8), steel)
for x in range(-28, 13, 4):
    B(f"mezz_xbeam_{x}", (x, 18.5, MZ_Z - .75), (.4, MY1 - MY0, .5), steel)
for x in range(-28, 13, 8):
    B(f"mezz_post_{x}", (x, MY0 + .3, (MZ_Z - .5) / 2), (.7, .7, MZ_Z - .5), steel, col=True)
for x in range(-29, 13, 4):
    B(f"mezz_rpost_{x}", (x, MY0 + .15, MZ_Z + 1.75), (.25, .25, 3.5), steel)
for k, zz in enumerate((11.3, 12.7, 13.45)):
    B(f"mezz_rail_{k}", ((MX0 + MX1) / 2, MY0 + .15, zz), (MX1 - MX0, .2, .2), steel)
L.collider("mezz_rail_col", ((MX0 + MX1) / 2, MY0 + .15, MZ_Z + 2.0), (MX1 - MX0, .4, 4.0))
B("mezz_endrail", (MX0 + .15, 18.5, MZ_Z + 1.75), (.25, MY1 - MY0, 3.5), steel)
L.collider("mezz_end_col", (MX0 + .15, 18.5, MZ_Z + 2.0), (.4, MY1 - MY0, 4.0))
# stair: 9 steps down to the floor, rise 1.0, tread 1.8, clear width 5.95
RISE_S, TREAD = 1.0, 1.8
for i in range(9):
    top = 9 - i; x = MX1 + TREAD * i + TREAD / 2
    B(f"stair_{i}", (x, 18.5, top / 2), (TREAD, 7.0, top), steel)
    L.collider(f"stair_col_{i}", (x, 17.975, top / 2), (TREAD, 5.95, top))
xe = MX1 + TREAD * 9
beam("stair_rail_top", (MX1, 15.1, 13.2), (xe, 15.1, 4.2), .2, .2, steel, ceil=False)
beam("stair_rail_mid", (MX1, 15.1, 11.7), (xe, 15.1, 2.7), .2, .2, steel, ceil=False)
for i in range(0, 10, 2):
    x = MX1 + TREAD * i; ztop = 10 - i
    B(f"stair_rpost_{i}", (x, 15.1, ztop + 1.7), (.22, .22, 3.4), steel)
B("stair_stringer", ((MX1 + xe) / 2, 14.95, 5.0), (xe - MX1, .22, .3), steel, rot=(0, math.atan2(-10, xe - MX1) * -1, 0))

# ------------------------------------------------------------------ roller shutter (half open) + personnel door
SX = X1 + T / 2
SH_BOT = 8.4
curt = B("shutter_curtain", (SX, 0, (SH_BOT + SH_TOP + .4) / 2), (.5, SH_W - .4, SH_TOP + .4 - SH_BOT), shut)
for k in range(5):  # curled bottom slats
    B(f"shutter_lip{k}", (SX - .05, 0, SH_BOT + .1 + k * .05), (.7, SH_W - .3, .22), steel)
for s in (-1, 1):
    B(f"shutter_guide_{s}", (SX - .25, s * (SH_W / 2 - .1), SH_TOP / 2 + 1.5), (.5, .5, SH_TOP + .8), steel)
B("shutter_hood", (SX - .55, 0, SH_TOP - .3), (1.2, SH_W + .8, 1.2), steel)
# personnel door: leaf ajar, hung on the east jamb
dx0 = DOOR_X + 2.5
pd = B("personnel_door_leaf", (dx0 - 2.0, Y0 - T - 0.8, 3.7), (4.3, .22, 7.2), shut, yaw=200, rot=(0, math.radians(-4), math.radians(200)))  # hanging open outside
L.door("personnel_door", (DOOR_X, Y0 - T / 2, 3.75), 5, 7.5, yaw=0, leads_to="yard_south")
L.door("shutter_door", (SX, 0, SH_BOT / 2), SH_W, SH_BOT, yaw=90, leads_to="yard_east")
L.spawn((DOOR_X, Y0 + 3.5, 0), yaw=0)

# ------------------------------------------------------------------ overhead crane on the runway
cr = L.prop("overhead_crane", (2, 0, RUN_Z + .7 - 15.4), yaw=90, scale=.9, budget=6000, grime=.5)
cr["ceiling"] = True

# ------------------------------------------------------------------ machinery (procedural stamping presses + props)
def press(name, x, y, yaw):
    c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); n = [0]
    W = lambda dx, dy, z: (x + dx * c - dy * s_, y + dx * s_ + dy * c, z)
    def P(dx, dy, z, sx, sy, sz, m=steel):
        n[0] += 1; B(f"{name}_{n[0]}", W(dx, dy, z), (sx, sy, sz), m, yaw=yaw)
    P(0, 0, .5, 7.6, 5.6, 1.0); P(0, 0, 1.45, 5.4, 3.6, .9)
    for sx in (-3.1, 3.1):
        for sy in (-1.9, 1.9): P(sx, sy, 5.6, .8, .8, 9.2)
    P(0, 0, 11.1, 7.8, 4.6, 2.0); P(0, 0, 3.3, 4.2, 2.8, .9); P(-4.4, 1.3, 1.7, 1.8, 1.6, 3.4); P(5.1, -2.4, 2.3, 1.6, 1.2, 4.6, shut)
    cyl(f"{name}_ram", W(0, 0, 10.1), W(0, 0, 4.0), .9, steel, 12)
    cyl(f"{name}_fly", W(4.5, 0, 10.9), W(5.3, 0, 10.9), 2.2, steel, 18)
    cyl(f"{name}_hose", W(-4.4, 1.3, 3.4), W(-2.0, 0, 10.2), .2, steel, 8)
    L.collider(name, (x, y, 6.1), (8.0, 5.8, 12.2), yaw)
press("press1", 6, -15.2, 0)
press("press2", -3, 10.2, 180)

# pipe runs along both long walls (clear of columns)
cyl("pipe_S", (-18, -20.2, 14.0), (31, -20.2, 14.0), .45, steel, 12)
cyl("pipe_S_up", (31, -20.2, 14.0), (31, -20.2, 21.5), .45, steel, 12, ceil=True)
cyl("pipe_N", (-29, 20.5, 15.2), (31, 20.5, 15.2), .4, steel, 12)
cyl("pipe_N2", (-29, 19.6, 15.2), (31, 19.6, 15.2), .25, steel, 8)
for x in range(-24, 31, 8):
    B(f"pipe_br_{x}", (x, -20.6, 13.4), (.4, 1.0, .25), steel)
    B(f"pipe_brN_{x}", (x, 20.4, 14.5), (.4, 1.0, .25), steel)
L.prop("drill_press_01", (-28.4, -15.5, 0), yaw=90, scale=1.8, budget=2000, collide=True, grime=.5)
L.prop("old_drill_press", (-28.4, -9.5, 0), yaw=90, scale=1.7, budget=2200, collide=True)
L.prop("worn_metal_rack", (-28.6, -3.0, 0), yaw=90, budget=2000, collide=True)
L.prop("drill_press_01", (-28.4, 3.0, 0), yaw=90, scale=1.8, budget=2000, collide=True)
L.prop("old_drill_press", (-28.4, 9.5, 0), yaw=90, scale=1.7, budget=2200, collide=True)
L.prop("tool_cart", (-25.2, -5.5, 0), yaw=60, budget=2000, collide=True)
L.prop("metal_tool_chest", (-25.2, 6.0, 0), yaw=100, budget=1500, collide=True)

# island of racks / crates near the north-west
L.prop("worn_metal_rack", (-14.0, 7.0, 0), yaw=0, budget=2000, collide=True)
L.prop("worn_metal_rack", (-10.8, 7.0, 0), yaw=0, budget=2000, collide=True)
L.prop("wooden_crate_01", (-8.0, 8.5, 0), yaw=15, budget=1200, collide=True)
L.prop("wooden_crate_01", (-7.8, 8.4, 1.2), yaw=40, budget=1500)
L.prop("old_military_crate", (-16.5, 9.8, 0), yaw=95, scale=.7, budget=2000, collide=True)

# storage under the mezzanine
for x in (-24, -16, -8):
    L.prop("steel_frame_shelves_01", (x, 19.6, 0), yaw=0, scale=.1, budget=2000, collide=True)
L.prop("worn_metal_rack", (0.5, 19.7, 0), yaw=0, budget=2000, collide=True)
L.prop("industrial_storage_cart", (7.0, 18.0, 0), yaw=-10, budget=2000, collide=True)

# south strip
L.prop("industrial_storage_cart", (-2.0, -19.0, 0), yaw=170, budget=2000, collide=True)
L.prop("tool_cart", (13.0, -19.6, 0), yaw=200, budget=2000, collide=True)
L.prop("metal_tool_chest", (16.2, -20.0, 0), yaw=190, budget=1500, collide=True)
L.prop("metal_tool_chest", (16.0, -19.9, 2.2), yaw=185, budget=1500)
for i, x in enumerate((12.0, 17.5, 23.0)):
    L.prop("concrete_road_barrier", (x, -12.5 + (i == 2) * 1.4, 0), yaw=(i - 1) * 6, budget=1500, collide=True)
for i, (x, y, z, yw) in enumerate([(19.0, -18.5, 0, 10), (20.7, -18.3, 0, -15), (19.8, -18.4, .6, 30), (22.5, -18.6, 0, 80), (19.4, -17.6, 0, 5), (22.3, -17.4, 0, 100), (19.6, -18.0, 1.2, 55)]):
    L.prop("cement_bag", (x, y, z), yaw=yw, budget=500, collide=(z == 0 and i < 4))
# barrels
for i, (x, y, yw, tl) in enumerate([(27.5, -18.5, 0, 0), (29.5, -17.0, 40, 0), (28.0, -15.0, 0, 0), (26.0, -20.0, 0, 0)]):
    L.prop("Barrel_01", (x, y, 0), yaw=yw, budget=1200, collide=True, grime=.5)
L.prop("barrel_03", (30.0, -19.5, 0), yaw=10, budget=1200, collide=True)
L.prop("barrel_03", (27.0, -9.5, 0), yaw=70, budget=1200, collide=True)
L.prop("Barrel_01", (24.2, -4.8, 1.0), yaw=15, budget=1500, tilt=(90, 0))      # knocked over by the shutter
L.prop("barrel_03", (-30.0, -20.3, 0), yaw=0, budget=1200, collide=True)
L.prop("barrel_03", (-28.5, -20.0, 0), yaw=40, budget=1200, collide=True)
# tyres
L.prop("old_tyre", (-2.0, -19.9, .25), yaw=10, budget=1000, tilt=(90, 0))
L.prop("old_tyre", (-2.1, -19.9, .75), yaw=70, budget=1000, tilt=(90, 0))
L.prop("old_tyre", (4.5, -3.8, .25), yaw=25, budget=1000, tilt=(90, 0))
# east side near the shutter
L.prop("portable_generator", (28.5, -10.5, 0), yaw=-90, budget=3000, collide=True)
L.prop("industrial_storage_cart", (28.2, 10.5, 0), yaw=-95, budget=2000, collide=True)
L.prop("old_military_crate", (29.0, 15.0, 0), yaw=-90, scale=.7, budget=2000, collide=True)
L.prop("wooden_crate_01", (26.8, 18.4, 0), yaw=70, budget=1500, collide=True)
L.prop("wooden_crate_01", (24.4, 19.0, 0), yaw=100, budget=1500, collide=True)
L.prop("wooden_crate_01", (25.8, 18.6, 1.2), yaw=130, budget=1500)

# ------------------------------------------------------------------ plants (wet zones + wall bases)
for i, (x, y, s) in enumerate([(-6.0, -12.5, 1.3), (-18.5, -4.8, 1.4), (-14.0, -14.2, 1.1), (-4.5, -6.5, 1.2), (12.0, 8.0, 1.3), (22.8, 4.8, 1.4), (19.0, 15.0, 1.2), (24.8, 9.0, 1.1), (14.5, 12.5, 1.0)]):
    L.prop("fern_02", (x, y, 0), yaw=i * 70, scale=s, budget=1100, wet=.2)
for i, (x, y) in enumerate([(-11.0, -10.0), (-16.5, -11.0), (-8.0, -13.0), (17.5, 8.0), (21.0, 10.5)]):
    L.prop("nettle_plant", (x, y, .9 + (i % 2) * .4), yaw=i * 50, scale=1.2, budget=1200)
for i, (x, y) in enumerate([(-30.5, 13), (-30.5, -18), (30.8, 20), (30.8, -20), (-9.0, -21.0), (10.0, 21.2), (-12.5, -7.5), (19.0, 11.8), (-3.8, -4.4)]):
    L.prop("weed_plant_02", (x, y, 0), yaw=i * 80, scale=1.2, budget=800)

# ------------------------------------------------------------------ decals: moss / stains / water / oil / leaves
wallsegs = [("S", (X0, Y0), (X1, Y0), 1, [(DOOR_X - 2.5 - X0, DOOR_X + 2.5 - X0)]), ("N", (X0, Y1), (X1, Y1), -1, []),
            ("W", (X0, Y0), (X0, Y1), -1, []), ("E", (X1, Y0), (X1, Y1), 1, [(22 - SH_W / 2, 22 + SH_W / 2)])]
for tag, a, b, side, gaps in wallsegs:
    wall_strips(a, b, side, 0, 3.4, moss_strip, gaps, tag=f"moss_{tag}")
    wall_strips(a, b, side, 10, 7, stain_strip, gaps, tag=f"stain_{tag}")
for i, (x, y, sx, sy, yw) in enumerate([(-11, -9.5, 15, 10, 20), (-2, -3, 9, 5, 0), (-14, 10, 5, 3, 40), (-25, -6, 6, 4, 90), (22, 6, 8, 6, 0), (26, -15, 6, 5, 70), (8, -14, 9, 6, 0)]):
    L.floor_decal(f"oil_{i}", (x, y, 0), (sx, sy), oil, z=.026 + i * .0004, yaw=yw)
for i, (x, y, sx, sy, yw) in enumerate([(-12, -9, 17, 11, 30), (18, 9, 16, 11, -10), (-21, -15, 7, 6, 70), (4, -4, 7, 5, 10), (30, -3, 5, 6, 0), (-30, 8, 5, 8, 20), (26, 19, 8, 5, 5)]):
    L.floor_decal(f"mossf_{i}", (x, y, 0), (sx, sy), mossf, z=.032 + i * .0004, yaw=yw)
for i, (x, y, sx, sy, yw) in enumerate([(-9, -13, 12, 6, 30), (-19, -9, 6, 6, 0), (14, 13, 12, 7, 75), (-24, -19.5, 8, 4, 10), (30, 2, 6, 8, 90), (-28, -19, 5, 5, 0)]):
    L.floor_decal(f"leaves_{i}", (x, y, 0), (sx, sy), leaves, z=.036 + i * .0004, yaw=yw)
_r = random.Random(5)
for i in range(18):
    L.floor_decal(f"grime_{i}", (_r.uniform(-28, 28), _r.uniform(-18, 14), 0), (_r.uniform(5, 13), _r.uniform(4, 9)), grime, z=.02 + i * .0003, yaw=_r.uniform(0, 180))
L.puddle("puddle_A", (-11.5, -9.5, 0), (16, 11), yaw=20)
L.puddle("puddle_A2", (-6.5, -5.2, 0), (6, 3.5), yaw=-15)
L.puddle("puddle_B", (18, 9.5, 0), (15, 10), yaw=-10)
L.puddle("puddle_B2", (21.0, 5.6, 0), (5, 3), yaw=35)
L.puddle("puddle_door", (-22, -17.0, 0), (3.5, 2.2), yaw=15)
L.puddle("puddle_aisle", (4.5, 0.5, 0), (4, 2.4), yaw=5)
L.puddle("puddle_shutter", (26, -2.5, 0), (7, 3.2), yaw=-8)
L.floor_decal("leaves_on_puddle", (-9, -11.5, 0), (7, 4), leaves, z=.06, yaw=-25)
L.floor_decal("leaves_on_puddleB", (15, 11.5, 0), (7, 4), leaves, z=.06, yaw=35)

# ------------------------------------------------------------------ lamps (the only two lit sources)
def hang_lamp(name, x, y, zb, power):
    l = L.prop("hanging_industrial_lamp", (x, y, zb), budget=2000, grime=.5)
    B(f"{name}_chain", (x, y, (zb + 4.5 + EZ - .7 - .35) / 2), (.1, .1, EZ - .7 - .35 - zb - 4.5), steel, ceil=True)
    L.light(name, (x, y, zb + 1.0), power=power, radius=.4, range_studs=34)
hang_lamp("lamp_entry", -21.0, -5.0, 16.0, 60000)
hang_lamp("lamp_east", 18.0, -9.0, 16.5, 60000)

# smog daylight: a dim cold sun that only reaches the floor through the roof holes and window band
sun = bpy.data.lights.new("smog_sun", "SUN"); sun.energy = 3.5; sun.color = (.86, .92, .82); sun.angle = .06
so = bpy.data.objects.new("smog_sun", sun); bpy.context.scene.collection.objects.link(so)
so.rotation_euler = (math.radians(20), math.radians(-14), 0)

L.note("Roof is open-sided above z=24 (no ceiling collider); trusses/sheets/crane are ceiling=True visuals only, no collision.")
L.note("Collapsed roof sections: A (south, x -21..-3, y -17..-5), B (north, x 13..25, y 5..17). Rubble/fallen sheets partly collide (low boxes).")
L.note("Mezzanine deck top z=10, stair at x 12..28 (rise 1.0, tread 1.8, clear width 5.95); columns intrude 1 stud into deck at the north wall.")
L.note("Shutter curtain bottom at z=8.4, opening 11.5 wide; curtain is a textured slab (the Poly Haven rollershutter_door asset is two 3.6-wide doors).")

L.finalize()
fog = None
ONLY = [a.split("=")[1] for a in sys.argv if a.startswith("--only=")]
NOFOG = "--nofog" in sys.argv
if "--norender" not in sys.argv:
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 12)); fog = bpy.context.active_object; fog.name = "smogvol"
    fog.scale = (63.5, 43.5, 23.5); fog["ceiling"] = True
    M = bpy.data.materials.new("smogvol"); M.use_nodes = True; nt = M.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    vs = nt.nodes.new("ShaderNodeVolumeScatter"); vs.inputs["Density"].default_value = .0035; vs.inputs["Color"].default_value = (.82, .9, .8, 1)
    vs.inputs["Anisotropy"].default_value = .55
    out = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(vs.outputs["Volume"], out.inputs["Volume"])
    fog.data.materials.append(M)
    if NOFOG: fog.hide_render = True
    ext = []
    xm = bpy.data.materials.new("xt"); xm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.12, .135, .11, 1)
    for nm, loc, sc in (("xt_E", (52, 0, 12), (1, 80, 30)), ("xt_S", (0, -36, 12), (90, 1, 30)), ("xt_W", (-46, 0, 12), (1, 80, 30))):
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.active_object; o.name = nm; o.scale = sc; o.data.materials.append(xm); ext.append(o)
    kw = dict(samples=24, res=(960, 540)) if FAST else {}
    CAMS = [("eye_door", (DOOR_X, Y0 + .9, 4.5), (8, 4, 7)),
                         ("eye_hole", (-1, -1.5, 4.5), (-12, -10, 12)),
                         ("eye_mezz", (-26, 17.5, 14.5), (8, -6, 7)),
                         ("eye_shutter", (26, 1, 4.5), (-20, -6, 8))]
    if ONLY: CAMS = [c for c in CAMS if c[0] in ONLY]
    L.render(ROOM, cams=CAMS,
             top=(0, 0, 84) if (not ONLY or "top" in ONLY) else None, avatar=(-5, -1), ambient=(.32, .38, .30), ambient_strength=1.0, exposure=1.6, **kw)
    bpy.data.objects.remove(fog)
    for o in ext: bpy.data.objects.remove(o)
L.export(ROOM)
