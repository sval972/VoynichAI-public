"""New three-file TRAIN scope; no original corpus or inherited verifier follows."""
import sys,json,gzip,hashlib,time
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1171 import load,write,sha,readgz
REG='data/metadata/E1176_v2_preregistration.json';OUT='results/E1176_v2'
MODEL='results/E1151_preparation/TRAIN_models.json.gz';VIEWS=('ZL_EVA','IT_EVA')
SOURCES={MODEL:'8d82bb2b8d3bdf33e0ea0e392ccfb08d52699215535b4caad85548cdd2aa0fcf','results/E1165/v1/ZL_EVA/frame.json.gz':'5fa1f5af7e1fbd2780a3257f7e070f35063bf9006af088bbf8bc8cdb2b4fc22c','results/E1165/v1/IT_EVA/frame.json.gz':'420a1d9b40f2d567a3162ed66ba65b7e21359dbf8f193939e144707b6722b72b'}

def check(bindings):
    for p,h in bindings.items():
        if p in SOURCES or p.startswith(('data/raw/','data/processed/','data/images/','results/E1111/','results/E1117/')):raise PermissionError('No original-source/protected body in code verifier')
        assert sha(p)==h,p

def authorize():
    reg=load(REG);assert reg['version']==2 and reg['sources']==SOURCES and reg['passes_per_file']==dict(producer=1,auditor=1);check(reg['bindings']);return reg

class Reader:
    def __init__(self,phase,reg):
        assert phase in ('producer','auditor') and reg['sources']==SOURCES;self.seen=set();self.total=0
        write(f'{OUT}/{phase}_sources_started.json',dict(study='E1176',version=2,phase=phase,sources=SOURCES,one_pass_reserved_each=True,unused_slots_retired_on_failure=True,old_scopes_unchanged=True))
    def read(self,p):
        if p not in SOURCES or p in self.seen:raise PermissionError('No unlisted or repeated source pass')
        self.seen.add(p);q=(R/p).resolve();assert q.is_relative_to(R.resolve());b=q.read_bytes();assert len(b)<=16*1024**2 and hashlib.sha256(b).hexdigest()==SOURCES[p]
        raw=gzip.decompress(b);assert len(raw)<=64*1024**2;self.total+=len(raw);assert self.total<=256*1024**2;return json.loads(raw)

def validate_frame(rows,split,folds,alphabet):
    ids=set();loci=set();gs={}
    for r in rows:
        assert split[r['group']]['split']=='train' and r['page'] in split[r['group']]['pages'] and r.get('analysis_role','train')=='train'
        assert r['fold']==folds[r['group']] and type(r['source_index'])is int and r['source_index']>=0
        assert r['source_index'] not in ids and r['locus'] not in loci;ids.add(r['source_index']);loci.add(r['locus'])
        assert r['group'] not in gs or gs[r['group']]==r['fold'];gs[r['group']]=r['fold']
        ws=r['line'].split(' ');assert 3<=len(ws)==r['K']<=64 and sum(map(len,ws))==r['glyphs'] and len(r['line'])<=4096
        assert all(w and len(w)<=64 and set(w)<=set(alphabet) for w in ws)
    return dict(lines=len(rows),groups=len(gs),words=sum(r['K'] for r in rows))

def near(a,b,path='root'):
    if isinstance(a,dict):
        assert isinstance(b,dict) and set(a)==set(b),path
        for k,v in a.items():near(v,b[k],path+'.'+k)
    elif isinstance(a,(list,tuple)):
        assert isinstance(b,(list,tuple)) and len(a)==len(b),path
        for i,(x,y) in enumerate(zip(a,b)):near(x,y,path+'['+str(i)+']')
    elif isinstance(a,float):
        tol=1e-10
        if 'first_probabilities' in path or 'filter_probabilities' in path:tol=1e-11
        elif 'filter_log_weights' in path or 'direct_' in path or 'component_totals' in path:tol=1e-8
        elif 'word_records' in path and ('logp' in path or 'component_logs' in path):tol=1e-9
        elif 'logp' in path:tol=1e-8
        assert isinstance(b,(int,float)) and abs(a-b)<=tol,(path,a,b,tol)
    else:assert a==b,(path,a,b)
