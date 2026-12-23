"""Compare page-adaptive anchors and disjoint copies on matched triples."""
from collections import Counter, defaultdict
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
from tools import E1764 as projection, E1770 as anchor

previous, construct, aligned_scope = anchor.previous, anchor.construct, anchor.aligned_scope
base, page, edits, aligned, encode = anchor.base, anchor.page, anchor.edits, anchor.aligned, anchor.encode
bound, matched, relaxed = anchor.bound, anchor.matched, construct.relaxed
SOURCE = anchor.SOURCE
OUT = 'results/E1771'
REG = 'data/metadata/E1771_registration.json'
PROTOCOL = 'experiments/E1771_MATCHED_TRIPLE_ANCHOR_COPY_PROTOCOL.md'
CODE = 'tools/E1771.py'
PAIR_MARGIN, TRIPLE_MARGIN, GUARD, SCALE = anchor.PAIR_MARGIN, anchor.TRIPLE_MARGIN, anchor.GUARD, anchor.SCALE


def maximum_exposure(sizes, audit):
    cap = relaxed.geometry(sizes)[0]
    if audit:
        exposure, k = max((construct.choose_slots(sizes,j,True,True)[0],-j) for j in range(cap+1))
    else:
        exposure, k = max((t,-j) for j,t in construct.curve(sizes,True,False))
    k = -k
    score, selected = construct.choose_slots(sizes,k,True,audit)
    assert score == exposure
    return exposure, selected


def project(rows, sites, stock, audit, budget):
    pages, identity = defaultdict(dict), {}
    for r in rows:
        p, g, l, k, w = (r[x] for x in ('page','group','locus','fold','word'))
        assert identity.setdefault(p,(g,k)) == (g,k)
        if (l,r['i']) in sites and w in stock[k]:
            line = pages[p].setdefault(l,defaultdict(Counter))
            line[r['role'],int(bool(r['kind']))][w] += 1
    groups, excluded = defaultdict(list), Counter()
    for p,lines in sorted(pages.items()):
        budget()
        g,k = identity[p]
        for role,c in sorted(set().union(*(set(z) for z in lines.values()))):
            rs = [(l,z[role,c]) for l,z in sorted(lines.items()) if (role,c) in z]
            t,q,u = projection.matched_moments([z for _,z in rs],audit)
            if not t:
                excluded[str(len(rs))+'_line_cells'] += 1
                continue
            sizes = tuple(z.total() for _,z in rs)
            cap,selected = maximum_exposure(sizes,audit)
            assert 0 <= cap <= t
            groups[g].append(dict(page=p,fold=k,role=role,kind=c,counts=[3*t,q,t,u],exposure_cap=cap,
                                  lines=[[l,s,j] for (l,_),s,j in zip(rs,sizes,selected,strict=True)]))
    return dict(sorted(groups.items())),dict(excluded)


def copy_cells(groups, prepared):
    out = {}
    for g,rows in groups.items():
        n = sum(r['counts'][2] for r in rows)
        cells = {}
        for r in rows:
            p2,_,p3,_,_ = (F(round(v*SCALE),SCALE) for v in prepared[r['fold']][1][r['role'],r['kind']])
            key = (r['page'],r['role'],r['kind'])
            assert key not in cells and 0 <= p3 <= p2 <= 1
            if p2 < 1 and r['exposure_cap']:
                cells[key] = ((1-p2)/(3*n),(p2-p3)/n,r['exposure_cap'])
        out[g] = cells
    return out


def extreme(cells, target, maximum, audit, retain):
    sign = -1 if maximum else 1
    reference = relaxed.optimize(list(cells.values()),target,maximum,audit)
    if not retain:
        return reference, {}
    remaining, cost, selected = target, F(0), {}
    for key,(w,c,cap) in sorted(cells.items(),key=lambda x:(sign*x[1][1]/x[1][0],x[0])):
        if not remaining:
            break
        use = min(F(cap),remaining/w)
        selected[key] = use
        remaining -= w*use
        cost += c*use
    assert not remaining and cost == reference
    return cost, selected


