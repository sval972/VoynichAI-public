"""Scope-first authorization and exclusive per-source pass markers."""
import json,hashlib,gzip
from pathlib import Path
from datetime import datetime,timezone
from src.statistics.shared_count_transport import require_scope,project
R=Path(__file__).resolve().parents[1]
PREP='data/metadata/shared_count_transport_preparation.json';CODE='data/metadata/shared_count_transport_code_freeze.json';TRAIN='data/metadata/shared_count_transport_TRAIN_freeze.json';APPROVAL='data/metadata/shared_count_transport_human_approval.json'
def load(p):return json.loads((R/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def write(p,x):
    with (R/p).open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
def check(bindings):
    for p,h in bindings.items():assert sha(p)==h,p
def guarded_check(prep,code_sha,train_sha,approval,checker):
    require_scope(prep,code_sha,train_sha,approval);checker();return True
def authorize():
    prep=load(PREP);approval=load(APPROVAL) if (R/APPROVAL).exists() else None
    def checker():
        check(load(CODE)['bindings']);check(load(TRAIN)['bindings']);check(prep['bindings'])
    guarded_check(prep,sha(CODE),sha(TRAIN),approval,checker)
    return prep,approval
def begin_pass(folder,phase,view,authorized,source_path,source_sha):
    if authorized is not True:raise PermissionError('No exact authorization; no pass marker or source open')
    if phase not in ('producer','auditor') or view not in ('ZL_EVA','IT_EVA'):raise ValueError('Exact frozen pass type')
    path=folder/f'{phase}_{view}_source_started.json'
    with path.open('x',encoding='utf-8') as f:json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),phase=phase,configuration=view,source_path=source_path,source_sha256=source_sha,one_pass_only=True,prefix_projection_only=True),f,indent=2);f.write('\n')
def gzwrite(p,x):
    with (R/p).open('xb') as f:f.write(gzip.compress(json.dumps(x,separators=(',',':')).encode(),mtime=0))
def gzload(p):return json.load(gzip.open(R/p,'rt',encoding='utf-8'))
