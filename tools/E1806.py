"""Test held signed products of actual one-edit spelling pairs."""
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

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1793 as prior

base,page,edits,aligned,encode = prior.base,prior.page,prior.edits,prior.aligned,prior.encode
matched,aligned_scope,bound,units = prior.matched,prior.aligned_scope,prior.bound,prior.prior
SOURCE = prior.SOURCE
OUT = 'results/E1806'
REG = 'data/metadata/E1806_registration.json'
PROTOCOL = 'experiments/E1806_WORD_EDGE_ALTERNATION_PROTOCOL.md'
CODE = 'tools/E1806.py'
MARGIN = F(1,1000)


def cell_counts(rows,graph,neighbors,audit):
    sizes = [r.total() for r in rows]
    n = sum(x*y for x,y in combinations(sizes,2))
    exact,opposite = Counter(),Counter()
    if audit:
        for left,right in combinations(rows,2):
            for (a,i),(b,j) in product(left.items(),right.items()):
                if a==b:
                    exact[a] += i*j
                elif (key:=tuple(sorted((a,b)))) in graph:
                    opposite[key] += i*j
    else:
        bag = sum(rows,Counter())
        for a,m in bag.items():
            count = (m*m-sum(r[a]**2 for r in rows))//2
            if count:
                exact[a] = count
            for b in neighbors.get(a,()):
                if b in bag:
                    count = m*bag[b]-sum(r[a]*r[b] for r in rows)
                    if count:
                        opposite[a,b] = count
    assert exact.total()+opposite.total()<=n
    return n,exact,opposite


def count_groups(rows,sites,stock,graph,audit,budget):
    pages,identity = prior.projection(rows,sites,stock)
    neighbors = defaultdict(list)
    for a,b in sorted(graph):
        neighbors[a].append(b)
    groups = {}
    for p,lines in sorted(pages.items()):
        budget()
        for c in sorted(set().union(*(z.keys() for z in lines.values()))):
            rs = [z[c] for z in lines.values() if c in z]
            if len(rs)<2:
                continue
            n,e,o = cell_counts(rs,graph,neighbors,audit)
            g = identity[p]
            n0,e0,o0 = groups.setdefault(g,(0,Counter(),Counter()))
            e0.update(e)
            o0.update(o)
            groups[g] = n0+n,e0,o0
    return dict(sorted(groups.items()))


def select(groups):
    keys = set().union(*(o.keys() for _,_,o in groups.values()))
    candidates = []
    for a,b in sorted(keys):
        counts = [(e[a]+e[b],o[a,b]) for _,e,o in groups.values()]
        g = sum(i+j>0 for i,j in counts)
        h,m = (sum(z) for z in zip(*counts,strict=True))
        if g>=3 and h+m>=12:
            score = F(m-h,m+h+12)
            candidates.append((-score,a,b,h,m,g))
    used = set()
    result = {}
    for score,a,b,h,m,g in sorted(candidates):
        if a not in used and b not in used:
            used.update((a,b))
            result[a,b] = [h,m,g,str(-score)]
            if len(result)==24:
                break
    return result


def score(groups,chosen):
    return {g:[n,sum(e[a]+e[b] for a,b in chosen),sum(o[a,b] for a,b in chosen)]
            for g,(n,e,o) in groups.items() if n}


