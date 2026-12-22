"""Parking R3 exact native map audit, no render, export, save or model modification."""
import ast,hashlib,sys
from pathlib import Path
p=Path(__file__).resolve().parent
f=p/'render_parking_r3_exact_review.py';assert hashlib.sha256(f.read_bytes()).hexdigest()=='8a8299ea52292eafc27649c5511e0c2d6b01f300687be27a2042ffb0d5d9b8f3'
s=f.read_text(encoding='utf-8-sig');marker=' # Physical camera aim evidence.'
assert s.count(marker)==1;s=s[:s.index(marker)]
s+="""
 binding_map={str(f):h for f,h in checked.items()};runtime={fn:v['sha256'] for row in q['bindings'].values() for fn,v in row.items()}
 native_only={str(f):h for f,h in checked.items() if f.name not in runtime}
 extra_runtime={k:v for k,v in runtime.items() if k not in {f.name for f in checked}}
 assert len(binding_map)==97 and len(runtime)==96
 receipt={'exact_native_sha256':pins['parking_structure_master.blend'],'exact_qa_sha256':pins['QA_INDEPENDENT.json'],'native_bound':binding_map,'runtime_bound':runtime,'native_stage_only':native_only,'runtime_missing_native':extra_runtime}
 (p/'QA_NATIVE_MAP_PATHS.json').write_text(json.dumps(receipt,indent=2))
 print('PARKING exact native path audit',len(binding_map),'runtime',len(runtime),'stage/native only',native_only)
"""
s=s.replace("'--execute-reviewed-exact-native-render'","'--execute-reviewed-native-path-audit'")
ast.parse(s)
if '--source-check' in sys.argv:print('Native map audit source AST valid')
else:exec(compile(s,str(f),'exec'),{'__file__':__file__,'__name__':'__main__'})


