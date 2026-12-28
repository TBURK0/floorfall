"""Floorfall R16E face-scoped material adapter, SOURCE ONLY (not art).

The exact approved experimental source graph recipe is reused, but its original
whole-mesh replacement is deliberately NOT called. Old material slot 0 stays
present; only the complete outward coplanar plane identified by the exact R16D
triangle arrays receives clone slot 1. This prevents a normal-only gate from
affecting same-facing inset/back surfaces and avoids visible sample-triangle
patchwork. All old shared material users remain unchanged.

No Blender is launched here; no file save, render, export, road weather, native
queue admission or AAA approval. A parent must first independently verify the
complete current model/graph/media and experiment authorization, and later
perform actual dynamic/reopen/visual checks. Read-only source validation:
  python r16e_face_scope.py --test /path/to/R16E /path/to/R16D/actual_...
Runtime integration (within a separate controlled Blender process):
  from r16e_face_scope import apply
  receipt = apply(bpy.context.scene, r16e_dir, r16d_actual_dir)
Caller decides whether to save a separate experimental branch only after gates.
"""
from pathlib import Path
from collections import Counter
import hashlib
import importlib.util
import json
import sys
import numpy as np

MODEL_SHA = "6a4d5558e4eb2fb825b512499c001f94cf9d633f82b6d23849b03bed0cac27d4"
PLAN_SHA = "32d190b741587c937df365cec2ac1e2fe503920080bad660eb0e93000173460d"
R16D_SHA = "3b912ae60533fe85bc317fc3f4de54288f8bc177317a77eb801b1752c724510f"
NPZ_SHA = "7e71a94574cb1d7eb95d1f611b6e3c7cf0eb72d7671922988b2cb673a32f52eb"
RECIPE_SHA = "f042c87752c8576905a9347b1837b449e9cd61ebce341a26968c0c43b365fcf4"
MASK = json.loads(r'''{"Adjacent_upper_two_windows":{"plane_axis":1,"plane_coordinate":0,"normal":[0,-1,0],"face_count":6672,"observed_faces":215,"old_VFU":"ceb2b69575ab51aec3590646e6f02bfc42bd5379e4d5e9c06fa74b70c396c8c5","selected_sample_count":215,"face_runs":[[0,2943]]},"Cast_back_ground":{"plane_axis":1,"plane_coordinate":3,"normal":[0,-1,0],"face_count":12,"observed_faces":2,"old_VFU":"aa86de54b3872ec90575fd9c55c68f3015b9dfeae0e5204e304abc9b17af21cd","selected_sample_count":936,"face_runs":[[4,5]]},"R6_N_center_west_L0_front_pier0":{"plane_axis":1,"plane_coordinate":8.399999618530273,"normal":[0,-1,0],"face_count":12,"observed_faces":2,"old_VFU":"e5381c8e0353947485a9cda54401d286131f438d727c33b3cff483ef95f29d62","selected_sample_count":345,"face_runs":[[4,5]]},"R6_N_center_west_L0_rear":{"plane_axis":1,"plane_coordinate":13.0600004196167,"normal":[0,-1,0],"face_count":12,"observed_faces":2,"old_VFU":"356c19fbcc37afe2507f3e629a8b64c3727c61a884eaa35376d6ece566d541b1","selected_sample_count":484,"face_runs":[[4,5]]},"R6_N_center_west_L0_west":{"plane_axis":0,"plane_coordinate":-3,"normal":[-1,0,0],"face_count":12,"observed_faces":2,"old_VFU":"22844b46423a012679c4ce539c71fc8893ac79f1d94932b701ad31c2405810b5","selected_sample_count":808,"face_runs":[[10,11]]},"R6_N_center_west_L1_west":{"plane_axis":0,"plane_coordinate":-3,"normal":[-1,0,0],"face_count":12,"observed_faces":2,"old_VFU":"90a96c8ef4e56013a9be1b29bfaf08635dd4f5ca23046776b31cc4c371f10b65","selected_sample_count":509,"face_runs":[[10,11]]},"R6_W_close_L0_east":{"plane_axis":1,"plane_coordinate":3.059999942779541,"normal":[0,-1,0],"face_count":12,"observed_faces":2,"old_VFU":"a5965aa7a54928f563679f03132920e26c282dacd00a22a342a0cf0f5c1bbe4a","selected_sample_count":1130,"face_runs":[[4,5]]},"R6_W_close_L0_front_endpier":{"plane_axis":0,"plane_coordinate":-9.199999809265137,"normal":[1,0,0],"face_count":12,"observed_faces":2,"old_VFU":"6d819a0bcc831e702c19eecfb54488acce965d6cb2256adf1327d7936da45e8b","selected_sample_count":261,"face_runs":[[6,7]]},"R6_W_close_L0_front_pier1":{"plane_axis":0,"plane_coordinate":-9.199999809265137,"normal":[1,0,0],"face_count":12,"observed_faces":2,"old_VFU":"32031c17dfe40decf1bd90a646f44e9c8d6ec8813b401cb2e16d2dd8acf38211","selected_sample_count":260,"face_runs":[[6,7]]},"R6_W_close_L0_front_spandrel0":{"plane_axis":0,"plane_coordinate":-9.199999809265137,"normal":[1,0,0],"face_count":12,"observed_faces":2,"old_VFU":"61c22d296042a1f852b01f1f653699d9c6f364c268e401eb1159618d6329fe8d","selected_sample_count":363,"face_runs":[[6,7]]},"R6_W_close_L1_front_pier1":{"plane_axis":0,"plane_coordinate":-9.399999618530273,"normal":[1,0,0],"face_count":12,"observed_faces":2,"old_VFU":"7a7401cba3c16be73b85c38f5a74ab93faa30a10fec31dc784d305c3bd75f1e9","selected_sample_count":294,"face_runs":[[6,7]]},"R6_W_close_L1_front_undersill0":{"plane_axis":0,"plane_coordinate":-9.399999618530273,"normal":[1,0,0],"face_count":12,"observed_faces":2,"old_VFU":"3d9517632b85e4b2077be019e90a8968e63ea4671f4437b0a89d029af2699bc5","selected_sample_count":598,"face_runs":[[6,7]]}}''')
TOTAL_FACES = 2966
TOTAL_SAMPLES = 6203
# Independent connector-only source replay (not Python/Blender execution):
# Both immutable ZIP SHA-256s matched; all 12 exact V/F/UV and combined
# digests matched R16D; 2966 outward faces, 3838 local faces preserved,
# 6203 first-hit sample rows covered, 12 reversed-normal controls zero.
# Native execution/reopen/render remains pending.
EPS = 2e-6

