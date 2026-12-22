
import bpy,hashlib,json,struct,math
from pathlib import Path
D=Path(__file__).resolve().parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def digest(obj):return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def val(x):
 if isinstance(x,(str,int,float,bool)) or x is None:return x
 try:return [val(y) for y in x]
 except TypeError:return str(type(x).__name__)
def material_graphs(materials):
 rows={}
 for m in sorted(materials,key=lambda x:x.name):
  nt=m.node_tree
  if not nt:continue
  nodes=[]
  for n in sorted(nt.nodes,key=lambda x:x.name):
   props={}
   for k in ('operation','blend_type','space','uv_map','vector_type','projection','interpolation','extension','attribute_name','distribution','subsurface_method','data_type','clamp','use_clamp','invert','is_active_output'):
    if hasattr(n,k):props[k]=val(getattr(n,k))
   nodes.append({'name':n.name,'type':n.type,'props':props,'image':([n.image.name,n.image.colorspace_settings.name,n.image.alpha_mode] if n.type=='TEX_IMAGE' and n.image else None),'inputs':[(i.identifier,val(i.default_value)) for i in n.inputs if hasattr(i,'default_value')]})
  links=sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier) for l in nt.links)
  rows[m.name]={'nodes':nodes,'links':links,'material_props':{'use_backface_culling':m.use_backface_culling,'surface_render_method':m.surface_render_method,'diffuse_color':val(m.diffuse_color)}}
 return rows
def native_state(M):
 S=bpy.context.scene
 prod=[S.objects[n] for k in ('shell','interior') for n in M['role_names'][k]]
 stage=[o for o in S.objects if o.type=='MESH' and o not in prod]
 used={};materials=set();geometry={}
 for role,objects in [('production',prod),('review',stage)]:
  for o in objects:
   me=o.data;me.calc_loop_triangles();uv=me.uv_layers.active
   h=hashlib.sha256();h.update(o.name.encode())
   for row in o.matrix_world:h.update(struct.pack('<4d',*row))
   for v in me.vertices:h.update(struct.pack('<3d',*v.co))
   for t in me.loop_triangles:
    h.update(struct.pack('<4I',*t.vertices,t.material_index))
    if uv:
     for k in t.loops:h.update(struct.pack('<2d',*uv.data[k].uv))
   for mat in me.materials:h.update((mat.name if mat else '').encode()+b'\0')
   geometry[o.name]=[role,len(me.loop_triangles),h.hexdigest()]
   for mat in me.materials:
    if not mat or not mat.node_tree:continue
    materials.add(mat)
    for node in mat.node_tree.nodes:
     if node.type=='TEX_IMAGE' and node.image:used.setdefault(node.image,set()).add(role)
 graph=material_graphs(materials)
 image_data={im.name:{'roles':sorted(roles),'colorspace':im.colorspace_settings.name,'alpha_mode':im.alpha_mode,'image_source':im.source} for im,roles in used.items()}
 return used,geometry,graph,image_data
def assert_refs(M,used, image_data,local):
 refs={x['image']:x for x in M['map_references']};maps={x['file']:x for x in M['maps']}
 assert len(refs)==156 and len(maps)==117 and set(refs)==set(image_data)
 rows=[]
 for im,roles in used.items():
  row=refs[im.name];f=D/row['file'];assert f.is_file() and f.stat().st_nlink==1 and sha(f)==row['sha256']==maps[row['file']]['sha256'] and f.stat().st_size==maps[row['file']]['bytes']
  assert sorted(roles)==row['roles'] and f.name==Path(row['file']).name and Path(bpy.path.abspath(im.filepath)).name==row['file']
  if local:
   assert im.filepath=='//'+row['file'] and Path(bpy.path.abspath(im.filepath)).resolve()==f.resolve()
   assert tuple(im.size)==tuple(maps[row['file']]['dimensions']) and im.has_data,(im.name,'actual image did not load')
  rows.append({'image':im.name,'file':row['file'],'sha256':row['sha256'],'roles':sorted(roles),'colorspace':im.colorspace_settings.name,'alpha_mode':im.alpha_mode,'path':im.filepath,'resolved':str(Path(bpy.path.abspath(im.filepath)).resolve())})
 return sorted(rows,key=lambda x:x['image'])
