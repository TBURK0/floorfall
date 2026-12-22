"""demo_street: narrow street canyon proving facade.py. Output: blender/interiors/_demo_street/
Run: blender -b --factory-startup --python-exit-code 3 -P demo_street.py [-- --norender] [--fast] [--cams=a,b]
"""
import sys, pathlib, math, random
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import bpy
from mathutils import Vector
import ilib as L
import facade as F

ID = "_demo_street"
R = random.Random(5)
L.reset(); L.OUT = L.ROOT
k = F.kit()
bricks = [L.mat("dm_panels", "concrete_panels", over="dirty_concrete", over_amt=.25, seed=9, desat=.6, dark=.4, wet=.8, tint=(.92, .97, .93)),
          L.mat("dm_precast", "precast_concrete_wall", over="concrete_moss", over_amt=.15, seed=19, desat=.6, dark=.35, wet=.9),
          L.mat("dm_plate", "metal_plate", seed=29, desat=.6, dark=.45, metal=.5, wet=.5),
          L.mat("dm_render", "worn_plaster_wall", over="dirty_concrete", over_amt=.4, seed=29, desat=.6, dark=.35, wet=.8),
          L.mat("dm_cladding", "rusty_painted_metal", seed=31, desat=.6, dark=.5, metal=.4, wet=.5),
          L.mat("dm_box", "box_profile_metal_sheet", seed=33, desat=.6, dark=.45, metal=.5, wet=.4)]

X0, X1, Y1 = -14.0, 14.0, 130.0                     # street canyon: facade planes at x=-14 and x=14
left = [(0, 34, 6), (34, 66, 7), (66, 104, 5)]       # y0, y1, floors (E faces)
right = [(0, 30, 5), (30, 64, 4), (64, 104, 7)]      # W faces
W = []
for i, (ya, yb, fl) in enumerate(left):
    W.append(F.tenement(f"L{i}", X0 - 30, X0, ya, yb, fl, mat_wall=bricks[[3, 0, 4][i % 3]], seed=10 + i, street_sides=("E",)))
for i, (ya, yb, fl) in enumerate(right):
    W.append(F.tenement(f"R{i}", X1, X1 + 30, ya, yb, fl, mat_wall=bricks[[1, 2, 5][i % 3]], seed=20 + i, street_sides=("W",)))
W.append(F.tenement("End", X0 - 30, X1 + 30, 104, Y1, 6, mat_wall=bricks[0], seed=30, street_sides=("S",)))
for w in W: print("windows", w.name, len(w), sum(1 for x in w if x["state"] == "boarded"), "boarded", sum(1 for x in w if x["state"] == "lit"), "lit")

# fire escapes: left row only (east faces)
for i, w in enumerate(W[:3]):
    f = w.frames["E"]; mid = (f.u0 + f.u1) / 2
    F.fire_escape(f"FE{i}", f, (mid - 8, mid + 6), (2, [6, 7, 5][i] if i != 2 else 5), wins=w, seed=i)
for w in W: F.balconies(f"Bal_{w.name}", w, density=.14, seed=sum(map(ord, w.name)) % 97)
for w in W: F.ac_units(w, .3, seed=sum(map(ord, w.name)) % 77, name=f"AC_{w.name}")
tops = []
for w in W:
    x0, x1, y0, y1 = w.bbox; tops += F.roof_clutter(f"Roof_{w.name}", x0, x1, y0, y1, w.roof_z, seed=sum(map(ord, w.name)) % 55, density=1.7)["tops"]

st = F.street("Street", X0, X1, -25, Y1 - 24, seed=3, cars=[(3, 40, 98, "wreck"), (-6, 78, -4, "covered")])

# poles + overhead cables
atts = []
for j, y in enumerate((8, 44, 84)):
    for sx in (-1, 1): atts += F.pole(f"Pole{j}{sx}", (sx * 9.5, y, .8), 36, yaw=0)
la = [(X0 + .3, R.uniform(4, 100), R.uniform(30, 60)) for _ in range(10)]; lb = [(X1 - .3, R.uniform(4, 100), R.uniform(30, 60)) for _ in range(10)]
F.cables(la, lb, sag=3.5, count=14, name="cross", seed=1)
F.cables([(-9.5, 8, 35), (-9.5, 44, 35), (-9.5, 84, 35)], [(-9.5, 44, 34), (-9.5, 84, 34), (-9.5, 130, 32)], sag=2, count=9, name="runL", seed=2, spread=1.4)
F.cables([(9.5, 8, 35), (9.5, 44, 35), (9.5, 84, 35)], [(9.5, 44, 34), (9.5, 84, 34), (9.5, 130, 32)], sag=2, count=9, name="runR", seed=3, spread=1.4)
F.cables([a for a in atts], [la[i % 10] for i in range(len(atts))], sag=2.5, count=len(atts), name="drops", seed=4)

