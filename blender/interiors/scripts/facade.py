"""facade.py - facade / street-dressing kit on top of ilib (Blender 5.2, headless). Studs, Z up. All decorative.

    import ilib as L; import facade as F
    L.reset(); L.OUT = L.ROOT
    w = F.tenement("T1", -44, -14, 0, 34, floors=6, seed=1, street_sides=("E",))   # -> Windows (list of dicts)
    F.fire_escape("FE1", w.frames["E"], (8, 22), (2, 5), wins=w)
    F.balconies("B1", w); F.ac_units(w, .3); F.roof_clutter("R1", -44, -14, 0, 34, w.roof_z)
    F.cables([...], [...], sag=4, count=6); F.pole("P1", (x, y, 0), 34)
    F.blade_sign("bar", (x, y, z), 9, glyph_seed=3, normal=(1, 0, 0)); F.billboard(...); F.lantern(...)
    F.street("St", -14, 14, 0, 110, cars=[(0, 40, 20, "wreck")])

Every function builds merged meshes per material (flat boxes, 12 tris each) so a whole street stays cheap.
Emissive meshes are separate objects: Window_lit_*, Blade_*_glow, Sign_*_glow, Lantern_*_glow (colour param, default L.LAMP).
Non-emissive parts of signs are Blade_*, Sign_*, Lantern_*. Faces are axis aligned (S/N/E/W) - buildings are rectangles.
"""
import sys, math, random, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import bpy, bmesh, numpy as np
from mathutils import Vector
import ilib as L

V = Vector
_BF = [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


# ---------------------------------------------------------------- mesh accumulator
class Acc:
    """Collects geometry per material into bmeshes; flush() makes one object per material.
    alias[matname] = object name (used for Blade_/Sign_/Lantern_/Window_lit_ parts)."""
    def __init__(s, prefix):
        s.prefix, s.g, s.alias = prefix, {}, {}

    def _bm(s, m, uv=False):
        key = (m.name, uv)
        if key not in s.g:
            bm = bmesh.new()
            if uv: bm.loops.layers.uv.new("UVMap")
            s.g[key] = (m, bm)
        return s.g[key][1]

    def box(s, m, a, b):
        x0, x1 = sorted((a[0], b[0])); y0, y1 = sorted((a[1], b[1])); z0, z1 = sorted((a[2], b[2]))
        if x1 - x0 < 1e-4 or y1 - y0 < 1e-4 or z1 - z0 < 1e-4: return
        bm = s._bm(m)
        vs = [bm.verts.new(p) for p in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                                        (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))]
        for f in _BF: bm.faces.new([vs[i] for i in f])

    def fbox(s, F, m, u0, u1, d0, d1, z0, z1):
        s.box(m, F.w(u0, d0, z0), F.w(u1, d1, z1))

    def beam(s, m, p, q, w, h, up=None):
        p, q = V(p), V(q); a = q - p
        if a.length < 1e-4: return
        a.normalize(); up = up or (V((0, 0, 1)) if abs(a.z) < .95 else V((1, 0, 0)))
        side = a.cross(up).normalized() * (w / 2); upv = side.cross(a).normalized() * (h / 2)
        bm = s._bm(m); cs = (-side - upv, side - upv, side + upv, -side + upv)
        vs = [bm.verts.new(p + c) for c in cs] + [bm.verts.new(q + c) for c in cs]
        for f in _BF: bm.faces.new([vs[i] for i in f])

    def frustum(s, m, p, q, r0, r1=None, sides=6, cap=False):
        p, q = V(p), V(q); a = q - p; r1 = r0 if r1 is None else r1
        if a.length < 1e-4: return
        a.normalize(); ref = V((0, 0, 1)) if abs(a.z) < .95 else V((1, 0, 0))
        e1 = a.cross(ref).normalized(); e2 = a.cross(e1); bm = s._bm(m)
        rings = []
        for pt, r in ((p, r0), (q, r1)):
            rings.append([bm.verts.new(pt + (e1 * math.cos(2 * math.pi * i / sides) + e2 * math.sin(2 * math.pi * i / sides)) * r) for i in range(sides)])
        for i in range(sides):
            j = (i + 1) % sides; bm.faces.new((rings[0][i], rings[0][j], rings[1][j], rings[1][i]))
        if cap:
            bm.faces.new(rings[0][::-1]); bm.faces.new(rings[1])

    def tube(s, m, p, q, r, sides=4):
        s.frustum(m, p, q, r, r, sides)

    def sphere(s, m, c, rx, ry, rz, us=8, vs=6):
        bm = s._bm(m); g = bmesh.ops.create_uvsphere(bm, u_segments=us, v_segments=vs, radius=1.0)["verts"]
        for v in g: v.co = V((v.co.x * rx + c[0], v.co.y * ry + c[1], v.co.z * rz + c[2]))

    def quad(s, m, pts, uvs):
        bm = s._bm(m, True); f = bm.faces.new([bm.verts.new(p) for p in pts]); uvl = bm.loops.layers.uv["UVMap"]
        for l, uv in zip(f.loops, uvs): l[uvl].uv = uv

    def flush(s):
        out = []
        for (mn, uv), (m, bm) in s.g.items():
            if not bm.faces: bm.free(); continue
            if not uv: bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            nm = s.alias.get(mn) or f"{s.prefix}_{mn.replace('fk_', '')}" + ("_uv" if uv else "")
            me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free()
            ob = L._link(bpy.data.objects.new(nm, me)); me.materials.append(m)
            if not uv: L.STATE["boxuv"].add(ob.name)
            out.append(ob)
        s.g.clear(); return out


class Face:
    """An axis-aligned facade plane. side S(y=y0, out -y) N(y=y1, out +y) W(x=x0, out -x) E(x=x1, out +x).
    u runs along +x (S/N) or +y (W/E); d = distance out of the wall; z up."""
    def __init__(s, side, plane, u0, u1, gh=14.0, fh=11.0):
        s.side, s.p, s.u0, s.u1, s.gh, s.fh = side, plane, u0, u1, gh, fh
        s.n = {"S": -1, "W": -1, "N": 1, "E": 1}[side]; s.alongx = side in "SN"
        s.yaw = {"S": 0, "N": 180, "E": 90, "W": -90}[side]

    def w(s, u, d, z):
        return V((u, s.p + s.n * d, z)) if s.alongx else V((s.p + s.n * d, u, z))

    def uof(s, p): return p[0] if s.alongx else p[1]
    def base(s, k): return s.gh + (k - 1) * s.fh
    @property
    def nv(s): return V((0, s.n, 0)) if s.alongx else V((s.n, 0, 0))
    @property
    def tv(s): return V((1, 0, 0)) if s.alongx else V((0, 1, 0))

    @staticmethod
    def at(anchor, normal):
        nx, ny = normal[0], normal[1]
        side = ("E" if nx > 0 else "W") if abs(nx) > abs(ny) else ("N" if ny > 0 else "S")
        p = anchor[0] if side in "EW" else anchor[1]
        return Face(side, p, -1e9, 1e9)


class Windows(list):
    """List of window dicts (face, u, z0, z1, w, floor, col, state, used) + .frames {side: Face}, .roof_z, .bbox, .name."""
    frames = {}; roof_z = 0.0; bbox = None; name = ""


# ---------------------------------------------------------------- materials
def flat(name, rgb, rough=.8, metal=0.0, emit=None, strength=6.0):
    if name in L._mats: return L._mats[name]
    M = bpy.data.materials.new(name); b = M.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = strength; M["glow"] = True
    M["maps"] = json.dumps({}); L._mats[name] = M
    return M


def emit_mat(color=L.LAMP, strength=6.0):
    """Shared emissive material for a colour (pale yellow default; pass neon later). One material per colour/strength."""
    return flat(f"fk_emit_{color[0]:.2f}_{color[1]:.2f}_{color[2]:.2f}_{strength:g}", tuple(c * .15 for c in color), 0.5, 0, color, strength)


