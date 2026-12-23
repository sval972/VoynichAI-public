"""Score serial i/e presence with exact fixed-inventory line normalizers."""
from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from hashlib import sha256
from itertools import product
from math import comb, exp, fsum, log, prod
from pathlib import Path
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1659 as prior

stretch,base = prior.stretch,prior.base
OUT = 'results/E1664'
REG = 'data/metadata/E1664_registration.json'
PROTOCOL = 'experiments/E1664_SERIAL_OCCUPANCY_PROTOCOL.md'
CODE = 'tools/E1664.py'
MODELS = {'UNIFORM':('1',),'PERSISTENCE':('5/4','3/2','2'),'ALTERNATION':('4/5','2/3','1/2')}
WEIGHTS = [w for values in MODELS.values() for w in values]


def setup(lengths,bits):
    groups = {l:i for i,l in enumerate(sorted(set(lengths[1:-1])))}
    cells = [groups[l] if 0<i<len(bits)-1 else -1 for i,l in enumerate(lengths)]
    quota = tuple(sum(b for c,b in zip(cells,bits,strict=True) if c==j) for j in range(len(groups)))
    available = tuple(cells.count(i) for i in range(len(groups)))
    return cells,quota,available


def choices(fixed,cell,remain,available):
    if cell==-1:
        yield fixed,remain
    else:
        if available[cell]>remain[cell]:
            yield 0,remain
        if remain[cell]:
            yield 1,remain[:cell]+(remain[cell]-1,)+remain[cell+1:]


def polynomial(lengths,bits,audit,budget):
    if audit:
        lengths,bits = lengths[::-1],bits[::-1]
    cells,quota,available = setup(lengths,bits)
    suffix = [available]
    for cell in cells:
        before = suffix[-1]
        suffix.append(before if cell==-1 else before[:cell]+(before[cell]-1,)+before[cell+1:])
    states = 0
    def charge(n):
        nonlocal states
        states += n
        assert states<=250_000,'LINE_STATE_CAP'
        if states//1000 != (states-n)//1000:
            budget()
    if audit:
        @cache
        def visit(i,remaining,previous):
            if i==len(bits):
                assert not any(remaining)
                return {0:1}
            result = Counter()
            for b,left in choices(bits[i],cells[i],remaining,suffix[i]):
                for count,n in visit(i+1,left,b).items():
                    result[count+int(previous==b)] += n
            charge(len(result))
            return result
        output = visit(0,quota,-1)
        visit.cache_clear()
    else:
        table = {(quota,-1,0):1}
        for i,cell in enumerate(cells):
            new = Counter()
            for (left,previous,agree),n in table.items():
                for b,remain in choices(bits[i],cell,left,suffix[i]):
                    new[remain,b,agree+int(previous==b)] += n
            charge(len(new))
            table = new
        output = Counter()
        for (remaining,_,agree),n in table.items():
            assert not any(remaining)
            output[agree] += n
    assert sum(output.values())==prod(comb(s,n) for s,n in zip(available,quota,strict=True))
    return dict(sorted(output.items())),states


def equal(bits):
    return sum(a==b for a,b in zip(bits,bits[1:]))


def prepare(view,audit,budget):
    words,_ = prior.frame(view)
    lines = defaultdict(list)
    for w in words:
        lines[w['locus']].append(w)
    rows,states = [],0
    for locus,items in sorted(lines.items()):
        budget()
        n = len(items)
        info = {k:items[0][k] for k in ('group','page','fold')}
        assert all(w['position']==i and all(w[k]==v for k,v in info.items()) for i,w in enumerate(items,1))
        assert [w['role'] for w in items]==['FIRST' if i==0 else 'LAST' if i==n-1 else 'BODY' for i in range(n)]
        lengths = [w['length'] for w in items]
        bits = [int(w['occupied']>0) for w in items]
        hist,used = polynomial(lengths,bits,audit,budget)
        states += used
        assert states<=2_000_000,'VIEW_STATE_CAP'
        observed = equal(bits)
        assert observed in hist
        rows.append(info | dict(locus=locus,lengths=lengths,bits=bits,hist=hist,observed=observed,
                                junctions=n-1))
    mobile = [row for row in rows if len(row['hist'])>1]
    support = dict(lines=len(rows),mobile_lines=len(mobile),mobile_groups=len({r['group'] for r in mobile}),
                   junctions=sum(r['junctions'] for r in rows))
    return rows,support


def prediction(row,weight,audit):
    log_weight = stretch.log_fraction(Fraction(weight))
    outcomes = [(j,log(n)+j*log_weight) for j,n in row['hist'].items()]
    z = stretch.logsum([x for _,x in outcomes],audit)
    return ((row['observed']*log_weight-z)/stretch.LN2,fsum(j*exp(x-z) for j,x in outcomes))


def best(grid,likelihood):
    highest = max(likelihood[w] for w in grid)
    return next(w for w in grid if highest-likelihood[w]<=1e-10)


