"""Test shared-center one-edit relatives under a static word law."""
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
sys.path.insert(0, str(ROOT))
from tools import E1793 as prior

base,page,edits,aligned,encode = prior.base,prior.page,prior.edits,prior.aligned,prior.encode
matched,aligned_scope,bound,units = prior.matched,prior.aligned_scope,prior.bound,prior.prior
SOURCE,MODES = prior.SOURCE,prior.MODES
OUT = 'results/E1797'
REG = 'data/metadata/E1797_registration.json'
PROTOCOL = 'experiments/E1797_SHARED_CENTER_EDIT_PROTOCOL.md'
CODE = 'tools/E1797.py'
SCALE = 10**9
PRIOR = 50
MARGIN = F(1,1000)


def add(a,b):
    return tuple(x+y for x,y in zip(a,b,strict=True))


def leaf_moments(sizes,near,audit):
    if audit:
        n,h,w = 0,0,0
        for (a,x),(b,y) in combinations(zip(sizes,near,strict=True),2):
            n += a*b
            h += x*b+a*y
            w += x*y
    else:
        s,t = sum(sizes),sum(near)
        n = (s*s-sum(x*x for x in sizes))//2
        h = s*t-sum(a*b for a,b in zip(sizes,near,strict=True))
        w = (t*t-sum(x*x for x in near))//2
    assert 0<=2*w<=h<=2*n
    return n,h,w


def counts_by_center(inventories,neighbors,audit):
    total = [r.total() for r in inventories]
    types = sorted(set().union(*(r.keys() for r in inventories)))
    out = {}
    for w in types:
        d = [sum(r[u] for u in neighbors.get(w,())) for r in inventories]
        moments = (0,0,0)
        for i,r in enumerate(inventories):
            if r[w]:
                n,h,b = leaf_moments(total[:i]+total[i+1:],d[:i]+d[i+1:],audit)
                moments = add(moments,(r[w]*n,r[w]*h,r[w]*b))
        if moments[0]:
            out[w] = moments
    assert sum(n for n,_,_ in out.values())==3*sum(a*b*c for a,b,c in combinations(total,3))
    return out


def collect(pages,identity,neighbors,audit,budget):
    groups = defaultdict(lambda:defaultdict(lambda:(0,0,0)))
    for p,lines in sorted(pages.items()):
        budget()
        for cell in sorted(set().union(*(set(z) for z in lines.values()))):
            inventories = [z[cell] for z in lines.values() if cell in z]
            if len(inventories)<3:
                continue
            values = counts_by_center(inventories,neighbors,audit)
            for word,count in values.items():
                g = groups[identity[p]]
                key = cell,word
                g[key] = add(g[key],count)
    return {g:dict(z) for g,z in sorted(groups.items())}


def fit(rows):
    all_counts,by_cell = defaultdict(lambda:(0,0,0)),defaultdict(lambda:(0,0,0))
    for z in rows.values():
        for key,count in z.items():
            all_counts[key] = add(all_counts[key],count)
            by_cell[key[0]] = add(by_cell[key[0]],count)
    total = (0,0,0)
    for count in by_cell.values():
        total = add(total,count)
    g0 = F(total[1],2*total[0]) if total[0] else F(0)
    centers = {k:F(h,2*n) for k,(n,h,_) in by_cell.items()}
    rates = {key:round(SCALE*(h+PRIOR*centers[key[0]])/(2*n+PRIOR))
             for key,(n,h,_) in all_counts.items()}
    defaults = {k:round(SCALE*x) for k,x in centers.items()}
    identity = [[list(c),edits.word_hash(w),r] for (c,w),r in sorted(rates.items())]
    assert all(0<=r<=SCALE for r in (*rates.values(),*defaults.values()))
    receipt = dict(groups=len(rows),counts=list(total),types=len(rates),
                   fit_qualified=len(rows)>=20 and total[0]>=10000,
                   pooled_rate=str(g0),cell_rates=[[list(k),x] for k,x in sorted(defaults.items())],
                   rate_sha256=sha256(encode(identity)).hexdigest())
    return (rates,defaults,round(SCALE*g0)),receipt


def centered(counts,g):
    n,h,w = counts
    return w*SCALE*SCALE-h*g*SCALE+n*g*g


def test(rows,fit_result):
    rates,defaults,pooled = fit_result
    result = {}
    for g,contexts in sorted(rows.items()):
        n=h=w=expected=residual=0
        for key,count in sorted(contexts.items()):
            m,z,b = count
            q = rates.get(key,defaults.get(key[0],pooled))
            n += m
            h += z
            w += b
            expected += m*q
            residual += centered(count,q)
        result[g] = (n,h,w,expected,residual)
    return result


