"""Decide whether any shared centered coupling matches both adjacency rates."""
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import product
from pathlib import Path
import gzip
import io
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1749 as previous

base,page,encode = previous.base,previous.page,previous.encode
SOURCE = {'results/E1749/producer.json.gz':'6f6a28747080cb3fe1ad82cd2e9f9063266fd72ba4c976776f12671ead20430d'}
OUT = 'results/E1750'
REG = 'data/metadata/E1750_registration.json'
PROTOCOL = 'experiments/E1750_SHARED_ADJACENCY_FEASIBILITY_PROTOCOL.md'
CODE = 'tools/E1750.py'
CAP = F(95,100)
GUARD = F(1,10**9)
MARGINS = (F(5,1000),F(2,1000))
VIEWS = ('ZL_EVA','IT_EVA')
MODES = ('MIX','EDIT_ONLY','EXACT_ONLY','IID')
SIMPLEX = [(F(-1),F(0),F(0)),(F(0),F(-1),F(0)),(F(1),F(1),CAP)]


def read(path,digest):
    assert path in SOURCE or path.startswith(OUT+'/owned/')
    blob = (ROOT/path).read_bytes()
    assert len(blob)<=16*1024**2 and sha256(blob).hexdigest()==digest
    with gzip.GzipFile(fileobj=io.BytesIO(blob)) as stream:
        raw = stream.read(16*1024**2+1)
    assert len(raw)<=16*1024**2
    return json.loads(raw,parse_float=Decimal)


def polygon(constraints):
    vertices = [(F(0),F(0)),(CAP,F(0)),(F(0),CAP)]
    for a,b,c in constraints:
        if not vertices:
            break
        new = []
        for x,y in zip(vertices[-1:]+vertices[:-1],vertices,strict=True):
            u,v = a*x[0]+b*x[1]-c,a*y[0]+b*y[1]-c
            if (u>0)!=(v>0):
                k = u/(u-v)
                new.append(tuple(s+k*(t-s) for s,t in zip(x,y,strict=True)))
            if v<=0:
                new.append(y)
        vertices = list(dict.fromkeys(new))
    return [(min(z),max(z)) for z in zip(*vertices,strict=True)] if vertices else None


def interval(constraints):
    lo,hi = F(0),CAP
    for a,c in constraints:
        if not a:
            if c<0:
                return None
        elif a>0:
            hi = min(hi,c/a)
        else:
            lo = max(lo,c/a)
        if lo>hi:
            return None
    return lo,hi


def eliminate(constraints):
    fixed,low,high = [],[],[]
    for a,b,c in constraints:
        if not b:
            fixed.append((a,c))
        else:
            (high if b>0 else low).append((a/b,c/b))
    def combined():
        yield from fixed
        for (a,c),(d,e) in product(high,low):
            yield a-d,c-e
    return interval(combined())


def bounds(constraints,mode,audit):
    if mode=='IID':
        ok = all(c>=0 for _,_,c in constraints)
        return [(F(0),F(0))]*2 if ok else None
    if mode!='MIX':
        x = mode=='EDIT_ONLY'
        u = interval((a if x else b,c) for a,b,c in constraints)
        return ([u,(F(0),F(0))] if x else [(F(0),F(0)),u]) if u is not None else None
    if audit:
        a = eliminate(SIMPLEX+constraints)
        if a is None:
            return None
        b = eliminate([(y,x,c) for x,y,c in SIMPLEX+constraints])
        assert b is not None
        return [a,b]
    return polygon(constraints)


@lru_cache(maxsize=4096)
def frac(x):
    return F(x)


def group_averages(ledger,budget):
    groups = defaultdict(list)
    seen = set()
    for j,r in enumerate(ledger):
        if j%512==0:
            budget()
        key = r['locus'],r['index']
        assert key not in seen and len(r['event'])==2 and all(type(x) is bool for x in r['event'])
        seen.add(key)
        entries = []
        for i in range(2):
            mean = frac(r['means'][i])
            a,b = map(frac,r['slopes'][i])
            assert 0<=mean<=1 and abs(a)<=1 and abs(b)<=1
            entries.extend((frac(int(r['event'][i]))-mean,a,b))
        groups[r['group']].append(entries)
    return {g:[sum(x)/len(rs) for x in zip(*rs,strict=True)] for g,rs in sorted(groups.items())}


def averages(groups):
    n = len(groups)
    total = [sum(x) for x in zip(*groups.values(),strict=True)]
    point = [x/n for x in total]
    leave = {g:[(u-v)/(n-1) for u,v in zip(total,row,strict=True)] for g,row in groups.items()}
    return point,leave


