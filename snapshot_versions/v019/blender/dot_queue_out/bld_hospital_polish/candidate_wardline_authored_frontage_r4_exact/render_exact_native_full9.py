import ast,bpy,hashlib,json,math,shutil,sys
from pathlib import Path
from mathutils import Vector,Matrix
assert '--hospital-exact-native-review' in sys.argv
P=Path(__file__).resolve().parent;SRC=P.parent/'candidate_wardline_authored_frontage_r4'
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pins={
 'wardline_polish_native.blend':'4affcf79360d98a1292efd102ccebf996ccca87c72399fcd548137c8c2c0fcc3',
 'wardline_polish_shell.fbx':'8ecc9222353ad1b76fae7ac10764239791ec50e6f36e525307498e8a8baaac23',
 'wardline_polish_interior.fbx':'476efc1781a837ccc43db1508fee3d776417c342734635659315f8b978b39525',
 'manifest.json':'d1b50d81a360571f90f2730fbc59f079cdc76552f18eeeae9ed7ac24c263df6e',
 'REIMPORT_QA_NORMALIZED.json':'1e21d7c2a983d3c3310374402a497301ff1af1de74ed733d8bb56c1fbea7edc4',
 'zero_face_review.py':'2f739c6f1831a8585df72873c0bf937376a99f01b5783fc91792d5f68973b892',
 '../candidate_wardline_authored_frontage_r4/build_wardline_polish.py':'12308fd9c39ee008a8e742655f4e6cd53eb76fbbeeebafd2463c3c6587990775'
}
assert all(H(P/k)==v for k,v in pins.items())
assert shutil.disk_usage(P).free>12*2**30
m=json.loads((P/'manifest.json').read_text());q=json.loads((P/'REIMPORT_QA_NORMALIZED.json').read_text())
assert q['status']=='PASS' and not q['failures']
for name in m['production_bound_files']:
 rec=m['source_texture_records'][name];f=P/name;assert f.stat().st_size==rec['bytes'] and H(f)==rec['sha256']
o=P/'exact_native_full9_1920';assert not o.exists();o.mkdir()
bpy.ops.wm.open_mainfile(filepath=str(P/'wardline_polish_native.blend'))
s=bpy.context.scene
orig={ob.name:ob for ob in s.objects if ob.type=='MESH' and 'ff_name' in ob}
assert len(orig)==m['mesh_audit'].__len__()==1817
assert all(k in orig and orig[k].data is not None for k in m['mesh_audit'])
for ob in orig.values(): ob.data.calc_loop_triangles()
assert sum(len(ob.data.loop_triangles) for ob in orig.values())==456350
# Isolated stage uses exact unchanged native object materials, plus original context helper code only.
roles={};M={k:bpy.data.materials[k] for k in ('Cement005','Cement007','SootCement','FadedOlivePanel','DeadHospitalGlass','Steel','Panel','FadedRedBrown','MedicalMark','Dark','WetAsphalt')};M['Ribbed']=bpy.data.materials.get('Ribbed.001') or bpy.data.materials['Ribbed.002']
spec={k:(None,None,v) for k,v in {'Cement005':2.6,'Cement007':2.0,'SootCement':2.0,'FadedOlivePanel':2.4,'Steel':2,'Panel':2.4,'WetAsphalt':3,'Ribbed':2}.items()}
a=ast.parse((SRC/'build_wardline_polish.py').read_text(encoding='utf8'))
helpers=[n for n in a.body if isinstance(n,ast.FunctionDef) and n.name in ('mesh','B','rod','floor')]
assert len(helpers)==4
exec(compile(ast.Module(body=helpers,type_ignores=[]),str(SRC/'build_wardline_polish.py'),'exec'))
tail=(P/'zero_face_review.py').read_text(encoding='utf8').split('# Physically confined city context outside exact original plot.',1)[1]
tail='# Physically confined city context outside exact original plot.'+tail
tail=tail.replace("s.render.resolution_x=640;s.render.resolution_y=360","s.render.resolution_x=1920;s.render.resolution_y=1080")
tail=tail.replace("g['old_manifest']['lights']+g['lights']","m['base_lights']+m['additional_lights']")
tail=tail.replace(" if name not in ('reception_close','isolation_ward','pump_threshold'):continue\n","")
assert 'resolution_x=1920' in tail and "g['" not in tail and 'if name not in' not in tail
exec(compile(tail,str(P/'zero_face_review.py')+' [context tail only]','exec'))
assert all(H(P/k)==v for k,v in pins.items())
for name in m['production_bound_files']:
 rec=m['source_texture_records'][name];assert H(P/name)==rec['sha256']
files={p.name:{'sha256':H(p),'bytes':p.stat().st_size} for p in sorted(o.glob('*.png'))}
assert len(files)==9
(o/'RENDER_RECEIPT.json').write_text(json.dumps({'status':'actual native render complete; art review pending','pins':pins,'sidecar_count':len(m['production_bound_files']),'geometry_meshes':len(orig),'triangles':456350,'render_size':[1920,1080],'review_only_context_meshes':len(roles['review']),'context_material_ribbed':M['Ribbed'].name,'images':files},indent=2),encoding='utf8')
print('HOSPITAL_FULL9_EXACT',len(files),flush=True)

