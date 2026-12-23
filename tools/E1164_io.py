"""Apply existing exact human boundary, never synthesize a new human reply."""
import io,gzip,hashlib
from datetime import datetime,timezone
from tools.E1151_io import R,load,sha,write,gz,models,check
from src.statistics.prefix_count_authority import require_application
PREP='data/metadata/E1164_preparation.json';CODE='data/metadata/E1164_code_freeze.json';MODEL='data/metadata/E1164_model_freeze.json';GRANT='data/metadata/standing_reused_EVA_VAL_authority_20261031.json';APPLICATION='data/metadata/E1164_standing_authority_application.json'

def guarded(p,g,gs,c,m,a,checker):
    require_application(p,g,gs,c,m,a);checker()

def authorize():
    p=load(PREP);g=load(GRANT);a=load(APPLICATION) if (R/APPLICATION).exists() else None
    guarded(p,g,sha(GRANT),sha(CODE),sha(MODEL),a,lambda:[check(load(x)['bindings']) for x in (PREP,CODE,MODEL)])
    return p,a

def marker(folder,phase,view,p):
    if phase not in ('producer','auditor') or view not in ('ZL_EVA','IT_EVA'):raise ValueError('Exact new phase/file budget')
    source=f'results/E1111/v1/{view}/occurrences.jsonl.gz';write(f'{folder}/{phase}_{view}_source_started.json',dict(utc=datetime.now(timezone.utc).isoformat(),phase=phase,configuration=view,source=source,source_sha256=p['sources'][source],one_pass_only=True,authority='existing_standing_grant_new_frozen_study'))
    return source

def read_pass(folder,phase,view,p,a):
    require_application(p,load(GRANT),sha(GRANT),sha(CODE),sha(MODEL),a);source=marker(folder,phase,view,p)
    b=(R/source).read_bytes()
    if len(b)>16*1024**2 or hashlib.sha256(b).hexdigest()!=p['sources'][source]:raise ValueError('Original source checksum/size; no replacement')
    return gzip.GzipFile(fileobj=io.BytesIO(b),mode='rb')

def bounded(lines,cap=64*1024**2):
    total=0
    for line in lines:
        total+=len(line)
        if total>cap:raise ValueError('Original total decompressed byte cap')
        yield line