def summarize(groups,audit,seed):
    n,h,w = [sum(r[i] for r in groups.values()) for i in range(3)]
    support = len(groups)>=20 and n>=10000 and h>=100 and w>=25
    out = dict(support=support,groups=len(groups),counts=[n,h,w],
               ledger={g:list(r) for g,r in groups.items()})
    if not support:
        return out
    n_groups = len(groups)
    values = {g:F(r,N*SCALE**2) for g,(N,_,_,_,r) in groups.items()}
    point = sum(values.values())/n_groups
    deletions = [(point*n_groups-r)/(n_groups-1) for r in values.values()]
    interval = (base.reference_bootstrap if audit else base.bootstrap)(
        [dict(group=g,glyphs=1,gain_bits=float(x)) for g,x in values.items()],seed)['summary']
    pair_rate = sum(F(H,2*N) for N,H,_,_,_ in groups.values())/n_groups
    wedge_rate = sum(F(W,N) for N,_,W,_,_ in groups.values())/n_groups
    fit_rate = sum(F(E,N*SCALE) for N,_,_,E,_ in groups.values())/n_groups
    return out|dict(pair_rate=str(pair_rate),wedge_rate=str(wedge_rate),fit_rate=str(fit_rate),
                    difference=str(point),deletion=list(map(str,(min(deletions),max(deletions)))),
                    interval=[interval['low'],interval['high']],
                    negative=point<-MARGIN and max(deletions)<0 and interval['high']<-1e-10)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_ALIGNMENT',decision=dict(status='UNASSESSABLE_ALIGNMENT'),
                    views={},source_policy_counts=policy,alignment=lineage)
    sites,identities = aligned_scope.match_slots(rows,lineage)
    output = {v:{m:{} for m in MODES} for v in rows}
    fits = {}
    for k in sorted({r['fold'] for rs in rows.values() for r in rs}):
        budget()
        train = {v:[r for r in rs if r['fold']!=k] for v,rs in rows.items()}
        held = {v:[r for r in rs if r['fold']==k] for v,rs in rows.items()}
        stock = set.intersection(*({r['word'] for r in rs} for rs in train.values()))
        eva = edits.model.edges({w:w for w in stock},audit,budget)
        fits[str(k)] = {}
        for v,rs in rows.items():
            assert not ({r['group'] for r in train[v]}&{r['group'] for r in held[v]})
            forms = units.atomic_map(rs,entries[v],stock,k,audit)
            sta,collisions = units.atomic_edges(forms,audit,budget)
            t = prior.projection(train[v],{(r['locus'],r['i']) for r in train[v]},stock)
            h = prior.projection(held[v],sites[v],stock)
            fits[str(k)][v] = {}
            for m,edges in zip(MODES,(eva,sta),strict=True):
                adjacency = units.prior.neighbors(edges)
                rate,receipt = fit(collect(*t,adjacency,audit,budget))
                tested = test(collect(*h,adjacency,audit,budget),rate)
                assert not tested.keys()&output[v][m].keys()
                output[v][m].update(tested)
                fits[str(k)][v][m] = receipt|dict(edges=len(edges),zero_distance=len(collisions) if m=='STA1' else 0)
        checkpoint(dict(fold=k,stock=len(stock)))
    views = {v:{m:summarize(z,audit,1797000+10*i+j) for j,(m,z) in enumerate(q.items())}
             for i,(v,q) in enumerate(output.items())}
    panels = [r for q in views.values() for r in q.values()]
    for m in MODES:
        assert len({tuple(q[m]['counts']) for q in views.values()})==1
    all_fits = all(r['fit_qualified'] for v in fits.values() for q in v.values() for r in q.values())
    status = 'UNASSESSABLE_SHARED_CENTER'
    if all_fits and all(r['support'] for r in panels):
        status = ('ROBUST_NEGATIVE_EDIT_RELATIVE_PRODUCT' if all(r['negative'] for r in panels)
                  else 'NO_ROBUST_NEGATIVE_EDIT_RELATIVE_PRODUCT')
    return dict(outcome=status,decision=dict(status=status),views=views,fits=fits,source_policy_counts=policy,
                alignment=dict(lines=lineage['lines'],agreed_roles=len(identities)))


def qualify():
    sizes,d = [3,4,2],[2,0,1]
    assert leaf_moments(sizes,d,False)==leaf_moments(sizes,d,True)==(26,19,2)
    rs = [Counter(a=1),Counter(b=1),Counter(a=1),Counter(c=1)]
    links = dict(a=['b'],b=['a','c'],c=['b'])
    x,y = [counts_by_center(rs,links,k) for k in (False,True)]
    assert x==y=={'a':(6,4,0),'b':(3,6,3),'c':(3,2,0)}
    q = SCALE*8//100
    assert centered((10000,1600,64),q)==0
    assert F(centered((10000,1600,0),q),10000*SCALE*SCALE)==F(-64,10000)
    rate,r = fit({'G':{(('INTERIOR',0),'aa'):(10000,1600,64)}})
    assert not r['fit_qualified'] and test({'G':{(('INTERIOR',0),'aa'):(10000,1600,64)}},rate)['G'][-1]==0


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
    z = base.readgz(out+'/producer.json.gz')
    assert len(z['fits'])==5 and len(z['views'])==2
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
                 checks=['fixed triple geometry','independent exact moments','fixed rate fit and exact product',
                         'static and mutually exclusive edits','full invented phase audit']))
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
