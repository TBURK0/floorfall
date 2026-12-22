"""Room: ruined concrete apartment-block stairwell, one storey switchback (floor 0 -> floor 13).
Run: blender -b --factory-startup --python-exit-code 3 -P room_stairwell.py [-- --norender] [-- --props]
Shaft interior x -11..11, y -8..8. Flight 1 (y -8..-2) climbs +x to the mid-landing (x>6.7, z 6.5), flight 2
(y 2..8) climbs -x to the upper landing (x<-5.2, z 13). Open well y -2..2 between the flights.
"""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import bpy, json
import numpy as np
from mathutils import Vector, Euler, Matrix
import ilib as L

ROOM = "Stairwell_Concrete"
H, TW = 26.0, 1.4                       # ceiling underside, wall thickness
X0, X1, Y0, Y1 = -11.0, 11.0, -8.0, 8.0
RISE, TREAD = 0.8125, 1.7               # 16 risers = 13 studs
A = -5.2                                # flight 1 first riser x
XM = A + 7 * TREAD                      # 6.7: mid-landing starts
ZM, ZU = 8 * RISE, 16 * RISE            # 6.5 / 13.0
SLOPE = math.degrees(math.atan2(RISE, TREAD))

L.reset()


def soft_decal(name, base, seed, amt, desat=.6, dark=.5):
    """Like ilib.decal_mat(fade='blob') but with a noisy radial vignette so the patch has no hard rectangular edge."""
    if name in L._mats:
        return L._mats[name]
    alb, rough, nor = L._texset(base)
    n = L.noise(seed, 6) * .7 + L.noise(seed + 5, 24) * .3
    yy, xx = np.mgrid[-1:1:L.TEX * 1j, -1:1:L.TEX * 1j].astype(np.float32); r = np.sqrt(xx ** 2 + yy ** 2)
    vig = L._ss(.98, .4, r + (L.noise(seed + 9, 3) - .5) * .55)
    a = L._ss(.3, .55, n * (1 + amt)) * vig
    rgba = np.concatenate([L.grade(alb, desat, dark), a[..., None]], 2)
    pa, ia = L._save(rgba, f"{name}_albedo")
    pr, ir = L._save(np.repeat(rough[..., None], 3, 2), f"{name}_roughness", True)
    pn, inn = L._save(nor, f"{name}_normal", True)
    M = L._material(name, ia, ir, inn, alpha=True)
    M["maps"] = json.dumps({"color": str(pa.relative_to(L.OUT)), "roughness": str(pr.relative_to(L.OUT)), "normal": str(pn.relative_to(L.OUT))})
    M["alpha"] = True
    L._mats[name] = M
    return M

wallm = L.mat("stw_wall", "concrete_wall_008", over="concrete_moss", over_amt=.28, wet=.5, seed=5, desat=.45, dark=.7, tint=(.93, 1.0, .93))
wall2 = L.mat("stw_wall2", "painted_concrete", over="dirty_concrete", over_amt=.5, wet=.4, seed=9, desat=.5, dark=.62, tint=(.92, 1.0, .92))
stepm = L.mat("stw_step", "brushed_concrete", over="concrete_moss", over_amt=.4, wet=.7, seed=12, desat=.55, dark=.5, tint=(.93, 1.0, .93))
floorm = L.mat("stw_floor", "damaged_concrete_floor", over="concrete_moss", over_amt=.22, wet=.7, seed=3, desat=.7, dark=.55, tint=(.9, 1.0, .92))
slabm = L.mat("stw_slab", "dirty_concrete", over="concrete_moss", over_amt=.3, wet=.5, seed=14, desat=.75, dark=.55, tint=(.9, 1.0, .92))
ceil = L.mat("stw_ceiling", "painted_concrete", over="dirty_concrete", over_amt=.55, seed=2, desat=.5, dark=.55)
debris = L.mat("stw_debris", "concrete_debris", over="rubble", over_amt=.5, seed=4, dark=.7)
rust = L.mat("stw_rust", "rusty_metal_02", seed=6, metal=.3, desat=.7, dark=.36, tint=(.92, .93, .9), rough_add=.15)
rebar = L.mat("stw_rebar", "rebar_reinforced_concrete", seed=6, dark=.8)
moss_strip = L.decal_mat("stw_moss_strip", "concrete_moss", seed=11, fade="bottom", amt=.55)
stain_a = L.decal_mat("stw_stain_a", "dirty_concrete", seed=12, fade="top", amt=.45, dark=.32)
stain_b = L.decal_mat("stw_stain_b", "dirty_concrete", seed=22, fade="top", amt=.75, dark=.28)
moss_blob = soft_decal("stw_moss_blob", "concrete_moss", 31, amt=.3, desat=.35, dark=.7)
leaves = soft_decal("stw_leaves", "dry_decay_leaves", 13, amt=-.1, desat=.72, dark=.42)
leaf = L.ivy_mat()
stem = L.prop_mat("weed_plant_02", "weed_plant_02", L._gltf_maps("weed_plant_02")["weed_plant_02"], desat=.4, dark=.6)