def kit():
    M = L.mat; k = {}
    k["rust"] = M("fk_rust", "rusty_metal_02", seed=6, desat=.5, dark=.6, metal=.6)
    k["grate"] = M("fk_grate", "metal_grate_rusty", seed=3, desat=.5, dark=.55, metal=.6)
    k["shutter"] = M("fk_shutter", "rusty_metal_shutter", seed=7, desat=.5, dark=.55, metal=.5)
    k["tin"] = M("fk_tin", "rusty_corrugated_iron", seed=8, desat=.5, dark=.6, metal=.5)
    k["wood"] = M("fk_wood", "wood_peeling_paint_weathered", seed=12, desat=.55, dark=.55)
    k["plank"] = M("fk_plank", "weathered_planks", seed=13, desat=.5, dark=.5)
    k["dark"] = M("fk_dark", "rusty_metal_02", seed=16, desat=.8, dark=.12)
    k["conc"] = M("fk_conc", "dirty_concrete", seed=2, desat=.5, dark=.4, wet=.6)
    k["trim"] = M("fk_trim", "concrete_wall_008", seed=5, desat=.6, dark=.42, wet=.8, rough_add=-.1, tint=(.92, .97, .92))
    k["brick"] = M("fk_brick", "red_brick", over="concrete_moss", over_amt=.12, seed=9, desat=.3, dark=.55, tint=(1.1, .95, .85))   # opt-in only (mat_wall=)
    k["wall"] = M("fk_wall", "precast_concrete_wall", seed=9, desat=.6, dark=.4, wet=.8, tint=(.92, .97, .93))   # default wall: seamed concrete
    k["roof"] = M("fk_roof", "dirty_concrete", over="concrete_moss", over_amt=.35, seed=3, dark=.35)
    for nm, tn in (("a", (1.2, .72, .55)), ("b", (.75, .95, .8)), ("c", (.8, .85, 1.0))):
        k["awn_" + nm] = M("fk_awn_" + nm, "rough_linen", seed=1, desat=.5, dark=.55, tint=tn)
    k["glass"] = flat("fk_glass", (.025, .035, .035), .06)
    k["rubber"] = flat("fk_rubber", (.012, .012, .012), .45)
    for nm, c in (("a", (.33, .3, .24)), ("b", (.22, .27, .22)), ("c", (.36, .22, .16)), ("d", (.28, .28, .3))):
        k["cloth_" + nm] = flat("fk_cloth_" + nm, c, .95)
    k["curtain"] = flat("fk_curtain", (.12, .09, .06), .95)
    return k


# ---------------------------------------------------------------- glyph signage (invented characters)
def _glyph_cell(rng, n):
    m = np.zeros((n, n), np.float32); t = max(2, int(n * .075)); lo, hi = int(n * .16), int(n * .84)
    for _ in range(int(rng.integers(3, 7))):
        k = int(rng.integers(0, 6)); a, b = sorted(int(v) for v in rng.integers(lo, hi, 2))
        if b - a < t * 3: b = min(hi, a + t * 3); a = b - t * 3
        c = int(rng.integers(lo, hi - t))
        if k == 0: m[c:c + t, a:b] = 1
        elif k == 1: m[a:b, c:c + t] = 1
        elif k == 2:
            fl = rng.random() < .5
            for i in range(b - a):
                y = lo + (i * (hi - lo - t)) // max(1, b - a); x = a + i
                m[(hi - t - y + lo) if fl else y:, :][:t, x:x + t] = 1
        elif k == 3:
            m[a:b, a:a + t] = 1; m[a:b, b - t:b] = 1; m[a:a + t, a:b] = 1; m[b - t:b, a:b] = 1
        elif k == 4: m[c:c + 2 * t, a:a + 2 * t] = 1
        else: m[a:a + t, a:b] = 1; m[a:b, b - t:b] = 1
    return m


