"""Create a selected scene referencing *unchanged* exact Poly Haven source buffer/maps.
This is a selection wrapper, not modified donor geometry. No external network access.
"""
import json,hashlib,os
from pathlib import Path
H=Path(__file__).resolve().parent
ROOT=H.parents[2]
RAW=ROOT/'hero_cc0_recovered/facade_official/verified_gltf'
source=RAW/'modular_urban_apartments_facade_2k.gltf'
receipt=json.loads((RAW/'DOWNLOAD_RECEIPT.json').read_text())
assert receipt['asset']=='modular_urban_apartments_facade'
for n,q in receipt['files'].items():
 p=RAW/n;b=p.read_bytes()
 assert len(b)==q['size'] and hashlib.sha256(b).hexdigest()==q['sha256'] and hashlib.md5(b).hexdigest()==q['md5'],n
d=json.loads(source.read_text())
selected=['door_window_small_03','door_offset_small_01','window_centered_double_02','wall_window_centered_double_03','window_centered_double_03','wall_window_centered_large_03','window_centered_large_03']
indices={n['name']:i for i,n in enumerate(d['nodes']) if n.get('name') in selected};assert set(indices)==set(selected)
# Blender imports orphan nodes too, so physically select only scene nodes and referenced mesh definitions.
# Accessor/buffer/material definitions and source payload remain unchanged.
orig_nodes=d['nodes'];orig_meshes=d['meshes'];new_nodes=[];new_meshes=[]
for n in selected:
 q=dict(orig_nodes[indices[n]]);assert 'mesh' in q and not q.get('children')
 q['translation']=[0,0,0] # strip catalog display offset only
 mi=q['mesh'];q['mesh']=len(new_meshes);new_meshes.append(orig_meshes[mi]);new_nodes.append(q)
d['nodes']=new_nodes;d['meshes']=new_meshes
d['scenes']=[{'name':'Selected CC0 donor module evaluation','nodes':list(range(len(new_nodes)))}];d['scene']=0
# Relative links point to original verified supplier bytes, no file re-encoding.
for b in d['buffers']:b['uri']=os.path.relpath(RAW/b['uri'],H)
for i in d['images']:i['uri']=os.path.relpath(RAW/i['uri'],H)
out=H/'selected_modules.gltf';out.write_text(json.dumps(d,separators=(',',':')))
audit=json.loads((RAW/'GLTF_SOURCE_AUDIT.json').read_text());sel=[x for x in audit['source_meshes'] if x['node'] in selected]
r={'state':'SELECTED_SOURCE_WRAPPER_NOT_YET_RENDERED','source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'source_receipt_file_sha256':hashlib.sha256((RAW/'DOWNLOAD_RECEIPT.json').read_bytes()).hexdigest(),'selected_names':selected,'selected_source_triangles':sum(x['triangles'] for x in sel),'selected_materials':sorted(set(x['material'] for x in sel)),'selection_wrapper_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'source_all_14_sha_md5_passed':True,'source_license':'CC0 1.0 https://polyhaven.com/a/modular_urban_apartments_facade','source_scope':'Original supplier buffer/maps unchanged, scene subset and catalog translation reset only.'}
(H/'subset_receipt.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
