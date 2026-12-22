from pathlib import Path
import ast,hashlib,json
p=Path(r'C:\Users\thoma\outside-the-wall\blender\dot_queue_out\bld_hospital_polish\candidate_wardline_authored_frontage_r4_exact')
H=lambda q:hashlib.sha256(q.read_bytes()).hexdigest()
receipt=p/'EXACT_EXPORT_RECIPE_COMPARE_FAIL.json';assert not receipt.exists()
data={'status':'source-only plan, preserved prior failure before FBX/native','error':'AssertionError original graph recipe proof changed; native Python recipe tuples compared directly with parsed JSON lists, which cannot establish changed underlying values','previous_raw_failure_receipt_sha256':H(p/'EXACT_EXPORT_PLAIN_NORMAL_FAIL.json'),'original_shader_math_sha256':H(p/'SHADER_MATH.json'),'retry_export_source_sha256':H(p/'export_wardline_retry_plain_normal.py'),'physical_preflight_sha256':H(p/'RETRY_EXPORT_LOD_PREFLIGHT.json'),'files':{f.name:{'bytes':f.stat().st_size,'sha256':H(f)} for f in p.iterdir() if f.is_file()}}
receipt.write_text(json.dumps(data,indent=2),encoding='utf8')
s=(p/'export_wardline_retry_plain_normal.py').read_text()
s=s.replace('--exact-hospital-export-retry','--hospital-exact-normalized')
s=s.replace("P/'RETRY_EXPORT_SEATING_PREFLIGHT.json'","P/'NORMALIZED_EXPORT_SEATING_PREFLIGHT.json'").replace("P/'RETRY_EXPORT_LOD_PREFLIGHT.json'","P/'NORMALIZED_EXPORT_LOD_PREFLIGHT.json'").replace("P/'RETRY_EXPORT_REPAIR_RECEIPT.json'","P/'NORMALIZED_EXPORT_REPAIR_RECEIPT.json'")
s=s.replace("assert math_receipt==json.loads((P/'SHADER_MATH.json').read_text()),'original graph recipe proof changed'\n(P/'SHADER_MATH_RETRY.json').write_text(json.dumps(math_receipt,indent=2),encoding='utf8')", """# Normalize JSON representation only. Exact values, row order, source hashes and key names remain strict.
def canonical_recipe_bytes(rows):
 return json.dumps(rows,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode('utf8')
original_recipe_file=P/'SHADER_MATH.json';original=json.loads(original_recipe_file.read_text())
old_bytes=canonical_recipe_bytes(original);new_bytes=canonical_recipe_bytes(math_receipt)
proof={'original_raw_sha256':H(original_recipe_file),'original_canonical_sha256':hashlib.sha256(old_bytes).hexdigest(),'retry_canonical_sha256':hashlib.sha256(new_bytes).hexdigest(),'original_rows':len(original),'retry_rows':len(math_receipt),'canonical_equal':old_bytes==new_bytes}
if old_bytes!=new_bytes:
 normalized=json.loads(new_bytes);proof['differences']=[{'index':i,'old':old,'new':new} for i,(old,new) in enumerate(zip(original,normalized)) if old!=new];proof['trailing_original']=original[len(normalized):];proof['trailing_retry']=normalized[len(original):]
(P/'NORMALIZED_SHADER_COMPARISON.json').write_text(json.dumps(proof,indent=2),encoding='utf8')
assert old_bytes==new_bytes,('canonical source graph values changed',proof)
(P/'SHADER_MATH_NORMALIZED.json').write_text(json.dumps(math_receipt,indent=2),encoding='utf8')""")
s=s.replace("o['ff_index']=i\n o.name", """o['ff_index']=i
 material_slots=[m.name if m else None for m in me.materials];used_slots=sorted({f.material_index for f in me.polygons})
 assert all(material_slots[k] is not None for k in used_slots)
 material_tri_counts={str(k):sum(t.material_index==k for t in me.loop_triangles) for k in used_slots}
 o.name""")
s=s.replace("rows[o.name]={'role':r,'original_name':old,'triangles':n}","rows[o.name]={'role':r,'original_name':old,'triangles':n,'material_slots':material_slots,'used_material_slots':used_slots,'material_tri_counts':material_tri_counts}")
s=s.replace("manifest['source_texture_records']=maps;","manifest['source_texture_records']=maps;manifest['source_graph_normalized_receipt_sha256']=H(P/'NORMALIZED_SHADER_COMPARISON.json');manifest['plain_untextured_normal_receipt_sha256']=H(P/'PLAIN_UNTEXTURED_NORMAL_RECEIPT.json');")
s=s.replace("source_pins=json.loads", """prior_raw=json.loads((P/'EXACT_EXPORT_RECIPE_COMPARE_FAIL.json').read_text())['files']
assert all((P/k).is_file() and (P/k).stat().st_size==v['bytes'] and hashlib.sha256((P/k).read_bytes()).hexdigest()==v['sha256'] for k,v in prior_raw.items()),'prior raw files changed'
source_pins=json.loads""",1)
assert "canonical source graph values changed" in s and "material_tri_counts" in s
ast.parse(s);q=p/'export_wardline_normalized.py';assert not q.exists();q.write_text(s,encoding='utf8')
old=json.loads((p/'SHADER_MATH.json').read_text())
def canonical(o):return json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode('utf8')
def tuple_rec(o):
 if isinstance(o,list):return tuple(tuple_rec(x) for x in o)
 if isinstance(o,dict):return {k:tuple_rec(v) for k,v in o.items()}
 return o
tuples=tuple_rec(old);assert tuples!=old;assert canonical(tuples)==canonical(old)
mut=json.loads(canonical(old));mut[0]['source_sha256']='changed-source-proof';assert canonical(mut)!=canonical(old)
proof={'previous_recipe_raw_sha256':H(p/'SHADER_MATH.json'),'canonical_sha256':hashlib.sha256(canonical(old)).hexdigest(),'row_count':len(old),'tuple_list_representation_normalized':True,'modified_source_hash_rejected':True,'source_sha256':H(q),'prior_raw_failure_sha256':H(receipt),'status':'Source only; no Blender executed, no export/native/final previews.'}
(p/'NORMALIZATION_SOURCE_PLAN.json').write_text(json.dumps(proof,indent=2),encoding='utf8')
print(json.dumps(proof));print('SOURCE_PLAN_SHA',H(p/'NORMALIZATION_SOURCE_PLAN.json'))

