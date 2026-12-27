"""Pure exact de-stripe graph proof; no bpy and no generic bypass waiver."""
from collections import defaultdict

def need(x,m):
 if not x:raise RuntimeError(str(m))
def key(l):return tuple(l[k]for k in ('from_node','from_socket','to_node','to_socket'))
def endpoints(old,new,contract,params):
 """Only specific already reviewed Gateway old C/R terminal links detached.
 Original old nodes/socket values exactly preserved; all original other edges retained.
 Weather roles must intentionally replace exact old stripe-dependent endpoint by exact preweather source. Recess has no stripe and retains original terminal sources. No other old input can change.
 """
 on=old['nodes'];nn=new['nodes'];newnames=set(contract['created']);need(newnames and set(nn)==set(on)|newnames and not(set(on)&newnames),'exact old/new node scope');need(all(nn[k]==v for k,v in on.items()),'all original node RNA/socket defaults unchanged');ol={key(x)for x in old['links']};nl={key(x)for x in new['links']};need(len(ol)==len(old['links'])and len(nl)==len(new['links']),'unique actual graph links');
 role=params['old_role'];family=params['exact_raw_material_family'];weather=role!='recess_dark';need(role in {'cast_column','cast_beam','cast_slab','cast_field','cast_sill','dark_steel','recess_dark'}and family==('metal' if role=='dark_steel' else 'cast'),'exact reviewed role/family');term='Opaque surface';oldC=('Causal oxidation on degraded metal' if family=='metal' else 'Localized mineral runoff','Color')if weather else ('Role-specific calibrated cast/metal','Color');oldR=('Final bounded roughness_hi','Value');newC=('Role-specific calibrated cast/metal','Color') if weather else oldC;newR=('Bounded raw roughness','Value') if weather else oldR
 targets={(term,'Base Color'):oldC,(term,'Roughness'):oldR};want_sources={(term,'Base Color'):newC,(term,'Roughness'):newR};removed={(*q,*t)for t,q in targets.items()};need(ol-nl==removed and removed<=ol,'exact TWO original C/R terminal links intentionally removed');need({l for l in nl if l[0]in on and l[2]in on}==ol-removed,'all old-to-old links other than two terminals exact');added=nl-ol;need(added=={tuple(l)for l in contract['links']},'every new graph link exactly declared; no missing or extra');
 for f,fs,t,ts in added:
  need(f in newnames or t in newnames,'no new old-old links');
  if t in on:need((t,ts)in targets and f in newnames,'only exact C/R original input targeted')
 def older_ancestors(ep):
  seen=set();todo=[ep[0]]
  while todo:
   n=todo.pop()
   if n in seen:continue
   seen.add(n);todo.extend(a[0]for a in ol if a[2]==n)
  return seen
 stripe='Directional narrow streak';old_deps={str(t):stripe in older_ancestors(q)for t,q in targets.items()};new_deps={str(t):stripe in older_ancestors(q)for t,q in want_sources.items()};need((stripe in on)==weather and all(x==weather for x in old_deps.values())and not any(new_deps.values()),'old exact periodic branch dependency bypassed only for eligible roles');
 used=set();proof={}
 for t,q in want_sources.items():
  arr=[l for l in nl if l[2:]==t];need(len(arr)==1 and arr[0][0]in newnames,'exact one new incoming terminal');seen=set();todo=[arr[0]];old_ep=set()
  while todo:
   l=todo.pop();src=l[:2]
   if src in seen:continue
   seen.add(src)
   if src[0]in on:old_ep.add(src);continue
   need(src[0]in newnames,'unknown source node');used.add(src[0]);todo.extend(x for x in nl if x[2]==src[0])
  need(old_ep=={q},('unexpected old endpoint in terminal replacement',t,sorted(old_ep),q));proof[str(t)]=list(q)
 need(used==newnames,'all new nodes feed the explicit C/R scope only')
 return {'old_nodes_exact_including_all_socket_defaults':len(on),'old_links_preserved':len(ol-removed),'removed_exact_terminal_links':[list(x)for x in sorted(removed)],'added_links_count':len(added),'new_node_count':len(newnames),'registered_old_source_endpoints':{str(t):list(q)for t,q in targets.items()},'exact_replacement_old_source_endpoints':proof,'old_terminal_periodic_dependency':old_deps,'replacement_periodic_dependency':new_deps,'all_non_CR_old_inputs_unchanged':True,'only_explicit_clone_periodic_bypass':weather}
