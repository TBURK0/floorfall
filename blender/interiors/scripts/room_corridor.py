"""Corridor_Service: ruined basement service corridor, 64 studs long, L-turn north at the east end.
Run: blender -b --factory-startup --python-exit-code 3 -P room_corridor.py [-- --norender] [-- --fast]
Main corridor interior x[-32,32] y[-4.5,4.5]; arm x[23,32] y[4.5,16]. Walls T=1.5.
"""
import sys, pathlib, math, random
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import bpy
from mathutils import Vector
import ilib as L
import numpy as np

ROOM = "Corridor_Service"
H, T = 11.0, 1.5
R = random.Random(5)
FAST = "--fast" in sys.argv

L.reset()
# ---------------------------------------------------------------- materials
floor = L.mat("cor_floor", "garage_floor", over="concrete_moss", over_amt=.22, wet=.5, seed=3, desat=.5, dark=.5, tint=(.92, 1.0, .9))
wlow = L.mat("cor_wall_low", "painted_concrete", over="concrete_moss", over_amt=.2, seed=5, desat=.45, dark=.7, tint=(.9, 1.0, .9))
wup = L.mat("cor_wall_up", "concrete_wall_008", over="concrete_moss", over_amt=.42, seed=8, desat=.45, dark=.55, tint=(.9, 1.0, .9))
ceil = L.mat("cor_ceiling", "dirty_concrete", over="concrete_moss", over_amt=.2, seed=2, dark=.6)
brick = L.mat("cor_brick", "red_brick_plaster_patch_02", seed=9, desat=.5, dark=.6)
rust = L.mat("cor_rust", "rusty_metal_02", seed=6, desat=.5, dark=.6, metal=.6)
cable = L.mat("cor_cable", "rusty_metal_02", seed=16, desat=.8, dark=.22)
debris = L.mat("cor_debris", "concrete_debris", over="rubble", over_amt=.5, seed=4, desat=.5, dark=.5)
rebar = L.mat("cor_rebar", "rebar_reinforced_concrete", seed=6)
curb = L.mat("cor_curb", "concrete_wall_008", seed=21, dark=.5)
moss = [L.decal_mat("cor_moss_a", "concrete_moss", seed=11, fade="bottom", amt=.5),
        L.decal_mat("cor_moss_b", "concrete_moss", seed=19, fade="bottom", amt=.35)]
stain = [L.decal_mat("cor_stain_a", "dirty_concrete", seed=12, fade="top", amt=.4, dark=.3),
         L.decal_mat("cor_stain_b", "dirty_concrete", seed=17, fade="top", amt=.55, dark=.35)]
rust_strip = L.decal_mat("cor_rust_strip", "rusty_metal_02", seed=22, fade="top", amt=.35, dark=.6)
grime_d = None
leaf = L.ivy_mat()
stem = L.prop_mat("weed_plant_02", "weed_plant_02", L._gltf_maps("weed_plant_02")["weed_plant_02"], desat=.4, dark=.6)


# ---------------------------------------------------------------- helpers
BUD = {"plastic_crate_01": 1000, "fern_02": 1500, "metal_jerrycan": 800, "trashbag": 1500, "weed_plant_02": 1200, "utility_box_01": 2500,
       "power_box_01": 2500, "industrial_caged_sconce": 2500, "old_tyre": 2000, "cement_bag": 1200, "caged_hanging_light": 3000, "moss_01": 800}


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
    L._proto[aid] = ob


seed_kit("industrial_caged_sconce", lambda n: n == "industrial_caged_sconce_a", 2500, grime=.5)
seed_kit("rollershutter_door", lambda n: n == "rollershutter_door", 3000, grime=.55)
seed_kit("metal_trash_can", lambda n: n.startswith("metal_trash_can") and "rust" not in n and "lid" not in n, 2500, grime=.6)


def P(aid, *a, **k):
    k.setdefault("budget", BUD.get(aid, 3000))
    return L.prop(aid, *a, **k)