def constraints(scenarios,margin_shift):
    out = []
    for row in scenarios:
        for i,margin in enumerate(MARGINS):
            y,a,b = row[3*i:3*i+3]
            t = margin+margin_shift
            out.extend(((a,b,y+t),(-a,-b,-y+t)))
    return list(dict.fromkeys(out))


def evaluate(raw,_,__,audit,budget,checkpoint,owned):
    assert set(raw['views'])==set(VIEWS)
    by_view = {}
    receipts = {}
    for k in VIEWS:
        ledger = raw['views'][k]['ledger']
        assert len(ledger)>=500
        groups = group_averages(ledger,budget)
        assert len(groups)>=20
        point,leave = averages(groups)
        by_view[k] = point,leave
        receipts[k] = dict(pairs=len(ledger),groups=len(groups),point=[str(x) for x in point],
            group_table={g:[str(x) for x in v] for g,v in groups.items()})
        checkpoint(dict(view=k,pairs=len(ledger),groups=len(groups)))
    scopes = {k:[v[0]] for k,v in by_view.items()}
    scopes['COMMON'] = [by_view[k][0] for k in VIEWS]
    scopes['COMMON_LOO'] = scopes['COMMON']+[row for _,drops in by_view.values() for row in drops.values()]
    answers = {}
    for scope,scenarios in scopes.items():
        budget()
        answers[scope] = {}
        rows = [constraints(scenarios,guard) for guard in (-GUARD,F(0),GUARD)]
        for mode in MODES:
            r = [bounds(cs,mode,audit) for cs in rows]
            state = [x is not None for x in r]
            assert state==sorted(state)
            answers[scope][mode] = dict(feasible=state[1],stable=state[0]==state[2],
                ranges=[[str(a),str(b)] for a,b in r[1]] if state[1] else None)
            budget()
        checkpoint(dict(scope=scope,constraints=len(rows[1]),scenarios=len(scenarios)))
    common = answers['COMMON']
    robust = answers['COMMON_LOO']
    if not all(a['stable'] for v in answers.values() for a in v.values()):
        outcome = 'NUMERIC_BOUNDARY_UNRESOLVED'
    elif robust['MIX']['feasible']:
        outcome = 'COMMON_MIX_ROBUST'
    elif common['MIX']['feasible']:
        outcome = 'COMMON_MIX_POINT_ONLY'
    elif all(answers[k]['MIX']['feasible'] for k in VIEWS):
        outcome = 'SEPARATE_VIEWS_ONLY'
    else:
        outcome = 'MIX_INFEASIBLE_IN_AT_LEAST_ONE_VIEW'
    return dict(outcome=outcome,decision=dict(feasibility=outcome,
                robust_modes=[k for k,a in robust.items() if a['feasible']]),views=receipts,regions=answers)


def qualify():
    a = [(F(-1),F(0),F(-1,5)),(F(0),F(-1),F(-1,4))]
    for audit in (False,True):
        assert bounds(a,'MIX',audit)==[(F(1,5),F(7,10)),(F(1,4),F(3,4))]
        assert bounds(a,'EDIT_ONLY',audit) is None and bounds(a,'EXACT_ONLY',audit) is None
        assert bounds(a+[(F(1),F(1),F(1,3))],'MIX',audit) is None
        assert bounds([(F(1),F(1),F(0))],'MIX',audit)==[(F(0),F(0))]*2


def fixture():
    out = {}
    for k,size in zip(VIEWS,(42,45),strict=True):
        rows = []
        for g in range(size):
            for i in range(100):
                rows.append(dict(locus=f'P{g}.1',index=i,group=f'G{g}',event=[i<5,5<=i<7],
                    means=[.02,.006],slopes=[[.10,-.003],[-.005,.08]]))
        out[k] = dict(ledger=rows)
    return dict(views=out)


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
            result = evaluate(read(path,digest),split,folds,audit,budget,checkpoint,owned)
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
        f.write(encode(fixture()))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,None,None,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert r['outcome']=='COMMON_MIX_ROBUST' and r['decision']['robust_modes']==['MIX']
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact rational shared regions','degenerate and impossible simplex','shared mixture with impossible pure axes','full owned ledger and independent elimination']))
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
    print(json.dumps(run_once(*next(iter(SOURCE.items())),None,None,OUT,audit,freeze)))


if __name__=='__main__':
    main()
