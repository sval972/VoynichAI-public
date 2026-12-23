"""Bound two-site product families using complete multi-option spelling support."""
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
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
from tools import E1815 as prior

outer,geometry = prior.outer,prior.geometry
base,page,edits,aligned,encode = prior.base,prior.page,prior.edits,prior.aligned,prior.encode
matched,bound,units = prior.matched,prior.bound,prior.units
SOURCE,RUNTIME,SCALE = prior.SOURCE,prior.RUNTIME,prior.SCALE
OUT = 'results/E1817'
REG = 'data/metadata/E1817_registration.json'
PROTOCOL = 'experiments/E1817_COMPLETE_MULTI_OPTION_SUPPORT_PROTOCOL.md'
CODE = 'tools/E1817.py'
MARGIN = outer.MATCH+2*outer.MARGIN


def productive(forms,audit,budget):
    buckets = defaultdict(lambda:defaultdict(dict))
    for w,z in sorted(forms.items()):
        for i,j in combinations(range(len(z)),2):
            if audit:
                remainder = tuple(x for k,x in enumerate(z) if k not in (i,j))
                buckets[i,j,remainder][z[j]][z[i]] = w
            else:
                remainder = z[:i]+z[i+1:j]+z[j+1:]
                buckets[i,j,remainder][z[i]][z[j]] = w
    used = set()
    for k,table in enumerate(buckets.values()):
        if k%128==0:
            budget()
        rows = [row for row in table.values() if len(row)>=3]
        for a,b,c in combinations(rows,3):
            shared = a.keys()&b.keys()&c.keys()
            if len(shared)>=3:
                used.update(row[w] for row in (a,b,c) for w in shared)
    return used


def ceiling(law,forms,adjacency,audit,budget):
    weights = {w:max(1,round(x*outer.fixed.relaxed.SCALE)) for w,x in law.items()}
    total = sum(weights.values())
    stock = {w:forms[w] for w in weights}
    selected = productive(stock,audit,budget)
    mass = F(sum(weights[w] for w in selected),total)
    p = {w:F(x,total) for w,x in weights.items()}
    d = {w:sum(p.get(v,0) for v in adjacency.get(w,())) for w in p}
    s,r,w = sum(x*x for x in p.values()),sum(p[u]*d[u] for u in p),sum(p[u]*d[u]**2 for u in p)
    iid = r-2*w
    upper = max(iid,mass/8)
    assert 0<=mass<=1 and 0<=upper<=F(1,8)
    receipt = dict(stock=len(weights),productive=len(selected),mass=str(mass),independent=str(iid),
                   upper=str(upper),productive_sha=sha256(encode(sorted(selected))).hexdigest(),
                   weight_sha=sha256(encode(sorted(weights.items()))).hexdigest())
    return outer.quantize([(s,r,w)])[0],upper,receipt


