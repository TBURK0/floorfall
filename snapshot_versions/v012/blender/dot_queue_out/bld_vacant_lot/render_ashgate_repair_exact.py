"""Five final EEVEE views from exact hash-pinned repaired Ashgate native after independent factual PASS. Review staging only."""
import bpy,math,json,hashlib
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(D/"ashgate_scrap_repair_site.fbx")=="f36f0a675330908827e00f18bdb76d8931c29511b971731e5ee97af96c0bfefd"
assert sha(D/"ashgate_scrap_repair_master.blend")=="6d67ff616be9f4870c7dba43c3d1e6d472f9cbf4d8bd949aaad289ffd97484a8"
assert sha(D/"fresh_reimport_ashgate_repair.json")=="724c8986795a5edea21b1e17d0aa8ffb7ba70ea8184a35e309f6fefedf0075eb"
assert sha(D/"manifest_repair.json")=="c4b5d5df837e3d1d96ba70cb536e8c30196c03d05371f56873bb85107ca641f3"
a=json.loads((D/"fresh_reimport_ashgate_repair.json").read_text(encoding="utf-8"));assert a["state"]=="PASS" and not a["failures"]
bpy.ops.wm.open_mainfile(filepath=str(D/"ashgate_scrap_repair_master.blend"));S=bpy.context.scene
for o in S.objects:
 if o.hide_render and o.hide_viewport:o.hide_render=False;o.hide_viewport=False
# Actual saved material bindings must resolve locally, not previous source folders; context remains stage-only.
checked={}
for o in S.objects:
 if o.type!="MESH":continue
 for m in o.data.materials:
  if not m or not m.use_nodes:continue
  for n in m.node_tree.nodes:
   if n.type=="TEX_IMAGE" and n.image:
    im=n.image;p=Path(bpy.path.abspath(im.filepath)).resolve()
    assert p.is_file() and p.parent==D.resolve() and tuple(im.size)==(2048,2048),(im.name,p,list(im.size))
    checked[p.name]=True
assert len(checked)>=67,len(checked)
S.render.engine="BLENDER_EEVEE";S.eevee.taa_render_samples=24;S.render.threads_mode="FIXED";S.render.threads=2
S.render.resolution_x=1920;S.render.resolution_y=1080;S.render.resolution_percentage=100
# Same source visual atmosphere and actual visible modelled practical fixture light placement.
w=bpy.data.worlds.new("Cool alley smog");w.use_nodes=True;bg=w.node_tree.nodes.get("Background");bg.inputs["Color"].default_value=(.34,.41,.39,1);bg.inputs["Strength"].default_value=.52;S.world=w
sun=bpy.data.lights.new("Broken-cloud side light","SUN");sun.energy=1.45;sun.angle=.30
o=bpy.data.objects.new(sun.name,sun);S.collection.objects.link(o);o.rotation_euler=Vector((.30,.85,-1)).to_track_quat("-Z","Y").to_euler()
lights=[("Lantern_west_gate",(-22.55,.30,2.635),(-20.4,-2.7,.05),150),("Lantern_salvage_nook",(.2,9.0,3.015),(.2,8.8,1),270),("Lantern_collapse",(-13.85,-10.12,2.735),(-15.0,-7.8,.75),210)]
for name,p,aim,e in lights:
 d=bpy.data.lights.new(name+"_review","AREA");d.energy=e;d.shape="RECTANGLE";d.size=.42;d.size_y=.22;d.color=(1,.86,.61)
 o=bpy.data.objects.new(d.name,d);S.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(aim)-o.location).to_track_quat("-Z","Y").to_euler()
m=bpy.data.materials.new("Far_alley_haze");m.use_nodes=True;t=m.node_tree;t.nodes.clear();out=t.nodes.new("ShaderNodeOutputMaterial");vol=t.nodes.new("ShaderNodeVolumePrincipled");vol.inputs["Density"].default_value=.018;vol.inputs["Color"].default_value=(.58,.65,.60,1);t.links.new(vol.outputs["Volume"],out.inputs["Volume"])
me=bpy.data.meshes.new("FarFog");me.from_pydata([(27,-24,0),(52,-24,0),(52,24,0),(27,24,0),(27,-24,35),(52,-24,35),(52,24,35),(27,24,35)],[],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);me.update();f=bpy.data.objects.new("FarFog",me);f.data.materials.append(m);S.collection.objects.link(f)
ca=bpy.data.cameras.new("Ashgate_review");cam=bpy.data.objects.new("Ashgate_review",ca);S.collection.objects.link(cam);S.camera=cam;ca.clip_end=175
views=[("gate_eye",(-23.9,-3.16,1.72),(-8.5,-.8,1.88),28),("wide_lot",(-4,-12,25.5),(0.0,.4,2.6),20),("alley_walk",(-14.8,-3.25,1.70),(5.4,-1.20,1.85),27),("collapse_detail",(-12.8,-4.1,1.67),(-15.0,-9.0,1.67),26),("cargo_detail",(-6.2,-.9,1.68),(-10.9,5.35,1.40),29)]
for n,p,t,lens in views:
 cam.location=p;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat("-Z","Y").to_euler();ca.lens=lens
 path=D/("preview_r2_"+n+".png");assert not path.exists()
 S.render.filepath=str(path);bpy.ops.render.render(write_still=True)
# No master save, re-export or additional textures.
