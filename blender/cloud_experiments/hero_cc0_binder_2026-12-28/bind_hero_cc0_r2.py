#!/usr/bin/env python3
"""Floorfall experimental CC0 material binder, not an art/engine approval.

Pure-Python tests: python -B bind_hero_cc0.py --self-test
Blender invocation:
  blender -b --factory-startup --python-exit-code 3 --python bind_hero_cc0.py -- \
      --input hero.blend --output isolated/hero_CC0_R1.blend \
      --raw-root EXISTING_REPO/blender/interiors/raw --preset a \
      --meters-per-unit 1.0
Preset b is authored in studs; use 0.30 m/stud ONLY if that is the desired
project display scale. No asset download or model export is performed here.
"""
import argparse
import collections
import hashlib
import json
import math
import os
from pathlib import Path
import struct
import sys

UV = "FF_CC0_Metric_v1"
ROLE_FILES = {"base": "Diffuse.jpg", "normal": "nor_gl.jpg",
              "roughness": "Rough.jpg", "ao": "AO.jpg"}
# Pre-existing private repo raw metadata at commit 313a34b0, all CC0.
# These are exact material names from the two hero builders, NOT substring matching.
# Tuple = asset id, non-rust metal fraction, tangent normal strength, AO influence.
# Paint, glass, water, rubber, foliage, black openings, decals and glow are NOT
# replaced. Weathering contrast comes from different actual scans, not a green tint.
PRESETS = {
    "a": {
        "01 Salt-cured cast concrete • streaked": ("concrete_wall_008", 0.0, .65, .16),
        "02 Pale mineral precast panels": ("painted_concrete", 0.0, .48, .14),
        "03 Repairs • darker skim coat": ("dirty_concrete", 0.0, .60, .18),
        "05 Oxidized folded galvanized sheet": ("rusty_metal_sheet", .42, .42, .16),
        "06 Copper-brown corroded alloy": ("rusty_metal_02", .12, .50, .18),
        "12 Old asphalt with aggregate": ("asphalt_02", 0.0, .75, .12),
    },
    "b": {
        "Cement | shuttered spalled grey-green": ("concrete_wall_008", 0.0, .65, .16),
        "Cement | repaired precast panel": ("painted_concrete", 0.0, .48, .14),
        "Cement | protected soot band": ("dirty_concrete", 0.0, .60, .18),
        "Steel | oxidized galvanized": ("rusty_metal_sheet", .42, .42, .16),
        "Steel | worn oxide and primer": ("rusty_metal_02", .12, .50, .18),
        "Asphalt | wet granular aggregate": ("asphalt_02", 0.0, .75, .12),
    },
}
# Physical scanner dimensions from prior exact local metadata, meters.
# Check against each local meta.json rather than silently trusting constants.
TILE_METERS = {
    "concrete_wall_008": (2.71, 2.71),
    "painted_concrete": (2.0, 2.0),
    "dirty_concrete": (3.0, 3.0),
    "rusty_metal_sheet": (2.0, 2.0),
    "rusty_metal_02": (1.0, 1.0),
    "asphalt_02": (3.0, 3.0),
}
# Alternate provider-glTF map trios, recovered byte-exact from v017 private
# snapshot. No AO was ever present in these archived trios. This profile has
# its own unconditional SHA checks; default four-map profiles stay strict.
RECOVERED_HASHES = {
    "concrete_wall_005": {
        "Diffuse.jpg": {
            "sha256": "5329e73ac835b448ddea3682c78122354ff9050d5726cc36fd312d282e3fe0d5",
            "bytes": 2129710,
            "original_name": "concrete_wall_005_diff_2k.jpg"
        },
        "nor_gl.jpg": {
            "sha256": "298f9dab38c06bc7d2124db5996b43798baf19cf82055a10e49ad7b6b4363bb7",
            "bytes": 3081537,
            "original_name": "concrete_wall_005_nor_gl_2k.jpg"
        },
        "Rough.jpg": {
            "sha256": "a1c0f6bec0e592479c42af82896b69944445d200a1c29cb42fc2f34ea49943a9",
            "bytes": 1016713,
            "original_name": "concrete_wall_005_rough_2k.jpg"
        }
    },
    "concrete_wall_007": {
        "Diffuse.jpg": {
            "sha256": "6399f39d4937d07b41a10f592eef5b4c955810545b889c0ba808fae77e394de4",
            "bytes": 2926629,
            "original_name": "concrete_wall_007_diff_2k.jpg"
        },
        "nor_gl.jpg": {
            "sha256": "5ac45b016bcb9bac58c82b5c81bd4b2d49e14cb704795e6cc6b0e82a2db42969",
            "bytes": 2572385,
            "original_name": "concrete_wall_007_nor_gl_2k.jpg"
        },
        "Rough.jpg": {
            "sha256": "be1f42159a6ee3bb061404580b568cf3ae1fb336ec045529eb181e14ae406379",
            "bytes": 2361386,
            "original_name": "concrete_wall_007_rough_2k.jpg"
        }
    }
}
RECOVERED_PRESETS = {
    "a": {
        "01 Salt-cured cast concrete • streaked": ("concrete_wall_005",0.0,.58,0.0),
        "03 Repairs • darker skim coat": ("concrete_wall_007",0.0,.45,0.0),
    },
    "b": {
        "Cement | shuttered spalled grey-green": ("concrete_wall_005",0.0,.58,0.0),
        "Cement | protected soot band": ("concrete_wall_007",0.0,.45,0.0),
    },
}
TILE_METERS.update({"concrete_wall_005":(1.15,1.15),"concrete_wall_007":(2.16,2.16)})
LICENSE = "https://polyhaven.com/license"
BASELINE_REPO_COMMIT = "313a34b0f2f6f88d349bc13eeee642cec9521e18"

