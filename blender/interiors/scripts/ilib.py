"""Shared helpers for building walkable interior rooms (Blender 5.2, headless).

Units: 1 Blender unit = 1 Roblox stud (repo convention, see openai_pass/overgrown/NOTES.md).
Real-world props (Poly Haven, metres) are scaled by S studs per metre.
Room origin = floor centre at (0,0,0), Blender Z up. Manifest coords are Roblox frame: (x, z, -y).

Flow in a room script:
    import ilib as L; L.reset()
    m = L.mat("wall", "peeling_painted_wall", over="worn_mossy_plasterwall", over_amt=.35)
    L.wall(...); L.box(...); L.prop(...); L.light(...); L.door(...)
    L.finalize(); L.render("Room", cams=[...]); L.export("Room")
"""
import bpy, bmesh, json, math, random, pathlib, shutil
import numpy as np
from mathutils import Vector

S = 3.33                       # studs per real metre: 2.1 m door -> 7 studs, 3.3 m ceiling -> 11 studs
TEX = 1024                     # Roblox SurfaceAppearance max map size (assumed until Studio check)
TRI_CAP = 20000                # assumed Roblox per-MeshPart triangle cap
ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW, OUT = ROOT / "raw", ROOT / "rooms"
TEXOUT = OUT / "_tex"
LAMP = (1.0, 0.84, 0.52)       # pale yellow, the only light colour allowed

STATE = {"colliders": [], "lights": [], "doors": [], "notes": [], "boxuv": set(), "props": [], "spawn": None}
_mats, _proto = {}, {}


# ---------------------------------------------------------------- scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for k in STATE:
        STATE[k] = set() if k == "boxuv" else ([] if k != "spawn" else None)
    _mats.clear(); _proto.clear()
    TEXOUT.mkdir(parents=True, exist_ok=True)


def _link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


# ---------------------------------------------------------------- texture baking (numpy)
def _load(path, alpha=False):
    im = bpy.data.images.load(str(path), check_existing=True)
    w, h = im.size
    a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)
    if (w, h) != (TEX, TEX):
        if w > TEX and h > TEX and w % TEX == 0 and h % TEX == 0:  # box/area downsample (2k -> 1k keeps detail)
            a = a.reshape(TEX, h // TEX, TEX, w // TEX, 4).mean((1, 3))
        else:  # nearest by index (upscale or non-integer ratio)
            ys = (np.arange(TEX) * h // TEX); xs = (np.arange(TEX) * w // TEX)
            a = a[ys][:, xs]
    return a if alpha else a[..., :3]


def _save(arr, name, nonColor=False):
    h, w = arr.shape[:2]
    if arr.shape[2] == 3:
        arr = np.concatenate([arr, np.ones((h, w, 1), np.float32)], 2)
    im = bpy.data.images.new(name, w, h, alpha=True)
    im.pixels.foreach_set(np.clip(arr, 0, 1).astype(np.float32).ravel())
    p = TEXOUT / f"{name}.png"
    im.filepath_raw = str(p); im.file_format = "PNG"; im.save()
    bpy.data.images.remove(im)
    im = bpy.data.images.load(str(p))
    if nonColor:
        im.colorspace_settings.name = "Non-Color"
    return p, im


def noise(seed, cycles=5, n=TEX, power=2.0):
    """Tileable smooth noise in [0,1] (periodic via FFT low-pass)."""
    r = np.random.default_rng(seed)
    f = np.fft.fftfreq(n) * n
    fx, fy = np.meshgrid(f, f)
    k = np.sqrt(fx ** 2 + fy ** 2)
    spec = np.fft.fft2(r.standard_normal((n, n))) / (1 + (k / cycles) ** (power * 2))
    a = np.real(np.fft.ifft2(spec))
    a = (a - a.min()) / (np.ptp(a) + 1e-9)
    return a.astype(np.float32)


def _ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)


def grade(rgb, desat=.35, dark=.82, tint=(.97, 1.02, .95)):
    lum = (rgb * [.299, .587, .114]).sum(-1, keepdims=True)
    return (rgb + (lum - rgb) * desat) * dark * np.array(tint, np.float32)


def _texset(tid):
    d = RAW / tid
    alb = _load(d / "Diffuse.jpg")
    rough = _load(d / "Rough.jpg")[..., 0] if (d / "Rough.jpg").exists() else np.full(alb.shape[:2], .8, np.float32)
    nor = _load(d / "nor_gl.jpg") if (d / "nor_gl.jpg").exists() else np.broadcast_to(np.float32([.5, .5, 1]), alb.shape).copy()
    ao = _load(d / "AO.jpg")[..., 0] if (d / "AO.jpg").exists() else 1.0
    return alb * (0.55 + 0.45 * ao)[..., None] if np.ndim(ao) else alb, rough, nor


def tile_of(tid):
    """Studs per texture repeat, from Poly Haven real dimensions."""
    try:
        mm = json.loads((RAW / tid / "meta.json").read_text())["dimensions_mm"][0]
        return max(2.0, mm / 1000 * S)
    except Exception:
        return 8.0


def mat(name, base, over=None, over_amt=0.0, wet=0.0, seed=1, desat=.35, dark=.82, tint=(.97, 1.02, .95),
        metal=0.0, rough_add=0.0, tile=None):
    """Bake a weathered, tileable PBR set from Poly Haven texture ids. Returns a Blender material.
    over: second texture blended through a noise mask (moss, rust, grime). wet: puddle amount (low roughness, darker).
    """
    if name in _mats:
        return _mats[name]
    alb, rough, nor = _texset(base)
    if over:
        a2, r2, n2 = _texset(over)
        m = _ss(1 - over_amt - .12, 1 - over_amt + .12, noise(seed, 4) * .75 + noise(seed + 7, 16) * .25)[..., None]
        alb, rough, nor = alb * (1 - m) + a2 * m, rough * (1 - m[..., 0]) + r2 * m[..., 0], nor * (1 - m) + n2 * m
    alb = grade(alb, desat, dark, tint)
    rough = np.clip(rough + rough_add, .04, 1)
    if wet > 0:  # broad damp variation only; real puddles are placed as puddle() decals so they don't tile
        damp = _ss(.3, .9, noise(seed + 3, 2) * .8 + noise(seed + 9, 10) * .2) * wet
        alb = alb * (1 - .3 * damp[..., None])
        rough = rough * (1 - .45 * damp)
    paths = {}
    paths["color"], ia = _save(alb, f"{name}_albedo")
    paths["roughness"], ir = _save(np.repeat(rough[..., None], 3, 2), f"{name}_roughness", True)
    paths["normal"], inn = _save(nor, f"{name}_normal", True)
    im_m = None
    if metal:
        paths["metalness"], im_m = _save(np.full(alb.shape, metal, np.float32), f"{name}_metalness", True)
    M = _material(name, ia, ir, inn, im_m)
    M["maps"] = json.dumps({k: str(v.relative_to(OUT)) for k, v in paths.items()})
    M["tile"] = tile or tile_of(base)
    _mats[name] = M
    return M


def _material(name, ia, ir, inn, im=None, alpha=False, emit=None):
    M = bpy.data.materials.new(name)
    nt = M.node_tree; N = nt.nodes; Lk = nt.links
    b = N.get("Principled BSDF")
    def tx(img):
        t = N.new("ShaderNodeTexImage"); t.image = img; return t
    t = tx(ia); Lk.new(t.outputs["Color"], b.inputs["Base Color"])
    if alpha:
        Lk.new(t.outputs["Alpha"], b.inputs["Alpha"])
    Lk.new(tx(ir).outputs["Color"], b.inputs["Roughness"])
    nm = N.new("ShaderNodeNormalMap"); Lk.new(tx(inn).outputs["Color"], nm.inputs["Color"]); Lk.new(nm.outputs["Normal"], b.inputs["Normal"])
    if im:
        Lk.new(tx(im).outputs["Color"], b.inputs["Metallic"])
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = 6
    return M


def glow_mat():
    if "glow_a" not in _mats:
        M = bpy.data.materials.new("glow_a"); b = M.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*LAMP, 1)
        b.inputs["Emission Color"].default_value = (*LAMP, 1); b.inputs["Emission Strength"].default_value = 8
        M["maps"] = json.dumps({}); M["glow"] = True
        _mats["glow_a"] = M
    return _mats["glow_a"]


