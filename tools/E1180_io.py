"""Exclusive new stage scopes; no historical binding traversal or protected input."""
import json,gzip,hashlib
from pathlib import Path
from tools.E1171 import load,write,sha,readgz
from tools.E1176_io import validate_frame
R=Path(__file__).resolve().parents[1]
VIEWS=('ZL_EVA','IT_EVA');ALPHABET=tuple('abcdefghijklmnopqrstuvxyz')
MODEL='results/E1151_preparation/TRAIN_models.json.gz'
ORIGINAL={MODEL:'8d82bb2b8d3bdf33e0ea0e392ccfb08d52699215535b4caad85548cdd2aa0fcf','results/E1165/v1/ZL_EVA/frame.json.gz':'5fa1f5af7e1fbd2780a3257f7e070f35063bf9006af088bbf8bc8cdb2b4fc22c','results/E1165/v1/IT_EVA/frame.json.gz':'420a1d9b40f2d567a3162ed66ba65b7e21359dbf8f193939e144707b6722b72b'}
BASE='results/E1180'
def check(bindings):
    for p,h in bindings.items():
        if p in ORIGINAL or p.startswith(('data/raw/','data/processed/','data/images/','results/E1111/','results/E1117/')):raise PermissionError('No original/protected payload in code check')
        assert sha(p)==h,p
def authorize(stage):
    r=load(f'data/metadata/E1180_{stage}_registration.json');assert r['stage']==stage and r['passes_per_file']==dict(producer=1,auditor=1);check(r['bindings'])
    if stage=='source':assert r['sources']==ORIGINAL
    elif stage=='cost':assert set(r['sources'])=={BASE+'/source/v1/cost_packet.json.gz'}
    elif stage=='native':assert set(r['sources'])=={BASE+'/source/v1/models_extended.json.gz',*[BASE+f'/source/v1/{v}/G_records.json.gz' for v in VIEWS]} and r['cost_qualified']
    else:raise PermissionError('Unknown stage')
    return r
class Reader:
    def __init__(self,stage,phase,reg):
        assert phase in ('producer','auditor');self.sources=reg['sources'];self.seen=set();self.total=0
        write(f'{BASE}/{stage}/{phase}_sources_started.json',dict(study='E1180',stage=stage,phase=phase,sources=self.sources,one_pass_each=True,unused_retired_on_failure=True))
    def read(self,p):
        if p not in self.sources or p in self.seen:raise PermissionError('Unlisted/repeated payload')
        self.seen.add(p);q=(R/p).resolve();assert q.is_relative_to(R);b=q.read_bytes();assert len(b)<=16*1024**2 and hashlib.sha256(b).hexdigest()==self.sources[p]
        raw=gzip.decompress(b);assert len(raw)<=64*1024**2;self.total+=len(raw);assert self.total<=256*1024**2;return json.loads(raw)
def near(a,b,path='root'):
    if isinstance(a,dict):
        assert isinstance(b,dict) and a.keys()==b.keys(),path
        for k in a:near(a[k],b[k],path+'.'+k)
    elif isinstance(a,list):
        assert isinstance(b,list) and len(a)==len(b),path
        for i,(x,y) in enumerate(zip(a,b)):near(x,y,path+f'[{i}]')
    elif isinstance(a,float):
        tol=1e-10 if any(x in path for x in ('bootstrap','summary','gain_bits')) else 1e-8 if any(x in path for x in ('group','polynomial','gamma','weighted','probabilities')) else 1e-9
        assert isinstance(b,(int,float)) and (a==b or abs(a-b)<=tol),(path,a,b,tol)
    else:assert a==b,(path,a,b)
def project(rows):
    return [dict(**{k:r[k] for k in ('source_index','locus','page','group','fold')},analysis_role='train',G_tail=r['line'].split(' ',1)[1].replace(' ',''),glyphs=len(r['line'].split(' ',1)[1].replace(' ',''))) for r in rows]
def validate_G(rows,split,folds):
    seen=set();loci=set()
    for r in rows:
        assert set(r)=={'source_index','locus','page','group','fold','analysis_role','G_tail','glyphs'}
        assert split[r['group']]['split']=='train' and r['page'] in split[r['group']]['pages'] and r['analysis_role']=='train' and r['fold']==folds[r['group']]
        assert r['source_index'] not in seen and r['locus'] not in loci;seen.add(r['source_index']);loci.add(r['locus'])
        assert 2<=len(r['G_tail'])==r['glyphs']<=4096 and set(r['G_tail'])<=set(ALPHABET)
    return dict(lines=len(rows),groups=len({r['group'] for r in rows}),glyphs=sum(r['glyphs'] for r in rows),max_glyphs=max(r['glyphs'] for r in rows))
