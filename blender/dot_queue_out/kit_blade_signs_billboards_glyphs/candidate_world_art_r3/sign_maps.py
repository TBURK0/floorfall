"""Source-only bindings; imported by the Blender candidate, no render/export."""
from pathlib import Path
import json, struct
ROOT=Path(__file__).resolve().parents[2]
SETS={
 'steel':('mat_corroded_steel_plate','corroded_steel_plate',2.0,None),
 'paint':('mat_painted_metal_panel_worn','worn_painted',1.0,'unmarked_painted_albedo.png'),
 'panel':('mat_futuristic_composite_wall_panels','futuristic_composite',2.4,None),
 'cement':('mat_mossy_concrete_wall','mossy_concrete',3.0,None),
}
def acquire(key):
 folder,stem,tile,override=SETS[key]
 files={s:ROOT/folder/(override if s=='albedo' and override else f'{stem}_{s}.png') for s in ('albedo','normal_gl','roughness')}
 for p in files.values():
  with p.open('rb') as f: h=f.read(24)
  if h[:8]!=b'\x89PNG\r\n\x1a\n' or struct.unpack('>II',h[16:24])!=(2048,2048):
   raise ValueError(f'Expected 2048-square PNG: {p}')
 return files,tile
def apply_sign_bindings(bpy,steel,oxide,paint,black):
 for m,k in ((steel,'steel'),(oxide,'steel'),(paint,'paint'),(black,'panel')):
  files,tile=acquire(k)
  m['physical_repeat_m']=tile
  n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF')
  uv=n.new('ShaderNodeTexCoord'); uv.label='Metric face UV from geometry'
  norm=n.new('ShaderNodeNormalMap');norm.space='TANGENT';norm.inputs['Strength'].default_value=.77
  for name,path in files.items():
   t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(path),check_existing=True); t.image.colorspace_settings.name='sRGB' if name=='albedo' else 'Non-Color'
   t.label=f'{k} {name}, 2048 PNG';l.new(uv.outputs['UV'],t.inputs['Vector'])
   if name=='albedo':
    tint=n.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=.82
    tint.inputs[2].default_value=(.82,.56,.42,1) if m==oxide else (.74,.78,.62,1)
    l.new(t.outputs['Color'],tint.inputs[1]);l.new(tint.outputs[0],p.inputs['Base Color'])
   elif name=='roughness':l.new(t.outputs['Color'],p.inputs['Roughness'])
   else:l.new(t.outputs['Color'],norm.inputs['Color']);l.new(norm.outputs[0],p.inputs['Normal'])
 for o in bpy.context.scene.objects:
  if o.type!='MESH' or not o.data.materials:continue
  tile=o.data.materials[0].get('physical_repeat_m')
  if not tile:continue
  layer=o.data.uv_layers.active or o.data.uv_layers.new(name='Metric_UV')
  for f in o.data.polygons:
   axis=max(range(3),key=lambda i:abs(f.normal[i])); a,b=[i for i in range(3) if i!=axis]
   for idx in f.loop_indices:
    v=o.data.vertices[o.data.loops[idx].vertex_index].co
    layer.data[idx].uv=(v[a]/tile+.37,v[b]/tile+.23)
 # Bake/export has not run; metadata is for fixture placement, not invisible lighting.
 for o in bpy.context.scene.objects:
  if 'PaleYellow' in o.name and any(m and m.name.startswith('PALE_YELLOW') for m in o.data.materials):
   o['practical_emitter']=True
   o['light_color']='pale yellow'
if __name__=='__main__':
 print(json.dumps({k:{'files':[str(x) for x in acquire(k)[0].values()],'repeat_m':acquire(k)[1]} for k in SETS},indent=2))

