"""Fresh standalone FBX independent exact verification. No rendering or promotion."""
import ast,hashlib,runpy,sys
from pathlib import Path
p=Path(__file__).resolve().parent
src=p.parent/'candidate_broken_lens_signal_exact_camera_proof'/'audit_signal_core_camera_proof.py'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='4b2f0c3a514e7f0f916c4aef6fa883876e42d7cd6b4480a73394d6a579665263'
argv=sys.argv[:];sys.argv=[str(src),'--source-check'];s=runpy.run_path(str(src))['s'];sys.argv=argv
# Reuse exactly original route/tread/door/cache checks and complete corrected subject/support/geometry audit.
r0=s.index('def ray(a,b,d):');r1=s.index('# Stage-only detailed canyon',r0)
route=s[r0:r1]
a0=s.index('# Exact native audit:');a1=s.index('# Trace actual input socket graphs',a0)
support=s[a0:a1]
head="""
import bpy,math,json,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent;manifest=json.loads((p/'manifest.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
roles={};artifact={}
for role in ('shell','interior'):
 f=p/('broken_lens_signal_'+role+'.fbx');before=set(bpy.context.scene.objects)
 bpy.ops.import_scene.fbx(filepath=str(f));roles[role]=[o for o in bpy.context.scene.objects if o.type=='MESH' and o not in before];assert roles[role]
 artifact[role]={'path':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'meshes':len(roles[role])}
asset_meshes=roles['shell']+roles['interior'];obs={o.name:o for o in asset_meshes}
assert len(obs)==len(asset_meshes)==len(manifest['triangles_by_object'])
groups={k:[obs[n] for n in v] for k,v in manifest['geometry_groups'].items()}
assert set(obs)=={o.name for oo in groups.values() for o in oo}
for role in ['shell','interior']:
 intended={o.name for k,oo in groups.items() if (k.startswith('shell') if role=='shell' else k.startswith('inside')) for o in oo}
 assert intended=={o.name for o in roles[role]},role
assert bpy.context.scene.unit_settings.system=='METRIC' and abs(bpy.context.scene.unit_settings.scale_length-1)<1e-5
counts={};vv=[];ff=[]
for o in asset_meshes:
 me=o.data;me.calc_loop_triangles();counts[o.name]=len(me.loop_triangles)
 assert counts[o.name]==manifest['triangles_by_object'][o.name],(o.name,counts[o.name],manifest['triangles_by_object'][o.name])
 z=len(vv);vv.extend(o.matrix_world@v.co for v in me.vertices);ff.extend(tuple(z+i for i in f.vertices) for f in me.polygons)
assert sum(counts.values())==495681 and max(counts.values())<=17000
tree=BVHTree.FromPolygons(vv,ff)
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
donor_instances=manifest['actual_donor_instances'];lod_receipts=manifest['source_lod_receipts'];lod_rejected=[];before_total=541548;after_total=sum(counts.values());views=manifest['actual_camera_views']
"""
tail="""
audit['artifact']=artifact;pack=(p/'textures').resolve();side={a['file']:a for a in manifest['sidecars']};actual_hash={}
for fn,row in side.items():
 f=pack/fn;assert f.is_file() and hashlib.sha256(f.read_bytes()).hexdigest()==row['sha256'],fn
def texture_from(inp):
 if not inp.is_linked:return None,None
 l=inp.links[0];n=l.from_node
 if n.type=='NORMAL_MAP':
  return texture_from(n.inputs['Color'])[0],float(n.inputs['Strength'].default_value)
 if n.type!='TEX_IMAGE' or not n.image:return 'unsupported:'+n.type,None
 f=Path(bpy.path.abspath(n.image.filepath)).resolve()
 if f.parent!=pack:return 'invalid path:'+str(f),None
 if f.name not in side:return 'unrecorded:'+f.name,None
 if f.name not in actual_hash:actual_hash[f.name]=hashlib.sha256(f.read_bytes()).hexdigest()
 if tuple(n.image.size)!=tuple(side[f.name]['dimensions']):return 'invalid size:'+f.name,None
 if n.image.colorspace_settings.name!=side[f.name]['colorspace']:return 'wrong colorspace:'+f.name,None
 if actual_hash[f.name]!=side[f.name]['sha256']:return 'wrong hash:'+f.name,None
 return f.name,None
for o in asset_meshes:
 wanted=manifest['object_materials'][o.name]
 if len(wanted)!=len(o.data.materials):fail.append(('material slot count',o.name,len(wanted),len(o.data.materials)));continue
 for j,n in enumerate(wanted):
  mat=o.data.materials[j]; expected=manifest['material_roles'][n]
  bs=next((n0 for n0 in mat.node_tree.nodes if n0.type=='BSDF_PRINCIPLED'),None) if mat and mat.node_tree else None
  if bs is None:fail.append(('material missing principled',o.name,n));continue
  for key,ext in expected.items():
   socket=bs.inputs[key];actual,strength=texture_from(socket)
   if 'file' in ext:
    if actual!=ext['file']:fail.append(('shader role path/hash',o.name,n,key,ext['file'],actual))
    if 'strength' in ext and (strength is None or abs(strength-ext['strength'])>.03):fail.append(('normal strength',o.name,n,ext['strength'],strength))
   elif 'constant' in ext:
    value=ext['constant']
    if key=='Normal':
     if actual is not None:fail.append(('unexpected normal map',o.name,n,actual))
    elif isinstance(value,list):
     if actual is not None or max(abs(float(a)-float(b)) for a,b in zip(value,socket.default_value))>.03:fail.append(('linear constant color',o.name,n,value,list(socket.default_value),actual))
    elif actual is not None or abs(float(socket.default_value)-float(value))>.02:fail.append(('scalar channel',o.name,n,key,value,float(socket.default_value),actual))
   elif ext.get('native_procedural_only'):
    if actual is not None:fail.append(('unexpected FBX procedural map',o.name,n,key,actual))
   else:fail.append(('unclassified expected channel',o.name,n,key,ext))
# Original lamp positions/physical material plus actual new lamp position anchors.
for item in manifest['lights']+manifest['new_practicals']:
 name=item.get('mesh',item.get('name'));target=item.get('xyz',item.get('position_m'));o=obs.get(name)
 if not o:fail.append(('missing practical',name));continue
 ps=[o.matrix_world@v.co for v in o.data.vertices];mid=[(min(v[i] for v in ps)+max(v[i] for v in ps))/2 for i in range(3)]
 if (Vector(mid)-Vector(target)).length>.025:fail.append(('fixture actual location',name,mid,target))
 if not any(m and m.name.split('.')[0]=='glow_a' for m in o.data.materials):fail.append(('fixture material',name))
audit['actual_bound_sidecars']=actual_hash;audit['failures']=fail;audit['grade']='PASS' if not fail else 'FAIL'
(p/'QA_INDEPENDENT.json').write_text(json.dumps(audit,indent=2))
print('SIGNAL EXACT FBX',audit['grade'],'roles',artifact,'geometry',audit['geometry']['total'],audit['geometry']['max_chunk'],'actual maps',len(actual_hash),'failure_count',len(fail),'first',fail[:12],flush=True)
assert not fail,fail[:12]
"""
script=head+route+support+tail
ast.parse(script)
if '--source-check' in sys.argv:print('Independent exact FBX QA source AST valid')
else:
 assert '--execute-reviewed-independent-qa' in sys.argv
 exec(compile(script,str(src),'exec'),{'__file__':__file__,'__name__':'__main__'})