def need(ok, message):
    if not ok:
        raise ValueError(message)

def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def dot(a, b):
    return sum(x*y for x, y in zip(a, b))

def sub(a, b):
    return tuple(x-y for x, y in zip(a,b))

def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2],
            a[0]*b[1]-a[1]*b[0])

def norm(a):
    length = math.sqrt(dot(a,a))
    need(math.isfinite(length) and length > 1e-10, "degenerate vector")
    return tuple(x/length for x in a)

def face_normal(points):
    # Relative positions avoid cancellation far from world origin.
    o = points[0]
    n = (0.,0.,0.)
    for a,b in zip(points[1:-1],points[2:]):
        q = cross(sub(a,o), sub(b,o))
        n = tuple(x+y for x,y in zip(n,q))
    return norm(n)

def metric_face_uv(points, meters_per_unit, tile_m):
    """Planar metric projection with V vertical where possible.
    Same coplanar world points have the same UV. Adjacent hard faces may have
    intentional seams; no loss/stretch from nonuniform object scaling.
    """
    need(len(points) >= 3, "need polygon")
    n = face_normal(points)
    up = (0.,0.,1.)
    if abs(dot(n,up)) > .95:
        # Project world X into almost-horizontal face, keep a stable physical scale.
        x = (1.,0.,0.)
        u = norm(tuple(value-dot(x,n)*nn for value,nn in zip(x,n)))
    else:
        u = norm(cross(up,n))
    v = norm(cross(n,u))
    uv = [(dot(p,u)*meters_per_unit/tile_m[0],
           dot(p,v)*meters_per_unit/tile_m[1]) for p in points]
    need(all(math.isfinite(t) for q in uv for t in q), "non-finite UV")
    # Orthonormal basis ensures that projected UV areas and lengths are metric.
    # On all selected planar faces, fail for collapsed projection.
    area2 = sum(a[0]*b[1]-a[1]*b[0] for a,b in
                zip(uv,uv[1:]+uv[:1]))
    need(abs(area2) > 1e-14, "collapsed UV")
    return uv