def decal_mat(name, base, seed=1, fade="bottom", amt=.6, desat=.3, dark=.75, rough_mul=1.0):
    """Alpha strip texture (moss/grime/water stain) that tiles in U only. fade: bottom|top|blob.
    blob = noisy radial vignette, so the patch has soft irregular edges (no visible quad). rough_mul scales roughness."""
    if name in _mats:
        return _mats[name]
    alb, rough, nor = _texset(base)
    v = np.linspace(1, 0, TEX, dtype=np.float32)[:, None]  # image row 0 = bottom (Blender pixel order)
    v = 1 - v
    g = {"bottom": 1 - v, "top": v, "blob": np.ones_like(v)}[fade]
    n = noise(seed, 6) * .7 + noise(seed + 5, 24) * .3
    if fade != "blob":
        g = g ** 1.6
    a = _ss(.25, .55, n * g * (1 + amt))
    if fade == "blob":
        yy, xx = np.mgrid[-1:1:TEX * 1j, -1:1:TEX * 1j].astype(np.float32)
        r = np.sqrt(xx ** 2 + yy ** 2) + (noise(seed + 9, 3) - .5) * .6 + (noise(seed + 1, 14) - .5) * .15
        a = a * _ss(.98, .4, r)
    rgba = np.concatenate([grade(alb, desat, dark), a[..., None]], 2)
    pa, ia = _save(rgba, f"{name}_albedo")
    pr, ir = _save(np.repeat((rough * rough_mul)[..., None], 3, 2), f"{name}_roughness", True)
    pn, inn = _save(nor, f"{name}_normal", True)
    M = _material(name, ia, ir, inn, alpha=True)
    M.blend_method = "HASHED" if hasattr(M, "blend_method") else None
    M["maps"] = json.dumps({"color": str(pa.relative_to(OUT)), "roughness": str(pr.relative_to(OUT)), "normal": str(pn.relative_to(OUT))})
    M["alpha"] = True
    _mats[name] = M
    return M


def soft_decal(name, base, seed=1, amt=.5, dark=.5, desat=.3, rough_mul=1.0):
    """Floor/wall patch (moss, leaves, oil, grime) with a soft noisy radial edge. Alias of decal_mat(fade='blob')."""
    return decal_mat(name, base, seed, "blob", amt, desat, dark, rough_mul)


# ---------------------------------------------------------------- geometry
def box(name, center, size, m, yaw=0.0, collide=True, bevel=.05, uv=True):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)  # bake size into mesh: no object scale, bevel/UV stay uniform
    bm.to_mesh(me); bm.free()
    ob = _link(bpy.data.objects.new(name, me))
    ob.location = center; ob.rotation_euler.z = math.radians(yaw)
    me.materials.append(m)
    if bevel:
        bv = ob.modifiers.new("bev", "BEVEL"); bv.width = bevel; bv.segments = 2; bv.limit_method = "ANGLE"; bv.harden_normals = False
    if uv:
        STATE["boxuv"].add(ob.name)
    if collide:
        collider(name, center, size, yaw)
    return ob


def collider(name, center, size, yaw=0.0, kind="box"):
    STATE["colliders"].append({"name": name, "kind": kind, "center": list(center), "size": list(size), "yaw": yaw})


