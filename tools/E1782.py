"""Bound one-edit rates for maximal equality links between different roles."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1763 as role_copy, E1776 as capacity

prior = capacity.prior
base,page,edits,aligned,encode = prior.base,prior.page,prior.edits,prior.aligned,prior.encode
matched,aligned_scope,bound = prior.matched,prior.aligned_scope,prior.bound
learned,relaxed = prior.learned,prior.relaxed
SOURCE = prior.SOURCE
OUT = 'results/E1782'
REG = 'data/metadata/E1782_registration.json'
PROTOCOL = 'experiments/E1782_CROSS_ROLE_ONE_EDIT_CAPACITY_PROTOCOL.md'
CODE = 'tools/E1782.py'
ROLES = tuple(sorted(bound.earlier.ROLES))
GUARD = capacity.GUARD


def interaction(p,q,adjacency):
    return sum(z*q.get(v,0) for w,z in p.items() for v in adjacency.get(w,()))


def marginal(raw):
    p = {w:max(1,round(x*relaxed.SCALE)) for w,x in raw.items()}
    n = sum(p.values())
    return {w:F(x,n) for w,x in p.items()}


def law_stats(p,q,edges,adjacency,audit):
    words = sorted(p.keys()|q.keys())
    shared = {w:min(p.get(w,0),q.get(w,0)) for w in words}
    overlap = sum(shared.values())
    a,b = [{w:r.get(w,0)-shared[w] for w in words} for r in (p,q)]
    exact = sum(p[w]*q.get(w,0) for w in p)
    def near(x,y):
        if audit:
            return sum(x.get(i,0)*y.get(j,0)+x.get(j,0)*y.get(i,0) for i,j in edges)
        return interaction(x,y,adjacency)
    edit = near(p,q)
    linked = near(a,b)/(1-overlap) if overlap<1 else F(0)
    assert exact<=overlap<=1 and 0<=edit<=1-exact and 0<=linked<=1-overlap
    assert sum(a.values())==sum(b.values())==1-overlap and all(a[w]*b[w]==0 for w in words)
    return exact,edit,overlap,linked


def cross_cap(left,right):
    a,b = sum(left.values()),sum(right.values())
    bottleneck = max((left.get(l,0)+right.get(l,0) for l in left.keys()|right.keys()),default=0)
    return min(a,b,a+b-bottleneck)


def cross_counts(left,right,adjacency,audit):
    lx,rx = [{k:r.total() for k,r in d.items()} for d in (left,right)]
    maximum = cross_cap(lx,rx)
    if audit:
        n,h,e = 0,0,0
        for i,p in left.items():
            for j,q in right.items():
                if i==j:
                    continue
                n += lx[i]*rx[j]
                h += sum(x*q[w] for w,x in p.items())
                e += sum(x*y for a,x in p.items() for b,y in q.items() if a!=b and edits.model.adjacent(a,b))
    else:
        p,q = [sum(d.values(),Counter()) for d in (left,right)]
        shared_lines = left.keys()&right.keys()
        n = p.total()*q.total()-sum(lx[l]*rx[l] for l in shared_lines)
        h = sum(x*q[w] for w,x in p.items())-sum(
            sum(x*right[l][w] for w,x in left[l].items()) for l in shared_lines)
        e = interaction(p,q,adjacency)-sum(interaction(left[l],right[l],adjacency) for l in shared_lines)
    assert 0<=h+e<=n and 0<=maximum<=n
    return n,h,e,maximum


def project(rows,sites,stock,statistics,adjacency,audit,budget):
    pages,identity = defaultdict(lambda:defaultdict(dict)),{}
    for r in rows:
        p,g,l,w = (r[k] for k in ('page','group','locus','word'))
        assert identity.setdefault(p,g)==g
        if (l,r['i']) in sites and w in stock:
            cell = pages[p][r['role'],int(bool(r['kind']))]
            cell.setdefault(l,Counter())[w] += 1
    out = defaultdict(dict)
    for p,z in sorted(pages.items()):
        budget()
        for c in (0,1):
            for a,b in combinations(ROLES,2):
                if (a,c) not in z or (b,c) not in z:
                    continue
                q = cross_counts(z[a,c],z[b,c],adjacency,audit)
                if q[0]:
                    out[identity[p]][(p,c,a,b)] = q,statistics[c,a,b]
    return dict(sorted(out.items()))


def panel(groups,audit,guard):
    n = len(groups)
    observed = [F(0),F(0)]
    baseline = [F(0),F(0)]
    cells = {}
    for rows in groups:
        den = sum(r[0][0] for r in rows.values())
        for key,((pairs,h,e,m),(p0,e0,p1,e1)) in rows.items():
            observed[0] += F(h,den*n)
            observed[1] += F(e,den*n)
            baseline[0] += p0*F(pairs,den*n)
            baseline[1] += e0*F(pairs,den*n)
            x,y = F(m,den*n)*(p1-p0),F(m,den*n)*(e1-e0)
            assert key not in cells and x>=0
            cells[key] = [(F(0),F(0),'EMPTY'),(x,y,'MAXIMAL')]
    q = capacity.band(cells,observed,baseline,audit,guard,False)
    return q | dict(observed=list(map(str,observed)),baseline=list(map(str,baseline)))


def summarize(groups,audit,budget):
    n,h,e = [sum(r[0][i] for rows in groups.values() for r in rows.values()) for i in range(3)]
    support = len(groups)>=20 and n>=10000 and h>=100 and e>=100
    panels = {}
    if support:
        for omit in (None,*groups):
            budget()
            z = [r for g,r in groups.items() if g!=omit]
            a,b,c = [panel(z,audit,guard) for guard in (-GUARD,F(0),GUARD)]
            panels[omit or 'FULL'] = b | dict(stable=a['status']==b['status']==c['status'])
    return dict(support=support,groups=len(groups),counts=[n,h,e],panels=panels)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_ALIGNMENT',decision=dict(status='UNASSESSABLE_ALIGNMENT'),
                    views={},alignment=lineage,source_policy_counts=policy)
    sites,identities = aligned_scope.match_slots(rows,lineage)
    fold_numbers = sorted({r['fold'] for rs in rows.values() for r in rs})
    data,training = {v:{} for v in rows},{}
    for k in fold_numbers:
        fits = {}
        for v,rs in rows.items():
            fitting = [r for r in rs if r['fold']!=k]
            assert not ({r['group'] for r in fitting}&{r['group'] for r in rs if r['fold']==k})
            fits[v],_ = matched.prior.fit(fitting,audit,budget)
        stock = set.intersection(*(q['stock'] for q in fits.values()))
        edges = edits.model.edges({w:w for w in stock},audit,budget)
        adjacency = prior.neighbors(edges)
        training[str(k)] = dict(stock=len(stock),edges=len(edges),graph_sha=sha256(encode(sorted(edges))).hexdigest())
        for v,rs in rows.items():
            p = {c:marginal(q) for c,q in learned.marginal(fits[v],stock,audit).items()}
            statistics = {(c,a,b):law_stats(p[a,c],p[b,c],edges,adjacency,audit)
                          for c in (0,1) for a,b in combinations(ROLES,2)}
            groups = project([r for r in rs if r['fold']==k],sites[v],stock,statistics,adjacency,audit,budget)
            assert not data[v].keys()&groups.keys()
            data[v].update(groups)
        checkpoint(dict(fold=k,graph_edges=len(edges)))
    observed = [{g:{k:r[0] for k,r in rows.items()} for g,rows in groups.items()} for groups in data.values()]
    assert observed[0]==observed[1]
    views = {v:summarize(z,audit,budget) | dict(ledger={g:[[list(k),list(q),list(map(str,m))]
               for k,(q,m) in rs.items()] for g,rs in z.items()}) for v,z in data.items()}
    result = 'UNASSESSABLE'
    if all(z['support'] for z in views.values()):
        panels = [p for z in views.values() for p in z['panels'].values()]
        statuses = {r['status'] for r in panels}
        result = 'UNRESOLVED'
        if len(statuses)==1 and all(r['stable'] for r in panels):
            result = {'OPEN':'MAXIMAL_LINK_CAPACITY_OPEN','EXCESS':'ROBUST_CROSS_ROLE_EDIT_EXCESS',
                      'DEFICIT':'ROBUST_CROSS_ROLE_EDIT_DEFICIT','EXACT_UNMATCHABLE':'ROBUST_EXACT_CAPACITY_FAILURE'}[statuses.pop()]
    return dict(outcome=result,decision=dict(status=result),views=views,training=training,
                alignment=dict(lines=lineage['lines'],agreed_roles=len(identities)),source_policy_counts=policy)


def exhaustive_match(left,right):
    if not left:
        return 0
    a,*rest = left
    candidates = [exhaustive_match(rest,right)]
    for i,b in enumerate(right):
        if a!=b:
            candidates.append(1+exhaustive_match(rest,right[:i]+right[i+1:]))
    return max(candidates)


def qualify():
    capacity.qualify()
    p,q = {'a':F(1,2),'ab':F(1,3),'b':F(1,6)}, {'a':F(1,6),'ab':F(1,3),'b':F(1,2)}
    edges = {('a','ab'),('ab','b'),('a','b')}
    oracle = role_copy.joint(p,q)
    for audit in (False,True):
        x = law_stats(p,q,edges,prior.neighbors(edges),audit)
        assert x==(sum(p[w]*q[w] for w in p),sum(p[a]*q[b] for a in p for b in q if a!=b),
                   sum(oracle[w,w] for w in p),sum(v for (a,b),v in oracle.items() if a!=b))
    for a,b in (([0,0,1],[0,0,2]),([0,0,0],[0,1]),([0,1,2],[1,2,2]),([0],[0])):
        assert cross_cap(Counter(a),Counter(b))==exhaustive_match(a,b)
    left,right = {'l1':Counter(a=1,ab=1),'l2':Counter(b=2)}, {'l1':Counter(b=1),'l3':Counter(ab=3)}
    assert cross_counts(left,right,prior.neighbors(edges),False)==cross_counts(left,right,prior.neighbors(edges),True)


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
    assert len(r['training'])==5
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['maximal coupling versus complete finite oracle','cross-role edit counts and exhaustive matching cap','signed exact hull extrema','full invented cross-role audit']))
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
