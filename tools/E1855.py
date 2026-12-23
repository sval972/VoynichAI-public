"""Test coupling of body and final unfamiliarity with fixed page inventories."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import permutations
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1847 as earlier

base,page,edits,aligned,encode = earlier.base,earlier.page,earlier.edits,earlier.aligned,earlier.encode
SOURCE = earlier.native.SOURCE
OUT = 'results/E1855'
REG = 'data/metadata/E1855_registration.json'
PROTOCOL = 'experiments/E1855_WITHIN_LINE_NOVELTY_COUPLING_PROTOCOL.md'
CODE = 'tools/E1855.py'


def fit(entries,audit):
    total = Counter()
    folds = defaultdict(Counter)
    for row in entries.values():
        words = row['tokens']
        total.update(words)
        folds[row['fold']].update(words)
    stocks = {k:total-z for k,z in folds.items()}
    ns = {k:z.total() for k,z in stocks.items()}
    assert len(ns)==5 and min(ns.values())>=earlier.WORD_BUDGET
    cache = defaultdict(dict)
    def probability(f,w):
        n = stocks[f][w]
        if n not in cache[f]:
            cache[f][n] = earlier.absence(ns[f],n,earlier.WORD_BUDGET,audit)
        return cache[f][n]
    return probability,ns


def score_page(lines,q):
    groups = {r['group'] for r in lines}
    folds = {r['fold'] for r in lines}
    assert len(groups)==len(folds)==1
    group,f = next(iter(groups)),next(iter(folds))
    samples = defaultdict(list)
    candidates = []
    for r in lines:
        words,units = r['tokens'],r['units']
        widths = [(len(w),len(u)) for w,u in zip(words,units,strict=True)]
        body = []
        for j in range(1,len(words)-1):
            key = (j==1,widths[j])
            value = q(f,words[j])
            body.append((key,value))
            samples[key].append(value)
        assert body
        band = 0 if len(words)<=5 else 1 if len(words)<=8 else 2
        candidates.append((widths[-1],band,q(f,words[-1]),body))
    base = {k:fsum(z)/len(z) for k,z in samples.items()}
    return group,[(width,band,a,fsum(v-base[k] for k,v in b)/len(b)) for width,band,a,b in candidates]


def covariance(pairs,audit):
    finals,body = zip(*pairs,strict=True)
    n = len(pairs)
    a,b = fsum(finals)/n,fsum(body)/n
    if audit:
        score = fsum(x*y for x,y in pairs)/n-a*b
    else:
        score = fsum((x-a)*(y-b) for x,y in pairs)/n
    return score,a,b


def collect(pages,condition_band,audit,budget):
    groups = defaultdict(list)
    counts = Counter()
    for p,(g,lines) in sorted(pages.items()):
        budget()
        cells = defaultdict(list)
        for width,band,a,b in lines:
            cells[width,band if condition_band else None].append((a,b))
        for (width,band),pairs in sorted(cells.items()):
            counts['cells'] += 1
            counts['lines'] += len(pairs)
            a,b = zip(*pairs,strict=True)
            if len(pairs)<2:
                counts['singleton_cells'] += 1
                continue
            if min(max(a)-min(a),max(b)-min(b))<=1e-12:
                counts['constant_cells'] += 1
                continue
            score,final,body = covariance(pairs,audit)
            groups[g].append(dict(page=p,width=width,band=band,n=len(pairs),score=score,final=final,body=body))
    return groups,dict(counts)


def summarize(groups,seed,audit):
    n = len(groups)
    cells = sum(map(len,groups.values()))
    lines = sum(r['n'] for z in groups.values() for r in z)
    support = n>=20 and cells>=40 and lines>=120
    out = dict(groups=n,informative_cells=cells,informative_lines=lines,support=support,
               status='UNASSESSABLE',ledger=groups)
    if n<2:
        return out
    means = {k:{g:fsum(r['n']*r[k] for r in z)/sum(r['n'] for r in z) for g,z in groups.items()}
             for k in ('score','final','body')}
    s,_ = earlier.effect(means['score'],seed,audit)
    status = 'UNASSESSABLE'
    if support:
        status = 'OPEN'
        if min(s['mean'],*s['deletion'])>.005 and s['range'][0]>0:
            status = 'POSITIVE'
        elif max(s['mean'],*s['deletion'])<-.005 and s['range'][1]<0:
            status = 'NEGATIVE'
    return out|s|dict(status=status,final_mean=fsum(means['final'].values())/n,body_mean=fsum(means['body'].values())/n)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for i,(v,records) in enumerate(entries.items()):
        q,ns = fit(records,audit)
        by_page = defaultdict(list)
        for row in records.values():
            by_page[row['page']].append(row)
        pages = {}
        for f,n in sorted(ns.items()):
            budget()
            selected = {p:score_page(z,q) for p,z in by_page.items() if z[0]['fold']==f}
            pages.update(selected)
            checkpoint(dict(view=v,fold=f,scored_pages=len(selected),fitting_words=n))
        for j,k in enumerate(('PRIMARY','BAND')):
            groups,counts = collect(pages,bool(j),audit,budget)
            z = summarize(groups,1855000+2*i+j,audit)
            views[v+'_'+k] = z|dict(coverage=counts)
            checkpoint(dict(view=v,panel=k,groups=z['groups'],support=z['support']))
    def verdict(panel):
        states = {z['status'] for k,z in views.items() if k.endswith(panel)}
        if len(states)==1:
            return next(iter(states))
        return 'UNASSESSABLE' if 'UNASSESSABLE' in states else 'OPEN'
    state = 'LINE_NOVELTY_COUPLING_'+verdict('_PRIMARY')
    return dict(outcome=state,decision=dict(status=state,band=verdict('_BAND')),
                views=views,source_policy_counts=policy)


def qualify():
    pairs = [(0,0),(F(1,3),1),(F(3,4),F(1,3)),(1,1)]
    actual = sum(a*b for a,b in pairs)/4
    refs = [sum(a*b for (a,_),b in zip(pairs,z,strict=True))/4 for z in permutations([b for _,b in pairs])]
    exact = actual-sum(refs)/len(refs)
    for audit in (False,True):
        assert abs(covariance(pairs,audit)[0]-float(exact))<1e-14
        lines = [dict(group='g',fold=0,tokens=['abc',x,y,z],units=['abc',x,y,z])
                 for x,y,z in [('x','b','f'),('a','c','g')]]
        q = lambda _,w: dict(x=.5,b=.2,f=.4,a=.3,c=.6,g=.8)[w]
        _,z = score_page(lines,q)
        assert len(z)==2 and abs(z[0][-1]+.05)<1e-12 and abs(z[1][-1]-.05)<1e-12
        for x,want in ((.05,'POSITIVE'),(-.05,'NEGATIVE'),(0.,'OPEN')):
            p = dict(n=3,score=x,final=.2,body=.02)
            groups = {str(i):[p,p] for i in range(20)}
            assert summarize(groups,1855000,audit)['status']==want


fixture = earlier.native.fixture



def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path,'xb') as f:
            for r,split,folds in fixture():
                f.write(encode(r))
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        r = base.readgz(out+'/producer.json.gz')
        assert len(r['views'])==4 and all(p['coverage']['lines'] for p in r['views'].values())
        assert any(p['informative_lines'] for p in r['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact permutation expectation','width and role matched body centering','both directions and null case','both full invented phases']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and not (SOURCE.keys()&reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