def wall(name, a, b, h, thick, m, openings=(), z0=0.0, collide=True, trim=None, skirting=None, trim_ends=False):
    """Straight wall from a to b (xy). openings: (offset_from_a, width, bottom, top) along the wall (offsets are
    measured from the ORIGINAL a, also with trim_ends). Builds solid segments around openings so collision boxes stay simple.
    trim_ends=True shortens both ends by thick/2 so two walls meeting at a corner (each drawn between wall-centre
    points) don't overlap and z-fight. Default False: overlap, the classic fix is to extend one wall by `thick`
    past the corner and keep the other flush (what the existing room scripts do)."""
    a, b = Vector((*a, 0)), Vector((*b, 0))
    d = b - a; Lw = d.length; u = d.normalized(); yaw = math.degrees(math.atan2(u.y, u.x))
    if trim_ends:
        a, Lw = a + u * (thick / 2), Lw - thick
        openings = [(off - thick / 2, w, bot, top) for off, w, bot, top in openings]
    cuts = sorted(openings)
    spans, x = [], 0.0
    for off, w, bot, top in cuts:
        if off > x: spans.append((x, off, 0, h))
        if bot > 0: spans.append((off, off + w, 0, bot))
        if top < h: spans.append((off, off + w, top, h))
        x = off + w
    if x < Lw: spans.append((x, Lw, 0, h))
    obs = []
    for i, (s0, s1, zb, zt) in enumerate(spans):
        c = a + u * ((s0 + s1) / 2)
        obs.append(box(f"{name}_{i}", (c.x, c.y, z0 + (zb + zt) / 2), (s1 - s0, thick, zt - zb), m, yaw, collide))
    if trim:  # casings around each opening (jambs + head, sill on windows), proud of both faces
        tw, td = .45, thick + .3
        for j, (off, w, bot, top) in enumerate(cuts):
            for k, s in enumerate((off - tw / 2, off + w + tw / 2)):
                c = a + u * s
                box(f"{name}_trim{j}_{k}", (c.x, c.y, z0 + (bot + top) / 2), (tw, td, top - bot + tw), trim, yaw, False, .04)
            c = a + u * (off + w / 2)
            box(f"{name}_trim{j}_h", (c.x, c.y, z0 + top + tw / 2), (w + 2 * tw, td, tw), trim, yaw, False, .04)
            if bot > 0:
                box(f"{name}_trim{j}_s", (c.x, c.y, z0 + bot - .12), (w + 2 * tw + .3, td + .25, .3), trim, yaw, False, .04)
    if skirting:
        c = a + u * (Lw / 2)
        for sgn in (-1, 1):
            o = Vector((-u.y, u.x, 0)) * sgn * (thick / 2 + .06)
            for s0, s1, zb, zt in spans:
                if zb == 0:
                    cc = a + u * ((s0 + s1) / 2) + o
                    box(f"{name}_skirt_{sgn}_{s0:.0f}", (cc.x, cc.y, z0 + .3), (s1 - s0, .12, .6), skirting, yaw, False, .02)
    return obs


def hole(ob, center, radius, seed=0, depth=None):
    """Irregular boolean hole (blast/collapse damage). Add after the object exists; applied in finalize(), which
    also smooth-shades the cut faces (non axis-aligned) and gives them the host's world box UVs."""
    rnd = random.Random(seed)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1, location=center)
    c = bpy.context.active_object; c.name = f"cut_{ob.name}_{seed}"
    for v in c.data.vertices:  # low-frequency lobes + fine chips -> smooth-edged but irregular breach
        d = v.co.normalized()
        v.co = d * (1 + .24 * math.sin(d.x * 3.1 + seed) * math.cos(d.z * 2.7 + seed * 1.3) + .14 * math.sin(d.y * 5.3 + seed * .7 + d.x * 2) + rnd.uniform(-.045, .045))
    ob["has_hole"] = True
    c.scale = (radius, depth or radius, radius) if depth else (radius,) * 3
    c.hide_render = True; c.display_type = "WIRE"; c["cutter"] = True
    md = ob.modifiers.new("hole", "BOOLEAN"); md.object = c; md.operation = "DIFFERENCE"; md.solver = "EXACT"
    ob.modifiers.move(len(ob.modifiers) - 1, 0)
    return c


def cyl(name, p, q, r, m, verts=10, ceiling=False):
    """Smooth-shaded cylinder from p to q (pipes, rails, cables). No collider."""
    p, q = Vector(p), Vector(q); d = q - p
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d.length, location=(p + q) / 2)
    ob = bpy.context.active_object; ob.name = name
    ob.rotation_mode = "QUATERNION"; ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    ob.data.materials.append(m); STATE["boxuv"].add(ob.name)
    for pl in ob.data.polygons: pl.use_smooth = True
    if ceiling: ob["ceiling"] = True
    return ob


def stair(name, start_xy, z0, z1, direction_yaw, width, mat, rail_mat=None, tread=1.7, max_rise=1.0):
    """Straight solid-step flight climbing from z0 to the landing at z1 (top of the last riser).
    start_xy: centre of the first riser's front edge; direction_yaw: degrees, 0 = climbs +x, 90 = +y.
    n = ceil((z1-z0)/max_rise) risers (rise <= 1, tread >= 1.6); n-1 step boxes are built, the n-th riser is the landing
    (slab/box at z1 starting at run = (n-1)*tread). Steps have no colliders; ONE ramp collider covers the flight
    (kind="ramp", size=[slope length, width, .5], pitch_deg, centre .25 below the nosing line, rises toward local +x).
    rail_mat: adds a post+pipe handrail on both sides. Returns dict(steps, run, rise, n, top_xy = landing start)."""
    assert tread >= 1.6, "tread must be >= 1.6 studs"
    n = max(1, math.ceil((z1 - z0) / max_rise - 1e-9)); rise = (z1 - z0) / n
    yaw = math.radians(direction_yaw); u = Vector((math.cos(yaw), math.sin(yaw), 0)); v = Vector((-u.y, u.x, 0)); o = Vector((*start_xy, 0))
    steps = []
    for i in range(1, n):
        c = o + u * (tread * (i - .5)); h = rise * i
        steps.append(box(f"{name}_step{i}", (c.x, c.y, z0 + h / 2), (tread, width, h), mat, direction_yaw, collide=False, bevel=.07))
    run = (n - 1) * tread; sl = math.hypot(run, z1 - z0 - rise)
    c = o + u * (run / 2)
    collider(f"{name}_ramp", (c.x, c.y, z0 + rise + (z1 - z0 - rise) / 2 - .25), (sl, width, .5), direction_yaw, kind="ramp")
    STATE["colliders"][-1]["pitch_deg"] = math.degrees(math.atan2(z1 - z0 - rise, run)) if run else 0.0
    if rail_mat is not None and run:
        for side, sg in (("L", 1), ("R", -1)):
            off = v * sg * (width / 2 - .3)
            a = o + off + u * (tread * .5); b = o + off + u * (run - tread * .5)
            za, zb = z0 + rise + 3, z1 + 3
            cyl(f"{name}_rail{side}", (a.x, a.y, za), (b.x, b.y, zb), .15, rail_mat)
            for k in range(0, n, 2):
                t = k / max(1, n - 1); pp = a.lerp(b, t); zt = za + (zb - za) * t
                cyl(f"{name}_post{side}{k}", (pp.x, pp.y, zt - 3), (pp.x, pp.y, zt), .12, rail_mat, 8)
    return {"steps": steps, "run": run, "rise": rise, "n": n, "top_xy": tuple(o + u * run)[:2]}


