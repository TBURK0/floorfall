import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).parent))
import ilib as L
L.reset()
for a in "wooden_table_02 can_rusted Lantern_01".split():
    try:
        p=L._prototype(a,200000); d=p.dimensions; tris=sum(len(q.vertices)-2 for q in p.data.polygons)
        print("DIM",a,round(d.x,1),round(d.y,1),round(d.z,1),"tris",tris,flush=True)
    except Exception as e: print("ERR",a,e)
