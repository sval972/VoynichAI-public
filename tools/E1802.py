"""Count open edit wedges and test two explicit one-statistic capacities."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np
import scipy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1799 as geometry

outer,triple = geometry.outer,geometry.outer.triple
base,page,edits,aligned,encode = geometry.base,geometry.page,geometry.edits,geometry.aligned,geometry.encode
matched,aligned_scope,bound,units = outer.matched,outer.aligned_scope,outer.bound,outer.units
SOURCE,RUNTIME,MODES = outer.SOURCE,outer.RUNTIME,outer.MODES
OUT = 'results/E1802'
REG = 'data/metadata/E1802_registration.json'
PROTOCOL = 'experiments/E1802_OPEN_EDIT_WEDGE_PROTOCOL.md'
CODE = 'tools/E1802.py'
MARGIN,GUARD = F(1,1000),F(1,10**9)
OUTCOMES = {
    ('EXCESS','EXCESS'):'ROBUST_OPEN_WEDGE_EXCESS_BOTH',
    ('EXCESS','OPEN'):'ROBUST_OPEN_WEDGE_STATIC_EXCESS',
    ('EXCESS','DEFICIT'):'ROBUST_OPEN_WEDGE_OPPOSITE_OBSTRUCTIONS',
    ('OPEN','OPEN'):'OPEN_WEDGE_BOTH_CAPACITIES_OPEN',
    ('OPEN','EXCESS'):'ROBUST_OPEN_WEDGE_DISJOINT_EXCESS',
    ('OPEN','DEFICIT'):'ROBUST_OPEN_WEDGE_DISJOINT_DEFICIT',
}


def leaf_types(rows,links,audit):
    if audit:
        equal,near,other = 0,0,0
        for left,right in combinations(rows,2):
            for (a,i),(b,j) in product(left.items(),right.items()):
                if a==b:
                    equal += i*j
                elif b in links.get(a,()):
                    near += i*j
                else:
                    other += i*j
        return equal,near,other
    total = sum(rows,Counter())
    equal = sum((k*k-sum(r[w]**2 for r in rows))//2 for w,k in total.items())
    near = 0
    for a,i in sorted(total.items()):
        for b in links.get(a,()):
            if a<b and b in total:
                near += i*total[b]-sum(r[a]*r[b] for r in rows)
    counts = [r.total() for r in rows]
    all_pairs = (sum(counts)**2-sum(x*x for x in counts))//2
    return equal,near,all_pairs-equal-near


def cell_counts(rows,links,audit):
    total = [r.total() for r in rows]
    counts = (0,0,0,0,0,0)
    for i,line in enumerate(rows):
        for center,n in sorted(line.items()):
            nearby = links.get(center,())
            leaves = [Counter({w:r[w] for w in nearby if r[w]}) for j,r in enumerate(rows) if j!=i]
            x,h,w = triple.leaf_moments(total[:i]+total[i+1:],[r.total() for r in leaves],audit)
            e,c,o = leaf_types(leaves,links,audit)
            assert min(e,c,o)>=0 and e+c+o==w
            counts = triple.add(counts,tuple(n*z for z in (x,h,w,e,c,o)))
    assert counts[0]==3*sum(a*b*c for a,b,c in combinations(total,3))
    return counts


def rates(law,links,audit):
    p,q = law['p'],law['q']
    neighbors = {w:set(links.get(w,()))&p.keys() for w in p}
    d = {w:sum(p[v] for v in z) for w,z in neighbors.items()}
    if audit:
        base_open = sum(p[a]*sum(p[b]*p[c] for b,c in product(z,repeat=2)
                                if b!=c and c not in neighbors[b])
                        for a,z in neighbors.items())
    else:
        base_open = sum(2*p[a]*sum(p[b]*p[c] for b,c in combinations(sorted(z),2)
                                  if c not in neighbors[b]) for a,z in neighbors.items())
    linked = F(0)
    for (a,b),w in q.items():
        if a==b:
            continue
        assert b in neighbors[a] and a in neighbors[b]
        if audit:
            leaves = sum(p[v] for v in neighbors[a] if v!=b and v not in neighbors[b])
            leaves += sum(p[v] for v in neighbors[b] if v!=a and v not in neighbors[a])
        else:
            common = sum(p[v] for v in neighbors[a]&neighbors[b])
            leaves = d[a]+d[b]-p[a]-p[b]-2*common
        assert 0<=leaves<=2
        linked += w*leaves/3
    assert 0<=base_open<=1 and 0<=linked<=1
    return base_open,linked


def page_cells(pages,identity,links,law,audit,budget):
    result = []
    for p,lines in sorted(pages.items()):
        budget()
        for cell in sorted(set().union(*(set(z) for z in lines.values()))):
            rows = [z[cell] for z in lines.values() if cell in z]
            if len(rows)<3:
                continue
            counts = cell_counts(rows,links,audit)
            t,m,choices = geometry.matching(tuple(r.total() for r in rows),audit)
            assert counts[0]==3*t
            b,q = law[cell]
            cap = F(m,t)
            limits = (b,b*(1-cap),b+cap*max(F(0),q-b))
            result.append(dict(group=identity[p],page=p,cell=list(cell),counts=list(counts),
                               base=str(b),edit_link=str(q),cap=str(cap),
                               limits=list(map(str,limits)),endpoints=choices))
    return result


def summarize(rows,audit):
    counts = [sum(r['counts'][i] for r in rows) for i in range(6)]
    groups = defaultdict(list)
    for r in rows:
        groups[r['group']].append(r)
    support = len(groups)>=20 and counts[0]>=10000 and counts[-1]>=25
    out = dict(counts=counts,groups=len(groups),support=support,ledger=rows)
    if not support:
        return out
    rates = {}
    for g,z in groups.items():
        n = sum(r['counts'][0] for r in z)
        observed = F(sum(r['counts'][-1] for r in z),n)
        b,l,u = [sum(F(r['limits'][j])*r['counts'][0] for r in z)/n for j in range(3)]
        assert 0<=l<=b<=u<=1
        rates[g] = observed,b,l,u
    panels = {}
    for omit in (None,*groups):
        q = [v for g,v in rates.items() if g!=omit]
        x,b,l,u = [sum(z)/len(q) for z in zip(*q,strict=True)]
        if audit:
            assert x==sum(r[0] for r in q)/len(q)
        cut = MARGIN+GUARD
        static = 'EXCESS' if x-b>cut else 'OPEN'
        dynamic = 'EXCESS' if x-u>cut else 'DEFICIT' if l-x>cut else 'OPEN'
        panels[omit or 'FULL'] = dict(observed=str(x),static_upper=str(b),disjoint_range=list(map(str,(l,u))),
                                       static_status=static,disjoint_status=dynamic,
                                       static_gap=str(x-b),disjoint_upper_gap=str(x-u))
    return out|dict(panels=panels)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policies = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_ALIGNMENT',decision=dict(status='UNASSESSABLE_ALIGNMENT'),
                    views={},alignment=lineage,source_policy_counts=policies)
    sites,identities = aligned_scope.match_slots(rows,lineage)
    cells = {v:{m:[] for m in MODES} for v in rows}
    kernels = {}
    for held in sorted({r['fold'] for rs in rows.values() for r in rs}):
        budget()
        fits = {}
        for v,rs in rows.items():
            train = [r for r in rs if r['fold']!=held]
            assert not ({r['group'] for r in train}&{r['group'] for r in rs if r['fold']==held})
            fits[v],_ = matched.prior.fit(train,audit,budget)
        stock = set.intersection(*(f['stock'] for f in fits.values()))
        eva = edits.model.edges({w:w for w in stock},audit,budget)
        kernels[str(held)] = {}
        for v,rs in rows.items():
            atoms = units.atomic_map(rs,entries[v],stock,held,audit)
            sta,collisions = units.atomic_edges(atoms,audit,budget)
            assert not collisions
            p = units.learned.marginal(fits[v],stock,audit)
            pages,identity = triple.prior.projection([r for r in rs if r['fold']==held],sites[v],stock)
            kernels[str(held)][v] = {}
            for m,edges in zip(MODES,(eva,sta),strict=True):
                links = units.prior.neighbors(edges)
                stats,certs = {},{}
                for cell,q in sorted(p.items()):
                    budget()
                    k = outer.fixed.kernel(q,edges,audit)
                    stats[cell] = rates(k,links,audit)
                    certs[str(cell)] = k['sha']
                cells[v][m].extend(page_cells(pages,identity,links,stats,audit,budget))
                kernels[str(held)][v][m] = certs
        checkpoint(dict(fold=held,known_types=len(stock)))
    views = {v:{m:summarize(z,audit) for m,z in q.items()} for v,q in cells.items()}
    for m in MODES:
        assert len({tuple(z[m]['counts']) for z in views.values()})==1
    out = 'UNASSESSABLE_OPEN_WEDGES'
    panels = [r for z in views.values() for r in z.values()]
    if all(r['support'] for r in panels):
        static = {p['static_status'] for r in panels for p in r['panels'].values()}
        dynamic = {p['disjoint_status'] for r in panels for p in r['panels'].values()}
        out = 'UNRESOLVED_OPEN_WEDGE_CAPACITY'
        if len(static)==len(dynamic)==1:
            out = OUTCOMES[next(iter(static)),next(iter(dynamic))]
    return dict(outcome=out,decision=dict(status=out),views=views,kernels=kernels,source_policy_counts=policies,
                alignment=dict(lines=lineage['lines'],agreed_roles=len(identities)))


def qualify():
    links = {'a':['b'],'b':['a','c'],'c':['b']}
    rows = [Counter(a=1),Counter(b=1),Counter(c=1)]
    assert cell_counts(rows,links,False)==cell_counts(rows,links,True)==(3,4,1,0,0,1)
    equal = [Counter(a=1),Counter(b=1),Counter(a=1)]
    assert cell_counts(equal,links,False)==cell_counts(equal,links,True)==(3,4,1,1,0,0)
    graph = {('a','b'),('b','c')}
    k = outer.fixed.kernel(dict.fromkeys('abc',1/3),graph,True)
    a,b = [rates(k,links,q) for q in (False,True)]
    assert a==b and a[0]==F(2,27)
    def count(words):
        n = 0
        for i,c in enumerate(words):
            x,y = words[:i]+words[i+1:]
            n += x in links[c] and y in links[c] and x!=y and y not in links[x]
        return F(n,3)
    assert a[1]==sum(w*p*count([u,v,z]) for (u,v),w in k['q'].items() for z,p in k['p'].items())
    triangle = {('a','b'),('a','c'),('b','c')}
    k = outer.fixed.kernel(dict.fromkeys('abc',1/3),triangle,True)
    clique = {'a':['b','c'],'b':['a','c'],'c':['a','b']}
    assert rates(k,clique,True)==(0,0)
    assert cell_counts(rows,clique,False)==cell_counts(rows,clique,True)==(3,6,3,0,3,0)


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
                progress.write(encode(row));progress.flush()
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
    for audit in (False,True):
        receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert len(r['kernels'])==5 and len(r['views'])==2
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
                 checks=['open, equal and adjacent leaf classification','independent count formulas',
                         'exact linked law checked by enumeration','clique open rate zero','full invented audit']))
    print(out+'/qualification.json')


def main():
    runtime = dict(interpreter=Path(sys.executable).relative_to(ROOT).as_posix(),
                   python=sys.version.split()[0],numpy=np.__version__,scipy=scipy.__version__)
    assert base.load(RUNTIME)==runtime
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and not (SOURCE.keys()&reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(
        ['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