def cyl(name, p, q, r, m, verts=10):
    p, q = Vector(p), Vector(q); d = q - p
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d.length, location=(p + q) / 2)
    ob = bpy.context.active_object; ob.name = name
    ob.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    ob.data.materials.append(m)
    for pl in ob.data.polygons: pl.use_smooth = True
    uv = ob.data.uv_layers.active
    if uv:
        k = max(1.0, d.length / 1.2)
        for l in uv.data: l.uv = (l.uv[0], l.uv[1] * k)
    return ob


def kit_prop(key, aid, keep, budget=3000, **weather):
    """Poly Haven 'kit' glTFs hold several variants/parts laid side by side: keep only the named nodes and register
    the result as prototype `key` for L.prop(). (Same pipeline as ilib._prototype.)"""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(next((L.RAW / aid).glob("*.gltf"))))
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH" and o.name.split(".")[0] in keep]
    for o in [o for o in new if o not in meshes]:
        bpy.data.objects.remove(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes: o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    if len(meshes) > 1: bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.scale = [v * L.S for v in ob.scale]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    import numpy as np
    vs = np.array([v.co[:] for v in ob.data.vertices]); lo, hi = vs.min(0), vs.max(0)
    ob.data.transform(Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2])))
    maps = L._gltf_maps(aid)
    for slot in ob.material_slots:
        base = slot.material.name.split(".")[0] if slot.material else next(iter(maps))
        k = base if base in maps else next(iter(maps))
        slot.material = L.prop_mat(aid, k, maps[k], **weather)
    ob.name = f"proto_{key}"; ob.hide_render = True; ob.hide_viewport = True
    ob.users_collection[0].objects.unlink(ob)
    L._proto[key] = ob


kit_prop("sconce_a", "industrial_caged_sconce", {"industrial_caged_sconce_a"}, grime=.3)
kit_prop("trashcan_rust", "metal_trash_can", {"metal_trash_can_rust", "metal_trash_can_rust_handle_left", "metal_trash_can_rust_handle_right"}, grime=.5)


# ------------------------------------------------------------------ shell
L.box("floor", (0, 0, -.5), (X1 - X0 + 2 * TW, Y1 - Y0 + 2 * TW, 1), floorm, bevel=0)
c = L.box("ceiling", (0, 0, H + .5), (X1 - X0 + 2 * TW, Y1 - Y0 + 2 * TW, 1), ceil, bevel=0)
c["ceiling"] = True

xw, xe, ys, yn = X0 - TW / 2, X1 + TW / 2, Y0 - TW / 2, Y1 + TW / 2
# west: ground door (opens to the corridor) beside flight 1, upper door beside the upper landing end of flight 2
L.wall("wall_W0", (xw, Y0), (xw, Y1), ZU, TW, wallm, openings=[(.75, 5.5, 0, 7.5)], trim=rust)
L.wall("wall_W1", (xw, Y0), (xw, Y1), ZU, TW, wall2, openings=[(9.75, 5.5, 0, 7.5)], z0=ZU, trim=rust)
L.door("door_ground", (X0 - TW / 2, -4.5, 3.75), 5.5, 7.5, yaw=90, leads_to="corridor")
L.door("door_upper", (X0 - TW / 2, 4.5, ZU + 3.75), 5.5, 7.5, yaw=90, leads_to="upper_corridor")
wallN = L.wall("wall_N", (X0 - TW, yn), (X1 + TW, yn), H, TW, wallm)
wallS = L.wall("wall_S", (X0 - TW, ys), (X1 + TW, ys), H, TW, wall2)
L.hole(wallS[0], (-3.6, ys, 8.6), 2.3, seed=11, depth=3)          # second, smaller breach (south wall): lets daylight reach the stair base

