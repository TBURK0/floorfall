"""Fetch a Poly Haven (CC0) model or texture into blender/interiors/raw/<id>/ and log it in ASSETS.md.

Usage (run with -I):  python -I fetch.py <model|tex> <id> [<id> ...] [--res 1k|2k]
Models: glTF + includes (never the .blend). Textures: Diffuse, nor_gl, Rough, AO jpg.
Every Poly Haven asset is CC0 1.0 (https://polyhaven.com/license); the asset's own page is recorded.
"""
import sys, json, hashlib, datetime, pathlib, urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW, LOG = ROOT / "raw", ROOT / "ASSETS.md"
H = {"User-Agent": "asset-pipeline/1.0"}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=120) as r:
        return r.read()


def save(entry, dest):
    data = get(entry["url"])
    if "md5" in entry and hashlib.md5(data).hexdigest() != entry["md5"]:
        raise SystemExit(f"md5 mismatch: {entry['url']}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)


def fetch(kind, aid, res):
    files = json.loads(get(f"https://api.polyhaven.com/files/{aid}"))
    info = json.loads(get(f"https://api.polyhaven.com/info/{aid}"))
    out = RAW / aid
    out.mkdir(parents=True, exist_ok=True)
    if kind == "model":
        g = files["gltf"][res]["gltf"]
        save(g, out / pathlib.Path(g["url"]).name)
        for rel, e in g["include"].items():
            save(e, out / rel)
        if "Alpha" in files:  # foliage cut-out mask is a separate map, not in the jpg diffuse
            save(files["Alpha"][res]["png"], out / "alpha.png")
    else:
        for m in ("Diffuse", "nor_gl", "Rough", "AO"):
            if m in files:
                e = files[m][res]["jpg"]
                save(e, out / f"{m}.jpg")
    meta = {"id": aid, "kind": kind, "name": info.get("name"), "authors": info.get("authors"),
            "dimensions_mm": info.get("dimensions"), "source": f"https://polyhaven.com/a/{aid}",
            "license": "CC0 1.0", "res": res, "retrieved": datetime.date.today().isoformat()}
    (out / "meta.json").write_text(json.dumps(meta, indent=1))
    if not LOG.exists():
        LOG.write_text("# Interior assets (all CC0 1.0)\n\n| id | kind | source | authors | license | retrieved | changes |\n|---|---|---|---|---|---|---|\n", encoding="utf-8")
    if f"| {aid} |" not in LOG.read_text(encoding="utf-8"):
        with LOG.open("a", encoding="utf-8") as f:
            f.write(f"| {aid} | {kind} | {meta['source']} | {', '.join(meta['authors'] or {})} | CC0 1.0 | {meta['retrieved']} | weathered/graded, rescaled to studs, decimated where over budget |\n")
    print("ok", aid)


if __name__ == "__main__":
    a = sys.argv[1:]
    res = "1k"
    if "--res" in a:
        i = a.index("--res"); res = a[i + 1]; del a[i:i + 2]
    for aid in [x for x in a[1:] if not x.startswith("--")]:
        if (RAW / aid / "meta.json").exists() and not (a[0] == "model" and "--alpha" in sys.argv):
            print("have", aid); continue
        fetch(a[0], aid, res)
