"""Independent R3 fresh-FBX validation with inherited exact route and additional checks."""
import hashlib,sys
from pathlib import Path
p=Path(__file__).resolve().parent
old=p.parent/'candidate_underpass_terrace_r2_exact'
assert '--execute-reviewed-r3' in sys.argv
import json
baseline=json.loads((old/'QA_INDEPENDENT.json').read_text())
assert hashlib.sha256((old/'QA_INDEPENDENT.json').read_bytes()).hexdigest()=='01cfc53ec43a37e07b851ea457d397edddcdfc6c91910c771520fc73c28b1af7'
maps={fn:v['sha256'] for row in baseline['bindings'].values() for fn,v in row.items()}
for fn,h in maps.items():assert hashlib.sha256((old/fn).read_bytes()).hexdigest()==h,(fn,'map pin changed')

source=old/'validate_parking_exact.py'
assert hashlib.sha256(source.read_bytes()).hexdigest()=='e500fa225181349b79a2ed92ed8f1007c85d3bc2c10c1d5de5fd3ca55c8257f7'
s=source.read_text()
# Resolve actual imported image paths, not just same-name files; no copied maps.
s=s.replace("fn=Path(no.image.filepath.replace(chr(92),'/')).name;target=p/fn",
"""fn=Path(no.image.filepath.replace(chr(92),'/')).name;target=Path(b.path.abspath(no.image.filepath)).resolve()
      assert target==(p.parent/'candidate_underpass_terrace_r2_exact'/fn).resolve(),(mat.name,fn,target)""")
# Validate actual linked source channels on each material, not merely node presence.
s=s.replace("allobs=obs['shell']+obs['interior'];objects={o.name:o for o in allobs}",
"""allobs=obs['shell']+obs['interior'];objects={o.name:o for o in allobs}
assert sum(x['total_triangles'] for x in results.values())<=500000
zero={'fern_02','old_tyre','rusted_wheel_rim_01','rusted_wheel_rim_02','trashbag','weed_plant_02'}
channel_fail=[]
def image_from_socket(sock):
 if len(sock.links)!=1:return None
 node=sock.links[0].from_node
 if node.type=='NORMAL_MAP':return image_from_socket(node.inputs['Color'])
 if node.type=='TEX_IMAGE' and node.image:return Path(node.image.filepath.replace(chr(92),'/')).name
 return None
for d in m['donor_instances']:
 a=d['asset']
 for n in d['names']:
  for mat in objects[n].data.materials:
   bs=next((o for o in mat.node_tree.nodes if o.type=='BSDF_PRINCIPLED'),None)
   if bs is None:channel_fail.append((n,mat.name,'no BSDF'));continue
   for key,fn in [('Base Color',a+'_diff_1k.jpg'),('Normal',a+'_nor_gl_1k.jpg'),('Roughness',a+'_1k_roughness.png'),('Metallic',a+'_1k_metalness.png')]:
    if key=='Metallic' and a in zero:
     if bs.inputs[key].is_linked or abs(bs.inputs[key].default_value)>1e-6:channel_fail.append((n,mat.name,key,'source factor not zero'))
    elif image_from_socket(bs.inputs[key])!=fn:channel_fail.append((n,mat.name,key,image_from_socket(bs.inputs[key]),fn))
""")
s=s.replace("for role,v in results.items():","missing_maps.extend(channel_fail)\nfor role,v in results.items():")
# A source-zero metallic map may be discarded by FBX (correct scalar zero), not a missing active map.
s=s.replace("if not a or not all(v['exists'] and min(v['dimensions'])>=1024 for v in a):missing_maps.append(asset+' '+ch)","if asset in zero and ch=='metalness':continue\n  if not a or not all(v['exists'] and min(v['dimensions'])>=1024 for v in a):missing_maps.append(asset+' '+ch)")
assert 'channel_fail' in s and 'target=Path(b.path.abspath' in s
exec(compile(s,str(source),'exec'),{'__file__':__file__})

