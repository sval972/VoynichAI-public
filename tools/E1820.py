"""Test a fixed-marginal static mixture of four-word induced edit paths."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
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
from tools import E1815 as prior

outer = prior.outer
base,page,edits,aligned,encode = prior.base,prior.page,prior.edits,prior.aligned,prior.encode
matched,bound,units = prior.matched,prior.bound,prior.units
RUNTIME,SCALE = prior.RUNTIME,prior.SCALE
ARCHIVE = 'results/E1815/producer.json.gz'
ARCHIVE_SHA = '5f9c04304b2859bf31f4c4d16c607c3d431e8147b3863c1923020e6329f96e4d'
SOURCE = outer.SOURCE|{ARCHIVE:ARCHIVE_SHA}
OUT = 'results/E1820'
REG = 'data/metadata/E1820_registration.json'
PROTOCOL = 'experiments/E1820_CORRELATED_FOUR_FORM_CHAIN_PROTOCOL.md'
CODE = 'tools/E1820.py'
PATH_CAP,PACK_CAP = 100000,6000


def paths(graph,audit,budget):
    links = defaultdict(set)
    for a,b in sorted(graph):
        links[a].add(b)
        links[b].add(a)
    found = set()
    if audit:
        for a,neighbors in sorted(links.items()):
            budget()
            for b in sorted(neighbors):
                for c in sorted(links[b]-neighbors-{a}):
                    for d in sorted(links[c]-neighbors-links[b]-{a,b}):
                        if a<d:
                            found.add(tuple(sorted((a,b,c,d))))
                            if len(found)>PATH_CAP:
                                return None
    else:
        for j,(b,c) in enumerate(sorted(graph)):
            if j%128==0:
                budget()
            left = links[b]-links[c]-{c}
            right = links[c]-links[b]-{b}
            for a,d in product(sorted(left),sorted(right)):
                if a!=d and d not in links[a]:
                    found.add(tuple(sorted((a,b,c,d))))
                    if len(found)>PATH_CAP:
                        return None
    return sorted(found)


def coarse_pack(weights,states,audit,budget):
    active = {w for z in states for w in z}
    total = sum(weights.values())
    left = {w:weights[w] for w in active}
    allocation = []
    for i,z in enumerate(states):
        if i%128==0:
            budget()
        take = min(left[w] for w in z)
        if take:
            allocation.append([i,take])
            for w in z:
                left[w] -= take
    if audit:
        used = Counter()
        for i,take in allocation:
            for w in states[i]:
                used[w] += take
        assert all(used[w]+left[w]==weights[w] for w in active)
    lower = F(4*sum(x for _,x in allocation),total)
    upper = F(sum(weights[w] for w in active),total)
    assert 0<=lower<=upper<=1
    return lower,upper,dict(solver='GREEDY_PATH_COUNT',allocation=allocation)


def masses(law,known,old,audit,budget):
    weights = {w:max(1,round(x*outer.fixed.relaxed.SCALE)) for w,x in law.items()}
    assert sha256(encode(sorted(weights.items()))).hexdigest()==old['weight_sha']
    if known is None:
        lo,hi = F(0),F(1)
        count,digest = None,None
        receipt = dict(solver='ENUMERATION_CAP')
    else:
        eligible = [z for z in known if all(w in weights for w in z)]
        count = len(eligible)
        digest = sha256(encode(eligible)).hexdigest()
        pack = coarse_pack if count>PACK_CAP else prior.pack
        lo,hi,receipt = pack(weights,eligible,audit,budget)
    return lo,hi,receipt|dict(paths=count,path_sha=digest,mass=[str(lo),str(hi)])


def vertices(iid,amount):
    m = amount
    extra = outer.quantize([(1-3*m/4,3*m/8,5*m/32)])[0]
    return [iid,[SCALE,0,0],extra]


def fits(raw,record,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(z,audit,budget) for v,z in entries.items()}
    group_folds = {}
    for rs in rows.values():
        for r in rs:
            assert group_folds.setdefault(r['group'],r['fold'])==r['fold']
    rates,receipts = {},{}
    for k in sorted(set(group_folds.values())):
        budget()
        model = {}
        for v,rs in rows.items():
            build = [r for r in rs if r['fold']!=k]
            assert not ({r['group'] for r in build}&{r['group'] for r in rs if r['fold']==k})
            model[v],_ = matched.prior.fit(build,audit,budget)
        stock = set.intersection(*(f['stock'] for f in model.values()))
        eva = edits.model.edges({w:w for w in stock},audit,budget)
        literal = paths(eva,audit,budget)
        rates[k],receipts[str(k)] = {},{}
        for v,rs in rows.items():
            atoms = units.atomic_map(rs,entries[v],stock,k,audit)
            sta,collisions = units.atomic_edges(atoms,audit,budget)
            assert not collisions
            atom_paths = paths(sta,audit,budget)
            p = units.learned.marginal(model[v],stock,audit)
            rates[k][v],receipts[str(k)][v] = {},{}
            for m,known in zip(outer.MODES,(literal,atom_paths),strict=True):
                old = {tuple(z['cell']):z for z in record['fit'][str(k)][v][m]}
                assert set(old)==set(p)
                rates[k][v][m],receipts[str(k)][v][m] = {},[]
                for c,law in sorted(p.items()):
                    budget()
                    lo,hi,receipt = masses(law,known,old[c],audit,budget)
                    rates[k][v][m][c] = (lo,hi)
                    receipts[str(k)][v][m].append(dict(cell=list(c),**receipt))
        checkpoint(dict(fold=k,known_types=len(stock),literal_paths=None if literal is None else len(literal)))
    return rates,group_folds,receipts,policy


def evaluate(raw,record,split,folds,audit,budget,checkpoint,owned):
    if not owned:
        assert record['outcome']=='MIXED_TWO_SITE_CAPACITY'
    laws,group_folds,fit,policy = fits(raw,record,split,folds,audit,budget,checkpoint,owned)
    views = {}
    for v,q in record['views'].items():
        views[v] = {}
        for m,z in q.items():
            rows = []
            for r in z['ledger']:
                iid = r['law'][0]
                assert iid==r['vertices'][0][0]==r['vertices'][1][0]
                bounds = laws[group_folds[r['group']]][v][m][tuple(r['cell'])]
                rows.append(r|dict(vertices=[vertices(iid,b) for b in bounds]))
            assert z['counts']==[sum(r['counts'][i] for r in rows) for i in range(4)]
            groups = sorted({r['group'] for r in rows})
            assert len(groups)==z['groups']
            panels = {}
            if z['support']:
                for g in (None,*groups):
                    budget()
                    panels[g or 'FULL'] = prior.panel([r for r in rows if r['group']!=g],audit)
            views[v][m] = dict(counts=z['counts'],groups=len(groups),support=z['support'],panels=panels,ledger=rows)
            checkpoint(dict(view=v,mode=m,panels=len(panels)))
    panels = [r for q in views.values() for r in q.values()]
    statuses = {p['status'] for z in panels for p in z['panels'].values()}
    out = 'UNASSESSABLE_CHAIN_CAPACITY'
    if all(z['support'] for z in panels):
        out = 'MIXED_CHAIN_CAPACITY'
        if statuses=={'CONSTRUCTIBLE'}:
            out = 'CHAIN_CAPACITY_CONSTRUCTIBLE_ALL'
        elif statuses and all(s.endswith('_OBSTRUCTION') for s in statuses):
            out = 'CHAIN_CAPACITY_OBSTRUCTED_ALL'
    return dict(outcome=out,decision=dict(status=out),views=views,fit=fit,source_policy_counts=policy)


def qualify(budget):
    chain = {('a','b'),('b','c'),('c','d')}
    cycle = chain|{('a','d')}
    for audit in (False,True):
        assert paths(chain,audit,budget)==[('a','b','c','d')]
        assert not paths(cycle,audit,budget)
        w = dict.fromkeys('abcde',1)
        for packing in (coarse_pack,prior.pack):
            lo,hi,_ = packing(w,[('a','b','c','d')],audit,budget)
            assert lo==hi==F(4,5)
    degree = [sum(w in e for e in chain) for w in 'abcd']
    assert sum(degree)==6 and sum(d*d for d in degree)==10
    assert vertices([0,0,0],F(1))[2]==[SCALE//4,3*SCALE//8,5*SCALE//32]
    graph = set()
    for block in range(20):
        for i in range(64):
            for j in range(6):
                k = i^(1<<j)
                if i<k:
                    graph.add((f'{block:02}.{i:02}',f'{block:02}.{k:02}'))
    a,b = [paths(graph,audit,budget) for audit in (False,True)]
    assert a==b and len(a)==76800
    weights = {w:1 for e in graph for w in e}
    lo,hi,_ = coarse_pack(weights,a,True,budget)
    assert 0<lo<=hi==1


def fixture():
    alphabet = aligned.edit.ALPHABET
    codes = '123456789abcdefghijklmnopq'
    path = ('dalo','delo','dero','dery')
    for row,split,folds in bound.fixture():
        i = int(row['locus_id'].rsplit('.',1)[1])%len(path)
        words = [*row['tokens'],*path[i:],*path[:i]]
        units = [['A'+codes[alphabet.index(c)] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(z)] for z in units]
        yield row|dict(tokens=words,units=units,spans=spans),split,folds


def run_once(sources,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned,sources=sources))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress, (
             ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            def mark(path,digest,role):
                journal.write(encode(dict(path=path,sha256=digest,role=role)));journal.flush()
                consumed.append(path)
            (path,digest),(archive,h) = sources.items()
            mark(path,digest,'DERIVED_TRAIN_FITTING')
            raw = edits.read_archive(path,digest,True)
            mark(archive,h,'AUTHORED_TRAIN_OBSERVATIONS_AND_FIT')
            record = json.loads(edits.archive.read_once(archive,h,cap=16*1024**2))
            result = evaluate(raw,record,split,folds,audit,budget,checkpoint,owned)
        budget()
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    started = time.monotonic()
    def budget():
        assert time.monotonic()-started<180 and page.working_set()<512*1024**2
    qualify(budget)
    p = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/p,'xb') as f:
        for r,split,folds in fixture():
            f.write(encode(r))
    digest = base.sha(p)
    raw = edits.read_archive(p,digest,True)
    observed = outer.evaluate(raw,split,folds,False,budget,lambda row:None,True)
    original = prior.evaluate(raw,observed,split,folds,False,budget,lambda row:None,True)
    ref = out+'/invented_reference.json.gz'
    base.write(ref,original,True)
    sources = {p:digest,ref:base.sha(ref)}
    for audit in (False,True):
        receipt = run_once(sources,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert len(r['fit'])==5 and len(r['views'])==2
    assert any((z['paths'] or 0)>0 for f in r['fit'].values() for q in f.values() for m in q.values() for z in m)
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
         checks=['independent four-form chains and cycle rejection','exact rates and both packing paths',
                 '76,800-state large graph and exact packing replay','full invented observation and fit audit']))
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
    print(json.dumps(run_once(SOURCE,split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
