from pathlib import Path
import json,hashlib,zipfile
root=Path(__file__).resolve().parent
m=json.loads((root/'manifest.json').read_text())
for a in m['archives']:
    b=b''
    for c in a['chunks']:
        d=(root/Path(c['path']).name).read_bytes()
        assert len(d)==c['size'] and hashlib.sha256(d).hexdigest()==c['sha256']
        assert hashlib.sha1(('blob '+str(len(d))).encode()+bytes([0])+d).hexdigest()==c['git_sha']
        b+=d
    assert len(b)==a['size'] and hashlib.sha256(b).hexdigest()==a['sha256']
    out=root/a['file']
    if out.exists(): assert out.read_bytes()==b
    else: out.write_bytes(b)
    with zipfile.ZipFile(out) as z: assert z.testzip() is None
    print(out.name, a['sha256'], len(b))
