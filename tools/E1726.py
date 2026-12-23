"""Certify an intact-line uncertainty envelope for within-width scores."""
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
from math import fsum, log2
from pathlib import Path
from random import Random
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1722 as width

whole, familiar, base = width.whole, width.familiar, width.base
page, edits, aligned, encode = width.page, width.edits, width.aligned, width.encode
SOURCE = width.SOURCE
OUT = 'results/E1726'
REG = 'data/metadata/E1726_registration.json'
PROTOCOL = 'experiments/E1726_INTACT_LINE_CLOCK_ENVELOPE_PROTOCOL.md'
CODE = 'tools/E1726.py'
SCALE = 10_000_000
ERROR = 6e-8


def witness(rows, selected):
    n = sum(pairs[j][0] for pairs,j in zip(rows,selected,strict=True))
    s = sum(pairs[j][1] for pairs,j in zip(rows,selected,strict=True))
    assert n>0
    return Fraction(s,n)


def certificate(rows, value):
    selected, total = [], 0
    for pairs in rows:
        terms = [s*value.denominator-value.numerator*n for n,s in pairs]
        j = int(terms[1]<terms[0])
        selected.append(j)
        total += terms[j]
    return selected,total


def sweep(rows):
    starts, switches = [], []
    for i,pairs in enumerate(rows):
        (a,x),(b,y) = pairs
        if a==b:
            starts.append(int(y<x))
            continue
        j = int(b<a)
        starts.append(j)
        small,large = pairs[j],pairs[1-j]
        dn, ds = large[0]-small[0],large[1]-small[1]
        switches.append((Fraction(ds,dn),i,dn,ds))
    n = sum(pairs[j][0] for pairs,j in zip(rows,starts,strict=True))
    s = sum(pairs[j][1] for pairs,j in zip(rows,starts,strict=True))
    value = Fraction(s,n)
    for _,_,dn,ds in sorted(switches):
        n += dn
        s += ds
        value = min(value,Fraction(s,n))
    return value


def fractional(rows):
    value = witness(rows,[0]*len(rows))
    for _ in range(len(rows)+2):
        chosen,delta = certificate(rows,value)
        if delta==0:
            return value
        assert delta<0
        value = witness(rows,chosen)
    raise ValueError('FRACTIONAL_ENVELOPE_CAP')


def extreme(rows,audit,maximum=False):
    sign = -1 if maximum else 1
    transformed = [[(n,sign*s) for n,s in p] for p in rows]
    value = (fractional if audit else sweep)(transformed)
    selected,cost = certificate(transformed,value)
    assert cost==0 and witness(rows,selected)==sign*value
    return sign*value,selected


def fit_backbones(views,cap,audit,budget):
    fits, training = {}, {}
    folds = sorted({r['fold'] for rows in views.values() for r in rows})
    for view,rows in views.items():
        fits[view],training[view] = {},{}
        for f in folds:
            budget()
            train = [r for r in rows if r['fold']!=f]
            held = {r['group'] for rs in views.values() for r in rs if r['fold']==f}
            assert not ({r['group'] for r in train}&held)
            fits[view][f],info = width.fit_words(train,cap,audit,budget)
            training[view][str(f)] = {k:v for k,v in info.items() if k!='widths'}
    return fits,training


def line_score(rows,fit,audit):
    units = []
    for r in rows:
        probs,_ = familiar.probabilities(fit,r,audit)
        q = fit['widths'][r['role']][:,len(r['word'])]
        a,b = probs[2:]
        assert 0<a<=q[0]+1e-12 and 0<b<=q[1]+1e-12
        gain = log2((b/q[1])/(a/q[0]))
        rounded = round(SCALE*gain)
        assert abs(rounded/SCALE-gain)<=ERROR
        units.append(rounded)
    return len(rows),sum(units)


