"""Render only the exact SHA-pinned independently imported R7 native master."""
from pathlib import Path
import bpy, hashlib, json
from mathutils import Vector
D=Path(__file__).resolve().parent
native=D/'rowhouse_master.blend'
expected={'rowhouse_master.blend':'DA4296BE298787EDAE7966FF67F300E25006092274BF7F84A70597531DDDB5B3','rowhouse_shell.fbx':'09C9E38D0F10DCCA84E15FBA0ECCDDD8D8F417A833534ABC3ECA37ABBC589FBC','rowhouse_interior.fbx':'344C9C0F00BB941D9DA2C1F8CE311D280D3FE200ECDB82F22FB04AAD3F1F4433','QA_INDEPENDENT.json':'9DDBEDDA9C0B5425BC612C3E8F784478E6031AA44BC89009417224ED9E110BF8'}
for k,h in expected.items():assert hashlib.sha256((D/k).read_bytes()).hexdigest().upper()==h,k
assert json.loads((D/'QA_INDEPENDENT.json').read_text(encoding='utf8'))['pass']
bpy.ops.wm.open_mainfile(filepath=str(native))
s=bpy.context.scene
s.render.engine='BLENDER_EEVEE';s.render.threads_mode='FIXED';s.render.threads=2
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
# Explicitly check the saved native scene's bound external image paths; no copied substitutes.
bound=set()
for obj in s.objects:
 if obj.type!='MESH':continue
 for sl in obj.material_slots:
  if not sl.material or not sl.material.node_tree:continue
  for nd in sl.material.node_tree.nodes:
   if nd.type!='TEX_IMAGE' or not nd.image:continue
   im=nd.image
   if im.source!='FILE':continue
   if im.name in bound:continue
   p=Path(bpy.path.abspath(im.filepath));assert p.is_file() and p.resolve().parent==D.resolve(),(im.name,str(p))
   assert list(im.size)==[2048,2048],(im.name,list(im.size))
   bound.add(im.name)
print('R7 native actual bound local image IDs',len(bound),flush=True)
cam=s.camera;fog=bpy.data.objects.get('Exterior aerial-perspective medium');assert cam and fog
H=3.5
views=[
 ('street',(-10.8,-13.42,1.68),(4.1,-8.48,2.6),27,False),
 ('wide',(-12.0,-14.65,10.25),(0,-.65,3.95),17.5,False),
 ('close',(-2.65,-12.76,1.74),(-2.43,-7.85,2.70),31,False),
 ('entry',(0,-9.33,1.66),(.3,-1.9,1.36),24,True),
 ('ground_habitation',(.4,-6.55,1.63),(2.98,-4.61,1.05),27,True),
 ('kitchen',(-.60,1.15,1.63),(-3.49,2.34,.97),28,True),
 ('lodger',(-.47,6.07,H+1.59),(2.72,6.87,H+.76),25,True),
 ('stair',(2.06,4.83,H+1.56),(2.68,.24,2.10),25,True)]
for name,pos,target,lens,inside in views:
 fp=D/('preview_r2_'+name+'.png')
 assert not fp.exists(),('Preserve existing preview',fp)
 fog.hide_render=inside;cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 s.render.filepath=str(fp);bpy.ops.render.render(write_still=True)
 print('R7 EXACT FINAL SAVED',fp.name,flush=True)
for k,h in expected.items():assert hashlib.sha256((D/k).read_bytes()).hexdigest().upper()==h,k
print('R7 exact native 1920 views complete; pins unchanged')
