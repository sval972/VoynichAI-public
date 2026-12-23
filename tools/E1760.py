"""Construct disjoint-copy matchings that meet the aligned pair/triple rates."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1759 as relaxed

previous,aligned_scope,bound,matched = relaxed.previous,relaxed.aligned_scope,relaxed.bound,relaxed.matched
base,page,edits,aligned,encode = relaxed.base,relaxed.page,relaxed.edits,relaxed.aligned,relaxed.encode
SOURCE = relaxed.SOURCE
OUT = 'results/E1760'
REG = 'data/metadata/E1760_registration.json'
PROTOCOL = 'experiments/E1760_CONSTRUCTIVE_COPY_BLOCK_CAPACITY_PROTOCOL.md'
CODE = 'tools/E1760.py'
PAIR_MARGIN,TRIPLE_MARGIN,GUARD,SCALE = relaxed.PAIR_MARGIN,relaxed.TRIPLE_MARGIN,relaxed.GUARD,relaxed.SCALE


def choose_slots(sizes,k,maximum,audit):
    used = [0]*len(sizes)
    remain = 2*k
    for i in sorted(range(len(sizes)),key=lambda j:(sizes[j],j),reverse=not maximum):
        used[i] = min(sizes[i],k,remain)
        remain -= used[i]
    assert not remain
    total = sum(sizes)
    cost = k*total-sum(n*u for n,u in zip(sizes,used,strict=True))
    if audit:
        slots = [i for i,u in enumerate(used) for _ in range(u)]
        links = list(zip(slots[:k],slots[k:],strict=True))
        assert all(a!=b for a,b in links) and sum(total-sizes[a]-sizes[b] for a,b in links)==cost
    return cost,used


@lru_cache(maxsize=4096)
def curve(sizes,maximum,audit):
    m = relaxed.geometry(sizes)[0]
    sign = -1 if maximum else 1
    values = [(k,sign*choose_slots(sizes,k,maximum,audit)[0]) for k in range(m+1)]
    hull = []
    for x,y in values:
        while len(hull)>=2:
            a,b = hull[-2:]
            if (b[1]-a[1])*(x-b[0])<(y-b[1])*(b[0]-a[0]):
                break
            hull.pop()
        hull.append((x,y))
    if audit:
        for a,b in zip(hull,hull[1:]):
            for x,y in values[a[0]:b[0]+1]:
                assert (y-a[1])*(b[0]-a[0])>=(b[1]-a[1])*(x-a[0])
    return tuple((k,sign*d) for k,d in hull)


def project(rows,stock,selected,audit,budget):
    pages,identity = defaultdict(dict),{}
    for r in rows:
        p,l = r['page'],r['locus']
        assert identity.setdefault(p,(r['group'],r['fold']))==(r['group'],r['fold'])
        if (l,r['i']) in selected and r['word'] in stock[r['fold']]:
            line = pages[p].setdefault(l,defaultdict(Counter))
            line[r['role'],int(bool(r['kind']))][r['word']] += 1
    groups = defaultdict(list)
    for p,lines in sorted(pages.items()):
        budget()
        g,f = identity[p]
        for role,c in sorted(set().union(*(set(x) for x in lines.values()))):
            k = role,c
            qs = [(l,r[k]) for l,r in sorted(lines.items()) if k in r]
            n = previous.count_lines([x for _,x in qs],audit)
            if n[0]:
                groups[g].append(dict(page=p,fold=f,role=role,kind=c,counts=list(n),
                    line_sizes=[[l,x.total()] for l,x in qs]))
    return {g:rs for g,rs in sorted(groups.items()) if any(r['counts'][2] for r in rs)}


def group_data(groups,prepared,audit):
    output = {}
    for g,rows in groups.items():
        n,h,t,u = [sum(x) for x in zip(*(r['counts'] for r in rows),strict=True)]
        cells = {}
        base2,base3 = F(0),F(0)
        for r in rows:
            p,_,q,_,_ = prepared[r['fold']][1][r['role'],r['kind']]
            p,q = F(round(p*SCALE),SCALE),F(round(q*SCALE),SCALE)
            assert 0<=q<=p<=1
            base2 += r['counts'][0]*p/n
            base3 += r['counts'][2]*q/t
            if p<1:
                key = r['page'],r['role'],r['kind']
                assert key not in cells
                sizes = tuple(k for _,k in r['line_sizes'])
                cells[key] = dict(sizes=sizes,weight=(1-p)/n,cost=(p-q)/t,
                    curves=[curve(sizes,m,audit) for m in (False,True)])
        output[g] = dict(counts=[n,h,t,u],observed_pair=F(h,n),observed_triple=F(u,t),
                        base_pair=base2,base_triple=base3,cells=cells)
    return output


def extreme(cells,target,maximum,audit,witness):
    sign = -1 if maximum else 1
    segments,reference = [],[]
    for k,r in cells.items():
        w,c = r['weight'],r['cost']
        q = r['curves'][int(maximum)]
        for i,(a,b) in enumerate(zip(q,q[1:])):
            n = b[0]-a[0]
            cost = c*(b[1]-a[1])/n
            segments.append((sign*cost/w,k,i,w,n))
            reference.append((w,cost,n))
    left,total = target,F(0)
    links = defaultdict(F)
    for r,k,_,w,n in sorted(segments):
        if not left:
            break
        used = min(left,w*n)
        left -= used
        total += sign*r*used
        links[k] += used/w
    assert not left
    assert total==relaxed.optimize(reference,target,maximum,audit)
    if not witness:
        return total,None
    allocation = []
    verify2,verify3 = F(0),F(0)
    for key,l in sorted(links.items()):
        r = cells[key]
        q = r['curves'][int(maximum)]
        a,b = next((a,b) for a,b in zip(q,q[1:]) if a[0]<=l<=b[0])
        u = (l-a[0])/(b[0]-a[0])
        d,slots_a = choose_slots(r['sizes'],a[0],maximum,True)
        e,slots_b = choose_slots(r['sizes'],b[0],maximum,True)
        assert (d,e)==(a[1],b[1])
        verify2 += r['weight']*((1-u)*a[0]+u*b[0])
        verify3 += r['cost']*((1-u)*d+u*e)
        allocation.append(dict(cell=list(key),upper_fraction=str(u),
            lower=[a[0],slots_a],upper=[b[0],slots_b]))
    assert verify2==target and verify3==total
    return total,allocation


def assess(rows,audit,guard,witness=False):
    n = len(rows)
    o2,o3,p2,p3 = [sum(r[k] for r in rows) for k in ('observed_pair','observed_triple','base_pair','base_triple')]
    cells = {key:c for r in rows for key,c in r['cells'].items()}
    assert len(cells)==sum(len(r['cells']) for r in rows)
    capacity = sum(r['weight']*r['curves'][0][-1][0] for r in cells.values())
    a = max(F(0),o2-p2-n*(PAIR_MARGIN+guard))
    b = min(capacity,o2-p2+n*(PAIR_MARGIN+guard))
    result = dict(pair_observed=str(o2/n),triple_observed=str(o3/n))
    if a>b:
        return result | dict(status='PAIR_INADEQUATE')
    low,small = extreme(cells,a,False,audit,witness)
    high,large = extreme(cells,b,True,audit,witness)
    lo,hi = p3+low,p3+high
    assert lo<=hi
    delta = n*(TRIPLE_MARGIN+guard)
    status = 'TRIPLE_TOO_HIGH' if o3-delta>hi else 'TRIPLE_TOO_LOW' if o3+delta<lo else 'CONSTRUCTIBLE'
    result.update(status=status,pair_range=[str((p2+a)/n),str((p2+b)/n)],triple_range=[str(lo/n),str(hi/n)])
    if witness and status=='CONSTRUCTIBLE':
        aim = min(hi,max(lo,o3))
        mix = (aim-lo)/(hi-lo) if hi!=lo else F(0)
        pair = p2+(1-mix)*a+mix*b
        assert abs(pair-o2)<=n*PAIR_MARGIN and abs(aim-o3)<=n*TRIPLE_MARGIN
        result['certificate'] = dict(upper_mixture=str(mix),pair_rate=str(pair/n),triple_rate=str(aim/n),
            lower_matching_ensemble=small,upper_matching_ensemble=large)
    return result


def qualify():
    relaxed.qualify()
    assert choose_slots((3,2,1),3,False,True)[0]==4
    assert choose_slots((3,2,1),1,False,True)[0]==1
    assert choose_slots((3,2,1),1,True,True)[0]==3
    for m in (False,True):
        assert curve((3,2,1),m,False)==curve((3,2,1),m,True)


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
        z = group_data(groups,prepared,audit)
        counts = [sum(r['counts'][i] for r in z.values()) for i in range(4)]
        n,h,t,u = counts
        support = len(z)>=20 and n>=10000 and t>=10000 and h>=100 and u>=25
        scenarios = {}
        if support:
            for omit in (None,*z):
                budget()
                cohort = [r for g,r in z.items() if g!=omit]
                lo,p,hi = [assess(cohort,audit,d,omit is None and d==0) for d in (-GUARD,F(0),GUARD)]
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
            if all(r['status']=='CONSTRUCTIBLE' for r in x):
                result = 'CONSTRUCTIBLE_ALL_PANELS'
            elif all(v['scenarios']['FULL']['status']=='CONSTRUCTIBLE' for v in views.values()):
                result = 'CONSTRUCTIBLE_FULL_ONLY'
            elif all(r['status']!='CONSTRUCTIBLE' for r in x):
                result = 'EXACT_COPY_BLOCK_OBSTRUCTION'
    return dict(outcome=result,decision=dict(copy_blocks=result),views=views,
                alignment=dict(lines=lineage['lines'],agreed_roles=len(identities)),source_policy_counts=policy)


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<240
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
        checks=['attainable extrema and rotated matching oracle','convex hull and exact allocation','aligned integer count equality','full invented constructibility pipeline and audit']))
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