L.wall("wall_E", (xe, Y0), (xe, Y1), H, TW, wall2)
L.hole(wallN[0], (3.2, yn, 18.2), 3.3, seed=7, depth=3)          # jagged breach in the north wall: smog light

# ------------------------------------------------------------------ stairs
for i in range(1, 8):                                  # flight 1
    x0 = A + TREAD * (i - 1); z = RISE * i
    L.box(f"f1_step{i}", (x0 + TREAD / 2, -5, z / 2), (TREAD, 6, z), stepm, collide=False, bevel=.07)
for i in range(9, 16):                                 # flight 2
    x1 = XM - TREAD * (i - 9); z = RISE * i
    L.box(f"f2_step{i}", (x1 - TREAD / 2, 5, z / 2), (TREAD, 6, z), stepm, collide=False, bevel=.07)
L.box("landing_mid", ((XM + X1) / 2, 0, ZM / 2), (X1 - XM, 16, ZM), slabm, bevel=.12)
slab = L.box("landing_upper", ((X0 + A) / 2, 0, ZU - .6), (A - X0, 16, 1.2), slabm, bevel=.14)
L.hole(slab, (A + .1, -2.7, ZU - .35), 1.5, seed=3)                        # chipped corner above the broken rail
L.box("column", (-6.3, 0, (ZU - 1.2) / 2), (1.7, 1.7, ZU - 1.2), wallm, bevel=.1)
L.box("beam", (-4.6, 0, ZU - 1.7), (1.4, 4.0, 1.0), slabm, bevel=.08, collide=False)  # bracket under the landing nose

rl = math.hypot(XM - A, ZM - RISE)                                          # ramp colliders, one per flight
L.collider("ramp_flight1", ((A + XM) / 2, -5, (RISE + ZM) / 2 - .25), (rl, 6, .5), yaw=0, kind="ramp")
L.STATE["colliders"][-1]["pitch_deg"] = SLOPE
L.collider("ramp_flight2", ((A + XM) / 2, 5, (RISE * 9 + ZU) / 2 - .25), (rl, 6, .5), yaw=180, kind="ramp")
L.STATE["colliders"][-1]["pitch_deg"] = SLOPE
L.note(f"Stairs: 16 risers of {RISE} studs, treads {TREAD}, width 6. Flight 1 y -8..-2 climbs +x from x={A} (z .8125) to the mid-landing "
       f"x={XM} (z {ZM}); flight 2 y 2..8 climbs -x from x={XM} (z {RISE*9:.4f}) to the upper landing x={A} (z {ZU}).")
L.note(f"ramp colliders: size=[slope length, width, thickness]; surface tilts {SLOPE:.1f} deg about the width axis and rises toward the "
       "collider's local +x (flight 1 yaw 0 = rises +x; flight 2 yaw 180 = rises -x). Collider centre is 0.25 below the nose line. "
       "'pitch_deg' key holds the angle.")

# ------------------------------------------------------------------ handrail (pipe + posts, rusty steel)
RH, MH = 3.0, 1.5
Y1R, Y2R = -2.3, 2.3
top_pts = []
for i in (1, 3, 5, 7):
    top_pts.append(Vector((A + TREAD * (i - .5), Y1R, RISE * i)))
top_pts.append(Vector((6.4, Y1R, ZM)))
f2 = [Vector((XM - TREAD * (i - 8) + TREAD / 2, Y2R, RISE * i)) for i in (9, 11, 13, 15)]


def post(base, tilt=None, h=RH, r=.13):
    base = Vector(base); top = base + Vector((0, 0, h)) + (Vector(tilt) if tilt else Vector())
    cyl("post", base, top, r, rust, 8)
    return top


def rail(p, q, mid=True, r=.15):
    cyl("rail", p, q, r, rust)
    if mid: cyl("midrail", p - Vector((0, 0, RH - MH)), q - Vector((0, 0, RH - MH)), r * .75, rust, 8)


def poly(pts, skip=(), bent=None):
    """posts at each pt (bases), rails between consecutive tops. skip: segment indexes with no rail."""
    tops = []
    for k, b in enumerate(pts):
        t = bent.get(k) if bent else None
        tops.append(post(b, t))
    for k in range(len(pts) - 1):
        if k not in skip: rail(tops[k], tops[k + 1])
    return tops


