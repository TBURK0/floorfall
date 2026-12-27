"""Only new Gateway material graphs, exact existing raw map byte identities; actual source local weather attributes."""
import bpy,numpy as np,math
def make_material(fam,role,plan,look):
 q=plan['roles'][role];m=bpy.data.materials.new('GatewayR4Mat_'+fam+'__'+role);m.use_nodes=True;t=m.node_tree;n=t.nodes;l=t.links;n.clear()
 def node(k,name):
  v=n.new(k);v.name=name;v.label=name;return v
 def inp(a,v):
  if hasattr(v,'node'):l.new(v,a)
  else:a.default_value=v
 def mathn(name,op,a,b=None):
  x=node('ShaderNodeMath',name);x.operation=op;inp(x.inputs[0],a)
  if b is not None:inp(x.inputs[1],b)
  return x.outputs[0]
 def mix(name,w,a,b):
  x=node('ShaderNodeMixRGB',name);x.blend_type='MIX'
  for z,v in zip(x.inputs,[w,a,b]):inp(z,v)
  return x.outputs[0]
 def sep(name,a):
  x=node('ShaderNodeSeparateXYZ',name);inp(x.inputs[0],a);return x.outputs
 def scale(name,a,v):
  x=node('ShaderNodeMixRGB',name);x.blend_type='MULTIPLY';inp(x.inputs[0],1.);inp(x.inputs[1],a);inp(x.inputs[2],(*v,1));return x.outputs[0]
 def signal_clamp(name,a):return mathn(name+'_hi','MINIMUM',mathn(name+'_lo','MAXIMUM',a,0),1)
 out=node('ShaderNodeOutputMaterial','Output');b=node('ShaderNodeBsdfPrincipled','Opaque surface');l.new(b.outputs['BSDF'],out.inputs['Surface'])
 if role=='glow_a':
  b.inputs['Base Color'].default_value=q['base_tint'];b.inputs['Roughness'].default_value=q['roughness_target'];b.inputs['Metallic'].default_value=0;b.inputs['Emission Color'].default_value=q['emission_color'];b.inputs['Emission Strength'].default_value=q['emission_strength'];return m
 mul=np.asarray(plan['building_role_tint_multipliers'].get(fam,[1,1,1]));tint=np.clip(np.asarray(q['base_tint'])*mul,0,1)
 uv=node('ShaderNodeUVMap','Exact ScanMetricPBR');uv.uv_map='ScanMetricPBR';tex={}
 for k,v in plan['raw_families'][q['raw_family']].items():
  im=look[(v['sha256'],'sRGB'if k=='diff'else'Non-Color')];assert tuple(im.size)==(2048,2048);x=node('ShaderNodeTexImage','Exact CC0 '+k);x.image=im;x.extension='REPEAT';l.new(uv.outputs['UV'],x.inputs['Vector']);tex[k]=x
 # Use tinted scan detail, blend controlled original role hue; no bleach via raw scan.
 detail=scale('Tinted scan response',tex['diff'].outputs['Color'],tuple(np.minimum(tint*2.0,1)))
 color=mix('Role-specific calibrated cast/metal',q['scan_mix'],(*tint,1),detail)
 rough=mathn('Bounded raw roughness','MULTIPLY_ADD',tex['rough'].outputs['Color'],.30);rough.node.inputs[2].default_value=q['roughness_target']*.70
 nm=node('ShaderNodeNormalMap','Exact tangent normal');nm.uv_map='ScanMetricPBR';nm.inputs['Strength'].default_value=q['normal_strength'];l.new(tex['nor_gl'].outputs['Color'],nm.inputs['Color']);l.new(nm.outputs['Normal'],b.inputs['Normal'])
 b.inputs['Metallic'].default_value=q['metallic']
 if 'metal' in tex:
  rawmetal=mathn('Bounded scan metal','MULTIPLY_ADD',tex['metal'].outputs['Color'],.20);rawmetal.node.inputs[2].default_value=float(q['metallic']*.80);l.new(rawmetal,b.inputs['Metallic'])
 # New actual component physical bounds are stored as exact corner-domain attributes. No old material edits.
 ge=node('ShaderNodeNewGeometry','World position and true normal');pos=sep('World xyz',ge.outputs['Position']);nr=sep('True surface normal',ge.outputs['True Normal'])
 def attr(name):
  a=node('ShaderNodeAttribute',name);a.attribute_name=name;return sep(name+' xyz',a.outputs['Vector'])
 lo=attr('GatewayComponentMin');hi=attr('GatewayComponentMax')
 top=mathn('Distance below component top','SUBTRACT',hi['Z'],pos['Z'])
 edgeX=mathn('Distance x edge','MINIMUM',mathn('Left edge','SUBTRACT',pos['X'],lo['X']),mathn('Right edge','SUBTRACT',hi['X'],pos['X']))
 edgeY=mathn('Distance y edge','MINIMUM',mathn('South edge','SUBTRACT',pos['Y'],lo['Y']),mathn('North edge','SUBTRACT',hi['Y'],pos['Y']))
 edge=mathn('Nearest horizontal edge','MINIMUM',edgeX,edgeY)
 if role=='asphalt':
  # Physical damp shoulders 0.04–0.32m within exact road bounds and true upper normal, not entire ground.
  up=mathn('True up normal','GREATER_THAN',nr['Z'],.995)
  e=signal_clamp('Shoulder falloff',mathn('Shoulder scale','MULTIPLY',mathn('Shoulder inward','SUBTRACT',.32,edge),3.125))
  along=mathn('Drain variation','SINE',mathn('World curb run','MULTIPLY',mathn('Diagonal world coordinate','ADD',pos['X'],pos['Y']),1.6))
  f=mathn('Broken damp intervals','MULTIPLY_ADD',along,.33);f.node.inputs[2].default_value=.67
  w=mathn('Exact road shoulder wet weight','MULTIPLY',up,mathn('Shoulder irregular','MULTIPLY',e,f))
  color=mix('Damp shoulder darker',w,color,scale('Damp target',color,(.70,.74,.70)))
  rough=mathn('Damp roughness decrement','SUBTRACT',rough,mathn('Wet maximum roughness decrease','MULTIPLY',w,.16))
 elif role in ('cast_column','cast_beam','cast_slab','cast_field','cast_base','cast_sill','metal_panel','sheet_worn','sheet_rust','rust_frame','dark_steel','steel_dark','tank_steel','sign_base'):
  vertical=mathn('Vertical face only','LESS_THAN',mathn('Abs true normal Z','ABSOLUTE',nr['Z']),.25)
  drop=signal_clamp('Below seam falloff',mathn('Runoff scale','MULTIPLY',mathn('Runoff height limit','SUBTRACT',1.25,top),.8))
  hx=mathn('Horizontal world coordinate','ADD',pos['X'],pos['Y']);stripe=mathn('Directional narrow streak','SINE',mathn('Physical streak spacing','MULTIPLY',hx,33.))
  stripe=signal_clamp('Narrow wet stain',mathn('Streak width','MULTIPLY',mathn('Streak threshold','SUBTRACT',stripe,.55),2.3))
  w=mathn('Qualified seam runoff','MULTIPLY',vertical,mathn('Streak taper','MULTIPLY',stripe,drop))
  if q['raw_family']=='metal':
   color=mix('Causal oxidation on degraded metal',w,color,scale('Localized oxide target',color,(.70,.59,.47)))
  else:color=mix('Localized mineral runoff',w,color,scale('Bounded soot runoff target',color,(.77,.78,.77)))
  rough=mathn('Local seam roughness increase','ADD',rough,mathn('Roughness rise max .12','MULTIPLY',w,.12))
 l.new(color,b.inputs['Base Color']);l.new(signal_clamp('Final bounded roughness',rough),b.inputs['Roughness']);assert b.inputs['Emission Strength'].default_value==0
 return m

def component_attributes(mesh,range_rows,parts,faces):
 # 2 attributes, each loop repeats exact component bounds, derived solely from sealed source and exact raw geometry.
 expected={}
 for n,ind in [('GatewayComponentMin',0),('GatewayComponentMax',1)]:
  a=mesh.attributes.new(n,'FLOAT_VECTOR','CORNER');v=np.empty((len(mesh.loops),3),dtype='<f4')
  for z in range_rows:
   a0=z['triangle_first']*3;a1=(z['triangle_first']+z['triangle_count'])*3;v[a0:a1]=np.array(parts[z['source_name']]['bounds'][ind],dtype='<f4')
  a.data.foreach_set('vector',v.ravel());got=np.empty_like(v);a.data.foreach_get('vector',got.ravel());assert np.array_equal(got,v)
  expected[n]=v
 return expected