def summarize(rows,audit,seed,budget):
    fits = {}
    for row in rows:
        budget()
        row['predictions'] = {w:prediction(row,w,audit) for w in WEIGHTS}
    for fold in sorted({r['fold'] for r in rows}):
        train = [r for r in rows if r['fold']!=fold]
        likelihood = {w:fsum(r['predictions'][w][0] for r in train) for w in WEIGHTS}
        fits[fold] = {name:best(grid,likelihood) for name,grid in MODELS.items()}
    groups = defaultdict(list)
    for row in rows:
        row['selected'] = {name:row['predictions'][w] for name,w in fits[row['fold']].items()}
        groups[row['group']].append(row)
    totals = {g:sum(r['junctions'] for r in items) for g,items in groups.items()}
    positive = [g for g in sorted(groups) if totals[g]]
    boot = base.reference_bootstrap if audit else base.bootstrap
    comparisons = {}
    for a,b in (('PERSISTENCE','ALTERNATION'),('PERSISTENCE','UNIFORM'),('ALTERNATION','UNIFORM')):
        estimates = [dict(group=g,glyphs=totals[g],
            gain_bits=fsum(r['selected'][a][0]-r['selected'][b][0] for r in groups[g])) for g in positive]
        comparisons[a+'-'+b] = boot(estimates,seed)
    observed = 1000*fsum(sum(r['observed'] for r in groups[g])/totals[g] for g in positive)/len(positive)
    expected = {name:1000*fsum(fsum(r['selected'][name][1] for r in groups[g])/totals[g] for g in positive)/len(positive)
                for name in MODELS}
    return dict(fits=fits,comparisons=comparisons,observed=observed,expected=expected,
                rate_fit={k:abs(x-observed)<=5 for k,x in expected.items()})


def evaluate(payload,audit,budget,checkpoint,limits=(50,15)):
    assert payload['outcome']=='STRETCH_TAIL_CHAIN' and set(payload['views'])==set(prior.VIEWS)
    views = {}
    for v in prior.VIEWS:
        rows,support = prepare(payload['views'][v],audit,budget)
        checkpoint(dict(view=v,support=support))
        views[v] = dict(rows=rows,support=support)
    if any(p['support']['mobile_lines']<limits[0] or p['support']['mobile_groups']<limits[1] for p in views.values()):
        return dict(outcome='UNASSESSABLE_SERIAL_OCCUPANCY_SUPPORT',views=views)
    for i,v in enumerate(prior.VIEWS):
        views[v].update(summarize(views[v]['rows'],audit,1664000+i,budget))
    def wins(key,sign):
        return all(sign*p['comparisons'][key]['summary']['mean']>.01 and
                   sign*p['comparisons'][key]['summary']['low' if sign==1 else 'high']>1e-10 for p in views.values())
    between = 'PERSISTENCE-ALTERNATION'
    outcome = 'UNRESOLVED_SERIAL_OCCUPANCY'
    if wins(between,1) and wins('PERSISTENCE-UNIFORM',1):
        outcome = 'PERSISTENCE_WINS'
    if wins(between,-1) and wins('ALTERNATION-UNIFORM',1):
        outcome = 'ALTERNATION_WINS'
    if wins('PERSISTENCE-UNIFORM',-1) and wins('ALTERNATION-UNIFORM',-1):
        outcome = 'UNIFORM_WINS'
    return dict(outcome=outcome,views=views,
                joint_rate_fit={name:all(p['rate_fit'][name] for p in views.values()) for name in MODELS})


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


def qualify_polynomial():
    for length in range(1,9):
        lengths = [4+i%2 for i in range(length)]
        templates = defaultdict(Counter)
        for bits in product((0,1),repeat=length):
            _,quota,_ = setup(lengths,bits)
            key = (bits[0],bits[-1],quota)
            templates[key][equal(bits)] += 1
        for bits in product((0,1),repeat=length):
            _,quota,_ = setup(lengths,bits)
            assert all(polynomial(lengths,bits,a,lambda:None)[0]==dict(templates[bits[0],bits[-1],quota]) for a in (False,True))


def fixture(n):
    words,scores = [],[]
    for start in range(0,n,8):
        length = min(8,n-start)
        line = start//8
        for i in range(length):
            context = dict(group=f'g{line%55}',page=f'p{line%55}',fold=line%5,locus=f'l{line:04}',position=i+1)
            mask = [0,0,1,0,0] if i>=3 else [0]*5
            words.append(context | dict(length=5,occupied=sum(mask),stretches=sum(mask),mask=mask,informative=False,
                                        word_sha256=sha256(str(mask).encode()).hexdigest(),
                                        role='FIRST' if i==0 else 'LAST' if i==length-1 else 'BODY'))
            scores.append(context | dict(conditional_chain_minus_one=None))
    return dict(words=words,ledger=scores)


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify_polynomial()
    payload = dict(outcome='STRETCH_TAIL_CHAIN',views={v:fixture(n) for v,n in zip(prior.VIEWS,(5000,12676),strict=True)})
    path = out+'/invented.json.gz'
    base.write(path,payload,True)
    digest = base.sha(path)
    refused = evaluate(payload,False,lambda:None,lambda _:None,(999999,15))
    assert refused['outcome']=='UNASSESSABLE_SERIAL_OCCUPANCY_SUPPORT'
    for audit in (False,True):
        receipt = run_once(path,digest,out,audit,'0'*40)
    assert receipt['status']=='AUDIT_PASS' and receipt['outcome']=='PERSISTENCE_WINS'
    p = base.readgz(out+'/producer.json.gz')
    assert all(x['PERSISTENCE']=='2' for v in p['views'].values() for x in v['fits'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['enumerated exact line density','independent reverse recurrence','known weight recovery',
                'singleton and role conservation','refusal','17,676 rows','gzip and complete retention']))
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
