"""Frozen TRAIN anchor study; reuse established bounded artifact/source I/O."""
from pathlib import Path
import sys,json,gzip,hashlib,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1171 import load,sha,check,write,readgz
from tools.audit_E1141 import near_tree
from src.statistics import within_word_anchor as u
REG='data/metadata/E1172_preregistration.json';OUT='results/E1172'
SOURCES={
'ZL_EVA':('results/E1165/v1/ZL_EVA/frame.json.gz','5fa1f5af7e1fbd2780a3257f7e070f35063bf9006af088bbf8bc8cdb2b4fc22c'),
'IT_EVA':('results/E1165/v1/IT_EVA/frame.json.gz','420a1d9b40f2d567a3162ed66ba65b7e21359dbf8f193939e144707b6722b72b')}
def authorize():
    x=load(REG);check(x['bindings']);assert x['sources']=={v:list(s) for v,s in SOURCES.items()} and x['passes_per_file']==dict(producer=1,auditor=1);return x
def source(phase,view):
    assert phase in ('producer','auditor') and view in SOURCES;p,h=SOURCES[view]
    write(f'{OUT}/{phase}_{view}_source_started.json',dict(path=p,sha256=h,new_scope='E1172',old_scopes_unchanged=True))
    b=(R/p).read_bytes();assert len(b)<=16*1024**2 and hashlib.sha256(b).hexdigest()==h
    raw=gzip.decompress(b);assert len(raw)<=64*1024**2;return json.loads(raw)

def main(audit=False):
    start=time.monotonic();authorize();phase='auditor' if audit else 'producer'
    if audit:check(load(f'{OUT}/production_freeze.json')['bindings'])
    def budget():assert time.monotonic()-start<300 and sum(p.stat().st_size for p in (R/OUT).rglob('*') if p.is_file())<128*1024**2,'Frozen cost cap'
    def output(p,d,z=False):
        if audit:near_tree(json.loads(json.dumps(d)),readgz(p) if z else load(p))
        else:write(p,d,z)
        budget()
    try:
        split=load('data/metadata/folio_split.json');datasets={};supports={};totals=0;results={}
        for view in SOURCES:
            rows=u.frame(source(phase,view),split,view);ee,words,vocab=u.events(rows,oracle=audit);datasets[view]=(rows,ee,words,vocab);supports[view]=u.support(ee);totals+=len(words)
            output(f'{OUT}/v1/{view}/events.json.gz',dict(rows=rows,events=ee,words=words,support=supports[view]),True)
        assert totals==19933
        if not all(s['ready'] for s in supports.values()):outcome='UNASSESSABLE_SUPPORT'
        else:
            for vi,(view,(rows,ee,words,vocab)) in enumerate(datasets.items()):
                predicted,fits=u.predict(ee,words,vocab,audit,budget);output(f'{OUT}/v1/{view}/fits.json.gz',fits,True);output(f'{OUT}/v1/{view}/predictions.json.gz',predicted,True)
                summary=u.summarize(predicted,{r['group'] for r in rows},1172000+vi,oracle=audit);output(f'{OUT}/v1/{view}/bootstrap.json.gz',summary,True);results[view]=summary
                print(phase,view,{m:{k:{a:b for a,b in c.items() if a!='draws'} for k,c in d['contrasts'].items()} for m,d in summary['masks'].items()},'seconds',round(time.monotonic()-start,3),flush=True)
            outcome=u.decision(results)
        summary=dict(outcome=outcome,support=supports,results={v:{m:{k:{a:b for a,b in c.items() if a!='draws'} for k,c in d['contrasts'].items()} for m,d in r['masks'].items()} for v,r in results.items()},conditional_internal_only=True,full_word_probability_claim=False)
        receipt=dict(outcome=outcome,seconds=time.monotonic()-start,words=totals,events=sum(len(d[1]) for d in datasets.values()),source_passes=2,new_fits=len(results)*5)
        if audit:near_tree(summary,load(f'{OUT}/v1/summary.json'));write(f'{OUT}/audit.json',dict(audit='PASS',**receipt))
        else:
            write(f'{OUT}/v1/summary.json',summary);write(f'{OUT}/v1/complete.json',receipt);write(f'{OUT}/production_freeze.json',dict(bindings={p.relative_to(R).as_posix():sha(p.relative_to(R)) for p in (R/f'{OUT}/v1').rglob('*') if p.is_file()}))
        print('E1172',phase,outcome,flush=True)
    except BaseException as e:
        write(f'{OUT}/{phase}_original_failure.json',dict(type=type(e).__name__,message=str(e),original_partial=True,seconds=time.monotonic()-start,unused_passes_retired=True));raise
if __name__=='__main__':main(audit='--audit' in sys.argv)
