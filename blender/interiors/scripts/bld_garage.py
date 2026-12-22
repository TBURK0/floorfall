"""garage: derelict auto-repair garage, 1x1 plot (40x40), 1 floor + inspection pit.
Footprint outer +-16 (4-stud plot margin), walls T=1.5, interior +-14.5, ceiling H=14.
Run: blender -b --factory-startup --python-exit-code 3 -P bld_garage.py [-- --norender] [-- --fast] [-- --cams=a,b]
"""
import sys, pathlib, math, random, json
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import bpy
from mathutils import Vector
import ilib as L
import numpy as np

ID = "garage"
H, T = 14.0, 1.5
R = random.Random(11)
FAST = "--fast" in sys.argv
W = 14.5                                   # interior half extent

L.reset(); L.OUT = L.ROOT                  # output -> interiors/garage/
# ---------------------------------------------------------------- materials
floor = L.mat("g_floor", "garage_floor", over="concrete_moss", over_amt=.12, wet=.5, seed=3, desat=.5, dark=.5, tint=(.92, 1.0, .9))
apron = L.mat("g_apron", "damaged_concrete_floor", over="concrete_moss", over_amt=.3, seed=14, desat=.5, dark=.55, tint=(.92, 1.0, .9))
wblock = L.mat("g_block", "precast_concrete_wall", over="concrete_moss", over_amt=.25, seed=5, desat=.55, dark=.5, tint=(.9, 1.0, .9))
wtin = L.mat("g_tin", "rusty_corrugated_iron", seed=8, desat=.7, dark=.85, metal=.25)
roofm = L.mat("g_roof", "rusty_corrugated_iron", over="concrete_moss", over_amt=.22, seed=10, desat=.7, dark=.75, metal=.2)
beam = L.mat("g_beam", "rusty_painted_metal", seed=6, desat=.55, dark=.5, metal=.6)
rust = L.mat("g_rust", "rusty_metal_02", seed=7, desat=.5, dark=.6, metal=.6)
cable = L.mat("g_cable", "rusty_metal_02", seed=16, desat=.8, dark=.22)
wood = L.mat("g_wood", "wood_peeling_paint_weathered", seed=4, desat=.5, dark=.6)
pitwall = L.mat("g_pit", "concrete_wall_008", over="dirty_concrete", over_amt=.45, seed=12, desat=.5, dark=.4, wet=.3)
grate = L.mat("g_grate", "metal_grate_rusty", seed=3, desat=.5, dark=.45, metal=.5)
ceilm = L.mat("g_ceil", "dirty_concrete", over="concrete_moss", over_amt=.2, seed=2, dark=.6)
debris = L.mat("g_debris", "concrete_debris", over="rubble", over_amt=.5, seed=4, desat=.5, dark=.5)
moss = [L.decal_mat("g_moss_a", "concrete_moss", seed=11, fade="bottom", amt=.5), L.decal_mat("g_moss_b", "concrete_moss", seed=19, fade="bottom", amt=.35)]
stain = [L.decal_mat("g_stain_a", "dirty_concrete", seed=12, fade="top", amt=.4, dark=.3), L.decal_mat("g_stain_b", "dirty_concrete", seed=17, fade="top", amt=.55, dark=.35)]
rust_strip = L.decal_mat("g_rust_strip", "rusty_metal_02", seed=22, fade="top", amt=.4, dark=.55)
oil = [L.soft_decal(f"g_oil{i}", "dirty_concrete", seed=30 + i, amt=.9, dark=.1, rough_mul=.35) for i in range(3)]
leaves = L.soft_decal("g_leaves", "dry_decay_leaves", seed=13, amt=.95, dark=.8)
mossblob = L.soft_decal("g_mossblob", "concrete_moss", seed=27, amt=.9, dark=.7)
leaf = L.ivy_mat()
stem = L.prop_mat("weed_plant_02", "weed_plant_02", L._gltf_maps("weed_plant_02")["weed_plant_02"], desat=.4, dark=.6)


def glass_mat():
    M = bpy.data.materials.new("g_glass"); b = M.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (.30, .38, .33, 1); b.inputs["Alpha"].default_value = .2
    b.inputs["Roughness"].default_value = .08
    M["maps"] = json.dumps({}); M["alpha"] = True
    return M


glass = glass_mat()

BUD = {"covered_car": 6500, "tool_cart": 3000, "metal_tool_chest": 2500, "drill_press_01": 3000, "ladder_sectioned_01": 2000,
       "metal_office_desk": 3500, "hand_truck": 3000, "portable_welding_cart": 3000, "worn_metal_rack": 2500, "rollershutter_door": 5000,
       "old_tyre": 450, "rusted_wheel_rim_01": 1200, "rusted_wheel_rim_02": 1200, "Barrel_01": 700, "painted_wooden_chair_01": 2000,
       "bench_vice_01": 1500, "tire_pump": 1200, "metal_toolbox": 1200, "small_oil_can_01": 800, "oil_tin": 800, "metal_jerrycan": 900,
       "fern_02": 300, "weed_plant_02": 250, "moss_01": 500, "cardboard_box_01": 500, "painted_wooden_cabinet": 2500,
       "caged_hanging_light": 2500, "exterior_aircon_unit": 1000, "modular_electric_cables": 1200, "barrel_stove": 2500, "television_02": 1800, "old_bed_frame": 2500, "old_military_compressor": 3000, "portable_generator": 3000, "old_drill_press": 2500, "concrete_road_barrier": 2500, "old_military_crate": 1500, "wooden_crate_01": 1000, "barrel_03": 1500, "industrial_storage_cart": 2500, "modular_industrial_pipes_01": 3000, "utility_box_01": 1500, "power_box_01": 1200, "hanging_industrial_lamp": 2000}