# flight 1 rail and mid-landing edge rail, intact
b1 = [Vector((p.x, p.y, p.z)) for p in top_pts]
poly(b1 + [Vector((6.4, 0.0, ZM)), Vector((6.4, Y2R, ZM))])
# flight 2: step 11 -> 13 is bent/missing
b2 = [Vector((6.4, Y2R, ZM))] + f2 + [Vector((-5.5, Y2R, ZU))]
bend = {3: (-.4, -1.5, -1.6)}                                    # post at step 13 bent over the well
tops = poly(b2, skip=(3,), bent=bend)
cyl("rail_dangle", tops[2], tops[2] + Vector((-1.6, -1.3, -1.5)), .15, rust)  # top rail hangs off post 11
cyl("rail_dangle2", tops[3] + Vector((.9, .1, -.1)), tops[3] + Vector((-.2, -.3, 0)), .15, rust)  # short stub off the bent post
# upper landing edge (x=-5.5, y 2.3 -> -7.7); section y -1 .. -4.3 torn out
edge = [Vector((-5.5, Y2R, ZU)), Vector((-5.5, -1.0, ZU)), Vector((-5.5, -4.4, ZU)), Vector((-5.5, -7.7, ZU))]
et = [post(edge[0]), post(edge[1], tilt=(1.2, .3, -.9)), post(edge[2], h=.9), post(edge[3])]
rail(et[0], et[1])
cyl("rail_edge_hang", et[3], et[3] + Vector((0, 3.1, -1.1)), .15, rust)
cyl("rail_edge_hang2", et[3] - Vector((0, 0, 1.5)), et[3] - Vector((0, 0, 1.5)) + Vector((0, 2.6, -.7)), .11, rust, 8)
# fallen pieces
cyl("fallen_rail", (-3.8, -.6, .28), (.2, .9, .2), .15, rust)
cyl("fallen_post", (-4.6, 1.2, .2), (-3.2, 1.8, 2.7), .13, rust)
cyl("fallen_post2", (-2.6, -.4, .2), (-1.5, .1, .25), .13, rust)
cyl("fallen_post3", (RISE, -1.0, .15), (1.2, -1.1, 2.2), .13, rust)
cyl("fallen_post4", (5.2, 1.6, .2), (4.2, 1.2, 1.9), .13, rust)
for i, (x, y, z) in enumerate([(-5.5, -4.4, ZU + .9), (-5.5, -4.4, ZU + .85)]):          # jagged rebar poking from stump + notch
    b = L.box(f"rebar_{i}", (x + .05 * i, y + .1 * i, z + .7), (.14, .14, 1.9), rebar, collide=False, bevel=0)
    b.rotation_euler = (.35 * (1 - i), .3 * i, 0)
for i, (x, y, z, rx, ry) in enumerate([(-5.15, -2.6, ZU - .1, .5, .3), (-5.0, -3.4, ZU - .4, -.4, .6), (A + .3, -1.9, ZU - .9, .3, 0)]):
    b = L.box(f"rebar_notch{i}", (x, y, z), (.12, .12, 2.1), rebar, collide=False, bevel=0)
    b.rotation_euler = (rx, ry, .4 * i)

# ------------------------------------------------------------------ rubble, broken chunks
L.rubble("rubble_well", (-3.6, 0, 0), 3.2, 22, debris, seed=3, smin=.4, smax=1.6)
L.rubble("rubble_gap_flight2", (1.5, 0, 0), 2.6, 12, debris, seed=8, smin=.3, smax=.9)
L.rubble("rubble_f1_step1", (A + .85, -4.2, RISE), 1.8, 7, debris, seed=11, smin=.25, smax=.7)
L.rubble("rubble_f1_step4", (A + TREAD * 3.5, -5.5, RISE * 4), 1.5, 6, debris, seed=14, smin=.2, smax=.6)
L.rubble("rubble_f2_step12", (XM - TREAD * 4.5, 4.3, RISE * 12), 1.3, 5, debris, seed=15, smin=.2, smax=.5)
L.rubble("rubble_mid", (9.6, -1.5, ZM), 1.6, 8, debris, seed=16, smin=.2, smax=.7)
L.rubble("rubble_upper", (-9.5, -5.5, ZU), 1.8, 9, debris, seed=17, smin=.2, smax=.8)
L.rubble("rubble_ground_door", (-8.2, -5.6, 0), 1.8, 8, debris, seed=18, smin=.2, smax=.7)
L.rubble("rubble_under_hole", (3.2, 5.0, RISE * 10 - .0), 1.6, 8, debris, seed=19, smin=.2, smax=.6)
L.box("slab_chunk", (-2.6, -.3, .5), (2.6, 1.8, .9), slabm, yaw=22, collide=False, bevel=.1).rotation_euler.x = .12  # fallen landing corner
L.box("slab_chunk2", (-6.8, -.4, .35), (1.3, 1.0, .65), slabm, yaw=-35, collide=False, bevel=.1)

