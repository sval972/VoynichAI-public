"""Test one-edit adjacency conditional on exact strict line word inventories."""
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

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1786 as previous

units = previous.units
base,page,edits,aligned,encode = previous.base,previous.page,previous.edits,previous.aligned,previous.encode
matched,bound = previous.matched,previous.bound
SOURCE = previous.SOURCE
OUT = 'results/E1787'
REG = 'data/metadata/E1787_registration.json'
PROTOCOL = 'experiments/E1787_FIXED_LINE_ADJACENT_EDIT_PROTOCOL.md'
CODE = 'tools/E1787.py'
MODES = previous.MODES
DRAWS = 1999
MARGIN = F(5,1000)


def position_edges(indices,audit):
    if audit:
        return [(i,j) for i,j in combinations(range(len(indices)),2) if indices[j]-indices[i]==1]
    return [(i,i+1) for i,(a,b) in enumerate(zip(indices,indices[1:])) if b==a+1]


def moment(n,shared_positions,freq,degrees):
    N = sum(freq.values())
    u2 = sum(freq[w]*degrees[w] for w in freq)
    assert u2%2==0
    u = u2//2
    c = sum(freq[w]*comb(degrees[w],2) for w in freq)
    d = comb(u,2)-c
    disjoint_positions = comb(n,2)-shared_positions
    assert min(c,d,disjoint_positions)>=0
    p = F(u,comb(N,2))
    v = n*p*(1-p)
    if shared_positions:
        v += 2*shared_positions*(F(c,N*comb(N-1,2))-p*p)
    if disjoint_positions:
        v += 2*disjoint_positions*(F(d,3*comb(N,4))-p*p)
    assert v>=0
    return n*p,v


def draw_words(codes,seed):
    random = np.random.Generator(np.random.PCG64(seed))
    return random.permuted(np.broadcast_to(codes,(DRAWS,len(codes))),axis=1)


def draw_counts(arr,matrix,positions,audit):
    if audit:
        out = np.zeros(len(arr),dtype=np.int64)
        for i,j in positions:
            out += matrix[arr[:,i],arr[:,j]]
        return out
    a,b = np.array(positions,dtype=np.int64).T
    return matrix[arr[:,a],arr[:,b]].sum(axis=1,dtype=np.int64)


def evaluate_cell(rows,forms,graphs,key,audit):
    indices = [r['i'] for r in rows]
    assert indices==sorted(set(indices))
    positions = position_edges(indices,audit)
    n = len(positions)
    if not n:
        return {}
    words = [r['word'] for r in rows]
    freq = Counter(words)
    unique = sorted(freq)
    lookup = {w:i for i,w in enumerate(unique)}
    codes = np.array([lookup[w] for w in words],dtype=np.int64)
    degree = Counter(u for edge in positions for u in edge)
    shared = sum(comb(x,2) for x in degree.values())
    h = sum(words[i]==words[j] for i,j in positions)
    exact = moment(n,shared,freq,{w:x-1 for w,x in freq.items()})
    out,arr = {},None
    for mode,graph in zip(MODES,graphs,strict=True):
        matrix = np.zeros((len(unique),len(unique)),dtype=bool)
        degrees = Counter()
        for a,b in combinations(unique,2):
            if audit:
                u,v = (a,b) if mode=='EVA' else (forms[a],forms[b])
                adjacent = u!=v and edits.model.adjacent(u,v)
                assert adjacent==((a,b) in graph)
            else:
                adjacent = (a,b) in graph
            if adjacent:
                matrix[lookup[a],lookup[b]] = matrix[lookup[b],lookup[a]] = True
                degrees[a] += freq[b]
                degrees[b] += freq[a]
        near = moment(n,shared,freq,degrees)
        observed = sum(int(matrix[codes[i],codes[j]]) for i,j in positions)
        simulated = None
        if near[1]>0:
            if arr is None:
                seed = int.from_bytes(sha256(encode(['E1787',*key])).digest()[:16],'big')
                arr = draw_words(codes,seed)
            simulated = draw_counts(arr,matrix,positions,audit)
        out[mode] = dict(counts=[n,h,observed],exact=exact,edit=near,simulated=simulated)
    return out


def project(rows,stock,forms,graphs,view,audit,budget):
    lines,identity = defaultdict(lambda:defaultdict(list)),{}
    for r in rows:
        l = r['locus']
        assert identity.setdefault(l,r['group'])==r['group']
        if r['word'] in stock:
            lines[l][r['role'],int(bool(r['kind']))].append(r)
    groups = {m:defaultdict(list) for m in MODES}
    for l,z in sorted(lines.items()):
        budget()
        for c,rs in sorted(z.items()):
            key = view,l,*c
            result = evaluate_cell(sorted(rs,key=lambda r:r['i']),forms,graphs,key,audit)
            for m,r in result.items():
                groups[m][identity[l]].append(r | dict(line=l,role=c[0],kind=c[1]))
    return {m:dict(sorted(z.items())) for m,z in groups.items()}


