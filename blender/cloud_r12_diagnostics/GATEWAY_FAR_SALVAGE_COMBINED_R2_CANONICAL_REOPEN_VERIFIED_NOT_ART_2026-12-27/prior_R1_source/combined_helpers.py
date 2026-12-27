import sys,importlib.util,ast
from pathlib import Path
H=Path(__file__).resolve().parent; W=H.parent; F=W/'far_material_hierarchy_R1_actual_binder_V3_rebound_source'; S=W/'gateway_salvage_R1_actual_binder_V2'
def far_modules():
    # Existing salvage material_lineage imports Gateway state_verify. Preserve it;
    # Far modules are loaded with their exact file path, unique module identity.
    sys.path.insert(0,str(F))
    def load(name):
        p=F/(name+'.py'); spec=importlib.util.spec_from_file_location('combined_far_'+name,p); m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
    # Shared gateway_lineage must be byte-identical to the Far source module.
    import gateway_lineage
    assert Path(gateway_lineage.__file__).read_bytes()==(F/'gateway_lineage.py').read_bytes()
    return [load(n) for n in ['state_verify','scope','graph_install','ray_gates']]
def selected_endpoints(rays,targets):
    # Extract only exact original endpoint gate block. Full source geometry routes
    # replayed by unchanged salvage driver once before/after, no duplicate complete_protected.
    t=ast.parse((F/'ray_gates.py').read_text())
    f=next(x for x in t.body if isinstance(x,ast.FunctionDef) and x.name=='complete_protected')
    i=next(i for i,x in enumerate(f.body) if isinstance(x,ast.Assign) and any(isinstance(y,ast.Name) and y.id=='protected' for y in x.targets))
    n=ast.FunctionDef(name='exact_selected_endpoints',args=f.args,body=f.body[i:-1]+[ast.Return(value=ast.Name(id='protected',ctx=ast.Load()))],decorator_list=[])
    exec(compile(ast.fix_missing_locations(ast.Module(body=[n],type_ignores=[])),str(F/'ray_gates.py'),'exec'),rays.__dict__)
    rays.dep=rays.bpy.context.evaluated_depsgraph_get()
    return rays.exact_selected_endpoints(targets)
def delta_for_61(fsv,b,a,names,clones,by):
    # Original exact Far delta logic with only image inventory 59->61 after
    # independently proven additive salvage stage. No other alteration.
    t=ast.parse((F/'state_verify.py').read_text()); f=next(x for x in t.body if isinstance(x,ast.FunctionDef) and x.name=='verify_delta')
    hits=[x for x in ast.walk(f) if isinstance(x,ast.Constant) and type(x.value)is int and x.value==59];assert len(hits)==1;hits[0].value=61
    exec(compile(ast.fix_missing_locations(ast.Module(body=[f],type_ignores=[])),str(F/'state_verify.py'),'exec'),fsv.__dict__)
    r=fsv.verify_delta(b,a,names,clones,by);assert r.pop('all_59_real_images_exact') is True;r['all_61_real_images_exact']=True;return r
