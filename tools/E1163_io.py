"""New minimal derived TRAIN passes only; no old input verifier or protected I/O."""
import gzip,json,hashlib
from datetime import datetime,timezone
from tools.E1151_io import R,load,write,sha,check,gz
REG='data/metadata/E1163_preregistration.json'
SOURCES={
 'ZL_EVA':('results/E1155/v1/ZL_EVA/length_frame.json.gz','7a9ba663f3a1878c47ea1d3cc66a1c4a255b382992871a8ab36138b68b801635'),
 'IT_EVA':('results/E1155/v1/IT_EVA/length_frame.json.gz','a7d88ad850623b5fe98f4e27ef373147498b8caec6fcd2152a553f68995b1a69')}

def authorize():
    reg=load(REG)
    if reg['sources']!={p:h for p,h in SOURCES.values()} or reg['producer_passes_per_file']!=1 or reg['auditor_passes_per_file']!=1:raise PermissionError('Frozen new TRAIN aggregate-frame scope')
    check(reg['bindings']);return reg

def source(out,phase,view,reg):
    if phase not in ('producer','auditor') or view not in SOURCES or reg['sources']!={p:h for p,h in SOURCES.values()}:raise PermissionError('Exact phase/source')
    path,h=SOURCES[view]
    write(f'{out}/{phase}_{view}_source_started.json',dict(utc=datetime.now(timezone.utc).isoformat(),source=path,sha256=h,one_pass_only=True,old_scopes_unchanged=True))
    b=(R/path).read_bytes();assert len(b)<=16*1024**2 and hashlib.sha256(b).hexdigest()==h
    raw=gzip.decompress(b);assert len(raw)<=64*1024**2
    return json.loads(raw)
