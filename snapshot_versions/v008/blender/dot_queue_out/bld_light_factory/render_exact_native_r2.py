"""1920 EEVEE visual review of hash-pinned saved native after combined exact QA."""
import bpy,json,hashlib
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(D/"siltline_master.blend")=="b881ac46da89da6164ffb230f8a9e8a8d95ea402b2e6c171cf99040f913472c0"
assert sha(D/"siltline_shell.fbx")=="86ef9babdedd0a7e91405dace60804f4ded5c085a012aa6f3c6b29cc1a1f2dff"
assert sha(D/"siltline_interior.fbx")=="5fb5145b676f4dcd1198d2fba97ae062047efc8813454b1010bae6e72a0be5a4"
raw=D/"fresh_reimport.json";audit=D/"material_signature_resolved_path.json"
assert sha(raw)=="4df3bbfe6d69adcfe2a6385f55713879145487727785ffc88b120d8c0beac8cf"
assert sha(audit)=="2521fd737d70a8d8e02c4d444709d29d35a3fed360591c3c95c802c6eef29d2d"
a=json.loads(raw.read_text(encoding="utf-8"));b=json.loads(audit.read_text(encoding="utf-8"))
assert len(a["failures"])==3 and all(x[0]=="material_copy_name" for x in a["failures"])
assert b["state"]=="PASS" and b["raw_qa_sha256"]==sha(raw)
bpy.ops.wm.open_mainfile(filepath=str(D/"siltline_master.blend"));S=bpy.context.scene
# Render only. Show exact staged native context and verified image paths; no asset object transforms.
for o in S.objects:
 if o.hide_render and o.hide_viewport:o.hide_render=False;o.hide_viewport=False
for im in bpy.data.images:
 if im.source=="FILE":
  p=Path(bpy.path.abspath(im.filepath)).resolve()
  assert p.is_file() and p.parent==D.resolve() and tuple(im.size)==(2048,2048),(im.name,p,list(im.size))
S.render.engine="BLENDER_EEVEE";S.eevee.taa_render_samples=24
S.render.threads_mode="FIXED";S.render.threads=2
S.render.resolution_x=1920;S.render.resolution_y=1080;S.render.resolution_percentage=100
S.view_settings.view_transform="AgX";S.view_settings.exposure=.5
# Match R2 blockout lighting: cool directional sky through real openings and visible physical fixtures only.
lights=[("Lantern_receiving",(-6.5,-16.5,3.475),(-5.9,-12.2,1.2),240),
("Lantern_line",(-5.4,-5.6,3.945),(-6.2,-2.,.80),520),
("Lantern_sorter",(-5.6,2.05,3.815),(-6.2,3,1.38),500),
("Lantern_maintenance",(.9,11.65,2.995),(-1.2,13,1.22),310),
("Lantern_upper",(3.4,13.7,6.855),(3.4,13.7,4.50),290)]
w=bpy.data.worlds.new("Review cool smog daylight");w.use_nodes=True
w.node_tree.nodes.get("Background").inputs["Color"].default_value=(.34,.43,.41,1)
w.node_tree.nodes.get("Background").inputs["Strength"].default_value=.52;S.world=w
sun=bpy.data.lights.new("Review soft overcast","SUN");sun.energy=1.6;sun.angle=.35
o=bpy.data.objects.new("Review soft overcast",sun);S.collection.objects.link(o);o.rotation_euler=Vector((.46,.44,-1)).to_track_quat("-Z","Y").to_euler()
for name,p,aim,e in lights:
 d=bpy.data.lights.new(name+"_review","AREA");d.energy=e;d.shape="RECTANGLE";d.size=.83;d.size_y=.19;d.color=(1,.87,.61)
 o=bpy.data.objects.new(d.name,d);S.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(aim)-o.location).to_track_quat("-Z","Y").to_euler()
# same far volume as source blockout, kept out of interior review views
m=bpy.data.materials.new("Atmosphere_preview_only");m.use_nodes=True;t=m.node_tree;t.nodes.clear();out=t.nodes.new("ShaderNodeOutputMaterial");v=t.nodes.new("ShaderNodeVolumePrincipled");v.inputs["Density"].default_value=.009;v.inputs["Color"].default_value=(.60,.67,.60,1);t.links.new(v.outputs["Volume"],out.inputs["Volume"])
mesh=bpy.data.meshes.new("Fog");mesh.from_pydata([(-34,24,0),(34,24,0),(34,62,0),(-34,62,0),(-34,24,40),(34,24,40),(34,62,40),(-34,62,40)],[],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);mesh.update()
fog=bpy.data.objects.new("Far_fog",mesh);fog.data.materials.append(m);S.collection.objects.link(fog)
ca=bpy.data.cameras.new("ReviewCam");cam=bpy.data.objects.new("ReviewCam",ca);S.collection.objects.link(cam);S.camera=cam;ca.clip_end=150
views=[("street_eye",(-10.7,-25.9,1.72),(-4.,-14.6,3.05),25),("wide_rooftop",(19.8,-34.2,15),(0,-2.6,5.1),31),("process_line",(.15,-11.8,1.68),(-2.65,1.3,1.55),22),("annex_stair",(2.05,10.35,1.63),(-1.1,15.65,2.15),24),("sorter_detail",(-3.9,1.8,1.68),(-6.2,3,1.04),33),("transfer_detail",(1.0,-9.1,1.68),(3.55,-4.95,1.20),29)]
for name,p,t,lens in views:
 cam.location=p;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat("-Z","Y").to_euler();ca.lens=lens;fog.hide_render=name not in ("street_eye","wide_rooftop")
 path=D/("preview_r2_"+name+".png");assert not path.exists(),path
 S.render.filepath=str(path);bpy.ops.render.render(write_still=True)
# No native save, no asset rebuild or re-export.
