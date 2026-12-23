"""Test a sign bound on cross-line mark allocation between two word roles."""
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
from tools import E1827 as earlier

base,page,edits,aligned,encode = earlier.base,earlier.page,earlier.edits,earlier.aligned,earlier.encode
bound = earlier.bound
SOURCE = earlier.SOURCE
OUT = 'results/E1834'
REG = 'data/metadata/E1834_registration.json'
PROTOCOL = 'experiments/E1834_ROLE_MARK_ANTIPERSISTENCE_PROTOCOL.md'
CODE = 'tools/E1834.py'
MARGIN = F(1,200)
PROBES = tuple(q for q in product(range(3),repeat=4) if min(q)==0 and max(q)==2 and q<tuple(2-x for x in q))


def state(w):
    return 2*int(w.startswith('q'))+int(w.endswith('y'))


def frame(entries):
    cells = [defaultdict(lambda:defaultdict(list)),defaultdict(lambda:defaultdict(list))]
    retained = []
    for l,r in sorted(entries.items()):
        words,units = r['tokens'],r['units']
        k = len(words)-1
        if k<2:
            continue
        labels = tuple(state(words[i]) for i in (1,-1))
        widths = tuple((len(words[i]),len(units[i])) for i in (1,-1))
        g,p,h = (r[x] for x in ('group','page','fold'))
        cells[0][h,g][p,k].append(labels)
        cells[1][h,g][p,k,*widths].append(labels)
        retained.append([l,p,g,h,k,labels,widths])
    return cells,dict(strict=len(entries),retained=len(retained),sha=sha256(encode(retained)).hexdigest())


