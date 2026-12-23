"""Matched same-scaffold versus other-scaffold doubling forecasts."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
from random import Random
from statistics import median
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1720 as boundary

whole, base, page, edits = boundary.whole, boundary.base, boundary.page, boundary.edits
aligned, encode = boundary.aligned, boundary.encode
SOURCE = boundary.SOURCE
OUT = 'results/E1727'
REG = 'data/metadata/E1727_registration.json'
PROTOCOL = 'experiments/E1727_MATCHED_DONOR_DOUBLING_PROTOCOL.md'
CODE = 'tools/E1727.py'
MODELS = ('BASE','SAME','OTHER')
CONTRASTS = ((1,0),(2,0),(1,2),(2,1))


def fit(rows):
    role, shape = defaultdict(Counter), defaultdict(Counter)
    for r in rows:
        y = r['double']
        role[r['role'],r['group']][y] += 1
        shape[r['role'],r['shape'],r['group']][y] += 1
    def group_means(counts):
        totals = defaultdict(list)
        for k,h in counts.items():
            totals[k[:-1]].append(Fraction(h[1],h.total()))
        return totals
    rates = {r:(sum(z)+Fraction(1,2))/(len(z)+1) for (r,),z in group_means(role).items()}
    values = {k:(sum(z)+4*rates[k[0]])/(len(z)+4) for k,z in group_means(shape).items()}
    return rates,values


def baseline(f,r):
    rate,shapes = f
    return float(shapes.get((r['role'],r['shape']),rate.get(r['role'],Fraction(1,2))))


def project(records,audit,budget):
    ordered = defaultdict(list)
    for locus,r in records.items():
        ordered[r['page']].append((r['role']['source_line_start'],locus))
    line = {l:i for rs in ordered.values() for i,(_,l) in enumerate(sorted(rs))}
    rows = []
    for r in whole.project(records,audit,budget):
        if r['kind']:
            s,k = r['kind']
            rows.append(r | dict(line=line[r['locus']],shape=s,flanks=sum(map(len,s)),double=int(k>=2)))
    return rows


def match(rows,audit,budget):
    by_page, by_shape, by_width = defaultdict(list), defaultdict(list), defaultdict(list)
    result = []
    for i,r in enumerate(rows):
        if i%200==0:
            budget()
        p,s = r['page'],r['shape']
        if audit:
            possible = [j for j in by_page[p] if rows[j]['line']<r['line']]
            latest = next((j for j in reversed(possible) if rows[j]['shape']==s),None)
        else:
            latest = next((j for j in reversed(by_shape[p,s]) if rows[j]['line']<r['line']),None)
        other = None
        if latest is not None:
            d = rows[latest]
            if audit:
                pool = [j for j in possible if (rows[j]['role'],rows[j]['flanks'])==(d['role'],d['flanks'])]
            else:
                pool = by_width[p,d['role'],d['flanks']]
            eligible = [j for j in pool if rows[j]['line']<r['line'] and rows[j]['shape']!=s and abs(rows[j]['line']-d['line'])<=2]
            if eligible:
                other = min(eligible,key=lambda j:(abs(rows[j]['line']-d['line']),-rows[j]['line'],-j))
                assert other<i and latest<i
        result.append((latest,other))
        by_page[p].append(i)
        by_shape[p,s].append(i)
        by_width[p,r['role'],r['flanks']].append(i)
    return result


def choices(rows,donors,folds):
    for i in folds:
        assert not ({r['group'] for r in rows if r['fold']==i} & {r['group'] for r in rows if r['fold']!=i})
    f = {i:fit([r for r in rows if r['fold']!=i]) for i in folds}
    p = [baseline(f[r['fold']],r) for r in rows]
    out = []
    for i,(a,b) in enumerate(donors):
        if b is None:
            out.append(None)
            continue
        q = []
        for j in (a,b):
            assert rows[j]['fold']==rows[i]['fold'] and rows[j]['group']==rows[i]['group']
            w = boundary.solve(p[i],p[j],2.)
            values = [boundary.tilted(p[i],k) for k in w]
            assert abs((1-p[j])*values[0]+p[j]*values[1]-p[i])<1e-12
            q.append(values)
        out.append(q)
    return p,out


def score(rows,donors,baseline_p,opts,seed,audit):
    actual = [r['double'] for r in rows]
    groups,ledger = defaultdict(list),[]
    for i,((a,b),p,q,y) in enumerate(zip(donors,baseline_p,opts,actual,strict=True)):
        probs = [p,p,p] if q is None else [p,q[0][actual[a]],q[1][actual[b]]]
        logs = [log2(x if y else 1-x) for x in probs]
        if q is not None:
            groups[rows[i]['group']].append(logs)
        record = rows[i]
        witnesses = [None if j is None else {k:rows[j][k] for k in ('locus','line','i','role','flanks')}
                     for j in (a,b)]
        ledger.append(dict(locus=record['locus'],index=record['i'],group=record['group'],word_sha=edits.word_hash(record['word']),
                           matched_positions=[a,b],match_witnesses=witnesses,probabilities=probs,bits=logs,double=y))
    boot = base.reference_bootstrap if audit else base.bootstrap
    out = {}
    for m,b in CONTRASTS:
        pairs = [dict(group=g,glyphs=len(rs),gain_bits=fsum(x[m]-x[b] for x in rs)) for g,rs in sorted(groups.items())]
        out[MODELS[m]+'-'+MODELS[b]] = boot(pairs,seed)['summary']
    return out,ledger


def simulate(rows,donors,baseline_p,opts,seed,budget):
    groups = defaultdict(list)
    for i,(a,b) in enumerate(donors):
        if b is not None:
            groups[rows[i]['group']].append((i,a,b))
    def measures(values):
        delta = [y-p for y,p in zip(values,baseline_p,strict=True)]
        entries = [[fsum(values[i] for i,_,_ in rs)/len(rs),fsum(delta[i]*delta[a] for i,a,_ in rs)/len(rs),
                    fsum(delta[i]*delta[b] for i,_,b in rs)/len(rs)] for rs in groups.values()]
        return [fsum(x)/len(entries) for x in zip(*entries,strict=True)]
    native = measures([r['double'] for r in rows])
    store, hashes = {m:[] for m in MODELS}, {m:[] for m in MODELS}
    for j in range(39):
        budget()
        rng = Random(seed+j)
        outputs = [[] for _ in MODELS]
        for i,(a,b) in enumerate(donors):
            u,p,q = rng.random(),baseline_p[i],opts[i]
            probs = (p,p,p) if q is None else (p,q[0][outputs[1][a]],q[1][outputs[2][b]])
            for z,t in zip(outputs,probs,strict=True):
                z.append(int(u<t))
        for m,z in zip(MODELS,outputs,strict=True):
            store[m].append(measures(z))
            hashes[m].append(sha256(bytes(z)).hexdigest())
    keys = ('prevalence','same_association','other_association')
    checks = {}
    for mode,outputs in store.items():
        out = {}
        for k,x,tol,ys in zip(keys,native,(.05,.03,.03),zip(*outputs,strict=True),strict=True):
            lo,mid,hi = min(ys),median(ys),max(ys)
            out[k] = dict(minimum=lo,median=mid,maximum=hi,passes=lo<=x<=hi and abs(x-mid)<=tol)
        checks[mode] = out
    return dict(native=dict(zip(keys,native,strict=True)),checks=checks,draws=store,hashes=hashes)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for i,(v,recs) in enumerate(entries.items()):
        rows = project(recs,audit,budget)
        donors = match(rows,audit,budget)
        eligible = [r for r,(_,b) in zip(rows,donors,strict=True) if b is not None]
        groups = len({r['group'] for r in eligible})
        readiness = dict(typed_words=len(rows),earlier_same=sum(a is not None for a,_ in donors),
                         matched_words=len(eligible),matched_groups=groups,passes=len(eligible)>=80 and groups>=12,
                         same_line_donor_pair=sum(b is not None and rows[a]['line']==rows[b]['line'] for a,b in donors))
        result = dict(support=readiness,donor_identity_sha=sha256(encode(donors)).hexdigest())
        if readiness['passes']:
            p,q = choices(rows,donors,sorted({r['fold'] for r in rows}))
            forecasts,ledger = score(rows,donors,p,q,1727000+100*i,audit)
            result.update(forecasts=forecasts,ledger=ledger,generation=simulate(rows,donors,p,q,1727100+1000*i,budget))
        views[v] = result
        checkpoint(dict(view=v,typed_words=len(rows),support=readiness['passes']))
    supported = all(z['support']['passes'] for z in views.values())
    wins = [m for m,b in (('SAME','OTHER'),('OTHER','SAME')) if supported and
            all(z['forecasts'][k]['mean']>.02 and z['forecasts'][k]['low']>1e-10
                for z in views.values() for k in (m+'-BASE',m+'-'+b))]
    status = wins[0]+'_SCORE_ADVANTAGE' if wins else 'UNRESOLVED' if supported else 'UNASSESSABLE'
    gen = [m for m in MODELS if supported and all(all(x['passes'] for x in z['generation']['checks'][m].values()) for z in views.values())]
    return dict(outcome=status,decision=dict(score=status,generation_joint=gen),views=views,source_policy_counts=policy)


def qualify():
    a,b,c = ('d','n'),('t','r'),('p','n')
    rows = [dict(page='P',line=n,role='I',flanks=2,shape=s,double=y,fold=0,group='G') for n,s,y in
            ((0,a,0),(0,b,1),(1,a,1),(1,c,0),(2,a,0))]
    for audit in (False,True):
        match_rows = match(rows,audit,lambda:None)
        assert match_rows[2]==(0,1) and match_rows[4]==(2,3)
        reverse = [r | {'double':1-r['double']} for r in rows]
        assert match(reverse,audit,lambda:None)==match_rows
        p,q = choices(rows,match_rows,[0])
        assert p==[.5]*5 and q[4][0][0]<.5<q[4][0][1]
        assert abs((q[4][0][1]/(1-q[4][0][1]))/(q[4][0][0]/(1-q[4][0][0]))-2)<1e-12


def fixture():
    codes = '123456789abcdefghijklmnopq'
    alphabet = aligned.edit.ALPHABET
    for r,split,folds in whole.fixture():
        words = list(r['tokens'])
        number = int(sha256(r['folio_group'].encode()).hexdigest()[:4],16)
        if len(words)>=5:
            words[2:4] = ['daiin','toir'] if number%2 else ['dain','toiir']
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
        for r,split,folds in fixture():
            f.write(encode(r))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert r['outcome']=='SAME_SCORE_ADVANTAGE'
    assert all(len(z['generation']['hashes']['BASE'])==39 for z in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
               checks=['independent matched donor projection','label reversal cannot change donor','marginal odds',
                       'planted same-scaffold advantage','39 recursive draws and full audit']))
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
