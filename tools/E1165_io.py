"""Fresh bounded TRAIN-derived frame scope, never an old worker/budget reopen."""
import json,gzip,hashlib
from datetime import datetime,timezone
from tools.E1151_io import R,load,write,sha,gz,models,check
REG='data/metadata/E1165_preregistration.json'
SOURCES={'results/E1134/v1/ZL_EVA/frame.json.gz':'18de378871ad74f9f274e68d223a9b99cce06d2fe992a2aabb804382dfd8f648','results/E1134/v1/IT_EVA/frame.json.gz':'d1c9b1837828eb030435210365b3f1c790ab2189ef52db27fa312a7039eabce9'}

def allowed(p):return p in SOURCES

def source(folder,phase,view,reg):
    p=f'results/E1134/v1/{view}/frame.json.gz'
    if not allowed(p) or phase not in ('producer','auditor') or reg['sources']!=SOURCES:raise PermissionError('Exact new TRAIN frame/pass scope')
    write(f'{folder}/{phase}_{view}_started.json',dict(utc=datetime.now(timezone.utc).isoformat(),source=p,sha256=SOURCES[p],new_study='E1165',original_scopes_unchanged=True))
    b=(R/p).read_bytes()
    if len(b)>16*1024**2 or hashlib.sha256(b).hexdigest()!=SOURCES[p]:raise ValueError('Original TRAIN identity/size')
    raw=gzip.decompress(b)
    if len(raw)>64*1024**2:raise ValueError('TRAIN decoded size cap')
    return json.loads(raw)

def authorize():
    reg=load(REG)
    if reg['sources']!=SOURCES or reg['producer_passes_per_file']!=1 or reg['auditor_passes_per_file']!=1:raise PermissionError('Frozen TRAIN scope/pass limits')
    check(reg['bindings']);check(load('data/metadata/E1151_model_freeze.json')['bindings'])
    return reg