def cyl(name, p0, p1, r, m, verts=16, ceiling=False):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d.length, location=(p0 + p1) / 2)
    ob = bpy.context.active_object; ob.name = name
    ob.rotation_mode = "QUATERNION"; ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    ob.data.materials.append(m); L.STATE["boxuv"].add(ob.name)
    if ceiling: ob["ceiling"] = True
    return ob


def soft_decal(name, base, seed, dark=.4, amt=1.0, desat=.3):
    """Blob decal with a soft irregular alpha edge (ilib.decal_mat 'blob' has hard rectangular edges)."""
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
    M["maps"] = __import__("json").dumps({"color": str(pa.relative_to(L.OUT)), "roughness": str(pr.relative_to(L.OUT)), "normal": str(pn.relative_to(L.OUT))})
    M["alpha"] = True; L._mats[name] = M
    return M


def hole2(ob, center, radius, seed=0, depth=None):
    """Smoother blast/collapse cutter than ilib.hole (finer ico sphere, low-frequency irregularity, fine chips)."""
    rnd = random.Random(seed)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1, location=center)
    c = bpy.context.active_object; c.name = f"cut_{ob.name}_{seed}"
    for v in c.data.vertices:
        d = v.co.normalized()
        v.co = d * (1 + .24 * math.sin(d.x * 3.1 + seed) * math.cos(d.z * 2.7 + seed * 1.3) + .14 * math.sin(d.y * 5.3 + seed * .7 + d.x * 2) + rnd.uniform(-.045, .045))
    c.scale = (radius, depth or radius, radius)
    c.hide_render = True; c.display_type = "WIRE"; c["cutter"] = True
    md = ob.modifiers.new("hole", "BOOLEAN"); md.object = c; md.operation = "DIFFERENCE"; md.solver = "EXACT"
    ob.modifiers.move(len(ob.modifiers) - 1, 0)
    return c


def cut_gaps(x0, x1, gaps):
    segs, x = [], x0
    for a, b in sorted(gaps):
        if a > x: segs.append((x, a))
        x = max(x, b)
    if x < x1: segs.append((x, x1))
    return segs


def pick(obs, x):
    return next(o for o in obs if abs(o.location.x - x) <= o.dimensions.x / 2 + .5 and o.dimensions.x > 1)


def hang_cable(name, a, b, sway=1.0, n=7, r=.12):
    a, b = Vector(a), Vector(b); pts = []
    for i in range(n + 1):
        t = i / n
        pts.append(a.lerp(b, t) + Vector((math.sin(t * 3.1) * sway, math.sin(t * 2.3) * sway * .5, 0)))
    for i in range(n):
        cyl(f"{name}_{i}", pts[i], pts[i + 1], r, cable, 8)


leaves = soft_decal("cor_leaves", "dry_decay_leaves", seed=13, dark=.8, amt=.95)
# ---------------------------------------------------------------- shell: floor + ceilings
L.box("floor", (-4, 6.25, -.5), (76, 39.5, 1), floor, bevel=0)
cm = L.box("ceil_main", (0, 0, H + .5), (67, 12, 1), ceil, bevel=0, collide=False); cm["ceiling"] = True
ca = L.box("ceil_arm", (27.5, 11.75, H + .5), (12, 11.5, 1), ceil, bevel=0, collide=False); ca["ceiling"] = True
cp = L.box("ceil_pocket", (16, 9.5, H + .5), (13.5, 8.5, 1), ceil, bevel=0, collide=False); cp["ceiling"] = True
cl = L.box("ceil_alcove", (-22, -9.5, H + .5), (8, 7, 1), ceil, bevel=0, collide=False); cl["ceiling"] = True
for n_, c_, s_ in (("a", (0, 0, H + .5), (67, 12, 1)), ("b", (27.5, 11.75, H + .5), (12, 11.5, 1)), ("c", (16, 9.5, H + .5), (13.5, 8.5, 1)), ("d", (-22, -9.5, H + .5), (8, 7, 1))):
    L.collider("ceiling_" + n_, c_, s_)
