"""Test exchangeable background gaps around multiple internal i/e stretches."""
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate, groupby, product
from math import comb, lcm
from pathlib import Path
from random import Random
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1659 as prior

stretch,base = prior.stretch,prior.base
OUT = 'results/E1663'
REG = 'data/metadata/E1663_registration.json'
PROTOCOL = 'experiments/E1663_STRETCH_GAP_ALLOCATION_PROTOCOL.md'
CODE = 'tools/E1663.py'


def describe(mask,audit):
    if sum(mask)==0:
        return 'ABSENT',None
    if mask[0] or mask[-1]:
        return 'ENDPOINT_OCCUPIED',None
    if audit:
        runs = [len(list(x)) for _,x in groupby(mask)]
    else:
        switches = [0]+[i for i in range(1,len(mask)) if mask[i]!=mask[i-1]]+[len(mask)]
        runs = [b-a for a,b in zip(switches,switches[1:])]
    gaps,occupied = runs[::2],runs[1::2]
    assert len(gaps)==len(occupied)+1
    assert [sign for i,n in enumerate(runs) for sign in [i%2]*n]==list(mask)
    if len(occupied)<2:
        return 'SINGLE_STRETCH',None
    budget = sum(gaps)-len(gaps)
    inner = sum(gaps[1:-1])-len(gaps)+2
    assert 0<=inner<=budget
    return ('MOBILE' if budget else 'IMMOBILE'),[occupied,gaps,budget,inner]


def cumulative(budget,stretches,audit):
    weights = [comb(x+stretches-2,stretches-2)*(budget-x+1) for x in range(budget+1)]
    if audit:
        assert weights==[comb(x+stretches-2,x)*sum(1 for _ in range(budget-x+1)) for x in range(budget+1)]
    assert sum(weights)==comb(budget+stretches,stretches)
    assert Fraction(sum(x*n for x,n in enumerate(weights)),sum(weights))==Fraction(budget*(stretches-1),stretches+1)
    return tuple(accumulate(weights))


def select(word_list,audit):
    ledger,selected,classes = [],[],Counter()
    for row in word_list:
        state,data = describe(row['mask'],audit)
        classes[state] += 1
        entry = [row['locus'],row['position'],row['group'],state,data]
        ledger.append(entry)
        if state=='MOBILE':
            selected.append(entry)
    assert sum(classes.values())==len(word_list)
    return selected,dict(counts=classes,ledger=ledger,
        support=dict(words=len(selected),groups=len({row[2] for row in selected})))


def score(rows,audit,view_index,budget):
    n = Counter(r[2] for r in rows)
    coef = {}
    choices = []
    observed_group = defaultdict(Fraction)
    scale = 1
    for _,_,group,_,(occupied,_,surplus,inner) in rows:
        stretches = len(occupied)
        key = surplus,stretches,n[group]
        if key not in coef:
            counts = cumulative(surplus,stretches,audit)
            residuals = tuple(Fraction(x,surplus)-Fraction(stretches-1,stretches+1) for x in range(surplus+1))
            weighted = tuple(x/(len(n)*n[group]) for x in residuals)
            for v in weighted:
                scale = lcm(scale,v.denominator)
            coef[key] = counts,residuals,weighted
        choices.append((key,inner))
        observed_group[group] += coef[key][1][inner]
    table = {k:(counts,[int(x*scale) for x in weighted]) for k,(counts,_,weighted) in coef.items()}
    observed = sum(table[k][1][x] for k,x in choices)
    boot = base.reference_bootstrap if audit else base.bootstrap
    summary = boot([dict(group=g,glyphs=n[g],gain_bits=float(s)) for g,s in sorted(observed_group.items())],
                    1663000+view_index)
    assert abs(summary['summary']['mean']-observed/scale)<1e-10
    rng = Random(1663100+view_index)
    low,high,draws = 0,0,[]
    for draw in range(199):
        if draw%10==0:
            budget()
        assignment = []
        score_int = 0
        for key,_ in choices:
            bounds,values = table[key]
            rank = rng.randrange(bounds[-1])
            x = next(i for i,c in enumerate(bounds) if rank<c) if audit else bisect_right(bounds,rank)
            assignment.append(x)
            score_int += values[x]
        low += score_int<=observed
        high += score_int>=observed
        draws.append([sha256(stretch.encode(assignment)).hexdigest(),score_int/scale])
    return dict(group_range=summary,low_tail=low,high_tail=high,reference=draws)


