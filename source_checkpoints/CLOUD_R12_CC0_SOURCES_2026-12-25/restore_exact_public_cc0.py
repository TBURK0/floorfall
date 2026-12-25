"""Floorfall exact public CC0 source restore. No native/art claim or provider bypass."""
import argparse, hashlib, json, os, stat, urllib.request, urllib.parse
from pathlib import Path

MANIFEST_SHA256 = "b0bbb7aa55e51d455563c5d00f21324fee4346cda58381ec17aadb18837889f6"
SETS = {"concrete_slab_wall_02":{"diff":"jpg","nor_gl":"png","rough":"png"},
        "rusty_metal_04":{"diff":"jpg","nor_gl":"png","rough":"png","metal":"png"}}

def digest(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1<<20), b""):
            h.update(b)
    return h.hexdigest()

def plain(p, directory=False):
    p = Path(p)
    s = p.lstat()
    if stat.S_ISLNK(s.st_mode) or getattr(s,"st_file_attributes",0)&0x400:
        raise ValueError(f"link/reparse point rejected: {p}")
    if not (stat.S_ISDIR(s.st_mode) if directory else stat.S_ISREG(s.st_mode)):
        raise ValueError(f"unexpected path type: {p}")
    return p

def plain_chain(p):
    for q in (p,*p.parents):
        plain(q, True)

def lexical_absolute(raw):
    p = Path(raw)
    if not p.is_absolute() or ".." in p.parts or "." in p.parts:
        raise ValueError("Supply absolute destination with no traversal")
    return p

def records():
    here = Path(__file__).absolute().parent
    plain_chain(here)
    p = plain(here/"SOURCE_MANIFEST.json")
    if digest(p) != MANIFEST_SHA256:
        raise ValueError("exact source manifest hash mismatch")
    m = json.loads(p.read_bytes())
    if m.get("state") != "ACTUAL_OFFICIAL_CC0_SOURCE_DOWNLOADS_NOT_NATIVE_NOT_ART" or set(m["sets"]) != set(SETS):
        raise ValueError("unexpected source manifest")
    for asset, roles in SETS.items():
        s=m["sets"][asset]
        if s["license"]!="CC0 1.0" or s["official_asset_page"]!=f"https://polyhaven.com/a/{asset}" or set(s["actual_2k_role_files"])!=set(roles):
            raise ValueError("unexpected asset/role/license")
        for role,ext in roles.items():
            r=s["actual_2k_role_files"][role]
            name=f"{asset}_{role}_2k.{ext}"
            url=f"https://dl.polyhaven.org/file/ph-assets/Textures/{ext}/2k/{asset}/{name}"
            if r["file"]!=name or r["official_url"]!=url or r["actual_final_url"]!=url or r["dimensions"]!=[2048,2048]:
                raise ValueError("unexpected file/url/size declaration")
            if not isinstance(r["bytes"],int) or r["bytes"]<=0 or len(r["sha256"])!=64:
                raise ValueError("invalid length/hash declaration")
            yield asset,name,url,r

def verify(dest):
    plain_chain(dest)
    count=0
    for asset,name,url,r in records():
        folder=plain(dest/asset, True); f=plain(folder/name)
        if f.stat().st_size!=r["bytes"] or digest(f)!=r["sha256"]:
            raise ValueError(f"Exact bytes mismatch: {f}")
        count+=1
        print("VERIFIED",asset,name,r["sha256"],flush=True)
    if count!=7:raise ValueError("not exactly seven records")

def restore(dest):
    plain_chain(dest.parent)
    if os.path.lexists(dest):raise FileExistsError(f"Restore destination must not exist: {dest}")
    # All manifest checks complete before first filesystem creation or network request.
    rows=list(records())
    if len(rows)!=7:raise ValueError("not exactly seven records")
    dest.mkdir(mode=0o700,exist_ok=False)
    plain(dest,True)
    for asset in SETS:
        (dest/asset).mkdir(mode=0o700,exist_ok=False)
        plain(dest/asset,True)
    for asset,name,url,r in rows:
        folder=plain(dest/asset,True); target=folder/name; pending=folder/(name+".pending")
        if os.path.lexists(target) or os.path.lexists(pending):raise FileExistsError(target)
        with urllib.request.urlopen(url,timeout=45) as response:
            want="image/jpeg" if name.endswith(".jpg") else "image/png"
            if response.status!=200 or response.geturl()!=url or response.headers.get_content_type()!=want:
                raise ValueError(f"unexpected official response: {url}")
            declared=response.headers.get("Content-Length")
            if declared is not None and int(declared)!=r["bytes"]:
                raise ValueError(f"provider length changed: {url}")
            h=hashlib.sha256();total=0
            with pending.open("xb") as f:
                while b:=response.read(1<<20):
                    total+=len(b)
                    if total>r["bytes"]:raise ValueError("source length exceeds exact manifest")
                    h.update(b);f.write(b)
                f.flush();os.fsync(f.fileno())
            if total!=r["bytes"] or h.hexdigest()!=r["sha256"]:
                raise ValueError(f"exact source changed: {url}")
        plain(pending)
        # Hard-link publication is atomic and fails if target exists, unlike replace().
        os.link(pending,target)
        plain(target)
        if target.stat().st_size!=r["bytes"] or digest(target)!=r["sha256"]:
            raise ValueError("published bytes differ")
        pending.unlink()
        print("RESTORED",asset,name,r["sha256"],flush=True)
    verify(dest)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination",help="Absolute path to a NEW folder for restore, or existing exact folder with --verify-existing")
    parser.add_argument("--verify-existing",action="store_true",help="Read-only existing exact source verification; no network.")
    args=parser.parse_args()
    dest=lexical_absolute(args.destination)
    if args.verify_existing:verify(dest)
    else:restore(dest)

if __name__=="__main__":
    main()
