from pathlib import Path
p=Path(r'C:\Users\thoma\outside-the-wall\blender\dot_queue_out\bld_hospital_polish\candidate_wardline_authored_frontage_r4_exact')
src=Path(r'C:\Users\thoma\outside-the-wall\blender\dot_queue_out\bld_plaza\candidate_sump_exchange_r2_exact\export_sump_exchange_fix_arm.py').read_text()
part=src[src.index('prod_mats='):src.index('# Local paths and exact pinned file pair')]
part=part.replace("source_pins=json.loads((P/'SOURCE_PINS.json').read_bytes());","")
part=part.replace("nm='sump_'","nm='ward_'")
part=part.replace("def H(p):","def H(p):")
part=part.replace("  elif old.type=='MIX' or old.type=='GROUP':\n   raise RuntimeError(('unsupported actual production material branch',mat.name,sock,old.type))",'''  elif old.type=='MIX' and mat.name=='old_bed_frame' and sock=='Base Color':
   assert old.blend_type=='MULTIPLY' and old.data_type=='RGBA'
   active=[i for i in old.inputs if i.enabled and i.is_linked];tx=[i.links[0].from_node for i in active if i.links[0].from_node.type=='TEX_IMAGE'];vc=[i.links[0].from_node for i in active if i.links[0].from_node.type=='VERTEX_COLOR'];assert len(tx)==len(vc)==1
   vals=[]
   for r,o in prod:
    if mat not in list(o.data.materials):continue
    attr=o.data.color_attributes.get(vc[0].layer_name) or o.data.color_attributes.active_color;assert attr is not None,(o.name,vc[0].layer_name)
    vals.extend(tuple(d.color)[:3] for d in attr.data)
   arr=np.array(vals);assert len(arr) and np.max(np.ptp(arr,axis=0))<1e-5,('nonuniform genuine vertex-color requires bake; stop',np.min(arr,axis=0),np.max(arr,axis=0))
   factor=float(old.inputs[0].default_value);di=derivative(tx[0].image,mat.name+'_'+sock,'multiply',list((1-factor)+factor*arr[0]))
  elif old.type=='MIX' or old.type=='GROUP':
   raise RuntimeError(('unsupported actual production material branch',mat.name,sock,old.type))''')
part=part.replace("ob.name='E%05d_%s'%(i,old[:47])","ob.name=old if old.startswith(('Lantern_','Blade_','Sign_')) else 'E%05d_%s'%(i,old[:47])")
with (p/'export_wardline_exact.py').open('a',encoding='utf8') as f:f.write('\\n'+part)