# ------------------------------------------------------------------ weathering decals
runs = [((X0, Y0), (X0, Y1), -1), ((X1, Y0), (X1, Y1), 1), ((X0, Y1), (X1, Y1), -1), ((X0, Y0), (X1, Y0), 1)]
for i, (a, b, s) in enumerate(runs):
    L.strip(f"moss_g{i}", a, b, 0, 3.4, moss_strip, side=s)
    L.strip(f"stain_t{i}", a, b, H - 10, 10, stain_a if i % 2 else stain_b, side=s)
L.strip("stain_hole", (-.8, Y1), (6.6, Y1), 8.0, 11, stain_b, side=-1)
L.strip("stain_hole2", (1.8, Y1), (4.9, Y1), 5.0, 8, stain_a, side=-1)
L.strip("moss_mid_E", (X1, Y0), (X1, Y1), ZM, 3.0, moss_strip, side=1)
L.strip("moss_mid_N", (XM, Y1), (X1, Y1), ZM, 3.0, moss_strip, side=-1)
L.strip("moss_mid_S", (XM, Y0), (X1, Y0), ZM, 3.0, moss_strip, side=1)
L.strip("moss_up_W", (X0, Y0), (X0, Y1), ZU, 3.0, moss_strip, side=-1)
L.strip("moss_up_N", (X0, Y1), (A, Y1), ZU, 3.0, moss_strip, side=-1)
L.strip("moss_up_S", (X0, Y0), (A, Y0), ZU, 3.0, moss_strip, side=1)
L.strip("moss_slab_edge", (A, Y0), (A, 2.0), ZU - 1.2, 1.2, moss_strip, off=.06, side=-1)   # landing slab front edge
L.strip("moss_slab_edge2", (A, Y0), (A, 2.0), ZU - 1.2, 1.2, moss_strip, off=.07, side=-1)
L.strip("moss_steps_S", (A, Y0), (XM, Y0), 0, 1.4, moss_strip, side=1)
L.strip("moss_f2_side", (A, 2.0), (XM, 2.0), 0, 2.6, moss_strip, side=-1)  # flight side faces
L.strip("moss_f1_side", (A + TREAD, -2.0), (XM, -2.0), 0, 1.5, moss_strip, side=1)
L.strip("stain_f2_side", (A, 2.0), (XM - 2, 2.0), 3.0, 6.0, stain_a, side=-1)
L.floor_decal("moss_ground_door", (-9.3, -1.5, 0), (4.8, 3.2), moss_blob, z=.035, yaw=20)
L.floor_decal("moss_ground_well", (-1.0, 1.2, 0), (6.5, 3.0), moss_blob, z=.036, yaw=-8)
L.floor_decal("moss_up", (-9.4, 6.3, ZU), (4.2, 3.0), moss_blob, z=ZU + .03, yaw=35)
L.floor_decal("moss_mid", (10.2, 5.8, ZM), (3.4, 3.0), moss_blob, z=ZM + .03, yaw=-12)
L.floor_decal("leaves_ground", (-8.4, 2.5, 0), (5.5, 6.0), leaves, z=.03, yaw=15)
L.floor_decal("leaves_well", (3.8, -.2, 0), (7.0, 3.4), leaves, z=.03, yaw=-10)
L.floor_decal("leaves_mid", (9.0, -.3, ZM), (4.0, 7.0), leaves, z=ZM + .035, yaw=80)
L.floor_decal("leaves_up", (-8.2, -.5, ZU), (4.5, 6.0), leaves, z=ZU + .035, yaw=-30)
for i, (x, y) in enumerate([(2.4, 3.2), (0.0, 4.5)]):          # leaves drifted onto flight 2 steps under the breach
    L.floor_decal(f"leaves_f2_{i}", (x, y, 0), (2.8, 2.4), leaves, z=RISE * (9 + i * 3) + .035, yaw=i * 50)

