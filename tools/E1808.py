"""Bound exact-copy residuals over complete recorded line-tail choices."""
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
from tools import E1775 as prior

base,page,edits,aligned,encode = prior.base,prior.page,prior.edits,prior.aligned,prior.encode
matched,bound,learned = prior.matched,prior.bound,prior.learned
SOURCE = prior.SOURCE
OUT = 'results/E1808'
REG = 'data/metadata/E1808_registration.json'
PROTOCOL = 'experiments/E1808_WHOLE_TAIL_WITNESS_CHOICE_PROTOCOL.md'
CODE = 'tools/E1808.py'
MARGIN = prior.EDIT_MARGIN


def common_lines(entries):
    a,b = entries.values()
    pages = defaultdict(lambda:defaultdict(list))
    for l in sorted(a.keys()&b.keys()):
        u,v = a[l],b[l]
        f,g,p = (u[k] for k in ('fold','group','page'))
        assert (f,g,p)==tuple(v[k] for k in ('fold','group','page'))
        pages[f][g,p].append((l,u['tokens'][1:]!=v['tokens'][1:]))
    return pages


def line_inventories(rows,stock):
    out = defaultdict(lambda:defaultdict(Counter))
    for r in rows:
        w = r['word']
        if w in stock:
            out[r['locus']][r['role'],int(bool(r['kind']))][w] += 1
    return out


def pair_counts(left,right,adjacency,audit):
    out = {}
    for c in sorted(left.keys()&right.keys()):
        a,b = left[c],right[c]
        n = a.total()*b.total()
        h,e = 0,0
        if audit:
            for (w,i),(z,j) in product(a.items(),b.items()):
                if w==z:
                    h += i*j
                elif edits.model.adjacent(w,z):
                    e += i*j
        else:
            h = sum(i*b[w] for w,i in a.items())
            e = sum(i*sum(b[z] for z in adjacency.get(w,())) for w,i in a.items())
        assert h+e<=n
        out[c] = (n,h,e)
    return out


def contribution(cells,alpha):
    if any(alpha[c] is None for c in cells):
        return None
    return sum(n for n,_,_ in cells.values()),sum(e+alpha[c]*(h-n) for c,(n,h,e) in cells.items())


def ratio(states,upper,audit):
    assert sum(min(n for n,_ in z) for z in states)>0
    n = sum(z[0][0] for z in states)
    r = sum(z[0][1] for z in states)/n
    operator = max if upper else min
    for step in range(1,65):
        chosen = []
        for z in states:
            if audit:
                q = [(s-r*n,i) for i,(n,s) in enumerate(z)]
                chosen.append(z[operator(q)[1]])
            else:
                chosen.append(operator(z,key=lambda x:x[1]-r*x[0]))
        n = sum(x[0] for x in chosen)
        s = sum(x[1] for x in chosen)
        new = s/n
        if new==r:
            assert sum(operator(s-r*n for n,s in z) for z in states)==0
            return new,step
        assert new>r if upper else new<r
        r = new
    raise RuntimeError('exact ratio exceeded frozen iteration bound')


def group_choices(pages,inventories,adjacency,audit,budget):
    groups = defaultdict(list)
    tails,changed = set(),set()
    for (g,p),lines in sorted(pages.items()):
        budget()
        for l,flag in lines:
            tails.add(l)
            if flag:
                changed.add(l)
        for (a,am),(b,bm) in combinations(lines,2):
            choices = [pair_counts(inventories[i][a],inventories[j][b],adjacency,audit)
                       for i,j in product((0,1),repeat=2)]
            if any(choices):
                groups[g].append((p,a,b,am or bm,choices))
    return groups,len(tails),len(changed)


def group_bound(items,alpha,audit):
    all_states = [[contribution(cells,alpha) for cells in choices] for _,_,_,_,choices in items]
    n_min = sum(min(sum(n for n,_,_ in c.values()) for c in choices) for _,_,_,_,choices in items)
    n_max = sum(max(sum(n for n,_,_ in c.values()) for c in choices) for _,_,_,_,choices in items)
    touched = sum(min(sum(n for n,_,_ in c.values()) for c in choices) for _,_,_,flag,choices in items if flag)
    out = dict(guaranteed=n_min,maximum=n_max,touched=touched,line_pairs=len(items),
               undefined=any(None in z for z in all_states))
    if not n_min or out['undefined']:
        return out
    z = [tuple(sorted(set(q))) for q in all_states]
    z = [[(n,F(s)) for n,s in q] for q in z]
    lo,hi = [ratio(z,k,audit) for k in (False,True)]
    # The extremum's iteration path may differ on tied states. Both certify the same ratio.
    actual = [sum(q[i][1] for q in all_states)/sum(q[i][0] for q in all_states) for i in (0,3)]
    assert all(lo[0]<=x<=hi[0] for x in actual)
    return out|dict(rates=list(map(str,(lo[0],hi[0],*actual))))


