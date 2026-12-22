from pathlib import Path
import ast,hashlib
p=Path(r'C:\Users\thoma\outside-the-wall\blender\dot_queue_out\bld_hospital_polish\candidate_wardline_authored_frontage_r4_exact')
s=(p/'fresh_reimport_wardline.py').read_text(encoding='utf-8-sig')
s=s.replace("import bpy,json,hashlib,math,sys","import bpy,json,hashlib,math,sys,numpy as np\nfrom collections import Counter")
a=s.index("expected=man['actual_material_channel_bindings']");b=s.index("# A separate scalar receipt",a)
s=s[:a]+'''expected=man['actual_material_channel_bindings'];constants=man['actual_material_channel_constants'];maps=man['source_texture_records'];actual=[];bound=set();checked=set();actual_graphs={}
def get_channels(mat):
 if mat in actual_graphs:return actual_graphs[mat]
 bs=next((k for k in mat.node_tree.nodes if k.type=='BSDF_PRINCIPLED'),None)
 if bs is None:failures.append(['no principled',mat.name]);return None
 dd={};opaque_alpha=[]
 for ch in ('Base Color','Roughness','Metallic','Normal','Alpha'):
  inp=bs.inputs[ch]
  if not inp.is_linked:continue
  lk=inp.links[0];node=lk.from_node
  if ch=='Normal':
   if node.type!='NORMAL_MAP':failures.append(['wrong normal graph',mat.name,node.type]);continue
   if not node.inputs['Color'].is_linked:
    co=list(node.inputs['Color'].default_value)
    if abs(co[0]-.5)<1e-6 and abs(co[1]-.5)<1e-6 and abs(co[2]-1)<1e-6:continue
    failures.append(['nonneutral untextured normal',mat.name,co]);continue
   node=node.inputs['Color'].links[0].from_node
  if node.type!='TEX_IMAGE' or not node.image:failures.append(['wrong channel node',mat.name,ch,node.type]);continue
  im=node.image;f=Path(bpy.path.abspath(im.filepath)).resolve();dd[ch]=f.name;bound.add(f.name)
  if f.parent!=P.resolve() or f.name not in maps or not f.is_file() or H(f)!=maps[f.name]['sha256'] or list(im.size)!=maps[f.name]['dimensions']:failures.append(['map file',mat.name,ch,str(f),list(im.size)])
  if ch=='Alpha':
   px=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(px)
   if lk.from_socket.name=='Alpha' and np.max(np.abs(px.reshape(-1,4)[:,3]-1))<1e-6:opaque_alpha.append(f.name)
 actual_graphs[mat]=(dd,opaque_alpha);return actual_graphs[mat]
def match_material(mat,candidates):
 result=get_channels(mat)
 if result is None:return None
 dd,opaque_alpha=result
 matches=[]
 for n in candidates:
  if n not in expected:continue
  want=expected[n];actual_dd=dict(dd)
  # Some importers create an implicit Alpha link from opaque albedo. Accept only mathematically verified uniform alpha=1 and same expected albedo, never replacing Base Color.
  if 'Alpha' in actual_dd and 'Alpha' not in want and actual_dd['Alpha']==want.get('Base Color') and actual_dd['Alpha'] in opaque_alpha and abs(constants[n].get('Alpha',1)-1)<1e-6:del actual_dd['Alpha']
  if actual_dd==want:matches.append(n)
 # Use exact source material name when possible; then suffix names with exact channel signature.
 exact=[n for n in matches if mat.name==n]
 if len(exact)==1:return exact[0]
 suffix=[n for n in matches if mat.name.startswith(n+'.') and mat.name[len(n)+1:].isdigit()]
 if len(suffix)==1:return suffix[0]
 if len(matches)==1:return matches[0]
 failures.append(['source material channel correspondence',mat.name,list(candidates),dd,matches]);return None
mesh_material_checks=[]
for o in obs:
 rec=audit.get(o.name)
 if not rec:continue
 source_slots=rec['material_slots'];source_used=rec['used_material_slots'];source_counts=Counter()
 for k in source_used:source_counts[source_slots[k]]+=rec['material_tri_counts'][str(k)]
 actual_counts=Counter();me=o.data;me.calc_loop_triangles();slot_tri=Counter(t.material_index for t in me.loop_triangles)
 for k,ntri in slot_tri.items():
  mat=me.materials[k]
  if mat is None:failures.append(['missing material slot',o.name,k]);continue
  source=match_material(mat,list(source_counts))
  if source is None:continue
  actual_counts[source]+=ntri;checked.add(source)
  dd,opaque=get_channels(mat);actual.append([o.name,k,mat.name,source,dd,ntri,opaque])
 if actual_counts!=source_counts:failures.append(['per-mesh source material triangle-count mismatch',o.name,dict(source_counts),dict(actual_counts)])
 mesh_material_checks.append([o.name,dict(source_counts),dict(actual_counts)])
assert len(mesh_material_checks)==len(obs)
expected_used={audit[o.name]['material_slots'][k] for o in obs if o.name in audit for k in audit[o.name]['used_material_slots']}
if checked!=expected_used:failures.append(['used material coverage',sorted(expected_used-checked),sorted(checked-expected_used)])
''' +s[b:]
s=s.replace("'actual_material_link_receipts':actual,","'actual_material_link_receipts':actual,'mesh_material_checks':mesh_material_checks,")
s=s.replace("assert not (P/'REIMPORT_QA.json').exists()","assert not (P/'REIMPORT_QA_NORMALIZED.json').exists()")
s=s.replace("P/'REIMPORT_QA.json'","P/'REIMPORT_QA_NORMALIZED.json'")
ast.parse(s);f=p/'fresh_reimport_wardline_normalized.py';assert not f.exists();f.write_text(s,encoding='utf8');print('FRESH_QA_SOURCE_SHA',hashlib.sha256(f.read_bytes()).hexdigest())

