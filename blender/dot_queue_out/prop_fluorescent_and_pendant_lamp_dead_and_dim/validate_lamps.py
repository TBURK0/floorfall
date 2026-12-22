import bpy,json,math
from pathlib import Path
d=Path('blender/dot_queue_out/prop_fluorescent_and_pendant_lamp_dead_and_dim/stage_r3').resolve()
for j in json.loads((d/'manifest.json').read_text()):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(d/(j['id']+'.fbx')))
 assert bpy.context.scene.unit_settings.system=='METRIC' and abs(bpy.context.scene.unit_settings.scale_length-1)<1e-6
 oo=sorted(bpy.context.selected_objects,key=lambda o:o.name);assert [o.name[:4] for o in oo]==['CEIL','PEND']
 def verify(ro):
  marks=[];tally=[]
  for o in ro:
   m=o.data;m.calc_loop_triangles();tally.append(len(m.loop_triangles));uv=m.uv_layers.active
   g=sum(o.data.materials[t.material_index].name=='glow_a' for t in m.loop_triangles)
   marks.append(g)
   vv=[o.matrix_world@v.co for v in m.vertices]
   assert min(v.z for v in vv)>2.24 and abs(max(v.z for v in vv)-3.22)<.03
   for t in m.loop_triangles:
    a,b,c=[uv.data[l].uv for l in t.loops]
    assert all(math.isfinite(w) for v in (a,b,c) for w in v)
    assert abs((b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x))>1e-12
  assert j['triangles']==tally and j['emitter_faces']==marks,(j,marks)
  return marks
 print('FBX',j['id'],j['triangles'],verify(oo))
 maps=[(o.name,tuple(o.size),o.colorspace_settings.name) for o in bpy.data.images if o.source=='FILE']
 assert len(maps)>=9 and all(s==(2048,2048) and (co=='sRGB' if 'albedo' in n else co=='Non-Color') for n,s,co in maps),maps
 bpy.ops.wm.open_mainfile(filepath=str(d/(j['id']+'.blend')),load_ui=False)
 oo=sorted([o for o in bpy.context.scene.objects if o.type=='MESH'],key=lambda o:o.name);assert len(oo)==2 and all(o.type!='LIGHT' for o in bpy.context.scene.objects)
 verify(oo)
 images=[i for i in bpy.data.images if i.source=='FILE' and i.users>0]
 assert len(images)>=9 and all(i.packed_file is not None for i in images)
 if 'glow_a' in bpy.data.materials:
  bs=bpy.data.materials['glow_a'].node_tree.nodes['Principled BSDF']
  x=(*bs.inputs['Emission Color'].default_value[:3],bs.inputs['Emission Strength'].default_value)
  assert max(abs(a-b) for a,b in zip(x,j['native_warm_linear']))<.00001
 else:assert j['native_warm_linear'] is None
 print('NATIVE',j['id'],'packed',len(images),'zero baked scene lights, emission',j['native_warm_linear'])