def slab(name, x0, x1, y0, y1, z, thick, mat, holes=(), bevel=0.0):
    """Floor slab, TOP surface at z, built from boxes around rectangular openings `holes=[(x0, x1, y0, y1), ...]`
    (stairwell / lift shaft). Every piece has a box collider. Returns the list of box objects."""
    ys = sorted({y0, y1} | {min(max(h[2], y0), y1) for h in holes} | {min(max(h[3], y0), y1) for h in holes})
    out = []
    for ya, yb in zip(ys, ys[1:]):
        if yb - ya < 1e-6: continue
        cov = sorted((max(h[0], x0), min(h[1], x1)) for h in holes if h[2] < yb - 1e-6 and h[3] > ya + 1e-6)
        x = x0
        for ca, cb in cov + [(x1, x1)]:
            if ca > x + 1e-6:
                out.append(box(f"{name}_{len(out)}", ((x + ca) / 2, (ya + yb) / 2, z - thick / 2), (ca - x, yb - ya, thick), mat, bevel=bevel))
            x = max(x, cb)
    return out


def window(name, center, width, height, yaw, mat, depth=.8, frame=.35, mullions=1, glass=None):
    """Window frame (4 bars + `mullions` vertical dividers) around an opening cut with wall(openings=...). center = middle
    of the opening on the wall centre line, yaw = wall direction (deg). glass: optional material for a pane. No colliders."""
    t = math.radians(yaw); u = Vector((math.cos(t), math.sin(t), 0)); c = Vector(center); parts = []
    def bar(tag, off, sz):
        p = c + u * off[0]; parts.append(box(f"{name}_{tag}", (p.x, p.y, c.z + off[1]), sz, mat, yaw, False, .03))
    bar("t", (0, height / 2 - frame / 2), (width, depth, frame)); bar("b", (0, -height / 2 + frame / 2), (width, depth, frame))
    bar("l", (-width / 2 + frame / 2, 0), (frame, depth, height)); bar("r", (width / 2 - frame / 2, 0), (frame, depth, height))
    for i in range(1, mullions + 1):
        bar(f"m{i}", (-width / 2 + width * i / (mullions + 1), 0), (frame * .6, depth * .7, height))
    if glass is not None:
        bar("g", (0, 0), (width - 2 * frame, .08, height - 2 * frame))
        parts[-1].data.materials.clear(); parts[-1].data.materials.append(glass)
    return parts


def rubble(name, center, radius, count, m, seed=0, smin=.3, smax=1.6, flat=.55):
    """Scattered concrete chunks joined into one mesh (decorative; no collision)."""
    random.seed(seed); bm = bmesh.new()
    for i in range(count):
        r = radius * math.sqrt(random.random()); t = random.uniform(0, 6.283)
        s = random.uniform(smin, smax) * (1 if random.random() > .15 else 1.8)
        geom = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=s / 2)["verts"]
        for v in geom:
            v.co.x *= random.uniform(.7, 1.4); v.co.y *= random.uniform(.7, 1.4); v.co.z *= flat * random.uniform(.6, 1.2)
            v.co += Vector((random.uniform(-.12, .12) * s,) * 3)
        rot = random.uniform(0, 6.283)
        bmesh.ops.rotate(bm, verts=geom, cent=(0, 0, 0), matrix=__import__("mathutils").Matrix.Rotation(rot, 3, "Z"))
        bmesh.ops.translate(bm, verts=geom, vec=(center[0] + r * math.cos(t), center[1] + r * math.sin(t), center[2] + s * flat * .3))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = _link(bpy.data.objects.new(name, me)); me.materials.append(m)
    for p in me.polygons: p.use_smooth = False
    STATE["boxuv"].add(ob.name)
    return ob


