"""Parking Structure R3 actual repair with faithful source alpha export only."""
import ast,hashlib,sys
from pathlib import Path
p=Path(__file__).resolve().parent
src=p/'repair_parking_r3_source.py';assert hashlib.sha256(src.read_bytes()).hexdigest()=='946bea1ab42563a7415b01eb3e9f612f39aa237cac8d6c12c5bf3c4ce7258382'
s=src.read_text(encoding='utf-8-sig')
key='# Export ONLY after actual preflight.'
assert s.count(key)==1
alpha="""
# Accurate source alpha: actual pinned 16-bit source masks are nonconstant. Raw glTF specifies
# MASK cutoff .5. FBX importer uses actual image Alpha output, so derive only two required
# RGBA mask sidecars (neutral RGB, binary source alpha), no copies of other maps.
import numpy as np
alpha_pins={'fern_02':'ea3c64284c7ebdeedf484d2d816eae92825ec526140c3bb83859ddc7a64001f9','weed_plant_02':'ceb47162756cba3d8306ce8aa7097f81786c9cd98785b7da5b191806a88ae44e'}
alpha_rows={};alpha_images={}
for a,h0 in alpha_pins.items():
 f=p.parents[2]/'interiors'/'raw'/a/'alpha.png';assert digest(f)==h0
 raw=next((p.parents[2]/'interiors'/'raw'/a).glob('*.gltf'));gl=json.loads(raw.read_text())
 assert len(gl['materials'])==1 and gl['materials'][0]['alphaMode']=='MASK' and gl['materials'][0]['alphaCutoff']==.5
 im=b.data.images.load(str(f),check_existing=True);im.colorspace_settings.name='Non-Color'
 w,h=im.size;assert (w,h)==(1024,1024)
 dat=np.empty(w*h*4,dtype=np.float32);im.pixels.foreach_get(dat);rgba=dat.reshape((-1,4));assert float(np.max(np.abs(rgba[:,0]-rgba[:,1])))<1e-7
 mask=(rgba[:,0]>=.5).astype(np.float32)
 assert 0<int(mask.sum())<w*h
 fn=a+'_source_alpha_mask_rgba.png';target=p/fn;assert not target.exists()
 out=b.data.images.new(a+'_source_alpha_mask',width=w,height=h,alpha=True,float_buffer=False);out.colorspace_settings.name='Non-Color'
 pixels=np.ones((w*h,4),dtype=np.float32);pixels[:,3]=mask;out.pixels.foreach_set(pixels.ravel())
 out.filepath_raw=str(target);out.file_format='PNG';out.alpha_mode='STRAIGHT';out.save();out.reload()
 check=np.empty(w*h*4,dtype=np.float32);out.pixels.foreach_get(check);assert np.max(np.abs(check.reshape((-1,4))[:,3]-mask))<1e-7
 alpha_rows[a]={'source':str(f.relative_to(p.parents[2])).replace(chr(92),'/'),'source_sha256':h0,'cutoff':.5,'file':fn,'sha256':digest(target),'opaque_pixels':int(mask.sum()),'transparent_pixels':int(w*h-mask.sum())}
 alpha_images[a]=out
done=set()
for d in m['donor_instances']:
 a=d['asset']
 for n in d['names']:
  for mat in obs[n].data.materials:
   if mat in done:continue
   done.add(mat);nt=mat.node_tree;bs=next(no for no in nt.nodes if no.type=='BSDF_PRINCIPLED');inp=bs.inputs['Alpha']
   for link in list(inp.links):nt.links.remove(link)
   if a in alpha_images:
    tex=nt.nodes.new('ShaderNodeTexImage');tex.image=alpha_images[a];nt.links.new(tex.outputs['Alpha'],inp)
   else:inp.default_value=1.0
m['source_alpha_receipt']=alpha_rows
print('PARKING actual source alpha proof',alpha_rows,flush=True)
"""
s=s.replace(key,alpha+key);ast.parse(s)
if '--source-check' in sys.argv:print('Parking original source pin and alpha wrapper AST valid')
else:
 assert '--execute-reviewed-r3' in sys.argv
 exec(compile(s,str(src),'exec'),{'__file__':__file__,'__name__':'__main__'})

