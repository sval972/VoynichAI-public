"""Forecast complete successors using matched initial-q alternate donors."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1829 as forecast, E1824 as geometry

base,page,edits,aligned,encode = forecast.base,forecast.page,forecast.edits,forecast.aligned,forecast.encode
matched,bound = forecast.matched,forecast.bound
SOURCE = forecast.SOURCE
OUT = 'results/E1833'
REG = 'data/metadata/E1833_registration.json'
PROTOCOL = 'experiments/E1833_INITIAL_Q_SUCCESSOR_TRANSFER_PROTOCOL.md'
CODE = 'tools/E1833.py'
PRIOR = 25
LAWS = ('ALT','SHAM','BASE')
CONTRASTS = (('ALT','BASE'),('ALT','SHAM'),('SHAM','BASE'),('SHAM','ALT'))


def toggle(w):
    if w=='q' or w.startswith('qq'):
        return None
    return w[1:] if w.startswith('q') else 'q'+w


def row_key(r):
    return tuple(r[k] for k in ('roles','width','q','y'))


def projection(rows,entries,budget):
    index = {(r['locus'],r['i']):r for r in rows}
    result = []
    for j,r in enumerate(rows):
        if j%256==0:
            budget()
        l,i,w = (r[k] for k in ('locus','i','word'))
        nxt = index.get((l,i+1))
        if nxt is None:
            continue
        line = entries[l]
        assert (line['tokens'][i],line['tokens'][i+1])==(w,nxt['word'])
        assert all(r[k]==nxt[k] for k in ('page','group','fold'))
        identifier = (r['group'],l,i)
        result.append(dict(identity=identifier,priority=sha256(encode(['E1833',*identifier])).hexdigest(),
            group=r['group'],fold=r['fold'],pre=w,next=nxt['word'],roles=(r['role'],nxt['role']),
            width=(len(w),len(line['units'][i])),q=w.startswith('q'),y=w.endswith('y')))
    assert len({r['identity'] for r in result})==len(result)
    return result


def fit(samples,stock,audit,budget):
    pools,role,layout = defaultdict(list),defaultdict(Counter),defaultdict(Counter)
    for r in samples:
        pools[r['pre'],r['roles']].append(r)
        role[r['roles'][1]][r['next']] += 1
        layout[row_key(r)][r['next']] += 1
    forms = {w:w for w,_ in pools}
    graph = edits.model.edges(forms,audit,budget)
    neighbors = geometry.units.prior.neighbors(graph)
    return pools,role,layout,stock,neighbors


def donors(r,fitted):
    pools,_,_,_,neighbors = fitted
    alt = toggle(r['pre'])
    if alt is None:
        return 'UNSUPPORTED_PREDECESSOR',None
    roles = r['roles']
    occurrences = pools.get((alt,roles),())
    if not occurrences:
        return 'NO_ALTERNATE',None
    left,right = defaultdict(list),defaultdict(list)
    for z in occurrences:
        left[z['group'],z['width']].append(z)
    for w in neighbors.get(alt,()):
        if len(w)!=len(alt) or w.startswith('q')!=alt.startswith('q') or w.endswith('y')!=alt.endswith('y') or toggle(w) is None:
            continue
        for z in pools.get((w,roles),()):
            k = z['group'],z['width']
            if k in left:
                right[k].append(z)
    if not right:
        return 'NO_MATCHED_SHAM',None
    by_group = defaultdict(list)
    for (g,width),rs in sorted(right.items()):
        n = min(4,len(left[g,width]),len(rs))
        by_group[g].append((-n,width,rs))
    selection = [[],[]]
    for g,options in sorted(by_group.items()):
        neg,width,rs = min(options,key=lambda z:(z[0],z[1]))
        n = -neg
        for i,stock in enumerate((left[g,width],rs)):
            selection[i].extend(sorted(stock,key=lambda z:(z['priority'],z['identity']))[:n])
    assert len(selection[0])==len(selection[1])>0
    assert all(z['group']!=r['group'] for q in selection for z in q)
    return 'MATCHED',selection


def baseline(words,role,layout,size):
    mass = F(sum(role[w]+1 for w in words),role.total()+size)
    return (sum(layout[w] for w in words)+PRIOR*mass)/(layout.total()+PRIOR)


def probabilities(r,selected,fitted,audit):
    _,role,layout,stock,_ = fitted
    a = role.get(r['roles'][1],Counter())
    b = layout.get(row_key(r),Counter())
    c = r['next'] if r['next'] in stock else None
    size = len(stock)+1
    prior = baseline((c,),a,b,size)
    seen = {z['next'] for q in selected for z in q}
    assert seen<=stock
    union = baseline(seen,a,b,size)
    n = len(selected[0])
    if audit:
        sources = [Counter(z['next'] for z in q)[c] for q in selected]
        mass = [F(x,n+PRIOR)+F(PRIOR,n+PRIOR)*prior for x in sources]
    else:
        mass = [(sum(z['next']==c for z in q)+PRIOR*prior)/(n+PRIOR) for q in selected]
    expected = (n+PRIOR*union)/(n+PRIOR)
    assert all(0<x<=1 for x in (*mass,prior,expected))
    return (*mass,prior),expected,c in seen,c is None


def score(r,selected,fitted,audit):
    p,expected,actual,unknown = probabilities(r,selected,fitted,audit)
    donor_sha = sha256(encode([[z['identity'] for z in q] for q in selected])).hexdigest()
    return dict(identity=r['identity'],q=r['q'],p=list(map(str,p)),event_gap=str(expected-int(actual)),
                hit=actual,unknown=unknown,donors=len(selected[0]),donor_sha=donor_sha)


def summarize(groups,coverage,seed,audit):
    rows = [r for z in groups.values() for r in z]
    directions = Counter(r['q'] for r in rows)
    changed = sum(r['p'][0]!=r['p'][1] for r in rows)
    n = len(groups)
    support = n>=20 and len(rows)>=150 and min(directions[False],directions[True])>=20 and changed>=50
    out = dict(groups=n,queries=len(rows),directions=[directions[False],directions[True]],changed=changed,
               hits=sum(r['hit'] for r in rows),unknown=sum(r['unknown'] for r in rows),support=support,
               status='UNASSESSABLE',coverage=dict(coverage),ledger=groups)
    if not support:
        return out
    contrasts = {}
    bootstrap = base.reference_bootstrap if audit else base.bootstrap
    for j,(a,b) in enumerate(CONTRASTS):
        first,second = LAWS.index(a),LAWS.index(b)
        d = {}
        for g,z in sorted(groups.items()):
            ratios = (F(r['p'][first])/F(r['p'][second]) for r in z)
            d[g] = fsum(log2(x.numerator)-log2(x.denominator) for x in ratios)/len(z)
        total = fsum(d.values())
        mean = total/n
        leave = [(total-x)/(n-1) for x in d.values()]
        bounds = bootstrap([dict(group=g,glyphs=1,gain_bits=x) for g,x in d.items()],seed+j)['summary']
        contrasts[a+'_'+b] = dict(mean=mean,range=[bounds['low'],bounds['high']],deletion=[min(leave),max(leave)],
                                  passes=min(mean,*leave)>.02 and bounds['low']>0)
    event = [sum(F(r['event_gap']) for r in z)/len(z) for z in groups.values()]
    total = sum(event)
    mean = total/n
    omitted = [(total-x)/(n-1) for x in event]
    calibrated = max(abs(mean),*map(abs,omitted))<=F(2,25)
    winner = 'OPEN'
    for a,b in (('ALT','SHAM'),('SHAM','ALT')):
        if calibrated and all(contrasts[a+'_'+r]['passes'] for r in (b,'BASE')):
            assert winner=='OPEN'
            winner = a
    return out|dict(status=winner,contrasts=contrasts,event_calibration=dict(mean=float(mean),
        deletion=[float(min(omitted)),float(max(omitted))],passes=calibrated))


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(z,audit,budget) for v,z in entries.items()}
    samples = {v:projection(z,entries[v],budget) for v,z in rows.items()}
    groups = {v:defaultdict(list) for v in rows}
    counts = {v:Counter() for v in rows}
    receipts = {}
    for held in sorted({r['fold'] for z in rows.values() for r in z}):
        budget()
        data = {}
        for v,z in samples.items():
            train = [r for r in z if r['fold']!=held]
            test = [r for r in z if r['fold']==held]
            stock = {r['word'] for r in rows[v] if r['fold']!=held}
            assert not ({r['group'] for r in train}&{r['group'] for r in test})
            fitted = fit(train,stock,audit,budget)
            selected = {}
            coverage = Counter()
            for j,r in enumerate(test):
                if j%128==0:
                    budget()
                key = r['pre'],r['roles']
                if key not in selected:
                    selected[key] = donors(r,fitted)
                disposition,pools = selected[key]
                coverage[disposition] += 1
                if pools:
                    groups[v][r['group']].append(score(r,pools,fitted,audit))
            assert sum(coverage.values())==len(test)
            counts[v].update(coverage)
            data[v] = dict(train=len(train),test=len(test),stock=len(stock),dispositions=dict(coverage))
        receipts[str(held)] = data
        checkpoint(dict(fold=held,views=data))
    views = {v:summarize(z,counts[v],1833000+4*i,audit) for i,(v,z) in enumerate(groups.items())}
    statuses = {p['status'] for p in views.values()}
    out = 'UNRESOLVED_INITIAL_Q_CONTEXT'
    if 'UNASSESSABLE' in statuses:
        out = 'UNASSESSABLE_INITIAL_Q_CONTEXT'
    elif statuses=={'ALT'}:
        out = 'INITIAL_Q_ALTERNATE_CONTEXT_GAIN'
    elif statuses=={'SHAM'}:
        out = 'MATCHED_SHAM_CONTEXT_GAIN'
    return dict(outcome=out,decision=dict(status=out),views=views,folds=receipts,source_policy_counts=policy)


def qualify():
    roles = 'SECOND','INTERIOR'
    def make(w,t,g,k):
        return dict(pre=w,next=t,roles=roles,width=(len(w),len(w)),q=w.startswith('q'),y=w.endswith('y'),
                    group=g,identity=(g,k),priority=str(k))
    data = [make(w,t,g,k) for k,(w,t,g) in enumerate((('qalo','x','a'),('qelo','z','a'),('qalo','x','b'),
            ('qilo','y','b'),('qalo','x','c'),('qilo','y','d'),('elo','z','b')))]
    r = make('alo','x','held',0)
    assert toggle('q') is None and toggle('qqa') is None and toggle('qa')=='a' and toggle('a')=='qa'
    for audit in (False,True):
        fitted = fit(data,{'x','y','z'},audit,lambda:None)
        status,selected = donors(r,fitted)
        assert status=='MATCHED' and [[x['group'] for x in z] for z in selected]==[['a','b'],['a','b']]
        assert donors(r|dict(next='unseen'),fitted)==(status,selected)
        assert donors(r|dict(roles=('LAST','INTERIOR')),fitted)[0]=='NO_ALTERNATE'
        width_changed = [z|dict(width=(4,3)) if z['pre']=='qilo' and z['group']=='b' else z for z in data]
        _,reduced = donors(r,fit(width_changed,{'x','y','z'},audit,lambda:None))
        assert [[x['group'] for x in z] for z in reduced]==[['a'],['a']]
        p,e,hit,unknown = probabilities(r,selected,fitted,audit)
        assert p[0]>p[1] and hit and not unknown
        all_probabilities = [probabilities(r|dict(next=w),selected,fitted,audit)[0] for w in ('x','y','z','unseen')]
        assert [sum(z) for z in zip(*all_probabilities,strict=True)]==[1]*3
        assert all_probabilities[-1][0]==all_probabilities[-1][1]
        assert e==sum(z[0] for z in all_probabilities[:3])
        for j,winner in enumerate(LAWS[:2]):
            p = ['1/2','1/2','1/2']
            p[j] = '9/10'
            z = {f'G{i:02}':[dict(q=k%2==0,p=p,event_gap='0',hit=True,unknown=False) for k in range(10)]
                 for i in range(24)}
            assert summarize(z,{},1833000,audit)['status']==winner


def fixture():
    alphabet = aligned.edit.ALPHABET
    codes = '123456789abcdefghijklmnopq'
    cycle = ('dalo','dolo','qdalo','dolo','delo','kalo','qdelo','kalo')
    for row,split,folds in bound.fixture():
        j = (row['source_line_start']-1)//45
        original = row['tokens']
        words = [original[0]]+[cycle[(j+i)%len(cycle)] for i in range(1,len(original))]
        units = [['A'+codes[alphabet.index(c)] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield row|dict(tokens=words,units=units,spans=spans),split,folds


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
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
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
        assert len(r['folds'])==5 and len(r['views'])==2 and all(min(p['directions'])>0 for p in r['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['matched donor groups, widths and roles','no dependence on actual successor','normalization and explicit unseen',
                'both possible directions and full invented audit']))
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