def vine(name, start, length, leaf_m, stem_m, seed=0, sway=1.2, leaves=40, leaf_size=.8):
    """Hanging vine: tapered stem tube + leaf cards (alpha). Decorative, no collision."""
    random.seed(seed)
    pts = []
    for i in range(10):
        t = i / 9
        pts.append(Vector(start) + Vector((math.sin(t * 3 + seed) * sway * t, math.cos(t * 2.3 + seed) * sway * .6 * t, -length * t)))
    cu = bpy.data.curves.new(name + "_c", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .07; cu.bevel_resolution = 1
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for p, v in zip(sp.points, pts): p.co = (*v, 1)
    stem = _link(bpy.data.objects.new(name + "_stem", cu)); cu.materials.append(stem_m)
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
    at = leaf_m.get("atlas", 1)
    for i in range(leaves):
        t = random.uniform(.05, 1); k = t * 9; i0 = min(8, int(k))
        p = pts[i0].lerp(pts[i0 + 1], k - i0) + Vector((random.uniform(-.25, .25), random.uniform(-.25, .25), 0))
        s = leaf_size * random.uniform(.6, 1.25); a = random.uniform(0, 6.283); tilt = random.uniform(.2, .9)
        ax = Vector((math.cos(a), math.sin(a), 0)) * s
        dn = (Vector((-math.sin(a), math.cos(a), 0)) * tilt + Vector((0, 0, -(1 - tilt * .5)))).normalized() * s
        vs = [bm.verts.new(p + o) for o in (-ax / 2, ax / 2, ax / 2 + dn, -ax / 2 + dn)]
        f = bm.faces.new(vs)
        cx, cy = random.randrange(at) / at, random.randrange(at) / at; w = 1 / at
        for l, uv in zip(f.loops, ((cx, cy), (cx + w, cy), (cx + w, cy + w), (cx, cy + w))):
            l[uvl].uv = uv  # petiole (cell bottom) at the stem, blade tip hangs down
    me = bpy.data.meshes.new(name + "_leaves"); bm.to_mesh(me); bm.free()
    lv = _link(bpy.data.objects.new(name + "_leaves", me)); me.materials.append(leaf_m)
    return stem, lv


def strip(name, a, b, z0, h, m, off=.04, side=1):
    """Decal strip along a wall face (moss creeping up from the floor, water streaks from the ceiling).
    side: +1 / -1 picks which face of the a->b wall (left normal = +1). U tiles every `h` studs."""
    a, b = Vector((*a, 0)), Vector((*b, 0)); u = (b - a).normalized(); n = Vector((-u.y, u.x, 0)) * side
    Lw = (b - a).length
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
    p = [a + n * off, b + n * off]
    vs = [bm.verts.new((p[0].x, p[0].y, z0)), bm.verts.new((p[1].x, p[1].y, z0)), bm.verts.new((p[1].x, p[1].y, z0 + h)), bm.verts.new((p[0].x, p[0].y, z0 + h))]
    f = bm.faces.new(vs if side > 0 else vs[::-1])
    U = Lw / (h * 2)
    for l, v in zip(f.loops, (vs if side > 0 else vs[::-1])):
        l[uvl].uv = ((v.co - p[0]).dot(u) / (h * 2), (v.co.z - z0) / h)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = _link(bpy.data.objects.new(name, me)); me.materials.append(m)
    return ob


def ivy_mat(name="ivy_leaves", seed=41, src="fern_02"):
    """4x4 atlas of cut-out ivy leaves (3-lobed, some dead/yellowed), coloured from a scanned leaf albedo.
    vine() maps each leaf card to a random cell."""
    if name in _mats:
        return _mats[name]
    rng = np.random.default_rng(seed)
    base = grade(_load(next((RAW / src / "textures").glob("*diff*"))), .3, .75)
    c = TEX // 4
    yy, xx = np.mgrid[0:c, 0:c].astype(np.float32) / c - .5
    rgba = np.zeros((TEX, TEX, 4), np.float32); nor = np.zeros((TEX, TEX, 3), np.float32) + [.5, .5, 1]
    for i in range(16):
        gy, gx = divmod(i, 4)
        y = yy + .08; th = np.arctan2(xx, y); r = np.sqrt(xx ** 2 + y ** 2)
        lobes = rng.choice([3, 5]); R = .36 * (1 + .22 * np.cos(lobes * th)) * (1 - .25 * (np.abs(th) > 2.6))
        a = _ss(R + .01, R - .02, r) * (y > -.05 - .3 * (np.abs(xx) < .02))  # blade + petiole stub
        ox, oy = rng.integers(0, TEX - c, 2)
        col = base[oy:oy + c, ox:ox + c].copy()
        if rng.random() < .3:  # dead / yellowed leaf
            col = col * [1.25, 1.05, .55]
        vein = np.exp(-(xx / .012) ** 2) * (y > 0)
        col = col * (1 - .35 * vein[..., None]) * (1 - .3 * (r / .45)[..., None] ** 2)
        sl = (slice(gy * c, gy * c + c), slice(gx * c, gx * c + c))
        rgba[sl] = np.concatenate([col, a[..., None]], 2)
        nor[sl] = np.stack([.5 - xx * .6, .5 - y * .3, np.full_like(xx, .9)], -1)
    pa, ia = _save(rgba, f"{name}_albedo")
    pr, ir = _save(np.full((TEX, TEX, 3), .55, np.float32), f"{name}_roughness", True)
    pn, inn = _save(nor, f"{name}_normal", True)
    M = _material(name, ia, ir, inn, alpha=True)
    M["maps"] = json.dumps({"color": str(pa.relative_to(OUT)), "roughness": str(pr.relative_to(OUT)), "normal": str(pn.relative_to(OUT))})
    M["alpha"] = True; M["atlas"] = 4
    _mats[name] = M
    return M


def puddle_mat(name="puddle", seed=31):
    """Standing water: near-black, mirror-smooth, soft irregular alpha edge."""
    if name in _mats:
        return _mats[name]
    yy, xx = np.mgrid[-1:1:TEX * 1j, -1:1:TEX * 1j].astype(np.float32)
    r = np.sqrt(xx ** 2 + yy ** 2) + (noise(seed, 3) - .5) * .7 + (noise(seed + 1, 14) - .5) * .12
    a = _ss(.95, .55, r) * .9
    rgba = np.zeros((TEX, TEX, 4), np.float32); rgba[..., :3] = [.025, .03, .022]; rgba[..., 3] = a
    pa, ia = _save(rgba, f"{name}_albedo")
    pr, ir = _save(np.full((TEX, TEX, 3), .03, np.float32), f"{name}_roughness", True)
    pn, inn = _save(np.broadcast_to(np.float32([.5, .5, 1]), (TEX, TEX, 3)).copy(), f"{name}_normal", True)
    M = _material(name, ia, ir, inn, alpha=True)
    M["maps"] = json.dumps({"color": str(pa.relative_to(OUT)), "roughness": str(pr.relative_to(OUT)), "normal": str(pn.relative_to(OUT))})
    M["alpha"] = True
    _mats[name] = M
    return M


def puddle(name, center, size, yaw=0, z=.04):
    return floor_decal(name, center, size, puddle_mat(), z=z, yaw=yaw)


def floor_decal(name, center, size, m, z=.03, yaw=0):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(center[0], center[1], z))
    ob = bpy.context.active_object; ob.name = name; ob.scale = (size[0], size[1], 1); ob.rotation_euler.z = math.radians(yaw)
    ob.data.materials.append(m)
    return ob


# ---------------------------------------------------------------- props (Poly Haven glTF)
def _gltf_maps(aid):
    d = RAW / aid; g = json.loads(next(d.glob("*.gltf")).read_text())
    def img(t):
        return d / g["images"][g["textures"][t["index"]]["source"]]["uri"] if t else None
    out = {}
    for m in g["materials"]:
        p = m.get("pbrMetallicRoughness", {})
        out[m["name"]] = dict(color=img(p.get("baseColorTexture")), mr=img(p.get("metallicRoughnessTexture")),
                              normal=img(m.get("normalTexture")), alpha=m.get("alphaMode") in ("MASK", "BLEND"),
                              factor=p.get("baseColorFactor", [1, 1, 1, 1]))  # factor = flat colour when no colour texture
    return out


