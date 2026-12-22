"""Upload FBX (as Model) and PNG (as Image) to Roblox via Open Cloud; resumable; writes blender/roblox_assets.json.
Setup (Thomas, once): create.roblox.com > Credentials > Create API key, permission Assets: Read+Write, IP 0.0.0.0/0 (or your IP).
  set ROBLOX_API_KEY=...   and either ROBLOX_USER_ID=<your id> or ROBLOX_GROUP_ID=<group id>
Usage: python -I tools/roblox_upload.py <file-or-dir> [<file-or-dir> ...]   (dirs scanned for .fbx and .png)
Limits: 20 MB/file, ~60 req/min (we sleep 1.2 s), models can be moderated (state recorded)."""
import os, sys, json, time, pathlib, uuid, urllib.request, urllib.error

KEY = os.environ.get("ROBLOX_API_KEY")
UID, GID = os.environ.get("ROBLOX_USER_ID"), os.environ.get("ROBLOX_GROUP_ID")
OUT = pathlib.Path(__file__).resolve().parents[1] / "blender" / "roblox_assets.json"
API = "https://apis.roblox.com/assets/v1"
TYPES = {".fbx": ("Model", "model/fbx"), ".png": ("Image", "image/png"), ".jpg": ("Image", "image/jpeg")}

def call(url, data=None, headers=None, method=None):
    h = {"x-api-key": KEY, **(headers or {})}
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data, h, method=method), timeout=120) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{e.code} {e.read().decode(errors='replace')[:300]}")

def upload(path):
    atype, mime = TYPES[path.suffix.lower()]
    creator = {"groupId": GID} if GID else {"userId": UID}
    req = {"assetType": atype, "displayName": path.stem[:50], "description": "Floorfall asset", "creationContext": {"creator": creator}}
    b = uuid.uuid4().hex
    body = (f'--{b}\r\nContent-Disposition: form-data; name="request"\r\nContent-Type: application/json\r\n\r\n{json.dumps(req)}\r\n'
            f'--{b}\r\nContent-Disposition: form-data; name="fileContent"; filename="{path.name}"\r\nContent-Type: {mime}\r\n\r\n').encode() \
           + path.read_bytes() + f"\r\n--{b}--\r\n".encode()
    op = call(f"{API}/assets", body, {"Content-Type": f"multipart/form-data; boundary={b}"}, "POST")
    oid = op["path"].split("/")[-1]
    for _ in range(90):
        time.sleep(2)
        st = call(f"{API}/operations/{oid}")
        if st.get("done"):
            if "error" in st: raise RuntimeError(str(st["error"])[:300])
            return st["response"]["assetId"]
    raise RuntimeError("timeout polling operation")

def main():
    if not KEY or not (UID or GID): sys.exit("set ROBLOX_API_KEY and ROBLOX_USER_ID (or ROBLOX_GROUP_ID)")
    db = json.loads(OUT.read_text()) if OUT.exists() else {}
    files = []
    for a in sys.argv[1:]:
        p = pathlib.Path(a)
        files += sorted(x for x in p.rglob("*") if x.suffix.lower() in TYPES) if p.is_dir() else [p]
    for f in files:
        k = str(f.resolve().relative_to(OUT.parents[1])) if OUT.parents[1] in f.resolve().parents else str(f)
        if k in db: continue
        if f.stat().st_size > 20 * 2**20: db[k] = {"error": "over 20MB"}; continue
        try:
            db[k] = {"assetId": upload(f)}; print("OK", k, db[k]["assetId"])
        except Exception as e:
            db[k] = {"error": str(e)}; print("FAIL", k, e)
        OUT.write_text(json.dumps(db, indent=1)); time.sleep(1.2)

if __name__ == "__main__": main()
