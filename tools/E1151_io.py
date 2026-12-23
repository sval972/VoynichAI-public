"""New scope guards; frozen parameter bundle only. Old budgets remain closed."""
import json,gzip,hashlib,io
from pathlib import Path
from datetime import datetime,timezone
from src.statistics.noninitial_transport import require_scope
R=Path(__file__).resolve().parents[1]
PREP='data/metadata/E1151_preparation.json';CODE='data/metadata/E1151_code_freeze.json';MODEL='data/metadata/E1151_model_freeze.json';APPROVAL='data/metadata/E1151_human_approval.json'
def load(p):return json.loads((R/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def write(p,x,compressed=False):
    path=R/p;path.parent.mkdir(parents=True,exist_ok=True);b=(json.dumps(x,separators=(',',':'),ensure_ascii=True)+'\n').encode()
    with path.open('xb') as f:f.write(gzip.compress(b,mtime=0) if compressed else b)
def gz(p):return json.loads(gzip.decompress((R/p).read_bytes()))
def check(d):
    for p,h in d.items():
        if p.startswith(('results/E1111/','results/E1117/','results/E1135/','data/raw/','data/processed/','data/images/')):raise PermissionError('Protected original refused by freeze checker')
        if sha(p)!=h:raise ValueError('Binding mismatch '+p)
def guarded(prep,code_sha,model_sha,approval,checker):
    require_scope(prep,code_sha,model_sha,approval);checker()
def authorize():
    p=load(PREP);a=load(APPROVAL) if (R/APPROVAL).exists() else None
    guarded(p,sha(CODE),sha(MODEL),a,lambda:[check(load(x)['bindings']) for x in (PREP,CODE,MODEL)])
    return p,a
def read_pass(folder,phase,view,p,a):
    require_scope(p,sha(CODE),sha(MODEL),a)
    if phase not in ('producer','auditor') or view not in ('ZL_EVA','IT_EVA'):raise ValueError('Frozen pass')
    source=f'results/E1111/v1/{view}/occurrences.jsonl.gz'
    write(f'{folder}/{phase}_{view}_started.json',dict(utc=datetime.now(timezone.utc).isoformat(),phase=phase,source=source,source_sha256=p['sources'][source],one_pass_only=True))
    b=(R/source).read_bytes() # exactly one compressed file read per phase, after exclusive marker
    if len(b)>16*1024**2 or hashlib.sha256(b).hexdigest()!=p['sources'][source]:raise ValueError('Original source checksum/size')
    return gzip.GzipFile(fileobj=io.BytesIO(b),mode='rb')
def models():return gz('results/E1151_preparation/TRAIN_models.json.gz')['models']