def prop_mat(aid, mname, maps, desat=.3, dark=.8, grime=.35, wet=0.0, seed=0):
    key = f"{aid}__{mname}".replace(" ", "_")
    if key in _mats:
        return _mats[key]
    flat = maps["color"] is None  # glass etc.: no colour texture -> flat baseColorFactor
    if flat:
        n = TEX if (maps["mr"] or maps["normal"]) else 4  # tiny map when nothing else needs TEX size
        f = np.array(maps.get("factor", [1, 1, 1, 1]), np.float32)
        rgba = np.empty((n, n, 4), np.float32); rgba[..., :3] = f[:3] ** (1 / 2.2); rgba[..., 3] = f[3]  # linear -> sRGB
        grime = 0
    else:
        rgba = _load(maps["color"], alpha=True)
        am = RAW / aid / "alpha.png"
        if maps["alpha"] and am.exists():
            rgba[..., 3] = _load(am)[..., 0]
    alb = grade(rgba[..., :3], desat, dark)
    if grime:
        g = _ss(.35, .8, noise(seed + 11, 6) * .7 + noise(seed + 2, 30) * .3)
        alb = alb * (1 - grime * .5 * g[..., None]) + np.float32([.10, .11, .08]) * grime * .5 * g[..., None]
    if maps["mr"]:
        mr = _load(maps["mr"]); rough = np.clip(mr[..., 1] + .05, .04, 1); metal = mr[..., 2]
    else:
        rough = np.full(alb.shape[:2], .7, np.float32); metal = None
    if wet:
        rough = rough * (1 - wet * .5)
    nor = _load(maps["normal"]) if maps["normal"] else np.broadcast_to(np.float32([.5, .5, 1]), alb.shape).copy()
    paths = {}
    col = np.concatenate([alb, rgba[..., 3:]], 2) if maps["alpha"] else alb
    paths["color"], ia = _save(col, f"{key}_albedo")
    paths["roughness"], ir = _save(np.repeat(rough[..., None], 3, 2), f"{key}_roughness", True)
    paths["normal"], inn = _save(nor, f"{key}_normal", True)
    im = None
    if metal is not None and metal.max() > .05:
        paths["metalness"], im = _save(np.repeat(metal[..., None], 3, 2), f"{key}_metalness", True)
    M = _material(key, ia, ir, inn, im, alpha=maps["alpha"])
    M["maps"] = json.dumps({k: str(v.relative_to(OUT)) for k, v in paths.items()})
    if maps["alpha"]:
        M["alpha"] = True
    _mats[key] = M
    return M


def _import_gltf(aid):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(next((RAW / aid).glob("*.gltf"))))
    return [o for o in bpy.data.objects if o not in before]


def list_nodes(aid):
    """Print the glTF node names (mesh nodes) of a Poly Haven asset with world bbox size in metres and studs, so
    a builder can pick `keep=[...]` substrings for kit/variant assets. Returns [(name, (sx, sy, sz) metres)]."""
    new = _import_gltf(aid); out = []
    for o in new:
        if o.type == "MESH":
            bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
            sz = tuple(round(max(c[i] for c in bb) - min(c[i] for c in bb), 3) for i in range(3))
            out.append((o.name, sz)); print(f"NODE {aid}: {o.name:40s} {sz[0]:.2f} x {sz[1]:.2f} x {sz[2]:.2f} m = {sz[0]*S:.1f} x {sz[1]*S:.1f} x {sz[2]*S:.1f} studs")
    for o in new: bpy.data.objects.remove(o)
    return out


def _prototype(aid, budget, keep=None, **weather):
    """Build (and cache by (aid, keep)) a bottom-centred, studs-scaled template mesh. keep: node-name substrings;
    only matching mesh nodes are imported (kit assets with several variants side by side)."""
    key = (aid, tuple(keep) if keep else None)
    if key in _proto:
        return _proto[key]
    if keep is None and aid in _proto:  # legacy: scripts that pre-seeded _proto[aid]
        return _proto[aid]
    new = _import_gltf(aid)
    newnames = [o.name for o in new]
    meshes = [o for o in new if o.type == "MESH" and (not keep or any(k in o.name for k in keep))]
    if not meshes:
        raise ValueError(f"{aid}: no mesh node matches keep={keep}; nodes: {[o.name for o in new if o.type == 'MESH']}")
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes: o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    if len(meshes) > 1: bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    for n in newnames:
        o = bpy.data.objects.get(n)
        if o and o != ob: bpy.data.objects.remove(o)
    ob.scale = [s * S for s in ob.scale]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    vs = np.array([v.co[:] for v in ob.data.vertices]); lo, hi = vs.min(0), vs.max(0)
    ob.data.transform(__import__("mathutils").Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2])))
    tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    if tris > budget:
        md = ob.modifiers.new("dec", "DECIMATE"); md.ratio = budget / tris
        bpy.ops.object.modifier_apply(modifier="dec")
    maps = _gltf_maps(aid)
    for slot in ob.material_slots:
        base = slot.material.name.split(".")[0] if slot.material else next(iter(maps))
        slot.material = prop_mat(aid, base if base in maps else next(iter(maps)), maps[base] if base in maps else next(iter(maps.values())), **weather)
    ob.name = f"proto_{aid}"; ob.hide_render = True; ob.hide_viewport = True
    ob.users_collection[0].objects.unlink(ob)  # keep only as data template
    _proto[key] = ob
    return ob


def prop(aid, loc, yaw=0.0, scale=1.0, budget=4000, collide=False, tilt=(0, 0), keep=None, **weather):
    """Place a weathered Poly Haven prop, bottom-centred at loc (studs). collide=True adds a bbox collider.
    scale: float or (x, y, z) non-uniform (collider dims follow). keep: list of glTF node-name substrings for kit/variant
    assets (see list_nodes); the cache key is (aid, keep). Remaining kwargs (desat, dark, grime, wet) weather the materials."""
    p = _prototype(aid, budget, keep, **weather)
    sc = tuple(scale) if hasattr(scale, "__len__") else (scale,) * 3
    ob = _link(p.copy()); ob.data = p.data.copy(); ob.hide_render = ob.hide_viewport = False
    ob.name = f"{aid}_{len(STATE['props'])}"
    ob.location = loc; ob.rotation_euler = (math.radians(tilt[0]), math.radians(tilt[1]), math.radians(yaw)); ob.scale = sc
    d0 = p.dimensions; dims = Vector((d0.x * sc[0], d0.y * sc[1], d0.z * sc[2]))
    STATE["props"].append({"asset": aid, "obj": ob.name, "loc": list(loc), "yaw": yaw, "dims": list(dims)})
    if collide:
        collider(ob.name, (loc[0], loc[1], loc[2] + dims.z / 2), tuple(dims), yaw)
    return ob


