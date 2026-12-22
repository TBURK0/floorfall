from pathlib import Path
import ast,hashlib,json
p=Path(r'C:\Users\thoma\outside-the-wall\blender\dot_queue_out\bld_hospital_polish\candidate_wardline_authored_frontage_r4_exact')
H=lambda q:hashlib.sha256(q.read_bytes()).hexdigest()
receipt=p/'EXACT_EXPORT_PLAIN_NORMAL_FAIL.json';assert not receipt.exists()
data={'status':'ordinary pre-serialization failure; no FBX or native', 'error':'IndexError tuple index out of range in channel inventory of eight inherited plain Normal Map nodes with unlinked Color', 'files':{f.name:{'bytes':f.stat().st_size,'sha256':H(f)} for f in p.iterdir() if f.is_file()},'physical_evidence':H(p/'EXPORT_LOD_PREFLIGHT.json'),'shader_math':H(p/'SHADER_MATH.json')}
receipt.write_text(json.dumps(data,indent=2),encoding='utf8')
f=p/'export_wardline_final.py';s=f.read_text()
s=s.replace('--exact-hospital-export','--exact-hospital-export-retry')
s=s.replace("P/'EXPORT_SEATING_PREFLIGHT.json'","P/'RETRY_EXPORT_SEATING_PREFLIGHT.json'").replace("P/'EXPORT_LOD_PREFLIGHT.json'","P/'RETRY_EXPORT_LOD_PREFLIGHT.json'").replace("P/'EXPORT_REPAIR_RECEIPT.json'","P/'RETRY_EXPORT_REPAIR_RECEIPT.json'")
s=s.replace("f=P/name;assert not f.exists();f.write_bytes(raw);assert H(f)==h;", """f=P/name
 if f.exists():
  assert prior_files[name]['sha256']==h==H(f) and prior_files[name]['bytes']==f.stat().st_size,('existing direct map bytes changed',name)
 else:raise RuntimeError(('unexpected new raw map during exact retry',name))
 assert H(f)==h;""")
# record prior files at beginning, before any actual map operation.
s=s.replace("prod_mats={m", "prior_files=json.loads((P/'EXACT_EXPORT_PLAIN_NORMAL_FAIL.json').read_text())['files'];prod_mats={m",1)
# Use existing derivative instead of saving a second time, verify exact actual decoder.
s=s.replace("di=bpy.data.images.new(nm,width=w,height=hh,alpha=sock=='Base Color');di.colorspace_settings.name=im.colorspace_settings.name if sock=='Base Color' else 'Non-Color';di.pixels.foreach_set(rgba.ravel());di.update();f=P/nm;assert not f.exists();di.filepath_raw=str(f);di.file_format='PNG';di.save()", """f=P/nm;assert f.is_file() and nm in prior_files and H(f)==prior_files[nm]['sha256'] and f.stat().st_size==prior_files[nm]['bytes'],('exact prior derivative bytes changed',nm)
    di=bpy.data.images.load(str(f),check_existing=True);di.colorspace_settings.name=im.colorspace_settings.name if sock=='Base Color' else 'Non-Color';assert tuple(di.size)==(w,hh)""")
s=s.replace("(P/'SHADER_MATH.json').write_text(json.dumps(math_receipt,indent=2),encoding='utf8')", """assert math_receipt==json.loads((P/'SHADER_MATH.json').read_text()),'original graph recipe proof changed'
(P/'SHADER_MATH_RETRY.json').write_text(json.dumps(math_receipt,indent=2),encoding='utf8')""")
s=s.replace("for mat in sorted(prod_mats,key=lambda m:m.name):\n if not mat.use_nodes:continue\n bs=mat.node_tree.nodes.get('Principled BSDF')", """plain_unlinked_normal=[]
plain_expected={'Dull split enamel rail','Dead glass and deep well.001','Dead glass and deep well','Sub-basement contaminated still water','glow_a.002','Salvaged smoke stained canvas','glow_a.001','Stressed shaded leaf'}
graphs=json.loads((P/'PREFLIGHT.json').read_text())['graphs']
for mat in sorted(prod_mats,key=lambda m:m.name):
 if not mat.use_nodes:continue
 bs=mat.node_tree.nodes.get('Principled BSDF')""")
s=s.replace("  if ch=='Normal':assert n.type=='NORMAL_MAP';n=n.inputs['Color'].links[0].from_node", """  if ch=='Normal':
   assert n.type=='NORMAL_MAP'
   if not n.inputs['Color'].is_linked:
    assert mat.name in plain_expected and graphs[mat.name]['Normal']==['ShaderNodeNormalMap','Normal',None,[]],(mat.name,'unexpected missing sourced normal')
    info={'material':mat.name,'preflight_graph':graphs[mat.name]['Normal'],'node_type':n.bl_idname,'strength':float(n.inputs['Strength'].default_value),'default_color':list(n.inputs['Color'].default_value),'actual_image_links':0}
    assert abs(info['default_color'][0]-.5)<1e-6 and abs(info['default_color'][1]-.5)<1e-6 and abs(info['default_color'][2]-1)<1e-6,(mat.name,'untextured nonneutral actual normal',info)
    mat.node_tree.links.remove(inp.links[0]);plain_unlinked_normal.append(info);continue
   n=n.inputs['Color'].links[0].from_node""")
s=s.replace(" binding_channels[mat.name]=d;binding_constants[mat.name]=c", """ binding_channels[mat.name]=d;binding_constants[mat.name]=c
assert {r['material'] for r in plain_unlinked_normal}==plain_expected
(P/'PLAIN_UNTEXTURED_NORMAL_RECEIPT.json').write_text(json.dumps(plain_unlinked_normal,indent=2),encoding='utf8')""")
assert "existing direct map bytes changed" in s and "original graph recipe proof changed" in s and "plain_unlinked_normal" in s
ast.parse(s);q=p/'export_wardline_retry_plain_normal.py';assert not q.exists();q.write_text(s,encoding='utf8')
print('RAW_FAIL_RECEIPT',H(receipt),len(data['files']),'source',H(q))