def need(condition, label):
    if not condition:
        raise RuntimeError(label)

def digest(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def raw_hash(*values):
    h = hashlib.sha256()
    for value in values:
        h.update(np.ascontiguousarray(value).tobytes())
    return h.hexdigest()

def expanded(mask):
    return [j for lo, hi in mask['face_runs'] for j in range(lo, hi+1)]

def face_plane(v, f, axis, coord, normal):
    """Uses exact mesh polygon order; no ray samples used to select individual triangles."""
    need(v.ndim == 2 and v.shape[1] == 3 and f.ndim == 2 and f.shape[1] == 3,
         'triangle arrays required')
    need(np.isfinite(v).all() and (f >= 0).all() and (f < len(v)).all(), 'valid triangle arrays')
    normal = np.asarray(normal, dtype=np.float64)
    need(axis in (0, 1) and np.count_nonzero(normal) == 1 and abs(normal[axis]) == 1,
         'axis-aligned true outward normal')
    t = v[f].astype(np.float64)
    x = np.cross(t[:,1]-t[:,0], t[:,2]-t[:,0])
    lengths = np.linalg.norm(x, axis=1)
    need((lengths > 1e-15).all(), 'nondegenerate triangles')
    same_plane = np.max(np.abs(t[:,:,axis]-coord), axis=1) < EPS
    correct_side = (x @ normal) / lengths > .999999
    return np.flatnonzero(same_plane & correct_side).tolist()

def load_scope(source_dir, actual_dir):
    source_dir, actual_dir = Path(source_dir), Path(actual_dir)
    plan = source_dir/'R16E_MATERIAL_SCOPE_PLAN.json'
    receipt = actual_dir/'ACTUAL_R16D_NATIVE_RECEIVER_READONLY_HOLD.json'
    arrays = actual_dir/'ACTUAL_NATIVE_RECEIVER_AND_BROAD_ARRAYS.npz'
    recipe = source_dir/'graph_recipe.py'
    for path, expected in ((plan, PLAN_SHA), (receipt, R16D_SHA), (arrays, NPZ_SHA),
                           (recipe, RECIPE_SHA)):
        need(digest(path) == expected, 'exact source dependency: '+str(path))
    p = json.loads(plan.read_text())
    a = json.loads(receipt.read_text())
    need(p['state'] == 'FRESH_EXPERIMENTAL_ACTUAL_OWNER_MATERIAL_RECIPE_SOURCE_NOT_NATIVE_NOT_ART'
         and p['actual_current_model_sha256'] == a['model_sha256'] == MODEL_SHA
         and p['actual_native_hold_receipt_sha256'] == R16D_SHA
         and a['actual_receiver_arrays_sha256'] == NPZ_SHA
         and p['all_old_aging_R13_R14B_current_owners_excluded']
         and p['native_material_creation'] is False, 'exact source-only scope')
    need(set(p['candidate_cast_owners']) == set(MASK) and len(MASK) == 12, '12 exact owners')
    out = {}
    counts = Counter()
    with np.load(arrays, allow_pickle=False) as ar:
        for name, mask in MASK.items():
            row = p['candidate_cast_owners'][name]
            actual = a['broad_material_receivers'][name]
            V,F,U = ar[name+'_V'],ar[name+'_F'],ar[name+'_UV']
            need(V.dtype.str == '<f4' and F.dtype.str == '<i4' and U.dtype.str == '<f4',
                 'exact F32/I32 source array types: '+name)
            need(not actual['old_aging_owner'] and row['old_material'] == actual['material']
                 and row['old_material'] in ('Corner_cast_fine','Corner_cast_fine_runoff'),
                 'only old cast facade scope: '+name)
            for key,value in (('V',V),('F',F),('UV',U)):
                need(raw_hash(value) == actual['native_'+key+'_sha256'], 'exact source '+key+' '+name)
            need(raw_hash(V,F,U) == actual['source_VFU_sha256'] == row['native_source_VFU_sha256']
                 == mask['old_VFU'], 'exact combined VFU: '+name)
            axis = row['qualified_axis']
            normal = row['qualified_face_normal']
            coord = row['actual_native_bounds'][0 if normal[axis]<0 else 1][axis]
            need(axis == mask['plane_axis'] and normal == mask['normal'] and coord == mask['plane_coordinate'],
                 'exact outward boundary: '+name)
            ids = face_plane(V,F,axis,coord,normal)
            need(ids == expanded(mask) and len(F) == mask['face_count'] and 0 < len(ids) < len(F),
                 'exact complete coplanar mask, not all faces: '+name)
            rows = row['qualifying_actual_prior_world_samples']
            observed = {int(x['face']) for x in rows}
            need(observed <= set(ids) and len(observed) == mask['observed_faces']
                 and len(rows) == row['qualified_sample_count'] == mask['selected_sample_count'],
                 'all exact observed samples covered: '+name)
            for sample in rows:
                point = sample['point']
                expected_weight = min(1.,max(0.,(row['gravity_high']-point[2])/
                    (row['gravity_high']-row['gravity_low'])))*row['gravity_weight']
                need(abs(point[axis]-coord) < 3e-5
                     and abs(expected_weight-sample['expected_local_gravity_weight']) < 1e-10,
                     'actual sample plane and gravity band: '+name)
                counts[sample['camera']] += 1
            # Negative control: outward normal reversed selects no triangles on the
            # original boundary; a different face-index set is not admitted.
            need(face_plane(V,F,axis,coord,[-x for x in normal]) == [],
                 'reversed normal must select nothing: '+name)
            out[name] = ids
    need(sum(map(len,out.values())) == TOTAL_FACES and sum(counts.values()) == TOTAL_SAMPLES
         and dict(counts) == p['actual_preexisting_qualified_samples']
         == {'CANYON_STREET':4350,'STREET_EYE':1853}, 'exact measured scope totals')
    return plan, receipt, recipe, p, out

def read_only_test(source_dir, actual_dir):
    _,_,_,p,m = load_scope(source_dir, actual_dir)
    return {'state':'PURE_SOURCE_MASK_TEST_NOT_NATIVE_NOT_RENDER',
            'owners':len(m),'selected_faces':sum(map(len,m.values())),
            'preserved_other_local_faces':sum(MASK[n]['face_count']-len(v) for n,v in m.items()),
            'selected_face_counts':{n:len(v) for n,v in m.items()},
            'qualified_preexisting_camera_samples':p['actual_preexisting_qualified_samples'],
            'road_wet_optics':'HOLD','reverse_normal_negative_control':'PASS'}

def apply(scene, source_dir, actual_dir):
    """Mutates only in-memory 12 exact owner mesh material slots/face indices.
    Existing source graph clone helper is hash-pinned and independently checked
    before imported. No new emission, shader images, transforms, geometry,
    normal-map links, UVs, lights or weather graph. This must be run in the
    independently gated current scene; it is not a complete admission check.
    """
    import bpy
    plan, receipt_path, recipe, p, masks = load_scope(source_dir, actual_dir)
    need(bpy.data.filepath and digest(bpy.data.filepath) == MODEL_SHA, 'exact opened predecessor file')
    spec = importlib.util.spec_from_file_location('r16e_exact_graph_recipe', recipe)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    pre = module.precheck(scene, plan, PLAN_SHA, receipt_path, MODEL_SHA)
    image_names = set(bpy.data.images.keys())
    material_names = set(bpy.data.materials.keys())
    changed = []
    clone_names = {name:r['new_material'] for name,r in pre['rows'].items()}
    for name, ids in masks.items():
        obj = scene.objects[name]
        mesh = obj.data
        need(len(mesh.materials)==1 and len(mesh.polygons)==MASK[name]['face_count']
             and all(poly.material_index==0 for poly in mesh.polygons), 'single exact old slot indices '+name)
        V = np.asarray([q.co[:] for q in mesh.vertices], dtype='<f4')
        F = np.asarray([q.vertices[:] for q in mesh.polygons], dtype='<i4')
        r = MASK[name]
        need(face_plane(V,F,r['plane_axis'],r['plane_coordinate'],r['normal']) == ids,
             'native complete plane mask matches source '+name)
    try:
        clones = module.create_clones(pre)
        need(set(clones) == set(masks), 'only 12 graph clones')
        for name, ids in masks.items():
            mesh = scene.objects[name].data
            need(module.h3(mesh) == pre['native'][name]['geometry']
                 and len(mesh.materials)==1 and mesh.materials[0].name==pre['native'][name]['material'],
                 'geometry and slot unchanged immediately pre-bind: '+name)
            mesh.materials.append(bpy.data.materials[clones[name]['material']])
            changed.append(name)
            need(len(mesh.materials)==2 and mesh.materials[1].name==clone_names[name], 'clone unique slot')
            for j in ids:
                mesh.polygons[j].material_index=1
        # Unlike original broad replacement, kept shared old slot counts are
        # unchanged for all 12 owners; only clone additions and exact face indices.
        increments = Counter()
        for name, ids in masks.items():
            mesh=scene.objects[name].data
            old=mesh.materials[0]
            new=mesh.materials[1]
            need(len(mesh.materials)==2 and old.name==pre['native'][name]['material']
                 and new.name==clone_names[name] and new.users==1
                 and module.h3(mesh)==pre['native'][name]['geometry'],
                 'exact geometry and both material slots '+name)
            need([q.index for q in mesh.polygons if q.material_index==1] == ids
                 and all(q.material_index in (0,1) for q in mesh.polygons), 'exact face assignments '+name)
            expected=dict(clones[name]['new_projection'])
            expected['users']=1
            need(module.projection(new)==expected,'exact candidate clone graph '+name)
            increments.update(pre['rows'][name]['old_image_names'])
        for name, old in pre['original'].items():
            mat=bpy.data.materials[name]
            need(module.projection(mat)==old['projection']
                 and module.local_values(mat.node_tree,[v[0] for v in old['projection']['nodes']])==old['values'],
                 'old shared material untouched incl. user count '+name)
        for name, users in pre['image_users'].items():
            need(bpy.data.images[name].users == users+increments[name], 'existing image users '+name)
        need(set(bpy.data.images.keys())==image_names
             and set(bpy.data.materials.keys())-material_names==set(clone_names.values())
             and material_names <= set(bpy.data.materials.keys()), 'no other image/material changes')
    except Exception:
        # Best-effort rollback scoped strictly to this transaction, never
        # save a partial scene. Failure must propagate to the parent gate.
        for name in reversed(changed):
            mesh=scene.objects[name].data
            if len(mesh.materials)==2 and mesh.materials[1].name == clone_names[name]:
                for poly in mesh.polygons:
                    poly.material_index=0
                mesh.materials.pop(index=1)
        for name in clone_names.values():
            item=bpy.data.materials.get(name)
            if item is not None and name not in material_names and item.users==0:
                bpy.data.materials.remove(item)
        raise
    return {'state':'ACTUAL_FACE_SCOPE_IN_MEMORY_ONLY_IF_NATIVE_RUN_SUCCESSFUL',
            'old_material_user_counts_exact':True,'old_VFU_exact':True,
            'new_material_slots':clone_names,'selected_faces':TOTAL_FACES,
            'preserved_other_local_faces':sum(MASK[n]['face_count']-len(v) for n,v in masks.items()),
            'selected_face_counts':{n:len(v) for n,v in masks.items()},
            'new_image_user_deltas':dict(increments),'road_wet_optics':'HOLD',
            'no_new_geometry_light_image_or_emission':True,
            'parent_full_model_historical_sweep_reopen_and_visual_gates_still_required':True}

if __name__ == '__main__':
    if len(sys.argv)!=4 or sys.argv[1]!='--test':
        raise SystemExit('usage: r16e_face_scope.py --test R16E_SOURCE_DIR R16D_ACTUAL_DIR')
    print(json.dumps(read_only_test(sys.argv[2],sys.argv[3]),indent=2,sort_keys=True))
