"""Forecast a held final-word assignment under a learned reversible code."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import permutations
from math import fsum, log2, prod
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1828 as earlier

base,page,edits,aligned,encode = earlier.base,earlier.page,earlier.edits,earlier.aligned,earlier.encode
matched,bound = earlier.matched,earlier.bound
SOURCE,MODES = earlier.SOURCE,earlier.MODES
OUT = 'results/E1829'
REG = 'data/metadata/E1829_registration.json'
PROTOCOL = 'experiments/E1829_HELD_POSITIONAL_MAP_PROTOCOL.md'
CODE = 'tools/E1829.py'
LAWS = ('RECODE','SEPARATE')
CONTRASTS = (('RECODE','BLIND'),('RECODE','SEPARATE'),('SEPARATE','BLIND'),('SEPARATE','RECODE'))


def projected(rows,entries,budget):
    lines = defaultdict(list)
    for r in rows:
        l,i,w,role = (r[k] for k in ('locus','i','word','role'))
        raw = entries[l]
        assert raw['tokens'][i]==w
        z = w,tuple(raw['units'][i])
        lines[l].append((i,role,z,r['fold'],r['group']))
    samples = []
    for l,z in sorted(lines.items()):
        budget()
        final = [r for r in z if r[1]=='LAST' and r[0]>1]
        assert len(final)<=1
        if not final:
            continue
        i,_,word,fold,g = final[0]
        widths = tuple(map(len,word))
        if min(widths)<3:
            continue
        candidates = [r for r in z if r[1]=='INTERIOR' and r[0]>1 and tuple(map(len,r[2]))==widths]
        if not candidates:
            continue
        j,_,body,f,h = min(candidates,key=lambda r:(sha256(encode(['E1829',g,l,r[0]])).digest(),r[0]))
        assert fold==f and g==h and i>j
        samples.append(dict(locus=l,group=g,fold=fold,slots=[j,i],widths=widths,words=(body,word)))
    return samples,lines


def orders(b,f,alphabet):
    return tuple(tuple(sorted(alphabet,key=lambda c:(-q[c],c))) for q in (b,f))


def position_laws(b,f,alphabet):
    u,v = orders(b,f,alphabet)
    separate = tuple({c:z[c]+1 for c in (*alphabet,None)} for z in (b,f))
    pooled = [{None:b[None]+f[None]+2},{None:b[None]+f[None]+2}]
    for a,c in zip(u,v,strict=True):
        value = b[a]+f[c]+2
        pooled[0][a] = pooled[1][c] = value
    expected = b.total()+len(alphabet)+1
    assert sum(separate[0].values())==sum(separate[1].values())==expected
    assert sum(pooled[0].values())==sum(pooled[1].values())==2*expected
    return dict(RECODE=pooled,SEPARATE=separate)


def fit(rows,index,alphabet,audit):
    out = {}
    cells = defaultdict(list)
    for r in rows:
        cells[r['widths']].append(tuple(z[index] for z in r['words']))
    for widths,z in sorted(cells.items()):
        if audit:
            pair_counts = [(Counter(a[j] for a,b in z),Counter(b[j] for a,b in z)) for j in range(widths[index])]
        else:
            left,right = zip(*z,strict=True)
            pair_counts = list(zip((Counter(q) for q in zip(*left,strict=True)),
                                   (Counter(q) for q in zip(*right,strict=True)),strict=True))
        assert len(pair_counts)==widths[index]
        out[widths] = [position_laws(b,f,alphabet) for b,f in pair_counts]
    return out


def predict(pair,positions,law,audit):
    if positions is None or pair[0]==pair[1]:
        return F(1,2)
    body,final = pair
    table = [r[law] for r in positions]
    numerator = []
    for x,y in ((body,final),(final,body)):
        if audit:
            a,b = [prod(t[role].get(c,t[role][None]) for t,c in zip(table,s,strict=True))
                   for role,s in enumerate((x,y))]
            numerator.append(a*b)
        else:
            numerator.append(prod(t[0].get(a,t[0][None])*t[1].get(b,t[1][None])
                                  for a,b,t in zip(x,y,table,strict=True)))
    return F(numerator[0],sum(numerator))


def score(r,index,fitted,audit):
    pair = tuple(z[index] for z in r['words'])
    probabilities = [predict(pair,fitted.get(r['widths']),law,audit) for law in LAWS]
    return dict(locus=r['locus'],fold=r['fold'],widths=r['widths'],slots=r['slots'],
                distinct=pair[0]!=pair[1],p=list(map(str,probabilities)))


def calibration(prob):
    if prob==F(1,2):
        return F(0)
    return max(prob,1-prob)-int(prob>F(1,2))


def assessment(groups,seed,audit):
    n = len(groups)
    rows = [q for z in groups.values() for q in z]
    distinct = sum(r['distinct'] for r in rows)
    changes = sum(r['p'][0]!=r['p'][1] for r in rows)
    support = n>=20 and len(rows)>=150 and distinct>=120 and changes>=25
    out = dict(groups=n,pairs=len(rows),distinct=distinct,changed=changes,support=support,status='UNASSESSABLE',ledger=groups)
    if not support:
        return out
    gains,cals = {},{}
    for g,z in sorted(groups.items()):
        p = [[F(t) for t in r['p']] for r in z]
        values = zip(*p,strict=True)
        gains[g],cals[g] = {},{}
        for law,v in zip(LAWS,values,strict=True):
            gains[g][law] = fsum(log2(x.numerator)-log2(x.denominator)+1 for x in v)/len(z)
            cals[g][law] = sum(calibration(x) for x in v)/len(z)
        gains[g]['BLIND'] = 0.
    contrasts = {}
    boot = base.reference_bootstrap if audit else base.bootstrap
    for k,(a,b) in enumerate(CONTRASTS):
        d = {g:z[a]-z[b] for g,z in gains.items()}
        total = fsum(d.values())
        mean = total/n
        leave = [(total-x)/(n-1) for x in d.values()]
        r = boot([dict(group=g,glyphs=1,gain_bits=x) for g,x in d.items()],seed+k)['summary']
        contrasts[a+'_'+b] = dict(mean=mean,deletion=[min(leave),max(leave)],range=[r['low'],r['high']],
                                  passes=min(mean,*leave)>.015 and r['low']>0)
    calibrations = {}
    status = 'OPEN'
    for a,b in (LAWS,LAWS[::-1]):
        d = [z[a] for z in cals.values()]
        t = sum(d)
        leave = [(t-x)/(n-1) for x in d]
        qualifies = max(abs(t/n),*map(abs,leave))<=F(1,10)
        calibrations[a] = dict(gap=float(t/n),deletion=[float(min(leave)),float(max(leave))],passes=qualifies)
        if qualifies and all(contrasts[a+'_'+r]['passes'] for r in ('BLIND',b)):
            assert status=='OPEN'
            status = a
    return out|dict(status=status,contrasts=contrasts,calibration=calibrations)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(z,audit,budget) for v,z in entries.items()}
    projected_rows = {v:projected(z,entries[v],budget) for v,z in rows.items()}
    scores = {v:{m:defaultdict(list) for m in MODES} for v in rows}
    receipts = {}
    for held in sorted({r['fold'] for z in rows.values() for r in z}):
        budget()
        receipt = {}
        for v,(samples,lines) in projected_rows.items():
            train = [r for r in samples if r['fold']!=held]
            test = [r for r in samples if r['fold']==held]
            assert not ({r['group'] for r in train}&{r['group'] for r in test})
            alphabet_rows = [r[2] for z in lines.values() for r in z if r[3]!=held]
            receipt[v] = dict(train=len(train),test=len(test),maps={})
            for j,m in enumerate(MODES):
                alphabet = sorted({c for w in alphabet_rows for c in w[j]})
                table = fit(train,j,alphabet,audit)
                for r in test:
                    scores[v][m][r['group']].append(score(r,j,table,audit))
                receipt[v]['maps'][m] = dict(alphabet=len(alphabet),fitted_widths=len(table),
                    score_sha=sha256(encode([r for g,z in sorted(scores[v][m].items()) for r in z if r['fold']==held])).hexdigest())
        receipts[str(held)] = receipt
        checkpoint(dict(fold=held,views={v:{k:q[k] for k in ('train','test')} for v,q in receipt.items()}))
    views = {v:{m:assessment(z,1829000+8*i+4*j,audit) for j,(m,z) in enumerate(q.items())}
             for i,(v,q) in enumerate(scores.items())}
    statuses = {z['status'] for q in views.values() for z in q.values()}
    out = 'UNRESOLVED_HELD_POSITIONAL_MAP'
    if 'UNASSESSABLE' in statuses:
        out = 'UNASSESSABLE_HELD_POSITIONAL_MAP'
    elif statuses in ({'RECODE'},{'SEPARATE'}):
        out = 'HELD_POSITIONAL_'+next(iter(statuses))
    return dict(outcome=out,decision=dict(status=out),views=views,folds=receipts,source_policy_counts=policy)


def qualify():
    b,f = Counter(a=8,b=4,c=1),Counter(a=3,b=2,c=8)
    alphabet = tuple('abc')
    x,y = orders(b,f,alphabet)
    def value(a,c):
        return fsum(n*log2(n) for n in (b[i]+f[j] for i,j in zip(a,c,strict=True)) if n)
    assert (x,y)==(tuple('abc'),tuple('cab')) and value(x,y)==max(value(x,z) for z in permutations(alphabet))
    tables = [position_laws(b,f,alphabet)]
    for audit in (False,True):
        for law in LAWS:
            assert predict(('a','c'),tables,law,audit)>F(1,2)
            assert predict(('a','c'),tables,law,audit)+predict(('c','a'),tables,law,audit)==1
            assert predict(('x','y'),tables,law,audit)==F(1,2)
            assert predict(('c','a'),None,law,audit)==F(1,2)
        assert not assessment({},1829000,audit)['support']
        for index,winner in enumerate(LAWS):
            p = ['1/2','1/2']
            p[index] = '9/10'
            row = dict(distinct=True,p=p)
            groups = {f'G{i:02}':[row]*10 for i in range(24)}
            assert assessment(groups,1829000,audit)['status']==winner


def fixture():
    alphabet = aligned.edit.ALPHABET
    codes = '123456789abcdefghijklmnopq'
    for row,split,folds in bound.fixture():
        j = (row['source_line_start']-1)//45
        body = 'delo' if j%3==0 else 'dalo'
        end = 'qolo' if j%4==0 else 'qilo'
        original = row['tokens']
        words = [original[0]]+[body]*(len(original)-2)+[end]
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
    except BaseException as error:
        base.write(out+'/original_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for r,split,folds in fixture():
            f.write(encode(r))
    for audit in (False,True):
        receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert len(r['folds'])==5 and len(r['views'])==2
    assert all(p['support'] for q in r['views'].values() for p in q.values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact sorted-rank optimum and normalized budget','swap symmetry and unseen handling',
                'both possible winners and support refusal','full other-fold invented audit']))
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