hole2(cm, (0, -2.2, H + .5), 3.8, seed=7, depth=3.2)        # ceiling collapse mid-corridor
hole2(cl, (-23.6, -7.4, H + .5), 1.3, seed=9, depth=1.3)
hole2(cp, (16.5, 9.2, H + .5), 2.4, seed=3, depth=2.0)      # pocket ceiling open to smog light

# ---------------------------------------------------------------- walls (lower painted band z0-4, raw concrete above)
DOOR_H = 7.5
S_OPEN = [(7, 6, 0, DOOR_H), (39.5, 5, 0, DOOR_H)]                # alcove x=-22 (w6), bricked x=10 (w5): offset = x_left + 33.5
N_OPEN = [(20.5, 5, 0, DOOR_H)]                                   # shutter x=-9 (w8)


def two_band(name, a, b, openings, trim=True, skirting=True, up_h=7):
    low = L.wall(name + "_lo", a, b, 4.0, T, wlow, openings=openings, trim=rust if trim else None, skirting=curb if skirting else None)
    up = L.wall(name + "_up", a, b, up_h, T, wup, openings=[(o, w, 0, t - 4.0) for o, w, bo, t in openings], z0=4.0)
    return low, up


s_lo, s_up = two_band("wall_S", (-32, -5.25), (32, -5.25), S_OPEN)
n_lo, n_up = two_band("wall_N", (-32, 5.25), (21.5, 5.25), N_OPEN)
w_lo, w_up = two_band("wall_Wend", (-32.75, -6), (-32.75, 6), [(3.5, 5, 0, DOOR_H)])
e_lo, e_up = two_band("wall_E", (32.75, -6), (32.75, 17.5), [])
aw_lo, aw_up = two_band("wall_armW", (22.25, 4.5), (22.25, 16), [])
an_lo, an_up = two_band("wall_armN", (21.5, 16.75), (32, 16.75), [(3.5, 5, 0, DOOR_H)])
L.door("door_west", (-32.75, 0, 3.75), 5, DOOR_H, yaw=90, leads_to="stairwell_west")
L.door("door_north", (27.5, 16.75, 3.75), 5, DOOR_H, yaw=0, leads_to="plant_hall")
L.door("door_alcove", (-22, -5.25, 3.75), 6, DOOR_H, yaw=0, leads_to="boiler_alcove")
L.door("door_shutter", (-9, 5.25, 3.75), 5, DOOR_H, yaw=0, leads_to="storage_closed")

# blasted hole through the north wall into a rubble-choked pocket room
for part in (n_lo, n_up):
    hole2(pick(part, 17), (17, 5.25, 3.7), 2.9, seed=21, depth=1.8)
L.wall("pocket_W", (10.25, 6), (10.25, 12), H, T, wup)
L.wall("pocket_B", (9.5, 12.75), (21.5, 12.75), H, T, wup)
for i, (c, r, k, a, b) in enumerate([((16.5, 8.4, 0), 3.6, 70, .6, 2.4), ((16.8, 8.6, .9), 2.8, 40, .5, 2.0),
                                      ((17.2, 8.8, 1.8), 1.8, 18, .5, 1.6), ((14, 10.5, 0), 2.2, 20, .4, 1.4)]):
    L.rubble(f"pocket_rub_{i}", c, r, k, debris, seed=40 + i, smin=a, smax=b)
L.rubble("blast_spill", (17, 2.9, 0), 2.2, 24, debris, seed=44, smin=.25, smax=1.1)
L.rubble("blast_spill2", (15, 3.6, 0), 1.6, 12, debris, seed=45, smin=.2, smax=.6)
L.floor_decal("leaves_blast", (17, 1.8, 0), (10, 4.5), leaves, z=.035, yaw=8)
L.floor_decal("leaves_blast2", (13, -.8, 0), (5, 3), leaves, z=.033, yaw=-30)

