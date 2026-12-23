"""Count held cross-line two-position mismatches against a fixed marginal."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from math import comb
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1785 as prior

base,page,edits,aligned,encode = prior.base,prior.page,prior.edits,prior.aligned,prior.encode
control,bound,historical = prior.control,prior.bound,prior.historical
SOURCE,NATIVE,FORMS = prior.SOURCE,prior.NATIVE,prior.FORMS
OUT = 'results/E1805'
REG = 'data/metadata/E1805_registration.json'
PROTOCOL = 'experiments/E1805_CONDITIONAL_TWO_POSITION_PROTOCOL.md'
CODE = 'tools/E1805.py'
MARGIN = F(1,200)


def projection_square(weights, omit):
    buckets = Counter()
    for w,n in weights.items():
        if len(omit)==1:
            i, = omit
            key = w[:i]+w[i+1:]
        else:
            i,j = omit
            key = w[:i]+w[i+1:j]+w[j+1:]
        buckets[key] += n
    return sum(x*x for x in buckets.values())


def reference_two(weights,length,budget):
    result = 0
    for i,j in combinations(range(length),2):
        budget()
        buckets = defaultdict(Counter)
        for w,n in weights.items():
            buckets[w[:i],w[i+1:j],w[j+1:]][w[i],w[j]] += n
        for z in buckets.values():
            if len(z)<2:
                continue
            a,b = Counter(),Counter()
            for (x,y),n in z.items():
                a[x] += n
                b[y] += n
            result += z.total()**2-sum(n*n for n in a.values())-sum(n*n for n in b.values())
            result += sum(n*n for n in z.values())
    return result


def moment(weights,length,audit,budget):
    total = sum(weights.values())**2
    same = sum(n*n for n in weights.values())
    one = sum(projection_square(weights,(i,)) for i in range(length))-length*same
    if audit:
        two = reference_two(weights,length,budget)
    else:
        two = sum(projection_square(weights,(i,j)) for i,j in combinations(range(length),2))
        two -= (length-1)*one+comb(length,2)*same
    assert min(same,one,two)>=0 and same+one+two<=total
    return total,same,one,two


def observed(rows,audit):
    out = defaultdict(lambda:[0,0,0,0])
    if audit:
        pairs = ((a,b,1) for l,r in combinations(rows,2) for a,b in product(l.elements(),r.elements()))
    else:
        pairs = ((a,b,i*j) for l,r in combinations(rows,2) for (a,i),(b,j) in product(l.items(),r.items()))
    for a,b,m in pairs:
        if len(a)!=len(b):
            continue
        dest = out[len(a)]
        dest[0] += m
        count = sum(x!=y for x,y in zip(a,b,strict=True))
        if count<=2:
            dest[count+1] += m
    return dict(out)


def summarize(rows,seed,audit):
    groups = {}
    totals = [0]*4
    unsupported = 0
    for g,cells in sorted(rows.items()):
        observed_counts = [0]*4
        n = 0
        predicted = F(0)
        for counts,masses in cells:
            for i,x in enumerate(counts):
                observed_counts[i] += x
                totals[i] += x
            eligible = counts[0]-counts[1]-counts[2]
            if not eligible:
                continue
            d = masses[0]-masses[1]-masses[2]
            n += eligible
            if not d:
                unsupported += 1
            else:
                predicted += F(eligible*masses[3],d)
        if n:
            groups[g] = dict(counts=observed_counts,eligible=n,expected=str(predicted))
    n = totals[0]-totals[1]-totals[2]
    h = totals[3]
    support = len(groups)>=20 and n>=3000 and min(h,n-h)>=100 and not unsupported
    out = dict(counts=totals,eligible=n,groups=len(groups),support=support,
               undefined_cells=unsupported,ledger=groups,status='UNASSESSABLE')
    if not support:
        return out
    z = [(F(r['counts'][3],r['eligible']), F(r['expected'])/r['eligible']) for r in groups.values()]
    avg = [sum(y)/len(z) for y in zip(*z,strict=True)]
    gaps = [a-b for a,b in z]
    total = sum(gaps)
    gap = total/len(z)
    deletion = [(total-x)/(len(z)-1) for x in gaps]
    bootstrap = base.reference_bootstrap if audit else base.bootstrap
    interval = bootstrap([dict(group=g,glyphs=1,gain_bits=float(x)) for g,x in
                          zip(groups,gaps,strict=True)],seed)['summary']
    status = 'OPEN'
    if min(gap,*deletion)>MARGIN and interval['low']>0:
        status = 'EXCESS'
    if max(gap,*deletion)<-MARGIN and interval['high']<0:
        status = 'DEFICIT'
    return out|dict(observed=float(avg[0]),predicted=float(avg[1]),gap=float(gap),range=interval,
                    deletion=[float(min(deletion)),float(max(deletion))],status=status)


def corpus(data,labels,seed,audit,budget,checkpoint):
    counts = control.training_counts(data)
    groups = {v:{} for v in labels}
    training = {}
    for held in range(5):
        budget()
        pools = [sum((r[i] for k,r in counts.items() if k!=held),Counter()) for i in range(2)]
        if not all(pools):
            continue
        assert not ({r['group'] for r in data if r['fold']==held}&
                    {r['group'] for r in data if r['fold']!=held})
        frames,selection = control.frame(data,pools,held,audit,budget)
        training[str(held)] = dict(selection=selection,moments={})
        for label,pool,frame in zip(labels,pools,frames,strict=True):
            by_length = defaultdict(dict)
            for w,n in sorted(pool.items()):
                by_length[len(w)][w] = n+1
            assert not (groups[label].keys()&frame.keys())
            law = {l:moment(q,l,audit,budget) for l,q in sorted(by_length.items())}
            training[str(held)]['moments'][label] = law
            for g,pages in sorted(frame.items()):
                budget()
                groups[label][g] = [(q,law[l]) for rows in pages.values()
                                    for l,q in sorted(observed(rows,audit).items())]
        checkpoint(dict(corpus=labels[0],fold=held,paired_positions=selection['selected']))
    return {v:summarize(q,seed+i,audit) for i,(v,q) in enumerate(groups.items())},training


def evaluate(native_raw,historical_raw,split,folds,audit,budget,checkpoint,owned):
    native_data,native_lineage = control.native_positions(native_raw,split,folds,audit,budget,owned)
    if native_data is None:
        out = 'UNASSESSABLE_ALIGNMENT'
        return dict(outcome=out,decision=dict(status=out),views={},lineage=native_lineage)
    history,historical_lineage = control.paired_history(historical_raw,audit,budget,owned)
    native,a = corpus(native_data,NATIVE,1805000,audit,budget,checkpoint)
    historical_views,b = corpus(history,FORMS,1805002,audit,budget,checkpoint)
    assert {k:v for k,v in native[NATIVE[0]].items() if k not in ('range','status')}=={
        k:v for k,v in native[NATIVE[1]].items() if k not in ('range','status')}
    def direction(z):
        states = {x['status'] for x in z.values()}
        return 'UNASSESSABLE' if 'UNASSESSABLE' in states else next(iter(states)) if len(states)==1 else 'MIXED'
    x,y = direction(native),direction(historical_views)
    out = 'NATIVE_'+x+'_HISTORICAL_'+y
    return dict(outcome=out,decision=dict(status=out,native=x,historical=y),
                views=native|historical_views,training=dict(native=a,historical=b),
                native_lineage=native_lineage,historical_lineage=historical_lineage)


def qualify():
    words = dict(aa=2,ab=1,ba=1,bb=2)
    for audit in (False,True):
        assert moment(words,2,audit,lambda:None)==(36,10,16,10)
        assert moment({'abc':3},3,audit,lambda:None)==(9,9,0,0)
    rows = [Counter(aa=2,ba=1),Counter(aa=1,bb=2,ab=1),Counter(aaa=1)]
    assert observed(rows,False)==observed(rows,True)=={2:[12,2,5,5]}
    groups = {f'G{i}':[([200,1,1,50],(100,5,5,10))] for i in range(25)}
    for audit in (False,True):
        assert summarize(groups,1805000,audit)['status']=='EXCESS'
        assert summarize({'G0':[([200,1,1,50],(4,4,0,0))]},1805000,audit)['undefined_cells']==1


def run_once(native_source,historical_source,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress, (ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal:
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
            native_raw = edits.read_archive(*native_source,True)
            log_pass(historical_source,'DERIVED_PAIRED_HISTORICAL')
            historical_raw = historical.historical.read(*historical_source)
            result = evaluate(native_raw,historical_raw,split,folds,audit,budget,checkpoint,owned)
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
    assert set(r['views'])==set(NATIVE+FORMS)
    assert all(len(states)==5 for states in r['training'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['weighted projection and independent bucket counts','sparse stock and undefined condition',
                'literal observations and positive conditional decision','full invented four-reading audit']))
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
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    native_source = next((k,v) for k,v in SOURCE.items() if k not in historical.SOURCE)
    historical_source = next(iter(historical.SOURCE.items()))
    print(json.dumps(run_once(native_source,historical_source,split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
