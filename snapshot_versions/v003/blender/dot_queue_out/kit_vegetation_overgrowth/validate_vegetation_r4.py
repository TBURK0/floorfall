import bpy,json,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent/'review_outputs';f=P/'vegetation_r4.fbx';out=P/'fresh_reimport_r4.json'
assert not out.exists()
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.fbx(filepath=str(f))
m=json.loads((P/'manifest.json').read_text());s=bpy.context.scene;bpy.context.view_layer.update()
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
roles={}
for n,a in m['metric_anchors'].items():
 o=s.objects.get(n);assert o and o.type=='EMPTY',n
 pos=list(o.matrix_world.translation);assert all(abs(x-y)<1e-4 for x,y in zip(pos,a['xyz_m'])),(n,pos,a)
 assert len(o.children)==a['parts'],(n,len(o.children),a['parts'])
 roles[n]={'position_m':pos,'parts':len(o.children)}
meshes=[o for o in s.objects if o.type=='MESH']
foot=[(o.matrix_world@v.co).z for o in meshes if o.name.startswith('C_Planter_Bottom') and o.parent and o.parent.name.startswith('Flooded') for v in o.data.vertices]
assert foot and abs(min(foot))<.005,foot[:8]
maps={}
for i in bpy.data.images:
 if i.source!='FILE':continue
 p=Path(bpy.path.abspath(i.filepath)).resolve()
 maps[p.name]={'path':str(p),'size':list(i.size),'exists':p.is_file(),'hash':h(p) if p.is_file() else None}
assert not any(o.type in ('LIGHT','CAMERA') for o in s.objects)
audit={'source':'fresh FBX Blender import no runtime','input_sha256':h(f),'modules':roles,'flooded_base_min_z':min(foot),'mesh_count':len(meshes),'bound_maps':maps,'missing_or_wrong_bindings':sorted(k for k,v in m['2k_textures'].items() if k not in maps or maps[k]['size']!=[2048,2048] or maps[k]['hash']!=v),'single_lobed_ivy_count':sum(o.name.startswith('A_AttachedSingle') for o in meshes)}
out.write_text(json.dumps(audit,indent=2));print({k:v for k,v in audit.items() if k!='bound_maps'});print('Receipt',h(out))

