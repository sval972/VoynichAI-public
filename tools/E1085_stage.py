"""Additional origin-runtime and complete storage accounting; no source reading."""
import sys,urllib.parse,re,json,copy,hashlib
from tools import E1085_io as io

def origin_runtime():
    from pathlib import Path
    records={v['path']:v['sha256'] for v in io.network_runtime()}
    for module in [urllib.parse,re,json,copy]:
        p=str(Path(module.__file__).resolve());records[p]=hashlib.sha256(Path(p).read_bytes()).hexdigest()
    return [dict(path=p,sha256=h) for p,h in sorted(records.items())]

def verify_origin_runtime():assert origin_runtime()==io.read(io.FREEZE)['origin_runtime_files']

def storage():
    # Preserve the preflight-pinned IO module; include the ACTUAL documentation root.
    n=io.storage();s=io.read(io.SPEC)
    n+=sum(p.stat().st_size for p in io.local(s['raw_root']).rglob('*') if p.is_file())
    assert n+s['reserve']<s['artifact_cap'];return n
