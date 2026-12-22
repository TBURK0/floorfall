"""Save each batch GLB as an editable, packed, local-origin Blender project."""
import bpy, json
from pathlib import Path
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[1]
asset_dir=ROOT/'public/assets/floorfall-buildings'
source_dir=ROOT/'docs/blender/templates';source_dir.mkdir(exist_ok=True)
manifest=json.loads((asset_dir/'manifest.json').read_text())
for building in manifest['buildings']:
    if 'templateAsset' not in building:continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system='METRIC'
    bpy.ops.import_scene.gltf(filepath=str(asset_dir/building['templateAsset']))
    meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
    assert meshes,building['templateId']+' imported empty'
    vertices=[o.matrix_world@Vector(v) for o in meshes for v in o.bound_box]
    assert all(abs(v.x)<building['width']/2+5 and abs(v.y)<building['depth']/2+5 for v in vertices),f"{building['templateId']} outside local bounds: {max(abs(v.x) for v in vertices)}, {max(abs(v.y) for v in vertices)}"
    for material in bpy.data.materials:
        if material.use_nodes:
            for node in material.node_tree.nodes:
                if node.type=='TEX_IMAGE':node.interpolation='Closest'
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(source_dir/(building['templateId']+'.blend')),compress=True)
    print('Saved editable template:',building['templateId'])
