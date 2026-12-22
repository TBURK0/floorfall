"""Room 1 (pilot): ruined tenement apartment. Living room + bedroom, collapsed ceiling corner, broken windows.
Run: blender -b --factory-startup --python-exit-code 3 -P room_apartment.py [-- --norender]
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import ilib as L

ROOM = "Apartment_Ruined"
H, T = 11.0, 1.0                      # ceiling height, wall thickness (studs)
X0, X1, Y0, Y1 = -18, 18, -14, 14     # interior extents

L.reset()
floor = L.mat("apt_floor", "old_linoleum_flooring_01", over="damaged_concrete_floor", over_amt=.62, wet=.5, seed=3, desat=.5, dark=.62, tint=(.92, 1.0, .9))
wallm = L.mat("apt_wall", "peeling_painted_wall", over="worn_mossy_plasterwall", over_amt=.38, seed=5, desat=.5, dark=.72, tint=(.93, 1.0, .93))
bedw = L.mat("apt_wall_bed", "decrepit_wallpaper", over="peeling_painted_wall", over_amt=.45, seed=8, dark=.72)
ceil = L.mat("apt_ceiling", "dirty_concrete", over="concrete_moss", over_amt=.25, seed=2, dark=.7)
debris = L.mat("apt_debris", "concrete_debris", over="rubble", over_amt=.5, seed=4)
rebar = L.mat("apt_rebar", "rebar_reinforced_concrete", seed=6)
moss_strip = L.decal_mat("apt_moss_strip", "concrete_moss", seed=11, fade="bottom", amt=.5)
stain_strip = L.decal_mat("apt_stain_strip", "dirty_concrete", seed=12, fade="top", amt=.4, dark=.35)
trimm = L.mat("apt_trim", "wood_peeling_paint_weathered", seed=14, dark=.7)
leaves = L.decal_mat("apt_leaves", "dry_decay_leaves", seed=13, fade="blob", amt=.2)
leaf = L.ivy_mat()

# --- shell
L.box("floor", (0, 0, -.5), (X1 - X0 + 2 * T, Y1 - Y0 + 2 * T, 1), floor, bevel=0)
c = L.box("ceiling", (0, 0, H + .5), (X1 - X0 + 2 * T, Y1 - Y0 + 2 * T, 1), ceil, bevel=0, collide=False)
c["ceiling"] = True
L.hole(c, (-12, -8, H + .5), 4.2, seed=7, depth=3)       # collapsed corner: sky/smog light falls through
L.collider("ceiling_a", (5, 0, H + .5), (28, 30, 1))       # ceiling collider minus the hole corner
L.collider("ceiling_b", (-14, 5, H + .5), (10, 20, 1))

# south: exterior wall with two broken windows
south = L.wall("wall_S", (X0 - T, Y0 - T / 2), (X1 + T, Y0 - T / 2), H, T, wallm,
               openings=[(5, 6, 3.5, 8.5), (24, 6, 3.5, 8.5)], trim=trimm, skirting=trimm)
# north: front door to corridor (living) + bedroom is closed
L.wall("wall_N", (X0 - T, Y1 + T / 2), (X1 + T, Y1 + T / 2), H, T, wallm, openings=[(8, 5, 0, 7.5)], trim=trimm, skirting=trimm)
L.door("front_door", (X0 - T + 10.5, Y1 + T / 2, 3.75), 5, 7.5, yaw=0, leads_to="corridor")
west = L.wall("wall_W", (X0 - T / 2, Y0), (X0 - T / 2, Y1), H, T, wallm, skirting=trimm)
L.hole(west[0], (X0 - T / 2, 6, 4.5), 2.6, seed=21)          # blast hole into the next flat
L.wall("wall_E", (X1 + T / 2, Y0), (X1 + T / 2, Y1), H, T, bedw, skirting=trimm)
# partition living | bedroom with doorway
L.wall("wall_P", (2, Y0), (2, Y1), H, .6, bedw, openings=[(17, 5, 0, 7.5)], trim=trimm, skirting=trimm)
L.door("bedroom_door", (2, Y0 + 19.5, 3.75), 5, 7.5, yaw=90, leads_to="bedroom")

# window sills / lintels already from wall segments; broken glass is gone. Rubble under the collapse.
L.rubble("rubble_collapse", (-12, -8, 0), 4.5, 46, debris, seed=3, smin=.4, smax=1.9)
L.rubble("rubble_spill", (-9, -3, 0), 3.5, 18, debris, seed=9, smin=.2, smax=.7)
L.rubble("rubble_blast", (X0 + 2, 6, 0), 2.4, 14, debris, seed=5, smin=.2, smax=.9)
L.box("slab_fallen", (-11.5, -7.5, 1.2), (7, 5, .9), ceil, yaw=24, collide=True, bevel=.12).rotation_euler.x = .32
for i, (x, y) in enumerate([(-14.5, -10.8), (-9.6, -6.2), (-12.8, -4.9)]):   # rebar poking from the hole edge
    b = L.box(f"rebar_{i}", (x, y, H - .6), (.18, .18, 3.2), rebar, collide=False, bevel=0)
    b.rotation_euler = (.5 * (i - 1), .4, 0)

# --- weathering decals
for i, (a, b, side) in enumerate([((X0, Y0), (X1, Y0), 1), ((X0, Y1), (X1, Y1), -1), ((X0, Y0), (X0, Y1), -1), ((2.3, Y0), (2.3, Y1), 1), ((X1, Y0), (X1, Y1), 1)]):
    L.strip(f"moss_base_{i}", a, b, 0, 3.2, moss_strip, side=side)
    L.strip(f"stain_top_{i}", a, b, H - 4.5, 4.5, stain_strip, side=side)
L.floor_decal("leaves_window", (-8, -12, 0), (9, 4), leaves, z=.03)
L.floor_decal("leaves_door", (-9, 11, 0), (7, 4), leaves, z=.03, yaw=-15)
L.floor_decal("leaves_bed", (10, -9, 0), (8, 5), leaves, z=.03, yaw=75)
L.floor_decal("leaves_hole", (-12, -6, 0), (10, 9), leaves, z=.035, yaw=30)

# vines through the collapsed ceiling
stem = L.prop_mat("weed_plant_02", "weed_plant_02", L._gltf_maps("weed_plant_02")["weed_plant_02"], desat=.4, dark=.6)
for i, (x, y, l) in enumerate([(-13, -9, 9), (-11, -7, 7), (-14, -6.5, 10.2), (-10, -9.5, 5.5)]):
    L.vine(f"vine_{i}", (x, y, H + 1.5), l, leaf, stem, seed=i, leaves=int(l * 6))

# --- living room props (x < 2)
L.prop("sofa_02", (-6, 9.5, 0), yaw=180, collide=True, grime=.5)
L.prop("wooden_table_02", (-6, 4, 0), yaw=8, collide=True)
L.prop("painted_wooden_chair_01", (-2.6, 3, 1.2), yaw=70, tilt=(0, 88), budget=3000)       # knocked over
L.prop("painted_wooden_chair_02", (-9, 2.5, 0), yaw=-20, budget=3000, collide=True)
L.prop("wooden_bookshelf_worn", (-16.6, 9, 0), yaw=90, collide=True)
L.prop("television_02", (-3.5, 12.6, 0), yaw=180)
L.prop("cardboard_box_01", (-16, -1, 0), yaw=12, budget=2000, collide=True)
L.prop("cardboard_box_01", (-15.6, -1.4, 2.2), yaw=40, scale=.8, budget=2000)
L.prop("can_rusted", (-5, 3.6, 2.6), budget=800)
L.prop("can_rusted", (-1, -6, 0), yaw=40, tilt=(90, 0), budget=800)
L.prop("trashbag", (-1, 11.6, 0), yaw=60, budget=2500)
L.prop("pull_chain_light_socket", (-6, 4, H), budget=2500)

# --- bedroom props (x > 2)
L.prop("old_bed_frame", (12, 6, 0), yaw=90, budget=6000, collide=True)
L.prop("painted_wooden_cabinet", (16.4, -6, 0), yaw=-90, collide=True)
L.prop("vintage_suitcase", (8, -2, 0), yaw=25, budget=3000)
L.prop("trashbag", (5, -12, 0), yaw=10, budget=2500)

# --- plants (decorative, no collision)
for i, (x, y, s) in enumerate([(-9, -11.8, 1.0), (-13.5, -3.5, .9), (-4.5, -12, .8), (14, -12, .7)]):
    L.prop("fern_02", (x, y, 0), yaw=i * 70, scale=s, budget=2500, wet=.2)
L.prop("nettle_plant", (-12, -9, .6), budget=4000, scale=.9)
L.prop("weed_plant_02", (-7, -10, 0), budget=2500)
L.prop("weed_plant_02", (9, 10.5, 0), yaw=90, budget=2500, scale=.7)
for i, (x, y) in enumerate([(-16.5, -12.5), (-13, -12.2), (16.8, -12.6)]):
    L.prop("moss_01", (x, y, 0), yaw=i * 90, scale=1.5)

L.puddle("puddle_hole", (-10, -5, 0), (8, 6), yaw=20)
L.puddle("puddle_window", (5, -11.5, 0), (5, 3), yaw=-10)
L.puddle("puddle_bed", (9, 1, 0), (3.5, 2.5), yaw=50)

# --- lights: one hanging bulb in the living room, one dim bulb in the bedroom; the hole gives smog fill
L.light("lamp_living", (-6, 4, H - 2.3), power=2200)
L.light("lamp_bed", (12, -4, H - .8), power=700)
L.spawn((-7.5, 12, 0), yaw=180)
L.note("Collapsed ceiling hole at Roblox (-12, 11, 8): open to the floor above; keep a collider-free shaft or cap it above.")
L.note("West wall blast hole at (-19, 4.5, -6) is visual only: wall collider is solid.")

L.finalize()
if "--norender" not in sys.argv:
    L.render(ROOM, cams=[("eye_door", (-7.5, 12.5, 4.5), (-9, -8, 4)),
                         ("eye_hole", (0, 6, 4.5), (-12, -8, 4.5)),
                         ("eye_bed", (4, 10.5, 4.5), (14, -6, 3))],
             top=(0, 0, 42), avatar=(-4, 0))
L.export(ROOM)
