"""Compare a static one-sign scaffold law at the same three-line targets."""
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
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

outer = geometry.outer
base,page,edits,aligned,encode = geometry.base,geometry.page,geometry.edits,geometry.aligned,geometry.encode
matched,bound,units = geometry.matched,geometry.bound,outer.units
SOURCE,RUNTIME = geometry.SOURCE,geometry.RUNTIME
OUT = 'results/E1800'
REG = 'data/metadata/E1800_registration.json'
PROTOCOL = 'experiments/E1800_STATIC_SCAFFOLD_CAPACITY_PROTOCOL.md'
CODE = 'tools/E1800.py'
SCALE = outer.SCALE
FINE = 10**20


def signatures(form):
    n = len(form)
    return ([(i,form[:i]+form[i+1:]) for i in range(n)]
            +[(i,form) for i in range(n+1)])


def rounded_sum(values):
    floor_sum = sum((x*FINE).__floor__() for x in values)
    lower,upper = F(floor_sum,FINE),F(floor_sum+len(values),FINE)
    a,b = (round(x*SCALE) for x in (lower,upper))
    if a==b:
        return a,False
    exact = sum(values)
    assert lower<=exact<=upper
    return round(exact*SCALE),True


def scaffold(p,forms,audit):
    members = defaultdict(list)
    keys = {}
    for w in sorted(p):
        keys[w] = signatures(forms[w])
        assert len(keys[w])==len(set(keys[w]))
        for key in keys[w]:
            members[key].append(w)
    productive = {k:z for k,z in sorted(members.items()) if len(z)>1}
    n_choices = {w:sum(k in productive for k in z) for w,z in keys.items()}
    single_mass = sum(p[w] for w,n in n_choices.items() if not n)
    total_mass = single_mass
    exact_terms,double_terms = [single_mass],[]
    for words in productive.values():
        if audit:
            assert all(forms[a]!=forms[b] and edits.model.adjacent(forms[a],forms[b])
                       for a,b in combinations(words,2))
        masses = [p[w]/n_choices[w] for w in words]
        mass = sum(masses)
        total_mass += mass
        q = [x/mass for x in masses]
        exact = sum(x*x for x in q)
        double = (sum(x*(1-x)**2 for x in q) if audit else 1-2*exact+sum(x*x*x for x in q))
        assert 0<=double<=1-exact<=1
        exact_terms.append(mass*exact)
        double_terms.append(mass*double)
    assert total_mass==1
    e,ef = rounded_sum(exact_terms)
    w,wf = rounded_sum(double_terms)
    assert 0<=w<=SCALE-e<=SCALE
    return [e,SCALE-e,w],dict(productive_states=len(productive),
                            singleton_mass=str(single_mass),exact_rounding_fallbacks=int(ef)+int(wf))


def components(law,forms,adjacency,audit):
    weights = {w:max(1,round(x*outer.fixed.relaxed.SCALE)) for w,x in law.items()}
    total = sum(weights.values())
    p = {w:F(x,total) for w,x in weights.items()}
    d = {w:sum(p.get(v,0) for v in adjacency.get(w,())) for w in p}
    s,r,w = sum(x*x for x in p.values()),sum(p[u]*d[u] for u in p),sum(p[u]*d[u]**2 for u in p)
    static,receipt = scaffold(p,forms,audit)
    return [outer.quantize([(s,r,w)])[0],[SCALE,0,0],static],receipt