# signs
for i, (y, z, side) in enumerate([(12, 17, "E"), (30, 22, "W"), (50, 18, "E"), (60, 30, "W"), (78, 20, "E"), (92, 16, "W"), (22, 38, "E"), (88, 36, "E")]):
    xx, nrm = (X0, (1, 0, 0)) if side == "E" else (X1, (-1, 0, 0))
    F.blade_sign(f"s{i}", (xx, y, z), height=R.choice((7, 9, 11)), glyph_seed=40 + i, normal=nrm, light=250, strength=1.2)
F.billboard("end", (0, 104, 50), size=(26, 9), normal=(0, -1, 0), glyph_seed=7, light=900, strength=1.6)
F.billboard("side", (X1, 75, 55), size=(7, 22), normal=(-1, 0, 0), glyph_seed=9, d0=2.5, legs=False, light=700, strength=1.6)
for i in range(7):
    y = 10 + i * 14; xx = X0 + R.choice((4.8, 5)) if i % 2 else X1 - 5
    F.lantern(f"l{i}", (xx, y, 12.5 + R.uniform(0, 1.5)), r=.9, light=120, strength=.9)

L.finalize()
if "--norender" not in sys.argv:
    # smog daylight: raking sun + grey-green sky
    sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 9; sun.color = (.88, .95, .82); sun.angle = math.radians(4)
    so = bpy.data.objects.new("sun", sun); L._link(so); so.rotation_euler = Vector((.14, .32, -.93)).to_track_quat("-Z", "Y").to_euler(); so["render_only"] = True
    orig = L._cam
    LENS = {"eye_down": 18, "eye_left": 20, "high": 26}
    L._cam = lambda name, loc, look, lens=18, ortho=None: orig(name, loc, look, lens=LENS.get(name, lens), ortho=ortho)
    CAMS = [("eye_down", (1.5, -18, 4.5), (-1, 80, 17)),
            ("eye_left", (9, 18, 4.5), (-14, 52, 15)),
            ("high", (-4, -34, 104), (2, 60, 28)),
            ("det_car", (11, 20, 5), (3, 40, 3)), ("det_fe", (3, 14, 17), (-14, 22, 26)), ("det_shop", (-3, 28, 6.5), (-14, 40, 8))]
    LENS.update({"det_car": 24, "det_fe": 26, "det_shop": 28})
    only = [a.split("=")[1].split(",") for a in sys.argv if a.startswith("--cams=")]
    if only: CAMS = [c for c in CAMS if c[0] in only[0]]
    fast = "--fast" in sys.argv
    smp = [int(a.split("=")[1]) for a in sys.argv if a.startswith("--samples=")]
    fog = F.fog((0, 60, 70), (420, 420, 260), .003); fm = fog.data.materials[0].node_tree.nodes["Volume Scatter"].inputs["Density"]
    DENS = {"high": .0007, "det_car": .003, "det_fe": .003, "det_shop": .003}
    avm = F.flat("dm_avatar", (.015, .015, .018), .8)
    bpy.ops.mesh.primitive_cube_add(location=(-8.5, 9, 2.5)); av = bpy.context.active_object; av.scale = (1, .5, 2.5); av.name = "AVATAR_PROXY_5stud"; av.data.materials.append(avm); av["render_only"] = True
    for cam in CAMS:                                  # per-camera haze density (ilib's world haze renders black in 5.2, F.fog is the workaround)
        fm.default_value = DENS.get(cam[0], .003)
        L.render(ID, cams=[cam], samples=smp[0] if smp else 32, avatar=None, ambient=(.62, .66, .62), ambient_strength=1.3, exposure=1.3, haze=None,
                 res=(480, 270) if "--small" in sys.argv else (960, 540) if fast else (1280, 720))
print("DEMO_TRIS", F.tri_count())
if "--dbg" in sys.argv:
    acs = [o for o in bpy.context.scene.objects if o.name.startswith("exterior_aircon")]
    print("DBG ac count", len(acs), [ (round(o.location.x),round(o.location.y),round(o.location.z), tuple(round(v,1) for v in o.dimensions)) for o in acs[:6]])
    print("DBG bal", [o.name for o in bpy.context.scene.objects if o.name.startswith("Bal_")][:10])