def jpeg_size(path):
    """Read SOF width/height without Pillow or decoding.
    Blender subsequently verifies decode and actual loaded dimensions.
    """
    with path.open("rb") as f:
        need(f.read(2)==b"\xff\xd8", f"{path}: expected JPG")
        while True:
            marker = f.read(1)
            if not marker:
                break
            need(marker==b"\xff", f"{path}: JPEG marker")
            while marker == b"\xff":
                marker = f.read(1)
            need(len(marker)==1, f"{path}: truncated marker")
            if marker in (b"\xd9", b"\xda"):
                break
            if marker == b"\x01" or 0xd0 <= marker[0] <= 0xd7:
                continue
            b = f.read(2)
            need(len(b)==2, f"{path}: JPEG length")
            seglen = int.from_bytes(b,"big")
            need(seglen >= 2, f"{path}: JPEG segment")
            if marker[0] in (0xc0,0xc1,0xc2,0xc3,0xc5,0xc6,0xc7,
                               0xc9,0xca,0xcb,0xcd,0xce,0xcf):
                data = f.read(seglen-2)
                need(len(data)>=6, f"{path}: JPEG frame")
                height = int.from_bytes(data[1:3],"big")
                width = int.from_bytes(data[3:5],"big")
                need(width>0 and height>0, f"{path}: JPEG size")
                return (width,height)
            f.seek(seglen-2,1)
    raise ValueError(f"{path}: no JPEG frame dimensions")

def validate_assets(raw_root, specs, pins):
    results = {}
    root = raw_root.resolve(strict=True)
    for asset_id in sorted({s[0] for s in specs.values()}):
        need(asset_id in TILE_METERS, f"unapproved asset {asset_id}")
        directory = root / asset_id
        metadata_path = (directory / "meta.json").resolve(strict=True)
        need(metadata_path.is_relative_to(root), f"metadata escapes raw-root: {asset_id}")
        meta = json.loads(metadata_path.read_text(encoding="utf-8"))
        page = "https://polyhaven.com/a/"+asset_id
        need(meta.get("id")==asset_id and meta.get("kind")=="tex" and
             meta.get("license")=="CC0 1.0" and meta.get("source")==page,
             f"metadata mismatch: {asset_id}")
        actual = tuple(mm*.001 for mm in meta["dimensions_mm"])
        expected = TILE_METERS[asset_id]
        need(len(actual)==2 and all(abs(a-b)<.005 for a,b in zip(actual,expected)),
             f"tile size mismatch for {asset_id}: {actual} != {expected}")
        maps = {}
        recovered=asset_id in RECOVERED_HASHES
        if recovered:
            need(meta.get("map_profile")=="TRIO_PROVIDER_GLTF_AO_NOT_RECOVERED",
                 f"missing explicit trio provenance: {asset_id}")
            rp=(directory/"SOURCE_RECEIPT.json").resolve(strict=True)
            need(rp.is_relative_to(root), f"receipt escapes raw-root: {asset_id}")
            rr=json.loads(rp.read_text(encoding="utf-8"))
            need(rr.get("asset_id")==asset_id and rr.get("source_page")==page and
                 rr.get("license")=="CC0 1.0 Universal" and rr.get("license_url")==LICENSE,
                 f"prior provider receipt mismatch: {asset_id}")
            roles={k:v for k,v in ROLE_FILES.items() if k!="ao"}
        else:
            roles=ROLE_FILES
        for role, filename in roles.items():
            p=(directory/filename).resolve(strict=True)
            need(p.is_relative_to(root) and p.is_file(), f"bad map path: {p}")
            digest = sha256(p)
            if recovered:
                pin=RECOVERED_HASHES[asset_id][filename]
                need(digest==pin["sha256"] and p.stat().st_size==pin["bytes"],
                     f"original v017 SHA/bytes mismatch: {asset_id}/{filename}")
                rec=[f for f in rr.get("files",[]) if f.get("file")=="textures/"+pin["original_name"]]
                need(len(rec)==1 and rec[0].get("sha256")==digest and
                     rec[0].get("bytes")==p.stat().st_size and
                     rec[0].get("decoded_dimensions")==[2048,2048],
                     f"prior provider receipt failed: {asset_id}/{filename}")
            if pins is not None:
                need(pins.get(asset_id,{}).get(filename)==digest,
                     f"hash pin mismatch/missing: {asset_id}/{filename}")
            size=jpeg_size(p)
            need(not recovered or size==(2048,2048), f"v017 size mismatch: {p}")
            need(max(size) <= 4096 and min(size)>=512,
                 f"unexpected texture dimensions {p}: {size}")
            maps[role]={"file":str(p),"sha256":digest,"pixels":list(size)}
        need(len({tuple(m["pixels"]) for m in maps.values()})==1,
             f"map dimensions differ: {asset_id}")
        results[asset_id]={"source":page, "license":"CC0 1.0",
            "license_url":LICENSE,"metadata_sha256":sha256(metadata_path),
            "meters":list(actual),"maps":maps,
            "map_profile":"v017_exact_provider_trio" if recovered else "four_map_raw",
            "ao_presence":"not recovered (direct diffuse, no fabricated AO)" if recovered else "source map"}
        if recovered:
            results[asset_id]["prior_provider_receipt_sha256"]=sha256(rp)
    return results

