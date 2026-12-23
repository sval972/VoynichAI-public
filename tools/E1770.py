"""Exact pair-constrained triple bound with page-cell adaptive anchor weights."""
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1758 as earlier, E1760 as construct

previous, aligned_scope, bound, matched = construct.previous, construct.aligned_scope, construct.bound, construct.matched
base, page, edits, aligned, encode = construct.base, construct.page, construct.edits, construct.aligned, construct.encode
SOURCE = construct.SOURCE
OUT = 'results/E1770'
REG = 'data/metadata/E1770_registration.json'
PROTOCOL = 'experiments/E1770_PAGE_CELL_ADAPTIVE_ANCHOR_PROTOCOL.md'
CODE = 'tools/E1770.py'
PAIR_MARGIN, TRIPLE_MARGIN, GUARD, SCALE = construct.PAIR_MARGIN, construct.TRIPLE_MARGIN, construct.GUARD, construct.SCALE


def sweep(rows, target):
    events = {}
    for w,a,b,_ in rows:
        lo = a/w
        if b:
            hi = (a+2*b)/w
            step = w*w/(2*b)
            events.setdefault(lo, [F(0), F(0)])[0] += step
            events.setdefault(hi, [F(0), F(0)])[0] -= step
        else:
            events.setdefault(lo, [F(0), F(0)])[1] += w
    x, mass, slope = F(0), F(0), F(0)
    for k,(step,jump) in sorted(events.items()):
        before = mass+slope*(k-x)
        if target <= before:
            assert slope > 0
            return x+(target-mass)/slope
        mass = before+jump
        if target <= mass:
            return k
        slope += step
        assert slope >= 0
        x = k
    raise AssertionError('ANCHOR_BREAKPOINT_UNBRACKETED')


def bracket(rows, target):
    coefs = [r[:3] for r in rows]
    cuts = sorted({F(0)} | {(a+2*b*x)/w for w,a,b,_ in rows for x in (0,1)})
    a, b = 0, len(cuts)-1
    while a < b:
        mid = (a+b)//2
        if earlier.coverage(coefs,cuts[mid])[1] < target:
            a = mid+1
        else:
            b = mid
    price = cuts[a]
    lo, hi, _ = earlier.coverage(coefs, price)
    assert hi >= target
    if lo <= target:
        return price
    left = cuts[a-1]
    mass = earlier.coverage(coefs,left)[1]
    assert a and mass < target < lo
    return left+(price-left)*(target-mass)/(lo-mass)


def optimize(rows, target, audit):
    if not target:
        return F(0), F(0), F(0), []
    assert target <= sum(r[0] for r in rows)
    price = bracket(rows,target) if audit else sweep(rows,target)
    low, high, bounds = earlier.coverage([r[:3] for r in rows],price)
    assert low <= target <= high
    left, value, dual, mass, zero = target-low, F(0), price*target, F(0), F(0)
    weights = []
    for (w,a,b,triple_count),(x,y) in zip(rows,bounds,strict=True):
        add = min(y-x,left/w)
        v = x+add
        weights.append(str(v))
        left -= w*add
        value += a*v+b*v*v
        mass += w*v
        if not triple_count:
            zero += w*v
        dual += a*x+b*x*x-price*w*x
    assert left == 0 and mass == target and dual == value
    return value, price, zero, weights


def group_data(groups, prepared):
    out = {}
    for g,rows in groups.items():
        n,h,t,u = tuple(map(sum,zip(*(r['counts'] for r in rows),strict=True)))
        assert n > 0 and t > 0
        baseline_pair, baseline_triple, cells = F(0), F(0), []
        for r in rows:
            d = prepared[r['fold']][1][r['role'],r['kind']]
            p,w,q,a,b = (F(round(z*SCALE),SCALE) for z in d)
            n_cell,_,t_cell,_ = r['counts']
            assert all(0 <= z <= 1 for z in (p,w,q,b)) and a >= 0
            baseline_pair += p*n_cell/n
            baseline_triple += q*t_cell/t
            if w:
                cells.append((w*n_cell/n,a*t_cell/t,b*t_cell/t,t_cell))
        out[g] = dict(counts=(n,h,t,u),observed_pair=F(h,n),observed_triple=F(u,t),
                      baseline_pair=baseline_pair,baseline_triple=baseline_triple,cells=cells)
    return out