def stats(receipts,seed,audit):
    rows = [[p['minimum_bound'],p['maximum_bound'],p['pure_first'],p['pure_second']] for p in receipts.values()]
    n = len(rows)
    rng = Random(seed)
    samples = [[rng.randrange(n) for _ in rows] for _ in range(2000)]
    out = {}
    for j,k in enumerate(('MINIMUM','MAXIMUM','PURE_ZL','PURE_IT')):
        add = fsum if audit else sum
        draws = sorted(add(rows[i][j] for i in s)/n for s in samples)
        out[k] = dict(mean=fsum(x[j] for x in rows)/n,low=draws[50],high=draws[1949])
    return out


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    order = tuple(entries)
    z,i = (entries[v] for v in order)
    common = sorted(z.keys()&i.keys())
    for l in common:
        assert all(z[l][k]==i[l][k] for k in ('page','group','fold'))
    rows = {v:whole.project(rs,audit,budget) for v,rs in entries.items()}
    tails = {v:defaultdict(list) for v in order}
    for v,rs in rows.items():
        for r in rs:
            tails[v][r['locus']].append(r)
    groups = defaultdict(list)
    for l in common:
        groups[z[l]['group']].append(l)
    changed = [l for l in common if z[l]['tokens'][1:]!=i[l]['tokens'][1:]]
    coverage = dict(common_lines=len(common),different_lines=len(changed),different_groups=len({z[l]['group'] for l in changed}),
        groups=len(groups),guaranteed_words=sum(min(len(tails[v][l]) for v in order) for l in common),
        per_witness={v:sum(len(tails[v][l]) for l in common) for v in order},
        same_width_different_tails=sum(tuple(map(len,z[l]['tokens'][1:]))==tuple(map(len,i[l]['tokens'][1:])) for l in changed))
    supported = (coverage['guaranteed_words']>=500 and len(groups)>=20 and len(changed)>=100 and coverage['different_groups']>=15)
    out = {}
    if supported:
        cap = max(len(r['word']) for rs in rows.values() for r in rs)
        fits,training = fit_backbones(rows,cap,audit,budget)
        for j,v in enumerate(order):
            receipts,ledger = {},[]
            for g,loci in sorted(groups.items()):
                budget()
                raw_scores = []
                for l in loci:
                    f = fits[v][z[l]['fold']]
                    q = [line_score(tails[w][l],f,audit) for w in order]
                    raw_scores.append(q)
                    ledger.append(dict(locus=l,group=g,fold=z[l]['fold'],scoring_alternatives=q,
                                       tail_sha=[sha256(encode([r['word'] for r in tails[w][l]])).hexdigest() for w in order]))
                lo,a = extreme(raw_scores,audit)
                hi,b = extreme(raw_scores,audit,True)
                counts = len(loci)
                pure = [float(witness(raw_scores,[k]*counts)/SCALE) for k in (0,1)]
                receipts[g] = dict(lines=counts,minimum_exact=str(lo),maximum_exact=str(hi),
                    minimum_bound=float(lo/SCALE)-ERROR,maximum_bound=float(hi/SCALE)+ERROR,
                    min_second_lines=[l for l,k in zip(loci,a,strict=True) if k],
                    max_second_lines=[l for l,k in zip(loci,b,strict=True) if k],
                    pure_first=pure[0],pure_second=pure[1],transformed_cost=0)
            out[v] = dict(forecasts=stats(receipts,1726000+100*j,audit),groups=receipts,ledger=ledger,training=training[v])
            checkpoint(dict(fit=v,groups=len(receipts),lines=len(ledger)))
    if not supported:
        status = 'UNASSESSABLE'
    elif all(x['forecasts']['MINIMUM']['mean']>.03 and x['forecasts']['MINIMUM']['low']>1e-10 for x in out.values()):
        status = 'ROBUST_WITNESS_ENVELOPE'
    else:
        status = 'UNRESOLVED'
    decision = dict(envelope=status,negative_maximum=[v for v,x in out.items() if x['forecasts']['MAXIMUM']['mean']<0])
    return dict(outcome=status,decision=decision,coverage=coverage,views=out,source_policy_counts=policy)


def qualify():
    width.qualify()
    rng = Random(1726)
    cases = [[[(1,-6),(5,-9)],[(2,1),(3,1)]],[[(3,-2),(3,-2)],[(1,-1),(2,-2)]]]
    cases.extend([[(rng.randrange(1,6),rng.randrange(-9,10)) for _ in range(2)] for _ in range(i%6+1)]
                 for i in range(64))
    for rows in cases:
        targets = [witness(rows,bits) for bits in product((0,1),repeat=len(rows))]
        for flag,expected in ((False,min(targets)),(True,max(targets))):
            a = extreme(rows,False,flag)
            b = extreme(rows,True,flag)
            assert a==b and a[0]==expected and witness(rows,a[1])==expected


def fixture():
    codes = '123456789abcdefghijklmnopq'
    alphabet = aligned.edit.ALPHABET
    for r,split,folds in whole.fixture():
        words = list(r['tokens'])
        if r['source']=='IT':
            words[-1] = 'dor' if words[-1]!='dor' else 'dar'
            if r['source_line_start']%3==0:
                words.insert(2,'daiin')
        units = [['A'+codes[alphabet.index(c)] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield r | dict(tokens=words,units=units,spans=spans),split,folds


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<120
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
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for row,split,folds in fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert len(r['views'])==2 and all(z['groups'] for z in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
               checks=['exact normalized width','exhaustive ratio extrema','different denominators and ties',
                       'intact witnesses, exact root certificates, full replay']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
