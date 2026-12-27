"""Only explicit new Gateway component-facing material clones; no original graph mutation or geometry."""
import bpy,json,hashlib,numpy as np
from r4_material_install import Graph,verify_declared_graph
from rna_signatures import graph_snapshot,stable_value
from terminal_replacement_proof import endpoints as prove_terminal_replacement

def need(a,m):
 if not a:raise RuntimeError(str(m))
class NewGraph(Graph):
 def node(self,kind,name,**props):
  name='GWFrontR4_'+name;need(self.nodes.get(name)is None,'node collision '+name);n=self.nodes.new(kind);n.name=name;n.label=name;n.select=False
  for k,v in props.items():setattr(n,k,v)
  self.created[name]={'kind':kind,'properties':props};return n
 def setting(self,n,sock,val):
  sock.default_value=val;actual=stable_value(sock.default_value);wanted=stable_value(val)
  want=np.asarray(wanted,dtype='<f4').astype(float).tolist() if isinstance(wanted,list) else float(np.float32(wanted)) if type(wanted)is float else wanted
  need(actual==want,('actual F32 socket exact',n.name,sock.identifier,actual,want));self.settings.append({'node':n.name,'socket':sock.identifier,'value':actual})

def parameters(r):
 d={k:r[k] for k in ('family','old_role','base_preweather_gain','rough_add','exact_raw_material_family','preserve_normal_strength','zones')}
 if r['zones']:d.update({'bounds':r['bounds'],'front_plane_y':r['front_plane_y']})
 return d
def recipe_key(row):return hashlib.sha256(json.dumps(parameters(row),sort_keys=True,separators=(',',':')).encode()).hexdigest()[:16]
def clone_name(row):return 'GWFrontR4_'+row['family']+'_'+row['old_role']+'_'+recipe_key(row)
def build_clone(old,row):
 name=clone_name(row);need(bpy.data.materials.get(name)is None,'clone exists');orig=graph_snapshot(old);m=old.copy();m.name=name;need(graph_snapshot(m)==orig,'initial copy graph exact');b=NewGraph(m);bs=b.nodes['Opaque surface'];c=bs.inputs['Base Color'];r=bs.inputs['Roughness'];need(bs.bl_idname=='ShaderNodeBsdfPrincipled' and len(c.links)==len(r.links)==1 and bs.inputs['Emission Strength'].default_value==0,'exact opaque source C/R no emission');C0=c.links[0].from_socket;R0=r.links[0].from_socket;p=parameters(row);role=p['old_role'];weather=role!='recess_dark'
 expected_source=['Causal oxidation on degraded metal' if p['exact_raw_material_family']=='metal' else 'Localized mineral runoff','Final bounded roughness_hi'] if weather else ['Role-specific calibrated cast/metal','Final bounded roughness_hi'];need([C0.node.name,R0.node.name]==expected_source,'exact existing role terminal branches');need(b.nodes['Role-specific calibrated cast/metal'].bl_idname=='ShaderNodeMixRGB' and b.nodes['Bounded raw roughness'].operation=='MULTIPLY_ADD','actual existing preweather role nodes exact');need((b.nodes.get('Directional narrow streak') is not None)==weather,'literal periodic stripe branch only on old weather roles')
 if weather:need(b.nodes['Directional narrow streak'].operation=='SINE' and b.nodes['Physical streak spacing'].inputs[1].default_value==33.,'actual exact fake periodic stripe source')
 nm=b.nodes['Exact tangent normal'];need(nm.uv_map=='ScanMetricPBR' and nm.inputs['Strength'].default_value==float(np.float32(p['preserve_normal_strength'])) and len(bs.inputs['Normal'].links)==1 and bs.inputs['Normal'].links[0].from_node==nm,'actual exact normal/metric role');
 C=b.nodes['Role-specific calibrated cast/metal'].outputs['Color'] if weather else C0;R=b.nodes['Bounded raw roughness'].outputs[0] if weather else R0
 b.links.remove(c.links[0]);b.links.remove(r.links[0]);
 def mul(k,a,d):return b.math(k,'MULTIPLY',a,d)
 def sub(k,a,d):return b.math(k,'SUBTRACT',a,d)
 def add(k,a,d):return b.math(k,'ADD',a,d)
 def div(k,a,d):return b.math(k,'DIVIDE',a,d)
 def positive(k,a):return b.math(k,'MAXIMUM',a,0.)
 def col(k,a,v):return b.vector(k,'MULTIPLY',a,tuple(v))
 C=col('CalibratedFamilyBaseColor',C,p['base_preweather_gain']);R=add('CalibratedFamilyRoughness',R,p['rough_add']);
 if p['zones']:
  ge=b.node('ShaderNodeNewGeometry','WorldGeometry');se=b.node('ShaderNodeSeparateXYZ','WorldXYZ');b.wire(ge.outputs['Position'],se.inputs[0]);x,y,z=(se.outputs['X'],se.outputs['Y'],se.outputs['Z']);dz=sub('BelowExactBeamTop',p['bounds'][1][2],z)
  ng=b.vector('ExactSouthNormalDot','DOT_PRODUCT',ge.outputs['True Normal'],(0.,-1.,0.));npred=b.math('ExactSouthNormalGate','GREATER_THAN',ng,.99999);pg=b.math('ExactSouthPlaneGate','LESS_THAN',b.math('AbsSouthPlaneDistance','ABSOLUTE',sub('SouthPlaneDistance',y,p['front_plane_y'])),.00002);both=mul('TrueReceiverPlaneAndNormal',npred,pg)
  for i,q in enumerate(p['zones']):
   k=f'ActualBeamEnd{i}_';h=q['run_m'];half=q['half_width_m'];depth=div(k+'NormalizedDepth',dz,h);taper=b.math(k+'MinWidthRatio','MAXIMUM',sub(k+'Taper',1.,mul(k+'TaperScale',depth,.55)),.45);a=positive(k+'HorizontalWeight',sub(k+'HorizontalInverse',1.,div(k+'HorizontalDistance',b.math(k+'AbsJointDistance','ABSOLUTE',sub(k+'JointDistance',x,q['center_x'])),mul(k+'Width',half,taper))));v=b.clamp(k+'VerticalWeight',sub(k+'VerticalInverse',1.,depth),0.,1.);w=mul(k+'SquaredWeights',mul(k+'HorizontalSquared',a,a),mul(k+'VerticalSquared',v,v));w=mul(k+'BelowTop',w,b.math(k+'NoAboveTop','GREATER_THAN',dz,-1e-7));w=mul(k+'ReceiverScope',w,both);C=b.mix(k+'SeatedBeamMineralWeather',w,C,col(k+'WeatherTarget',C,q['gain']));R=add(k+'SeamRoughness',R,mul(k+'WeightedRoughness',w,q['rough_add']))
 R=b.clamp('FinalBounds',R,.05,.98);b.wire(C,c);b.wire(R,r)
 for n,v in orig['nodes'].items():m.node_tree.nodes[n].select=old.node_tree.nodes[n].select
 con=b.contract();g=graph_snapshot(m);proof=prove_terminal_replacement(orig,g,con,p);check=verify_declared_graph(m,con);need(graph_snapshot(old)==orig,'original material graph mutated');return m,{'old_material':old.name,'old_graph':orig,'new_graph':g,'new_graph_contract':con,'actual_declared_graph':check,'old_graph_interposition':proof,'source_recipe':'new Gateway de-stripe calibrated palette + exact selected beam contact only','source_parameters':p,'recipe_key':recipe_key(row)}