L.puddle("puddle_ground", (-8.6, -4.5), (5.5, 3.6), yaw=15)
L.puddle("puddle_well", (.8, -.1), (5.4, 3.0), yaw=-8)
L.puddle("puddle_mid", (8.8, 3.2), (3.3, 2.8), yaw=40, z=ZM + .04)
L.puddle("puddle_up", (-8.8, 4.0), (2.8, 2.2), yaw=-20, z=ZU + .04)

# vines through/around the breach
for i, (x, z, l) in enumerate([(1.6, 18.4, 7.5), (3.0, 21.2, 9.5), (5.0, 19.6, 6.0), (4.2, 15.2, 4.0), (2.2, 15.6, 5.4)]):
    L.vine(f"vine_{i}", (x, Y1 - .3, z), l, leaf, stem, seed=i, leaves=int(l * 7), sway=.9, leaf_size=.85)

# ------------------------------------------------------------------ props
def wall_prop(aid, loc, yaw, **kw):
    return L.prop(aid, loc, yaw=yaw, **kw)


L.prop("sconce_a", (-8.5, Y0 + .02, ZU + 7.0), yaw=180, scale=1.9)
panel = L.prop("mounted_fluorescent_lights", (X1 - .45, 2.0, ZM + 8.0), budget=1500, grime=.6, scale=1.5)
panel.rotation_euler = (Euler((0, math.radians(-82), 0)).to_matrix() @ Euler((0, 0, math.radians(27))).to_matrix()).to_euler()
L.prop("fire_alarm", (X0 + .02, -.3, ZM - .3), yaw=90, scale=2.5, budget=800)
L.prop("trashcan_rust", (-9.4, 6.4, 0), yaw=30, scale=1.0, collide=True)
L.prop("trashbag", (-9.8, 1.6, 0), yaw=50, budget=2500)
L.prop("trashbag", (-8.4, 2.4, 0), yaw=-20, scale=.8, budget=2500)
L.prop("cardboard_box_01", (-9.2, -.6, 0), yaw=12, scale=1.4, budget=2000, collide=True, grime=.5)
L.prop("cardboard_box_01", (-6.7, 3.8, 0), yaw=40, scale=1.1, tilt=(0, 100), budget=2000, grime=.5)
L.prop("can_rusted", (-7.0, -3.2, 0), tilt=(90, 0), yaw=50, scale=2.0, budget=800)
L.prop("can_rusted", (9.9, 4.2, ZM), tilt=(90, 0), yaw=-30, scale=2.0, budget=800)
L.prop("WetFloorSign_01", (8.9, -3.4, ZM), yaw=20, tilt=(88, 0), budget=2500, grime=.5)
for i, (x, y, z, s) in enumerate([(10.0, -7.0, ZM, 1.0), (9.8, 7.0, ZM, .9), (-9.8, 7.2, ZU, 1.0), (-6.0, -7.3, ZU, .8), (-9.8, 6.8, 0, .9), (6.5, 0.8, 0, .8)]):
    L.prop("fern_02", (x, y, z), yaw=i * 70, scale=s, budget=2500, wet=.2)
L.prop("weed_plant_02", (-10.0, -7.0, ZU), yaw=20, budget=2500)
L.prop("weed_plant_02", (7.5, 1.0, ZM), yaw=-40, budget=2500, scale=.8)
L.prop("weed_plant_02", (-4.2, -1.7, 0), yaw=70, budget=2500, scale=.9)
for i, (x, y, z) in enumerate([(A + .4, -7.4, RISE), (A + 3.1, -2.6, RISE * 2 + .05), (XM - 2.2, 7.4, RISE * 10), (-10.4, 3.0, ZU), (10.6, -3.5, ZM), (-4.0, 7.3, RISE * 15), (-10.5, -3, 0)]):
    L.prop("moss_01", (x, y, z), yaw=i * 90, scale=3.0)

# ------------------------------------------------------------------ lights: the one caged sconce; daylight proxy through the breach
L.light("lamp_upper", (-8.5, Y0 + 1.1, ZU + 7.9), power=2600, bulb=False)
L.spawn((-8.5, -4.5, 0), yaw=270)
L.note("Ceiling at z=26 (13 studs above the upper landing): the shaft continues up. Breach in north wall at Roblox (3.2, 18.2, -9.4) is visual only; wall collider stays solid.")
L.note("Render-only smog daylight (desaturated area light outside the breach) is not in the manifest; the only manifest light is the sconce.")

