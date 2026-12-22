"""One bounded ordinary exporter correction: neutral NORMAL_MAP with zero strength and no image."""
import ast,hashlib,runpy,sys
from pathlib import Path
p=Path(__file__).resolve().parent
old=p/'build_signal_modular_exact.py'
assert hashlib.sha256(old.read_bytes()).hexdigest()=='7ac21c63300140f3645c610e891a72004b78f4f654c8d6ad5e64f4a2ec453a90'
assert hashlib.sha256((p/'QA_EXACT_FAIL.md').read_bytes()).hexdigest()=='679a9d9e650f0196988f9448eddce1684b66cffca84d5b7e46849e829fd8f522'
assert hashlib.sha256((p/'QA_NATIVE_PREFLIGHT.json').read_bytes()).hexdigest()=='209a2568080fbf015ed9ed7639d9a24691b2f390d11508ff3ecedfb1a18e8f29'
existing={
'concrete_albedo_768fbc2771.png':'768fbc2771b815615f13c3df378ae8caf6e6ccdef09fdd9f246ecba18d1d65c4',
'concrete_normal_gl_2b307c8c53.png':'2b307c8c53ba6cdc9140c1a9861fbf567919a13b39d1c8321babd07bbce6c377',
'concrete_roughness_762465add5.png':'762465add5d427903cf01dc46166af281ab6a084c12218614df4c83ec856d781',
'unmarked_painted_albedo_633dc40d95.png':'633dc40d95859ffa7bacac659a254dfcf11f646fcf7bc358d2d8b63ef27b73da',
'worn_painted_metalness_978c243fb8.png':'978c243fb80312efa49128581d6b9c1d58e565acc0c68f1cb4d7d2b379602a6a',
'worn_painted_normal_gl_84f95ceb49.png':'84f95ceb49ffc4cf737632255a96c4c0238f08327c5d27b46ccc970cd513e73f',
'worn_painted_roughness_703e2dc97c.png':'703e2dc97c7f99f7799a765fea4f980729c5513960e16b94fd21808d755bd9b0'}
assert set(x.name for x in (p/'textures').iterdir())==set(existing)
for n,h in existing.items():assert hashlib.sha256((p/'textures'/n).read_bytes()).hexdigest()==h,n
argv=sys.argv[:];sys.argv=[str(old),'--source-check'];s=runpy.run_path(str(old))['s'];sys.argv=argv
def patch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
patch("(p/'QA_NATIVE_PREFLIGHT.json').write_text","(p/'QA_NATIVE_PREFLIGHT_NEUTRAL_FIX.json').write_text")
patch("pack.mkdir(exist_ok=False)","pack.mkdir(exist_ok=True)")
patch("  shutil.copy2(f,target);assert sha(target)==h","  if target.exists():assert sha(target)==h;print('REUSED EXACT SIDECAR',target.name,flush=True)\n  else:shutil.copy2(f,target)\n  assert sha(target)==h")
patch("   assert node.type=='NORMAL_MAP';strength=float(node.inputs['Strength'].default_value);node=node.inputs['Color'].links[0].from_node",
"""   assert node.type=='NORMAL_MAP';strength=float(node.inputs['Strength'].default_value)
   color=node.inputs['Color']
   if not color.is_linked:
    neutral=list(color.default_value)
    assert abs(strength)<1e-8 and len(neutral)==4 and max(abs(a-b) for a,b in zip(neutral,[.5,.5,1.,1.]))<1e-7,(mat.name,strength,neutral)
    # Exact source zero strength and neutral constant means no tangent normal perturbation.
    # Preserve scalar/default normal, not a fabricated flat texture or source-map waiver.
    for l in list(socket.links):nt.links.remove(l)
    row[key]={'constant':list(socket.default_value),'source_zero_strength_unlinked_normal':{'strength':strength,'color':neutral}}
    print('ACTUAL ZERO STRENGTH NEUTRAL NORMAL',mat.name,neutral,flush=True)
    continue
   node=color.links[0].from_node""")
ast.parse(s)
if '--source-check' in sys.argv:print('Neutral normal-only pack fix AST, exact failed source/receipt and seven partial sidecars all pinned')
else:
 assert '--execute-reviewed-exact-export-neutral-fix' in sys.argv
 exec(compile(s,str(old),'exec'),{'__file__':__file__,'__name__':'__main__'})

