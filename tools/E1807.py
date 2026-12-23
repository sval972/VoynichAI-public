"""Bound the exact-copy score under recorded alternatives at aligned slots."""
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
OUT = 'results/E1807'
REG = 'data/metadata/E1807_registration.json'
PROTOCOL = 'experiments/E1807_ALIGNED_DISAGREEMENT_COPY_BOUND_PROTOCOL.md'
CODE = 'tools/E1807.py'
MARGIN = prior.EDIT_MARGIN


def aligned_slots(rows,lineage):
    indices = [{(r['locus'],r['i']):r for r in z} for z in rows.values()]
    folded = defaultdict(list)
    excluded = Counter()
    for line in lineage['receipts']:
        l = line['locus']
        for i,j,h,k,_,_ in line['matched']:
            a,b = [z[l,x] for z,x in zip(indices,(i,j),strict=True)]
            assert all(a[x]==b[x] for x in ('page','group','fold'))
            assert edits.word_hash(a['word'])==h and edits.word_hash(b['word'])==k
            if a['role']!=b['role'] or bool(a['kind'])!=bool(b['kind']):
                excluded['discordant_cell'] += 1
                continue
            folded[a['fold']].append((a['page'],a['group'],l,(a['role'],int(bool(a['kind']))),
                                      (a['word'],b['word'])))
        excluded['unmapped'] += sum(map(len,line['unmapped']))
    return folded,excluded


def category(a,b,graph,audit):
    if a==b:
        return 1
    near = edits.model.adjacent(a,b) if audit else tuple(sorted((a,b))) in graph
    return 2 if near else 0


def counts(lines,graph,audit):
    masks = [0]*8
    observed = [[0]*3,[0]*3]
    touched = 0
    if audit:
        cases = ((a,b,1) for x,y in combinations(lines,2) for a,b in product(x,y))
    else:
        cases = ((a,b,i*j) for x,y in combinations(map(Counter,lines),2)
                 for (a,i),(b,j) in product(x.items(),y.items()))
    for a,b,n in cases:
        mask = 0
        for w,v in product(set(a),set(b)):
            mask |= 1<<category(w,v,graph,audit)
        masks[mask] += n
        for i,(w,v) in enumerate(zip(a,b,strict=True)):
            observed[i][category(w,v,graph,audit)] += n
        if a[0]!=a[1] or b[0]!=b[1]:
            touched += n
    n = sum(masks)
    assert sum(observed[0])==sum(observed[1])==n and sum(masks[j] for j in (3,5,6,7))<=touched<=n
    return n,masks,observed,touched


def scores(n,masks,observed,s,r,audit):
    if s==1:
        assert not r
        return None
    alpha = r/(1-s)
    assert 0<=alpha<=1
    if audit:
        values = (F(0),alpha,F(1))
        choices = [[v for j,v in enumerate(values) if i&(1<<j)] for i in range(1,8)]
        low = sum(m*min(z) for m,z in zip(masks[1:],choices,strict=True))
        high = sum(m*max(z) for m,z in zip(masks[1:],choices,strict=True))
    else:
        low = alpha*(masks[2]+masks[6])+masks[4]
        high = alpha*(masks[2]+masks[3])+sum(masks[4:])
    actual = [x[2]+alpha*x[1] for x in observed]
    assert all(low<=x<=high for x in actual)
    return tuple(z-n*alpha for z in (low,high,*actual))


def page_cells(slots,stock,graph,laws,audit,budget):
    pages = defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
    receipt = Counter()
    changed_groups = set()
    for p,g,l,c,words in slots:
        if not all(w in stock for w in words):
            receipt['outside_stock'] += 1
            continue
        pages[g,p][c][l].append(words)
        receipt['eligible_slots'] += 1
        if words[0]!=words[1]:
            receipt['changed_slots'] += 1
            changed_groups.add(g)
    cells = []
    for (g,p),z in sorted(pages.items()):
        budget()
        for c,lines in sorted(z.items()):
            if len(lines)<2:
                continue
            n,m,o,t = counts(list(lines.values()),graph,audit)
            row = dict(group=g,page=p,cell=list(c),pairs=n,masks=m,witness_counts=o,touched=t,laws={})
            for v,law in laws.items():
                s,r = law[c]
                q = scores(n,m,o,s,r,audit)
                row['laws'][v] = dict(iid=[str(s),str(r)],bounds=None if q is None else list(map(str,q)))
            cells.append(row)
    return cells,dict(receipt),changed_groups


