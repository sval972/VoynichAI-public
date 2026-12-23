"""Test whether copy-adjusted one-edit recurrence depends on line distance."""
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
from tools import E1766 as distance, E1821 as fixed

base,page,edits,aligned,encode = fixed.base,fixed.page,fixed.edits,fixed.aligned,fixed.encode
matched,aligned_scope,bound,units = fixed.matched,fixed.aligned_scope,fixed.bound,fixed.units
SOURCE,MODES = fixed.SOURCE,fixed.MODES
OUT = 'results/E1824'
REG = 'data/metadata/E1824_registration.json'
PROTOCOL = 'experiments/E1824_COPY_ADJUSTED_LINE_DISTANCE_PROTOCOL.md'
CODE = 'tools/E1824.py'
MARGIN = F(1,200)


def shape(a,b):
    return (a,b) if a<=b else (b,a)


def width_counts(bag,widths):
    sizes = Counter()
    for w,n in bag.items():
        sizes[widths[w]] += n
    return sizes


def counts(left,right,ls,rs,widths,links,audit,distinct=False):
    trials,exact,edit = Counter(),Counter(),Counter()
    if audit:
        for (a,n),(b,m) in product(left.items(),right.items()):
            key = shape(widths[a],widths[b])
            weight = n*(m-int(distinct and a==b))
            trials[key] += weight
            if a==b:
                exact[key] += weight
            elif b in links.get(a,()):
                edit[key] += weight
    else:
        for (a,n),(b,m) in product(ls.items(),rs.items()):
            trials[shape(a,b)] += n*(m-int(distinct and a==b))
        for w in left.keys()&right.keys():
            exact[widths[w],widths[w]] += left[w]*(right[w]-int(distinct))
        for a,n in left.items():
            for b in links.get(a,()):
                if b in right:
                    edit[shape(widths[a],widths[b])] += n*right[b]
    assert all(0<=exact[k]+edit[k]<=v for k,v in trials.items())
    return trials,exact,edit


def measured(lines,ranks,widths,links,audit):
    sizes = {l:width_counts(z,widths) for l,z in lines.items()}
    total = sum(lines.values(),Counter())
    inventory = width_counts(total,widths)
    rn,rx,re = counts(total,total,inventory,inventory,widths,links,audit,distinct=True)
    panels = [[Counter(),Counter(),Counter()] for _ in range(2)]
    ignored = 0
    for l,r in combinations(lines,2):
        d = abs(ranks[l]-ranks[r])
        if d==3:
            ignored += lines[l].total()*lines[r].total()
            continue
        i = int(d>=4)
        for tally,part in zip(panels[i],counts(lines[l],lines[r],sizes[l],sizes[r],widths,links,audit),strict=True):
            tally.update(part)
    (nn,nx,ne),(fn,fx,fe) = panels
    cells = []
    for k in sorted(nn.keys()&fn.keys()&re.keys()):
        if not re[k]:
            continue
        assert rn[k]>rx[k] and min(nn[k],fn[k])>0
        cells.append(dict(width=k,stock=[rn[k],rx[k],re[k]],near=[nn[k],nx[k],ne[k]],far=[fn[k],fx[k],fe[k]]))
    return dict(shapes=cells,all_opps=[nn.total(),fn.total(),ignored])


def observations(rows,sites,stock,widths,links,order,audit,budget):
    pages,identity = fixed.prior.prior.projection(rows,sites,stock)
    groups = defaultdict(list)
    for p,lines in sorted(pages.items()):
        budget()
        if p not in order:
            continue
        ranks = {l:i for i,l in enumerate(order[p])}
        for c in sorted(set().union(*(z.keys() for z in lines.values()))):
            bag = {l:z[c] for l,z in lines.items() if c in z}
            if len(bag)>1:
                groups[identity[p]].append(dict(page=p,cell=c,**measured(bag,ranks,widths,links,audit)))
    return dict(groups)


def row_rates(shapes):
    mass = 0
    rates = [F(0)]*6
    for q in shapes:
        n,x,e = q['stock']
        near,far = q['near'],q['far']
        weight = min(near[0],far[0])
        alpha = F(e,n-x)
        mass += weight
        for i,(n,x,e) in enumerate((near,far)):
            s,r = F(x,n),F(e,n)
            for j,value in enumerate((s,r,r+alpha*s-alpha)):
                rates[3*i+j] += weight*value
    return mass,[x/mass for x in rates] if mass else []