def fit_laws(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    groups = {}
    for rs in rows.values():
        for r in rs:
            g,k = r['group'],r['fold']
            assert groups.setdefault(g,k)==k
    rates,fit_receipts = {},{}
    for k in sorted(set(groups.values())):
        budget()
        fits = {}
        for v,rs in rows.items():
            build = [r for r in rs if r['fold']!=k]
            assert not ({r['group'] for r in build}&{r['group'] for r in rs if r['fold']==k})
            fits[v],_ = matched.prior.fit(build,audit,budget)
        stock = set.intersection(*(f['stock'] for f in fits.values()))
        eva = edits.model.edges({w:w for w in stock},audit,budget)
        rates[k],fit_receipts[str(k)] = {},{}
        for v,rs in rows.items():
            atoms = units.atomic_map(rs,entries[v],stock,k,audit)
            sta,collisions = units.atomic_edges(atoms,audit,budget)
            assert not collisions
            p = units.learned.marginal(fits[v],stock,audit)
            rates[k][v],fit_receipts[str(k)][v] = {},{}
            for m,forms,graph in zip(outer.MODES,({w:tuple(w) for w in stock},atoms),(eva,sta),strict=True):
                adjacency = units.prior.neighbors(graph)
                rates[k][v][m],fit_receipts[str(k)][v][m] = {},[]
                for cell,law in sorted(p.items()):
                    budget()
                    terms,receipt = components(law,forms,adjacency,audit)
                    rates[k][v][m][cell] = terms
                    fit_receipts[str(k)][v][m].append(dict(cell=list(cell),law=terms,**receipt))
        checkpoint(dict(fold=k,known_types=len(stock)))
    return rates,groups,fit_receipts,policy


def summarize(source,laws,folds,view,mode,audit,budget):
    rows = []
    for r in source['ledger']:
        law = laws[folds[r['group']]][view][mode][tuple(r['cell'])]
        assert r['law'][0]==law[0]
        rows.append(r|dict(law=law))
    assert source['counts']==[sum(r['counts'][i] for r in rows) for i in range(4)]
    groups = sorted({r['group'] for r in rows})
    assert len(groups)==source['groups']
    panels = {}
    if source['support']:
        for name in (None,*groups):
            budget()
            panels[name or 'FULL'] = geometry.panel([r for r in rows if r['group']!=name],audit)
    return dict(counts=source['counts'],groups=len(groups),support=source['support'],panels=panels,ledger=rows)


def evaluate(raw,record,split,folds,audit,budget,checkpoint,owned):
    rates,groups,fits,policy = fit_laws(raw,split,folds,audit,budget,checkpoint,owned)
    if not owned:
        assert record['outcome']=='UNRESOLVED_DOUBLE_EDIT_CAPACITY'
    views = {}
    for v,q in record['views'].items():
        views[v] = {}
        for m,z in q.items():
            views[v][m] = summarize(z,rates,groups,v,m,audit,budget)
            checkpoint(dict(view=v,mode=m,panels=len(views[v][m]['panels'])))
    panels = [z for v in views.values() for z in v.values()]
    outcome = 'UNASSESSABLE_STATIC_SCAFFOLD'
    if all(z['support'] for z in panels):
        kinds = {r['status'] for z in panels for r in z['panels'].values()}
        outcome = 'UNRESOLVED_STATIC_SCAFFOLD'
        if len(kinds)==1:
            outcome = {'CONSTRUCTIBLE':'STATIC_SCAFFOLD_CONSTRUCTIBLE',
                       'PAIR_OBSTRUCTION':'ROBUST_STATIC_SCAFFOLD_PAIR_OBSTRUCTION',
                       'DOUBLE_EDIT_OBSTRUCTION':'ROBUST_STATIC_SCAFFOLD_DOUBLE_EDIT_OBSTRUCTION',
                       'UNRESOLVED':outcome,'UNASSESSABLE_PAIR':'UNASSESSABLE_STATIC_SCAFFOLD'}[kinds.pop()]
    return dict(outcome=outcome,decision=dict(status=outcome),views=views,fit=fits,source_policy_counts=policy)


def qualify():
    p = {w:F(1,4) for w in ('a','ab','ac','zzzz')}
    forms = {w:tuple(w) for w in p}
    a,b = [scaffold(p,forms,q) for q in (False,True)]
    assert a==b and a[0]==[SCALE//2,SCALE//2,round(F(SCALE,3))]
    assert a[1]['productive_states']==1 and a[1]['singleton_mass']=='1/4'
    assert rounded_sum([F(1,2*SCALE)])[0]==0
    graph = {'a':['ab','ac'],'ab':['a','ac'],'ac':['a','ab']}
    law,_ = components({w:.25 for w in p},forms,graph,True)
    assert law[0]==[SCALE//4,3*SCALE//8,3*SCALE//16]
    assert law[2]==a[0]
    row = dict(group='toy',counts=[12000,12000,12000,4000],law=law)
    assert geometry.panel([row],False)['status']=='CONSTRUCTIBLE'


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
                progress.write(encode(row));progress.flush()
                assert progress.tell()<4*1024**2
            def mark(path,digest,role):
                journal.write(encode(dict(path=path,sha256=digest,role=role)));journal.flush()
                consumed.append(path)
            (path,h),(archive,digest) = sources.items()
            mark(path,h,'DERIVED_TRAIN_FITTING')
            raw = edits.read_archive(path,h,True)
            mark(archive,digest,'AUTHORED_TRAIN_OBSERVATIONS')
            record = json.loads(edits.archive.read_once(archive,digest,cap=16*1024**2))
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
    qualify()
    p = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/p,'xb') as f:
        for r,split,folds in bound.fixture():
            f.write(encode(r))
    h = base.sha(p)
    invented = edits.read_archive(p,h,True)
    record = outer.evaluate(invented,split,folds,False,lambda:None,lambda row:None,True)
    saved = out+'/invented_reference.json.gz'
    base.write(saved,record,True)
    sources = {p:h,saved:base.sha(saved)}
    for audit in (False,True):
        receipt = run_once(sources,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert len(r['fit'])==5 and len(r['views'])==2
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
               checks=['productive insertion/substitution scaffold','exact p preservation',
                       'rounding certificate','constructive rate control','full invented source and audit']))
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
