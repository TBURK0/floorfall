"""Verify or restore the exact original CC0 LeafSet029 ZIP and all 12 members.
Default is offline. No package execution, conversion, art or native claim.
"""
import argparse
import hashlib
import json
import os
import stat
import urllib.request
import zipfile
from pathlib import Path

MANIFEST_SHA256 = "5fa7eea8d9bc7e52c1d273a281756348a574f23be5ebf4bc0382601c3b2cabfb"
ZIP_NAME = "LeafSet029_2K-PNG.zip"
ZIP_SIZE = 33141693
ZIP_SHA1 = "e373f40f29ee953aa63752c14448db1f67eb7647"
ZIP_SHA256 = "210898ba5061b6c275636f55900e1812619e99c934ec05f021af21b86e543313"
URL = "https://ambientcg.com/get?file=LeafSet029_2K-PNG.zip"
FINAL = "https://acg-download.struffelproductions.com/file/ambientCG-Web/download/LeafSet029_GYvj8io3/LeafSet029_2K-PNG.zip"
PREFIX = "LeafSet029_2K-PNG"
NAMES = {PREFIX+suffix for suffix in (
    ".usdc", "_Color.png", "_Displacement.png", "_NormalDX.png",
    "_NormalGL.png", "_Opacity.png", "_Roughness.png", "_Scattering.png",
    ".blend", ".mtlx", ".tres")} | {"LeafSet029.png"}

def plain(p, directory=False):
    s = p.lstat()
    if stat.S_ISLNK(s.st_mode) or getattr(s,"st_file_attributes",0)&0x400:
        raise ValueError(f"link/reparse point rejected: {p}")
    if not (stat.S_ISDIR(s.st_mode) if directory else stat.S_ISREG(s.st_mode)):
        raise ValueError(f"wrong path type: {p}")
    return p

def chain(p):
    for q in (p,*p.parents):
        plain(q,True)

def absolute(raw):
    p=Path(raw)
    if not p.is_absolute() or ".." in p.parts:
        raise ValueError("use absolute path without traversal")
    return p

def hashes(stream, expected_size):
    s1=hashlib.sha1();s256=hashlib.sha256();size=0
    while b:=stream.read(1<<20):
        size+=len(b)
        if size>expected_size: raise ValueError("overlong input")
        s1.update(b);s256.update(b)
    if size!=expected_size:raise ValueError("short input")
    return s1.hexdigest(),s256.hexdigest()

def records():
    here=Path(__file__).absolute().parent
    chain(here)
    p=plain(here/"SOURCE_MANIFEST.json")
    raw=p.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=MANIFEST_SHA256:raise ValueError("manifest mismatch")
    m=json.loads(raw);a=m["archive"]
    if (m["license"],m["official_download_url"],m["official_http_redirect"],a["path"],a["bytes"],a["provider_b2_sha1"],a["sha256"]) != (
        "CC0-1.0",URL,FINAL,ZIP_NAME,ZIP_SIZE,ZIP_SHA1,ZIP_SHA256):
        raise ValueError("manifest identity differs")
    rows={r["path"]:r for r in m["members"]}
    if len(m["members"])!=12 or set(rows)!=NAMES:raise ValueError("wrong exact member roster")
    return rows

def verify_archive(p, rows):
    chain(p.parent);plain(p)
    with p.open("rb") as f:
        if hashes(f,ZIP_SIZE)!=(ZIP_SHA1,ZIP_SHA256):raise ValueError("archive hash mismatch")
    with zipfile.ZipFile(p) as z:
        infos=z.infolist()
        if len(infos)!=12 or {i.filename for i in infos}!=NAMES:
            raise ValueError("unknown, missing or duplicate archive member")
        for i in infos:
            n=i.filename;r=rows[n];mode=(i.external_attr>>16)&0xffff
            if n!=Path(n).name or "/" in n or chr(92) in n or ":" in n or i.is_dir() or stat.S_ISLNK(mode) or (i.flag_bits&1):
                raise ValueError("unsafe member")
            if i.file_size!=r["bytes"] or f"{i.CRC:08x}"!=r["zip_crc32"]:
                raise ValueError("member envelope mismatch")
            with z.open(i,"r") as src:
                if hashes(src,i.file_size)[1]!=r["sha256"]:raise ValueError("member bytes mismatch")
            print("VERIFIED",n,r["sha256"],flush=True)
        if z.testzip() is not None:raise ValueError("archive CRC failed")
    print("VERIFIED ARCHIVE",ZIP_SHA256,flush=True)

class ExactRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if req.full_url!=URL or newurl!=FINAL:
            raise ValueError("unapproved redirect")
        return super().redirect_request(req,fp,code,msg,headers,newurl)

def copy_exact(src, pending):
    with src, pending.open("xb") as dst:
        total=0
        while b:=src.read(1<<20):
            total+=len(b)
            if total>ZIP_SIZE:raise ValueError("overlong archive")
            dst.write(b)
        dst.flush();os.fsync(dst.fileno())
    if total!=ZIP_SIZE:raise ValueError("short archive")

def restore(dest, source, rows):
    chain(dest.parent)
    if os.path.lexists(dest):raise FileExistsError("destination must not exist")
    if source is not None:verify_archive(source,rows)
    dest.mkdir(mode=0o700,exist_ok=False);plain(dest,True)
    pending=dest/(ZIP_NAME+".pending")
    if source is None:
        opener=urllib.request.build_opener(ExactRedirect())
        with opener.open(URL, timeout=45) as r:
            if r.status!=200 or r.geturl()!=FINAL or r.headers.get_content_type()!="application/zip" or int(r.headers.get("Content-Length","-1"))!=ZIP_SIZE or r.headers.get("x-bz-content-sha1")!=ZIP_SHA1:
                raise ValueError("official response identity changed")
            copy_exact(r,pending)
    else:
        copy_exact(plain(source).open("rb"),pending)
    verify_archive(pending,rows)
    final=dest/ZIP_NAME
    os.link(pending,final);pending.unlink()
    folder=dest/"original_members";folder.mkdir(mode=0o700,exist_ok=False);plain(folder,True)
    with zipfile.ZipFile(final) as z:
        for n,r in rows.items():
            target=folder/n;tmp=folder/(n+".pending")
            if os.path.lexists(target) or os.path.lexists(tmp):raise FileExistsError(target)
            h=hashlib.sha256();count=0
            with z.open(n,"r") as src,tmp.open("xb") as dst:
                while b:=src.read(1<<20):
                    count+=len(b)
                    if count>r["bytes"]:raise ValueError("overlong member")
                    h.update(b);dst.write(b)
                dst.flush();os.fsync(dst.fileno())
            if count!=r["bytes"] or h.hexdigest()!=r["sha256"]:raise ValueError("member mismatch")
            plain(tmp);os.link(tmp,target);tmp.unlink()
            with plain(target).open("rb") as f:
                if hashes(f,r["bytes"])[1]!=r["sha256"]:raise ValueError("published bytes mismatch")
    print("RESTORED exact original ZIP and twelve members",dest,flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    modes=p.add_mutually_exclusive_group(required=True)
    modes.add_argument("--verify-existing", metavar="ABSOLUTE_ZIP",help="Read-only exact archive and all member verification; no network")
    modes.add_argument("--restore-from",metavar="ABSOLUTE_ZIP",help="Offline exact restoration from existing original ZIP; requires --destination")
    modes.add_argument("--fetch-official",action="store_true",help="Optional explicit fresh official download; requires --destination")
    p.add_argument("--destination")
    a=p.parse_args();rows=records()
    if a.verify_existing:
        if a.destination:p.error("--verify-existing does not write")
        verify_archive(absolute(a.verify_existing),rows)
    else:
        if not a.destination:p.error("restore requires --destination")
        restore(absolute(a.destination),absolute(a.restore_from) if a.restore_from else None,rows)
if __name__=="__main__":main()
