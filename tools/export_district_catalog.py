"""Package existing authored geometry/metadata at local origins; no new room geometry."""
import bpy, json, hashlib
from pathlib import Path
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'public/assets/floorfall-buildings'
OUT=ASSETS/'district-templates'
OUT.mkdir(exist_ok=True)
source=json.loads((ASSETS/'manifest.json').read_text(encoding='utf-8'))
buildings=source['buildings']
streets=[(f,b) for f in source['fixtures'] if f['kind']=='street' for b in buildings if abs(f['position'][0]-(b['x']+b['width']/2-.2))<.02 and abs(f['position'][2]-(b['z']+b['depth']/2+2))<.02]

def owner(x,z,y=2):
    for f,b in streets:
        if abs(z-f['position'][2])<.4 and f['position'][0]-.4<x<f['position'][0]+1.4 and 0<=y<=5.1:return b
    choices=[b for b in buildings if abs(x-b['x'])<=b['width']/2+.6 and abs(z-b['z'])<=b['depth']/2+.6]
    return min(choices or buildings,key=lambda b:(x-b['x'])**2+(z-b['z'])**2)

def local(record,b):
    r=json.loads(json.dumps(record))
    if 'x' in r:r['x']-=b['x']
    if 'z' in r:r['z']-=b['z']
    if 'z0' in r:r['z0']-=b['z'];r['z1']-=b['z']
    for key in ['position','approach']:
        if key in r:r[key][0]-=b['x'];r[key][2]-=b['z']
    return r

catalog={}
for b in buildings:
    tid=b['templateId']
    record={k:v for k,v in b.items() if k not in ['x','z','spawn','featureSlots','templateAsset','templateManifest']}
    record.update(asset=b.get('templateAsset','district-templates/'+tid+'.glb'),spawn=[b['spawn'][0]-b['x'],b['spawn'][1],b['spawn'][2]-b['z']],colliders=[],slots=b['featureSlots'],fixtures=[],navigation={k:[] for k in source['navigation']})
    for c in source['colliders']:
        if owner(c['x'],c['z'],(c['yMin']+c['yMax'])/2)['templateId']==tid:record['colliders'].append(local(c,b))
    for f in source['fixtures']:
        if owner(f['position'][0],f['position'][2],f['position'][1])['templateId']==tid:record['fixtures'].append(local(f,b))
    for kind,parts in source['navigation'].items():
        for p in parts:
            if kind=='roofs':
                if tid!='small_warehouse':continue
                q=dict(p);q['cross']-=b['z'];q['coord0']-=b['x'];q['coord1']-=b['x'];record['navigation'][kind].append(q)
            elif owner(p['x'],p.get('z',(p.get('z0',0)+p.get('z1',0))/2))['templateId']==tid:record['navigation'][kind].append(local(p,b))
    catalog[tid]=record
assert sum(len(t['colliders']) for t in catalog.values())==len(source['colliders'])
assert sum(len(t['fixtures']) for t in catalog.values())==len(source['fixtures'])

bpy.ops.wm.open_mainfile(filepath=str(ROOT/'docs/blender/floorfall-buildings.blend'))
missing={b['templateId']:b for b in buildings if 'templateAsset' not in b}
parts={tid:[] for tid in missing}
for obj in list(bpy.context.scene.objects):
    if obj.type!='MESH':continue
    mesh=obj.data;uv=mesh.uv_layers.active;by_building={}
    for poly in mesh.polygons:
        center=obj.matrix_world@poly.center
        tid=owner(center.x,-center.y,center.z)['templateId']
        if tid in missing:by_building.setdefault(tid,[]).append(poly)
    for tid,polys in by_building.items():
        b=missing[tid];offset=Vector((b['x'],-b['z'],0));vertices=[];faces=[];coords=[];smooth=[];indices={}
        for poly in polys:
            face=[]
            for index in poly.vertices:
                if index not in indices:indices[index]=len(vertices);vertices.append(tuple(obj.matrix_world@mesh.vertices[index].co-offset))
                face.append(indices[index])
            faces.append(face);coords.extend(tuple(uv.data[i].uv) for i in poly.loop_indices);smooth.append(poly.use_smooth)
        data=bpy.data.meshes.new(tid+' '+obj.name);data.from_pydata(vertices,[],faces);data.update()
        layer=data.uv_layers.new(name='UVMap')
        for i,coord in enumerate(coords):layer.data[i].uv=coord
        for p,s in zip(data.polygons,smooth):p.use_smooth=s
        data.materials.append(obj.active_material)
        part=bpy.data.objects.new(data.name,data);parts[tid].append(part)
for tid,objects in parts.items():
    scene=bpy.data.scenes.new(tid+' reusable source');scene.unit_settings.system='METRIC'
    for obj in objects:scene.collection.objects.link(obj)
    bpy.context.window.scene=scene
    for obj in objects:obj.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]
    # The authored freight apron extends 7.5m beyond the front wall.
    max_depth=16.3 if tid=='small_warehouse' else missing[tid]['depth']/2+4
    bad=[(obj.name,tuple(v.co)) for obj in objects for v in obj.data.vertices if abs(v.co.x)>missing[tid]['width']/2+4 or abs(v.co.y)>max_depth];assert not bad,tid+' outside its template: '+repr(bad[:12])
    bpy.ops.export_scene.gltf(filepath=str(OUT/(tid+'.glb')),export_format='GLB',use_selection=True,use_active_scene=True,export_cameras=False,export_lights=False)
    source_path=ROOT/'docs/blender/templates'/(tid+'.blend');bpy.data.libraries.write(str(source_path),{scene},fake_user=True,compress=True)
    print('Repacked',tid,len(objects),'material batches',flush=True)
for tid,r in catalog.items():r['assetHash']=hashlib.sha256((ASSETS/r['asset']).read_bytes()).hexdigest()
revision=hashlib.sha256(json.dumps(catalog,sort_keys=True).encode()).hexdigest()[:16]
(OUT/'catalog.json').write_text(json.dumps({'assetRevision':revision,'templates':catalog},indent=2),encoding='utf-8')
print('District catalog:',revision,'18 templates; source geometry retained',flush=True)