# bricked-up doorway (south, x=10): recessed brick fill with one knocked-out hole
bf = L.box("brick_fill", (10, -5.45, 3.4), (5, 1.0, 6.8), brick, bevel=.03)
L.hole(bf, (11.2, -4.9, 5.4), 1.1, seed=12, depth=1.4)
L.box("brick_rubble_base", (10, -4.0, .35), (3.6, 1.2, .7), debris, collide=False, bevel=.1)
L.rubble("brick_chunks", (10, -3.4, 0), 1.8, 14, debris, seed=47, smin=.2, smax=.7)

# rollershutter doorway, half raised (north, x=-9); dark storage wall just behind the gap underneath
sh = P("rollershutter_door", (-9, 5.25, 3.5))
sh.scale = (1.39, 1.0, .95)      # 5 wide x 7.6 tall panel, raised half way: 3.5-stud dark gap underneath
L.collider("shutter_block", (-9, 5.25, 3.75), (5, .8, DOOR_H))
L.box("shutter_backwall", (-9, 9.0, 5.5), (12, 1, 11), wup, bevel=0, collide=False)

# alcove (south, x=-22): 6 wide x 6 deep boiler/storage room, dark
L.box("alc_wL", (-25.5, -9.0, H / 2), (1, 6, H), wup)
L.box("alc_wR", (-18.5, -9.0, H / 2), (1, 6, H), wup)
L.box("alc_back", (-22, -12.5, H / 2), (8, 1, H), wup)
cyl("boiler_tank", (-22, -9.4, 1.3), (-22, -9.4, 6.3), 1.7, rust, 24)
L.box("boiler_base", (-22, -9.4, .65), (4.4, 4.4, 1.3), curb, bevel=.1, collide=False)
for bz in (2.4, 4.0, 5.6):
    cyl(f"boiler_band_{bz}", (-22, -9.4, bz), (-22, -9.4, bz + .22), 1.8, cable, 24)
L.box("boiler_hatch", (-22, -7.62, 2.2), (1.3, .25, 1.5), cable, collide=False, bevel=.05)
cyl("boiler_gauge", (-22.9, -7.75, 4.9), (-22.9, -7.4, 4.9), .3, cable, 14)
cyl("boiler_valve", (-21.2, -7.7, 3.4), (-21.2, -7.1, 3.4), .18, rust, 10)
cyl("boiler_cap", (-22, -9.4, 6.3), (-22, -9.4, 7.0), 1.0, rust, 16)
cyl("boiler_flue", (-22, -9.4, 7.0), (-22, -9.4, H + .2), .5, rust, 12)
cyl("boiler_out", (-22, -9.4, 4.2), (-24.4, -9.4, 4.2), .3, rust, 12)
cyl("boiler_up", (-24.4, -9.4, 4.2), (-24.4, -9.4, H), .3, rust, 12)
L.collider("boiler", (-22, -9.4, 3.6), (3.6, 3.6, 7.2))
P("barrel_03", (-24, -6.9, 0), yaw=30, collide=True, grime=.5)
P("plastic_crate_01", (-19.9, -11.3, 0), yaw=10, collide=True)
P("plastic_crate_01", (-19.8, -11.4, .9), yaw=35)
P("cement_bag", (-20, -7.0, 0), yaw=70, grime=.5)
P("cement_bag", (-19.6, -7.6, .6), yaw=20, grime=.5)
P("metal_jerrycan", (-24, -11.2, 0), yaw=-30, tilt=(0, 90))
L.puddle("puddle_alcove", (-22, -6.3, 0), (4.5, 2.6), yaw=15)

