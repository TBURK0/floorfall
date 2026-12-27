"""Pure graph expected and nine wrong cases; no Blender. Actual V2 graph admission remains HOLD."""
import copy,json
from terminal_replacement_proof import endpoints

def L(a,b,c,d):return dict(zip(('from_node','from_socket','to_node','to_socket'),[a,b,c,d]))
def A(a,b,c,d):return [a,b,c,d]
def fixture(role):
 fam='metal' if role=='dark_steel'else'cast';weather=role!='recess_dark';tc='Opaque surface';pc='Role-specific calibrated cast/metal';pr='Bounded raw roughness';oc='Causal oxidation on degraded metal' if fam=='metal'else'Localized mineral runoff';orr='Final bounded roughness_hi';stripe='Directional narrow streak';names=[tc,pc,pr,orr,'Raw Color','Raw Rough','Normal Map','Metal Source','Alpha Source','Output']+([oc,stripe]if weather else[]);old={'nodes':{n:{'id':n,'params':[1,2,3]}for n in names},'links':[L('Raw Color','Color',pc,'a'),L('Raw Rough','Value',pr,'a'),L('Normal Map','Normal',tc,'Normal'),L('Metal Source','Value',tc,'Metallic'),L('Alpha Source','Value',tc,'Alpha'),L(tc,'BSDF','Output','Surface')]}
 if weather:old['links'] += [L(pc,'Color',oc,'a'),L(stripe,'Value',oc,'factor'),L(pr,'Value',orr,'a'),L(stripe,'Value',orr,'b'),L(oc,'Color',tc,'Base Color'),L(orr,'Value',tc,'Roughness')];prevC=pc;prevR=pr
 else:old['links'] +=[L(pr,'Value',orr,'a'),L(pc,'Color',tc,'Base Color'),L(orr,'Value',tc,'Roughness')];prevC=pc;prevR=orr
 new=copy.deepcopy(old);new['links']=[l for l in new['links']if not(l['to_node']==tc and l['to_socket']in('Base Color','Roughness'))];new['nodes'].update({'New C':{'id':'New C'},'New R':{'id':'New R'}});links=[A(prevC,'Color','New C','Color'),A(prevR,'Value','New R','Value'),A('New C','Color',tc,'Base Color'),A('New R','Value',tc,'Roughness')];new['links'] +=[L(*a)for a in links];con={'created':{'New C':{},'New R':{}},'links':links};p={'old_role':role,'exact_raw_material_family':fam};return old,new,con,p
checks={}
for role in ('cast_column','cast_beam','cast_slab','cast_field','cast_sill','dark_steel','recess_dark'):
 o,n,c,p=fixture(role);q=endpoints(o,n,c,p);assert q==json.loads(json.dumps(q));assert q['only_explicit_clone_periodic_bypass']==(role!='recess_dark');checks[role]=q['exact_replacement_old_source_endpoints']

def mutate(which):
 o,n,c,p=fixture('cast_field');
 if which=='wrong_rough_old_endpoint':n['links'][-3]['from_node']='Final bounded roughness_hi';c['links'][1][0]='Final bounded roughness_hi'
 elif which=='wrong_color_old_endpoint':n['links'][-4]['from_node']='Localized mineral runoff';c['links'][0][0]='Localized mineral runoff'
 elif which=='old_normal_removed':n['links']=[l for l in n['links']if l['to_socket']!='Normal']
 elif which=='old_node_socket_change':n['nodes']['Normal Map']['params']=[0]
 elif which=='unexpected_old_source':n['links'].append(L('Metal Source','Value','New R','b'));c['links'].append(A('Metal Source','Value','New R','b'))
 elif which=='old_old_added':n['links'].append(L('Raw Color','Color','Normal Map','Color'))
 elif which=='new_to_other_terminal':n['links'].append(L('New C','Color','Opaque surface','Emission Color'));c['links'].append(A('New C','Color','Opaque surface','Emission Color'))
 elif which=='original_stripe_missing':o['links']=[l for l in o['links']if l['from_node']!='Directional narrow streak'];n['links']=[l for l in n['links']if l['from_node']!='Directional narrow streak']
 elif which=='unused_new_node':n['nodes']['New Unused']={};c['created']['New Unused']={}
 elif which=='undeclared_graph_link':n['links'].append(L('Metal Source','Value','New C','b'))
 elif which=='wrong_role_family':p['exact_raw_material_family']='metal'
 try:endpoints(o,n,c,p)
 except RuntimeError as e:return str(e)
 raise RuntimeError('wrong case accepted '+which)
fail={x:mutate(x)for x in ('wrong_rough_old_endpoint','wrong_color_old_endpoint','old_normal_removed','old_node_socket_change','unexpected_old_source','old_old_added','new_to_other_terminal','original_stripe_missing','unused_new_node','undeclared_graph_link','wrong_role_family')};print(json.dumps({'state':'PURE_NO_BLENDER_EXPLICIT_TWO_TERMINAL_BYPASS','expected_roles_pass':checks,'wrong_cases_rejected':fail,'receipt_roundtrip_exact':True},indent=2,sort_keys=True))
