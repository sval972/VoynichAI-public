"""Compare known-stock completion of open distinct-site substitution paths."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from math import ceil, floor, lcm
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np
import scipy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1802 as wedges

geometry,outer,triple = wedges.geometry,wedges.outer,wedges.triple
base,page,edits,aligned,encode = wedges.base,wedges.page,wedges.edits,wedges.aligned,wedges.encode
matched,aligned_scope,bound,units = wedges.matched,wedges.aligned_scope,wedges.bound,wedges.units
SOURCE,RUNTIME,MODES = wedges.SOURCE,wedges.RUNTIME,wedges.MODES
OUT = 'results/E1804'
REG = 'data/metadata/E1804_registration.json'
PROTOCOL = 'experiments/E1804_DISTINCT_SITE_COMPLETION_PROTOCOL.md'
CODE = 'tools/E1804.py'
SCALE,MARGIN = 10**9,F(1,50)


def distinct_paths(forms,edges,audit):
    reverse = {z:w for w,z in forms.items()}
    assert len(reverse)==len(forms)
    substitutions = defaultdict(dict)
    for a,b in sorted(edges):
        u,v = forms[a],forms[b]
        if len(u)==len(v):
            sites = [i for i,(x,y) in enumerate(zip(u,v,strict=True)) if x!=y]
            assert len(sites)==1
            substitutions[a][b] = substitutions[b][a] = sites[0]
    paths = {}
    for a,leaves in sorted(substitutions.items()):
        u = forms[a]
        pairs = {}
        for b,c in combinations(sorted(leaves),2):
            v,w = forms[b],forms[c]
            i,j = leaves[b],leaves[c]
            if audit:
                changes = sum(x!=y for x,y in zip(v,w,strict=True))
                assert changes in (1,2) or (i==j and changes==0)
                if changes!=2:
                    continue
                target = tuple(y if x==z else z for x,y,z in zip(u,v,w,strict=True))
            else:
                if i==j:
                    continue
                parts = list(u)
                parts[i],parts[j] = v[i],w[j]
                target = tuple(parts)
            pairs[b,c] = target in reverse
        if pairs:
            paths[a] = pairs
    return paths


def observed(rows,paths,audit):
    n,h = 0,0
    total = sum(rows,Counter())
    for a,options in paths.items():
        if not total[a]:
            continue
        if audit:
            for i,row in enumerate(rows):
                if not row[a]:
                    continue
                for left,right in combinations((r for j,r in enumerate(rows) if j!=i),2):
                    for (b,c),closed in options.items():
                        k = row[a]*(left[b]*right[c]+left[c]*right[b])
                        n += k
                        h += k*closed
        else:
            for (b,c),closed in options.items():
                if not total[b] or not total[c]:
                    continue
                k = 0
                for row in rows:
                    if row[a]:
                        k += row[a]*((total[b]-row[b])*(total[c]-row[c])
                                     -sum(r[b]*r[c] for r in rows if r is not row))
                n += k
                h += k*closed
    assert 0<=h<=n
    return n,h


def masses(kernel,paths,audit):
    p,q = kernel['p'],kernel['q']
    iid,linked = [0,0],[0,0]
    if audit:
        denom = lcm(*(z.denominator for z in p.values()))
        p = {w:int(z*denom) for w,z in p.items()}
        qden = lcm(*(z.denominator for z in q.values()))
        q = {k:int(z*qden) for k,z in q.items()}
    for a,options in paths.items():
        for (b,c),closed in options.items():
            x = 2*p[a]*p[b]*p[c]
            y = 2*(q.get((a,b),0)*p[c]+q.get((a,c),0)*p[b])
            iid[0] += x
            iid[1] += x*closed
            linked[0] += y
            linked[1] += y*closed
    if audit:
        iid = [F(z,denom**3) for z in iid]
        linked = [F(z,3*denom*qden) for z in linked]
    else:
        linked = [F(z,3) for z in linked]
    assert all(0<=h<=n<=1 for n,h in (iid,linked))
    return iid,linked


def limits(pair,cap):
    (n,h),(m,k) = pair
    if not n:
        return None
    r = h/n
    s = ((1-cap)*h+cap*k)/((1-cap)*n+cap*m) if m else r
    return (floor(r*SCALE),ceil(r*SCALE)),(floor(min(r,s)*SCALE),ceil(max(r,s)*SCALE))


def page_cells(pages,identity,paths,laws,audit,budget):
    result = []
    for p,lines in sorted(pages.items()):
        budget()
        for cell in sorted(set().union(*(set(z) for z in lines.values()))):
            rows = [z[cell] for z in lines.values() if cell in z]
            if len(rows)<3:
                continue
            n,h = observed(rows,paths,audit)
            if not n:
                continue
            t,m,_ = geometry.matching(tuple(r.total() for r in rows),audit)
            assert n<=3*t
            lim = limits(laws[cell],F(m,t))
            result.append(dict(group=identity[p],page=p,cell=list(cell),eligible=n,completed=h,
                               triples=t,capacity=m,limits=lim))
    return result


def summarize(rows):
    n,h = (sum(r[k] for r in rows) for k in ('eligible','completed'))
    groups = defaultdict(list)
    for r in rows:
        groups[r['group']].append(r)
    support = len(groups)>=20 and n>=200 and min(h,n-h)>=25 and all(r['limits'] is not None for r in rows)
    out = dict(eligible=n,completed=h,groups=len(groups),support=support,ledger=rows)
    if not support:
        return out
    rates = {}
    for g,z in groups.items():
        size = sum(r['eligible'] for r in z)
        obs = F(sum(r['completed'] for r in z),size)
        law = tuple(F(sum(r['limits'][i][j]*r['eligible'] for r in z),size*SCALE)
                    for i in range(2) for j in range(2))
        rates[g] = (obs,*law)
    panels = {}
    for omit in (None,*groups):
        rows = [v for g,v in rates.items() if g!=omit]
        x,l,u,a,b = (sum(z)/len(rows) for z in zip(*rows,strict=True))
        def status(low,high):
            return 'EXCESS' if x-high>MARGIN else 'DEFICIT' if low-x>MARGIN else 'OPEN'
        panels[omit or 'FULL'] = dict(observed=float(x),static=[float(l),float(u)],
                                      disjoint=[float(a),float(b)],
                                      static_status=status(l,u),disjoint_status=status(a,b))
    return out|dict(panels=panels)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        out = 'UNASSESSABLE_ALIGNMENT'
        return dict(outcome=out,decision=dict(status=out),views={},alignment=lineage,source_policy_counts=policy)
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
            for m,forms,graph in zip(MODES,({w:tuple(w) for w in stock},atoms),(eva,sta),strict=True):
                paths = distinct_paths(forms,graph,audit)
                laws,certs = {},{}
                for cell,q in sorted(p.items()):
                    budget()
                    k = outer.fixed.kernel(q,graph,audit)
                    laws[cell] = masses(k,paths,audit)
                    certs[str(cell)] = k['sha']
                cells[v][m].extend(page_cells(pages,identity,paths,laws,audit,budget))
                kernels[str(held)][v][m] = certs
        checkpoint(dict(fold=held,known_types=len(stock)))
    views = {v:{m:summarize(z) for m,z in q.items()} for v,q in cells.items()}
    for m in MODES:
        assert len({(z[m]['eligible'],z[m]['completed']) for z in views.values()})==1
    out = 'UNASSESSABLE_DISTINCT_SITE_COMPLETION'
    obstruction = {}
    panels = [r for z in views.values() for r in z.values()]
    if all(r['support'] for r in panels):
        for law in ('static','disjoint'):
            status = {p[law+'_status'] for r in panels for p in r['panels'].values()}
            obstruction[law] = next(iter(status)) if len(status)==1 else 'MIXED'
        out = ('ROBUST_DISTINCT_SITE_OBSTRUCTION' if
               set(obstruction.values())&{'EXCESS','DEFICIT'} else 'COMPLETION_CAPACITY_UNRESOLVED')
    return dict(outcome=out,decision=dict(status=out,obstruction=obstruction),views=views,
                kernels=kernels,source_policy_counts=policy,
                alignment=dict(lines=lineage['lines'],agreed_roles=len(identities)))


def qualify():
    words = ('aa','ab','ba','bb','ac')
    forms = {w:tuple(w) for w in words}
    graph = edits.model.edges({w:w for w in words})
    a,b = [distinct_paths(forms,graph,q) for q in (False,True)]
    assert a==b and a['aa']=={('ab','ba'):True,('ac','ba'):False}
    rows = [Counter(aa=2),Counter(ab=1,ac=3),Counter(ba=1)]
    assert observed(rows,a,False)==observed(rows,a,True)==(8,2)
    k = outer.fixed.kernel(dict.fromkeys(words,.2),graph,True)
    iid,linked = masses(k,a,False)
    assert (iid,linked)==masses(k,a,True)
    def event(x,y,z):
        c = a.get(x,{}).get(tuple(sorted((y,z))))
        return [int(c is not None),int(c is True)]
    p,q = k['p'],k['q']
    for i in range(2):
        assert iid[i]==sum(p[x]*p[y]*p[z]*event(x,y,z)[i] for x,y,z in product(p,repeat=3))
        assert linked[i]==sum(w*p[z]*(event(x,y,z)[i]+event(y,x,z)[i]+event(z,x,y)[i])/3
                              for (x,y),w in q.items() for z in p)
    example = ((F(1,4),F(1,8)),(F(1,8),F(1,8)))
    assert limits(example,F(1,2))==((500000000,500000000),(500000000,666666667))
    assert limits(example,1)[1]==(500000000,1000000000)
    assert limits((example[0],(0,0)),1)==((500000000,500000000),)*2
    assert limits(((0,0),example[1]),1) is None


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
                 checks=['distinct-site stock classification and cross-line counts',
                         'enumerated joint IID and linked masses','conditional mixture limits',
                         'full invented audit']))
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