# ---------------------------------------------------------------- ceiling collapse (x~0, south side); path left clear y>-0.8
slab = L.box("slab_fallen", (-.8, -2.7, 2.2), (5.2, 3.0, .8), ceil, yaw=15, collide=False, bevel=.12)
slab.rotation_euler.x = .2
L.collider("collapse_pile", (0, -3.0, 1.4), (8, 3.8, 2.8))
for i, (cx, r) in enumerate([(-2.4, 1.6), (0.2, 1.6), (2.6, 1.5)]):
    for k, z in enumerate((0, .8, 1.5)):
        L.rubble(f"pile_{i}_{k}", (cx, -3.4, z), r * (1 - .25 * k), 26 - 6 * k, debris, seed=60 + i * 3 + k, smin=.5, smax=2.0)
L.rubble("pile_spill", (0, -1.2, 0), 2.6, 18, debris, seed=71, smin=.2, smax=.7)
L.rubble("pile_spill2", (-5.5, -2, 0), 2.0, 12, debris, seed=72, smin=.2, smax=.6)
L.rubble("pile_spill3", (5.5, -1.5, 0), 2.0, 12, debris, seed=73, smin=.2, smax=.6)
for i, (x, y, rx, ry) in enumerate([(-1.8, -1.2, .5, .3), (.9, -1.0, -.4, .35), (-.2, -1.9, .3, -.6)]):
    b = L.box(f"rebar_{i}", (x, y, H - .8), (.2, .2, 3.4), rebar, collide=False, bevel=0)
    b.rotation_euler = (rx, ry, 0)
for i, (x, y, l) in enumerate([(-1.7, -2.6, 8.5), (.6, -1.9, 7.0), (1.9, -3.0, 9.4), (-.5, -3.6, 6.0), (-2.6, -1.4, 5.0)]):
    st, lv = L.vine(f"vine_{i}", (x, y, H + 1.0), l, leaf, stem, seed=i + 3, leaves=int(l * 7), sway=1.4)

# dark vestibules beyond the two end doors (so the doorways do not open onto the void)
L.wall("vW_N", (-41.5, 5.25), (-33.5, 5.25), H, T, wup)
L.wall("vW_S", (-41.5, -5.25), (-33.5, -5.25), H, T, wup)
L.wall("vW_end", (-42.25, -6), (-42.25, 6), H, T, wup)
L.wall("vN_W", (22.25, 17.5), (22.25, 25), H, T, wup)
L.wall("vN_E", (32.75, 17.5), (32.75, 25), H, T, wup)
L.wall("vN_end", (21.5, 25.75), (33.5, 25.75), H, T, wup)
for nm, c_, s_ in (("vW", (-38, 0, H + .5), (9, 12, 1)), ("vN", (27.5, 21.5, H + .5), (12, 9, 1))):
    L.box("ceil_" + nm, c_, s_, ceil, bevel=0, collide=False)["ceiling"] = True
    L.collider("ceiling_" + nm, c_, s_)
L.rubble("vW_rub", (-38, 1.5, 0), 2.4, 14, debris, seed=81, smin=.3, smax=1.2)
L.rubble("vN_rub", (27, 22, 0), 2.4, 14, debris, seed=82, smin=.3, smax=1.2)
L.floor_decal("vW_leaves", (-37, -1, 0), (6, 5), leaves, z=.035, yaw=20)