def copy_assess(groups, cells, audit, guard, witness):
    n = len(groups)
    op,ot,bp,bt = (sum(r[k] for r in groups)/n for k in ('observed_pair','observed_triple',
                                                         'baseline_pair','baseline_triple'))
    capacity = sum(w*m for w,_,m in cells.values())
    a = max(F(0),n*(op-bp-PAIR_MARGIN-guard))
    b = min(capacity,n*(op-bp+PAIR_MARGIN+guard))
    if a>b:
        return dict(status='PAIR_UNMATCHABLE',pair_capacity=str(capacity/n))
    low,x = extreme(cells,a,False,audit,witness)
    high,y = extreme(cells,b,True,audit,witness)
    lo,hi = bt+low/n,bt+high/n
    assert lo <= hi
    if ot+TRIPLE_MARGIN+guard<lo:
        status = 'TRIPLE_TOO_LOW'
    elif ot-TRIPLE_MARGIN-guard>hi:
        status = 'TRIPLE_TOO_HIGH'
    else:
        status = 'CONSTRUCTIBLE'
    answer = dict(status=status, pair_range=list(map(str,(bp+a/n,bp+b/n))),
                  triple_range=list(map(str,(lo,hi))), signed_gap=str(max(lo-ot,ot-hi)))
    if status=='CONSTRUCTIBLE' and witness:
        goal = min(hi,max(lo,ot))
        mix = (goal-lo)/(hi-lo) if hi!=lo else F(0)
        use = {k:(1-mix)*x.get(k,0)+mix*y.get(k,0) for k in sorted(x.keys()|y.keys())}
        assert all(0 <= v <= cells[k][2] for k,v in use.items())
        pair = bp+sum(cells[k][0]*v for k,v in use.items())/n
        triple = bt+sum(cells[k][1]*v for k,v in use.items())/n
        assert abs(pair-op) <= PAIR_MARGIN and abs(triple-ot) <= TRIPLE_MARGIN and triple == goal
        answer['witness'] = dict(pair=str(pair),triple=str(triple),
            cell_link_mixtures=[[list(k),str(v/cells[k][2])] for k,v in use.items() if v])
    return answer


def assess(anchor_data, copy_data, audit, witness, guard):
    cells = {k:v for r in copy_data for k,v in r.items()}
    assert len(cells)==sum(map(len,copy_data))
    return dict(anchors=anchor.assess(anchor_data,guard,audit),
                copies=copy_assess(anchor_data,cells,audit,guard,witness))


def decision(views):
    if not all(z['support'] for z in views.values()):
        return 'UNASSESSABLE'
    panels = [r for v in views.values() for r in v['panels'].values()]
    if not all(r['stable'] for r in panels):
        return 'UNRESOLVED'
    a = {r['anchors']['status'] for r in panels}
    c = {r['copies']['status'] for r in panels}
    if a=={'OBSTRUCTION'} and c=={'CONSTRUCTIBLE'}:
        return 'ANCHORS_EXCLUDED_COPIES_CONSTRUCTIBLE'
    if a=={'OPEN'} and c=={'CONSTRUCTIBLE'}:
        return 'ANCHOR_OPEN_COPY_CONSTRUCTIBLE'
    if len(c)==1 and 'CONSTRUCTIBLE' not in c:
        return 'BOTH_MECHANISMS_OBSTRUCTED' if a=={'OBSTRUCTION'} else 'COPY_CAPACITY_OBSTRUCTION'
    if a=={'OBSTRUCTION'}:
        return 'ANCHOR_OBSTRUCTION_COPY_UNRESOLVED'
    return 'UNRESOLVED'


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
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
        groups,excluded = project(rs,sites[v],stock,audit,budget)
        signatures.append((groups,excluded))
        data = anchor.group_data(groups,prepared)
        links = copy_cells(groups,prepared)
        counts = [sum(r['counts'][i] for r in data.values()) for i in range(4)]
        n,h,t,u = counts
        assert n==3*t
        support = len(data)>=20 and t>=10000 and h>=100 and u>=25
        panels = {}
        if support:
            for omit in (None,*data):
                budget()
                subset = [r for g,r in data.items() if g!=omit]
                choices = [r for g,r in links.items() if g!=omit]
                a,b,c = [assess(subset,choices,audit,omit is None and not guard,guard) for guard in (-GUARD,F(0),GUARD)]
                keys = [tuple(q[k]['status'] for k in ('anchors','copies')) for q in (a,b,c)]
                panels[omit or 'FULL'] = b | dict(stable=keys[0]==keys[1]==keys[2])
        coefficients = {g: [[list(k), [str(x) for x in z]] for k,z in r.items()] for g,r in links.items()}
        views[v] = dict(support=support,counts=counts,groups=len(data),panels=panels,excluded=excluded,
                        ledger=dict(geometry=groups,copy_coefficients=coefficients),training=training[v])
        checkpoint(dict(view=v,support=support,groups=len(data),panels=len(panels)))
    assert signatures[0]==signatures[1]
    outcome = decision(views)
    return dict(outcome=outcome,decision=dict(status=outcome),views=views,
                alignment=dict(lines=lineage['lines'],agreed_roles=len(identities)),source_policy_counts=policy)


def qualify():
    projection.qualify()
    anchor.qualify()
    for audit in (False,True):
        assert maximum_exposure((10,1,1),audit)==(10,[0,1,1])
        assert maximum_exposure((2,2,2),audit)==(6,[2,2,2])
        data = [dict(observed_pair=F(1,4),observed_triple=F(1,8),baseline_pair=F(1,8),baseline_triple=F(1,16))]
        cells = {('p','M',0):(F(1,8),F(1,16),2)}
        res = copy_assess(data,cells,audit,F(0),True)
        assert res['status']=='CONSTRUCTIBLE' and F(res['witness']['pair'])==F(1,4)
        assert F(res['witness']['triple'])==F(1,8)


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
        checks=['two exact projected opportunity formulas','maximum exposure over all matching sizes','exact relaxed dual and realizable mixture','full invented aligned anchor and copy audit']))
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