def fits(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    group_folds = {}
    for rs in rows.values():
        for r in rs:
            assert group_folds.setdefault(r['group'],r['fold'])==r['fold']
    rates,receipts = {},{}
    for k in sorted(set(group_folds.values())):
        budget()
        model = {}
        for v,rs in rows.items():
            build = [r for r in rs if r['fold']!=k]
            assert not ({r['group'] for r in build}&{r['group'] for r in rs if r['fold']==k})
            model[v],_ = matched.prior.fit(build,audit,budget)
        stock = set.intersection(*(f['stock'] for f in model.values()))
        eva = edits.model.edges({w:w for w in stock},audit,budget)
        rates[k],receipts[str(k)] = {},{}
        for v,rs in rows.items():
            atoms = units.atomic_map(rs,entries[v],stock,k,audit)
            sta,collisions = units.atomic_edges(atoms,audit,budget)
            assert not collisions
            p = units.learned.marginal(model[v],stock,audit)
            rates[k][v],receipts[str(k)][v] = {},{}
            for m,forms,graph in zip(outer.MODES,({w:tuple(w) for w in stock},atoms),(eva,sta),strict=True):
                adjacency = units.prior.neighbors(graph)
                rates[k][v][m],receipts[str(k)][v][m] = {},[]
                for c,law in sorted(p.items()):
                    budget()
                    iid,limit,receipt = ceiling(law,forms,adjacency,audit,budget)
                    rates[k][v][m][c] = iid,limit,F(receipt['mass']),F(receipt['independent'])
                    receipts[str(k)][v][m].append(dict(cell=list(c),**receipt))
        checkpoint(dict(fold=k,known_types=len(stock)))
    return rates,group_folds,receipts,policy


def panel(rows,audit):
    weights,actual = outer.weighted(rows)
    observed = actual[1]-2*actual[2]
    upper = sum(w*F(r['ceiling']) for w,r in zip(weights,rows,strict=True))
    active = sum(w*F(r['mass']) for w,r in zip(weights,rows,strict=True))
    reference = sum(w*max(0,F(r['independent'])) for w,r in zip(weights,rows,strict=True))
    if audit:
        by_group = defaultdict(list)
        for r in rows:
            by_group[r['group']].append(r)
        terms = [sum(r['counts'][0]*F(r['ceiling']) for r in z)/sum(r['counts'][0] for r in z)
                 for z in by_group.values()]
        assert sum(terms)/len(terms)==upper
    gap = observed-upper
    return dict(status='OBSTRUCTED' if gap>MARGIN+outer.GUARD else 'OPEN',
                observed=str(observed),ceiling=str(upper),gap=str(gap),
                productive_mass=str(active),iid_ceiling=str(reference))


def evaluate(raw,record,split,folds,audit,budget,checkpoint,owned):
    rates,group_folds,fit,policy = fits(raw,split,folds,audit,budget,checkpoint,owned)
    if not owned:
        assert record['outcome']=='UNRESOLVED_DOUBLE_EDIT_CAPACITY'
    views = {}
    for v,q in record['views'].items():
        views[v] = {}
        for m,z in q.items():
            rows = []
            for r in z['ledger']:
                iid,limit,mass,contrast = rates[group_folds[r['group']]][v][m][tuple(r['cell'])]
                assert iid==r['law'][0]
                rows.append(r|dict(ceiling=str(limit),mass=str(mass),independent=str(contrast)))
            assert z['counts']==[sum(r['counts'][i] for r in rows) for i in range(4)]
            groups = sorted({r['group'] for r in rows})
            assert len(groups)==z['groups']
            panels = {}
            if z['support']:
                for g in (None,*groups):
                    budget()
                    panels[g or 'FULL'] = panel([r for r in rows if r['group']!=g],audit)
            views[v][m] = dict(support=z['support'],groups=len(groups),counts=z['counts'],panels=panels,ledger=rows)
            checkpoint(dict(view=v,mode=m,panels=len(panels)))
    all_views = [z for q in views.values() for z in q.values()]
    states = {p['status'] for z in all_views for p in z['panels'].values()}
    out = 'UNASSESSABLE_MULTI_OPTION_CAPACITY'
    if all(z['support'] for z in all_views):
        out = 'MIXED_MULTI_OPTION_CAPACITY'
        if states=={'OBSTRUCTED'}:
            out = 'MULTI_OPTION_SUPPORT_OBSTRUCTED_ALL'
        elif states=={'OPEN'}:
            out = 'MULTI_OPTION_SUPPORT_OPEN_ALL'
    return dict(outcome=out,decision=dict(status=out),views=views,fit=fit,source_policy_counts=policy)


def check_identity(left,right):
    q = {(i,j):u*v for i,u in enumerate(left) for j,v in enumerate(right)}
    degree = {z:sum(p for y,p in q.items() if sum(a!=b for a,b in zip(z,y,strict=True))==1) for z in q}
    r,w = (sum(p*degree[z]**k for z,p in q.items()) for k in (1,2))
    a,b = sum(x*x for x in left),sum(x*x for x in right)
    x,y = [sum(a*b*c for a,b,c in combinations(z,3)) for z in (left,right)]
    assert r==a+b-2*a*b and w-r/2==3*x*(2*b-1)+3*y*(2*a-1)+36*x*y
    assert r-2*w<=F(1,8)
    if min(len(left),len(right))<=2:
        assert r-2*w<=0
    return r-2*w


def qualify():
    laws = [(F(1),),(F(1,2),F(1,2)),(F(2,5),F(3,5)),(F(1,3),)*3,(F(1,2),F(1,3),F(1,6))]
    for a,b in product(laws,repeat=2):
        check_identity(a,b)
    assert check_identity(laws[3],laws[3])==F(4,81)
    words = {a+b for a,b in product('abc','def')}
    form = {w:tuple(w) for w in words|{'xy','afz'}}
    for audit in (False,True):
        assert productive(form,audit,lambda:None)==words
        assert productive({k:v for k,v in form.items() if k!='ad'},audit,lambda:None)==set()
        row = dict(group='G',counts=[1000,100,300,40],ceiling='1/20',mass='1/4',independent='1/30')
        assert panel([row],audit)['status']=='OBSTRUCTED'
        assert panel([row|dict(ceiling='7/100')],audit)['status']=='OPEN'


def fixture():
    alphabet = aligned.edit.ALPHABET
    codes = '123456789abcdefghijklmnopq'
    grid = ['d'+a+b+'o' for a,b in product('aeo','dlr')]
    for row,split,folds in bound.fixture():
        i = int(row['locus_id'].rsplit('.',1)[1])%len(grid)
        words = [*row['tokens'],*grid[i:],*grid[:i]]
        units = [['A'+codes[alphabet.index(c)] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield row|dict(tokens=words,units=units,spans=spans),split,folds


def run_once(sources,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned,sources=sources))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress, (
             ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal:
            def checkpoint(row):
                progress.write(encode(row));progress.flush()
                assert progress.tell()<4*1024**2
            def mark(path,digest,role):
                journal.write(encode(dict(path=path,sha256=digest,role=role)));journal.flush()
                consumed.append(path)
            (path,digest),(archive,h) = sources.items()
            mark(path,digest,'DERIVED_TRAIN_FITTING')
            raw = edits.read_archive(path,digest,True)
            mark(archive,h,'AUTHORED_TRAIN_OBSERVATIONS')
            record = json.loads(edits.archive.read_once(archive,h,cap=16*1024**2))
            result = evaluate(raw,record,split,folds,audit,budget,checkpoint,owned)
        budget()
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    p = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/p,'xb') as f:
        for r,split,folds in fixture():
            f.write(encode(r))
    digest = base.sha(p)
    raw = edits.read_archive(p,digest,True)
    started = time.monotonic()
    def budget():
        assert time.monotonic()-started<180 and page.working_set()<512*1024**2
    r = outer.evaluate(raw,split,folds,False,budget,lambda row:None,True)
    ref = out+'/invented_reference.json.gz'
    base.write(ref,r,True)
    sources = {p:digest,ref:base.sha(ref)}
    for audit in (False,True):
        receipt = run_once(sources,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert len(r['fit'])==5 and len(r['views'])==2
    assert any(z['productive']>0 for f in r['fit'].values() for q in f.values() for m in q.values() for z in m)
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['arbitrary rational product laws and ternary positive case',
                'independent support enumeration and exact active marginal mass',
                'open and obstructed controls','full invented source and audit']))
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
    print(json.dumps(run_once(SOURCE,split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
