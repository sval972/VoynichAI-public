"""Bound cross-line one-edit recurrence under pure disjoint copying."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1769 as prior

base, page, edits, aligned, encode = prior.base, prior.page, prior.edits, prior.aligned, prior.encode
matched, aligned_scope, bound = prior.matched, prior.aligned_scope, prior.bound
learned, relaxed = prior.learned, prior.relaxed
SOURCE = prior.SOURCE
OUT = 'results/E1775'
REG = 'data/metadata/E1775_registration.json'
PROTOCOL = 'experiments/E1775_CROSS_LINE_ONE_EDIT_COPY_BOUND_PROTOCOL.md'
CODE = 'tools/E1775.py'
PAIR_MARGIN, GUARD = prior.PAIR_MARGIN, prior.GUARD
EDIT_MARGIN = F(5,1000)


def neighbors(edges):
    out = defaultdict(list)
    for a,b in sorted(edges):
        out[a].append(b)
        out[b].append(a)
    return out


def exact_edit_counts(lines, adjacency, audit):
    n,h,_,_ = learned.previous.count_lines(lines,audit)
    if audit:
        totals = sum(lines,Counter())
        e = sum(totals[a]*totals[b]-sum(line[a]*line[b] for line in lines)
                for a,b in combinations(sorted(totals),2) if edits.model.adjacent(a,b))
    else:
        e,seen = 0,Counter()
        for line in lines:
            e += sum(n*sum(seen[v] for v in adjacency.get(w,())) for w,n in line.items())
            seen.update(line)
    assert 0<=h+e<=n
    return n,h,e,relaxed.geometry([r.total() for r in lines])[0]


def moments(law, edges, adjacency, audit):
    p2 = fsum(p*p for p in law.values())
    if audit:
        e = fsum(2*law[a]*law[b] for a,b in sorted(edges) if a in law and b in law)
    else:
        e = fsum(p*fsum(law.get(v,0.) for v in adjacency.get(w,())) for w,p in law.items())
    p2,e = (F(round(q*relaxed.SCALE),relaxed.SCALE) for q in (p2,e))
    assert 0<=e<=1-p2
    return p2,e


def project(rows, sites, stock, laws, graph, audit, budget):
    pages,identity = defaultdict(dict),{}
    for r in rows:
        p,g,l,k,w = (r[x] for x in ('page','group','locus','fold','word'))
        assert identity.setdefault(p,(g,k))==(g,k)
        if (l,r['i']) in sites and w in stock[k]:
            line = pages[p].setdefault(l,defaultdict(Counter))
            line[r['role'],int(bool(r['kind']))][w] += 1
    out = defaultdict(dict)
    for p,lines in sorted(pages.items()):
        budget()
        g,k = identity[p]
        for c in sorted(set().union(*(set(z) for z in lines.values()))):
            x = exact_edit_counts([z[c] for z in lines.values() if c in z],graph[k],audit)
            if x[0]:
                out[g][(p,*c)] = (*x,*laws[k][c])
    return dict(sorted(out.items()))


def group_data(groups):
    out = {}
    for g,cells in groups.items():
        n,h,e = [sum(r[i] for r in cells.values()) for i in range(3)]
        p0,e0 = [sum(r[0]*r[j] for r in cells.values())/n for j in (4,5)]
        conditioned = sum((N-H)*q/(1-p) for N,H,_,_,p,q in cells.values() if p<1)/n
        items = [((1-p)/n,q/n,m) for _,_,_,m,p,q in cells.values() if p<1 and m]
        out[g] = dict(counts=[n,h,e],exact=F(h,n),edit=F(e,n),p0=p0,e0=e0,conditioned=conditioned,items=items)
    return out


def panel(data, guard, audit):
    n = len(data)
    exact,edit,p0,e0,conditioned = [sum(F(r[k]) for r in data)/n for k in ('exact','edit','p0','e0','conditioned')]
    items = [(w/n,c/n,m) for r in data for w,c,m in r['items']]
    cap = sum(w*m for w,_,m in items)
    a = max(F(0),exact-p0-PAIR_MARGIN-guard)
    b = min(cap,exact-p0+PAIR_MARGIN+guard)
    out = dict(observed_exact=str(exact),observed_edit=str(edit),iid_exact=str(p0),iid_edit=str(e0),
               conditional_edit=str(conditioned),conditional_gap=str(edit-conditioned),
               exact_capacity=list(map(str,(p0,p0+cap))))
    if a>b:
        return out | dict(status='EXACT_UNMATCHABLE')
    lo = e0-relaxed.optimize(items,b,True,audit)
    hi = e0-relaxed.optimize(items,a,False,audit)
    assert 0<=lo<=hi<=e0
    gap = max(lo-edit,edit-hi)
    if gap <= EDIT_MARGIN+guard:
        status = 'OPEN'
    else:
        status = 'EXCESS' if edit>hi else 'DEFICIT'
    return out | dict(status=status,edit_range=list(map(str,(lo,hi))),gap=str(gap),
                      matched_exact=list(map(str,(p0+a,p0+b))))


def decision(views):
    if not all(v['support'] for v in views.values()):
        return 'UNASSESSABLE'
    panels = [p for v in views.values() for p in v['panels'].values()]
    statuses = {p['status'] for p in panels}
    if len(statuses)==1 and all(p['stable'] for p in panels):
        return {'OPEN':'COPY_EDIT_CAPACITY_OPEN','EXCESS':'ROBUST_ONE_EDIT_EXCESS',
                'DEFICIT':'ROBUST_ONE_EDIT_DEFICIT','EXACT_UNMATCHABLE':'ROBUST_EXACT_CAPACITY_FAILURE'}[statuses.pop()]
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
            assert not ({r['group'] for r in rs if r['fold']==k}&{r['group'] for r in build})
            fits[v][k],training[v][str(k)] = matched.prior.fit(build,audit,budget)
    stock = {k:set.intersection(*(f[k]['stock'] for f in fits.values())) for k in next(iter(fits.values()))}
    graphs = {k:edits.model.edges({w:w for w in s},audit,budget) for k,s in stock.items()}
    adjacency = {k:neighbors(es) for k,es in graphs.items()}
    views,signatures = {},[]
    for v,rs in rows.items():
        laws = {}
        for k,f in fits[v].items():
            probs = learned.marginal(f,stock[k],audit)
            laws[k] = {c:moments(p,graphs[k],adjacency[k],audit) for c,p in probs.items()}
        groups = project(rs,sites[v],stock,laws,adjacency,audit,budget)
        signatures.append({g:{k:z[:4] for k,z in r.items()} for g,r in groups.items()})
        data = group_data(groups)
        n,h,e = [sum(r['counts'][j] for r in data.values()) for j in range(3)]
        support = len(data)>=20 and n>=10000 and h>=100 and e>=100
        panels = {}
        if support:
            for omit in (None,*data):
                budget()
                subset = [r for g,r in data.items() if g!=omit]
                a,b,c = [panel(subset,guard,audit) for guard in (-GUARD,F(0),GUARD)]
                panels[omit or 'FULL'] = b | dict(stable=a['status']==b['status']==c['status'])
        ledger = {g:[[list(k),[str(x) for x in z]] for k,z in r.items()] for g,r in groups.items()}
        views[v] = dict(support=support,counts=[n,h,e],groups=len(data),panels=panels,ledger=ledger,training=training[v])
        checkpoint(dict(view=v,support=support,groups=len(data),panels=len(panels)))
    assert signatures[0]==signatures[1]
    result = decision(views)
    graph_hashes = {str(k):dict(edges=len(z),sha=sha256(encode(sorted(z))).hexdigest()) for k,z in graphs.items()}
    return dict(outcome=result,decision=dict(status=result),views=views,graphs=graph_hashes,
                alignment=dict(lines=lineage['lines'],agreed_roles=len(identities)),source_policy_counts=policy)


def qualify():
    rows = [Counter(a=2,b=1),Counter(ab=1,ac=2),Counter(a=1,c=2)]
    stock = set().union(*(set(r) for r in rows))
    graph = edits.model.edges({w:w for w in stock},False)
    assert graph==edits.model.edges({w:w for w in stock},True)
    lists = [list(r.elements()) for r in rows]
    opportunities = [(a,b) for x,y in combinations(lists,2) for a in x for b in y]
    equal = sum(a==b for a,b in opportunities)
    near = sum(a!=b and edits.model.adjacent(a,b) for a,b in opportunities)
    p = dict.fromkeys(stock,1/len(stock))
    for audit in (False,True):
        assert exact_edit_counts(rows,neighbors(graph),audit)==(len(opportunities),equal,near,4)
        a,b = moments(p,graph,neighbors(graph),audit)
        assert a==F(1,5) and b==F(2*len(graph),25)
        z = [dict(exact=F(1,5),edit=F(3,100),p0=F(1,10),e0=F(4,100),conditioned=F(4,100),
                  items=[(F(1,10),F(2,100),2)])]
        q = panel(z,F(0),audit)
        assert list(map(F,q['edit_range']))==[F(49,2500),F(51,2500)] and q['status']=='EXCESS'
        assert panel([z[0] | {'edit':F(1,100)}],F(0),audit)['status']=='DEFICIT'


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
        checks=['distinct one-edit graph and direct cross-line event counts','exact positive and negative bound fixtures','hard link-cap geometry','full invented aligned edit and dual audit']))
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
