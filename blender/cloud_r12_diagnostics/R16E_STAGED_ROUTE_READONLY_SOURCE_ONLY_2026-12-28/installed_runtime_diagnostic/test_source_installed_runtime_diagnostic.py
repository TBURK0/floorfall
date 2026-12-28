"""Reproducible diagnostic source-only checks; no Blender imports, actual receipts or disk writes.
Fixtures fill expected schema solely from source plans, never used as real evidence.
"""
import argparse, ast, collections, copy, hashlib, io, json, math, zipfile
from pathlib import Path
p=argparse.ArgumentParser()
for n in ('source-zip','geometry-zip','staged-driver','validator','diagnostic-plan'):p.add_argument('--'+n,required=True)
a=p.parse_args()
def digest(b):return hashlib.sha256(b).hexdigest()
def archive(path,exact):
 b=Path(path).read_bytes();assert digest(b)==exact
 z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip()is None
 return z
z=archive(a.source_zip,'b07ab2d17e71a5b587f4afbcd4aa6fbe0a6ff6494bf1f4753426f5a39c651bb5')
gz=archive(a.geometry_zip,'02cf71947d3df9103f0765823310191285a67b6703a141f2530c8d160333ac79')
old=z.read('route_probe.py');s=Path(a.staged_driver).read_bytes();v=Path(a.validator).read_bytes()
planbytes=Path(a.diagnostic_plan).read_bytes();assert digest(planbytes)=='97026b011f666e38477bde80d2432bf2a698cecf9710118bb33836366126c0bd'
plan=json.loads(planbytes);assert len(plan['pins'])==21 and plan['runtime_identity']=='INSTALLED_4_3_2_DISTRIBUTION_DIAGNOSTIC_NOT_EXACT_OFFICIAL' and plan['blender']=='/usr/bin/blender' and plan['blender_sha256']=='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
for n,h in plan['pins'].items():
 q=Path(n);assert q.is_file()and not q.is_symlink()and q.resolve(strict=True)==q and digest(q.read_bytes())==h,n
base=json.loads(z.read('EXACT_CURRENT_ROUTE_PROBE_PLAN.json'));assert all(plan['pins'][n]==h for n,h in base['pins'].items()if n!=base['blender'])
assert plan['official_runtime_sha256']==base['blender_sha256'] and plan['official_runtime_sha256']!=plan['blender_sha256']
assert digest(s)=='2c43923374fb3dfc5013818893d3e35f252f1d3109b46184d171edacbccc2898' and digest(v)=='3dc98798265e0392cd4e1831a7dcb28741ec0a2819b7f018feacd5238d3bbcaf'
print('DIAGNOSTIC_SOURCE_ALL21_PINS_CURRENTLY_EXACT_NO_BLENDER_LAUNCH')
assert digest(old)=='55743dc01d6fd884f1bdbf9727358db934590699499bbaab891c9ceab5d4d6af'
assert digest(z.read('EXACT_CURRENT_ROUTE_PROBE_PLAN.json'))=='92be6d293d930c663781cd0df8b20a24290be4d6f54cfa81d748d8f70aa4d1b2'
for tag,source in [('old',old),('staged',s),('validator',v)]:
 compile(source,'<source-'+tag+'>','exec')
 print('SOURCE_SYNTAX',tag,len(source),digest(source))
def needs(x):
 return collections.Counter(ast.dump(n,include_attributes=False)for n in ast.walk(ast.parse(x))if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=='need')
missing=needs(old)-needs(s)
assert sum(missing.values())==4 and all(any(n in k for n in ('exact dynamic plan','source plan','exact native current model CPU2','no model edit'))for k in missing),missing
for forbidden in (b'save_as_mainfile',b'render.render',b'bpy.ops',b'bpy.data.objects.new',b'bpy.data.materials.new'):
 assert forbidden not in s
print('SOURCE_ONLY_AST_CHECK_PASS',sum(needs(old).values()),sum(needs(s).values()))
expected=[
 (gz,'R16E_GEOMETRY_SOURCE_PLAN.json','f719711abaf1e4f7fa5d022bde2953b444d0630e3b396fb822651351ed6b27a4'),
 (z,'FRESH_MEASURED_ROUTE_JOINT_PLAN.json','f8760126757cb5560b6c875f5e5f877c5fb7b1b5b457bd646410a6da3f70030c'),
 (gz,'R16E_BOUNDED_SOURCE_OPTICS_NOT_RENDER.json','b26460a08766059edc482d98ddea77d7526898614c92032585fb7347c94b0643')]
data=[]
for arc,name,h in expected:
 b=arc.read(name);assert digest(b)==h,name;data.append(json.loads(b))
g,j,o=data
ns={'__name__':'source_fixture'}
exec(compile(v,'<validator>','exec'),ns)
# SYNTHETIC structure fixture derived from source; no Blender execution or actual records.
inv={'actual_current_incumbent_6082_VFU_AABBs_exact':True,'all_source_new_positive_AABB_overlap_zero':True,'actual_incumbent_count':6082,'candidate_part_count':31,'candidate_triangle_count':380}
routes=[]
for q in g['fresh_local_corridor_volumes']+j['joints']:
 n=q['name']; l,h=q['bounds']; grade=q['grade_m']; axis=q.get('long_axis',0 if n=='fresh_W_close_entry'else 1)
 names=q.get('sources',[q['source_floor']]if 'source_floor'in q else [])
 allowed=set(q['support_owners'])if 'support_owners'in q else {x for x in names if x in ('R6_ground_west_walk','R6_ground_west_receiver_foundation')or x==q.get('source_floor')}
 owner=sorted(allowed)[0]
 count=9*max(2,math.ceil((h[axis]-l[axis])/.15)+1)
 routes.append({'name':n,'bounds':q['bounds'],'actual_native_body_rays':135,'actual_native_grade_and_headroom_samples':count,'actual_grade_owners':{owner:count},'actual_minimum_checked_headroom_m':h[2]-grade,'candidate_source_body_grade_headroom_rays_clear':True,'first_witness':[{'actual_owner':owner,'actual_point':[l[0],l[1],grade],'grade_query':[l[0],l[1],grade+.055],'actual_normal':[0,0,1],'actual_face':0}]})
