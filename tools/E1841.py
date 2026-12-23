"""Score the actual final slot from a retained early or terminal sign."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1839 as earlier

base, page, edits, aligned, encode = earlier.base, earlier.page, earlier.edits, earlier.aligned, earlier.encode
matched, SOURCE = earlier.matched, earlier.SOURCE
OUT = 'results/E1841'
REG = 'data/metadata/E1841_registration.json'
PROTOCOL = 'experiments/E1841_RETAINED_PREFIX_ROLE_PROTOCOL.md'
CODE = 'tools/E1841.py'


def contexts(entries, audit, budget):
    rows = earlier.earlier.observations(matched.whole.project(entries, audit, budget), entries)
    return matched_lines(rows, entries)


def matched_lines(rows, entries):
    lines = defaultdict(list)
    for r in rows:
        units = tuple(entries[r['locus']]['units'][r['index']])
        shape = r['shape'][:2] + (r['word'][0], units[0])
        lines[r['locus']].append((r, units, shape))
    out = []
    for locus, candidates in sorted(lines.items()):
        last = [(r, u, c) for r,u,c in candidates if r['role'] == 2]
        assert len(last) <= 1
        if not last:
            continue
        r,u,c = last[0]
        if min(c[:2]) < 4:
            continue
        body = [(b,v) for b,v,x in candidates if b['role'] != 2 and x == c]
        if not body:
            continue
        forms = [(r,u), *body]
        assert all(q['fold'] == r['fold'] for q,_ in forms)
        values = tuple(tuple(w[j] for w in words) for words in
                       ([q['word'] for q,_ in forms], [v for _,v in forms]) for j in (1,-1))
        out.append(dict(locus=locus, context=c, group=r['group'], fold=r['fold'], values=values))
    return out


def tables(rows, i, audit):
    coarse = defaultdict(lambda: [Counter(),Counter()])
    fine = defaultdict(lambda: [Counter(),Counter()])
    for row in rows:
        c, x = row['context'], row['values'][i]
        n = len(x)-1
        for out in (coarse[c[2:]], fine[c]):
            out[0][x[0]] += 1
            if audit:
                for sign in x[1:]:
                    out[1][sign] += F(1,n)
            else:
                for sign, count in Counter(x[1:]).items():
                    out[1][sign] += F(count,n)
    return coarse,fine


def odds(sign, context, fitted):
    coarse,fine = fitted
    wide = coarse.get(context[2:], [Counter(), Counter()])
    universe = wide[0].keys() | wide[1].keys()
    if sign not in universe:
        return F(1)
    near = fine.get(context, [Counter(), Counter()])
    probs = []
    for a,b in zip(wide,near,strict=True):
        prior = (a[sign]+F(1,2))/(a.total()+F(len(universe),2))
        probs.append((b[sign]+5*prior)/(b.total()+5))
    return min(F(4), max(F(1,4), probs[0]/probs[1]))


def predict(row, i, fitted, audit):
    signs = row['values'][i]
    weights = [odds(s,row['context'],fitted) for s in signs]
    p = [w/sum(weights) for w in weights]
    assert sum(p) == 1
    if audit:
        gain = log2(float(p[0]*len(signs)))
    else:
        ratio = p[0]*len(signs)
        gain = log2(ratio.numerator)-log2(ratio.denominator)
    calibrated = Counter({signs[0]:F(-1)})
    for s,q in zip(signs,p,strict=True):
        calibrated[s] += q
    return dict(locus=row['locus'], options=len(signs), variation=len(set(signs))>1, gain=gain,
                residual={s:str(x) for s,x in sorted(calibrated.items()) if x},
                odds=list(map(str,weights)))


def summarize(groups, seed, audit):
    n = len(groups)
    lines = sum(map(len,groups.values()))
    variable = sum(r['variation'] for z in groups.values() for r in z)
    support = n >= 20 and lines >= 150 and variable >= 60
    result = dict(groups=n, lines=lines, variable=variable, support=support,
                  status='UNASSESSABLE', ledger=groups)
    if n < 2:
        return result
    values = {g:fsum(r['gain'] for r in z)/len(z) for g,z in groups.items()}
    stats = earlier.statistics(values,seed,audit)
    status = 'UNASSESSABLE'
    if support:
        status = 'OPEN'
        if min(stats['mean'],*stats['deletion']) > .01 and stats['range'][0] > 0:
            status = 'ROLE_SIGNAL'
    residual = Counter()
    for z in groups.values():
        for r in z:
            for s,x in r['residual'].items():
                residual[s] += F(x)/(n*len(z))
    assert sum(residual.values()) == 0
    return result | stats | dict(status=status, calibration_total_variation=float(sum(map(abs,residual.values()))/2),
                                 calibration={s:str(x) for s,x in sorted(residual.items()) if x})


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for wi,(witness,lines) in enumerate(entries.items()):
        data = contexts(lines,audit,budget)
        for i, label in enumerate(('EVA_SECOND','EVA_TERMINAL','STA1_SECOND','STA1_TERMINAL')):
            groups = defaultdict(list)
            coverage = {}
            for held in sorted({r['fold'] for r in data}):
                budget()
                train = [r for r in data if r['fold'] != held]
                test = [r for r in data if r['fold'] == held]
                assert not ({r['group'] for r in train}&{r['group'] for r in test})
                fitted = tables(train,i,audit)
                for r in test:
                    groups[r['group']].append(predict(r,i,fitted,audit))
                receipt = dict(train=len(train), test=len(test), coarse_cells=len(fitted[0]), fine_cells=len(fitted[1]))
                coverage[str(held)] = receipt
                checkpoint(dict(witness=witness,label=label,fold=held,**receipt))
            views[witness+'_'+label] = summarize(groups,1841000+4*wi+i,audit) | dict(coverage=coverage)
    assert len(views) == 8
    def status(label):
        candidates = {z['status'] for k,z in views.items() if k.endswith(label)}
        if candidates == {'ROLE_SIGNAL'}:
            return 'ROLE_SIGNAL'
        return 'UNASSESSABLE' if 'UNASSESSABLE' in candidates else 'OPEN'
    second, terminal = status('_SECOND'), status('_TERMINAL')
    outcome = 'RETAINED_PREFIX_'+second
    return dict(outcome=outcome, decision=dict(status=outcome, terminal=terminal),
                views=views, source_policy_counts=policy)


def qualify():
    c = (4,4,'d','A1')
    for audit in (False,True):
        row = dict(context=c,values=[['a','e','e']],locus='one')
        fitted = tables([row]*30,0,audit)
        q = predict(row,0,fitted,audit)
        assert q['gain'] > .5 and q['odds'] == ['4','1/4','1/4']
        assert odds('x',c,fitted) == 1
        tie = row | dict(values=[['a','a','a']])
        assert abs(predict(tie,0,fitted,audit)['gain']) < 1e-12
        swapped = row | dict(values=[['e','a','a']])
        for target, status in ((row,'ROLE_SIGNAL'),(swapped,'OPEN')):
            results = {str(g):[predict(target,0,fitted,audit)]*8 for g in range(20)}
            z = summarize(results,1841000,audit)
            assert z['support'] and z['status'] == status
            assert z['calibration_total_variation'] > 0
    test = [
        dict(locus='p.1', index=i, shape=(4,4,0), group='g', fold=0, word=w, role=r)
        for i,(w,r) in enumerate((('dalo',0),('delo',1),('kelo',1),('dolo',2)),1)
    ]
    entry = {'p.1':dict(units=[(),('A1','A2','A3','A4'),('A1','A5','A3','A4'),
                              ('A6','A5','A3','A4'),('A1','A4','A3','A4')])}
    data = matched_lines(test, entry)
    assert len(data) == 1 and data[0]['context'] == c
    assert data[0]['values'] == (('o','a','e'),('o','o','o'),
                                 ('A4','A2','A5'),('A4','A4','A4'))


fixture = earlier.fixture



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
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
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
        assert len(r['views'])==8 and all(p['lines'] for p in r['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['matched paired widths and first signs','exact odds, normalization and ties','both held score controls','both full invented phases']))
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