# ---------------------------------------------------------------- overhead services
cyl("pipe1_a", (-32.5, -3.2, 9.2), (-15.4, -3.2, 9.2), .6, rust, 20, True)
cyl("pipe1_b", (-12.6, -3.2, 9.2), (31.5, -3.2, 9.2), .6, rust, 20, True)
cyl("pipe1_flange_a", (-15.4, -3.2, 9.2), (-15.0, -3.2, 9.2), .85, rust, 20, True)
cyl("pipe1_flange_b", (-12.6, -3.2, 9.2), (-13.0, -3.2, 9.2), .85, rust, 20, True)
cyl("pipe1_hang", (-12.6, -3.2, 9.2), (-11.0, -3.2, 6.6), .55, rust, 16, True)      # broken length sagging from the east half
cyl("pipe2", (-32.5, -2.0, 9.9), (31.5, -2.0, 9.9), .35, rust, 12, True)
cyl("pipe3_a", (-32.5, -4.0, 8.2), (-5.5, -4.0, 8.2), .45, rust, 16, True)
cyl("pipe3_drop", (-5.5, -4.0, 8.2), (-3.4, -3.9, 4.6), .45, rust, 16, True)          # torn down by the collapse
cyl("drip_stream", (-14.4, -3.2, 8.7), (-14.4, -3.2, .1), .035, cable, 6)
for x in range(-30, 32, 8):
    if abs(x) < 4: continue
    L.box(f"hanger_{x}", (x, -3.0, 10.55), (.45, 4.4, .3), rust, collide=False, bevel=.03)["ceiling"] = True
    for yy in (-4.0, -2.0):
        cyl(f"rod_{x}_{yy}", (x, yy, 10.55), (x, yy, H), .09, rust, 6, True)
for x0, x1 in ((-32.5, -6.5), (6.5, 31.5)):                                         # cable tray + cables
    xc, ln = (x0 + x1) / 2, x1 - x0
    for nm, c_, s_ in (("bot", (xc, 3.0, 10.1), (ln, 2.4, .12)), ("sa", (xc, 1.85, 10.35), (ln, .1, .5)), ("sb", (xc, 4.15, 10.35), (ln, .1, .5))):
        L.box(f"tray_{x0}_{nm}", c_, s_, rust, collide=False, bevel=.02)["ceiling"] = True
    for j, yy in enumerate((2.3, 2.8, 3.3, 3.8)):
        cyl(f"cab_{x0}_{j}", (x0, yy, 10.3), (x1, yy, 10.3), .13, cable, 8, True)
hang_cable("cab_drop1", (-6.5, 2.8, 10.3), (-3.8, 1.2, 1.5), sway=1.4)
hang_cable("cab_drop2", (-6.5, 3.3, 10.3), (-5.6, 3.0, 2.2), sway=.9)
hang_cable("cab_drop3", (6.5, 2.3, 10.3), (7.4, .6, 3.5), sway=-.8)

# ---------------------------------------------------------------- weathering decals
S_GAPS = [(-25, -19), (7.5, 12.5)]; N_GAPS = [(-11.5, -6.5), (14, 20)]
for wi, (y, side, gaps, x1) in enumerate([(-4.5, 1, S_GAPS, 32), (4.5, -1, N_GAPS, 23)]):
    for si, (a, b) in enumerate(cut_gaps(-32, x1, gaps)):
        x = a
        while x < b - 2:
            ln = min(R.uniform(5, 12), b - x)
            if R.random() > .25:
                L.strip(f"moss_{wi}_{si}_{int(x)}", (x, y), (x + ln, y), 0, R.uniform(1.8, 3.4), moss[R.randrange(2)], off=.14, side=side)
            x += ln + R.uniform(0, 4)
        x = a
        while x < b - 2:
            ln = min(R.uniform(6, 14), b - x)
            L.strip(f"stain_{wi}_{si}_{int(x)}", (x, y), (x + ln, y), H - R.uniform(4, 6.5), 6.5, stain[R.randrange(2)], off=.06, side=side)
            x += ln + R.uniform(0, 3)
L.strip("rust_under_pipe", (-19, -4.5), (-9, -4.5), 2.5, 8.5, rust_strip, off=.08, side=1)
L.strip("stain_drip", (-17, -4.5), (-12, -4.5), 0, 9, stain[1], off=.09, side=1)
for nm, a, b, side in (("moss_armW", (23, 6), (23, 16), -1), ("moss_armE", (32, 6), (32, 16), 1), ("moss_armE0", (32, -4.5), (32, 4.5), 1), ("moss_endW", (-32, -4.5), (-32, 4.5), -1)):
    L.strip(nm, a, b, 0, 3, moss[R.randrange(2)], off=.14, side=side)
    L.strip(nm.replace("moss", "stain"), a, b, H - 5.5, 5.5, stain[R.randrange(2)], off=.06, side=side)