def moments(values,audit):
    if audit:
        pairs = [a*b for a,b in combinations(values,2)]
        return len(pairs),sum(x!=0 for x in pairs),sum(pairs)
    return (comb(len(values),2),comb(sum(x!=0 for x in values),2),
            (sum(values)**2-sum(x*x for x in values))//2)


def measures(cells,probe,audit):
    totals = [0,0,0]
    for values in cells.values():
        if len(values)<2:
            continue
        row = moments([probe[a]-probe[b] for a,b in values],audit)
        for j,x in enumerate(row):
            totals[j] += x
    return totals


def train(cells,held,audit,budget):
    fit = [z for (h,_),z in sorted(cells.items()) if h!=held]
    possible = []
    support = []
    for f in PROBES:
        budget()
        z = [measures(q,f,audit) for q in fit]
        covered = sum(m>0 for _,m,_ in z)
        informative = sum(m for _,m,_ in z)
        qualifies = covered>=8 and informative>=40
        support.append(dict(probe=f,groups=covered,informative=informative,qualifies=qualifies))
        if qualifies:
            values = [F(s,4*n) for n,_,s in z if n]
            mean = sum(values)/len(values)
            possible.append((mean,f,covered,informative))
    if not possible:
        return dict(probe=None,eligible_probes=0,training=support)
    rate,probe,g,n = min(possible)
    return dict(probe=probe,train_product=str(rate),train_groups=g,train_informative=n,
                eligible_probes=len(possible),training=support)


def summarize(groups,complete,seed,audit):
    keep = {g:z for g,z in sorted(groups.items()) if z[0]}
    n = len(keep)
    support = complete and sum(z[1]>0 for z in keep.values())>=15 and sum(z[1] for z in keep.values())>=100
    counts = [sum(z[j] for z in keep.values()) for j in range(3)]
    out = dict(support=support,status='UNASSESSABLE',groups=n,informative_groups=sum(z[1]>0 for z in keep.values()),
               totals=counts,ledger=groups)
    if not support:
        return out
    rates = {g:F(s,4*n) for g,(n,_,s) in keep.items()}
    total = sum(rates.values())
    mean = total/n
    omitted = [(total-x)/(n-1) for x in rates.values()]
    boot = base.reference_bootstrap if audit else base.bootstrap
    r = boot([dict(group=g,glyphs=1,gain_bits=float(x)) for g,x in rates.items()],seed)['summary']
    status = 'NEGATIVE' if max(mean,*omitted)<-MARGIN and r['high']<0 else 'OPEN'
    return out|dict(status=status,mean=float(mean),deletion=[float(min(omitted)),float(max(omitted))],range=[r['low'],r['high']])


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    records,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views,training,identities = {},{},{}
    for i,(v,z) in enumerate(records.items()):
        cells,identity = frame(z)
        identities[v] = identity
        groups = [{},{}]
        choices = {}
        helds = sorted({r['fold'] for r in z.values()})
        for held in helds:
            known = {g for h,g in cells[0] if h!=held}
            assert not (known&{g for h,g in cells[0] if h==held})
            chosen = train(cells[0],held,audit,budget)
            choices[str(held)] = chosen
            probe = chosen['probe']
            if probe is not None:
                for j,q in enumerate(cells):
                    for (h,g),c in sorted(q.items()):
                        if h==held:
                            assert g not in groups[j]
                            groups[j][g] = measures(c,probe,audit)
            checkpoint(dict(view=v,fold=held,probe=probe,eligible_probes=chosen['eligible_probes']))
        complete = len(choices)==5 and all(z['probe'] is not None for z in choices.values())
        views[v] = {m:summarize(q,complete,1834000+2*i+j,audit)
                    for j,(m,q) in enumerate(zip(('COUNT','WIDTH'),groups,strict=True))}
        training[v] = choices
    statuses = {z['COUNT']['status'] for z in views.values()}
    out = 'OPEN_STATIONARY_PAGE_ROLE'
    if 'UNASSESSABLE' in statuses:
        out = 'UNASSESSABLE_PAGE_ROLE_ANTIPERSISTENCE'
    elif statuses=={'NEGATIVE'}:
        out = 'HELD_PAGE_ROLE_ANTIPERSISTENCE'
    return dict(outcome=out,decision=dict(status=out),views=views,training=training,identities=identities,source_policy_counts=policy)


def qualify():
    assert len(PROBES)==25 and all(q not in PROBES for q in [tuple(2-x for x in r) for r in PROBES])
    assert [state(w) for w in ('a','ay','qa','qay')]==list(range(4))
    for audit in (False,True):
        assert moments([-2,0,2],audit)==(3,1,-4)
        assert moments([2,2,2],audit)==(3,3,12)
        assert moments([0,0],audit)==(1,0,0)
        base_cells = {(f'page{i}',4):[(1,2),(2,1)] for i in range(6)}
        population = {(0,f'A{i:02}'):base_cells for i in range(10)}
        chosen = train(population,1,audit,lambda:None)
        assert F(chosen['train_product'])==-1 and chosen['train_informative']==60
        wrong = {(1,f'B{i:02}'):{k:[(0,3),(3,0)] for k in base_cells} for i in range(10)}
        assert train(population|wrong,1,audit,lambda:None)==chosen
        toy = {f'G{i:02}':(6,6,-24) for i in range(20)}
        assert summarize(toy,True,1834000,audit)['status']=='NEGATIVE'
        assert summarize(toy,False,1834000,audit)['status']=='UNASSESSABLE'
        assert summarize({g:(n,m,-s) for g,(n,m,s) in toy.items()},True,1834000,audit)['status']=='OPEN'
    e = {f'l{i}':dict(tokens=['a','qa','ay'] if i==0 else ['a','a','qy'],
          units=[['a'],['x','y'],['x','y']] if i==0 else [['a'],['a'],['x','y']],group='G0',page='p',fold=0) for i in range(2)}
    cells,_ = frame(e)
    assert measures(cells[0][0,'G0'],(0,0,0,2),False)==[1,0,0]
    assert measures(cells[1][0,'G0'],(0,0,0,2),False)==[0,0,0]


def fixture():
    alphabet = aligned.edit.ALPHABET
    codes = '123456789abcdefghijklmnopq'
    for row,split,folds in bound.fixture():
        j = (row['source_line_start']-1)//45
        words = list(row['tokens'])
        if len(words)>=3:
            words[1],words[-1] = ('qdalo','daloy') if j%2==0 else ('daloy','qdalo')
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
        assert len(r['views'])==2 and all(q['COUNT']['totals'][1]>0 and q['WIDTH']['totals'][1]>0 for q in r['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact sign-reversal probe enumeration','independent pair moments and constant cases','holdout-free training selection',
                'count and paired widths','both full invented phases']))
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
