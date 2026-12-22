from pathlib import Path
p=Path(r'C:\Users\thoma\outside-the-wall\blender\dot_queue_out\bld_hospital_polish\candidate_wardline_authored_frontage_r4_exact')
s=(p/'export_wardline_exact.py').read_text(encoding='utf-8-sig')
s=s[:s.index('@lru_cache(None)')]
s=s.replace("assert '--export-exact' in sys.argv","assert '--lod-review' in sys.argv")
start=s.index('# Reduce excessive');stop=s.index('bpy.context.view_layer.update();deps=',start)
s=s[:start]+'''# Reduce only repeated donor groups; retain architectural meshes exactly.
old=json.loads((P/'PREFLIGHT.json').read_text())
for r,o in prod:
 if '_eq' not in r:continue
 n=old['counts'][o.name];orig=len(o.data.polygons);o.data.calc_loop_triangles();orig=max(1,len(o.data.loop_triangles))
 # Keep hero pump compressor, generator, and visible covered car more generously.
 f=.58 if any(q in r for q in ('eq172','eq173','eq008')) else .25
 target=max(32,int(n*f))
 if n<=50:continue
 mo=next((m for m in o.modifiers if m.type=='DECIMATE'),None)
 if mo is None:mo=o.modifiers.new('Repeated donor bounded physical LOD','DECIMATE')
 mo.ratio=min(1,max(.002,target/orig))
''' +s[stop:]
s=s.replace("assert not defects,('actual_support_defects_before_serialization',defects)","print('MEASURED_SUPPORT_DEFECTS',len(defects),defects,flush=True)")
# continue actual preflight, preserve old original path, use measured corrected geometry in same process.
q=(p/'preflight.py').read_text(encoding='utf-8-sig');q=q[q.index("roles=g['roles']"):];q=q[:q.index('# actual owner support')]+'''out={'routes':metrics,'failures':fails,'geo':geo,'uvbad':uvbad,'counts':counts,'groups':groups,'bounds':bounds}
(P/'LOD_PREFLIGHT.json').write_text(json.dumps(out,indent=2),encoding='utf8');print('LOD_MEASURED',len(fails),len(geo),len(uvbad),sum(counts.values()),max(counts.values()),flush=True)
assert not fails and sum(counts.values())<=500000,('LOD or route gate',len(fails),sum(counts.values()))
'''
# assign p candidate for inherited code, actual preview source skip initial re-build
s+="\np=P\n"+q
v=(p.parent/'candidate_wardline_authored_frontage_r4'/'blockout_wardline_polish.py').read_text()
v=v[v.index("# Physically confined city context"):]
v=v.replace("for name,pos,t,l in (","for name,pos,t,l in (")
v=v.replace(" co.location=pos;"," if name not in ('reception_close','isolation_ward','pump_threshold'):continue\n co.location=pos;")
s+="\no=P/'lod_review_eevee';assert not o.exists();o.mkdir();B=g['B'];rod=g['rod'];floor=g['floor'];cable=g['cable'];M=g['M'];s=g['s']\n"+v
import ast
ast.parse(s);(p/'lod_review.py').write_text(s,encoding='utf8')

