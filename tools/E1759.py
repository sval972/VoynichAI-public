"""Bound disjoint cross-line exact-copy blocks at matched pair recurrence."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1757 as previous

aligned_scope,bound,matched = previous.aligned_scope,previous.bound,previous.matched
base,page,edits,aligned,encode = previous.base,previous.page,previous.edits,previous.aligned,previous.encode
SOURCE = previous.SOURCE
OUT = 'results/E1759'
REG = 'data/metadata/E1759_registration.json'
PROTOCOL = 'experiments/E1759_DISJOINT_COPY_BLOCK_BOUND_PROTOCOL.md'
CODE = 'tools/E1759.py'
SCALE = 10**12
PAIR_MARGIN = F(2,1000)
TRIPLE_MARGIN = F(25,100000)
GUARD = F(1,10**9)


def geometry(sizes):
    a = sorted(x for x in sizes if x)
    if len(a)<2:
        return 0,0,0
    n = sum(a)
    return min(n//2,n-a[-1]),n-a[-1]-a[-2],n-a[0]-a[1]


def project(rows,stock,selected,audit,budget):
    pages,identity = defaultdict(dict),{}
    for r in rows:
        p,l = r['page'],r['locus']
        assert identity.setdefault(p,(r['group'],r['fold']))==(r['group'],r['fold'])
        if (l,r['i']) in selected and r['word'] in stock[r['fold']]:
            row = pages[p].setdefault(l,defaultdict(Counter))
            row[r['role'],int(bool(r['kind']))][r['word']] += 1
    groups = defaultdict(list)
    for p,lines in sorted(pages.items()):
        budget()
        g,f = identity[p]
        for role,c in sorted(set().union(*(set(x) for x in lines.values()))):
            k = role,c
            seq = [r[k] for r in lines.values() if k in r]
            q = previous.count_lines(seq,audit)
            if not q[0]:
                continue
            m,a,b = geometry([x.total() for x in seq])
            assert 0<m<=q[0] and 0<=a<=b
            groups[g].append(dict(page=p,fold=f,role=role,kind=c,counts=list(q),
                capacity=m,minimum_third=a,maximum_third=b))
    return {g:rs for g,rs in sorted(groups.items()) if any(r['counts'][2] for r in rs)}


def group_data(groups,prepared):
    rows = {}
    for g,rs in groups.items():
        n,h,t,u = [sum(x) for x in zip(*(r['counts'] for r in rs),strict=True)]
        z = []
        base2,base3 = F(0),F(0)
        for r in rs:
            p,_,q,_,_ = prepared[r['fold']][1][r['role'],r['kind']]
            p,q = F(round(p*SCALE),SCALE),F(round(q*SCALE),SCALE)
            assert 0<=q<=p<=1
            base2 += r['counts'][0]*p/n
            base3 += r['counts'][2]*q/t
            w = (1-p)/n
            if w:
                z.append((w,(p-q)*r['minimum_third']/t,(p-q)*r['maximum_third']/t,r['capacity']))
        rows[g] = dict(counts=[n,h,t,u],observed_pair=F(h,n),observed_triple=F(u,t),
                       base_pair=base2,base_triple=base3,items=z)
    return rows


def optimize(items,target,maximum,audit):
    if target==0:
        return F(0)
    sign = -1 if maximum else 1
    order = sorted((sign*c/w,w,m) for w,c,m in items)
    assert target<=sum(w*m for _,w,m in order)
    if audit:
        totals = list(accumulate(w*m for _,w,m in order))
        j = next(i for i,t in enumerate(totals) if t>=target)
        price = order[j][0]
        value = price*target+sum(min(F(0),r-price)*w*m for r,w,m in order)
        attained = sum(r*w*m for r,w,m in order[:j])+price*(target-(totals[j-1] if j else 0))
        assert value==attained
    else:
        remaining,value = target,F(0)
        price = None
        for r,w,m in order:
            assigned = min(remaining,w*m)
            value += r*assigned
            remaining -= assigned
            if not remaining:
                price = r
                break
        assert price is not None
        assert value==price*target+sum(min(F(0),r-price)*w*m for r,w,m in order)
    return sign*value


def assess(rows,audit,guard):
    n = len(rows)
    obs_pair,obs_triple,base_pair,base_triple = [sum(r[k] for r in rows)
        for k in ('observed_pair','observed_triple','base_pair','base_triple')]
    items = [x for r in rows for x in r['items']]
    available = sum(w*m for w,_,_,m in items)
    a = max(F(0),obs_pair-base_pair-n*(PAIR_MARGIN+guard))
    b = min(available,obs_pair-base_pair+n*(PAIR_MARGIN+guard))
    out = dict(pair_observed=str(obs_pair/n),pair_base=str(base_pair/n),
               pair_ceiling=str((base_pair+available)/n),triple_observed=str(obs_triple/n),
               triple_base=str(base_triple/n))
    if a>b:
        return out | dict(status='PAIR_INADEQUATE',triple_range=None)
    lo = base_triple+optimize([(w,c,m) for w,c,_,m in items],a,False,audit)
    hi = base_triple+optimize([(w,d,m) for w,_,d,m in items],b,True,audit)
    assert lo<=hi
    delta = n*(TRIPLE_MARGIN+guard)
    status = 'TRIPLE_TOO_HIGH' if obs_triple-delta>hi else 'TRIPLE_TOO_LOW' if obs_triple+delta<lo else 'CAPACITY_OPEN'
    return out | dict(status=status,triple_range=[str(lo/n),str(hi/n)])


def evaluate(raw,split,fold_map,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,fold_map,audit,budget,owned)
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
            build = [r for r in rs if r['fold']!=k]
            assert not ({r['group'] for r in rs if r['fold']==k}&{r['group'] for r in build})
            fits[v][k],training[v][str(k)] = matched.prior.fit(build,audit,budget)
    stock = {k:set.intersection(*(f[k]['stock'] for f in fits.values())) for k in next(iter(fits.values()))}
    views,sigs = {},[]
    for v,rs in rows.items():
        prepared = previous.prepare(fits[v],stock,audit,budget)
        if prepared is None:
            return dict(outcome='UNASSESSABLE_COMMON_STOCK',decision=dict(status='UNASSESSABLE_COMMON_STOCK'),
                        views={},alignment=lineage,source_policy_counts=policy)
        groups = project(rs,stock,sites[v],audit,budget)
        sigs.append(groups)
        z = group_data(groups,prepared)
        counts = [sum(r['counts'][i] for r in z.values()) for i in range(4)]
        n,h,t,u = counts
        support = len(z)>=20 and n>=10000 and t>=10000 and h>=100 and u>=25
        scenarios = {}
        if support:
            for omit in (None,*z):
                budget()
                cohort = [r for g,r in z.items() if g!=omit]
                lo,p,hi = [assess(cohort,audit,d) for d in (-GUARD,F(0),GUARD)]
                scenarios[omit or 'FULL'] = p | dict(stable=lo['status']==hi['status'])
        views[v] = dict(support=support,counts=counts,groups=len(groups),scenarios=scenarios,
                        geometry=groups,training=training[v])
        checkpoint(dict(view=v,support=support,counts=counts,scenarios=len(scenarios)))
    assert sigs[0]==sigs[1]
    result = 'UNASSESSABLE'
    if all(v['support'] for v in views.values()):
        x = [r for v in views.values() for r in v['scenarios'].values()]
        result = 'NUMERIC_BOUNDARY_UNRESOLVED'
        if all(r['stable'] for r in x):
            result = 'UNRESOLVED'
            if all(r['status']!='CAPACITY_OPEN' for r in x):
                result = 'DISJOINT_COPY_BLOCK_OBSTRUCTION'
            elif all(v['scenarios']['FULL']['status']=='CAPACITY_OPEN' for v in views.values()):
                result = 'DISJOINT_COPY_BLOCK_CAPACITY_OPEN'
    return dict(outcome=result,decision=dict(copy_blocks=result),views=views,
                alignment=dict(lines=lineage['lines'],agreed_roles=len(identities)),source_policy_counts=policy)


def qualify():
    previous.qualify()
    assert geometry([7,2,1])==(3,1,7)
    assert geometry([2,2,2])==(3,2,2)
    assert geometry([3,3])==(3,0,0)
    def exact(xs):
        if not xs:
            return 0
        a = exact(xs[1:])
        return max([a]+[1+exact(xs[1:i]+xs[i+1:]) for i,v in enumerate(xs) if i and v!=xs[0]])
    for sizes in ([4,2,1],[1,1,1,1],[4],[3,3],[2,2,2]):
        assert geometry(sizes)[0]==exact([i for i,n in enumerate(sizes) for _ in range(n)])
    x = [(F(1),F(2),3),(F(2),F(1),2)]
    for audit in (False,True):
        assert optimize(x,F(5),False,audit)==F(4)
        assert optimize(x,F(5),True,audit)==F(7)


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
    assert all(z['support'] for z in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact multipartite matching capacities','fractional extreme and dual certificate','aligned integer count equality','full invented pipeline and audit']))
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