def evaluate(payload,audit,budget,checkpoint,limits=(35,10)):
    assert payload['outcome']=='STRETCH_TAIL_CHAIN' and set(payload['views'])==set(prior.VIEWS)
    views,rows = {},{}
    for v in prior.VIEWS:
        budget()
        words,_ = prior.frame(payload['views'][v])
        rows[v],views[v] = select(words,audit)
        checkpoint(dict(view=v,support=views[v]['support'],counts=views[v]['counts']))
    if any(r['support']['words']<limits[0] or r['support']['groups']<limits[1] for r in views.values()):
        return dict(outcome='UNASSESSABLE_STRETCH_GAP_SUPPORT',views=views)
    for i,v in enumerate(prior.VIEWS):
        views[v]['scoring'] = score(rows[v],audit,i,budget)
    def direction(sign):
        for view in views.values():
            result = view['scoring']
            summary = result['group_range']['summary']
            bound = summary['low' if sign==1 else 'high']
            tail = result['high_tail' if sign==1 else 'low_tail']
            if sign*summary['mean']<=.10 or sign*bound<=1e-10 or tail:
                return False
        return True
    outcome = ('INTERIOR_SURPLUS' if direction(1) else 'MARGIN_SURPLUS' if direction(-1)
               else 'UNRESOLVED_STRETCH_GAP_ALLOCATION')
    return dict(outcome=outcome,views=views)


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


def qualify():
    for length in range(1,11):
        counts = defaultdict(Counter)
        for mask in product((0,1),repeat=length):
            d = describe(mask,False)
            assert d==describe(mask,True)
            if d[0]=='MOBILE':
                occupied,_,budget,inner = d[1]
                counts[tuple(occupied),budget][inner] += 1
        for (occupied,budget),hist in counts.items():
            expected = cumulative(budget,len(occupied),False)
            assert expected==cumulative(budget,len(occupied),True)
            assert tuple(accumulate(hist[i] for i in range(budget+1)))==expected
    assert describe([0,1,0,1,0],False)[0]=='IMMOBILE'


def fixture(n):
    v = prior.fixture(n)
    for i,(w,s) in enumerate(zip(v['words'],v['ledger'],strict=True)):
        mask = [0,0,1,0,1,1,0,0] if i%13==0 else [0,1,1,0,0]
        bits,k,r = stretch.observed(''.join('i' if x else 'a' for x in mask),False)
        informative = prior.common.eligible((len(bits),k,r))
        w.update(mask=mask,length=len(bits),occupied=k,stretches=r,informative=informative)
        s.update(conditional_chain_minus_one=.1 if informative else None)
    return v


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    payload = dict(outcome='STRETCH_TAIL_CHAIN',views={v:fixture(n) for v,n in zip(prior.VIEWS,(5000,12676),strict=True)})
    path = out+'/invented.json.gz'
    base.write(path,payload,True)
    digest = base.sha(path)
    refused = evaluate(payload,False,lambda:None,lambda _:None,(999999,10))
    assert refused['outcome']=='UNASSESSABLE_STRETCH_GAP_SUPPORT'
    for audit in (False,True):
        receipt = run_once(path,digest,out,audit,'0'*40)
    assert receipt['status']=='AUDIT_PASS' and receipt['outcome']=='MARGIN_SURPLUS'
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exhaustive small masks and compositions','independent decomposition','immobile gaps',
                'exact two-way sampling','support refusal','17,676 rows','gzip and complete retention']))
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