# ---------------------------------------------------------------- markers
def light(name, loc, power=900.0, radius=.25, bulb=True, range_studs=24, bulb_offset=(0, 0, 0)):
    """Sparse pale-yellow lamp marker. bulb=True adds a tiny glow_a emissive bulb mesh, drawn at loc + bulb_offset
    (the light itself stays at loc, e.g. keep it outside a cage/shade while the visible bulb sits inside the fixture)."""
    L = bpy.data.lights.new(name, "POINT"); L.energy = power; L.color = LAMP; L.shadow_soft_size = radius
    _link(bpy.data.objects.new(name, L)).location = loc
    STATE["lights"].append({"name": name, "pos": list(loc), "color": LAMP, "range": range_studs, "brightness_hint": round(power / 900, 2)})
    if bulb:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.18, segments=12, ring_count=8, location=Vector(loc) + Vector(bulb_offset))
        b = bpy.context.active_object; b.name = f"{name}_bulb"; b.data.materials.append(glow_mat())


def smog_light(name, loc, size=(10, 10), power=2000.0, color=(.72, .82, .7)):
    """Render-only soft grey-green area light (smog daylight through ceiling holes/windows). Faces down, invisible to
    the camera, tagged render_only (deleted by export(), not in the manifest). size: float or (x, y) studs."""
    sz = tuple(size) if hasattr(size, "__len__") else (size, size)
    A = bpy.data.lights.new(name, "AREA"); A.shape = "RECTANGLE"; A.size, A.size_y = sz; A.energy = power; A.color = color
    ob = _link(bpy.data.objects.new(name, A)); ob.location = loc; ob["render_only"] = True
    ob.visible_camera = False
    return ob


def door(name, center, width, height, yaw=0.0, leads_to=""):
    STATE["doors"].append({"name": name, "center": list(center), "width": width, "height": height, "yaw": yaw, "leads_to": leads_to})


def spawn(loc, yaw=0.0):
    STATE["spawn"] = {"pos": list(loc), "yaw": yaw}


def note(s):
    STATE["notes"].append(s)


# ---------------------------------------------------------------- finalize / render / export
def _box_uv(ob):
    tile = ob.active_material.get("tile", 8.0) if ob.active_material else 8.0
    me = ob.data; bm = bmesh.new(); bm.from_mesh(me)
    uvl = bm.loops.layers.uv.verify(); mw = ob.matrix_world
    for f in bm.faces:
        n = (mw.to_3x3() @ f.normal); ax = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            w = mw @ l.vert.co
            l[uvl].uv = ((w.y, w.z), (w.x, w.z), (w.x, w.y))[ax]
            l[uvl].uv = (l[uvl].uv[0] / tile, l[uvl].uv[1] / tile)
    bm.to_mesh(me); bm.free()


def finalize():
    """Apply modifiers/curves, remove cutters, world-space box UVs on shell geometry, smooth/flat shading."""
    sc = bpy.context.scene
    for ob in list(sc.objects):
        if ob.type == "CURVE":
            bpy.context.view_layer.objects.active = ob; bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True)
            bpy.ops.object.convert(target="MESH")
    for ob in list(sc.objects):
        if ob.type == "MESH" and ob.modifiers and not ob.get("cutter"):
            dg = bpy.context.evaluated_depsgraph_get()
            me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); ob.modifiers.clear(); ob.data = me
            if ob.get("has_hole"):  # smooth only the non axis-aligned faces (hole walls + bevels); flat faces stay flat
                for p in me.polygons: p.use_smooth = max(abs(c) for c in p.normal) < .98
    for ob in list(sc.objects):
        if ob.get("cutter"): bpy.data.objects.remove(ob)
    for ob in sc.objects:
        if ob.type == "MESH" and ob.name in STATE["boxuv"]:
            _box_uv(ob)


def _cam(name, loc, look, lens=18, ortho=None):
    c = bpy.data.cameras.new(name); c.lens = lens; c.clip_start = .1; c.clip_end = 2000
    if ortho: c.type = "ORTHO"; c.ortho_scale = ortho
    ob = _link(bpy.data.objects.new(name, c)); ob.location = loc
    d = Vector(look) - Vector(loc); ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return ob


