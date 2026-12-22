"""Reference-lock checker. Run: python photo_match.py reference.json overlay.svg.
Coordinates: Blender XY floor / +Z elevation, camera pixels from upper-left.
No scene dimensions or target geometry are assumed. Author measured points after ingest.
"""
import html, json, math, sys
from pathlib import Path

def v(a,b): return tuple(x-y for x,y in zip(a,b))
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def cross(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm(x):
    r=math.sqrt(dot(x,x))
    if not r: raise ValueError("degenerate camera axes")
    return tuple(a/r for a in x)
def project(p,c):
    forward=norm(v(c["target"],c["eye"]))
    right=norm(cross(forward,c.get("up",[0,0,1])))
    up=cross(right,forward)
    q=v(p,c["eye"])
    z=dot(q,forward)
    if z<=0: raise ValueError("landmark behind camera")
    f=c["fx"]
    return c["cx"]+f*dot(q,right)/z,c["cy"]-c.get("fy",f)*dot(q,up)/z

def audit(data):
    c=data["camera"]; w,h=data["width"],data["height"]
    if min(w,h,c["fx"],c.get("fy",c["fx"]))<=0: raise ValueError("invalid image/camera")
    names=set()
    results=[]
    for a in data["landmarks"]:
        n=a["id"]; x,y=a["pixel"]
        if n in names or not (0<=x<w and 0<=y<h): raise ValueError("duplicate or off-image observation: "+n)
        names.add(n)
        pred=project(a["world"],c)
        results.append((a,pred,math.dist(pred,(x,y))))
    return results

def svg(results,w,h):
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">']
    for a,(u,v),e in results:
        x,y=a["pixel"]; label=html.escape(a["id"])
        out += [f'<g><title>{label}: {e:.2f}px</title><line x1="{x}" y1="{y}" x2="{u}" y2="{v}" stroke="#fff37b" stroke-width="2"/>',
                f'<circle cx="{x}" cy="{y}" r="5" fill="none" stroke="#00e1eb" stroke-width="2"/><circle cx="{u}" cy="{v}" r="3" fill="#ff6884"/></g>']
    return "\n".join(out+["</svg>"])

def self_test():
    d={"width":400,"height":200,"camera":{"eye":[0,-10,0],"target":[0,0,0],"fx":300,"cx":200,"cy":100},
       "landmarks":[{"id":"center","world":[0,0,0],"pixel":[200,100]},{"id":"upper right","world":[1,0,1],"pixel":[230,70]}]}
    result=audit(d)
    assert len(result)==2 and all(e==0 for _,_,e in result)
    assert "<circle" in svg(result,400,200)
    try: project([0,-11,0],d["camera"])
    except ValueError: pass
    else: raise AssertionError("behind-camera landmark accepted")
    print("synthetic projection/overlay test passed")

if __name__=="__main__":
    if sys.argv[1:]==["--self-test"]: self_test(); sys.exit(0)
    src,dst=map(Path,sys.argv[1:])
    data=json.loads(src.read_text(encoding="utf-8"))
    r=audit(data)
    if not r: raise ValueError("No observed landmarks; cannot evaluate")
    print("RMS %.2f px (%.3f%% of image diagonal); maximum %.2f px; %d landmarks" %
      ((rms:=math.sqrt(sum(e*e for _,_,e in r)/len(r))),100*rms/math.hypot(data["width"],data["height"]),max(e for _,_,e in r),len(r)))
    Path(dst).write_text(svg(r,data["width"],data["height"]),encoding="utf-8")
