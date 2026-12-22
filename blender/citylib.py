# Shared Blender helpers: baked facade textures, a part Builder (boxes/cylinders per material, UV'd), FBX export.
import bpy, bmesh, math, random
import numpy as np
from mathutils import Matrix, Vector

# ---------------------------------------------------------------- textures
def _noise(h, w, ch, cw, rng):
    g = rng.random((ch + 1, cw + 1)).astype(np.float32)
    ys = np.linspace(0, ch, h, endpoint=False); xs = np.linspace(0, cw, w, endpoint=False)
    y0 = ys.astype(int); x0 = xs.astype(int); fy = (ys - y0)[:, None]; fx = (xs - x0)[None, :]
    a = g[y0][:, x0]; b = g[y0][:, x0 + 1]; c = g[y0 + 1][:, x0]; d = g[y0 + 1][:, x0 + 1]
    return a * (1 - fx) * (1 - fy) + b * fx * (1 - fy) + c * (1 - fx) * fy + d * fx * fy

def fbm(h, w, rng, base=4):
    out = np.zeros((h, w), np.float32); amp = 1; tot = 0
    for o in range(5):
        out += amp * _noise(h, w, base * 2 ** o, base * 2 ** o, rng); tot += amp; amp *= .5
    return out / tot

def rect(a, x0, y0, x1, y1, col, alpha=1.0):
    x0, x1, y0, y1 = int(x0), int(x1), int(y0), int(y1)
    a[y0:y1, x0:x1] = a[y0:y1, x0:x1] * (1 - alpha) + np.array(col, np.float32) * alpha

def save_tex(a, path):
    img = bpy.data.images.new(path.split("/")[-1], a.shape[1], a.shape[0], alpha=False)
    rgba = np.ones((a.shape[0], a.shape[1], 4), np.float32); rgba[..., :3] = np.clip(a, 0, 1)
    img.pixels.foreach_set(np.flipud(rgba).ravel())      # image origin is bottom-left
    img.filepath_raw = path; img.file_format = "PNG"; img.save()
    return img

def tex_tenement(path, seed=1):
    rng = np.random.default_rng(seed); S = 1024; T = 256
    n = fbm(S, S, rng, 3); a = np.zeros((S, S, 3), np.float32)
    base = np.array([.25, .25, .22], np.float32); a[:] = base * (.7 + .6 * n[..., None])
    for r in range(4):
        for c in range(4):
            ox, oy = c * T, r * T
            rect(a, ox + 28, oy + 204, ox + 228, oy + 214, (.36, .36, .37))            # sill
            rect(a, ox + 30, oy + 60, ox + 226, oy + 206, (.09, .09, .10))              # frame recess
            rect(a, ox + 36, oy + 66, ox + 220, oy + 200, (.30, .30, .32))              # frame
            state = rng.random()
            if state < .10: col = (.80, .72, .38)                                    # rare pale-yellow lit window
            else: col = (.025, .03, .028) if rng.random() < .8 else (.05, .06, .045)   # dark / grimy glass
            if rng.random() < .12: rect(a, ox + 44, oy + 74, ox + 212, oy + 192, (.07, .08, .06))
            rect(a, ox + 44, oy + 74, ox + 212, oy + 192, col)
            if state < .10:                                                             # curtains / depth
                for k in range(rng.integers(2, 5)):
                    x = ox + rng.integers(46, 205); rect(a, x, oy + 74, x + rng.integers(6, 26), oy + 192, tuple(np.array(col) * .55), .8)
            rect(a, ox + 44, oy + 128, ox + 212, oy + 134, (.30, .30, .32))             # transom
            rect(a, ox + 124, oy + 74, ox + 132, oy + 192, (.30, .30, .32))             # mullion
            for k in range(2):                                                         # rain streaks
                x = ox + rng.integers(40, 216); a[oy + 214:oy + 256, x:x + 3] *= .55
            if rng.random() < .3: rect(a, ox + rng.integers(0, 150), oy + rng.integers(0, 40), ox + 256, oy + 56, (.12, .12, .13), .45)
    for _ in range(40):                                                                 # moss / damp streaks
        x0 = rng.integers(0, S); h = rng.integers(80, 500); y0 = rng.integers(0, S - 80); w = rng.integers(4, 22)
        a[y0:y0 + h, x0:x0 + w] = a[y0:y0 + h, x0:x0 + w] * .55 + np.array([.10, .16, .07]) * .45
    a *= np.array([.92, .96, .86], np.float32)                                            # smog green cast
    save_tex(a, path)