def aggregate(groups,audit,seed):
    active = {g:[r for r in z if r['simulated'] is not None] for g,z in groups.items()}
    active = {g:z for g,z in active.items() if z}
    def counts(data):
        return [sum(r['counts'][j] for z in data.values() for r in z) for j in range(3)]
    n,h,e = counts(active)
    support = len(active)>=20 and n>=200 and e>=25
    ledger = {g:[dict(line=r['line'],role=r['role'],kind=r['kind'],counts=r['counts'],
                     exact=list(map(str,r['exact'])),edit=list(map(str,r['edit']))) for r in z] for g,z in groups.items()}
    out = dict(groups=len(active),support=support,active_counts=[n,h,e],all_counts=counts(groups),ledger=ledger)
    if not support:
        return out
    values,exact = {},{}
    simulated = np.zeros(DRAWS,dtype=float)
    group_draws = {}
    for g,z in active.items():
        den = sum(r['counts'][0] for r in z)
        obs = F(sum(r['counts'][2] for r in z),den)
        mean = sum(r['edit'][0] for r in z)/den
        var = sum(r['edit'][1] for r in z)/den**2
        values[g] = (obs,mean,var)
        exact[g] = (F(sum(r['counts'][1] for r in z),den),sum(r['exact'][0] for r in z)/den)
        draws = sum((r['simulated'] for r in z),np.zeros(DRAWS,dtype=np.int64))
        group_draws[g] = sha256(encode(draws.tolist())).hexdigest()
        simulated += draws/den
    size = len(values)
    obs,expected = [sum(r[j] for r in values.values())/size for j in (0,1)]
    variance = sum(r[2] for r in values.values())/size**2
    d = obs-expected
    deletion = [(d*size-(a-b))/(size-1) for a,b,_ in values.values()]
    tail_hits = int(np.count_nonzero(np.abs(simulated/size-float(expected))>=abs(float(d))-1e-12))
    tail = F(1+tail_hits,DRAWS+1)
    boot = base.reference_bootstrap if audit else base.bootstrap
    interval = boot([dict(group=g,glyphs=1,gain_bits=float(a-b)) for g,(a,b,_) in values.items()],seed)['summary']
    status = 'UNRESOLVED'
    if tail<F(1,100):
        if d>MARGIN and min(deletion)>0 and interval['low']>1e-10:
            status = 'ADJACENT_EDIT_EXCESS'
        elif d<-MARGIN and max(deletion)<0 and interval['high']<-1e-10:
            status = 'ADJACENT_EDIT_DEFICIT'
    return out | dict(status=status,observed=str(obs),expected=str(expected),difference=str(d),
                      variance=str(variance),interval=[interval['low'],interval['high']],
                      deletion=list(map(str,(min(deletion),max(deletion)))),tail=str(tail),tail_hits=tail_hits,
                      exact_diagnostic=str(sum(a-b for a,b in exact.values())/size),
                      draw_group_sha=group_draws)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    fold_numbers = sorted({r['fold'] for rs in rows.values() for r in rs})
    groups = {v:{m:{} for m in MODES} for v in rows}
    identities = {}
    for k in fold_numbers:
        stock = set.intersection(*({r['word'] for r in rs if r['fold']!=k} for rs in rows.values()))
        eva = edits.model.edges({w:w for w in stock},audit,budget)
        identities[str(k)] = {}
        for v,rs in rows.items():
            forms = units.atomic_map(rs,entries[v],stock,k,audit)
            sta,collisions = units.atomic_edges(forms,audit,budget)
            out = project([r for r in rs if r['fold']==k],stock,forms,(eva,sta),v,audit,budget)
            for m in MODES:
                assert not groups[v][m].keys()&out[m].keys()
                groups[v][m].update(out[m])
            identities[str(k)][v] = dict(eva=len(eva),sta=len(sta),zero_distance=len(collisions),
                                         sha=sha256(encode([sorted(eva),sorted(sta)])).hexdigest())
        checkpoint(dict(fold=k,known_types=len(stock)))
    views = {v:{m:aggregate(z,audit,1787000+10*i+j) for j,(m,z) in enumerate(q.items())}
             for i,(v,q) in enumerate(groups.items())}
    panels = [z for q in views.values() for z in q.values()]
    outcome = 'UNASSESSABLE'
    if all(z['support'] for z in panels):
        statuses = {z['status'] for z in panels}
        outcome = statuses.pop() if len(statuses)==1 else 'UNRESOLVED'
    return dict(outcome=outcome,decision=dict(status=outcome),views=views,graphs=identities,
                draw_identity=dict(generator='PCG64',numpy=np.__version__,draws=DRAWS),source_policy_counts=policy)


def qualify():
    previous.qualify()
    indices = [1,2,4,5,6]
    pos = [(0,1),(2,3),(3,4)]
    assert position_edges(indices,False)==position_edges(indices,True)==pos
    words = ['aa','aa','ab','bb','bb']
    freq = Counter(words)
    event = lambda a,b:a!=b and edits.model.adjacent(a,b)
    d = {w:sum(event(w,v) for v in words) for w in freq}
    values = [sum(event(w[i],w[j]) for i,j in pos) for w in permutations(words)]
    mean = F(sum(values),len(values))
    var = sum((n-mean)**2 for n in values)/len(values)
    assert moment(3,1,freq,d)==(mean,var)
    codes = np.array([0,0,1,2,2])
    matrix = np.array([[False,True,False],[True,False,True],[False,True,False]])
    arr = draw_words(codes,1787)
    assert np.all(np.sort(arr,axis=1)==codes)
    assert np.array_equal(draw_counts(arr,matrix,pos,False),draw_counts(arr,matrix,pos,True))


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
        checks=['strict off-fold and held atom joins','consecutive original indices and gaps','exact adjacency variance with uniform draw oracle','full invented line-order audit']))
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