def fingerprint_geometry(mesh):
    """Geometry and face-index / original rounded-loop-UV witness.
    Named new UV layer intentionally excluded.
    """
    h=hashlib.sha256()
    h.update(struct.pack("<QQQ",len(mesh.vertices),len(mesh.polygons),len(mesh.loops)))
    for v in mesh.vertices:
        h.update(struct.pack("<3d",*v.co))
    for p in mesh.polygons:
        h.update(struct.pack("<I",len(p.vertices)))
        for i in p.vertices:
            h.update(struct.pack("<I",i))
    for layer in mesh.uv_layers:
        if layer.name==UV:
            continue
        h.update(layer.name.encode("utf-8")+b"\x00")
        for l in layer.data:
            h.update(struct.pack("<2d",*l.uv))
    return h.hexdigest()

def bind_material(bpy, original, specification, source, image_cache):
    """One replacement per exact material role; no in-place original graph edit."""
    aid, metal, normal_strength, ao_factor=specification
    # Keep the existing asphalt's authored wetness variation on a private node
    # graph; all other selected roles get the new scan graph. Never mutate
    # any original material, stage water or practical light.
    asphalt=aid=="asphalt_02"
    if asphalt:
        prior=bpy.data.materials.get(original)
        need(prior is not None and prior.use_nodes, f"no source asphalt graph: {original}")
        m=prior.copy()
        m.name="FF_CC0 | "+original+" | "+aid
        n=m.node_tree.nodes;l=m.node_tree.links
        candidates=[node for node in n if node.type=="BSDF_PRINCIPLED"]
        need(len(candidates)==1, f"expected one source asphalt BSDF: {original}")
        bs=candidates[0]
        original_rough=bs.inputs["Roughness"]
        old_rough_output=original_rough.links[0].from_socket if original_rough.is_linked else None
        old_rough_default=original_rough.default_value
    else:
        m=bpy.data.materials.new("FF_CC0 | "+original+" | "+aid)
        m.use_nodes=True
        n=m.node_tree.nodes;l=m.node_tree.links
        n.clear()
        out=n.new("ShaderNodeOutputMaterial")
        bs=n.new("ShaderNodeBsdfPrincipled")
        l.new(bs.outputs["BSDF"],out.inputs["Surface"])
    uv=n.new("ShaderNodeUVMap");uv.uv_map=UV
    tex={}
    for role,record in source["maps"].items():
        key=(record["file"],role)
        if key not in image_cache:
            img=bpy.data.images.load(record["file"],check_existing=False)
            img.colorspace_settings.name="sRGB" if role=="base" else "Non-Color"
            need(list(img.size)==record["pixels"], f"Blender decode mismatch: {record['file']}")
            # The copy owns exact existing source bytes; no external file dependency.
            img.pack()
            need(img.packed_file is not None, "image not packed")
            image_cache[key]=img
        ti=n.new("ShaderNodeTexImage")
        ti.name="CC0 "+role
        ti.label=aid+" "+role
        ti.image=image_cache[key]
        ti.extension="REPEAT"
        ti.interpolation="Linear"
        l.new(uv.outputs["UV"],ti.inputs["Vector"])
        tex[role]=ti
    # Source color without blanket tint. AO multiplies only faintly; actual
    # cavity shadowing remains geometric/dynamic, not fully baked lighting.
    if "ao" in tex:
        ao=n.new("ShaderNodeMixRGB");ao.blend_type="MULTIPLY"
        ao.inputs[0].default_value=ao_factor
        l.new(tex["base"].outputs["Color"],ao.inputs[1])
        l.new(tex["ao"].outputs["Color"],ao.inputs[2])
        l.new(ao.outputs[0],bs.inputs["Base Color"])
    else:
        need(aid in RECOVERED_HASHES and ao_factor==0.0,"AO absent from strict four-map profile")
        l.new(tex["base"].outputs["Color"],bs.inputs["Base Color"])
    if asphalt:
        # Preserve the spatial variation of the source wetness field and
        # modulate by real scan microstructure. Not a fluid simulation or a
        # newly invented puddle mask: original procedural field remains.
        rr=n.new("ShaderNodeMath");rr.operation="MULTIPLY";rr.use_clamp=True
        l.new(tex["roughness"].outputs["Color"],rr.inputs[0])
        if old_rough_output is not None:
            l.new(old_rough_output,rr.inputs[1])
        else:
            rr.inputs[1].default_value=old_rough_default
        l.new(rr.outputs[0],bs.inputs["Roughness"])
    else:
        l.new(tex["roughness"].outputs["Color"],bs.inputs["Roughness"])
    normal=n.new("ShaderNodeNormalMap");normal.space="TANGENT";normal.uv_map=UV
    normal.inputs["Strength"].default_value=normal_strength
    l.new(tex["normal"].outputs["Color"],normal.inputs["Color"])
    l.new(normal.outputs["Normal"],bs.inputs["Normal"])
    # Raw interior fetch only retained 4 roles, no metalness map. Do not
    # pretend rust is metallic or fabricate a fifth scan. Dull oxide < steel.
    bs.inputs["Metallic"].default_value=metal
    m["ff_source_id"]=aid;m["ff_cc0_license"]=LICENSE;m["ff_source_page"]=source["source"]
    return m

