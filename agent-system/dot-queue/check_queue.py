"""Queue gate. Status = files on disk, nothing can be ticked by hand. Usage: python check_queue.py [--next] [--list]
Output root: blender/dot_queue_out/<job_id>/"""
import json, sys, struct, pathlib
HERE = pathlib.Path(__file__).parent
OUT = HERE.parents[1] / "blender" / "dot_queue_out"
jobs = json.load(open(HERE / "jobs.json", encoding="utf-8"))

def png_w(p):
    try:
        with open(p, "rb") as f:
            h = f.read(24)
        return struct.unpack(">I", h[16:20])[0] if h[:8] == b"\x89PNG\r\n\x1a\n" else 0
    except OSError:
        return 0

def need(job):
    d, k = OUT / job["id"], job["kind"]
    miss = []
    def has(pat, n=1):
        if len(list(d.glob(pat))) < n: miss.append(f"{pat} (x{n})")
    if k == "material":
        for t in ("albedo", "normal", "roughness"):
            fs = list(d.glob(f"*{t}*.png"))
            if not fs or max(png_w(f) for f in fs) < 2048: miss.append(f"*{t}*.png >=2048px")
    elif k == "prop":
        has("*.fbx"); has("preview*.png"); has("*albedo*.png"); has("*normal*.png"); has("SOURCE.md")
    elif k == "building":
        has("*shell*.fbx"); has("*interior*.fbx"); has("manifest.json"); has("preview*.png", 2); has("SOURCE.md")
    else:
        has("*.fbx"); has("manifest.json"); has("preview*.png"); has("SOURCE.md")
    return miss

done = [j for j in jobs if not need(j)]
todo = [j for j in jobs if need(j)]
if "--list" in sys.argv:
    for j in jobs: print("[x]" if j in done else "[ ]", j["id"])
print(f"DONE {len(done)}/{len(jobs)}")
if todo:
    j = todo[0]
    print("NEXT:", j["id"], "|", j["kind"]); print("BRIEF:", j["brief"]); print("OUTPUT DIR:", OUT / j["id"]); print("MISSING:", need(j))
else:
    print("ALL_DONE")