grime_d = soft_decal("cor_grime", "dirty_concrete", seed=25, dark=.2, amt=.75)
for i, (x, y, w, d_, yw) in enumerate([(-24, 1.5, 9, 5, 20), (-10, -2, 8, 4, -15), (6, 1, 10, 5, 70), (20, 0, 9, 6, 5), (-30, -1, 5, 6, 0), (27, 3, 8, 6, 30), (27, 11, 7, 7, 80)]):
    L.floor_decal(f"grime_{i}", (x, y, 0), (w, d_), grime_d, z=.025 + i * .0004, yaw=yw)
# puddles (wet floor)
for i, (x, y, w, d_, yw) in enumerate([(-14.4, -3.0, 5.5, 3.6, 10), (-27, -1.0, 4, 2.6, 40), (-6, 2.0, 5.5, 2.8, -10), (3.5, 2.5, 6, 2.6, 5),
                                       (13, -.5, 7, 3.6, 20), (-20.5, 2.5, 4.5, 2.2, 0), (25, 0.5, 5.5, 4, 35), (27, 10, 4, 5, 70),
                                       (-1.5, -0.6, 3.5, 1.6, 10), (19, 2.8, 5, 2.2, -5), (-31, 0, 2.6, 5, 0)]):
    L.puddle(f"puddle_{i}", (x, y, 0), (w, d_), yaw=yw, z=.04 + i * .0004)

# ---------------------------------------------------------------- props
P("utility_box_01", (-17.5, 3.8, 3.2), yaw=0, grime=.5)
P("power_box_01", (-25, 3.85, 3.3), yaw=0, scale=1.2, grime=.5)
P("fire_alarm", (-14.8, 4.42, 5.5), yaw=0, scale=2.2)
P("utility_box_01", (2.8, -3.8, 2.8), yaw=180, grime=.6)
P("modular_industrial_pipes_01", (17.0, -3.6, 0), yaw=180, scale=1.5, collide=True, budget=5000, grime=.5)
P("power_box_01", (30.5, -4.0, 2.6), yaw=180, grime=.5)
P("WetFloorSign_01", (-12.4, -1.3, 0), yaw=25)
P("metal_trash_can", (12.5, 3.2, 0), yaw=20, collide=True, budget=3000, grime=.6)
P("metal_trash_can", (20.5, 2.9, .35), yaw=-30, tilt=(0, 70), grime=.6)
P("plastic_crate_01", (-30.4, -3.6, 0), yaw=5, collide=True)
P("plastic_crate_01", (-30.3, -3.5, .9), yaw=40)
P("plastic_crate_01", (-28.6, -3.8, 0), yaw=-15, collide=True)
P("cement_bag", (-16.5, 3.2, 0), yaw=100, collide=True, grime=.5)
P("cement_bag", (-15.5, 2.8, 0), yaw=70, grime=.5)
P("cement_bag", (-16.2, 3.0, .6), yaw=15, grime=.5)
P("old_tyre", (7.5, -3.2, .25), yaw=0, tilt=(90, 0), grime=.5)
P("old_tyre", (-26.5, 2.8, .25), yaw=60, tilt=(90, 0), grime=.5)
P("metal_jerrycan", (-5, 3.8, 0), yaw=15, tilt=(0, 90))
P("metal_jerrycan", (23.5, -3.8, 0), yaw=200, collide=True)
P("trashbag", (4.4, 3.7, 0), yaw=70)
P("trashbag", (26.0, 14.8, 0), yaw=-20)
P("trashbag", (-20.0, -4.0, 0), yaw=150, scale=.8)
# fixtures: two lit lamps, far apart; one dead sconce
la = P("caged_hanging_light", (-29, 0, H - 2.5), yaw=0, grime=.4); la["ceiling"] = True
L.light("lamp_west", (-29, 0, H - 2.0), power=5200, radius=.6)
P("industrial_caged_sconce", (31.65, 0, 5.6), yaw=-90, grime=.4)
L.light("lamp_east", (31.0, 0, 6.3), power=4200)
P("industrial_caged_sconce", (7.5, 4.15, 6.6), yaw=0, tilt=(8, 0), grime=.7)   # dead, unlit
# plants
for i, (x, y, s) in enumerate([(-3.5, -1.0, .9), (1.6, -.9, 1.0), (16.5, 2.0, .9), (15, 4.0, .8), (27, 15.0, .8)]):
    P("fern_02", (x, y, 0), yaw=i * 70, scale=s, budget=2500, wet=.2)