def selected_specs(preset,only,exclude,recovered):
    mode=RECOVERED_PRESETS if recovered else PRESETS
    spec=dict(mode[preset])
    need(not (only and exclude),"--only and --exclude are mutually exclusive")
    if recovered:
        need(bool(only),"recovered profile requires explicit --only allowlist")
    if only:
        need(len(only)==len(set(only)) and all(x in spec for x in only),
             f"unknown or duplicated material --only name: {only}")
        spec={name:spec[name] for name in only}
    if exclude:
        for name in exclude:
            need(name in spec, f"unknown preset material exclusion {name}")
            spec.pop(name)
    need(bool(spec),"no roles selected")
    return spec

def run(args):
    import bpy
    inpath=args.input.resolve(strict=True)
    outpath=args.output.resolve()
    need(inpath.suffix.lower()==".blend" and outpath.suffix.lower()==".blend",
         "input/output must be .blend")
    need(inpath!=outpath and not outpath.exists(), "refuse input overwrite/existing output")
    need(outpath.parent.exists(), "create isolated destination directory first")
    receipt=outpath.with_suffix(".receipt.json")
    need(not receipt.exists(), "refuse existing receipt")
    need(0.01 <= args.meters_per_unit <= 10.0, "explicit physical scale is required")
    spec=selected_specs(args.preset,args.only,args.exclude,args.use_recovered_concrete)
    pins=json.loads(args.pins_json.read_text()) if args.pins_json else None
    source=validate_assets(args.raw_root,spec,pins)  # no network, all-or-nothing
    source_sha=sha256(inpath)
    bpy.ops.wm.open_mainfile(filepath=str(inpath))
    work=[]
    by_name=collections.Counter()
    # Exact named source materials only. Curves are deliberately skipped.
    # Read source slot and face indices before any assignment.
    for o in bpy.context.scene.objects:
        if o.type!="MESH":
            continue
        indices={i:s.material.name for i,s in enumerate(o.material_slots)
                 if s.material is not None and s.material.name in spec}
        if not indices:
            continue
        need(UV not in o.data.uv_layers, f"already bound: {o.name}")
        target=[(p.index,indices[p.material_index]) for p in o.data.polygons
                if p.material_index in indices]
        if not target:
            continue
        coordinates={}
        for poly_index,name in target:
            p=o.data.polygons[poly_index]
            world=[tuple(o.matrix_world @ o.data.vertices[i].co) for i in p.vertices]
            coordinates[poly_index]=metric_face_uv(world,args.meters_per_unit,
                                                    source[spec[name][0]]["meters"])
            by_name[name]+=1
        work.append((o,indices,target,coordinates,fingerprint_geometry(o.data)))
    need(work, "no selected source material meshes")
    used=set(by_name)
    need(used==set(spec), f"missing exact material role(s): {sorted(set(spec)-used)}; use --exclude explicitly")
    images={};replacement={}
    for name in sorted(used):
        replacement[name]=bind_material(bpy,name,spec[name],source[spec[name][0]],images)
    objects=[]
    for o,indices,target,coords,original_fingerprint in work:
        # Always copy mesh data: different world transforms may need different UV.
        # This avoids overwriting shared donor meshes or affecting unselected users.
        mesh=o.data.copy()
        original_active=mesh.uv_layers.active_index
        o.data=mesh
        layer=mesh.uv_layers.new(name=UV,do_init=True)
        for poly_index,_ in target:
            for li,uv in zip(mesh.polygons[poly_index].loop_indices,coords[poly_index]):
                layer.data[li].uv=uv
        if original_active>=0 and len(mesh.uv_layers)>1:
            mesh.uv_layers.active_index=original_active
        for i,name in indices.items():
            o.material_slots[i].material=replacement[name]
        after=fingerprint_geometry(mesh)
        need(after==original_fingerprint, f"geometry/original UV mutated: {o.name}")
        objects.append({"name":o.name,"selected_faces":len(target),
                        "geometry_and_original_uv_sha256":after})
    need(sha256(inpath)==source_sha,"source blend changed unexpectedly")
    bpy.ops.wm.save_as_mainfile(filepath=str(outpath),compress=True)
    need(outpath.exists(),"save call returned without output")
    report={"status":"EXPERIMENTAL_MATERIAL_BIND_ONLY_NOT_ART_APPROVAL",
        "input":str(inpath),"input_sha256":source_sha,
        "output":str(outpath),"output_sha256":sha256(outpath),
        "meters_per_unit":args.meters_per_unit,"preset":args.preset,
        "map_profile":"explicit_verified_v017_trio" if args.use_recovered_concrete else "strict_four_map",
        "source_repo_revision":BASELINE_REPO_COMMIT,
        "maps":source,"roles":spec,"faces_by_role":dict(by_name),"objects":objects,
        "uv_layer":UV,"image_count_packed":len(images),
        "geometry_and_original_uv_witnesses_unchanged":True,
        "limitations":["No render or viewport proof; no Roblox import/FBX.",
          "No displacement tessellation. Source asphalt scan modulates retained prior procedural wetness.",
          "No new generalized wet mask; authored puddles remain separate and unmodified.",
          "No original metalness maps in raw four-map packs; scalar metalness by role.",
          "Explicit recovered_v017 profile has exact 3 maps and no AO; no fourth map fabricated.",
          "No change to practical glow, cameras, light or collision geometry.",
          "Planar UV seams at hard edges intentional; review curved/chamfered hero pieces visually."]}
    # Receipt published only after output exists and hash has been computed.
    tmp_receipt=receipt.with_suffix(".json.tmp")
    need(not tmp_receipt.exists(),"refuse stale temporary receipt")
    with tmp_receipt.open("x",encoding="utf-8") as f:
        f.write(json.dumps(report,indent=2,ensure_ascii=False)+"\n")
        f.flush();os.fsync(f.fileno())
    os.replace(tmp_receipt,receipt)
    print("MATERIAL_BIND_COMPLETE",str(receipt),flush=True)