def seed_noshape(aid, budget, keepfn=None, **weather):
    """ilib bug workaround: glTF assets with shape keys (rims) cannot be decimated -> clear keys first, then seed ilib's cache."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(next((L.RAW / aid).glob("*.gltf"))))
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH" and (keepfn is None or keepfn(o.name))]
    for o in meshes:
        if o.data.shape_keys: o.shape_key_clear()
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes: o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    if len(meshes) > 1: bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    for o in new:
        if o.name in bpy.data.objects and o != ob: bpy.data.objects.remove(o)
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


seed_noshape("rusted_wheel_rim_01", 1200, grime=.4)
seed_noshape("rusted_wheel_rim_02", 1200, grime=.4)
seed_noshape("rollershutter_door", 5000, keepfn=lambda n: n == "rollershutter_door", grime=.8)


def P(aid, *a, **k):
    k.setdefault("budget", int(BUD.get(aid, 3000) * .55))
    return L.prop(aid, *a, **k)


def cyl(name, p0, p1, r, m, verts=14, ceiling=False):
    return L.cyl(name, p0, p1, r, m, verts, ceiling)


def flat(aid, x, y, zb, yaw=0, d=2.0, thick=.5, **k):
    """Lay a tyre-like (axis-y) prop flat: centre at (x,y), base at zb. d = diameter studs, thick = axis length."""
    s, c = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
    return P(aid, (x - s * d / 2, y + c * d / 2, zb + thick / 2), yaw=yaw, tilt=(90, 0), **k)


def two_band(name, a, b, openings, cut=7.0, top=H):
    """Block lower band (0..cut) + rusty corrugated cladding above. openings (off, w, bot, top) in wall coordinates."""
    lo = [(o, w, bo, min(t, cut)) for o, w, bo, t in openings if bo < cut]
    up = [(o, w, max(bo - cut, 0), t - cut) for o, w, bo, t in openings if t > cut]
    return L.wall(name + "_lo", a, b, cut, T, wblock, openings=lo), L.wall(name + "_up", a, b, top - cut, T, wtin, openings=up, z0=cut)


# ---------------------------------------------------------------- ground, apron, pit
PIT = (-9.5, -3.5, -6.0, 12.0)            # x0 x1 y0 y1 (6 wide, 18 long), floor at z -6
PD = 6.0
# apron / forecourt (outside the footprint, plot is +-20)
L.box("apron", (0, -8.0, -4.05), (40, 24, 8.0), apron, bevel=0)           # south forecourt y[-20,5] (under slab too)
L.box("yard_N", (0, 18.0, -4.05), (40, 4, 8.0), apron, bevel=0)
L.box("yard_W", (-18.0, 8.0, -4.05), (4, 16, 8.0), apron, bevel=0)
L.box("yard_E", (18.0, 8.0, -4.05), (4, 16, 8.0), apron, bevel=0)
L.slab("ground", -16, 16, -16, 16, 0.0, 8.0, floor, holes=[PIT])
L.box("pit_floor", ((PIT[0] + PIT[1]) / 2, (PIT[2] + PIT[3]) / 2, -7.0), (PIT[1] - PIT[0], PIT[3] - PIT[2], 2.0), pitwall, bevel=0)
# pit lining + kerb
cx, cy = (PIT[0] + PIT[1]) / 2, (PIT[2] + PIT[3]) / 2
L.box("pit_lin_W", (PIT[0] + .15, cy, -3.0), (.3, PIT[3] - PIT[2], 6.0), pitwall, collide=False, bevel=0)
L.box("pit_lin_E", (PIT[1] - .15, cy, -3.0), (.3, PIT[3] - PIT[2], 6.0), pitwall, collide=False, bevel=0)
L.box("pit_lin_N", (cx, PIT[3] - .15, -3.0), (PD, .3, 6.0), pitwall, collide=False, bevel=0)
for nm, c_, s_ in (("kW", (PIT[0] - .22, cy, .06), (.45, PIT[3] - PIT[2] + .9, .16)), ("kE", (PIT[1] + .22, cy, .06), (.45, PIT[3] - PIT[2] + .9, .16)),
                   ("kN", (cx, PIT[3] + .22, .06), (PD + .9, .45, .16)), ("kS", (cx, PIT[2] - .22, .06), (PD + .9, .45, .16))):
    L.box("pit_" + nm, c_, s_, beam, collide=False, bevel=.03)
L.box("pit_grate", (cx - 1.0, 8.5, -5.93), (3.2, 2.2, .14), grate, collide=False, bevel=.02)
L.puddle("pit_puddle", (cx + .6, 3.0, 0), (4.6, 6.2), yaw=8, z=-5.96)
L.puddle("pit_puddle2", (cx - .8, 9.5, 0), (3.0, 3.6), yaw=-20, z=-5.955)
L.floor_decal("pit_leaves", (cx + .3, 10.0, 0), (4, 3.2), leaves, z=-5.97, yaw=30)
# stairs down at the south end (climb toward -y), landing = slab edge at y=-6
st = L.stair("pit_stair", (cx, 2.5), -6.0, 0.0, 270, PD - .35, pitwall, tread=1.7)
# ladder at north end (collider kind "ladder" = Roblox TrussPart candidate)
ld = P("ladder_sectioned_01", (cx, PIT[3] - .55, -6.0), yaw=0, keep=["ladder_section_01"], grime=.5)
L.collider("pit_ladder", (cx, PIT[3] - .7, -2.45), (2.2, .5, 7.1), kind="ladder")
# pit railing (west + east long sides, north end except ladder gap). Stair end left open.
rail_posts = []


def pit_rail(name, a, b, side_cols=True):
    a, b = Vector(a), Vector(b); ln = (b - a).length; n = max(2, int(ln / 2.4) + 1)
    for z in (1.7, 3.4):
        cyl(f"{name}_r{z}", (a.x, a.y, z), (b.x, b.y, z), .14, rust, 8)
    for i in range(n):
        p = a.lerp(b, i / (n - 1)); cyl(f"{name}_p{i}", (p.x, p.y, 0), (p.x, p.y, 3.5), .15, rust, 8)
    c = (a + b) / 2
    L.collider(name, (c.x, c.y, 1.75), ((b - a).length if abs(b.x - a.x) > abs(b.y - a.y) else .4, .4 if abs(b.x - a.x) > abs(b.y - a.y) else (b - a).length, 3.5))


pit_rail("railW", (PIT[0] - .1, 3.0, 0), (PIT[0] - .1, PIT[3] + .1, 0))
pit_rail("railE", (PIT[1] + .1, 3.0, 0), (PIT[1] + .1, PIT[3] + .1, 0))
pit_rail("railN_a", (PIT[0] - .1, PIT[3] + .1, 0), (cx - 1.5, PIT[3] + .1, 0))
pit_rail("railN_b", (cx + 1.5, PIT[3] + .1, 0), (PIT[1] + .1, PIT[3] + .1, 0))

# ---------------------------------------------------------------- walls
BAYA = (-11.0, -2.0); BAYB = (3.0, 12.0); BH = 11.5
def off(x, x0=-16.0): return x - x0
S_OPEN = [(off(BAYA[0]), BAYA[1] - BAYA[0], 0, BH), (off(BAYB[0]), BAYB[1] - BAYB[0], 0, BH)]
s_lo, s_up = two_band("wall_S", (-16, -15.25), (16, -15.25), S_OPEN)
# north wall: 2 high broken windows
N_OPEN = [(off(-12), 6, 8.2, 11.4), (off(-3), 6, 8.2, 11.4)]
n_lo, n_up = two_band("wall_N", (-16, 15.25), (16, 15.25), N_OPEN)
# west wall: windows
W_OPEN = [(1.0, 5, 8.2, 11.4), (11.0, 5, 8.2, 11.4)]
w_lo, w_up = two_band("wall_W", (-15.25, -W), (-15.25, W), W_OPEN)
# east wall: side man-door at y=-10 (offset from y=-14.5 -> 4.5-2.5=2.0)
E_OPEN = [(2.0, 5, 0, 7.5)]
e_lo, e_up = two_band("wall_E", (15.25, -W), (15.25, W), E_OPEN)
L.door("door_side", (15.25, -10.0, 3.75), 5, 7.5, yaw=90, leads_to="street")
L.door("bay_A", ((BAYA[0] + BAYA[1]) / 2, -15.25, 4.0), 9, 8.0, yaw=0, leads_to="street")
L.door("bay_B", ((BAYB[0] + BAYB[1]) / 2, -15.25, 4.0), 9, 11.5, yaw=0, leads_to="street_blocked")
# ceiling-height wall tops: parapet lip + exterior skirt
for nm, c_, s_ in (("par_S", (0, -15.9, H + .6), (33, .6, 1.2)), ("par_N", (0, 15.9, H + .6), (33, .6, 1.2)),
                   ("par_W", (-15.9, 0, H + .6), (.6, 32, 1.2)), ("par_E", (15.9, 0, H + .6), (.6, 32, 1.2))):
    L.box(nm, c_, s_, beam, collide=False, bevel=.05)["ceiling"] = True
# bay door casings (jambs + header + sill kerb)
for (x0, x1), tag in ((BAYA, "A"), (BAYB, "B")):
    cxx = (x0 + x1) / 2; wd = x1 - x0
    for k, xx in enumerate((x0 - .4, x1 + .4)):
        L.box(f"bay{tag}_jamb{k}", (xx, -15.25, BH / 2), (.8, T + .4, BH + .4), beam, collide=False, bevel=.04)
    L.box(f"bay{tag}_head", (cxx, -15.25, BH + .3), (wd + 1.6, T + .4, .8), beam, collide=False, bevel=.04)
    L.box(f"bay{tag}_housing", (cxx, -14.35, BH - .9), (wd, .6, 1.8), beam, collide=False, bevel=.04)
# roller shutters
def shutter(x0, x1, z0, z1, grime, tilt=0.0, collide=None):
    p = P("rollershutter_door", ((x0 + x1) / 2, -15.5, z0), grime=grime)
    d = p.dimensions
    p.scale = (p.scale.x * (x1 - x0) / d.x, 1.0, p.scale.z * (z1 - z0) / d.z)
    p.rotation_euler.y = math.radians(tilt)
    return p
shutter(BAYB[0] - .1, BAYB[1] + .1, 0, BH + .2, .9)                                   # B: rusted shut
L.collider("shutter_B", ((BAYB[0] + BAYB[1]) / 2, -15.5, BH / 2), (9, .8, BH))
shutter(BAYA[0] - .1, BAYA[1] + .1, 8.3, BH + .2, .8, tilt=2.2)                         # A: jammed half open, bottom edge >= 8
L.collider("shutter_A_top", ((BAYA[0] + BAYA[1]) / 2, -15.5, (8.0 + BH) / 2 + .1), (9, .8, BH - 8.0))
# bent slat torn from A's bottom edge, lying outside
L.box("slat_A_bent", (-9.0, -19.0, .55), (7.5, .6, .35), rust, yaw=12, collide=False, bevel=.05)

# ---------------------------------------------------------------- roof + trusses + hole
roof = L.box("roof", (0, 0, H + .3), (33, 33, .6), roofm, bevel=0); roof["ceiling"] = True
HX, HY = 1.0, 6.5
L.hole(roof, (HX, HY, H + .3), 3.6, seed=4, depth=3.4)
L.hole(roof, (-12.5, -10.5, H + .3), 1.2, seed=9, depth=1.2)
for i, y in enumerate((-12.0, -4.5, 11.0)):
    b = L.box(f"truss_{i}", (0, y, H - .75), (30, .7, 1.5), beam, collide=False, bevel=.04); b["ceiling"] = True
    for sx in (-10, -5, 0, 5, 10):
        c_ = L.box(f"truss_{i}_brace_{sx}", (sx, y, H - 2.4), (.35, .35, 1.8), beam, collide=False, bevel=.02); c_["ceiling"] = True
for i, x in enumerate((-12, -6, 0, 6, 12)):          # purlins along y
    pr = L.box(f"purlin_{i}", (x, 0, H - .25), (.5, 31, .5), beam, collide=False, bevel=.03); pr["ceiling"] = True
# fallen/bent roof sheet leaning down from the hole + rubble
sh = L.box("roof_sheet_hang", (HX + 1.0, HY - 2.6, H - 2.8), (3.2, .12, 4.0), roofm, collide=False, bevel=0); sh.rotation_euler = (.5, .06, .3)
L.box("roof_sheet_fallen", (HX - 1.2, HY + .5, 1.2), (4.5, .12, 3.4), roofm, yaw=25, collide=False, bevel=0).rotation_euler.x = .55
for i, (c, r, k, a, b) in enumerate([((HX, HY, 0), 2.6, 40, .4, 1.5), ((HX + .3, HY, .7), 1.7, 20, .4, 1.1), ((HX - 3, HY + 1.5, 0), 1.6, 14, .3, .9)]):
    L.rubble(f"hole_rub_{i}", c, r, k, debris, seed=40 + i, smin=a, smax=b)
L.collider("hole_rubble", (HX, HY, 1.0), (4.6, 4.6, 2.0))
L.floor_decal("hole_leaves", (HX, HY - 1, 0), (10, 9), leaves, z=.035, yaw=18)
L.floor_decal("hole_moss", (HX - 3, HY + 3, 0), (6, 5), mossblob, z=.034, yaw=-40)
L.puddle("hole_puddle", (HX + 4.5, HY - 3.2, 0), (5.5, 3.2), yaw=15, z=.045)
for i, (x, y, l) in enumerate([(HX - 2.5, HY + 1.2, 6.5), (HX + 2.4, HY + 2.0, 8.0), (HX + 1.0, HY - 2.5, 5.0), (HX - 1, HY + 3.0, 9.0), (HX + 3.4, HY - 1, 5.5)]):
    L.vine(f"vine_{i}", (x, y, H + .1), l, leaf, stem, seed=i + 3, leaves=int(l * 7), sway=1.4)
for i, (x, y, l) in enumerate([(-12.5 + .6, -10.0, 5.5), (-12.5 - .4, -11.0, 7.0)]):
    L.vine(f"vine_b{i}", (x, y, H + .1), l, leaf, stem, seed=i + 20, leaves=int(l * 7), sway=1.0)
# exterior vines over the facade
for i, (x, l) in enumerate([(-15.3, 9.0), (-14.3, 6.0), (-1.2, 8.0), (2.2, 5.0), (14.8, 10.0), (13.8, 6.5)]):
    L.vine(f"vine_f{i}", (x, -16.1, H + .8), l, leaf, stem, seed=i + 40, leaves=int(l * 8), sway=.8)

# ---------------------------------------------------------------- office (NE corner, glass-walled)
OX0, OY0 = 5.0, 5.0
OH = 9.5
ofl = L.box("office_floor_mat", ((OX0 + W) / 2, (OY0 + W) / 2, .06), (W - OX0, W - OY0, .12), wood, collide=False, bevel=.02)   # raised worn plywood floor
def glass_wall(name, a, b, doors=()):
    a, b = Vector((*a, 0)), Vector((*b, 0)); u = (b - a).normalized(); Lw = (b - a).length; yaw = math.degrees(math.atan2(u.y, u.x))
    cuts, x = [], 0.0
    for d0, d1 in sorted(doors):
        if d0 > x: cuts.append((x, d0))
        x = d1
    if x < Lw: cuts.append((x, Lw))
    for ci, (s0, s1) in enumerate(cuts):
        n = max(1, round((s1 - s0) / 3.5)); w = (s1 - s0) / n
        for i in range(n + 1):
            c = a + u * (s0 + i * w); L.box(f"{name}_post{ci}_{i}", (c.x, c.y, OH / 2), (.4, .5, OH), beam, yaw, False, .03)
        for i in range(n):
            c = a + u * (s0 + (i + .5) * w)
            if (name, ci, i) in BROKEN:
                continue
            L.box(f"{name}_pane{ci}_{i}", (c.x, c.y, 5.2), (w - .4, .12, 7.4), glass, yaw, True, 0)
        c = a + u * ((s0 + s1) / 2)
        L.box(f"{name}_sill{ci}", (c.x, c.y, 1.0), (s1 - s0, .5, 2.0), wblock, yaw, True, .03)   # solid lower panel
        L.box(f"{name}_head{ci}", (c.x, c.y, OH - .25), (s1 - s0, .5, .5), beam, yaw, False, .03)
    for d0, d1 in doors:
        c = a + u * ((d0 + d1) / 2)
        L.box(f"{name}_dhead", (c.x, c.y, 7.75), (d1 - d0, .5, 3.5), beam, yaw, False, .03)
        L.box(f"{name}_dpane", (c.x, c.y, 8.5), (d1 - d0 - .4, .12, 1.8), glass, yaw, False, 0)
BROKEN = {("off_S", 1, 0), ("off_W", 0, 1)}
glass_wall("off_S", (OX0, OY0), (W + .5, OY0), doors=[(2.5, 6.5)])
glass_wall("off_W", (OX0, OY0), (OX0, W + .5))
oc = L.box("office_ceil", ((OX0 + W) / 2 + .25, (OY0 + W) / 2 + .25, OH + .2), (W - OX0 + .5, W - OY0 + .5, .4), ceilm, bevel=0); oc["ceiling"] = True
L.hole(oc, (11.8, 8.0, OH + .2), 1.4, seed=17, depth=1.4)
L.door("office_door", (OX0 + 4.5, OY0, 3.75), 4, 7.5, yaw=0, leads_to="")
# shards from the broken panes
L.rubble("glass_shards", (6.5, 4.0, 0), 1.6, 22, glass, seed=61, smin=.15, smax=.4, flat=.15)
L.rubble("glass_shards2", (5.8, 8.0, 0), 1.2, 14, glass, seed=62, smin=.15, smax=.35, flat=.15)
# desk + chair + files
P("metal_office_desk", (10.0, 13.1, 0), yaw=180, collide=True, grime=.5)
P("painted_wooden_chair_01", (10.4, 10.7, 0), yaw=-150, collide=False, grime=.5)
P("worn_metal_rack", (14.0, 8.5, 0), yaw=90, collide=True, grime=.5)
P("cardboard_box_01", (13.6, 7.2, 0), yaw=70, grime=.6)
P("cardboard_box_01", (13.8, 7.3, 1.1), yaw=20, grime=.6)
P("painted_wooden_cabinet", (6.5, 13.3, 0), yaw=180, collide=True, grime=.6)
P("cardboard_box_01", (8.0, 6.0, 0), yaw=40, grime=.6)
# ---------------------------------------------------------------- workbenches (west wall)
def bench(name, y0, y1, x0=-14.4, x1=-12.2, h=3.0):
    cxb, cyb = (x0 + x1) / 2, (y0 + y1) / 2
    L.box(name + "_top", (cxb, cyb, h + .15), (x1 - x0, y1 - y0, .35), wood, collide=False, bevel=.04)
    for i, yy in enumerate((y0 + .3, y1 - .3)):
        for j, xx in enumerate((x0 + .3, x1 - .3)):
            L.box(f"{name}_leg{i}{j}", (xx, yy, h / 2), (.3, .3, h), rust, collide=False, bevel=.02)
    L.box(name + "_shelf", (cxb, cyb, .9), (x1 - x0 - .4, y1 - y0 - .2, .2), rust, collide=False, bevel=.02)
    L.box(name + "_back", ((x0 + .02), cyb, h + 1.4), (.1, y1 - y0, 2.6), wood, collide=False, bevel=0)   # pegboard
    L.collider(name, (cxb, cyb, (h + .35) / 2), (x1 - x0, y1 - y0, h + .35))
bench("bench1", -1.0, 6.5)
bench("bench2", 8.5, 14.3)
z = 3.5
P("bench_vice_01", (-13.6, -.1, z), yaw=0, keep=["bench_vice_"], grime=.5)
P("drill_press_01", (-13.4, 2.3, z), yaw=90, grime=.5)
P("metal_toolbox", (-13.3, 4.6, z), yaw=80, grime=.5)
P("small_oil_can_01", (-12.9, 5.8, z), yaw=30, grime=.5)
P("oil_tin", (-12.8, 1.0, z), yaw=0, grime=.5)
P("metal_tool_chest", (-13.5, 10.2, z), yaw=90, grime=.5)
P("oil_tin", (-12.8, 12.8, z), yaw=140, tilt=(0, 0))
P("small_oil_can_01", (-13.0, 8.9, z + .0), yaw=-30)
P("tire_pump", (-12.7, 13.4, z), yaw=20)
P("tool_cart", (-10.8, 6.3, 0), yaw=270, collide=True, grime=.5)
P("hand_truck", (-13.2, -6.0, 0), yaw=90, collide=True, grime=.5)
P("portable_welding_cart", (-13.4, -3.4, 0), yaw=90, collide=True, grime=.5)
# ---------------------------------------------------------------- tyres / rims / fluids (east + north)
# tyre stacks along the east wall between door and office
for k, (x, y) in enumerate(((13.0, -3.0), (13.1, -.2), (12.7, 2.6))):
    for i in range(4 - (k % 2)):
        flat("old_tyre", x + R.uniform(-.15, .15), y + R.uniform(-.15, .15), .5 * i, yaw=R.uniform(0, 360), grime=.6)
    L.collider(f"tyres{k}", (x, y, 1.0), (2.2, 2.2, 2.0 if k % 2 == 0 else 1.5))
flat("old_tyre", 10.8, -14.0, 0, yaw=30, grime=.6)
flat("old_tyre", 10.9, -14.0, .5, yaw=80, grime=.6)
P("old_tyre", (-1.0, -12.5, 0), yaw=70, tilt=(0, 0), grime=.6)            # one standing, leaning on the pier
P("old_tyre", (-.5, 12.2, 0), yaw=20, grime=.6)
P("rusted_wheel_rim_01", (4.0, -10.8, 0), yaw=40, grime=.4)
P("rusted_wheel_rim_02", (-13.4, -8.0, .0), yaw=-30, grime=.4)
flat("rusted_wheel_rim_01", 13.2, -6.0, 0, yaw=0, d=1.3, thick=.5)
flat("rusted_wheel_rim_02", 13.0, -6.6, .5, yaw=45, d=1.1, thick=.4)
P("tire_pump", (-2.8, -13.5, 0), yaw=100)
P("tire_pump", (12.8, -12.5, 0), yaw=-40, tilt=(0, 90))
P("metal_jerrycan", (1.8, -13.7, 0), yaw=15, collide=True)
P("metal_jerrycan", (2.2, -13.0, 0), yaw=-40, tilt=(0, 90))
P("metal_jerrycan", (-1.6, 13.8, 0), yaw=200, collide=True)
P("oil_tin", (-.6, -13.9, 0), yaw=10)
P("oil_tin", (-.2, -13.5, 0), yaw=100, tilt=(0, 90))
P("small_oil_can_01", (11.6, 3.2, 0), yaw=70, tilt=(0, 90))
P("small_oil_can_01", (-3.1, 11.0, 0), yaw=50)
# barrels cluster north
for i, (x, y, tl) in enumerate([(-6.6, 13.2, 0), (-5.0, 13.4, 0), (-5.8, 11.8, 0), (-3.6, 13.2, 1)]):
    P("Barrel_01", (x, y, 0), yaw=i * 55, collide=(tl == 0), grime=.6, tilt=(0, 90) if tl else (0, 0))
P("Barrel_01", (-2.2, 13.0, 0), yaw=10, collide=True, grime=.6)
# steel rack north wall holding stuff
P("worn_metal_rack", (-1.0, 13.9, 0), yaw=180, collide=True, grime=.5)
P("cardboard_box_01", (-1.4, 13.5, 2.1), yaw=10, grime=.5)
P("cardboard_box_01", (-.2, 13.6, 4.2), yaw=-20, grime=.5)
P("metal_toolbox", (-1.2, 13.6, 4.2), yaw=30, grime=.5)
P("rusted_wheel_rim_02", (-.4, 13.6, 2.1), yaw=30, tilt=(90, 0), grime=.4)
# the vehicle: a car under a tarp, stuck behind the shut bay-B door
car = P("covered_car", (7.7, -5.0, 0), yaw=-3, collide=True, grime=.6)
# ---------------------------------------------------------------- hanging gear / lights / pipes
la = P("caged_hanging_light", (cx, 4.0, H - 2.5), yaw=0, grime=.4); la["ceiling"] = True
L.light("lamp_pit", (cx, 4.0, H - 2.0), power=5200, radius=.6)
lb = P("hanging_industrial_lamp", (10.0, 9.8, OH - 4.5 + .2), yaw=0, grime=.4); lb["ceiling"] = True
for i, (x, y, yw) in enumerate([(-13.0, 4.0, 90), (-1.5, -8.5, 0)]):    # dead fluorescents
    f = P("mounted_fluorescent_lights", (x, y, H - .3), yaw=yw, keep=["lights_a"], grime=.7); f["ceiling"] = True
# compressed-air line along the west wall (+ a hose that drops to a coupler)
cyl("airline", (-14.2, -14.2, 9.0), (-14.2, 14.2, 9.0), .35, rust, 14, True)
for y in (-10, -2, 6, 13):
    cyl(f"air_clamp{y}", (-14.2, y, 8.55), (-14.2, y, H), .1, rust, 6, True)
for i in range(8):
    t = i / 7
    a = Vector((-14.2, 2.0, 8.7)); b = Vector((-10.6, 2.0, 3.0))
    p0 = a.lerp(b, t); p1 = a.lerp(b, min(1, t + 1 / 7)); sag = math.sin(t * 3.1)
    if i < 7: cyl(f"airhose_{i}", p0 + Vector((sag * 1.2, 0, 0)), p1 + Vector((math.sin(min(1, t + 1 / 7) * 3.1) * 1.2, 0, 0)), .13, cable, 8)
for i, (a_, b_) in enumerate([((3.0, 10.5, H - 1.4), (3.9, 9.2, 4.0)), ((-8, -4.5, H - 1.5), (-7.0, -3.8, 5.5))]):  # dangling cables
    p = Vector(a_); q = Vector(b_)
    for j in range(7):
        t0, t1 = j / 7, (j + 1) / 7
        cyl(f"dang{i}_{j}", p.lerp(q, t0) + Vector((math.sin(t0 * 3) * .8, 0, 0)), p.lerp(q, t1) + Vector((math.sin(t1 * 3) * .8, 0, 0)), .1, cable, 6)

# ---------------------------------------------------------------- weathering decals (interior)
def strips(prefix, a, b, side, mH=3.0):
    x = 0.0; ln_tot = (Vector(b) - Vector(a)).length; u = (Vector(b) - Vector(a)).normalized()
    while x < ln_tot - 2:
        ln = min(R.uniform(4, 9), ln_tot - x); p0 = Vector(a) + u * x; p1 = p0 + u * ln
        if R.random() > .2:
            L.strip(f"moss_{prefix}_{int(x)}", tuple(p0), tuple(p1), 0, R.uniform(1.6, mH), moss[R.randrange(2)], off=.14, side=side)
        ln2 = min(R.uniform(5, 12), ln_tot - x); q1 = p0 + u * ln2
        L.strip(f"stain_{prefix}_{int(x)}", tuple(p0), tuple(q1), H - R.uniform(4, 6.5), 6.5, stain[R.randrange(2)], off=.06, side=side)
        x += max(ln, ln2) + R.uniform(0, 3)
strips("N", (-14.5, 14.5), (14.5, 14.5), -1); strips("W", (-14.5, -14.5), (-14.5, 14.5), -1)
strips("E", (14.5, -14.5), (14.5, 14.5), 1)
for nm, a, b in (("Sa", (-14.5, -14.5), (-11, -14.5)), ("Sb", (-2, -14.5), (3, -14.5)), ("Sc", (12, -14.5), (14.5, -14.5))):
    L.strip("moss_" + nm, a, b, 0, 2.6, moss[R.randrange(2)], off=.14, side=1)
L.strip("rust_under_air", (-14.5, -6), (-14.5, 6), 6.5, 3.5, rust_strip, off=.08, side=-1)
# oil stains + puddles on the slab
for i, (x, y, w, d_, yw) in enumerate([(7.5, -5.0, 8, 15, 5), (-6.5, -9.5, 8, 6, 10), (-6.5, -2.5, 5, 5, 70), (-12.5, 3, 4, 9, 0), (-2.5, -11.5, 8, 5, 30),
                                       (2.0, 2.5, 6, 6, 80), (10, -12.0, 6, 5, 15), (-1, 11, 6, 4, 0)]):
    L.floor_decal(f"oilstain_{i}", (x, y, 0), (w, d_), oil[i % 3], z=.025 + i * .0005, yaw=yw)
for i, (x, y, w, d_, yw) in enumerate([(-6.5, -10.2, 6.5, 3.2, 8), (4.2, -9.0, 4.5, 2.6, -30), (9.5, -12.5, 5.5, 2.8, 5), (-12.0, -6.5, 3.5, 4.5, 80),
                                       (0.5, -1.8, 3.5, 2.0, 15), (-7.5, 14.0, 5.5, 1.8, 0)]):
    L.puddle(f"puddle_{i}", (x, y, 0), (w, d_), yaw=yw, z=.045 + i * .0004)
# forecourt (exterior)
for i, (x, y, w, d_, yw) in enumerate([(-6.5, -22.0, 12, 8, 10), (7.5, -21, 10, 7, -20), (0, -19, 14, 4, 0)]):
    L.floor_decal(f"fore_oil{i}", (x, y, 0), (w, d_), oil[i], z=.02 + i * .0004, yaw=yw)
for i, (x, y, w, d_, yw) in enumerate([(-8.5, -19.5, 7, 3.5, 5), (3.5, -24.0, 6, 3, -15), (14, -20.5, 5, 3, 40)]):
    L.puddle(f"fore_puddle{i}", (x, y, 0), (w, d_), yaw=yw, z=.04 + i * .0004)
L.floor_decal("fore_leaves", (-14, -22, 0), (10, 7), leaves, z=.035, yaw=25)
L.floor_decal("fore_moss", (12, -19, 0), (8, 5), mossblob, z=.034, yaw=-10)
# exterior wall weathering
for i, (x0_, x1_) in enumerate(((-15.8, -11.6), (-1.6, 3.6), (12.6, 15.8))):
    L.strip(f"ext_moss_{i}", (x0_, -16.02), (x1_, -16.02), 0, R.uniform(2.4, 3.6), moss[i % 2], off=0, side=-1)
    L.strip(f"ext_stain_{i}", (x0_, -16.02), (x1_, -16.02), H - 5.5, 5.5, stain[i % 2], off=0, side=-1)
L.strip("ext_rust_streak", (-15.5, -16.02), (-11.5, -16.02), 4.0, 8.0, rust_strip, off=.02, side=-1)
# vegetation
for i, (x, y, s) in enumerate([(-14.0, -20.5, 1.0), (14.5, -19.5, 1.1), (-1.2, -19.0, .9), (3.5, -17.5, .8), (-16.5, -12.5, 1.0), (16.5, -16.5, .9), (HX + 1, HY - 1, 1.1), (HX - 1.8, HY + 1.2, .9)]):
    P("fern_02", (x, y, 0), yaw=i * 70, scale=s, wet=.2)
for i, (x, y) in enumerate([(-11.7, -16.6), (-2.6, -16.7), (3.4, -16.7), (12.4, -16.6), (-16.6, -3), (HX + 2.8, HY + .6), (-12.0, 14.0), (16.6, -4)]):
    P("weed_plant_02", (x, y, 0), yaw=i * 50)
for i, (x, y) in enumerate([(-14.2, -14.1), (13.6, -14.0), (-.3, -14.2), (HX - 1, HY - 3), (HX + 3, HY + 2), (-16.7, 6), (16.7, 6), (-8.0, -16.9)]):
    P("moss_01", (x, y, 0), yaw=i * 90, scale=1.6)
for x, y in [(-10, -12), (2, -5), (9, 9), (-1, 5), (10, -10), (-13, -10)]:
    L.rubble(f"litter_{x}_{y}", (x, y, 0), 2.2, 6, debris, seed=int(abs(x * 3 + y)) + 90, smin=.2, smax=.6)
L.spawn((-6.5, -18.0, 0), yaw=0)
L.note("Bay A (x -11..-2): shutter jammed open, bottom edge >= 8.0 studs: clear walk-in. Bay B (x 3..12): full shutter + collider, car (covered_car) inside is blocked in.")
L.note("Side man-door on east wall at y -10. Pit x[-9.5,-3.5] y[-6,12] floor z=-6: stairs at south end (ramp collider) + ladder at north (collider kind 'ladder' = TrussPart). Pit railing has colliders.")
L.note("Office glass panes have colliders (Roblox: use Transparency .8 Glass parts); two panes are broken (gaps, no collider).")
L.note("covered_car is a tarped car: no CC0 uncovered vehicle on Poly Haven -> hero brief candidate.")

# ================================================================ THEME PASS: scavenger megaslum workshop
import bmesh as _bm
def quad(name, p, m, ceiling=False):
    me = bpy.data.meshes.new(name); b = _bm.new(); uvl = b.loops.layers.uv.new()
    f = b.faces.new([b.verts.new(v) for v in p])
    for l, uv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uvl].uv = uv
    b.to_mesh(me); b.free(); me.materials.append(m)
    ob = L._link(bpy.data.objects.new(name, me))
    if ceiling: ob["ceiling"] = True
    return ob


def glyph_mat(name, seed):
    if name in L._mats: return L._mats[name]
    rng = np.random.default_rng(seed); N = L.TEX
    alb, rough, nor = L._texset("rusty_painted_metal"); alb = L.grade(alb, .6, .55)
    m = np.zeros((N, N), np.float32); cells = 4; ch = N // cells
    for ci in range(cells):
        if ci == 3 and seed % 2: continue                            # a dead/missing glyph
        y0 = ci * ch + 40; y1 = (ci + 1) * ch - 40; x0, x1 = 230, 800
        gx = [x0, (x0 + x1) // 2, x1]; gy = [y0, (y0 + y1) // 2, y1]
        for _ in range(int(rng.integers(4, 7))):
            r, c = int(rng.integers(0, 3)), int(rng.integers(0, 3))
            if rng.random() < .5:
                m[gy[r] - 18:gy[r] + 18, gx[c]: gx[min(2, c + 1 + int(rng.integers(0, 2)))] + 1] = 1
            else:
                m[gy[r]: gy[min(2, r + 1 + int(rng.integers(0, 2)))] + 1, gx[c] - 18:gx[c] + 18] = 1
        m[y0 - 20:y0 - 8, x0:x1] = np.maximum(m[y0 - 20:y0 - 8, x0:x1], .0)
    fade = L._ss(.28, .62, L.noise(seed, 5) * .6 + L.noise(seed + 3, 40) * .4)
    streak = 1 - .45 * L._ss(.4, .8, L.noise(seed + 8, 40)[:, :] ) * np.linspace(0, 1, N, dtype=np.float32)[:, None]
    paint = np.float32([.66, .63, .46]); mm = (m * fade)[..., None] * .8
    alb = (alb * (1 - mm) + paint * mm) * streak[..., None]
    pa, ia = L._save(alb, f"{name}_albedo"); pr, ir = L._save(np.repeat(rough[..., None], 3, 2), f"{name}_roughness", True); pn, inn = L._save(nor, f"{name}_normal", True)
    M = L._material(name, ia, ir, inn)
    M["maps"] = json.dumps({"color": str(pa.relative_to(L.OUT)), "roughness": str(pr.relative_to(L.OUT)), "normal": str(pn.relative_to(L.OUT))})
    L._mats[name] = M
    return M


sign1 = glyph_mat("g_sign1", 21); sign2 = glyph_mat("g_sign2", 22)
# vertical blade sign jutting over the forecourt (perpendicular to the facade) + flat painted sign on the right pier
quad("flat_sign", [(13.2, -16.1, 2.2), (15.2, -16.1, 2.2), (15.2, -16.1, 11.5), (13.2, -16.1, 11.5)], sign2)
L.box("flat_sign_frame", (14.2, -16.05, 6.85), (2.4, .08, 9.7), beam, collide=False, bevel=0)

# ---- scrap forge in the SW corner under the small roof hole: barrel stove, crooked chimney, scrap + anvil
FX, FY = -12.5, -10.5
P("barrel_stove", (FX, FY, 0), yaw=30, collide=True, grime=.7)
for nm, a_, b_, r_ in (("chim1", (FX, FY, 2.7), (FX + .5, FY, 7.0), .42), ("chim2", (FX + .5, FY, 7.0), (FX - .3, FY + .2, 11.0), .42), ("chim3", (FX - .3, FY + .2, 11.0), (FX - .2, FY, H + 2.2), .42)):
    cyl(nm, a_, b_, r_, rust, 12, True)
cyl("chim_collar", (FX - .2, FY, H + .2), (FX - .2, FY, H + 1.0), .65, rust, 12, True)
L.light("forge_glow", (FX + .3, FY - 1.0, 1.7), power=1500, radius=.3, bulb=True)
L.rubble("forge_scrap", (FX + 1.5, FY - 1.2, 0), 2.2, 30, debris, seed=71, smin=.4, smax=1.6, flat=.9)
L.rubble("forge_scrap_cable", (FX + 2.0, FY + 1.6, 0), 1.4, 10, L.mat("g_scrap", "rusty_metal_02", seed=9, desat=.6, dark=.55, metal=.6), seed=72, smin=.5, smax=1.3, flat=1.2)
L.box("anvil_base", (FX + 3.0, FY - .2, .7), (1.0, 1.0, 1.4), wood, collide=True, bevel=.08)
L.box("anvil", (FX + 3.0, FY - .2, 1.7), (2.0, .8, .7), cable, collide=False, bevel=.06)
L.floor_decal("forge_soot", (FX + .5, FY, 0), (6.5, 6.5), oil[1], z=.03, yaw=20)
# ---- sheet-metal + rebar lean-to on the west flank (outside the wall), with a bedroll and salvage
LX = -18.0
roofsheet = L.box("leanto_roof", (LX, -1.0, 9.4), (4.4, 14.5, .15), roofm, collide=False, bevel=0); roofsheet.rotation_euler.y = -.33
roofsheet2 = L.box("leanto_roof2", (LX - .4, 0.5, 9.0), (3.6, 9.0, .12), wtin, collide=False, bevel=0); roofsheet2.rotation_euler.y = -.26; roofsheet2.rotation_euler.x = .05
for i, (px, py, ph) in enumerate(((-19.6, -7.8, 7.4), (-19.6, -1.0, 7.0), (-19.6, 5.4, 7.6), (-16.7, -7.8, 10.5), (-16.7, 5.4, 10.8))):
    cyl(f"leanto_pole{i}", (px, py, 0), (px + .15 * (i % 2), py, ph), .18, rust, 8)
for i, yy in enumerate((-7.0, -3.5, 0.0, 3.5)):
    tl = L.box(f"leanto_tarp{i}", (-19.65, yy, 4.0), (.1, 3.2, 5.2 - i * .3), cable, collide=False, bevel=0); tl.rotation_euler.x = .04 * (i + 1)
L.box("leanto_rebar_h", (-19.6, -1.0, 7.2), (.2, 14.0, .2), rust, collide=False, bevel=0)
P("old_bed_frame", (-17.6, -3.0, 0), yaw=90, collide=True, grime=.7)
cyl("bedroll", (-17.9, -5.6, .55), (-17.9, -3.0, .55), .55, cable, 10)
P("wooden_crate_01", (-18.3, 2.3, 0), yaw=15, collide=True, grime=.8); P("wooden_crate_01", (-18.1, 2.4, 1.2), yaw=-25, grime=.8)
P("old_military_crate", (-17.4, 5.2, 0), yaw=95, collide=True, grime=.7)
P("barrel_03", (-17.0, -6.9, 0), yaw=40, collide=True, grime=.7)
L.rubble("leanto_junk", (-17.7, -1.0, 0), 2.0, 18, debris, seed=77, smin=.3, smax=1.0)
# ---- stacked illegal shack on the roof + water tank + antennas + AC units
RZ = H + 1.2
tank_c = (-12.0, 9.5)
tk = cyl("tank", (tank_c[0], tank_c[1], RZ + 3.0), (tank_c[0], tank_c[1], RZ + 7.0), 2.1, rust, 20, True)
for i, (dx, dy) in enumerate(((-1.5, -1.5), (1.5, -1.5), (-1.5, 1.5), (1.5, 1.5))):
    cyl(f"tank_leg{i}", (tank_c[0] + dx, tank_c[1] + dy, RZ), (tank_c[0] + dx * .9, tank_c[1] + dy * .9, RZ + 3.0), .2, rust, 8, True)
cyl("tank_pipe", (tank_c[0] - 2.0, tank_c[1], RZ + 3.5), (tank_c[0] - 4.8, tank_c[1], RZ + 3.5), .3, rust, 10, True)
for i, (ax, ay, az) in enumerate(((-13.2, -16.9, 11.0), (-9.6, -16.9, 9.4), (6.0, -16.9, 11.8), (8.8, -16.9, 8.4), (16.9, -12.0, 10.0), (16.9, 3.0, 11.2))):
    side = abs(ax) > 16
    P("exterior_aircon_unit", (ax, ay + (0 if side else .1), az - .8), yaw=(90 if side else 0), scale=.55, grime=.7)
    cyl(f"ac_brk{i}", (ax - .6, ay + .6, az - .9), (ax - .6, ay + .6, az - 2.2), .1, rust, 6)
    if not side:
        L.strip(f"ac_streak{i}", (ax - 1.4, -16.04), (ax + 1.4, -16.04), az - 8.5, 8.0, stain[i % 2], off=0, side=-1)
        L.strip(f"ac_rust{i}", (ax - .8, -16.05), (ax + .8, -16.05), az - 7.0, 6.5, rust_strip, off=0, side=-1)
for i, (cx_, cz_) in enumerate(((-9.0, 9.2), (-8.0, 11.6), (7.5, 6.6))):
    P("modular_electric_cables", (cx_, -16.45, cz_), yaw=0, scale=1.3, grime=.6)
for i, x0_ in enumerate((-15.9, -2.0, 3.0, 12.0)):
    L.strip(f"roof_soot{i}", (x0_, -16.04), (x0_ + 3.2, -16.04), H - 5.0, 5.0, stain[i % 2], off=0, side=-1)
for i, (ax, ay, hh) in enumerate(((14.0, 12.5, 9.0), (-13.0, 0.5, 7.0), (-2.0, 13.5, 6.0))):          # antennas
    cyl(f"ant{i}", (ax, ay, H + .6), (ax, ay, H + .6 + hh), .12, rust, 6, True)
    for k, (zz, ww) in enumerate(((hh * .55, 2.6), (hh * .8, 1.8))):
        cyl(f"ant{i}_arm{k}", (ax - ww / 2, ay, H + .6 + zz), (ax + ww / 2, ay, H + .6 + zz), .07, rust, 6, True)
# exposed conduit bundles + cable tangles down the facades, leaking pipe joints inside
for k in range(4):
    cyl(f"conduit_S{k}", (-14.3 + k * .5, -16.35, 0), (-14.3 + k * .5, -16.35, H + .3), .17, rust if k % 2 else cable, 8)
    cyl(f"conduit_E{k}", (16.35, -2.0 + k * .5, 0), (16.35, -2.0 + k * .5, H + .3), .17, cable if k % 2 else rust, 8)
for k in range(3):
    cyl(f"conduit_h{k}", (-14.3, -16.35, 9.5 + k * .8), (-5.0, -16.35, 9.5 + k * .8 - 1.2), .15, cable, 8)
for k, (a_, b_) in enumerate(((( -3.0, -16.6, H + .5), (-4.5, -17.2, 7.0)), ((11.0, -16.6, H + .5), (12.8, -17.4, 6.0)), ((16.6, 6.0, H + .5), (17.4, 8.5, 5.0)))):
    p_, q_ = Vector(a_), Vector(b_)
    for j in range(8):
        t0, t1 = j / 8, (j + 1) / 8
        cyl(f"tangle{k}_{j}", p_.lerp(q_, t0) + Vector((math.sin(t0 * 5) * .9, 0, -math.sin(t0 * 3.1) * .8)), p_.lerp(q_, t1) + Vector((math.sin(t1 * 5) * .9, 0, -math.sin(t1 * 3.1) * .8)), .12, cable, 6)
P("modular_industrial_pipes_01", (-3.0, 14.1, 0), yaw=180, scale=1.4, collide=True, grime=.6)
P("utility_box_01", (14.2, -13.8, 3.0), yaw=270, grime=.6); P("power_box_01", (-14.1, -13.0, 4.0), yaw=90, grime=.6)
for k, (lx, ly) in enumerate(((-14.4, -1.5), (-10.0, 14.2), (14.3, 11.5))):                 # leaking pipe joints: drip + puddle
    cyl(f"leak_pipe{k}", (lx - .0, ly - 1.4, 8.4), (lx, ly + 1.4, 8.4), .4, rust, 12, True)
    cyl(f"leak_drip{k}", (lx + (.4 if lx < 0 else -.4), ly, 8.0), (lx + (.4 if lx < 0 else -.4), ly, .05), .035, cable, 6)
    L.puddle(f"leak_pud{k}", (lx + (.4 if lx < 0 else -.4), ly, 0), (3.0, 2.2), yaw=k * 30, z=.05 + k * .0004)
# salvaged tech junk + barricade + generator
for k, (tx_, ty_, tz_, ty) in enumerate(((-11.2, 13.6, 0, 20), (-11.1, 13.7, 1.4, -35), (-12.0, 12.2, 0, 70))):
    P("television_02", (tx_, ty_, tz_), yaw=ty, grime=.7, collide=(tz_ == 0))
P("old_military_compressor", (3.2, 13.2, 0), yaw=180, collide=True, grime=.7)
P("portable_generator", (-1.0, -8.0, 0), yaw=100, collide=True, grime=.7)
P("old_drill_press", (-9.8, -13.2, 0), yaw=10, collide=True, grime=.7)
P("concrete_road_barrier", (13.0, -6.8, 0), yaw=90, collide=True, grime=.7)
P("old_military_crate", (13.3, -13.0, 0), yaw=70, collide=True, grime=.7); P("wooden_crate_01", (13.5, -13.1, 1.1), yaw=10, grime=.8)
P("industrial_storage_cart", (-7.0, -12.8, 0), yaw=0, collide=True, grime=.7) if False else None

# ================================================================ CANYON: neighbours, stacked slum floors, street (facade.py)
import facade as F
from mathutils import Matrix
k = F.kit()
cp = L.mat("cn_panels", "concrete_panels", over="dirty_concrete", over_amt=.25, seed=9, desat=.6, dark=.4, wet=.8, tint=(.92, .97, .93))
cpre = L.mat("cn_precast", "precast_concrete_wall", over="concrete_moss", over_amt=.15, seed=19, desat=.6, dark=.35, wet=.9)
cplate = L.mat("cn_plate", "metal_plate", seed=29, desat=.6, dark=.45, metal=.5, wet=.5)
cclad = L.mat("cn_clad", "rusty_painted_metal", seed=31, desat=.6, dark=.5, metal=.4, wet=.5)
cbox = L.mat("cn_box", "box_profile_metal_sheet", seed=33, desat=.6, dark=.45, metal=.5, wet=.4)
def new_objs(fn):
    before = set(bpy.data.objects); r = fn(); return r, [o for o in bpy.data.objects if o not in before]
W = []
TOPS = []
def tn(name, *a, **kw):
    w = F.tenement(name, *a, **kw); W.append(w); return w
tn("TL", -62, -20, -20, 22, 5, mat_wall=cp, seed=10, street_sides=("S",), side_faces=("S", "N", "E"))
tn("TR", 20, 62, -20, 22, 4, mat_wall=cpre, seed=11, street_sides=("S",), side_faces=("S", "N", "W"))
tn("O1", -62, -20, -90, -44, 4, mat_wall=cclad, seed=12, street_sides=("N",), side_faces=("N",))
tn("O2", -20, 20, -90, -44, 4, mat_wall=cplate, seed=13, street_sides=("N",), side_faces=("N",))
tn("O3", 20, 62, -90, -44, 5, mat_wall=cbox, seed=14, street_sides=("N",), side_faces=("N",))
# slum floors stacked on the garage roof (kit building lifted onto the roof slab)
sw, so_ = new_objs(lambda: tn("Stack", -9, 12, -11, 9, 2, mat_wall=cclad, seed=15, street_sides=("S",), side_faces=("S", "N", "E", "W")))
for o in so_: o.location.z += H + .6
for w in W:
    seed_ = sum(map(ord, w.name)) % 90
    if w.name != "Stack": F.balconies(f"Bal_{w.name}", w, density=.05, seed=seed_)
    F.ac_units(w, .07, seed=seed_, name=f"AC_{w.name}")
for w in W[:5]:
    x0_, x1_, y0_, y1_ = w.bbox; TOPS += F.roof_clutter(f"Roof_{w.name}", x0_, x1_, y0_, y1_, w.roof_z, seed=seed_, density=.3)["tops"]
for i, w in enumerate((W[0],)):
    f = w.frames.get("S") or w.frames.get("N")
    if f is not None: F.fire_escape(f"FE{i}", f, ((f.u0 + f.u1) / 2 - 6, (f.u0 + f.u1) / 2 + 6), (2, 4), wins=w, seed=i)
# wet street in front, built along +y then turned 90 degrees so it runs along x (garage front faces -y)
_, st_objs = new_objs(lambda: F.street("Street", -44, -20, -60, 60, walk=5.0, seed=3, cars=[(-32, -20, 80, "wreck")],, puddles=9, trash=4, rubble=2))
Rz = Matrix.Rotation(math.radians(90), 4, "Z")
for o in st_objs:
    o.location = Rz @ o.location; o.rotation_euler.z += math.radians(90)
# poles, cables, practical lights
atts = []
for j, x_ in enumerate((-30, 24)):
    atts += F.pole(f"Pole{j}", (x_, -22.4, .8), 36)
F.cables([(-30, -22.4, 34), (24, -22.4, 34)], [(24, -22.4, 34), (34, -22.4, 33)], sag=2.5, count=8, name="runS", seed=2, spread=1.2)
F.cables([(-30, -22.4, 33), (24, -22.4, 33)], [(-30, -44.2, 30), (24, -44.2, 31)], sag=3.0, count=8, name="cross", seed=1)
F.cables([(24, -22.4, 32)], [(-14, -16.5, H + .8)], sag=2.0, count=6, name="toGarage", seed=5, spread=.5)
F.cables([(-30, -22.4, 31)], [(-14, -16.5, H + .5)], sag=2.0, count=5, name="toGarage2", seed=6, spread=.5)
F.blade_sign("Garage", (-13.6, -16.0, 9.0), height=8.0, glyph_seed=5, normal=(0, -1, 0), light=130, strength=1.0)
F.blade_sign("TL1", (-30, -20.0, 19), height=9, glyph_seed=8, normal=(0, -1, 0), light=100, strength=1.0)
F.blade_sign("O2b", (6, -44.0, 22), height=9, glyph_seed=9, normal=(0, 1, 0), light=100, strength=1.0)
for i, (lx, ly, lz) in enumerate(((-22, -19.3, 12.0), (24, -19.3, 12.5))):
    F.lantern(f"l{i}", (lx, ly, lz), r=.9, light=90, strength=.9)
L.finalize()
gm = L.mat("g_ground", "dirty_concrete", over="concrete_moss", over_amt=.25, seed=33, desat=.6, dark=.3)
gr = L.box("ground_far", (0, 0, -4.1), (400, 400, 8.0), gm, collide=False, bevel=0); gr["render_only"] = True; gr.hide_set(False)
if "--diag" in sys.argv:
    for o in bpy.context.scene.objects:
        if o.type != "MESH": continue
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        lo = [min(c[i] for c in bb) for i in range(3)]; hi = [max(c[i] for c in bb) for i in range(3)]
        if lo[0] < 2 and hi[0] > -3 and lo[1] < -9 and hi[1] > -14 and hi[2] - lo[2] > 2.5 and hi[0] - lo[0] < 6:
            print("DIAG", o.name, [round(v, 1) for v in lo], [round(v, 1) for v in hi], [m.name for m in o.data.materials])
# lighting rigs used only for renders: raking cool smog sun + grey-green fill; warm light only from practical fixtures
if "--norender" not in sys.argv:
    sun = bpy.data.lights.new("sun_smog", "SUN"); sun.energy = 9; sun.angle = math.radians(4); sun.color = (.88, .95, .82)
    so = L._link(bpy.data.objects.new("sun_smog", sun)); so.rotation_euler = Vector((.14, .32, -.93)).to_track_quat("-Z", "Y").to_euler(); so["render_only"] = True
    CAMS = [("ext_street", (-38, -33, 4.5), (-2, -16, 9.0), 20),
            ("eye_bays_in", (0, 12, 4.5), (-2, -14, 4.5), 18),
            ("eye_pit", (-6.5, -9.5, 4.5), (-6.5, 12, -2.0), 18),
            ("eye_bench", (-6.0, -2.0, 4.5), (-14, 5.0, 3.6), 18),
            ("ext_bays", (6, -30, 4.5), (-2, -16, 5.5), 22)]
    only = [a.split("=")[1].split(",") for a in sys.argv if a.startswith("--cams=")]
    if only: CAMS = [c for c in CAMS if c[0] in only[0]]
    fog = F.fog((0, -20, 40), (260, 260, 200), .003); fm = fog.data.materials[0].node_tree.nodes["Volume Scatter"].inputs["Density"]
    am = F.flat("garage_avatar", (.015, .015, .018), .8)
    bpy.ops.mesh.primitive_cube_add(location=(-2.6, -5.0, 2.5)); av = bpy.context.active_object; av.scale = (1, .5, 2.5); av.name = "AVATAR_PROXY_5stud"; av.data.materials.append(am); av["render_only"] = True
    orig = L._cam; LENS = {}
    L._cam = lambda name, loc, look, lens=18, ortho=None: orig(name, loc, look, lens=LENS.get(name, lens), ortho=ortho)
    kw = dict(samples=24, res=(960, 540)) if FAST else dict(samples=48, res=(1280, 720))
    for lbl, loc, look, lens in CAMS:
        LENS[lbl] = lens; ext = lbl.startswith("ext")
        fm.default_value = .003 if ext else .0008
        sun.energy = 9 if ext else 4
        L.render(ID, cams=[(lbl, loc, look)], avatar=None, ambient=(.62, .66, .62) if ext else (.30, .33, .30), ambient_strength=1.3 if ext else 1.6, exposure=1.3 if ext else 1.5, haze=None, **kw)
L.export(ID)