contacts=[]
for n, rows in g['actual_native_receiver_triangle_opposed_seats'].items():
 for x in rows:
  m=x['root']
  contacts.append({'candidate':n,'root':m,'root_actual_native':m not in g['parts'],'patches':[{'candidate_face':w['new_face'],'root_face':w['root_face'],'candidate_point':w['center_world'],'root_point':w['center_world'],'root_normal':[-t for t in w['opposed_normal']],'source_patch_area_m2':w['patch_m2']}for w in x['patches']]})
optics={}
for view, plan in o['rows'].items():
 rows=plan['witness_rows']
 optics[view]=[{'pixel':w['pixel'],'old_native_owner':w['actual_old_owner'],'candidate_source_owner':w['proposed_nearer_source_owner'],'actual_old_point':w['actual_old_point'],'candidate_source_point':w['source_point']}for w in rows]
rec={'inventory':inv,'routes':{'actual_fresh_routes_and_joints':routes},'contacts':{'actual_native_and_source_component_contact_witnesses':contacts},'optics':{'actual_native_old_and_source_candidate_optical_subset':optics}}
fn=ns['verify_evidence']
print('SYNTHETIC_SCHEMA_POSITIVE',fn(rec,g,j,o))
assert fn(rec,g,j,o)['opposed_contact_pairs']==33
for typ, mutate in [
 ('inventory',lambda r:r['inventory'].update(actual_incumbent_count=6081)),
 ('route_count',lambda r:r['routes']['actual_fresh_routes_and_joints'].pop()),
 ('route_owner',lambda r:r['routes']['actual_fresh_routes_and_joints'][0]['actual_grade_owners'].update(WRONG=1)),
 ('contact_face',lambda r:r['contacts']['actual_native_and_source_component_contact_witnesses'][0]['patches'][0].update(candidate_face=-1)),
 ('optical_missing',lambda r:r['optics']['actual_native_old_and_source_candidate_optical_subset']['STREET_EYE'].pop()),
 ('optical_wrong_owner',lambda r:r['optics']['actual_native_old_and_source_candidate_optical_subset']['CANYON_STREET'][0].update(old_native_owner='WRONG')),
 ]:
  q=copy.deepcopy(rec);mutate(q)
  try: fn(q,g,j,o)
  except ValueError:print('SYNTHETIC_NEGATIVE_REJECT',typ)
  else:raise AssertionError('missed negative '+typ)
print('SOURCE_ONLY_SYNTHETIC_SCHEMA_CHECK_PASS')

# Pure in-memory mocked hash-chain controls; these are not native receipts.
class MockPath:
 def __init__(self,n,text=''):self.name=n;self.text=text
 def read_text(self):return self.text
driver='A'*64
files={};data={};digest={};stages=[];chain=[]
for i,phase in enumerate(ns['PHASES'],1):
 r='r'+str(i);n='n'+str(i);rh=str(i)*64;nh='9'*64
 files[r]=MockPath(ns['receipt_name'](phase));files[n]=MockPath('natural_exit.txt','0\n');digest[rh]=rh
 data[r]={'state':ns['STATE'],'phase':phase,'source_plan_sha256':ns['PLAN_SHA'],'staged_driver_sha256':driver,'exact_input_current_model_sha256':ns['MODEL_SHA'],'prior_chain':copy.deepcopy(chain),'candidate_native_installed':False,'historical_route_recertification':False,'no_save_render_edit':True,'runtime_sha256':ns['RUNTIME_SHA'],'runtime_identity':ns['RUNTIME_ID'],'official_runtime_recertified':False,'base_official_plan_sha256':ns['BASE_PLAN_SHA'],'evidence':{'mock':True}}
 stages.append((r,rh,n));chain.append({'phase':phase,'receipt_sha256':rh,'natural_sha256':nh})
def exact(p,h=None):
 if h is not None and h!=stages[int(p[1:])-1][1]:raise ValueError('mock hash mismatch')
 return files[p]
def read(p):
 return data[next(k for k,v in files.items()if v is p)]
ns['exact_file']=exact;ns['read']=read;ns['sha']=lambda p:'9'*64
assert ns['verify_chain'](stages,driver)[1]==chain
for name,mutate in [('wrong_chain',lambda: data['r3'].update(prior_chain=[])),('wrong_state',lambda:data['r4'].update(state='FAIL')),('wrong_model',lambda:data['r2'].update(exact_input_current_model_sha256='DIFFERENT')),('natural_one',lambda:setattr(files['n2'],'text','1\n')),('wrong_runtime',lambda:data['r2'].update(runtime_sha256='WRONG')),('official_claim',lambda:data['r4'].update(official_runtime_recertified=True))]:
 keep=copy.deepcopy(data);texts={k:v.text for k,v in files.items()}
 mutate()
 try:ns['verify_chain'](stages,driver)
 except ValueError:print('MOCK_CHAIN_NEGATIVE_REJECT',name)
 else:raise AssertionError(name)
 data=keep
 for k,x in texts.items():files[k].text=x
print('SOURCE_ONLY_MOCK_CHAIN_CHECK_PASS')