def summarize(groups,audit):
    n,h,m = [sum(z) for z in zip(*groups.values(),strict=True)] if groups else (0,0,0)
    active = sum(h0+m0>0 for _,h0,m0 in groups.values())
    support = len(groups)>=20 and n>=10000 and h+m>=300 and m>=50 and active>=20
    out = dict(support=support,groups=len(groups),active_groups=active,counts=[n,h,m],ledger=groups)
    if not support:
        return out
    values = {g:F(h0-m0,n0) for g,(n0,h0,m0) in sorted(groups.items())}
    total = sum(values.values())
    mean = total/len(values)
    delete = [(total-x)/(len(values)-1) for x in values.values()]
    boot = base.reference_bootstrap if audit else base.bootstrap
    interval = boot([dict(group=g,glyphs=1,gain_bits=float(x)) for g,x in values.items()],1806000)['summary']
    negative = max(mean,*delete)<-MARGIN and interval['high']<0
    return out|dict(mean=float(mean),deletion=[float(min(delete)),float(max(delete))],
                    range=interval,negative=negative)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        out = 'UNASSESSABLE_ALIGNMENT'
        return dict(outcome=out,decision=dict(status=out),views={},alignment=lineage,source_policy_counts=policy)
    sites,identities = aligned_scope.match_slots(rows,lineage)
    groups = {}
    receipts = {}
    for held in sorted({r['fold'] for rs in rows.values() for r in rs}):
        budget()
        train = {v:[r for r in rs if r['fold']!=held] for v,rs in rows.items()}
        test = {v:[r for r in rs if r['fold']==held] for v,rs in rows.items()}
        for v in rows:
            assert not ({r['group'] for r in train[v]}&{r['group'] for r in test[v]})
        stock = set.intersection(*({r['word'] for r in rs} for rs in train.values()))
        graph = edits.model.edges({w:w for w in stock},audit,budget)
        original = len(graph)
        for v,rs in rows.items():
            forms = units.atomic_map(rs,entries[v],stock,held,audit)
            edges,_ = units.atomic_edges(forms,audit,budget)
            graph &= edges
        training = [count_groups(z,sites[v],stock,graph,audit,budget) for v,z in train.items()]
        assert training[0]==training[1]
        chosen = select(training[0])
        qualified = len(chosen)>=4
        receipt = dict(qualified=qualified,stock=len(stock),literal_edges=original,shared_edges=len(graph),
                       candidates=[[edits.word_hash(a),edits.word_hash(b),*r] for (a,b),r in chosen.items()])
        receipts[str(held)] = receipt
        if qualified:
            held_rows = [score(count_groups(z,sites[v],stock,set(chosen),audit,budget),chosen) for v,z in test.items()]
            assert held_rows[0]==held_rows[1] and not (groups.keys()&held_rows[0].keys())
            groups.update(held_rows[0])
        checkpoint(dict(fold=held,selected=len(chosen),qualified=qualified))
    view = summarize(groups,audit)
    outcome = 'UNASSESSABLE_EDGE_ALTERNATION'
    if view['support'] and all(r['qualified'] for r in receipts.values()):
        outcome = 'STATIC_EDGE_ALTERNATION_OBSTRUCTION' if view['negative'] else 'STATIC_EDGE_ALTERNATION_OPEN'
    return dict(outcome=outcome,decision=dict(status=outcome),views={'AGREED_EVA_STA1':view},
                fit=receipts,source_policy_counts=policy,
                alignment=dict(lines=lineage['lines'],agreed_roles=len(identities)))


def qualify():
    graph = {('a','b'),('a','c'),('b','d')}
    neighbors = {'a':['b','c'],'b':['d']}
    rs = [Counter(a=2,c=1),Counter(b=1,a=1),Counter(d=1,b=1)]
    got = [cell_counts(rs,graph,neighbors,audit) for audit in (False,True)]
    assert got[0]==got[1]==(16,Counter(a=2,b=1),Counter({('a','b'):5,('a','c'):1,('b','d'):1}))
    invented = {f'G{i}':(200,Counter(a=1,b=1,c=1),Counter({('a','b'):5,('a','c'):5}))
                for i in range(4)}
    assert list(select(invented))==[('a','b')]
    assert select({g:r for g,r in list(invented.items())[:2]})=={}
    signs = dict(a=1,b=-1,c=0)
    for p in (dict(a=F(1,3),b=F(1,3),c=F(1,3)),dict(a=F(1,2),b=0,c=F(1,2))):
        value = sum(p[a]*p[b]*signs[a]*signs[b] for a,b in product(p,repeat=2))
        assert value==(p['a']-p['b'])**2>=0
    assert signs['a']*signs['b']==-1
    data = {f'G{i}':[500,2,25] for i in range(22)}
    assert all(summarize(data,audit)['negative'] for audit in (False,True))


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
    assert len(r['fit'])==5 and 'AGREED_EVA_STA1' in r['views']
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
                 checks=['direct cross-line counts and sparse support','static mixture and forced opposite',
                         'tie ordering and disjoint selection','group decision and full invented audit']))
    print(out+'/qualification.json')


def main():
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
