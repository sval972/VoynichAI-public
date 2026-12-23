"""Certify rate capacity of a shared spelling family with two variable sites."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from math import ceil, floor
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np
import scipy
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1800 as one

geometry,outer = one.geometry,one.outer
base,page,edits,aligned,encode = one.base,one.page,one.edits,one.aligned,one.encode
matched,bound,units = one.matched,one.bound,one.units
SOURCE,RUNTIME,SCALE = one.SOURCE,one.RUNTIME,one.SCALE
OUT = 'results/E1815'
REG = 'data/metadata/E1815_registration.json'
PROTOCOL = 'experiments/E1815_TWO_SITE_SCAFFOLD_CAPACITY_PROTOCOL.md'
CODE = 'tools/E1815.py'
TICKS = 10**6


def indexed_rectangles(forms,budget):
    buckets = defaultdict(lambda:defaultdict(dict))
    for w,z in sorted(forms.items()):
        for i,j in combinations(range(len(z)),2):
            buckets[i,j,z[:i]+z[i+1:j]+z[j+1:]][z[i]][z[j]] = w
    rects = set()
    for k,z in enumerate(buckets.values()):
        if k%128==0:
            budget()
        for a,b in combinations(sorted(z),2):
            for c,d in combinations(sorted(z[a].keys()&z[b].keys()),2):
                rects.add(tuple(sorted((z[a][c],z[a][d],z[b][c],z[b][d]))))
    return sorted(rects)


def reference_rectangles(forms,graph,budget):
    reverse = {z:w for w,z in forms.items()}
    assert len(reverse)==len(forms)
    moves = defaultdict(dict)
    for a,b in sorted(graph):
        u,v = forms[a],forms[b]
        if len(u)==len(v):
            i, = [i for i,(x,y) in enumerate(zip(u,v,strict=True)) if x!=y]
            moves[a][b] = i
            moves[b][a] = i
    rects = set()
    for w,adj in sorted(moves.items()):
        budget()
        for a,b in combinations(sorted(adj),2):
            i,j = adj[a],adj[b]
            if i==j:
                continue
            z = list(forms[w])
            z[i],z[j] = forms[a][i],forms[b][j]
            end = reverse.get(tuple(z))
            if end is not None:
                rectangle = tuple(sorted((w,a,b,end)))
                assert len(set(rectangle))==4
                rects.add(rectangle)
    return sorted(rects)


def pack(weights,rects,audit,budget):
    total = sum(weights.values())
    active = {w for z in rects for w in z}
    if not active:
        return F(0),F(0),dict(solver='EMPTY',allocation=[],prices=[])
    words = sorted(active)
    index = {w:i for i,w in enumerate(words)}
    rows = [index[w] for z in rects for w in z]
    cols = np.repeat(np.arange(len(rects)),4)
    matrix = coo_matrix((np.ones(len(rows)),(rows,cols)),shape=(len(words),len(rects))).tocsc()
    budget()
    fit = linprog(-np.ones(len(rects)),A_ub=matrix,b_ub=[weights[w] for w in words],
                  bounds=(0,None),method='highs-ds',options={'time_limit':2.,'maxiter':3000})
    budget()
    if fit.success:
        proposal = [max(0,floor(float(x)*TICKS)) for x in fit.x]
        prices = {w:max(0,ceil(-float(x)*SCALE)) for w,x in zip(words,fit.ineqlin.marginals,strict=True)}
        for z in rects:
            missing = SCALE-sum(prices[w] for w in z)
            if missing>0:
                prices[z[0]] += missing
        uniform = sum(weights[w] for w in words)*SCALE//4
        if sum(weights[w]*p for w,p in prices.items())>uniform:
            prices = dict.fromkeys(words,SCALE//4)
    else:
        proposal = [min(weights[w] for w in z)*TICKS for z in rects]
        prices = dict.fromkeys(words,SCALE//4)
    remaining = {w:weights[w]*TICKS for w in words}
    allocation = []
    for i,(z,a) in enumerate(zip(rects,proposal,strict=True)):
        take = min(a,*[remaining[w] for w in z])
        if take:
            allocation.append([i,take])
            for w in z:
                remaining[w] -= take
    if audit:
        consumed = Counter()
        for i,x in allocation:
            for w in rects[i]:
                consumed[w] += x
        assert all(consumed[w]+remaining[w]==weights[w]*TICKS for w in words)
    assert min(remaining.values())>=0 and all(sum(prices[w] for w in z)>=SCALE for z in rects)
    lower = F(4*sum(a for _,a in allocation),total*TICKS)
    upper = F(4*sum(weights[w]*x for w,x in prices.items()),total*SCALE)
    assert 0<=lower<=upper<=1
    receipt = dict(solver=int(fit.status),allocation=allocation,
                   prices=[[edits.word_hash(w),x] for w,x in prices.items() if x])
    return lower,upper,receipt


def vertices(law,rects,adjacency,audit,budget):
    weights = {w:max(1,round(x*outer.fixed.relaxed.SCALE)) for w,x in law.items()}
    total = sum(weights.values())
    p = {w:F(x,total) for w,x in weights.items()}
    avail = [z for z in rects if all(w in weights for w in z)]
    d = {w:sum(p.get(v,0) for v in adjacency.get(w,())) for w in p}
    iid = (sum(x*x for x in p.values()),sum(p[w]*d[w] for w in p),sum(p[w]*d[w]**2 for w in p))
    lower,upper,receipt = pack(weights,avail,audit,budget)
    def law_at(m):
        return (iid,(F(1),F(0),F(0)),(1-3*m/4,m/2,m/4))
    return (outer.quantize(law_at(lower)),outer.quantize(law_at(upper))),receipt|dict(
        mass=[str(lower),str(upper)],rectangles=len(avail),
        rectangle_sha=sha256(encode(avail)).hexdigest(),weight_sha=sha256(encode(sorted(weights.items()))).hexdigest())


def fit_laws(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    group_folds = {}
    for rs in rows.values():
        for r in rs:
            assert group_folds.setdefault(r['group'],r['fold'])==r['fold']
    rates,fit_receipts = {},{}
    for k in sorted(set(group_folds.values())):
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
                rects = reference_rectangles(forms,graph,budget) if audit else indexed_rectangles(forms,budget)
                adjacency = units.prior.neighbors(graph)
                rates[k][v][m],fit_receipts[str(k)][v][m] = {},[]
                for c,law in sorted(p.items()):
                    budget()
                    rates[k][v][m][c],receipt = vertices(law,rects,adjacency,audit,budget)
                    fit_receipts[str(k)][v][m].append(dict(cell=list(c),**receipt))
        checkpoint(dict(fold=k,known_types=len(stock)))
    return rates,group_folds,fit_receipts,policy


def panel(rows,audit):
    low = [r|dict(law=r['vertices'][0]) for r in rows]
    high = [r|dict(law=r['vertices'][1]) for r in rows]
    weights,actual = outer.weighted(low)
    joint = geometry.primal(low,weights,actual,3)
    out = dict(actual=list(map(str,actual)),joint_witness=joint)
    if joint is not None:
        return out|dict(status='CONSTRUCTIBLE')
    separator = geometry.separate(high,weights,actual,2,audit)
    if separator is not None:
        return out|dict(status='PAIR_OBSTRUCTION',separator=separator)
    separator = geometry.separate(high,weights,actual,3,audit)
    if separator is not None:
        pair = geometry.primal(low,weights,actual,2)
        return out|dict(status='DOUBLE_EDIT_OBSTRUCTION' if pair is not None else 'JOINT_OBSTRUCTION',
                        separator=separator,pair_witness=pair)
    return out|dict(status='UNRESOLVED')


def evaluate(raw,record,split,folds,audit,budget,checkpoint,owned):
    laws,group_folds,fit,policy = fit_laws(raw,split,folds,audit,budget,checkpoint,owned)
    if not owned:
        assert record['outcome']=='UNRESOLVED_DOUBLE_EDIT_CAPACITY'
    views = {}
    for v,q in record['views'].items():
        views[v] = {}
        for m,source in q.items():
            rows = []
            for r in source['ledger']:
                law = laws[group_folds[r['group']]][v][m][tuple(r['cell'])]
                assert law[0][0]==law[1][0]==r['law'][0]
                rows.append(r|dict(vertices=law))
            assert source['counts']==[sum(r['counts'][i] for r in rows) for i in range(4)]
            groups = sorted({r['group'] for r in rows})
            assert len(groups)==source['groups']
            comparisons = {}
            if source['support']:
                for g in (None,*groups):
                    budget()
                    comparisons[g or 'FULL'] = panel([r for r in rows if r['group']!=g],audit)
            views[v][m] = dict(counts=source['counts'],groups=len(groups),support=source['support'],
                               panels=comparisons,ledger=rows)
            checkpoint(dict(view=v,mode=m,panels=len(comparisons)))
    statuses = {p['status'] for q in views.values() for z in q.values() for p in z['panels'].values()}
    out = 'UNASSESSABLE_TWO_SITE_CAPACITY'
    if all(z['support'] for q in views.values() for z in q.values()):
        out = 'MIXED_TWO_SITE_CAPACITY'
        if statuses=={'CONSTRUCTIBLE'}:
            out = 'TWO_SITE_ALL_CONSTRUCTIBLE'
        elif statuses and all(s.endswith('_OBSTRUCTION') for s in statuses):
            out = 'TWO_SITE_ALL_OBSTRUCTED'
    return dict(outcome=out,decision=dict(status=out),views=views,fit=fit,source_policy_counts=policy)


def qualify():
    words = ('aa','ab','ba','bb','ca','cb','xx')
    forms = {w:tuple(w) for w in words}
    graph = edits.model.edges({w:w for w in words})
    a = indexed_rectangles(forms,lambda:None)
    b = reference_rectangles(forms,graph,lambda:None)
    assert a==b and len(a)==3
    for audit in (False,True):
        lower,upper,_ = pack(dict.fromkeys(words,1),a,audit,lambda:None)
        assert lower==upper==F(6,7)
        lo,hi,_ = pack(dict.fromkeys(words,1),[],audit,lambda:None)
        assert lo==hi==0
    assert product_bits()==(F(1,4),F(1,2),F(1,4))
    vertices = outer.quantize([(F(1,8),F(1,4),F(1,8)),(1,0,0),product_bits()])
    invented = dict(group='G',counts=[200,100,200,50],vertices=[vertices,vertices])
    assert panel([invented],True)['status']=='CONSTRUCTIBLE'


def product_bits():
    states = tuple((i,j) for i in (0,1) for j in (0,1))
    def near(a,b):
        return sum(x!=y for x,y in zip(a,b,strict=True))==1
    exact = sum(a==b for a in states for b in states)
    edit = sum(near(a,b) for a in states for b in states)
    double = sum(near(a,b) and near(a,c) for a in states for b in states for c in states)
    return F(exact,16),F(edit,16),F(double,64)


def fixture():
    alphabet = aligned.edit.ALPHABET
    codes = '123456789abcdefghijklmnopq'
    for row,split,folds in bound.fixture():
        suffix = ('dalo','dado','delo','dedo')
        i = int(row['locus_id'].rsplit('.',1)[1])%4
        words = [*row['tokens'],*suffix[i:],*suffix[:i]]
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
                journal.write(encode(dict(path=path,sha256=digest,role=role)))
                journal.flush()
                consumed.append(path)
            (path,digest),(archive,h) = sources.items()
            mark(path,digest,'DERIVED_TRAIN_FITTING')
            raw = edits.read_archive(path,digest,True)
            mark(archive,h,'AUTHORED_TRAIN_OBSERVATIONS')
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
    qualify()
    p = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/p,'xb') as f:
        for r,split,folds in fixture():
            f.write(encode(r))
    digest = base.sha(p)
    invented = edits.read_archive(p,digest,True)
    started = time.monotonic()
    def budget():
        assert time.monotonic()-started<180 and page.working_set()<512*1024**2
    record = outer.evaluate(invented,split,folds,False,budget,lambda row:None,True)
    archive = out+'/invented_reference.json.gz'
    base.write(archive,record,True)
    sources = {p:digest,archive:base.sha(archive)}
    for audit in (False,True):
        receipt = run_once(sources,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert len(r['fit'])==5 and len(r['views'])==2
    assert any(z['rectangles'] for f in r['fit'].values() for q in f.values() for m in q.values() for z in m)
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['independent complete product states','fractional packing and exact marginal capacities',
                'full state probabilities','authored observation join and complete invented audit']))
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