def render(room, cams, top=None, samples=48, ambient=(.035, .045, .035), ambient_strength=1.0, exposure=1.2, avatar=None, res=(1280, 720), haze=None):
    """cams: list of (label, loc, look_at). Eye height ~4.5 studs. top: (cx, cy, ortho_size) for top-down with ceiling hidden.
    avatar: (x, y) or (x, y, z_feet) to place a 2x1x5-stud scale proxy (z_feet lets it stand on stairs/landings).
    haze: optional world volume-scatter density (e.g. .004) for smog shafts; removed with the world at export."""
    sc = bpy.context.scene; d = OUT / room; d.mkdir(parents=True, exist_ok=True)
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples; sc.cycles.use_denoising = True
    import os
    sc.render.threads_mode = "FIXED"; sc.render.threads = max(2, (os.cpu_count() or 8) // 4)  # several agents render at once
    sc.render.resolution_x, sc.render.resolution_y = res; sc.view_settings.exposure = exposure
    w = bpy.data.worlds.new("smog"); sc.world = w
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (*ambient, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = ambient_strength
    if haze:
        N = w.node_tree.nodes; vs = N.new("ShaderNodeVolumeScatter"); vs.inputs["Density"].default_value = haze
        vs.inputs["Color"].default_value = (.8, .9, .8, 1); w.node_tree.links.new(vs.outputs["Volume"], N["World Output"].inputs["Volume"])
    av = None
    if avatar:
        m = bpy.data.materials.new("avatar_proxy"); m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.25, .25, .27, 1)
        bpy.ops.mesh.primitive_cube_add(location=(avatar[0], avatar[1], (avatar[2] if len(avatar) > 2 else 0) + 2.5)); av = bpy.context.active_object
        av.scale = (1, .5, 2.5); av.name = "AVATAR_PROXY_5stud"; av.data.materials.append(m); av["render_only"] = True
    out = []
    for label, loc, look in cams:
        sc.camera = _cam(label, loc, look); sc.render.filepath = str(d / f"{room}_{label}.png")
        bpy.ops.render.render(write_still=True); out.append(sc.render.filepath)
    if top:
        hidden = [o for o in sc.objects if o.type == "MESH" and o.get("ceiling")]
        for o in hidden: o.hide_render = True
        sc.camera = _cam("top", (top[0], top[1], 200), (top[0], top[1], 0), ortho=top[2])
        w.node_tree.nodes["Background"].inputs["Strength"].default_value = ambient_strength * 6
        sc.render.filepath = str(d / f"{room}_top.png"); bpy.ops.render.render(write_still=True); out.append(sc.render.filepath)
        for o in hidden: o.hide_render = False
        w.node_tree.nodes["Background"].inputs["Strength"].default_value = ambient_strength
    if av:
        bpy.data.objects.remove(av)
    print("RENDERED", out)
    return out


def _tris(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def _rbx(v):  # Blender (x,y,z) -> Roblox (x, y_up, z) with FBX axis_up=Y, forward=-Z
    return [round(v[0], 3), round(v[2], 3), round(-v[1], 3)]


def export(room):
    """Join by material (one MeshPart per material, split under TRI_CAP), export FBX, copy maps, write manifest."""
    sc = bpy.context.scene; d = OUT / room; (d / "textures").mkdir(parents=True, exist_ok=True)
    for o in list(sc.objects):
        if o.type == "CAMERA" or o.get("render_only") or o.name.startswith("AVATAR"): bpy.data.objects.remove(o)
    meshes = [o for o in sc.objects if o.type == "MESH"]
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.data = o.data.copy(); o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.make_single_user(object=True, obdata=True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for o in meshes:  # split multi-material objects
        if len(o.material_slots) > 1:
            bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
            bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.separate(type="MATERIAL"); bpy.ops.object.mode_set(mode="OBJECT")
    groups = {}
    for o in [o for o in sc.objects if o.type == "MESH" and o.material_slots and o.material_slots[0].material]:
        groups.setdefault(o.material_slots[0].material.name, []).append(o)
    parts = []
    for mname, obs in groups.items():
        chunks, cur, n = [], [], 0
        for o in sorted(obs, key=lambda o: o.location.x + sum(v.co.x for v in o.data.vertices[:1])):
            t = _tris(o)
            if cur and n + t > TRI_CAP: chunks.append(cur); cur, n = [], 0
            cur.append(o); n += t
        chunks.append(cur)
        for i, ch in enumerate(chunks):
            bpy.ops.object.select_all(action="DESELECT")
            for o in ch: o.select_set(True)
            bpy.context.view_layer.objects.active = ch[0]
            if len(ch) > 1: bpy.ops.object.join()
            j = bpy.context.view_layer.objects.active
            j.name = f"{room}_{mname}" + (f"_{i}" if len(chunks) > 1 else "")
            bpy.ops.object.origin_set(type="ORIGIN_GEOMETRY", center="BOUNDS")
            M = j.material_slots[0].material
            maps = json.loads(M.get("maps", "{}"))
            for k, p in maps.items():
                shutil.copy(OUT / p, d / "textures" / pathlib.Path(p).name)
            bb = [j.matrix_world @ Vector(c) for c in j.bound_box]
            lo = [min(c[i] for c in bb) for i in range(3)]; hi = [max(c[i] for c in bb) for i in range(3)]
            rl, rh = _rbx(lo), _rbx(hi)
            parts.append({"name": j.name, "material": mname, "tris": _tris(j),
                          "maps": {k: "textures/" + pathlib.Path(p).name for k, p in maps.items()},
                          "alpha": bool(M.get("alpha")), "glow": bool(M.get("glow")), "uv_tiles": not bool(M.get("alpha")) and "tile" in M,
                          "bbox_min": [min(a, b) for a, b in zip(rl, rh)], "bbox_max": [max(a, b) for a, b in zip(rl, rh)],
                          "collide": False})
            if _tris(j) > TRI_CAP:
                note(f"{j.name} exceeds TRI_CAP ({_tris(j)})")
    bpy.ops.object.select_all(action="SELECT")
    for o in sc.objects:
        if o.type != "MESH": o.select_set(False)
    bpy.ops.export_scene.fbx(filepath=str(d / f"{room}.fbx"), use_selection=True, axis_up="Y", axis_forward="-Z",
                             apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", bake_anim=False,
                             path_mode="RELATIVE", object_types={"MESH"})
    def conv_box(c):
        return {**c, "center": _rbx(c["center"]), "size": [c["size"][0], c["size"][2], c["size"][1]], "yaw_deg_about_up": c["yaw"]}
    man = {"room": room, "units": "studs", "studs_per_metre_for_props": S,
           "frame": "Roblox: +Y up; Blender (x,y,z) -> Roblox (x, z, -y); origin = room floor centre at (0,0,0)",
           "fbx": f"{room}.fbx", "total_tris": sum(p["tris"] for p in parts), "parts": parts,
           "colliders": [conv_box(c) for c in STATE["colliders"]],
           "lights": [{**l, "pos": _rbx(l["pos"])} for l in STATE["lights"]],
           "doors": [{**x, "center": _rbx(x["center"])} for x in STATE["doors"]],
           "spawn": STATE["spawn"] and {**STATE["spawn"], "pos": _rbx(STATE["spawn"]["pos"])},
           "props": [{"asset": p["asset"], "pos": _rbx(p["loc"]), "yaw": p["yaw"], "dims_studs": p["dims"]} for p in STATE["props"]],
           "notes": STATE["notes"] + ["Visual MeshParts: CanCollide=false; build collision from 'colliders' as invisible anchored Parts.",
                                      "Shell parts use world-space tiling UVs (uv_tiles): textures must repeat (default MeshPart wrap).",
                                      "Recreate lights as PointLight (pale yellow) at 'lights'; glow_a parts are tiny bulbs only."]}
    (d / f"{room}.manifest.json").write_text(json.dumps(man, indent=1))
    print("EXPORTED", room, "parts", len(parts), "tris", man["total_tris"])
    return man