def self_test():
    # Physically identical 2 m × 3 m rectangle in metric and stud coordinates.
    verts=[(0,0,0),(2,0,0),(2,0,3),(0,0,3)]
    uv=metric_face_uv(verts,1,(2,3))
    stud=metric_face_uv([tuple(x/.3 for x in p) for p in verts],.3,(2,3))
    assert uv==[(0,0),(1,0),(1,1),(0,1)]
    for a,b in zip(uv,stud):
        assert max(abs(x-y) for x,y in zip(a,b))<1e-12
    # Reverse normal flips horizontal orientation but must not turn V downward.
    rev=metric_face_uv(list(reversed(verts)),1,(2,3))
    assert rev[0][1]==1 and rev[1][1]==1 and rev[2][1]==0 and rev[3][1]==0
    # Coplanar adjacent faces have exactly continuous UV at common boundary.
    adjacent=metric_face_uv([(2,0,0),(4,0,0),(4,0,3),(2,0,3)],1,(2,3))
    assert adjacent[0]==uv[1] and adjacent[3]==uv[2]
    # A horizontal surface gets true 2m×3m without projection distortion.
    assert metric_face_uv([(0,0,1),(2,0,1),(2,3,1),(0,3,1)],1,(2,3))==uv
    # Rotated facade has the same physical lengths, not compressed XY projection.
    q=math.sqrt(.5)
    tilted=metric_face_uv([(0,0,0),(2*q,2*q,0),(2*q,2*q,3),(0,0,3)],1,(2,3))
    assert abs(tilted[1][0]-1)<1e-12 and abs(tilted[2][1]-1)<1e-12
    try:
        metric_face_uv([(0,0,0),(1,1,1),(2,2,2)],1,(1,1))
    except ValueError:
        pass
    else:
        raise AssertionError("must reject collapsed face")
    for preset in PRESETS.values():
        assert set(s[0] for s in preset.values())==set(TILE_METERS)-set(RECOVERED_HASHES)
        assert not any(any(word in k.lower() for word in ("glow","glass","water","leaf","rubber","brick")) for k in preset)
        assert all(0<=metal<=1 and 0<normal<=1 and 0<ao<=.2
                   for _,metal,normal,ao in preset.values())
    name=next(iter(PRESETS["a"]))
    assert list(selected_specs("a",[name],None,False))==[name]
    assert selected_specs("a",[name],None,True)[name][0]=="concrete_wall_005"
    for bad in [(None,None,True),(["unlisted"],None,False),([name],[name],False)]:
        try:
            selected_specs("a",*bad)
        except ValueError:
            pass
        else:
            raise AssertionError("must fail closed on invalid allowlist")
    assert all(set(m)=={"Diffuse.jpg","nor_gl.jpg","Rough.jpg"} for m in RECOVERED_HASHES.values())
    print("SELF_TEST_CLEAR explicit exact recovered profile + invalid list rejection; metric-unit parity, winding, seams, horizontal and rotated faces, degenerate rejection, exact role allowlists")

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--self-test",action="store_true")
    ap.add_argument("--input",type=Path);ap.add_argument("--output",type=Path)
    ap.add_argument("--raw-root",type=Path)
    ap.add_argument("--preset",choices=PRESETS)
    ap.add_argument("--meters-per-unit",type=float)
    ap.add_argument("--pins-json",type=Path,
                    help="optional complete expected SHA256 keyed by asset id and filename")
    ap.add_argument("--exclude",nargs="*",default=[])
    ap.add_argument("--only",nargs="+",default=None,help="exact preset material names to bind")
    ap.add_argument("--use-recovered-concrete",action="store_true",
                    help="only verified v017 concrete trio profile; requires --only")
    argv=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:]
    args=ap.parse_args(argv)
    if args.self_test:
        self_test()
    else:
        need(all(x is not None for x in (args.input,args.output,args.raw_root,
                                          args.preset,args.meters_per_unit)),
             "all model/source/scale arguments required")
        run(args)

if __name__=="__main__":
    main()