L.finalize()
_sun = bpy.data.lights.new("smog_day", "AREA"); _sun.energy = 60000; _sun.size = 10; _sun.color = (.72, .84, .72)
_so = bpy.data.objects.new("smog_day", _sun); bpy.context.scene.collection.objects.link(_so)
_so.location = (3.2, yn + 13, 21.5); _so.rotation_euler = (math.radians(-80), 0, 0); _so.visible_camera = False
_s2 = bpy.data.lights.new("smog_day2", "AREA"); _s2.energy = 30000; _s2.size = 9; _s2.color = (.72, .84, .72)
_so2 = bpy.data.objects.new("smog_day2", _s2); bpy.context.scene.collection.objects.link(_so2)
_so2.location = (-3.6, ys - 13, 11.5); _so2.rotation_euler = (math.radians(100), 0, 0); _so2.visible_camera = False


def stub(name, xa, xb, yc, z0):
    """render-only dark corridor stub behind a door, so the opening doesn't show bare sky (deleted before export)."""
    w = 5.5 + 1.0; xm = (xa + xb) / 2; ln = abs(xb - xa)
    for n, cen, sz in [("f", (xm, yc, z0 - .5), (ln, w + 1.6, 1)), ("c", (xm, yc, z0 + 8.5), (ln, w + 1.6, 1)),
                       ("l", (xm, yc - w / 2 - .4, z0 + 4), (ln, .8, 8)), ("r", (xm, yc + w / 2 + .4, z0 + 4), (ln, .8, 8)),
                       ("e", (xb, yc, z0 + 4), (.8, w + 1.6, 9))]:
        L.box(f"RENDERONLY_{name}{n}", cen, sz, wall2, collide=False, bevel=0)


closeups = "--closeups" in sys.argv
if "--norender" not in sys.argv:
    quick = "--final" not in sys.argv
    kw = dict(samples=24, res=(960, 540)) if quick else {}
    stub("g", X0 - TW, X0 - TW - 7, -4.5, 0); stub("u", X0 - TW, X0 - TW - 7, 4.5, ZU)
    L._box_uv  # (stub boxes are UV'd by finalize() only before this point: they're unwrapped here)
    for o in [o for o in bpy.context.scene.objects if o.name.startswith("RENDERONLY")]:
        L._box_uv(o)
    # avatar proxy on step 3 of flight 1 (render-only; ilib's own proxy can't be raised off the floor)
    mt = bpy.data.materials.new("avatar_proxy"); mt.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.05, .05, .055, 1)
    bpy.ops.mesh.primitive_cube_add(location=(A + TREAD * 2.5, -5, RISE * 3 + 2.5)); av = bpy.context.active_object
    av.scale = (.5, 1, 2.5); av.name = "AVATAR_PROXY_5stud"; av.data.materials.append(mt)
    if closeups:
        cams = [("c_sconce", (-8.5, -2.5, ZU + 7.5), (-8.5, -8, ZU + 7.2)), ("c_panel", (4.5, 2, ZM + 8), (11, 2, ZM + 8)),
                ("c_corner", (-5.5, 3, 5), (-10, 6.5, 1)), ("c_mid", (7.5, -3, ZM + 4), (10, 3, ZM)), ("c_door", (-7, -2, 5), (-11, -4.5, 3))]
        L.render(ROOM, cams=cams, samples=16, res=(800, 450), exposure=1.9, ambient_strength=2.0)
        sys.exit(0)  # closeups never export
    L.render(ROOM, cams=[("eye_ground", (-9.5, -5.5, 4.5), (4, -4, 5)),
                         ("eye_mid", (9.4, 4.2, ZM + 4.5), (-4, 5, ZU + 2)),
                         ("eye_upper", (-8.5, 1.2, ZU + 4.5), (3, -1, 3)),
                         ("eye_breach", (-1, -4, 10), (3.2, 8, 17))],
             top=(0, 0, 28), exposure=1.9, ambient_strength=2.0, **kw)
    for o in [o for o in bpy.context.scene.objects if o.name.startswith("RENDERONLY")] + [av]:
        bpy.data.objects.remove(o)
bpy.data.objects.remove(_so); bpy.data.objects.remove(_so2)
L.export(ROOM)
