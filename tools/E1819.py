"""Check arbitrary-position rate ceilings in native and known historical writing."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np
import scipy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1785 as reference, E1818 as family

control,bound,historical = reference.control,reference.bound,reference.historical
base,page,edits,aligned,encode = reference.base,reference.page,reference.edits,reference.aligned,reference.encode
SOURCE,NATIVE,FORMS = reference.SOURCE,reference.NATIVE,reference.FORMS
RUNTIME = family.RUNTIME
triple = family.outer.triple
OUT = 'results/E1819'
REG = 'data/metadata/E1819_registration.json'
PROTOCOL = 'experiments/E1819_HISTORICAL_PRODUCT_SUPPORT_CONTROL_PROTOCOL.md'
CODE = 'tools/E1819.py'
MARGIN = F(1,10)


def mark(stock,graph,audit,budget):
    positions = defaultdict(Counter)
    for a,b in sorted(graph):
        if len(a)==len(b):
            i, = [j for j,(x,y) in enumerate(zip(a,b,strict=True)) if x!=y]
            positions[a][i] += 1
            positions[b][i] += 1
    grid_stock = {w:tuple(w) for w in stock if sum(x>=2 for x in positions[w].values())>=2}
    cube_stock = {w:tuple(w) for w in stock if len(positions[w])>=3}
    grid = family.prior.productive(grid_stock,audit,budget)
    cube = family.cubes(cube_stock,audit,budget)
    return grid,cube


def bound_rate(pool,audit,budget):
    stock = set(pool)
    graph = reference.audit_edges(stock,budget) if audit else edits.model.edges({w:w for w in stock},False,budget)
    adjacent = reference.prior.neighbors(graph)
    grid,cube = mark(stock,graph,audit,budget)
    known = grid|cube
    total = pool.total()+len(pool)
    mass = F(sum(pool[w]+1 for w in known),total)
    p = {w:F(n+1,total) for w,n in sorted(pool.items())}
    assert sum(p.values())==1
    degree = {w:sum(p[v] for v in adjacent.get(w,())) for w in p}
    r = sum(p[w]*d for w,d in degree.items())
    w = sum(p[w]*d*d for w,d in degree.items())
    iid = r-2*w
    ceiling = max(iid,mass/8)
    assert 0<=ceiling<=F(1,8)
    return adjacent,ceiling,dict(stock=len(stock),grid=len(grid),cube=len(cube),union=len(known),
                                mass=str(mass),independent=str(iid),ceiling=str(ceiling),
                                stock_sha=sha256(encode(sorted(pool.items()))).hexdigest())


def summary(groups,seed,audit):
    n,h,w = [sum(r['counts'][i] for r in groups.values()) for i in range(3)]
    support = len(groups)>=20 and n>=10000 and h>=100 and w>=25
    out = dict(status='UNASSESSABLE',support=support,groups=len(groups),counts=[n,h,w],ledger=groups)
    if not support:
        return out
    a = {}
    for g,z in sorted(groups.items()):
        n,h,w = z['counts']
        a[g] = (F(h,2*n),F(w,n),F(z['ceiling']))
    r,w,b = [sum(z)/len(a) for z in zip(*a.values(),strict=True)]
    v = {g:(1-MARGIN)*x-2*y-z for g,(x,y,z) in a.items()}
    total = sum(v.values())
    full = total/len(v)
    omit = [(total-x)/(len(v)-1) for x in v.values()]
    bootstrap = base.reference_bootstrap if audit else base.bootstrap
    interval = bootstrap([dict(group=g,glyphs=1,gain_bits=float(x)) for g,x in v.items()],seed)['summary']
    status = 'OBSTRUCTED' if min(full,*omit)>0 and interval['low']>0 else 'OPEN'
    return out|dict(status=status,pair=float(r),double=float(w),ceiling=float(b),contrast=float(r-2*w),
                    adjusted_gap=float(full),range=[interval['low'],interval['high']],
                    deletion=[float(min(omit)),float(max(omit))],relative_gap=float((r-2*w-b)/r))


def corpus(data,labels,seed,audit,budget,checkpoint):
    counts = control.training_counts(data)
    groups = {v:{} for v in labels}
    receipts = {}
    for k in range(5):
        budget()
        model = [sum((r[i] for f,r in counts.items() if f!=k),Counter()) for i in range(2)]
        if not all(model):
            continue
        assert not ({r['group'] for r in data if r['fold']==k}&{r['group'] for r in data if r['fold']!=k})
        frames,selected = control.frame(data,model,k,audit,budget)
        receipts[str(k)] = dict(selection=selected,views={})
        cached = {}
        for v,fit,frame in zip(labels,model,frames,strict=True):
            key = tuple(sorted(fit.items()))
            if key not in cached:
                cached[key] = bound_rate(fit,audit,budget)
            graph,ceiling,receipt = cached[key]
            receipts[str(k)]['views'][v] = receipt
            assert not (groups[v].keys()&frame.keys())
            for g,pages in sorted(frame.items()):
                terms = (0,0,0)
                for rows in pages.values():
                    budget()
                    for r in triple.counts_by_center(rows,graph,audit).values():
                        terms = triple.add(terms,r)
                if terms[0]:
                    groups[v][g] = dict(counts=list(terms),ceiling=str(ceiling))
        checkpoint(dict(corpus=labels[0],fold=k,paired_positions=selected['selected']))
    return {v:summary(q,seed+i,audit) for i,(v,q) in enumerate(groups.items())},receipts


def evaluate(native_raw,historical_raw,split,folds,audit,budget,checkpoint,owned):
    native,native_lineage = control.native_positions(native_raw,split,folds,audit,budget,owned)
    if native is None:
        out = 'UNASSESSABLE_ALIGNMENT'
        return dict(outcome=out,decision=dict(status=out),views={},lineage=native_lineage)
    history,historical_lineage = control.paired_history(historical_raw,audit,budget,owned)
    a,nt = corpus(native,NATIVE,1819000,audit,budget,checkpoint)
    b,ht = corpus(history,FORMS,1819002,audit,budget,checkpoint)
    assert a[NATIVE[0]]['ledger']==a[NATIVE[1]]['ledger']
    def state(z):
        values = {r['status'] for r in z.values()}
        return 'UNASSESSABLE' if 'UNASSESSABLE' in values else next(iter(values)) if len(values)==1 else 'MIXED'
    x,y = state(a),state(b)
    out = 'NATIVE_'+x+'_HISTORICAL_'+y
    return dict(outcome=out,decision=dict(status=out,native=x,historical=y),views=a|b,
                training=dict(native=nt,historical=ht),native_lineage=native_lineage,
                historical_lineage=historical_lineage)


def qualify():
    grid = {'d'+a+b+'o' for a,b in product('aeo','dlr')}
    cube = {'a'+a+b+c+'n' for a,b,c in product('ao','dl','er')}
    for stock in (grid|cube|{'ddd','aoeon'},(grid|cube)-{'dado','aaden'}):
        forms = {w:tuple(w) for w in stock}
        graph = edits.model.edges({w:w for w in stock})
        for audit in (False,True):
            a,b = mark(stock,graph,audit,lambda:None)
            assert a==family.prior.productive(forms,audit,lambda:None)
            assert b==family.cubes(forms,audit,lambda:None)
    lines = [Counter(aa=1),Counter(ab=1),Counter(ac=1)]
    edges = reference.prior.neighbors(edits.model.edges({w:w for w in ('aa','ab','ac')}))
    for audit in (False,True):
        totals = [sum(x) for x in zip(*triple.counts_by_center(lines,edges,audit).values(),strict=True)]
        assert totals==[3,6,3]
        q = {f'G{i}':dict(counts=[1000,200,30],ceiling='1/50') for i in range(20)}
        assert summary(q,1819000,audit)['status']=='OBSTRUCTED'
        for z in q.values():
            z['ceiling'] = '1/25'
        assert summary(q,1819000,audit)['status']=='OPEN'


def run_once(native_source,historical_source,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress, (
             ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            def log_pass(source,role):
                path,digest = source
                budget()
                assert path not in consumed
                journal.write(encode(dict(path=path,sha256=digest,role=role)))
                journal.flush()
                consumed.append(path)
            log_pass(native_source,'DERIVED_TRAIN')
            raw = edits.read_archive(*native_source,True)
            log_pass(historical_source,'DERIVED_PAIRED_HISTORICAL')
            paired = historical.historical.read(*historical_source)
            result = evaluate(raw,paired,split,folds,audit,budget,checkpoint,owned)
        budget()
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   freeze=freeze,consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    p,q = out+'/invented_train.jsonl.gz',out+'/invented_historical.jsonl.gz'
    with gzip.open(ROOT/p,'xb') as f:
        for row,split,folds in bound.fixture():
            f.write(encode(row))
    with gzip.open(ROOT/q,'xb') as f:
        for row in control.fixture_history():
            f.write(encode(row))
    for audit in (False,True):
        receipt = run_once((p,base.sha(p)),(q,base.sha(q)),split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert r['historical_lineage']['statuses']['accepted']==59158
    assert set(r['views'])==set(NATIVE+FORMS) and all(len(z)==5 for z in r['training'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['necessary pruning matches exhaustive shape support','independent center geometry',
                'relative margin decision','full invented four-reading audit']))
    print(out+'/qualification.json')


def main():
    runtime = dict(interpreter=Path(sys.executable).relative_to(ROOT).as_posix(),
                   python=sys.version.split()[0],numpy=np.__version__,scipy=scipy.__version__)
    assert base.load(RUNTIME)==runtime
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and not (SOURCE.keys()&reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(
        ['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    native_source = next((k,v) for k,v in SOURCE.items() if k not in historical.SOURCE)
    historical_source = next(iter(historical.SOURCE.items()))
    print(json.dumps(run_once(native_source,historical_source,split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