def glyph_tex(seed, cols, rows, cell=96, paint=None):
    """Invented glyph sheet. Returns (face_rgba, glow_rgba) top-down->bottom-first arrays; face = faded flaking paint with
    glyphs, glow = glyph alpha mask with some cells dead (rgb white, tinted by the emissive material)."""
    rng = np.random.default_rng(seed); w, h = cols * cell, rows * cell
    mask = np.zeros((h, w), np.float32); alive = np.zeros((h, w), np.float32)
    for r in range(rows):
        for c in range(cols):
            sl = (slice(r * cell, (r + 1) * cell), slice(c * cell, (c + 1) * cell))
            mask[sl] = _glyph_cell(rng, cell); alive[sl] = 1.0 if rng.random() < .8 else 0.0
    nz = np.tile(L.noise(seed, 5, 256), (h // 256 + 1, w // 256 + 1))[:h, :w]
    nz2 = np.tile(L.noise(seed + 3, 24, 256), (h // 256 + 1, w // 256 + 1))[:h, :w]
    pal = [(.34, .13, .09), (.26, .29, .21), (.42, .34, .17), (.17, .21, .23)]
    base = np.array(paint or pal[seed % 4], np.float32)
    flake = L._ss(.6, .72, nz2)[..., None]
    img = base * (.7 + .55 * nz[..., None]) * (1 - flake) + np.float32([.2, .12, .08]) * (.6 + nz[..., None]) * flake
    g = (mask * (.35 + .65 * nz2) * (1 - flake[..., 0] * .85))[..., None]
    img = img * (1 - g) + np.float32([.7, .64, .46]) * g * .6
    yy, xx = np.mgrid[0:h, 0:w]; edge = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy))
    img *= (.45 + .55 * L._ss(0, 7, edge.astype(np.float32)))[..., None]
    img *= (1 - .35 * L._ss(.4, .9, nz2))[..., None]
    face = np.concatenate([np.clip(img, 0, 1), np.ones((h, w, 1), np.float32)], 2)[::-1]
    a = (mask * alive * L._ss(.2, .5, nz2 + .35))[..., None]
    glow = np.concatenate([np.ones((h, w, 3), np.float32), a], 2)[::-1]
    return face.copy(), glow.copy()


def _tex_mat(name, arr, rough=.65, alpha=False, emit=None, strength=6.0):
    if name in L._mats: return L._mats[name]
    pa, ia = L._save(arr, f"{name}_albedo")
    pr, ir = L._save(np.full((8, 8, 3), rough, np.float32), f"{name}_roughness", True)
    pn, inn = L._save(np.broadcast_to(np.float32([.5, .5, 1]), (8, 8, 3)).copy(), f"{name}_normal", True)
    M = L._material(name, ia, ir, inn, alpha=alpha, emit=emit)
    if emit:
        M.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = strength; M["glow"] = True
    if alpha: M["alpha"] = True
    M["maps"] = json.dumps({"color": str(pa.relative_to(L.OUT)), "roughness": str(pr.relative_to(L.OUT)), "normal": str(pn.relative_to(L.OUT))})
    L._mats[name] = M
    return M


def _sign_mats(tag, seed, cols, rows, glow, strength, paint=None):
    face, g = glyph_tex(seed, cols, rows, paint=paint)
    g[..., :3] = glow
    return (_tex_mat(f"{tag}", face, .6), _tex_mat(f"{tag}_glow", g, .5, True, glow, strength))


def _vquad(A, F, m, u0, u1, d, z0, z1, flip=False):
    """Vertical quad on a Face plane at depth d, uv 0..1 (flip mirrors u)."""
    a, b = (1, 0) if flip else (0, 1)
    A.quad(m, [F.w(u0, d, z0), F.w(u1, d, z0), F.w(u1, d, z1), F.w(u0, d, z1)], [(a, 0), (b, 0), (b, 1), (a, 1)])


# ---------------------------------------------------------------- decals on walls
def _decals(k):
    return dict(
        stain=[L.decal_mat("fk_dec_stain_a", "dirty_concrete", seed=12, fade="top", amt=.8, dark=.15),
               L.decal_mat("fk_dec_stain_b", "dirty_concrete", seed=17, fade="top", amt=1.0, dark=.1)],
        moss=L.decal_mat("fk_dec_moss", "concrete_moss", seed=11, fade="bottom", amt=.6),
        patch=[L.soft_decal("fk_dec_patch_a", "worn_cracked_plaster", seed=21, amt=.8, dark=.75),
               L.soft_decal("fk_dec_patch_b", "rough_plaster_broken", seed=23, amt=.8, dark=.7)],
        grime=L.soft_decal("fk_dec_grime", "dirty_concrete", seed=25, amt=.9, dark=.25))


def _wall_decal(D, F, m, u0, u1, z0, z1, off=.06):
    _vquad(D, F, m, u0, u1, off, z0, z1)


# ---------------------------------------------------------------- tenement
def tenement(name, x0, x1, y0, y1, floors, floor_h=11, mat_wall=None, mat_trim=None, seed=0, street_sides=("S",), bay=7.6, side_faces=("S", "N")):
    """Facade-complete building mass. Street faces: window grid with recessed openings, frames, sills, lintels, 10-20% boarded,
    some shuttered/barred, a few lit (Window_lit_<name> emissive + cloth curtains), pilasters, string courses, dentil cornice,
    pipes, stains, ground-floor shopfronts (roller shutters, awnings, fascia signs, doors). Returns Windows."""
    R = random.Random(seed); k = kit(); T = 2.0
    mw, mt = mat_wall or k["wall"], mat_trim or k["trim"]
    gh = floor_h + 3.5; H = gh + floors * floor_h
    A, Lit, D = Acc(name), Acc(name), Acc(name)
    Lit.alias[emit_mat(L.LAMP, 3.0).name] = f"Window_lit_{name}"
    dec = _decals(k)
    wins = Windows(); wins.name, wins.bbox, wins.roof_z, wins.frames, wins.floor_h, wins.gh = name, (x0, x1, y0, y1), H + 2.1, {}, floor_h, gh
    S = street_sides; SH = set(S) | set(side_faces)     # SH: faces that get a window shell (side faces get sparse windows, no shops)
    cx0, cx1 = x0 + (T if "W" in SH else 0), x1 - (T if "E" in SH else 0)
    cy0, cy1 = y0 + (T if "S" in SH else 0), y1 - (T if "N" in SH else 0)
    A.box(mw, (cx0, cy0, 0), (cx1, cy1, H - .3))
    A.box(k["roof"], (x0, y0, H - .3), (x1, y1, H))
    faces = {"S": Face("S", y0, x0, x1, gh, floor_h), "N": Face("N", y1, x0, x1, gh, floor_h),
             "W": Face("W", x0, y0, y1, gh, floor_h), "E": Face("E", x1, y0, y1, gh, floor_h)}
    for sd in "SNWE":                                 # parapet on every side
        F = faces[sd]; u = F.u0
        while u < F.u1 - .5:
            seg = min(R.uniform(4, 9), F.u1 - u)
            if R.random() > .14: A.fbox(F, mw, u, u + seg, -1.5, -.2, H, H + R.uniform(2.2, 3.4))
            u += seg
    for sd in "SNWE":
        F = faces[sd]; ulen = F.u1 - F.u0
        sparse = sd not in S
        if sparse:                                    # party / side wall: water stains, then a sparse light-well window grid
            for _ in range(int(ulen / 9)):
                uu = R.uniform(F.u0 + 2, F.u1 - 6); _wall_decal(D, F, R.choice(dec["stain"]), uu, uu + R.uniform(3, 6), H - R.uniform(18, 50), H - 1, .05)
            if sd not in side_faces: continue
        wins.frames[sd] = F
        ncol = max(2, round((ulen - 2) / bay)); cw = ulen / ncol
        door_c = R.randrange(ncol); gtype = ["door" if c == door_c else R.choice(["shop", "shop", "shop", "window"]) for c in range(ncol)]
        bc = R.randrange(1, ncol - 1) if (ncol > 2 and not sparse) else -1; fa = R.randint(2, max(2, floors - 2)); fb = min(floors, fa + R.randint(1, 3))
        colw = [R.uniform(3.1, 3.9) if R.random() > .25 else cw - 3.0 for c in range(ncol)]
        # --- shell: per cell jambs + bands around the openings
        for c in range(ncol):
            cu0, cu1 = F.u0 + c * cw, F.u0 + (c + 1) * cw; uc = (cu0 + cu1) / 2; ops = []
            gt = gtype[c]
            if sparse: pass
            elif gt == "shop": ops.append(dict(z0=.8, z1=9.8, w=min(cw - 1.8, 6.4), uc=uc, kind="shop", floor=0))
            elif gt == "door": ops.append(dict(z0=.8, z1=9.6, w=4.4, uc=uc, kind="door", floor=0))
            else: ops.append(dict(z0=3.2, z1=8.4, w=4.0, uc=uc, kind="gwin", floor=0))
            for fl in range(1, floors + 1):
                b = gh + (fl - 1) * floor_h; z0 = b + floor_h * .21; z1 = z0 + floor_h * .56; r = R.random()
                st = "boarded" if r < .14 else "shutter" if r < .25 else "barred" if r < .33 else "lit" if r < .39 else "open"
                if sparse and R.random() > .4: continue
                if c == bc and fa <= fl <= fb: continue
                ops.append(dict(z0=z0, z1=z1, w=colw[c], uc=uc, kind="win", floor=fl, state=st, col=c))
            zc = 0
            for o in ops:
                ul, ur = o["uc"] - o["w"] / 2, o["uc"] + o["w"] / 2
                A.fbox(F, mw, cu0, ul, -T, 0, o["z0"], o["z1"]); A.fbox(F, mw, ur, cu1, -T, 0, o["z0"], o["z1"])
                A.fbox(F, mw, cu0, cu1, -T, 0, zc, o["z0"]); zc = o["z1"]
            A.fbox(F, mw, cu0, cu1, -T, 0, zc, H)
            for o in ops: o["cw"] = cw; _opening(A, Lit, D, F, k, R, mt, o, T, floor_h, wins, dec, cw)
        if bc >= 0:                                   # illegal bump-out bay on brackets
            bu0, bu1 = F.u0 + bc * cw + .5, F.u0 + (bc + 1) * cw - .5; bz0, bz1 = F.base(fa) + 1, F.base(fb) + floor_h - .5
            A.fbox(F, k["conc"], bu0, bu1, 0, 2.6, bz0, bz1); A.fbox(F, k["trim"], bu0 - .3, bu1 + .3, 0, 2.9, bz1, bz1 + .5)
            for u_ in (bu0 + .8, bu1 - .8): A.beam(k["rust"], F.w(u_, .1, bz0 - 4), F.w(u_, 2.4, bz0), .3, .4)
            for fl in range(fa, fb + 1):
                zz = F.base(fl) + floor_h * .2; ww_ = (bu1 - bu0) * .6; uu_ = (bu0 + bu1) / 2
                A.fbox(F, k["dark"], uu_ - ww_ / 2, uu_ + ww_ / 2, 2.55, 2.75, zz, zz + 5.5); A.fbox(F, k["wood"], uu_ - ww_ / 2 - .3, uu_ + ww_ / 2 + .3, 2.6, 3.0, zz + 5.2, zz + 5.7)
                A.fbox(F, k["wood"], uu_ - ww_ / 2 - .3, uu_ - ww_ / 2, 2.6, 3.0, zz, zz + 5.5); A.fbox(F, k["wood"], uu_ + ww_ / 2, uu_ + ww_ / 2 + .3, 2.6, 3.0, zz, zz + 5.5)
                A.fbox(F, k["trim"], uu_ - ww_ / 2 - .4, uu_ + ww_ / 2 + .4, 2.6, 3.4, zz - .5, zz)
        # --- pilasters, string courses, cornice, pipes
        for uu in (F.u0, F.u1 - 1.8): A.fbox(F, mt, uu, uu + 1.8, 0, .6, 0, H)
        A.fbox(F, mt, F.u0 - .3, F.u1 + .3, -.2, 1.3, gh - .5, gh + .7)
        if floors >= 5: A.fbox(F, mt, F.u0 - .2, F.u1 + .2, -.2, .9, gh + 3 * floor_h - .4, gh + 3 * floor_h + .3)
        A.fbox(F, mt, F.u0 - .3, F.u1 + .3, -.2, .7, H - 2.4, H)
        for z, d, h in ((H, 1.2, .5), (H + .5, 2.0, .5), (H + 1.0, 2.8, .7), (H + 1.7, 3.1, .4)):
            A.fbox(F, mt, F.u0 - .8, F.u1 + .8, -.2, d, z, z + h)
        uu = F.u0 + .5
        while uu < F.u1 - 1: A.fbox(F, mt, uu, uu + .7, .6, 1.2, H - .9, H - .05) if R.random() > .06 else None; uu += 1.7
        for c in range(ncol + 1):
            uu = F.u0 + c * cw; A.fbox(F, mt, uu - .7, uu + .7, .6, 1.7, H - 2.4, H - .9)
        for _ in range(2):                            # drainpipes
            uu = F.u0 + R.randrange(1, ncol) * cw + R.choice((-1, 1)) * (colw[0] / 2 + 1.0)
            A.tube(k["rust"], F.w(uu, .5, 0), F.w(uu, .5, H - 1), .38, 6)
            for zz in range(4, int(H), 9): A.fbox(F, k["rust"], uu - .5, uu + .5, .1, .6, zz, zz + .5)
        for _ in range(3):                            # surface conduit bundle
            uu = F.u0 + R.uniform(2, ulen - 2); z0 = R.uniform(3, 12); z1 = R.uniform(H * .5, H - 3)
            for j in range(R.randint(2, 4)): A.tube(k["rubber"], F.w(uu + j * .45, .3, z0), F.w(uu + j * .45 + R.uniform(-.2, .2), .3, z1), .12)
        for _ in range(int(ulen / 4)):                # patches, grime, moss
            uu = R.uniform(F.u0 + 1, F.u1 - 8); zz = R.uniform(2, H - 14)
            _wall_decal(D, F, R.choice(dec["patch"] + [dec["grime"]]), uu, uu + R.uniform(4, 9), zz, zz + R.uniform(5, 12), .07)
        _wall_decal(D, F, dec["moss"], F.u0, F.u1, .8, 8, .08)
        for zz, hh in ((H - 2.4, 14), (gh - .5, 6)):
            u = F.u0
            while u < F.u1 - 3:
                ln = R.uniform(2, 5); _wall_decal(D, F, R.choice(dec["stain"]), u, u + ln, zz - hh * R.uniform(.5, 1), zz, .1); u += ln + R.uniform(.5, 4)
    A.flush(); Lit.flush(); D.flush()
    return wins


def _opening(A, Lit, D, F, k, R, mt, o, T, fh, wins, dec, cw):
    uc, w, z0, z1, kind = o["uc"], o["w"], o["z0"], o["z1"], o["kind"]
    ul, ur = uc - w / 2, uc + w / 2; h = z1 - z0
    A.fbox(F, k["dark"], ul, ur, -T - .1, -T + .25, z0, z1)
    if kind in ("shop", "door", "gwin"):
        if kind == "shop":
            hs = R.choice((.12, .35, .6, 1.0, 1.0)) * h                         # roller shutter, partly raised
            A.fbox(F, k["shutter"], ul + .1, ur - .1, -.55, -.2, z1 - hs, z1)
            A.fbox(F, k["rust"], ul - .3, ur + .3, -.3, .9, z1, z1 + 1.3)
            if hs < h * .9:                                                      # glimpse of looted interior
                A.fbox(F, k["wood"], ul + .6, ul + 2.4, -T + .4, -T + 2.4, z0, z0 + 3.2)
            aw = k[R.choice(("awn_a", "awn_b", "awn_c"))]; zt = z1 + 2.3
            A.beam(aw, F.w(uc, .3, zt), F.w(uc, 4.2, zt - 1.9), w + 1.4, .22)
            A.fbox(F, aw, ul - .7, ur + .7, 4.1, 4.3, zt - 2.9, zt - 1.8)
            A.fbox(F, k["wood"], ul - .8, ur + .8, 0, .7, zt + 1.1, zt + 3.6)    # fascia board (painted sign)
            sm, _g = _sign_mats(f"fk_fascia_{F.side}_{int(uc)}_{int(z0)}_{id(A) % 997}", R.randrange(10 ** 6), 4, 1, L.LAMP, 0.0)
            _vquad(A, F, sm, ul - .7, ur + .7, .72, zt + 1.2, zt + 3.5)
        elif kind == "door":
            A.fbox(F, k["wood"], ul + .5, ur - .5, -T + .5, -T + 1.0, z0, z1 - .6)
            for s in (0, 1): A.fbox(F, k["conc"], ul - .4, ur + .4, 0, 1.4 + s * 1.3, 0, .55 * (2 - s))
        else:
            for j in range(6): A.tube(k["rust"], F.w(ul + .5 + j * (w - 1) / 5, .1, z0), F.w(ul + .5 + j * (w - 1) / 5, .1, z1), .09)
            A.fbox(F, k["trim"], ul - .5, ur + .5, -.4, .9, z0 - .6, z0)
        A.fbox(F, mt, ul - .5, ul, -.1, .5, z0, z1 + .8); A.fbox(F, mt, ur, ur + .5, -.1, .5, z0, z1 + .8)
        A.fbox(F, mt, ul - .6, ur + .6, -.2, .9, z1, z1 + .9)
        return
    st = o["state"]
    wins.append(dict(face=F, u=uc, z0=z0, z1=z1, w=w, floor=o["floor"], col=o["col"], state=st, used=False, cw=o["cw"]))
    ft = .42; fd0, fd1 = -1.5, -.9
    for (a, b, c_, d_) in ((ul, ul + ft, z0, z1), (ur - ft, ur, z0, z1), (ul, ur, z0, z0 + ft), (ul, ur, z1 - ft, z1)):
        A.fbox(F, k["wood"], a, b, fd0, fd1, c_, d_)
    A.fbox(F, k["wood"], uc - ft / 3, uc + ft / 3, fd0, fd1, z0, z1)
    zt = z0 + h * .62; A.fbox(F, k["wood"], ul, ur, fd0, fd1, zt - ft / 3, zt + ft / 3)
    if st == "lit":
        Lit.fbox(F, emit_mat(L.LAMP, 3.0), ul + ft, ur - ft, -1.9, -1.8, z0 + ft, z1 - ft)
        cf = R.uniform(.3, .85); side = R.choice((0, 1)); cu = (ul + ft, ul + ft + (w - 2 * ft) * cf) if side else (ur - ft - (w - 2 * ft) * cf, ur - ft)
        A.fbox(F, k["curtain"], cu[0], cu[1], -1.35, -1.2, z0 + ft, z1 - ft)
        wins[-1]["lit"] = F.w(uc, -2.5, (z0 + z1) / 2)
        L.STATE["lights"].append({"name": f"{Lit.prefix}_win_{len(wins)}", "pos": list(F.w(uc, -1.9, (z0 + z1) / 2)), "color": L.LAMP, "range": 14, "brightness_hint": .3})
    else:
        for (a, b, c_, d_) in ((ul + ft, uc - ft / 3, z0 + ft, zt - ft / 3), (uc + ft / 3, ur - ft, z0 + ft, zt - ft / 3),
                               (ul + ft, uc - ft / 3, zt + ft / 3, z1 - ft), (uc + ft / 3, ur - ft, zt + ft / 3, z1 - ft)):
            if R.random() > .32: A.fbox(F, k["glass"], a, b, -1.25, -1.2, c_, d_)
        if R.random() < .35 and st != "boarded": A.fbox(F, k["curtain"], ul + ft, ur - ft, -1.35, -1.25, z1 - ft - h * R.uniform(.2, .55), z1 - ft)
    A.fbox(F, mt, ul - .5, ur + .5, -.5, 1.0, z0 - .55, z0 + .05)                 # sill
    A.fbox(F, mt, ul - .6, ur + .6, -.2, .7, z1, z1 + .8)                         # lintel
    A.fbox(F, mt, ul - .5, ul, -.1, .35, z0, z1); A.fbox(F, mt, ur, ur + .5, -.1, .35, z0, z1)
    if True:                                                                     # rain/soot streak under every sill
        _wall_decal(D, F, R.choice(dec["stain"]), uc - w * .45, uc + w * .45, z0 - R.uniform(4, 8), z0 - .5, .09)
    if st == "boarded":
        for j in range(R.randint(3, 5)):
            zz = z0 + h * (j + .5) / 5 + R.uniform(-.3, .3); tl = R.uniform(-.6, .6)
            A.beam(k["plank"], F.w(ul - .6, .2, zz), F.w(ur + .6, .5, zz + tl), .5, 1.0, up=V((0, 0, 1)))
    elif st == "shutter":
        hs = R.choice((.45, .7, 1.0)) * h
        A.fbox(F, k["shutter"], ul + .1, ur - .1, -.3, .1, z1 - hs, z1); A.fbox(F, k["rust"], ul - .2, ur + .2, -.2, .5, z1 - .1, z1 + .5)
    elif st == "barred":
        for j in range(5): A.tube(k["rust"], F.w(ul + .3 + j * (w - .6) / 4, .2, z0), F.w(ul + .3 + j * (w - .6) / 4, .2, z1), .08)
        for zz in (z0 + h * .3, z0 + h * .7): A.fbox(F, k["rust"], ul, ur, .1, .35, zz, zz + .25)


# ---------------------------------------------------------------- fire escape
def fire_escape(name, face, x_range, floors, depth=4.6, wins=None, seed=0, drop=True):
    """Stacked grated landings (floors=(f0,f1) inclusive), rails, zig-zag stair flights, partly dropped ladder."""
    F, k, R = face, kit(), random.Random(seed); A = Acc(name); ua, ub = x_range; f0, f1 = floors
    rust, gr = k["rust"], k["grate"]
    zs = {f: F.base(f) + 1.15 for f in range(f0, f1 + 1)}
    for f in range(f0, f1 + 1):
        z = zs[f]; top, mid = z + 3.3, z + 1.7
        A.fbox(F, gr, ua, ub, .15, depth, z - .3, z); A.fbox(F, rust, ua, ub, depth - .3, depth, z - .9, z - .3)
        A.fbox(F, rust, ua, ua + .3, .15, depth, z - .9, z - .3); A.fbox(F, rust, ub - .3, ub, .15, depth, z - .9, z - .3)
        for zz in (top, mid):
            A.tube(rust, F.w(ua, depth, zz), F.w(ub, depth, zz), .13); A.tube(rust, F.w(ua, .2, zz), F.w(ua, depth, zz), .13); A.tube(rust, F.w(ub, .2, zz), F.w(ub, depth, zz), .13)
        for uu in np.linspace(ua, ub, max(3, int((ub - ua) / 3.2) + 1)): A.tube(rust, F.w(uu, depth - .1, z), F.w(uu, depth - .1, top), .1)
        for uu in (ua + .1, ub - .1): A.tube(rust, F.w(uu, .3, z), F.w(uu, .3, top), .1)
        A.beam(rust, F.w((ua + ub) / 2 - 3, .2, z - 4.2), F.w((ua + ub) / 2 - 3, depth - .1, z - .8), .3, .5)
        A.beam(rust, F.w((ua + ub) / 2 + 3, .2, z - 4.2), F.w((ua + ub) / 2 + 3, depth - .1, z - .8), .3, .5)
        if R.random() < .35:                                                    # makeshift tarp / plank barricade on one rail
            A.fbox(F, k["plank"], ua + 1, ua + 4.5, depth - .05, depth + .1, z + .3, z + 3.2)
    for i, f in enumerate(range(f0, f1)):
        zl, zu = zs[f], zs[f + 1]; run = min(zu - zl, (ub - ua) - 3.5); us = ua + 1.0 if i % 2 == 0 else ub - 1.0; sg = 1 if i % 2 == 0 else -1
        dc = depth - 1.7; n = max(4, round((zu - zl) / .95))
        for dd in (-1.15, 1.15):
            A.beam(rust, F.w(us, dc + dd, zl), F.w(us + sg * run, dc + dd, zu), .22, .8)
            A.tube(rust, F.w(us, dc + dd, zl + 3.2), F.w(us + sg * run, dc + dd, zu + 3.2), .1)
        for j in range(1, n + 1):
            uu = us + sg * run * (j - .5) / n; zz = zl + (zu - zl) * j / n
            A.fbox(F, gr, uu - run / n / 2 * .95, uu + run / n / 2 * .95, dc - 1.15, dc + 1.15, zz - .2, zz - .05)
    if drop:
        f = f0; gap = R.choice((0, 3.5, 6)); zl = zs[f] - .2; zg = .8 + gap; uu = ub - 1.6
        for dd in (-.8, .8):
            A.beam(rust, F.w(uu + dd, depth - .2, zl), F.w(uu + dd, depth + 1.6, zg), .25, .4)
        for j in range(1, int((zl - zg) / .9)):
            t = j / int((zl - zg) / .9); A.tube(rust, F.w(uu - .8, depth - .2 + 1.8 * t, zl + (zg - zl) * t), F.w(uu + .8, depth - .2 + 1.8 * t, zl + (zg - zl) * t), .09)
    if wins is not None:
        for w in wins:
            if w["face"] is F and f0 <= w["floor"] <= f1 and ua <= w["u"] <= ub: w["used"] = True
    return A.flush()


# ---------------------------------------------------------------- balconies
def balconies(name, wins, density=.16, seed=0, kinds=("slab", "cage", "stack", "box"), min_floor=2):
    """Balconies / caged balconies / balconies-on-balconies (stacked cages) / cantilevered tin extension boxes with laundry lines."""
    R = random.Random(seed); k = kit(); A = Acc(name); rust, tin = k["rust"], k["tin"]; cl = [k["cloth_" + c] for c in "abcd"]
    cand = [w for w in wins if not w["used"] and w["floor"] >= min_floor and w["state"] != "boarded"]
    for w in cand:
        if w["used"] or R.random() > density: continue
        F, uc, ww = w["face"], w["u"], w["w"]; kind = R.choice(kinds); z = w["z0"] - .3; bw = ww + 2.6; ul, ur = uc - bw / 2, uc + bw / 2; dp = 3.6
        nfl = R.randint(2, 3) if kind == "stack" else 1
        for q in range(nfl):
            zq = z + q * F.fh
            A.fbox(F, k["conc"], ul, ur, 0, dp, zq - .6, zq); A.fbox(F, k["trim"], ul + .6, ur - .6, 0, 1.0, zq - 1.6, zq - .6)
            if kind == "slab":
                for zz in (zq + 3.1, zq + 1.7): A.tube(rust, F.w(ul, dp, zz), F.w(ur, dp, zz), .1); A.tube(rust, F.w(ul, .1, zz), F.w(ul, dp, zz), .1); A.tube(rust, F.w(ur, .1, zz), F.w(ur, dp, zz), .1)
                for uu in np.linspace(ul, ur, int(bw / .9)): A.tube(rust, F.w(uu, dp - .05, zq), F.w(uu, dp - .05, zq + 3.1), .06)
            else:
                ztop = zq + F.fh - .8
                for uu in np.linspace(ul, ur, int(bw / .75)): A.tube(rust, F.w(uu, dp - .05, zq), F.w(uu, dp - .05, ztop), .05)
                for uu in (ul + .05, ur - .05):
                    for dd in np.linspace(.2, dp, 5): A.tube(rust, F.w(uu, dd, zq), F.w(uu, dd, ztop), .05)
                for zz in (zq + 3.2, zq + 6.3, ztop): A.tube(rust, F.w(ul, dp, zz), F.w(ur, dp, zz), .09)
                if R.random() < .6: A.fbox(F, tin, ul, ur, dp - .15, dp, zq, zq + R.uniform(2.5, 4.2))      # sheet-metal lower infill
                if R.random() < .6:                                                                        # laundry line + clothes
                    zl = zq + 5.6; A.tube(k["rubber"], F.w(ul, dp - .4, zl), F.w(ur, dp - .4, zl), .04)
                    for _ in range(R.randint(2, 5)):
                        uu = R.uniform(ul + .5, ur - 1.4); A.fbox(F, R.choice(cl), uu, uu + R.uniform(.7, 1.4), dp - .5, dp - .38, zl - R.uniform(1.2, 2.4), zl)
            if kind == "box" and q == 0:
                A.fbox(F, tin, ul, ur, .3, dp, zq, zq + F.fh * .72); A.fbox(F, k["dark"], uc - 1.1, uc + 1.1, dp, dp + .1, zq + 2.5, zq + 5.5)
                A.fbox(F, rust, ul - .3, ur + .3, .2, dp + .9, zq + F.fh * .72, zq + F.fh * .72 + .3)
        if kind in ("cage", "stack"):
            zt = z + (nfl - 1) * F.fh + F.fh - .8; A.beam(tin, F.w(uc, .0, zt + 1.6), F.w(uc, dp + 1.2, zt), bw + 1.0, .25)
        w["used"] = True
    return A.flush()


# ---------------------------------------------------------------- AC units
def ac_units(wins, density=.3, seed=0, name="AC"):
    """Poly Haven exterior_aircon_unit on piers / in window openings with bracket + drip stain strips."""
    R = random.Random(seed); k = kit(); A = Acc(name); D = Acc(name); dec = _decals(k)
    for w in wins:
        if w["used"] and R.random() < .6: continue
        if w["state"] == "boarded" or R.random() > density: continue
        F = w["face"]; zc = (w["z0"] + w["z1"]) / 2
        if R.random() < .55:                                                    # on the pier between windows
            uu = w["u"] + R.choice((-1, 1)) * w["cw"] / 2; zz = zc - 1.0; d = .5
        else:                                                                    # in the opening
            uu = w["u"]; zz = w["z0"] + .6; d = -.2
        p = F.w(uu, d, zz); L.prop("exterior_aircon_unit", tuple(p), yaw=F.yaw + R.uniform(-4, 4), budget=450, keep=["unit_rusted"], desat=.45, dark=.75, grime=.5, seed=R.randrange(99))
        A.beam(k["rust"], F.w(uu - .8, .1, zz - 1.2), F.w(uu - .8, d + .9, zz), .2, .3); A.beam(k["rust"], F.w(uu + .8, .1, zz - 1.2), F.w(uu + .8, d + .9, zz), .2, .3)
        _wall_decal(D, F, R.choice(dec["stain"]), uu - .8, uu + .8, zz - R.uniform(5, 10), zz + .1, .1 if d > 0 else 1.2)
    A.flush(); D.flush()


# ---------------------------------------------------------------- roof clutter
def roof_clutter(name, x0, x1, y0, y1, z, seed=0, density=1.0):
    """Water tanks on stilts, antennas + dishes, tin shack, chimney, rebar stubs. Returns dict(tops=[...antenna tops...])."""
    R = random.Random(seed); k = kit(); A = Acc(name + "_roof"); rust = k["rust"]; tops = []
    def spot(m=4.0): return (R.uniform(x0 + m, x1 - m), R.uniform(y0 + m, y1 - m))
    for _ in range(max(1, int(R.randint(1, 2) * density))):                       # water tank on stilts
        cx, cy = spot(6); r = R.uniform(2.6, 3.6); sh = R.uniform(5, 8); th = R.uniform(5, 7); mat = k["plank"] if R.random() < .5 else k["rust"]
        for sx in (-1, 1):
            for sy in (-1, 1): A.tube(rust, (cx + sx * r * .8, cy + sy * r * .8, z), (cx + sx * r * .8, cy + sy * r * .8, z + sh), .22, 4)
        for zz in (z + sh * .45, z + sh * .8):
            A.tube(rust, (cx - r * .8, cy - r * .8, zz), (cx + r * .8, cy + r * .8, zz + 1.2), .1); A.tube(rust, (cx + r * .8, cy - r * .8, zz), (cx - r * .8, cy + r * .8, zz + 1.2), .1)
        A.frustum(mat, (cx, cy, z + sh), (cx, cy, z + sh + th), r, r, 12, True); A.frustum(k["tin"], (cx, cy, z + sh + th), (cx, cy, z + sh + th + 1.6), r + .2, .3, 12, True)
        for zz in (z + sh + 1, z + sh + th * .5, z + sh + th - 1): A.frustum(rust, (cx, cy, zz), (cx, cy, zz + .3), r + .12, r + .12, 12)
        for j in range(int(sh + th)): A.tube(rust, (cx + r + .3, cy - .5, z + j), (cx + r + .3, cy + .5, z + j), .06)
        for sy in (-.5, .5): A.tube(rust, (cx + r + .3, cy + sy, z), (cx + r + .3, cy + sy, z + sh + th), .07)
        A.tube(rust, (cx, cy - r * .6, z + sh), (cx - r * 1.4, cy - r * .6, z + 1), .3, 5)
    for _ in range(max(2, int(R.randint(3, 6) * density))):                       # antennas
        cx, cy = spot(2); h = R.uniform(8, 18); A.tube(rust, (cx, cy, z), (cx, cy, z + h), .14, 4)
        for j in range(R.randint(3, 7)):
            zz = z + h * (.35 + .65 * j / 7); ln = R.uniform(1.2, 3.2) * (1 - j / 9); yy = R.choice((0, 1))
            A.tube(rust, (cx - ln * (1 - yy), cy - ln * yy, zz), (cx + ln * (1 - yy), cy + ln * yy, zz), .06, 4)
        for sx, sy in ((1, 0), (-1, 0), (0, 1)): A.tube(k["rubber"], (cx, cy, z + h * .8), (cx + sx * 4, cy + sy * 4, z), .03, 4)
        tops.append((cx, cy, z + h))
    for _ in range(max(1, int(R.randint(1, 4) * density))):                      # dishes
        cx, cy = spot(2); a = R.uniform(0, 6.28); d = V((math.cos(a), math.sin(a), .5)).normalized()
        A.tube(rust, (cx, cy, z), (cx, cy, z + 3.2), .12, 4); A.frustum(k["trim"], (cx, cy, z + 3.2), V((cx, cy, z + 3.2)) + d * .9, 1.6, .15, 10, True)
    if R.random() < .85:                                                         # tin shack (illegal rooftop extension)
        cx, cy = spot(7); sw, sd, sh = R.uniform(8, 11), R.uniform(6, 8), R.uniform(6.5, 8)
        A.box(k["tin"], (cx - sw / 2, cy - sd / 2, z), (cx + sw / 2, cy + sd / 2, z + sh))
        A.beam(k["tin"], (cx, cy - sd / 2 - 1.2, z + sh + .5), (cx, cy + sd / 2 + 1.2, z + sh - 1.2), sw + 1.6, .25, up=V((1, 0, 0)))
        A.box(k["dark"], (cx - 1.4, cy - sd / 2 - .1, z), (cx + 1.4, cy - sd / 2 + .1, z + 6.2)); A.box(k["dark"], (cx + sw / 2 - .1, cy - 1.5, z + 3), (cx + sw / 2 + .1, cy + 1.5, z + 5.5))
        A.tube(rust, (cx - sw / 2 + 1.5, cy + sd / 2 - 1.5, z + sh), (cx - sw / 2 + 1.5, cy + sd / 2 - 1.5, z + sh + 4), .35, 6)
    cx, cy = spot(3); A.box(k["conc"], (cx - 1.4, cy - 1.4, z), (cx + 1.4, cy + 1.4, z + R.uniform(6, 9)));
    for _ in range(int(14 * density)):                                           # rebar stubs along an edge
        sx = R.choice((x0 + 2, x1 - 2)); sy = R.uniform(y0 + 2, y1 - 2); hh = R.uniform(2, 6)
        A.tube(rust, (sx, sy, z), (sx + R.uniform(-.3, .3), sy + R.uniform(-.3, .3), z + hh), .09, 4)
    for _ in range(R.randint(2, 4)):                                             # vent boxes
        cx, cy = spot(2); A.box(k["dark"], (cx - 1.3, cy - 1, z), (cx + 1.3, cy + 1, z + R.uniform(1.5, 3))); A.tube(rust, (cx, cy, z + 2), (cx + R.uniform(-2, 2), cy, z + 5), .4, 6)
    A.flush()
    return {"tops": tops}


# ---------------------------------------------------------------- cables and poles
def cables(points_a, points_b, sag=3.5, count=6, name="cables", seed=0, r=.11, spread=.7, segs=10):
    """Catenary-like (parabolic) wire swoops from points_a[i % n] to points_b[i % n] with jitter. 4-sided tubes."""
    R = random.Random(seed); A = Acc(name); rub = kit()["rubber"]
    for i in range(count):
        a = V(points_a[i % len(points_a)]) + V((R.uniform(-spread, spread), R.uniform(-spread, spread), R.uniform(-spread, spread)))
        b = V(points_b[R.randrange(len(points_b)) if R.random() < .35 else i % len(points_b)]) + V((R.uniform(-spread, spread), R.uniform(-spread, spread), R.uniform(-spread, spread)))
        sg = sag * R.uniform(.7, 1.35) * (1 + (b - a).length / 120); prev = a
        for j in range(1, segs + 1):
            t = j / segs; p = a.lerp(b, t) - V((0, 0, sg * 4 * t * (1 - t))); A.tube(rub, prev, p, r * R.uniform(.8, 1.3) if j == 1 else r); prev = p
    return A.flush()


def pole(name, loc, height=34.0, yaw=0.0, cable_a=None):
    """Poly Haven modular_electricity_poles preset_01 (pole + transformer + insulators) scaled to `height`; wall-conduit bits from
    modular_electric_cables at the base. Returns attach points for cables()."""
    s = height / 20.0
    L.prop("modular_electricity_poles", loc, yaw=yaw, scale=s, budget=2500, keep=["preset_01_"], desat=.4, dark=.7)
    for j in range(5): L.prop("modular_electric_cables", (loc[0] + .5 * s, loc[1], loc[2] + 2 + j * 2.1), yaw=yaw, scale=1.5, budget=150, keep=["cable_straight_long"], dark=.5)
    L.prop("modular_electric_cables", (loc[0] + .5 * s, loc[1], loc[2] + 12.5), yaw=yaw, scale=1.8, budget=250, keep=["cable_box_4way"], dark=.5)
    t = V((math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), 0))
    top = V(loc) + V((0, 0, height * .96))
    return [tuple(top + t * o) for o in (-2.2 * s, 0.0, 2.2 * s)]


# ---------------------------------------------------------------- signs
def blade_sign(name, anchor, height=9.0, glyph_seed=1, normal=(0, -1, 0), width=3.4, glow=L.LAMP, strength=6.0, arm=1.3, light=0.0, paint=None):
    """Vertical sign jutting out of the wall (anchor = point on the wall plane, sign centre height). Parts: Blade_<name> (painted body + frame),
    Blade_<name>_glow (emissive glyphs, colour param) ; optional pale-yellow point light."""
    k = kit(); F = Face.at(anchor, normal); uc = F.uof(anchor); zc = anchor[2]; A = Acc(f"Blade_{name}")
    rows = max(2, round(height / (width / 2))); body, gm = _sign_mats(f"Blade_{name}", glyph_seed, 2, rows, glow, strength, paint)
    A.alias[gm.name] = f"Blade_{name}_glow"; A.alias[body.name] = f"Blade_{name}"
    za, zt = zc - height / 2, zc + height / 2; t = .5; d0, d1 = arm, arm + width
    for (a, b, c_, d_) in ((d0, d1, zt - .35, zt), (d0, d1, za, za + .35), (d0, d0 + .35, za, zt), (d1 - .35, d1, za, zt)): A.fbox(F, k["rust"], uc - t / 2 - .08, uc + t / 2 + .08, a, b, c_, d_)
    for sgn in (-1, 1):
        u = uc + sgn * (t / 2 + .03); right = (-V(F.tv * -sgn)).cross(V((0, 0, 1))); flip = right.dot(F.nv) < 0   # reading direction as seen from this side
        A.quad(body, [F.w(u, d0, za), F.w(u, d1, za), F.w(u, d1, zt), F.w(u, d0, zt)], [(1, 0), (0, 0), (0, 1), (1, 1)] if flip else [(0, 0), (1, 0), (1, 1), (0, 1)])
        u = uc + sgn * (t / 2 + .09)
        A.quad(gm, [F.w(u, d0, za), F.w(u, d1, za), F.w(u, d1, zt), F.w(u, d0, zt)], [(1, 0), (0, 0), (0, 1), (1, 1)] if flip else [(0, 0), (1, 0), (1, 1), (0, 1)])
    for zz in (zt - .6, za + .6): A.tube(k["rust"], F.w(uc, -.1, zz), F.w(uc, d0 + .4, zz), .14)
    A.beam(k["rust"], F.w(uc, -.1, zt - 4), F.w(uc, d0 + .2, zt - .6), .2, .2); A.fbox(F, k["rust"], uc - .5, uc + .5, -.3, .3, zt - 1.2, zt + .2)
    if light > 0: L.light(f"Blade_{name}_lamp", tuple(F.w(uc + 1.2, d0 + width / 2, zc)), power=light, bulb=False)
    return A.flush()


def billboard(name, anchor, size=(20.0, 7.0), normal=(0, -1, 0), glyph_seed=2, glow=L.LAMP, strength=6.0, d0=2.5, legs=True, light=0.0, paint=None):
    """Large flat board `Sign_<name>` (+ `Sign_<name>_glow`) on a scaffold; anchor = centre of the board on the wall plane."""
    k = kit(); F = Face.at(anchor, normal); uc = F.uof(anchor); zc = anchor[2]; w, h = size; A = Acc(f"Sign_{name}")
    cols = max(2, round(w / h * 2)); body, gm = _sign_mats(f"Sign_{name}", glyph_seed, cols, 2, glow, strength, paint)
    A.alias[gm.name] = f"Sign_{name}_glow"; A.alias[body.name] = f"Sign_{name}"
    u0, u1, za, zt = uc - w / 2, uc + w / 2, zc - h / 2, zc + h / 2
    A.fbox(F, k["rust"], u0 - .4, u1 + .4, d0, d0 + .5, za - .4, zt + .4); A.fbox(F, k["dark"], u0, u1, d0 - .1, d0 + .55, za, zt)
    right = (-F.nv).cross(V((0, 0, 1))); flip = right.dot(F.tv) < 0
    uv = [(1, 0), (0, 0), (0, 1), (1, 1)] if flip else [(0, 0), (1, 0), (1, 1), (0, 1)]
    A.quad(body, [F.w(u0, d0 + .56, za), F.w(u1, d0 + .56, za), F.w(u1, d0 + .56, zt), F.w(u0, d0 + .56, zt)], uv)
    A.quad(gm, [F.w(u0, d0 + .62, za), F.w(u1, d0 + .62, za), F.w(u1, d0 + .62, zt), F.w(u0, d0 + .62, zt)], uv)
    for uu in np.linspace(u0, u1, 4): A.beam(k["rust"], F.w(uu, .2, zt + 3), F.w(uu, d0, zt + .4), .3, .3)
    for uu in (u0 + 1, u1 - 1): A.beam(k["rust"], F.w(uu, .2, za - 3), F.w(uu, d0, za), .3, .3)
    A.fbox(F, k["grate"], u0, u1, d0 - 1.2, d0, za - .9, za - .55); A.tube(k["rust"], F.w(u0, d0 - 1.2, za + .4), F.w(u1, d0 - 1.2, za + .4), .08)
    if legs:
        for uu in (u0 + 1.5, u1 - 1.5): A.beam(k["rust"], F.w(uu, d0 + .25, max(0, za - 40)), F.w(uu, d0 + .25, za), .5, .5)
    if light > 0: L.light(f"Sign_{name}_lamp", tuple(F.w(uc, d0 + 4, zc)), power=light, bulb=False)
    return A.flush()


def lantern(name, loc, r=1.0, glow=L.LAMP, strength=8.0, hang=3.0, light=0.0):
    """Paper lantern: emissive body `Lantern_<name>_glow` (colour param), dark caps + string `Lantern_<name>`."""
    k = kit(); A = Acc(f"Lantern_{name}"); gm = emit_mat(glow, strength); A.alias[gm.name] = f"Lantern_{name}_glow"; A.alias[k["dark"].name] = f"Lantern_{name}"
    c = V(loc); A.sphere(gm, c, r, r, r * 1.3, 8, 6)
    A.frustum(k["dark"], c + V((0, 0, r * 1.25)), c + V((0, 0, r * 1.5)), r * .45, r * .3, 8, True); A.frustum(k["dark"], c - V((0, 0, r * 1.5)), c - V((0, 0, r * 1.25)), r * .3, r * .45, 8, True)
    A.tube(k["dark"], c + V((0, 0, r * 1.5)), c + V((0, 0, r * 1.5 + hang)), .05, 4); A.tube(k["dark"], c - V((0, 0, r * 1.5)), c - V((0, 0, r * 2.4)), .04, 4)
    if light > 0: L.light(f"Lantern_{name}_lamp", tuple(c), power=light, bulb=False)
    return A.flush()


# ---------------------------------------------------------------- street
def wreck(name, loc, yaw=0.0, seed=0):
    """Procedural gutted sedan: faded rust body extruded from a side profile, glass, 3 wheels + 1 flat, open hood."""
    R = random.Random(seed); k = kit(); A = Acc(name)
    body = L.mat("fk_carbody", "rusty_metal_02", seed=44, desat=.75, dark=.5, metal=.5, tint=(.8, .9, 1.0))
    prof = [(-7.2, 1.0), (7.2, 1.0), (7.5, 1.9), (7.0, 2.8), (3.8, 3.2), (2.2, 4.5), (-2.6, 4.6), (-4.6, 3.3), (-7.3, 3.0), (-7.4, 1.8)]
    bm = A._bm(body); W = 3.0; zero = V(loc)
    def rot(x, y, z):
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); return V((x * c - y * s + zero.x, x * s + y * c + zero.y, z + zero.z))
    for sg in (-1, 1):
        for (x, z), (x2, z2) in zip(prof, prof[1:] + prof[:1]):
            bm.faces.new([bm.verts.new(rot(x, sg * W, z)), bm.verts.new(rot(x2, sg * W, z2)), bm.verts.new(rot(x2, -sg * W, z2)), bm.verts.new(rot(x, -sg * W, z))])
    for sg in (-1, 1):
        bm.faces.new([bm.verts.new(rot(x, sg * W, z)) for x, z in prof])
    for sg in (-1, 1):                                                           # glass strips
        for (xa, xb) in ((-2.4, 0.2), (0.6, 2.4)):
            A.quad(k["glass"], [rot(xa, sg * (W + .03), 3.1), rot(xb, sg * (W + .03), 3.1), rot(xb, sg * (W + .03), 4.2), rot(xa, sg * (W + .03), 4.2)], [(0, 0)] * 4)
    for i, (wx, wy) in enumerate(((4.7, 3), (4.7, -3), (-4.7, 3), (-4.7, -3))):
        r0 = 1.3 if i != 2 else 1.0
        A.frustum(k["rubber"], rot(wx, wy - .5, r0), rot(wx, wy + .5, r0), r0, r0, 10, True); A.frustum(k["rust"], rot(wx, wy - .55, r0), rot(wx, wy + .55, r0), r0 * .6, r0 * .6, 8, True)
    A.beam(body, rot(3.6, 0, 3.5), rot(6.6, 0, 6.0), 5.6, .25, up=V((-math.sin(math.radians(yaw)), math.cos(math.radians(yaw)), 0)))       # popped hood
    A.beam(k["dark"], rot(-2, 0, 4.7), rot(2, 0, 4.7), 5.6, .2)
    return A.flush()


