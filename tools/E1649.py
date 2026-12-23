"""Bound ii and i/e presence over all fixed-marginal piece backgrounds."""

from collections import defaultdict
from fractions import Fraction
from itertools import product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1648 as presence, E1643 as runs

signs = presence.prior
prior = runs.prior
base, encode, edits, emission = prior.base, prior.encode, prior.edits, prior.emission
working_set, finalize = prior.working_set, prior.finalize
SOURCE = prior.SOURCE
OUT = 'results/E1649'
REG = 'data/metadata/E1649_registration.json'
PROTOCOL = 'experiments/E1649_BACKGROUND_DEPENDENCE_PROTOCOL.md'
ENDPOINTS = ('ii','BOTH')


def aligned_background(i,e,audit):
    assert all(0<=a and 0<=b and a+b<=1 for a,b in zip(i,e,strict=True))
    if audit:
        cuts = sorted({0,1,*i,*(1-x for x in e)})
        p = [Fraction() for _ in range(4)]
        ii = Fraction()
        for a,b in zip(cuts,cuts[1:]):
            mid = (a+b)/2
            w = ''.join('i' if mid<x else 'e' if mid>1-y else 'z' for x,y in zip(i,e,strict=True))
            p[signs.category(w)] += b-a
            ii += (b-a)*runs.observed(w,True)[1]
        return tuple(p),ii
    p,q = max(i),max(e)
    both = max(Fraction(),p+q-1)
    return (1-p-q+both,p-both,q-both,both),sum((min(a,b) for a,b in zip(i,i[1:])),Fraction())


def piece(law,audit):
    i = [p['i'] for p in law['prior']]
    e = [p['e'] for p in law['prior']]
    q,enhanced = aligned_background(i,e,audit)
    ordinary = sum((a*b for a,b in zip(i,i[1:])),Fraction())
    n = law['n']+emission.WEIGHT
    observed = [0]*4
    empirical = 0
    for w,c in law['count'].items():
        observed[signs.category(w)] += c
        empirical += c*runs.observed(w,audit)[1]
    restored = tuple((c+emission.WEIGHT*p)/n for c,p in zip(observed,q,strict=True))
    old = signs.piece_categories(law,audit)
    assert sum(restored)==1 and min(restored)>=0 and restored[3]<=old[3]
    assert restored[1]+restored[3]<=old[1]+old[3] and restored[2]+restored[3]<=old[2]+old[3]
    start,end = law['independent'][0]['i'],law['independent'][-1]['i']
    return (old,restored),(empirical+emission.WEIGHT*ordinary)/n,(empirical+emission.WEIGHT*enhanced)/n,start,end


def plan_limits(shapes,f,conditional,cache,audit):
    pieces = []
    for shape in shapes:
        k = f,shape
        if k not in cache:
            cache[k] = piece(conditional[k],audit)
        pieces.append(cache[k])
    cross = sum(min(a[-1],b[-2]) for a,b in zip(pieces,pieces[1:]))
    ii = tuple(cross+sum(r[j] for r in pieces) for j in (1,2))
    both = []
    for mode in (0,1):
        p = [r[0][mode] for r in pieces]
        if audit:
            both.append(presence.minimum(p,True)[0][3])
        else:
            both.append(presence.common_category(p)[0][3])
    assert ii[0]<=ii[1] and both[0]>=both[1]
    return ii,both


def fit(plans,conditional,audit,budget):
    cache,known,results = {},{},{}
    for k,(counts,_,terms) in sorted(plans.items()):
        budget()
        totals = [[Fraction(),Fraction()] for _ in ENDPOINTS]
        n = counts.total()
        for w,shapes,_ in terms:
            key = k[0],tuple(shapes)
            if key not in known:
                known[key] = plan_limits(shapes,k[0],conditional,cache,audit)
            p = Fraction(counts[w],n)
            for a,b in zip(totals,known[key],strict=True):
                for j,x in enumerate(b):
                    a[j] += p*x
        results[k] = totals
    return results


