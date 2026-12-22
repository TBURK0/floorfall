import bpy,json,math,hashlib
from pathlib import Path
from mathutils import Vector
p=Path(__file__).resolve().parent
parent=p.parent
def stripped(n):
 import re
 return re.sub(r'\.\d+$','',n)
inside=set("""Flush removable enamel washdown panels
Left-luggage intake shallow shelf
Salvage shelf angle leg
Unmarked closed medical bin
Cot frame foot
Enamel triage cot frame
Collapsed patient mattress
Folded head pad
Salvage IV stand
Bent IV cross fitting
Gathered curtain fold
Sage salvage check-in desk off central aisle
Sealed triage supply tin
Water and spalling kept out of central walk
Fixture armored metal housing
Fixture pale-yellow diffuser""".splitlines())
source=bpy.data.filepath
assert Path(source).resolve()==(parent/'clinic_v2.blend').resolve(),source
scene=bpy.context.scene
mesh={o.name:o for o in scene.objects if o.type=='MESH'}
old=json.loads((parent/'manifest.json').read_text())
assert set(mesh)=={o['name'] for o in old['parts']}
model={o['name']:o for o in old['parts']}
groups={key:[] for key in ('shell','interior')}
for n in sorted(mesh):
 part=mesh[n]
 floor=(stripped(n)=='Landing slab with weathered structural edge' and part.location.z<0)
 groups['interior' if stripped(n) in inside or floor else 'shell'].append(n)
assert sum(len(g) for g in groups.values())==len(mesh)
assert sum(stripped(n)=='Landing slab with weathered structural edge' for n in groups['shell'])==4
assert sum(stripped(n)=='Landing slab with weathered structural edge' for n in groups['interior'])==1
# Authoring-only Blender geometry checks. No canonical/job validator and no FBX reimport.
dep=bpy.context.evaluated_depsgraph_get()
def cast(start,direction,dist):
 hit,pos,no,idx,obj,mat=scene.ray_cast(dep,Vector(start),Vector(direction),distance=dist)
 return hit,pos,obj
routes=[('outer entry center',(0,-7.45),(0.0,5.65)),
        ('entry parallel left',(-1.05,-7.35),(-1.05,5.30)),
        ('entry parallel right',(1.05,-7.35),(1.05,5.30)),
        ('left care access',(0,-1.91),(-3.18,-1.91)),
        ('right care access',(0,-1.91),(3.18,-1.91))]
probes=[]
for n,a,b in routes:
 delta=Vector((b[0]-a[0],b[1]-a[1],0))
 blocked=[]
 for z in (.18,.86,1.65,2.05):
  hit,pos,o=cast((*a,z),delta.normalized(),delta.length)
  if hit:blocked.append({'h':z,'object':o.name,'xyz':list(pos)})
 grounded=[]
 # Overhung outer step beyond the base footprint is not part of the model.
 for t in (0,.15,.35,.60,.83,1):
  x=a[0]+(b[0]-a[0])*t;y=a[1]+(b[1]-a[1])*t
  h,pt,o=cast((x,y,.15),(0,0,-1),.39)
  grounded.append(dict(xy=[x,y],floor=round(pt.z,4) if h else None,object=o.name if h else None))
 probes.append(dict(route=n,start=a,end=b,blocked=blocked,grounded=grounded))
for typ,ns in groups.items():
 bpy.ops.object.select_all(action='DESELECT')
 for n in ns:mesh[n].select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(p/f'clinic_v2_{typ}.fbx'),use_selection=True,object_types={'MESH'},path_mode='RELATIVE',axis_forward='-Z',axis_up='Y',use_mesh_modifiers=True,add_leaf_bones=False)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
out={'scope':'Separate staged authored exports only, no engine or FBX reimport','building_name':'Clinic V2','origin':[0,0,0],'meters':True,
'combined_source':{'name':Path(source).name,'sha256':sha(Path(source))},
'groups':{k:{'filename':f'clinic_v2_{k}.fbx','sha256':sha(p/f'clinic_v2_{k}.fbx'),'mesh_count':len(v),'triangles':sum(model[n]['triangles'] for n in v),'members':v} for k,v in groups.items()},
'ownership':'Interior alone owns the complete ground-floor walkable triage slab, ward furnishes, washdown trim and light housing/lens. Shell alone owns structural side/back walls, piers, upper slabs, exterior balconies and maintenance stairs. Ground-level space is enclosed by the assembled shell; upper facade volumes are visual and not traversable clinical rooms. No author collision tags; geometry proxies and collision still need later engine approval.',
'practical_markers':old['practicals'],'entry_clear_width_design_m':4.23,'central_nominal_clear_width_design_m':4.0,'route_probe':probes,
'texture_relative_dir':'../textures','upper_stair_route':'Not tested. Attached external stairs and rails are visual maintenance details.',
'sidecar_materials':{n:{k:'../'+v for k,v in j.items()} for n,j in old['materials'].items()}}
(p/'split_manifest.json').write_text(json.dumps(out,indent=2))
for r in probes:print('CLINIC AUTHORING',r['route'],'barriers',[(a['h'],a['object']) for a in r['blocked']],'ground',sum(x['floor'] is not None for x in r['grounded']),len(r['grounded']))
print('CLINIC SPLIT',[(k,len(v),out['groups'][k]['triangles']) for k,v in groups.items()])