def summarize(rows,v,seed,audit,slots,changed_groups):
    groups = defaultdict(list)
    for r in rows:
        groups[r['group']].append(r)
    n,t = [sum(r[k] for r in rows) for k in ('pairs','touched')]
    support = (len(groups)>=20 and n>=10000 and t>=1000 and slots>=40 and changed_groups>=10
               and all(r['laws'][v]['bounds'] is not None for r in rows))
    out = dict(groups=len(groups),pairs=n,touched=t,support=support,
               masks=[sum(r['masks'][i] for r in rows) for i in range(8)])
    if not support:
        return out
    values = {}
    for g,z in sorted(groups.items()):
        count = sum(r['pairs'] for r in z)
        values[g] = [sum(F(r['laws'][v]['bounds'][i]) for r in z)/count for i in range(4)]
    names = ('lower','upper','ZL_witness','IT_witness')
    boot = base.reference_bootstrap if audit else base.bootstrap
    metrics = {}
    for i,k in enumerate(names):
        vals = {g:x[i] for g,x in values.items()}
        total = sum(vals.values())
        m = total/len(vals)
        deletion = [(total-x)/(len(vals)-1) for x in vals.values()]
        interval = boot([dict(group=g,glyphs=1,gain_bits=float(x)) for g,x in vals.items()],seed)['summary']
        robust = (min(m,*deletion)>MARGIN and interval['low']>0 if k=='lower' else
                  max(m,*deletion)<-MARGIN and interval['high']<0 if k=='upper' else False)
        metrics[k] = dict(mean=float(m),deletion=[float(min(deletion)),float(max(deletion))],
                          range=[interval['low'],interval['high']],robust=robust)
    return out|dict(metrics=metrics,ledger={g:list(map(str,x)) for g,x in values.items()})


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        out = 'UNASSESSABLE_ALIGNMENT'
        return dict(outcome=out,decision=dict(status=out),views={},alignment=lineage,source_policy_counts=policy)
    slots,excluded = aligned_slots(rows,lineage)
    ledger,coverage,changed = [],Counter(),set()
    folds_out = {}
    for held in sorted({r['fold'] for z in rows.values() for r in z}):
        budget()
        fits = {}
        for v,z in rows.items():
            training = [r for r in z if r['fold']!=held]
            assert not ({r['group'] for r in training}&{r['group'] for r in z if r['fold']==held})
            fits[v],_ = matched.prior.fit(training,audit,budget)
        stock = set.intersection(*(f['stock'] for f in fits.values()))
        graph = edits.model.edges({w:w for w in stock},audit,budget)
        neighbors = prior.neighbors(graph)
        laws = {v:{c:prior.moments(p,graph,neighbors,audit)
                   for c,p in learned.marginal(f,stock,audit).items()} for v,f in fits.items()}
        cells,info,groups = page_cells(slots[held],stock,graph,laws,audit,budget)
        coverage.update(info)
        changed.update(groups)
        ledger.extend(cells)
        receipt = dict(fold=held,stock=len(stock),cells=len(cells),changed_groups=len(groups),**info)
        folds_out[str(held)] = receipt
        checkpoint(receipt)
    views = {v:summarize(ledger,v,1807000+i,audit,coverage['changed_slots'],len(changed)) for i,v in enumerate(rows)}
    out = 'UNASSESSABLE_WITNESS_BOUND'
    if all(v['support'] for v in views.values()):
        out = 'WITNESS_COPY_CONSTRAINT_OPEN'
        if all(v['metrics']['lower']['robust'] for v in views.values()):
            out = 'ROBUST_RECORDED_WITNESS_EDIT_EXCESS'
        elif all(v['metrics']['upper']['robust'] for v in views.values()):
            out = 'ROBUST_RECORDED_WITNESS_EDIT_DEFICIT'
    return dict(outcome=out,decision=dict(status=out),views=views,source_policy_counts=policy,
                alignment=dict(lines=lineage['lines'],excluded=dict(excluded),**dict(coverage),
                               changed_groups=len(changed)),folds=folds_out,cell_ledger=ledger)


def qualify():
    graph = {('aa','ab'),('aa','ba'),('ab','bb'),('ba','bb')}
    lines = [[('aa','ab'),('bb','bb')],[('ba','ba')],[('aa','bb')]]
    x,y = [counts(lines,graph,audit) for audit in (False,True)]
    assert x==y and x[0]==5 and x[3]==4
    s,r = F(1,4),F(1,2)
    lower,upper,*_ = scores(*x[:3],s,r,False)
    assert scores(*x[:3],s,r,True)==scores(*x[:3],s,r,False)
    assert scores(*x[:3],F(1),F(0),False) is None
    for rate in (F(0),F(1,7),F(1)):
        assert (1-rate)*r+(r/(1-s))*(s+rate*(1-s))-r/(1-s)==0
    coherent = []
    for choices in product((0,1),repeat=4):
        it = iter(choices)
        realized = [[pair[next(it)] for pair in line] for line in lines]
        idx = [category(a,b,graph,True) for l,k in combinations(realized,2) for a,b in product(l,k)]
        val = idx.count(2)+r/(1-s)*(idx.count(1)-len(idx))
        coherent.append(val)
    assert lower<=min(coherent)<=max(coherent)<=upper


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
    assert len(r['folds'])==5 and len(r['views'])==2 and r['alignment']['eligible_slots']>0
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['literal cross-line masks and touched pairs','copy exposure invariant and degenerate law',
                'all coherent tiny realizations bounded','full invented audit']))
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