def aggregate(rows,slots,index,audit,budget):
    groups = defaultdict(lambda:[0,[[0,Fraction(),Fraction()] for _ in ENDPOINTS]])
    cache = {}
    for r in rows:
        budget()
        g = groups[r['group']]
        g[0] += 1
        word = r['word']
        if word not in cache:
            cache[word] = runs.observed(word,audit)[1],int(signs.category(word)==3)
        for x,n,p in zip(g[1],cache[word],slots[prior.key(r)],strict=True):
            x[0] += n
            x[1] += p[0]
            x[2] += p[1]
    all_rates = {g:[[1000*Fraction(x)/n for x in p] for p in v] for g,(n,v) in sorted(groups.items())}
    outputs = {}
    boot = base.reference_bootstrap if audit else base.bootstrap
    for i,name in enumerate(ENDPOINTS):
        rate = [sum(p[i][j] for p in all_rates.values())/len(all_rates) for j in range(3)]
        direction = 1 if name=='ii' else -1
        sample = [dict(group=g,glyphs=1,gain_bits=float(direction*(p[i][0]-p[i][2])))
                  for g,p in all_rates.items()]
        s = boot(sample,1649000+index)
        s['summary']['negative_groups'] = sum(direction*(p[i][0]-p[i][2])<0 for p in all_rates.values())
        observed,original,relaxed = rate
        a,b = direction*(observed-original),direction*(relaxed-observed)
        mixture = a/(a+b) if a>=0 and b>=0 and a+b else Fraction() if a==b==0 else None
        if mixture is not None:
            assert (1-mixture)*original+mixture*relaxed==observed
        outputs[name] = dict(observed=str(observed),original=str(original),relaxed=str(relaxed),
                             mixture_exact=str(mixture) if mixture is not None else None,
                             bootstrap=s,obstruction=-b>5 and s['summary']['low']>1e-10)
    return outputs,{g:dict(words=groups[g][0],rates=[list(map(str,p)) for p in row]) for g,row in all_rates.items()}


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False,limits=(200,20)):
    data,policy = prior.prior.prior.read_records(raw,split,folds,audit,budget,owned)
    views,frames = {},{}
    for v,d in data.items():
        rows,_,identities = prior.prior.project(d,audit,budget)
        plans,conditional,known,training = prior.prepare(rows,budget)
        rows,gates = prior.support(rows,plans,known,(limits,(1,1)))
        views[v] = dict(identities=identities,training=training,support=gates['ALL'])
        frames[v] = rows,plans,conditional
    checkpoint(dict(stage='BACKGROUND_SUPPORT',support={v:d['support'] for v,d in views.items()}))
    if not all(d['support']['passes'] for d in views.values()):
        return dict(outcome='UNASSESSABLE_BACKGROUND_SUPPORT',views=views,source_policy_counts=policy)
    for i,(v,(rows,plans,conditional)) in enumerate(frames.items()):
        slots = fit(plans,conditional,audit,budget)
        endpoints,groups = aggregate(rows,slots,i,audit,budget)
        views[v].update(endpoints=endpoints,groups=groups,
                        slots=[[k,[list(map(str,p)) for p in x]] for k,x in sorted(slots.items())])
        checkpoint(dict(stage='BACKGROUND_VIEW_COMPLETE',view=v))
    decisions = {}
    for name in ENDPOINTS:
        cells = [d['endpoints'][name] for d in views.values()]
        decisions[name] = ('REMAINS_OBSTRUCTED' if all(d['obstruction'] for d in cells)
                           else 'RATE_ATTAINABLE' if all(d['mixture_exact'] is not None for d in cells)
                           else 'UNRESOLVED')
    return dict(outcome='BACKGROUND_DEPENDENCE_DECISIONS',decisions=decisions,views=views,source_policy_counts=policy)


def owned():
    folder = OUT+'/owned/'+str(time.time_ns())
    base.write(folder+'/started.json',dict(source_payload_reads=0))
    try:
        p = [(Fraction(i,4),Fraction(e,4)) for i in range(5) for e in range(5-i)]
        for n in (1,2,3):
            for x in product(p,repeat=n):
                i,e = zip(*x,strict=True)
                assert aligned_background(i,e,False)==aligned_background(i,e,True)
        q,r = aligned_background((Fraction(3,5),Fraction(2,5)),(Fraction(1,5),Fraction(1,5)),True)
        assert q[3]==0 and r==Fraction(2,5)
        raw,split,folds = prior.prior.prior.fixture()
        path = folder+'/invented.jsonl.gz'
        with (ROOT/path).open('xb') as s:
            s.write(gzip.compress(raw,mtime=0))
        noop = lambda *args:None
        for audit in (False,True):
            result = evaluate(edits.read_archive(path,base.sha(path),True),split,folds,audit,noop,noop,True,(1,1))
            assert all(v['support']['passes'] for v in result['views'].values())
            receipt = finalize(result,audit,'0'*40,folder+'/finalizer',[],0.,0)
        refused = evaluate(raw,split,folds,False,noop,noop,True,(10000,20))
        assert refused['outcome']=='UNASSESSABLE_BACKGROUND_SUPPORT'
        checks = dict(status='PASS',source_payload_reads=0,exact_piece_background_intervals=True,
                      exact_known_control=True,constructive_between_piece_extremes=True,
                      actual_gzip_json_lines=True,support_refusal=True,complete_candidate=True,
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
    for path in (REG,PROTOCOL,'tools/E1649.py'):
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
