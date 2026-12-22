"""Independent strict original Parking R3 validator, additional actual alpha channel check."""
import ast,hashlib,sys
from pathlib import Path
p=Path(__file__).resolve().parent
src=p/'validate_parking_r3.py';assert hashlib.sha256(src.read_bytes()).hexdigest()=='6922486513cdb033d87a0c9f8dec177817e484d7eb26c1ee6a55e78dee06623f'
s=src.read_text(encoding='utf-8-sig')
needle="exec(compile(s,str(source),'exec'),{'__file__':__file__})"
assert s.count(needle)==1
extra="""
# Original path rule retained except the two explicit, actual pinned source alpha derivatives.
s=s.replace("assert target==(p.parent/'candidate_underpass_terrace_r2_exact'/fn).resolve(),(mat.name,fn,target)", "expected=(p/fn).resolve() if fn in {v['file'] for v in m['source_alpha_receipt'].values()} else (p.parent/'candidate_underpass_terrace_r2_exact'/fn).resolve();assert target==expected,(mat.name,fn,target)")
marker='missing_maps.extend(channel_fail)'
alpha_check='''import numpy as np
alpha_rows=m['source_alpha_receipt'];assert set(alpha_rows)=={'fern_02','weed_plant_02'}
alpha_verified={}
for a,row in alpha_rows.items():
 original=p.parents[2]/row['source'];assert hashlib.sha256(original.read_bytes()).hexdigest()==row['source_sha256']
 derived=p/row['file'];assert hashlib.sha256(derived.read_bytes()).hexdigest()==row['sha256']
 source_im=b.data.images.load(str(original),check_existing=True);source_im.colorspace_settings.name='Non-Color';srcpix=np.empty(1024*1024*4,dtype=np.float32);source_im.pixels.foreach_get(srcpix)
 expected=(srcpix.reshape((-1,4))[:,0]>=row['cutoff']).astype(np.float32)
 assert int(expected.sum())==row['opaque_pixels'] and 0<int(expected.sum())<1024*1024
 alpha_verified[a]=expected
for d in m['donor_instances']:
 a=d['asset']
 for n in d['names']:
  for mat in objects[n].data.materials:
   bs=next((o for o in mat.node_tree.nodes if o.type=='BSDF_PRINCIPLED'),None)
   if not bs:continue
   inp=bs.inputs['Alpha']
   if a not in alpha_rows:
    if inp.is_linked or abs(inp.default_value-1.)>1e-6:channel_fail.append((n,mat.name,'Alpha not opaque'))
    continue
   if len(inp.links)!=1:channel_fail.append((n,mat.name,'Alpha link missing'));continue
   li=inp.links[0];no=li.from_node;row=alpha_rows[a]
   if no.type!='TEX_IMAGE' or no.image is None or li.from_socket.name!='Alpha' or Path(b.path.abspath(no.image.filepath)).resolve()!=(p/row['file']).resolve() or no.image.colorspace_settings.name!='Non-Color':
    channel_fail.append((n,mat.name,'Alpha actual image/role/path/colorspace mismatch'));continue
   pix=np.empty(1024*1024*4,dtype=np.float32);no.image.pixels.foreach_get(pix)
   if np.max(np.abs(pix.reshape((-1,4))[:,3]-alpha_verified[a]))>1e-7:channel_fail.append((n,mat.name,'Alpha actual source mask mismatch'))
'''
assert s.count(marker)==1 and 'expected=(p/fn)' in s
s=s.replace(marker,alpha_check+marker)
exec(compile(s,str(source),'exec'),{'__file__':__file__})
"""
s=s.replace(needle,extra);ast.parse(s)
if '--source-check' in sys.argv:print('Parking original independent source pin and alpha validator AST valid')
else:
 assert '--execute-reviewed-r3' in sys.argv
 exec(compile(s,str(src),'exec'),{'__file__':__file__})

