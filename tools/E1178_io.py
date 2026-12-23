"""New three-source derived TRAIN scope; never follow historical binding maps."""
import json,gzip,hashlib
from pathlib import Path
from tools.E1171 import load,write,sha,readgz
from tools.E1176_io import validate_frame
R=Path(__file__).resolve().parents[1]
REG='data/metadata/E1178_preregistration.json';OUT='results/E1178'
MODEL='results/E1151_preparation/TRAIN_models.json.gz'
SOURCES={MODEL:'8d82bb2b8d3bdf33e0ea0e392ccfb08d52699215535b4caad85548cdd2aa0fcf','results/E1165/v1/ZL_EVA/frame.json.gz':'5fa1f5af7e1fbd2780a3257f7e070f35063bf9006af088bbf8bc8cdb2b4fc22c','results/E1165/v1/IT_EVA/frame.json.gz':'420a1d9b40f2d567a3162ed66ba65b7e21359dbf8f193939e144707b6722b72b'}
VIEWS=('ZL_EVA','IT_EVA');ALPHABET=tuple('abcdefghijklmnopqrstuvxyz')
def check(bindings):
    for path,h in bindings.items():
        if path in SOURCES or path.startswith(('data/raw/','data/processed/','data/images/','results/E1111/','results/E1117/')):raise PermissionError('No source/protected bodies in code check')
        assert sha(path)==h,path
def authorize():
    r=load(REG);assert r['sources']==SOURCES and r['passes_per_file']==dict(producer=1,auditor=1) and r['qualification']['feasible'];check(r['bindings']);return r
class Reader:
    def __init__(self,phase,reg):
        assert phase in ('producer','auditor') and reg['sources']==SOURCES;self.seen=set();self.total=0
        write(f'{OUT}/{phase}_sources_started.json',dict(study='E1178',phase=phase,sources=SOURCES,one_pass_each=True,unused_retired_on_failure=True))
    def read(self,p):
        if p not in SOURCES or p in self.seen:raise PermissionError('Unlisted/repeated input')
        self.seen.add(p);q=(R/p).resolve();assert q.is_relative_to(R);b=q.read_bytes();assert len(b)<=16*1024**2 and hashlib.sha256(b).hexdigest()==SOURCES[p]
        data=gzip.decompress(b);assert len(data)<=64*1024**2;self.total+=len(data);assert self.total<=256*1024**2;return json.loads(data)
def near(a,b,path='root'):
    if isinstance(a,dict):
        assert isinstance(b,dict) and a.keys()==b.keys(),path
        for k in a:near(a[k],b[k],path+'.'+k)
    elif isinstance(a,list):
        assert isinstance(b,list) and len(a)==len(b),path
        for i,(x,y) in enumerate(zip(a,b)):near(x,y,path+f'[{i}]')
    elif isinstance(a,float):
        tol=1e-10 if any(k in path for k in ('draws','summary','gain_bits')) else 1e-8 if any(k in path for k in ('group','total','telescoping','filter_log')) else 1e-9
        assert isinstance(b,(int,float)) and abs(a-b)<=tol,(path,a,b,tol)
    else:assert a==b,(path,a,b)
