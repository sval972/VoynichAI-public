"""New complete strict TRAINoutput scope; no prefix task or protected source access."""
import json,gzip,hashlib
from datetime import datetime,timezone
from tools.E1151_io import R,load,sha,write,gz,models,check
REG='data/metadata/E1169_preregistration.json'
SOURCES={'results/E1165/v1/ZL_EVA/frame.json.gz':'5fa1f5af7e1fbd2780a3257f7e070f35063bf9006af088bbf8bc8cdb2b4fc22c',
         'results/E1165/v1/IT_EVA/frame.json.gz':'420a1d9b40f2d567a3162ed66ba65b7e21359dbf8f193939e144707b6722b72b'}

def authorize():
    reg=load(REG)
    if reg['sources']!=SOURCES or reg['producer_passes_per_file']!=1 or reg['auditor_passes_per_file']!=1:raise PermissionError('Exact new complete TRAINscope')
    check(reg['bindings']);check(load('data/metadata/E1151_model_freeze.json')['bindings']);return reg

def source(out,phase,view,reg):
    path=f'results/E1165/v1/{view}/frame.json.gz'
    if path not in SOURCES or phase not in ('producer','auditor') or reg['sources']!=SOURCES:raise PermissionError('Exact phase/source budget')
    write(f'{out}/{phase}_{view}_source_started.json',dict(utc=datetime.now(timezone.utc).isoformat(),source=path,sha256=SOURCES[path],new_study='E1169',old_scopes_unchanged=True))
    b=(R/path).read_bytes();assert len(b)<=16*1024**2 and hashlib.sha256(b).hexdigest()==SOURCES[path]
    raw=gzip.decompress(b);assert len(raw)<=64*1024**2;return json.loads(raw)
