"""Compare adjacency and uniform exceptions beyond a matched first split."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import groupby, product
from math import comb, exp, fsum, log
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1621 as prior

base, encode, edits = prior.base, prior.encode, prior.edits
working_set, finalize = prior.prior.prior.working_set, prior.prior.prior.finalize
SOURCE = prior.SOURCE
OUT = 'results/E1653'
REG = 'data/metadata/E1653_registration.json'
PROTOCOL = 'experiments/E1653_STRETCH_TAIL_PROTOCOL.md'
LAWS = ('UNIFORM','ONE','CHAIN')
LN2 = log(2)


def multiplicity(length,count):
    if count==0:
        return {0:1}
    n = min(count,length-count+1)
    return {r:comb(count-1,r-1)*comb(length-count+1,r) for r in range(1,n+1)}


def observed(word,audit):
    b = tuple(int(c in 'ie') for c in word)
    r = sum(k for k,_ in groupby(b)) if audit else b[0]+sum(x<y for x,y in zip(b,b[1:]))
    return b,sum(b),r


def log_fraction(p):
    return log(p.numerator)-log(p.denominator)


def logsum(xs,audit):
    top = max(xs)
    terms = [exp(x-top) for x in xs]
    return top+log(sum(sorted(terms)) if audit else fsum(terms))


def fit_cell(length,count,hist,audit):
    types = multiplicity(length,count)
    total = sum(types.values())
    assert total==comb(length,count)
    uniform = {r:log(n)-log(total) for r,n in types.items()}
    if len(types)==1:
        return types,dict.fromkeys(LAWS,uniform),None,None
    n = sum(hist.values())
    target = (hist[1]+8*Fraction(types[1],total))/(n+8)
    t0,t1 = log_fraction(target),log_fraction(1-target)
    log_odds = t1-t0
    offsets = [(r-1,log(m)-log(types[1])) for r,m in types.items() if r>1]
    def odds(t):
        return logsum([a+b*t for b,a in offsets],audit)
    lo,hi = -64.,64.
    assert odds(lo)<log_odds<odds(hi)
    for _ in range(80):
        mid = (lo+hi)/2
        if odds(mid)<log_odds:
            lo = mid
        else:
            hi = mid
    t = (lo+hi)/2
    assert abs(odds(t)-log_odds)<=1e-12
    one = {1:t0}
    chain = {1:t0}
    z = logsum([log(m)+(r-1)*t for r,m in types.items() if r>1],audit)
    for r,m in types.items():
        if r>1:
            one[r] = t1+log(m)-log(total-types[1])
            chain[r] = t1+log(m)+(r-1)*t-z
    assert all(abs(logsum(list(x.values()),audit))<=1e-12 for x in (uniform,one,chain))
    return types,dict(UNIFORM=uniform,ONE=one,CHAIN=chain),str(target),t


def project(entries,audit,budget):
    words,identities = [],[]
    for locus,d in sorted(entries.items()):
        budget()
        ls = d['tokens'][1:]
        info = {k:d[k] for k in ('group','page','fold')} | dict(locus=locus)
        identities.append(info | dict(identity=d['role'],words=len(ls),tail_sha256=edits.sha256(encode(ls)).hexdigest()))
        for j,w in enumerate(ls,1):
            role = 'FIRST' if j==1 else 'LAST' if j==len(ls) else 'BODY'
            bits,k,r = observed(w,audit)
            words.append(info | dict(position=j,role=role,length=len(w),occupied=k,stretches=r,mask=list(bits),
                                     word_sha256=edits.word_hash(w),informative=r>=2 and min(k,len(w)-k+1)>=3))
    return words,identities


def prepare(rows,audit,budget):
    output,fits,known = {},{},{}
    folds = sorted({d['fold'] for d in rows})
    for fold in folds:
        budget()
        h = defaultdict(Counter)
        known[fold] = set()
        for d in rows:
            if d['fold']!=fold:
                h[d['role'],d['length'],d['occupied']][d['stretches']] += 1
                known[fold].add(d['word_sha256'])
        cells = sorted({(d['role'],d['length']) for d in rows if d['fold']==fold})
        for role,length in cells:
            budget()
            tables = [h[role,length,k] for k in range(length+1)]
            n = sum(x.total() for x in tables)
            weights = [(x.total()+Fraction(8,length+1))/(n+8) for x in tables]
            assert sum(weights)==1
            expectations = {k:[[] for _ in range(5)] for k in LAWS}
            for k,(table,p) in enumerate(zip(tables,weights,strict=True)):
                t,logs,one,coefficient = fit_cell(length,k,table,audit)
                fit_key = fold,role,length,k
                fits[fit_key] = dict(k_exact=str(p),p1_exact=one,log_factor=coefficient,
                                     train_counts=dict(sorted(table.items())),multiplicities=t,logs=logs)
                for law,x in logs.items():
                    for r,a in x.items():
                        mass = float(p)*exp(a)
                        expectations[law][min(r,3)].append(mass)
                        expectations[law][4].append(r*mass)
            output[fold,role,length] = {k:[fsum(p) for p in x] for k,x in expectations.items()}
    return output,fits,known


def gate(rows,limits):
    xs = [r for r in rows if r['informative']]
    groups = len({x['group'] for x in xs})
    n,g = limits
    return dict(words=len(xs),groups=groups,at_least_three=sum(x['stretches']>=3 for x in xs),passes=len(xs)>=n and groups>=g)


def summarize(rows,expected,fits,known,index,audit,budget):
    primary,complete = defaultdict(list),defaultdict(list)
    all_groups = defaultdict(lambda:[0,[0]*5,{n:[[] for _ in range(5)] for n in LAWS}])
    ledger,novel = [],[]
    for x in rows:
        budget()
        k = x['fold'],x['role'],x['length']
        cell = fits[*k,x['occupied']]
        r = x['stretches']
        n = cell['multiplicities'][r]
        logits = cell['logs']
        lp = log_fraction(Fraction(cell['k_exact']))
        full = {law:(lp+a[r]-log(n))/LN2 for law,a in logits.items()}
        g = x['group']
        complete[g].append(full)
        changed = x['word_sha256'] not in known[x['fold']]
        difference = None
        if x['informative']:
            difference = (logits['CHAIN'][r]-logits['ONE'][r])/LN2
            primary[g].append(difference)
            if changed:
                novel.append(difference)
        acc = all_groups[g]
        acc[0] += 1
        acc[1][min(r,3)] += 1
        acc[1][4] += r
        for law,ls in acc[2].items():
            for j,v in enumerate(expected[k][law]):
                ls[j].append(v)
        ledger.append(dict(locus=x['locus'],position=x['position'],group=g,logs=full,
                           conditional_chain_minus_one=difference,novel=changed))
    boot = base.reference_bootstrap if audit else base.bootstrap
    d = boot([dict(group=g,glyphs=len(p),gain_bits=fsum(p)) for g,p in sorted(primary.items())],1653000+index)
    d['summary']['negative_groups'] = sum(fsum(p)/len(p)<-1e-10 for p in primary.values())
    group_full = {law:fsum(fsum(x[law]-x['UNIFORM'] for x in p)/len(p) for p in complete.values())/len(complete)
                  for law in LAWS}
    n = len(all_groups)
    obs = [1000*fsum(q[i]/m for m,q,_ in all_groups.values())/n for i in range(5)]
    rates = {}
    for law in LAWS:
        p = [1000*fsum(fsum(q[law][i])/m for m,_,q in all_groups.values())/n for i in range(5)]
        rates[law] = dict(expected=p,passes=all(abs(a-b)<=5 for a,b in zip(p,obs,strict=True)))
    return dict(primary=d,full_minus_uniform=group_full,observed_rates=obs,rates=rates,ledger=ledger,
                novel=dict(n=len(novel),pooled=fsum(novel)/len(novel) if novel else None))


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False,limits=(35,10)):
    records,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for v,d in records.items():
        words,identities = project(d,audit,budget)
        views[v] = dict(words=words,identities=identities,support=gate(words,limits))
    checkpoint(dict(stage='STRETCH_TAIL_SUPPORT',support={v:x['support'] for v,x in views.items()}))
    if not all(d['support']['passes'] for d in views.values()):
        return dict(outcome='UNASSESSABLE_STRETCH_TAIL_SUPPORT',views=views,source_policy_counts=policy)
    for i,(v,d) in enumerate(views.items()):
        expected,fits,known = prepare(d['words'],audit,budget)
        d.update(summarize(d['words'],expected,fits,known,i,audit,budget))
        d['fitted'] = [[k,f] for k,f in sorted(fits.items())]
        checkpoint(dict(stage='STRETCH_TAIL_VIEW',view=v))
    records = [v['primary']['summary'] for v in views.values()]
    outcome = ('STRETCH_TAIL_CHAIN' if all(r['mean']>.05 and r['low']>1e-10 for r in records) else
               'STRETCH_TAIL_ONE' if all(r['mean']<-.05 and r['high']<-1e-10 for r in records) else
               'UNRESOLVED_STRETCH_TAIL')
    return dict(outcome=outcome,views=views,
                rate_fit={k:all(v['rates'][k]['passes'] for v in views.values()) for k in LAWS},
                source_policy_counts=policy)


def fixture():
    raw,split,folds = prior.fixture()
    lines = []
    for r in map(json.loads,raw.splitlines()):
        words = ['a','iaiaia','iaieia','iiiiaa','aeaeae','aaaaaa','a']
        alphabet = {c:'A'+str(j) for j,c in enumerate('aie',1)}
        units = [[alphabet[c] for c in w] for w in words]
        spans = [[dict(start=j,end=j+1,code=c,rule_line=1) for j,c in enumerate(x)] for x in units]
        lines.append(r | dict(tokens=words,units=units,spans=spans))
    return b''.join(map(encode,lines)),split,folds


def owned():
    folder = OUT+'/owned/'+str(time.time_ns())
    base.write(folder+'/started.json',dict(source_payload_reads=0))
    try:
        for length in range(1,11):
            counts = defaultdict(Counter)
            for x in product('ai',repeat=length):
                w = ''.join(x)
                _,k,r = observed(w,False)
                assert observed(w,True)==observed(w,False)
                counts[k][r] += 1
            assert all(dict(d)==multiplicity(length,k) for k,d in counts.items())
        for audit in (False,True):
            for k in (0,1,33,128,255,256):
                types,logits,p1,t = fit_cell(256,k,Counter({1:12000}),audit)
                assert all(all(-1e8<v<=1e-12 for v in r.values()) for r in logits.values())
                if p1 is not None:
                    assert abs(exp(logits['CHAIN'][1])-float(Fraction(p1)))<1e-12
        raw,split,folds = fixture()
        path = folder+'/invented.jsonl.gz'
        with (ROOT/path).open('xb') as f:
            f.write(gzip.compress(raw,mtime=0))
        noop = lambda *args:None
        for audit in (False,True):
            r = evaluate(edits.read_archive(path,base.sha(path),True),split,folds,audit,noop,noop,True,(1,1))
            assert all(d['support']['passes'] and 'rates' in d for d in r['views'].values())
            receipt = finalize(r,audit,'0'*40,folder+'/finalizer',[],0.,0)
        refused = evaluate(raw,split,folds,False,noop,noop,True,(10000,20))
        assert refused['outcome']=='UNASSESSABLE_STRETCH_TAIL_SUPPORT'
        checks = dict(status='PASS',source_payload_reads=0,all_multiplicities_exhaustive=True,
                      stable_length_256=True,exact_one_rate_target=True,held_group_scope=True,
                      gzip_json_lines=True,support_refusal=True,complete_candidate=True,
                      maximum_owned_delta=receipt['maximum_audit_delta'])
        base.write(folder+'/complete.json',checks)
        print(json.dumps(checks | dict(receipt=folder+'/complete.json')))
    except BaseException as error:
        base.write(folder+'/original_failure.json',dict(error_type=type(error).__name__,error=str(error)))
        raise


def main():
    if sys.argv[1:] == ['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    phase = 'auditor' if audit else 'producer'
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,'tools/E1653.py'):
        assert edits.sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    base.write(f'{OUT}/{phase}_started.json',dict(freeze_commit=freeze,source=SOURCE,role='TRAIN_ONLY'))
    start,peak,consumed = time.monotonic(),0,[]

    def budget():
        nonlocal peak
        assert time.monotonic()-start < 180, 'TIME_CAP'
        peak = max(peak,working_set())
        assert peak < 512*1024**2, 'MEMORY_CAP'

    try:
        with (ROOT/OUT/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2

            p,digest = next(iter(SOURCE.items()))
            base.write(f'{OUT}/{phase}_source_journal.json',dict(path=p,sha256=digest))
            consumed.append(p)
            raw = edits.read_archive(p,digest,True)
            split = base.load('data/metadata/folio_split.json')
            folds = base.load('data/metadata/E005_development_folds.json')['folds']
            result = evaluate(raw,split,folds,audit,budget,checkpoint)
        budget()
        print(json.dumps(finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main()
