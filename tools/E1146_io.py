"""Exact f103r package and current finite source scope."""
import json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1]
def load(p):return json.loads((R/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def save(p,x):
    dest=R/p;dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
def verify(x):
    for p,h in x['bindings'].items():
        if '..' in p.split('/') or ':' in p or not p.startswith(('data/metadata/','experiments/','reports/','logs/','src/','tools/','tests/','results/E1145/','results/E1146/')):raise ValueError('Closed source refused '+p)
        assert sha(p)==h,p
def reg():
    x=load('data/metadata/E1146_preregistration.json');verify(x);assert x['source_page']=='f103r' and x['split']=='TRAIN' and load('data/metadata/folio_split.json')['f103']['split']=='train';return x

def attempt_allowed(n,received,previous=None):
    if type(n)!=int or n not in (1,2) or received:raise ValueError('Exact two attempts, no success reread')
    if n==2 and (not previous or previous.get('success') is not False or previous.get('retry_eligible') is not True):raise ValueError('Only registered final network retry, no source-gate rescue')