def summarize(groups,changed,seed,audit):
    kept = {g:z for g,z in sorted(groups.items()) if 'rates' in z}
    n,t = [sum(z[k] for z in kept.values()) for k in ('guaranteed','touched')]
    support = (len(kept)>=20 and n>=10000 and t>=1000 and changed>=20
               and not any(z['undefined'] for z in groups.values()))
    out = dict(support=support,groups=len(kept),removed=sorted(groups.keys()-kept.keys()),
               guaranteed=n,touched=t,maximum=sum(z['maximum'] for z in kept.values()),ledger=groups)
    if not support:
        return out
    names = ('lower','upper','ZL_witness','IT_witness')
    boot = base.reference_bootstrap if audit else base.bootstrap
    metrics = {}
    for i,k in enumerate(names):
        vals = {g:F(z['rates'][i]) for g,z in kept.items()}
        total = sum(vals.values())
        m = total/len(vals)
        deletion = [(total-x)/(len(vals)-1) for x in vals.values()]
        interval = boot([dict(group=g,glyphs=1,gain_bits=float(x)) for g,x in vals.items()],seed)['summary']
        robust = (min(m,*deletion)>MARGIN and interval['low']>0 if k=='lower' else
                  max(m,*deletion)<-MARGIN and interval['high']<0 if k=='upper' else False)
        metrics[k] = dict(mean=float(m),deletion=[float(min(deletion)),float(max(deletion))],
                          range=[interval['low'],interval['high']],robust=robust)
    return out|dict(metrics=metrics)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    pages = common_lines(entries)
    totals = Counter()
    groups = {v:{} for v in rows}
    receipts = {}
    for held,p in sorted(pages.items()):
        budget()
        fits,test = {},{}
        for v,z in rows.items():
            build = [r for r in z if r['fold']!=held]
            test[v] = [r for r in z if r['fold']==held]
            assert not ({r['group'] for r in build}&{r['group'] for r in test[v]})
            fits[v],_ = matched.prior.fit(build,audit,budget)
        stock = set.intersection(*(f['stock'] for f in fits.values()))
        graph = edits.model.edges({w:w for w in stock},audit,budget)
        neighbors = prior.neighbors(graph)
        choices,n,c = group_choices(p,[line_inventories(z,stock) for z in test.values()],neighbors,audit,budget)
        totals.update(lines=n,changed=c)
        hashes = {}
        for v,f in fits.items():
            alpha = {}
            for k,q in learned.marginal(f,stock,audit).items():
                s,r = prior.moments(q,graph,neighbors,audit)
                alpha[k] = r/(1-s) if s<1 else None
            assert not (groups[v].keys()&choices.keys())
            for g,z in sorted(choices.items()):
                budget()
                groups[v][g] = group_bound(z,alpha,audit)
            hashes[v] = sha256(encode([[list(k),str(x)] for k,x in sorted(alpha.items())])).hexdigest()
        hashes['counts'] = sha256(encode([[g,[[p,a,b,flag,[[[list(k),list(x)] for k,x in z.items()]
                                          for z in q]] for p,a,b,flag,q in cells]]
                                          for g,cells in sorted(choices.items())])).hexdigest()
        receipt = dict(fold=held,lines=n,changed=c,stock=len(stock),groups=len(choices),hashes=hashes)
        receipts[str(held)] = receipt
        checkpoint(receipt)
    views = {v:summarize(z,totals['changed'],1808000+i,audit) for i,(v,z) in enumerate(groups.items())}
    outcome = 'UNASSESSABLE_WHOLE_TAIL_CHOICE'
    if all(z['support'] for z in views.values()):
        outcome = 'WHOLE_TAIL_COPY_CONSTRAINT_OPEN'
        if all(z['metrics']['lower']['robust'] for z in views.values()):
            outcome = 'ROBUST_WHOLE_TAIL_CHOICE_EDIT_EXCESS'
        elif all(z['metrics']['upper']['robust'] for z in views.values()):
            outcome = 'ROBUST_WHOLE_TAIL_CHOICE_EDIT_DEFICIT'
    return dict(outcome=outcome,decision=dict(status=outcome),views=views,folds=receipts,
                scope=dict(totals),source_policy_counts=policy)


def qualify():
    states = [[(2,F(1)),(3,F(1)),(5,F(-1))],[(1,F(0)),(2,F(2))],[(0,F(0)),(4,F(-2))]]
    exact = [sum(s for _,s in q)/sum(n for n,_ in q) for q in product(*states)]
    for audit in (False,True):
        assert ratio(states,False,audit)[0]==min(exact)
        assert ratio(states,True,audit)[0]==max(exact)
    a,b = {('r',0):Counter(aa=2,ba=1)},{('r',0):Counter(aa=1,ab=1,bb=1)}
    links = {'aa':['ab','ba'],'ab':['aa','bb'],'ba':['aa','bb'],'bb':['ab','ba']}
    for audit in (False,True):
        assert pair_counts(a,b,links,audit)=={('r',0):(9,2,4)}
    row = ('p','a','b',True,[{}, {('r',0):(3,1,1)}, {}, {('r',0):(2,1,0)}])
    assert group_bound([row],{('r',0):F(1,3)},False)['guaranteed']==0
    assert group_bound([row],{('r',0):None},True)['undefined']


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
    assert len(r['folds'])==5 and len(r['views'])==2 and r['scope']['lines']>0
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exhaustive variable-denominator extrema','independent line-pair count',
                'degenerate law and zero denominator','full invented audit']))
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