def summarize(groups,seed,audit):
    shapes = {g:[x for q in z for x in q['shapes']] for g,z in groups.items()}
    rows = {g:row_rates(z) for g,z in shapes.items() if z}
    matched_n = sum(n for n,_ in rows.values())
    near,far = [[sum(x[k][i] for z in shapes.values() for x in z) for i in range(3)] for k in ('near','far')]
    totals = [sum(q['all_opps'][i] for z in groups.values() for q in z) for i in range(3)]
    support = len(rows)>=20 and matched_n>=2000 and min(near[2],far[2])>=100
    out = dict(support=support,status='UNASSESSABLE',groups=len(rows),all_groups=len(groups),matched=matched_n,
               near=near,far=far,opportunities=totals,ledger=groups)
    if not support:
        return out
    d = {g:r[2]-r[5] for g,(_,r) in rows.items()}
    n = len(d)
    total = sum(d.values())
    mean = total/n
    deletion = [(total-x)/(n-1) for x in d.values()]
    bootstrap = base.reference_bootstrap if audit else base.bootstrap
    bounds = bootstrap([dict(group=g,glyphs=1,gain_bits=float(x)) for g,x in sorted(d.items())],seed)['summary']
    status = 'OPEN'
    if min(mean,*deletion)>MARGIN and bounds['low']>0:
        status = 'NEAR_EXCESS'
    elif max(mean,*deletion)<-MARGIN and bounds['high']<0:
        status = 'FAR_EXCESS'
    rates = [float(sum(v)/n) for v in zip(*(r for _,r in rows.values()),strict=True)]
    return out|dict(status=status,near_rates=rates[:3],far_rates=rates[3:],gap=float(mean),
                    deletion=[float(min(deletion)),float(max(deletion))],range=[bounds['low'],bounds['high']])


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(z,audit,budget) for v,z in entries.items()}
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        out = 'UNASSESSABLE_ALIGNMENT'
        return dict(outcome=out,decision=dict(status=out),views={},alignment=lineage,source_policy_counts=policy)
    sites,identity = aligned_scope.match_slots(rows,lineage)
    left,right = [distance.page_orders(rs,sites[v]) for v,rs in rows.items()]
    assert set(left)==set(right)
    order = {p:z for p,z in left.items() if z==right[p]}
    order_summary = dict(agreed_pages=len(order),excluded=sorted(left.keys()-order.keys()),sha=sha256(encode(order)).hexdigest())
    groups = {v:{m:{} for m in MODES} for v in rows}
    receipts = {}
    for held in sorted({r['fold'] for z in rows.values() for r in z}):
        budget()
        train = {v:[r for r in z if r['fold']!=held] for v,z in rows.items()}
        test = {v:[r for r in z if r['fold']==held] for v,z in rows.items()}
        for v in rows:
            assert not ({r['group'] for r in train[v]}&{r['group'] for r in test[v]})
        stock = set.intersection(*({r['word'] for r in z} for z in train.values()))
        eva = edits.model.edges({w:w for w in stock},audit,budget)
        for v,rs in rows.items():
            atoms = units.atomic_map(rs,entries[v],stock,held,audit)
            sta,collisions = units.atomic_edges(atoms,audit,budget)
            assert not collisions
            widths = {w:(len(w),len(a)) for w,a in atoms.items()}
            for m,graph in zip(MODES,(eva,sta),strict=True):
                links = units.prior.neighbors(graph)
                z = observations(test[v],sites[v],stock,widths,links,order,audit,budget)
                assert not (z.keys()&groups[v][m].keys())
                groups[v][m].update(z)
        r = dict(fold=held,stock=len(stock))
        receipts[str(held)] = r
        checkpoint(r)
    views = {v:{m:summarize(z,1824000+2*i+j,audit) for j,(m,z) in enumerate(q.items())}
             for i,(v,q) in enumerate(groups.items())}
    statuses = {z['status'] for q in views.values() for z in q.values()}
    out = 'UNRESOLVED_COPY_ADJUSTED_DISTANCE'
    if 'UNASSESSABLE' in statuses:
        out = 'UNASSESSABLE_COPY_ADJUSTED_DISTANCE'
    elif statuses in ({'NEAR_EXCESS'},{'FAR_EXCESS'}):
        out = next(iter(statuses))
    return dict(outcome=out,decision=dict(status=out),views=views,folds=receipts,order=order_summary,
                alignment=dict(lines=lineage['lines'],agreed_roles=len(identity)),source_policy_counts=policy)


def qualify():
    widths = {'aa':(2,2),'ab':(2,2),'zz':(2,2),'a':(1,1)}
    links = {'aa':{'ab','a'},'ab':{'aa'},'a':{'aa'}}
    lines = {i:Counter({w:1}) for i,w in enumerate(('aa','ab','zz','aa'))}
    ranks = dict(enumerate((0,1,2,5)))
    q = measured(lines,ranks,widths,links,False)
    assert q==measured(lines,ranks,widths,links,True)
    assert q['all_opps']==[3,2,1] and len(q['shapes'])==1
    shape_row = q['shapes'][0]
    assert shape_row['stock']==[12,2,4] and shape_row['near']==[3,0,1] and shape_row['far']==[2,1,1]
    weight,rates = row_rates(q['shapes'])
    assert weight==2 and rates[2]-rates[5]==F(-11,30)
    stock = Counter(aa=2,ab=1,a=1)
    size = width_counts(stock,widths)
    key = (1,1),(2,2)
    for audit in (False,True):
        n,x,e = counts(stock,stock,size,size,widths,links,audit,distinct=True)
        assert [z[key] for z in (n,x,e)]==[6,0,4]
        unequal = dict(stock=[n[key],x[key],e[key]],near=[6,0,4],far=[3,0,2])
        assert row_rates([unequal])==(3,[0,F(2,3),0,0,F(2,3),0])
        a,s,r = F(2,5),F(1,6),F(1,3)
        for copy in (F(0),F(1,5),F(1)):
            assert (1-copy)*r+a*((1-copy)*s+copy)-a==0
        neg = shape_row|dict(near=[100,0,10],far=[100,0,50])
        pos = neg|dict(near=neg['far'],far=neg['near'])
        for item,status in ((neg,'FAR_EXCESS'),(pos,'NEAR_EXCESS')):
            g = {f'G{i:02}':[dict(shapes=[item],all_opps=[100,100,0])] for i in range(24)}
            assert summarize(g,1824000,audit)['status']==status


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
    for audit in (False,True):
        receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert len(r['folds'])==5 and len(r['views'])==2 and r['order']['agreed_pages']>0
    assert all(p['matched']>0 for q in r['views'].values() for p in q.values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['same and unequal exact width pair probabilities','distance exclusion and matched weights',
                'copy invariance','opposed full-support directions','full invented audit']))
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
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