for i, (x, y) in enumerate([(-2.0, -1.2), (13.5, 3.8), (21.8, 2.6)]):
    P("weed_plant_02", (x, y, 0), yaw=i * 50, budget=2500)
for i, (x, y) in enumerate([(-30, 3.9), (-9, -3.9), (-1, 3.9), (21, -3.9), (27, 5.0), (30.5, 15.5), (-18, -3.9)]):
    P("moss_01", (x, y, 0), yaw=i * 90, scale=1.6)
for x, y in [(-20, 0.5), (-8, -1.5), (9, 1.5), (22, 3.5), (29, 8)]:
    L.rubble(f"litter_{x}", (x, y, 0), 2.0, 5, debris, seed=int(abs(x)) + 90, smin=.2, smax=.6)
L.spawn((-29.5, 1.5, 0), yaw=270)
L.note("Collapse at x 0: pile+slab collider fills y[-4.9,-1.1]; walkable gap y[-1.1,4.5] (5.6 studs). Ceiling hole is capped by a collider at z=11.")
L.note("North wall blast hole (x 17) and bricked door (x 10) and shutter door (x -9) are visual/blocked: solid colliders. Pocket room behind the hole is unreachable.")
L.note("Corridor ends: west door (-32.75, 0) and north arm door (27.5, 16.75). Alcove (x -22) is open, 6 deep.")

L.finalize()
if "--norender" not in sys.argv:
    for nm, loc, sz, en in (("smog_collapse", (0, -2.2, H + 2.5), 5, 2600), ("smog_pocket", (16.5, 9.2, H + 2.5), 3.5, 1800), ("smog_alcove", (-23.6, -7.4, H + 2.5), 2.5, 1300)):  # render-only smog daylight through the holes
        a_ = bpy.data.lights.new(nm, "AREA"); a_.shape = "DISK"; a_.size = sz; a_.energy = en; a_.color = (.72, .84, .72)
        L._link(bpy.data.objects.new(nm, a_)).location = loc
    kw = dict(samples=24, res=(960, 540)) if FAST else {}
    CAMS = [("eye_west", (-31, 1.0, 4.5), (32, -.5, 4.3)),
            ("eye_east", (30.5, 2.0, 4.5), (-32, -.5, 4.3)),
            ("eye_arm", (27.5, 15.0, 4.5), (27.5, -3, 4.0)),
            ("eye_collapse", (-12, 2.4, 4.5), (0, -2.4, 3.6)),
            ("eye_blast", (15, -2.2, 4.5), (17, 6, 3.6)),
            ("eye_alcove", (-20, 0.5, 4.5), (-22, -10, 3.4)),
            ("eye_lampA", (-21, 2.5, 4.5), (-29, 0, 8.0)),
            ("eye_shutter", (-9, -1.5, 4.5), (-9, 5, 4.0))]
    only = [a.split("=")[1].split(",") for a in sys.argv if a.startswith("--cams=")]
    if only: CAMS = [c for c in CAMS if c[0] in only[0]]
    L.render(ROOM, cams=CAMS, top=(-4, 6, 80), avatar=(0.5, 1.8), ambient_strength=4.5, exposure=1.5, **kw)
L.export(ROOM)
