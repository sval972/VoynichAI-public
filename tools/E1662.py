"""Compare count laws for unobserved i/e occupancy on derived TRAIN geometry."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
from math import comb, exp, fsum, lgamma, log, log1p
from pathlib import Path
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1659 as prior

stretch,base = prior.stretch,prior.base
OUT = 'results/E1662'
REG = 'data/metadata/E1662_registration.json'
PROTOCOL = 'experiments/E1662_OCCUPANCY_LAWS_PROTOCOL.md'
CODE = 'tools/E1662.py'
LAWS = ('BETA','SPIKE','CAT')
GRID = {
    'BETA':tuple(product([i/100 for i in range(1,100,2)],(.25,.5,1,2,4,8,16,32,64,128,None))),
    'SPIKE':tuple(product([i/100 for i in range(1,100,2)],[i/100 for i in range(0,91,9)])),
}
EMPTY = {'BETA':(.20,None),'SPIKE':(.20,0.)}


def band(length):
    return sum(length>b for b in (4,7,10))


def log_count(length,law,mu,parameter,audit):
    if law=='SPIKE' or parameter is None:
        values = [log(comb(length,k))+k*log(mu)+(length-k)*log1p(-mu) for k in range(length+1)]
        if law=='SPIKE' and parameter:
            off = log1p(-parameter)
            values = [stretch.logsum([log(parameter),off+values[0]],audit)] + [x+off for x in values[1:]]
    else:
        a,b = mu*parameter,(1-mu)*parameter
        if audit:
            relative = [0.]
            for k in range(length):
                relative.append(relative[-1]+log(length-k)-log(k+1)+log(a+k)-log(b+length-k-1))
            norm = stretch.logsum(relative,True)
            values = [r-norm for r in relative]
        else:
            offset = lgamma(a+b)-lgamma(length+a+b)-lgamma(a)-lgamma(b)
            values = [log(comb(length,k))+lgamma(k+a)+lgamma(length-k+b)+offset for k in range(length+1)]
    assert abs(stretch.logsum(values,audit))<1e-10
    return values


def fit(hist,tables):
    if not hist:
        return None
    scores = [fsum(n*tables[length][i][k] for (length,k),n in sorted(hist.items()))
              for i in range(len(next(iter(tables.values()))))]
    maximum = max(scores)
    return next(i for i,score in enumerate(scores) if maximum-score<=1e-9)


def summarize(words,prior_fits,audit,seed,budget):
    lengths = sorted({w['length'] for w in words})
    tables = {}
    for law,grid in GRID.items():
        tables[law] = {}
        for length in lengths:
            budget()
            tables[law][length] = [log_count(length,law,*parameters,audit) for parameters in grid]
    by_group = defaultdict(lambda:dict(n=0,observed=[0]*5,
        expected={m:[[] for _ in range(5)] for m in LAWS},scores={m:[] for m in LAWS},
        zero_brier={m:[] for m in LAWS}))
    chosen = []
    for fold in sorted({w['fold'] for w in words}):
        budget()
        fit_hist = defaultdict(Counter)
        test = []
        for w in words:
            if w['fold']==fold:
                test.append(w)
            else:
                l,k = w['length'],w['occupied']
                fit_hist[w['role'],band(l)][l,k] += 1
        selectors = {}
        for role,b in sorted({(w['role'],band(w['length'])) for w in test}):
            for law in GRID:
                i = fit(fit_hist[role,b],tables[law])
                selectors[role,b,law] = i
                chosen.append(dict(fold=fold,role=role,band=b,law=law,parameters=EMPTY[law] if i is None else GRID[law][i],
                                   fitting_n=fit_hist[role,b].total()))
        cache = {}
        for w in test:
            role,length,k,r = (w[key] for key in ('role','length','occupied','stretches'))
            key = role,length
            if key not in cache:
                budget()
                original = [prior_fits[fold,role,length,c] for c in range(length+1)]
                log_pk = {'CAT':[stretch.log_fraction(Fraction(x['k_exact'])) for x in original]}
                for law in GRID:
                    i = selectors[role,band(length),law]
                    log_pk[law] = log_count(length,law,*EMPTY[law],audit) if i is None else tables[law][length][i]
                expectation = {}
                for law,logs in log_pk.items():
                    bins = [[] for _ in range(5)]
                    for record,prob in zip(original,logs,strict=True):
                        for r_key,conditional in record['logs']['CHAIN'].items():
                            run = int(r_key)
                            joint = exp(prob+conditional)
                            bins[min(run,3)].append(joint)
                            bins[4].append(run*joint)
                    expectation[law] = [fsum(x) for x in bins]
                    assert abs(sum(expectation[law][:4])-1)<1e-10
                cache[key] = log_pk,expectation
            log_pk,expectation = cache[key]
            group = by_group[w['group']]
            group['n'] += 1
            group['observed'][min(r,3)] += 1
            group['observed'][4] += r
            for law in LAWS:
                group['scores'][law].append(log_pk[law][k]/stretch.LN2)
                group['zero_brier'][law].append((exp(log_pk[law][0])-int(k==0))**2)
                for j,value in enumerate(expectation[law]):
                    group['expected'][law][j].append(value)
    groups = {}
    for g,d in sorted(by_group.items()):
        n = d['n']
        groups[g] = dict(n=n,observed=d['observed'],
            score={law:fsum(d['scores'][law])/n for law in LAWS},
            brier={law:fsum(d['zero_brier'][law])/n for law in LAWS},
            expected={law:[fsum(x)/n for x in d['expected'][law]] for law in LAWS})
    comparisons = {}
    boot = base.reference_bootstrap if audit else base.bootstrap
    for left,right in (('BETA','SPIKE'),('BETA','CAT'),('SPIKE','CAT')):
        rows = [dict(group=g,glyphs=1,gain_bits=d['score'][left]-d['score'][right]) for g,d in groups.items()]
        comparisons[f'{left}-{right}'] = boot(rows,seed)
    n = len(groups)
    observed = [1000*fsum(x['observed'][j]/x['n'] for x in groups.values())/n for j in range(5)]
    rates = {}
    for law in LAWS:
        expected = [1000*fsum(x['expected'][law][j] for x in groups.values())/n for j in range(5)]
        brier = fsum(x['brier'][law] for x in groups.values())/n
        rates[law] = dict(expected=expected,brier=brier,passes=all(abs(x-y)<=5 for x,y in zip(observed,expected,strict=True)))
    return dict(observed=observed,rates=rates,comparisons=comparisons,group_results=groups,fit=chosen)


def evaluate(payload,audit,budget,checkpoint,limits=(1000,20)):
    assert payload['outcome']=='STRETCH_TAIL_CHAIN' and set(payload['views'])==set(prior.VIEWS)
    projected = {}
    for name in prior.VIEWS:
        v = payload['views'][name]
        words,_ = prior.frame(v)
        projected[name] = words,{tuple(key):value for key,value in v['fitted']}
    support = {v:dict(words=len(w),groups=len({r['group'] for r in w})) for v,(w,_) in projected.items()}
    checkpoint(dict(stage='OCCUPANCY_SUPPORT',support=support))
    if any(x['words']<limits[0] or x['groups']<limits[1] for x in support.values()):
        return dict(outcome='UNASSESSABLE_OCCUPANCY_SUPPORT',support=support)
    result = {}
    for i,(v,(words,prior_fits)) in enumerate(projected.items()):
        result[v] = summarize(words,prior_fits,audit,1662000+i,budget)
        checkpoint(dict(stage='OCCUPANCY_VIEW',view=v,rates=result[v]['rates']))
    def win(name,sign):
        return all(sign*d['comparisons'][name]['summary']['mean']>.02 and
                   sign*d['comparisons'][name]['summary']['low' if sign==1 else 'high']>1e-10
                   for d in result.values())
    outcome = 'UNRESOLVED_OCCUPANCY_LAW'
    if win('BETA-SPIKE',1) and win('BETA-CAT',1):
        outcome = 'BETA_WINS'
    if win('BETA-SPIKE',-1) and win('SPIKE-CAT',1):
        outcome = 'SPIKE_WINS'
    return dict(outcome=outcome,support=support,views=result,
                full_rate_fit={law:all(d['rates'][law]['passes'] for d in result.values()) for law in LAWS})


def run_once(path,digest,out,audit,freeze):
    phase = 'auditor' if audit else 'producer'
    start = time.monotonic()
    peak,consumed = 0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze))
    def budget():
        nonlocal peak
        peak = max(peak,stretch.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(stretch.encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            payload = json.loads(prior.common.historical.historical.read(path,digest))
            result = evaluate(payload,audit,budget,checkpoint)
        budget()
        return stretch.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def qualify_grid():
    for law,parameters in (('BETA',(.35,2)),('SPIKE',(.35,.45))):
        table = {}
        histogram = {}
        for length in (5,9):
            table[length] = [log_count(length,law,*p,False) for p in GRID[law]]
            logs = log_count(length,law,*parameters,True)
            assert max(abs(x-y) for x,y in zip(logs,table[length][GRID[law].index(parameters)],strict=True))<1e-10
            histogram.update({(length,k):round(100000*exp(x)) for k,x in enumerate(logs)})
        assert GRID[law][fit(histogram,table)]==parameters
    assert fit({}, {}) is None


def fixture(n):
    v = prior.fixture(n)
    _,fits,_ = stretch.prepare(v['words'],False,lambda:None)
    v['fitted'] = [[list(k),d] for k,d in sorted(fits.items())]
    return v


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify_grid()
    payload = dict(outcome='STRETCH_TAIL_CHAIN',views={v:fixture(n) for v,n in zip(prior.VIEWS,(5000,12676),strict=True)})
    path = out+'/invented.json.gz'
    base.write(path,payload,True)
    digest = base.sha(path)
    refused = evaluate(payload,False,lambda:None,lambda _:None,(999999,20))
    assert refused['outcome']=='UNASSESSABLE_OCCUPANCY_SUPPORT'
    for audit in (False,True):
        receipt = run_once(path,digest,out,audit,'0'*40)
    assert receipt['status']=='AUDIT_PASS'
    p = base.readgz(out+'/producer.json.gz')
    for v,rows in payload['views'].items():
        folds = Counter(w['fold'] for w in rows['words'])
        assert all(d['fitting_n']==len(rows['words'])-folds[d['fold']] for d in p['views'][v]['fit'])
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['normalization','recurrence and closed form','grid recovery','off-fold counts',
                'refusal','full-size gzip','retained audit candidate']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    phase = 'auditor' if audit else 'producer'
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==prior.SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    print(json.dumps(run_once(*next(iter(prior.SOURCES[phase].items())),OUT,audit,freeze)))


if __name__=='__main__':
    main()