def tex_corp(path, seed=2):
    rng = np.random.default_rng(seed); S = 1024; a = np.zeros((S, S, 3), np.float32)
    n = fbm(S, S, rng, 4); a[:] = np.array([.025, .035, .05], np.float32) * (.6 + .9 * n[..., None])
    cw, ch = 64, 32
    for r in range(S // ch):
        lit_row = rng.random() < .25
        for c in range(S // cw):
            x, y = c * cw, r * ch
            tone = .8 + .4 * rng.random()
            rect(a, x + 2, y + 2, x + cw - 2, y + ch - 2, (.03 * tone, .045 * tone, .07 * tone))
            if rng.random() < (.30 if lit_row else .02):
                col = (.85, .76, .42)
                rect(a, x + 4, y + 4, x + cw - 4, y + ch - 4, tuple(np.array(col) * .7))
    save_tex(a, path)

def tex_industrial(path, seed=3):
    rng = np.random.default_rng(seed); S = 1024; a = np.zeros((S, S, 3), np.float32)
    n = fbm(S, S, rng, 4); x = np.arange(S)[None, :]
    rib = .5 + .5 * np.cos(x * 2 * math.pi / 16)
    a[:] = (np.array([.20, .21, .22]) * (.75 + .5 * n[..., None] + .18 * rib[..., None])).astype(np.float32)
    for k in range(0, S, 256): rect(a, 0, k, S, k + 3, (.05, .05, .05))              # seams
    for k in range(0, S, 128): rect(a, k, 0, k + 2, S, (.07, .07, .07), .6)
    for _ in range(60):                                                                # rust streaks
        x0 = rng.integers(0, S); h = rng.integers(60, 400); y0 = rng.integers(0, S - 60)
        a[y0:y0 + h, x0:x0 + rng.integers(3, 14)] = a[y0:y0 + h, x0:x0 + 1] * .4 + np.array([.38, .16, .06]) * .6
    for r in range(4):                                                                 # slit windows
        y = r * 256 + 60
        for c in range(0, S, 128):
            if rng.random() < .9: rect(a, c + 20, y, c + 108, y + 26, (.8, .7, .35) if rng.random() < .12 else (.03, .04, .035))
    save_tex(a, path)

def tex_concrete(path, seed=4):
    rng = np.random.default_rng(seed); S = 512
    n = fbm(S, S, rng, 4); a = (np.array([.2, .2, .21]) * (.6 + .9 * n[..., None])).astype(np.float32)
    for _ in range(25):
        x0 = rng.integers(0, S); a[:, x0:x0 + rng.integers(2, 8)] *= .7
    save_tex(a, path)

# ---------------------------------------------------------------- materials
MATS = {}
def mk_mat(name, rgb=(.2, .2, .2), emit=0, rough=.8, metal=0, image=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if image is not None:
        t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = image
        m.node_tree.links.new(t.outputs["Color"], b.inputs["Base Color"])
        m.node_tree.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .35
    else:
        b.inputs["Base Color"].default_value = (*rgb, 1)
        if emit: b.inputs["Emission Color"].default_value = (*rgb, 1); b.inputs["Emission Strength"].default_value = emit
    MATS[name] = m
    return m

TEXW = {"tex_tenement": (32, 16), "tex_corp": (32, 32), "tex_industrial": (32, 32), "tex_concrete": (16, 16)}

# ---------------------------------------------------------------- builder
class B:
    """Collects boxes/cylinders per material; build() makes one object per (material, chunk<=17000 tris)."""
    def __init__(self, name): self.name, self.items = name, {}
    def _add(self, mat, it): self.items.setdefault(mat, []).append(it)
    def box(self, mat, x, y, z, sx, sy, sz, rot=0.0): self._add(mat, ("b", x, y, z, sx, sy, sz, rot))
    def cyl(self, mat, x, y, z, r, h, seg=10, r2=None): self._add(mat, ("c", x, y, z, r, h, seg, r2 if r2 is not None else r))
    def tris(self): return sum(12 if i[0] == "b" else i[6] * 4 for l in self.items.values() for i in l)
    def build(self, scene):
        objs = []
        for mat, lst in self.items.items():
            chunks, cur, cnt = [], [], 0
            for it in lst:
                t = 12 if it[0] == "b" else it[6] * 4
                if cnt + t > 17000: chunks.append(cur); cur, cnt = [], 0
                cur.append(it); cnt += t
            chunks.append(cur)
            for ci, ch in enumerate(chunks):
                bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UV")
                for it in ch:
                    if it[0] == "b":
                        _, x, y, z, sx, sy, sz, rot = it
                        r = bmesh.ops.create_cube(bm, size=1.0)
                        bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=r["verts"])
                        bmesh.ops.rotate(bm, verts=r["verts"], cent=(0, 0, 0), matrix=Matrix.Rotation(rot, 3, "Z"))
                        bmesh.ops.translate(bm, verts=r["verts"], vec=(x, y, z + sz / 2))
                    else:
                        _, x, y, z, rad, h, seg, rad2 = it
                        r = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=rad, radius2=rad2, depth=h)
                        bmesh.ops.translate(bm, verts=r["verts"], vec=(x, y, z + h / 2))
                    if mat in TEXW:
                        tw, th = TEXW[mat]
                        for f in set(l.face for v in r["verts"] for l in v.link_loops):
                            if f.calc_center_median().z < -1e9: continue
                            nx, ny, nz = f.normal
                            for l in f.loops:
                                p = l.vert.co
                                if abs(nz) > .7: u, v = p.x / tw, p.y / tw
                                elif abs(nx) > abs(ny): u, v = p.y / tw, (p.z - .6) / th
                                else: u, v = p.x / tw, (p.z - .6) / th
                                l[uvl].uv = (u, v)
                me = bpy.data.meshes.new(f"{self.name}_{mat}{ci}"); bm.to_mesh(me); bm.free()
                me.materials.append(MATS[mat])
                ob = bpy.data.objects.new(f"{self.name}_{mat}{ci}", me); scene.collection.objects.link(ob)
                objs.append(ob)
        return objs