OLD_NATIVE_SHA='638b20e4e5b2a353f103f57588cb99fc424c28819257bd41ff8e7fe5e6d08249'
OLD_MANIFEST_SHA='9551390fb532351f2a1e98845061c26c165c24bd2273bf99e8314872ce3a6234'
OLD_QA_SHA='3ce133561f19265f276db2824e9decf99032a43d368395979846db745a249a59'
assert sha(D/'ironleaf_polish_master.blend')==OLD_NATIVE_SHA and sha(D/'manifest.json')==OLD_MANIFEST_SHA and sha(D/'QA_INDEPENDENT.json')==OLD_QA_SHA
M0=json.loads((D/'manifest.json').read_text());Q0=json.loads((D/'QA_INDEPENDENT.json').read_text())
assert Q0['state']=='PASS' and sha(D/'ironleaf_polish_shell.fbx')==M0['shell_sha256']==Q0['shell_sha256'] and sha(D/'ironleaf_polish_interior.fbx')==M0['interior_sha256']==Q0['interior_sha256']

M=json.loads((D/'manifest_native_pathfix.json').read_text());P=M['native_pathfix'];native=D/M['native_filename']
assert sha(native)==M['native_sha256'] and P['source_native_sha256']==OLD_NATIVE_SHA and P['source_manifest_sha256']==OLD_MANIFEST_SHA and P['source_QA_sha256']==OLD_QA_SHA
assert M['shell_sha256']==M0['shell_sha256'] and M['interior_sha256']==M0['interior_sha256'] and M['maps']==M0['maps'] and M['map_references']==M0['map_references'] and M['shader_semantics']==M0['shader_semantics']
bpy.ops.wm.open_mainfile(filepath=str(native),load_ui=False)
used,geo,graph,image_data=native_state(M);rows=assert_refs(M,used,image_data,True)
assert digest(geo)==P['geometry_signature'] and digest(graph)==P['material_graph_signature'] and digest(image_data)==P['image_semantics_signature']
assert sum(x[1] for x in geo.values() if x[0]=='production')==311290
# Independently reload used source images from actual new local paths. Image semantics and relative paths must remain.
for im in used:
 before=(im.colorspace_settings.name,im.alpha_mode,tuple(im.size));im.reload();loaded_size=tuple(im.size);first_pixel=float(im.pixels[0]);assert len(loaded_size)==2 and min(loaded_size)>0 and math.isfinite(first_pixel) and im.has_data and before==(im.colorspace_settings.name,im.alpha_mode,tuple(im.size))
rows=assert_refs(M,used,image_data,True)
receipt={'state':'PASS','native_sha256':sha(native),'manifest_sha256':sha(D/'manifest_native_pathfix.json'),'frozen_native_sha256':OLD_NATIVE_SHA,'frozen_qa_sha256':OLD_QA_SHA,'shell_sha256':M['shell_sha256'],'interior_sha256':M['interior_sha256'],'native_image_instances':len(rows),'unique_maps':len(M['maps']),'geometry_signature':digest(geo),'material_graph_signature':digest(graph),'image_semantics_signature':digest(image_data),'image_rows':rows,'geometry_and_material_links_unchanged':True,'actual_new_local_image_reload_pass':True}
p=D/'QA_NATIVE_PATHFIX_REOPEN.json';assert not p.exists()
with p.open('x',encoding='utf-8') as f:json.dump(receipt,f,indent=2);f.write('\n')
print('NATIVE_PATHFIX_FRESH_PASS',sha(p),len(rows),flush=True)
