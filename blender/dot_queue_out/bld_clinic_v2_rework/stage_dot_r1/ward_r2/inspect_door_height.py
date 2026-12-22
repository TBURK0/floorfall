import bpy, json
from pathlib import Path
from mathutils import Vector
p=Path(__file__).resolve().parent
assert Path(bpy.data.filepath).name=='clinic_v2_ward.blend'
s=bpy.context.scene
d=bpy.context.evaluated_depsgraph_get()
locations=[('entry_fascia',x,-8.09,0) for x in (-1.25,0,1.25)]+[('entry_awning',x,-7.45,0) for x in (-1.25,0,1.25)]+[('entry_header',x,-6.80,0) for x in (-1.25,0,1.25)]+[('upper_landing',x,3.12,3.436) for x in (4.10,4.66,5.22)]+[('ward_connector',x,3.63,3.43) for x in (.2,1.65,3.1)]
res=[]
for k,x,y,z in locations:
    h,pt,_,_,o,_=s.ray_cast(d,Vector((x,y,z+.12)),Vector((0,0,1)),distance=4)
    res.append(dict(position=[x,y,z],datum=k,clearance_m=round(pt.z-z,4) if h else None,obstruction=o.name if h else None))
(p/'door_clearance.json').write_text(json.dumps(res,indent=2))
print(res,flush=True)
