"""Test line allocation of edit neighbors conditional on whole page inventories."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, permutations
from math import comb
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1784 as units

prior = units.prior
base,page,edits,aligned,encode = units.base,units.page,units.edits,units.aligned,units.encode
matched,aligned_scope,bound = units.matched,units.aligned_scope,units.bound
SOURCE = units.SOURCE
OUT = 'results/E1786'
REG = 'data/metadata/E1786_registration.json'
PROTOCOL = 'experiments/E1786_FIXED_INVENTORY_EDIT_ALLOCATION_PROTOCOL.md'
CODE = 'tools/E1786.py'
MODES = units.MODES
MARGIN = F(2,1000)


def moment(sizes,freq,degrees):
    total = sum(sizes)
    if total<2:
        return F(0),F(0)
    all_pairs = comb(total,2)
    n = all_pairs-sum(comb(x,2) for x in sizes)
    a = sum(x*comb(total-x,2) for x in sizes)
    b = comb(n,2)-a
    u = sum(freq[w]*degrees[w] for w in freq)
    assert u%2==0
    u //= 2
    c = sum(freq[w]*comb(degrees[w],2) for w in freq)
    d = comb(u,2)-c
    assert min(a,b,c,d)>=0
    p = F(u,all_pairs)
    variance = n*p*(1-p)
    if a:
        variance += 2*a*(F(c,total*comb(total-1,2))-p*p)
    if b:
        variance += 2*b*(F(d,3*comb(total,4))-p*p)
    assert variance>=0
    return n*p,variance


def evaluate_cell(lines,forms,graphs,adjacency,audit):
    n,h,e,s,shared,_ = units.observed(lines,forms,graphs,audit)
    if not n:
        return {}
    sizes = [r.total() for r in lines]
    freq = sum(lines,Counter())
    within = sum(comb(x,2) for x in sizes)
    exact = moment(sizes,freq,{w:n-1 for w,n in freq.items()})
    result = {}
    for mode,hit,graph,neighbors in zip(MODES,(e,s),graphs,adjacency,strict=True):
        if audit:
            degrees = Counter()
            for a,b in combinations(sorted(freq),2):
                if (a,b) in graph:
                    degrees[a] += freq[b]
                    degrees[b] += freq[a]
        else:
            degrees = {w:sum(freq[v] for v in neighbors.get(w,())) for w in freq}
        near = moment(sizes,freq,degrees)
        result[mode] = dict(counts=(n,within,h,hit,shared),exact=exact,edit=near)
    return result


def project(rows,sites,stock,forms,graphs,adjacency,audit,budget):
    pages,identity = defaultdict(dict),{}
    for r in rows:
        p,g,l,w = (r[k] for k in ('page','group','locus','word'))
        assert identity.setdefault(p,g)==g
        if (l,r['i']) in sites and w in stock:
            z = pages[p].setdefault(l,defaultdict(Counter))
            z[r['role'],int(bool(r['kind']))][w] += 1
    out = {m:defaultdict(dict) for m in MODES}
    for p,lines in sorted(pages.items()):
        budget()
        for c in sorted(set().union(*(set(z) for z in lines.values()))):
            x = evaluate_cell([z[c] for z in lines.values() if c in z],forms,graphs,adjacency,audit)
            for mode,r in x.items():
                out[mode][identity[p]][(p,*c)] = r
    return {m:dict(sorted(z.items())) for m,z in out.items()}


def relation(groups,event,seed,audit):
    k = 3 if event=='edit' else 2
    results = {}
    for g,cells in groups.items():
        n = sum(r['counts'][0] for r in cells)
        h = sum(r['counts'][k] for r in cells)
        mean = sum(r[event][0] for r in cells)
        var = sum(r[event][1] for r in cells)
        results[g] = (F(h,n),mean/n,var/(n*n))
    g = len(results)
    obs,expect = [sum(r[k] for r in results.values())/g for k in (0,1)]
    total_var = sum(r[2] for r in results.values())/(g*g)
    residual = obs-expect
    deletion = [(residual*g-(o-e))/(g-1) for o,e,_ in results.values()]
    tail = min(F(1),total_var/(residual*residual)) if residual else F(1)
    boot = base.reference_bootstrap if audit else base.bootstrap
    interval = boot([dict(group=g,glyphs=1,gain_bits=float(o-e)) for g,(o,e,_) in results.items()],seed)['summary']
    status = 'UNRESOLVED'
    if tail<F(1,100):
        if residual>MARGIN and min(deletion)>0 and interval['low']>1e-10:
            status = 'CROSS_LINE_EXCESS'
        if residual<-MARGIN and max(deletion)<0 and interval['high']<-1e-10:
            status = 'WITHIN_LINE_CONCENTRATION'
    return dict(status=status,observed=str(obs),expected=str(expect),difference=str(residual),
                variance=str(total_var),conditional_tail_bound=str(tail),
                deletion=list(map(str,(min(deletion),max(deletion)))),interval=[interval['low'],interval['high']])


def summarize(groups,seed,audit):
    selected = {g:[r for r in z.values() if r['edit'][1]>0] for g,z in groups.items()}
    active = {g:r for g,r in selected.items() if r}
    def totals(z):
        return [sum(r['counts'][j] for cells in z.values() for r in cells) for j in range(5)]
    counts = totals(active)
    support = len(active)>=20 and counts[0]>=1000 and counts[1]>=100 and counts[3]>=100
    ledger = {g:[[list(k),r['counts'],list(map(str,r['exact'])),list(map(str,r['edit']))] for k,r in z.items()]
              for g,z in groups.items()}
    out = dict(support=support,groups=len(active),active_counts=counts,
               all_counts=totals({g:list(z.values()) for g,z in groups.items()}),ledger=ledger)
    if support:
        out['edit'] = relation(active,'edit',seed,audit)
        out['exact_diagnostic'] = relation(active,'exact',seed+100,audit)
    return out


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_ALIGNMENT',decision=dict(status='UNASSESSABLE_ALIGNMENT'),
                    views={},alignment=lineage,source_policy_counts=policy)
    sites,identities = aligned_scope.match_slots(rows,lineage)
    fold_numbers = sorted({r['fold'] for rs in rows.values() for r in rs})
    groups = {v:{m:{} for m in MODES} for v in rows}
    graphs = {}
    for k in fold_numbers:
        stock = set.intersection(*({r['word'] for r in rs if r['fold']!=k} for rs in rows.values()))
        eva = edits.model.edges({w:w for w in stock},audit,budget)
        graphs[str(k)] = {}
        for v,rs in rows.items():
            forms = units.atomic_map(rs,entries[v],stock,k,audit)
            sta,collisions = units.atomic_edges(forms,audit,budget)
            adjacency = tuple(prior.neighbors(q) for q in (eva,sta))
            out = project([r for r in rs if r['fold']==k],sites[v],stock,forms,(eva,sta),adjacency,audit,budget)
            for m in MODES:
                assert not groups[v][m].keys()&out[m].keys()
                groups[v][m].update(out[m])
            graphs[str(k)][v] = dict(eva=len(eva),sta=len(sta),zero_distance=len(collisions),
                                     eva_sha=sha256(encode(sorted(eva))).hexdigest(),
                                     sta_sha=sha256(encode(sorted(sta))).hexdigest())
        checkpoint(dict(fold=k,inventory_cells=sum(len(z) for q in groups.values() for z in q.values())))
    views = {v:{m:summarize(z,1786000+10*i+j,audit) for j,(m,z) in enumerate(q.items())}
             for i,(v,q) in enumerate(groups.items())}
    panels = [z for q in views.values() for z in q.values()]
    outcome = 'UNASSESSABLE'
    if all(z['support'] for z in panels):
        status = {z['edit']['status'] for z in panels}
        outcome = status.pop() if len(status)==1 else 'UNRESOLVED'
    return dict(outcome=outcome,decision=dict(status=outcome),views=views,graphs=graphs,
                alignment=dict(lines=lineage['lines'],agreed_roles=len(identities)),source_policy_counts=policy)


def qualify():
    units.qualify()
    labels = ['aa','aa','ab','bb','bb']
    for sizes in ([2,2,1],[2,1,1,1],[3,2],[2,1,1]):
        words = labels[:sum(sizes)]
        freq = Counter(words)
        position_lines = [j for j,n in enumerate(sizes) for _ in range(n)]
        opportunities = [(i,j) for i,j in combinations(range(len(words)),2) if position_lines[i]!=position_lines[j]]
        for event in (lambda a,b:a==b,lambda a,b:a!=b and edits.model.adjacent(a,b)):
            degrees = {w:sum(event(w,v) for v in words)-int(event(w,w)) for w in freq}
            values = [sum(event(z[i],z[j]) for i,j in opportunities) for z in permutations(words)]
            mean = F(sum(values),len(values))
            variance = sum((v-mean)**2 for v in values)/len(values)
            assert moment(sizes,freq,degrees)==(mean,variance)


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
    assert all(z['EVA']['all_counts']==z['STA1']['all_counts'] for z in r['views'].values())
    assert len(r['graphs'])==5
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['strict off-fold and held atom joins','exact finite random-allocation first and second moments',
                'exhaustive permutations including degenerate geometry','full invented fixed-inventory audit']))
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