def assess(data, guard, audit):
    n = len(data)
    op,ot,bp,bt = (sum(r[k] for r in data)/n
                   for k in ('observed_pair','observed_triple','baseline_pair','baseline_triple'))
    target = max(F(0), op-bp-PAIR_MARGIN-guard)
    cells = [(w/n,a/n,b/n,t) for r in data for w,a,b,t in r['cells']]
    total_capacity = sum(r[0] for r in cells)
    zero_capacity = sum(w for w,_,_,t in cells if not t)
    result = dict(observed_pair=str(op), observed_triple=str(ot), pair_target=str(target),
                  baseline_pair=str(bp), baseline_triple=str(bt), pair_capacity=str(total_capacity),
                  zero_triple_capacity=str(zero_capacity))
    if target > total_capacity:
        return result | dict(status='PAIR_UNMATCHABLE')
    cost,price,zero,weights = optimize(cells,target,audit)
    lower = bt+cost
    gap = lower-ot
    return result | dict(status='OBSTRUCTION' if gap>TRIPLE_MARGIN+guard else 'OPEN',
                         triple_lower=str(lower),gap=str(gap),dual_price=str(price),
                         zero_triple_mass=str(zero),allocation_sha=sha256(encode(weights)).hexdigest())


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = edits.parse_records(raw, split, folds, audit, budget, owned)
    rows = {v: matched.whole.project(r,audit,budget) for v,r in entries.items()}
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_ALIGNMENT',decision=dict(status='UNASSESSABLE_ALIGNMENT'),
                    views={},alignment=lineage,source_policy_counts=policy)
    sites,identities = aligned_scope.match_slots(rows,lineage)
    fits,training = {},{}
    for v,rs in rows.items():
        fits[v],training[v] = {},{}
        for k in sorted({r['fold'] for r in rs}):
            budget()
            build = [r for r in rs if r['fold']!=k]
            assert not ({r['group'] for r in build}&{r['group'] for r in rs if r['fold']==k})
            fits[v][k],training[v][str(k)] = matched.prior.fit(build,audit,budget)
    stock = {k:set.intersection(*(f[k]['stock'] for f in fits.values())) for k in next(iter(fits.values()))}
    views,signatures = {},[]
    for v,rs in rows.items():
        prepared = previous.prepare(fits[v],stock,audit,budget)
        if prepared is None:
            return dict(outcome='UNASSESSABLE_COMMON_STOCK',decision=dict(status='UNASSESSABLE_COMMON_STOCK'),
                        views={},alignment=lineage,source_policy_counts=policy)
        groups = construct.project(rs,stock,sites[v],audit,budget)
        signatures.append(groups)
        data = group_data(groups,prepared)
        counts = [sum(r['counts'][i] for r in data.values()) for i in range(4)]
        n,h,t,u = counts
        support = len(data)>=20 and n>=10000 and t>=10000 and h>=100 and u>=25
        panels = {}
        if support:
            for omit in (None,*data):
                budget()
                subset = [r for g,r in data.items() if g!=omit]
                a,b,c = [assess(subset,guard,audit) for guard in (-GUARD,F(0),GUARD)]
                panels[omit or 'FULL'] = b | dict(stable=a['status']==b['status']==c['status'])
        ledger = {g: {**{k:str(x) for k,x in r.items() if k not in ('counts','cells')},
                       'counts':r['counts'],'cells':[[str(x) for x in cell] for cell in r['cells']]}
                  for g,r in data.items()}
        views[v] = dict(support=support,counts=counts,groups=len(data),panels=panels,ledger=ledger,training=training[v])
        checkpoint(dict(view=v,support=support,groups=len(data),panels=len(panels)))
    assert signatures[0]==signatures[1]
    outcome = 'UNASSESSABLE'
    if all(v['support'] for v in views.values()):
        panels = [r for v in views.values() for r in v['panels'].values()]
        statuses = {r['status'] for r in panels}
        outcome = 'UNRESOLVED'
        if len(statuses)==1 and all(r['stable'] for r in panels):
            outcome = {'OBSTRUCTION':'PAGE_CELL_ADAPTIVE_ANCHOR_OBSTRUCTION',
                       'OPEN':'PAGE_CELL_CAPACITY_OPEN','PAIR_UNMATCHABLE':'PAIR_CAPACITY_FAILURE'}[statuses.pop()]
    return dict(outcome=outcome,decision=dict(status=outcome),views=views,
                alignment=dict(lines=lineage['lines'],agreed_roles=len(identities)),source_policy_counts=policy)


def qualify():
    earlier.qualify()
    rows = [(F(1,4),F(0),F(0),0),(F(1,2),F(0),F(1,2),50),
            (F(1,4),F(1,4),F(0),10),(F(1,4),F(1,4),F(1,8),10)]
    for target in (F(1,8),F(1,4),F(1,3),F(1,2),F(3,4),F(1),F(5,4)):
        a = optimize(rows,target,False)
        b = optimize(rows,target,True)
        ref = earlier.bound([r[:3] for r in rows],target,True)
        assert a == b and a[0] == ref[1]
    assert optimize(rows,F(1,8),False)[:3] == (F(0),F(0),F(1,8))
    assert optimize(rows,F(1,2),False)[0] == F(1,8)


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
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for r,split,folds in bound.fixture():
            f.write(encode(r))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert all(v['support'] and v['panels'] for v in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact event sweep versus binary bracket','linear jumps and simultaneous cuts','primal-dual exact equality','full invented page-cell anchor bound audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and not (SOURCE.keys() & reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