def street(name, x0, x1, y0, y1, walk=5.0, seed=0, cars=(), curb_h=.8, puddles=18, trash=40, rubble=5):
    """Wet cracked asphalt road along +y between two sidewalks (x0..x0+walk, x1-walk..x1), kerbs, slab joints, drains, markings,
    puddles, rubble, trash bags and crates. cars: [(x, y, yaw_deg, 'covered'|'wreck')]. Returns dict with the road/kerb lines."""
    R = random.Random(seed); k = kit(); A = Acc(name); M = L.mat
    asp = M("fk_asphalt", "worn_asphalt", over="asphalt_02", over_amt=.35, wet=1.0, seed=4, desat=.4, dark=.38, rough_add=-.2)
    patch = M("fk_asphalt_patch", "asphalt_04", seed=5, desat=.4, dark=.65, wet=.5, rough_add=-.1)
    walkm = M("fk_walk", "grass_concrete_pavement", over="concrete_moss", over_amt=.45, seed=6, desat=.5, dark=.28)
    kerb = M("fk_kerb", "concrete_wall_008", seed=21, dark=.3, desat=.6, wet=.6)
    yel, wht = flat("fk_paint_y", (.2, .17, .06), .8), flat("fk_paint_w", (.1, .1, .09), .9)
    debris = M("fk_debris", "concrete_debris", over="rubble", over_amt=.5, seed=4, desat=.5, dark=.5)
    xa, xb = x0 + walk, x1 - walk
    A.box(asp, (xa, y0, -1.0), (xb, y1, 0)); A.box(k["dark"], (x0, y0, 0), (xa, y1, curb_h - .25)); A.box(k["dark"], (xb, y0, 0), (x1, y1, curb_h - .25))
    for (a, b) in ((x0, xa), (xb, x1)):
        y = y0
        while y < y1:
            ln = R.uniform(5.5, 8); e = min(y + ln, y1); j = R.uniform(-.08, .08)
            A.box(walkm, (a + .08, y + .1, curb_h - .3), (b - (.25 if b == xa else 0), e - .1, curb_h + j))
            y = e
    for xk, sg in ((xa - .5, 1), (xb, 1)):                                        # kerbs
        A.box(kerb, (xk, y0, 0), (xk + .5, y1, curb_h + .02))
    y = y0 + 2
    while y < y1 - 6:                                                            # centre dashes (some worn away)
        if R.random() > .25: A.box(yel, ((xa + xb) / 2 - .2, y, .03), ((xa + xb) / 2 + .2, y + 4, .06))
        y += 8
    for cyw in (y0 + 30, y1 - 30):                                               # zebra crossing
        for i in range(10):
            if R.random() > .45: A.box(wht, (xa + 1 + i * (xb - xa - 2) / 10, cyw + R.uniform(0, 1.5), .03), (xa + 1 + i * (xb - xa - 2) / 10 + R.uniform(.5, 1.0), cyw + R.uniform(2, 4), .06))
    for _ in range(4):                                                           # repaired asphalt patches
        px, py = R.uniform(xa + 2, xb - 8), R.uniform(y0 + 5, y1 - 12); A.box(patch, (px, py, 0), (px + R.uniform(3, 7), py + R.uniform(5, 12), .07))
    for _ in range(int((y1 - y0) / 14)):                                         # storm drains + manholes
        yy = R.uniform(y0 + 3, y1 - 3); xx = R.choice((xa + .9, xb - .9)); A.box(k["dark"], (xx - .9, yy, .02), (xx + .9, yy + 2.2, .12))
        for j in range(4): A.box(k["rust"], (xx - .9, yy + .2 + j * .5, .12), (xx + .9, yy + .4 + j * .5, .2))
    for _ in range(int((y1 - y0) / 28)):
        mx, my = R.uniform(xa + 4, xb - 4), R.uniform(y0 + 4, y1 - 4); A.frustum(k["rust"], (mx, my, .0), (mx, my, .1), 1.5, 1.5, 12, True)
    for i in range(rubble):                                                      # rubble piles + rebar stubs
        cx = R.choice([R.uniform(x0 + 1.5, xa - 1), R.uniform(xa + 1, xb - 1), R.uniform(xb + 1, x1 - 1)]); cy = R.uniform(y0 + 6, y1 - 6)
        zz = curb_h if cx < xa or cx > xb else 0
        L.rubble(f"{name}_rubble{i}", (cx, cy, zz), R.uniform(2.5, 5), R.randint(14, 26), debris, seed=seed + i, smin=.5, smax=2.0)
        for _ in range(R.randint(2, 5)): A.tube(k["rust"], (cx + R.uniform(-2, 2), cy + R.uniform(-2, 2), zz), (cx + R.uniform(-3, 3), cy + R.uniform(-3, 3), zz + R.uniform(2, 4.5)), .1, 4)
    for i in range(puddles):                                                     # wet specular patches
        gut = R.random() < .5; px = (xa + R.uniform(.5, 4) if R.random() < .5 else xb - R.uniform(.5, 4)) if gut else R.uniform(xa + 2, xb - 2)
        L.puddle(f"{name}_puddle{i}", (px, R.uniform(y0 + 2, y1 - 2)), (R.uniform(3, 9), R.uniform(3, 12)), R.uniform(0, 180), .05)
    for i in range(6):
        sx = R.choice((x0 + 2.5, x1 - 2.5)); L.puddle(f"{name}_wpuddle{i}", (sx, R.uniform(y0 + 3, y1 - 3)), (R.uniform(2, 5), R.uniform(2, 6)), R.uniform(0, 180), curb_h + .02)
    leaves = L.soft_decal("fk_leaves", "dry_decay_leaves", seed=13, amt=.95, dark=.35, desat=.6)
    oil = L.soft_decal("fk_oil", "dirty_concrete", seed=27, amt=.9, dark=.12, rough_mul=.3)
    for i in range(10): L.floor_decal(f"{name}_oil{i}", (R.uniform(xa, xb), R.uniform(y0, y1)), (R.uniform(3, 8), R.uniform(3, 8)), oil, z=.042, yaw=R.uniform(0, 180))
    for i in range(8): L.floor_decal(f"{name}_leaves{i}", (R.uniform(xa, xb), R.uniform(y0, y1)), (R.uniform(2.5, 5),) * 2, leaves, z=.045, yaw=R.uniform(0, 180))
    for i in range(trash):                                                       # bags + crates hugging the walls
        sx = R.choice((x0 + 1.4, x1 - 1.4)); sx += R.uniform(-.2, 1.4) * (1 if sx < 0 else -1); yy = R.uniform(y0 + 3, y1 - 3)
        aid, kw = R.choice((("trashbag", dict(budget=300, scale=1.6)), ("trashbag", dict(budget=300, scale=1.3)), ("plastic_crate_01", dict(budget=400, scale=1.0)), ("cardboard_box_01", dict(budget=250, scale=1.0)), ("barrel_03", dict(budget=400, scale=1.0))))
        L.prop(aid, (sx, yy, curb_h), yaw=R.uniform(0, 360), dark=.7, **kw)
    for (cx, cy, cyaw, kind) in cars:
        if kind == "covered": L.prop("covered_car", (cx, cy, 0), yaw=cyaw, budget=4000, dark=.75, grime=.5)
        else: wreck(f"{name}_wreck", (cx, cy, 0), cyaw, seed)
    A.flush()
    return dict(xa=xa, xb=xb, curb_h=curb_h)


def fog(center, size, density=.004, color=(.86, .9, .84), aniso=.3):
    """Aerial-perspective haze as a volume cube around the street (camera must be inside). Workaround: ilib.render(haze=...) puts the
    scatter in the WORLD volume, which renders pure black in Blender 5.2 here. Call before L.render(); render with haze=None."""
    M = bpy.data.materials.new("fk_fog"); nt = M.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    vs = nt.nodes.new("ShaderNodeVolumeScatter"); vs.inputs["Density"].default_value = density; vs.inputs["Color"].default_value = (*color, 1); vs.inputs["Anisotropy"].default_value = aniso
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(vs.outputs["Volume"], o.inputs["Volume"])
    bpy.ops.mesh.primitive_cube_add(size=1, location=center); c = bpy.context.active_object; c.name = "FOG_volume"; c.scale = size
    c.data.materials.append(M); c["render_only"] = True; c.visible_shadow = False
    return c


def tri_count():
    return sum(len(p.vertices) - 2 for ob in bpy.context.scene.objects if ob.type == "MESH" and not ob.hide_render for p in ob.data.polygons)
