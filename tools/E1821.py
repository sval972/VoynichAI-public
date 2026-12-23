"""Compare three-line edit balance with exact fixed-inventory width expectations."""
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
from tools import E1797 as prior

base,page,edits,aligned,encode = prior.base,prior.page,prior.edits,prior.aligned,prior.encode
matched,aligned_scope,bound,units = prior.matched,prior.aligned_scope,prior.bound,prior.units
SOURCE,MODES = prior.SOURCE,prior.MODES
OUT = 'results/E1821'
REG = 'data/metadata/E1821_registration.json'
PROTOCOL = 'experiments/E1821_FIXED_WIDTH_TRIPLE_ALLOCATION_PROTOCOL.md'
CODE = 'tools/E1821.py'
MARGIN = F(1,500)


def shape(a,b,c):
    return (a,b,c) if b<=c else (a,c,b)


def geometry(lines,audit):
    out = Counter()
    if audit:
        for i,z in enumerate(lines):
            for left,right in combinations(lines[:i]+lines[i+1:],2):
                for (a,x),(b,y),(c,w) in product(z.items(),left.items(),right.items()):
                    out[shape(a,b,c)] += x*y*w
    else:
        for l,m,r in combinations(lines,3):
            for (a,x),(b,y),(c,w) in product(l.items(),m.items(),r.items()):
                n = x*y*w
                out[shape(a,b,c)] += n
                out[shape(b,a,c)] += n
                out[shape(c,a,b)] += n
    return out


def draw_moments(key,bags,near,audit):
    a,b,c = key
    A,B,C = (bags[k].total() for k in key)
    db,dc = B-(a==b),C-(a==c)
    remaining = dc-(b==c)
    assert min(A,db,dc,remaining)>0
    if audit:
        h,w = F(0),F(0)
        for z,n in bags[a].items():
            x,y = near[z][b],near[z][c]
            mass = F(n,A)
            h += mass*(F(x,db)+F(y,dc))
            w += mass*F(x*(y-(b==c)),db*remaining)
    else:
        k1=k2=k3=0
        for z,n in bags[a].items():
            x,y = near[z][b],near[z][c]
            k1 += n*x
            k2 += n*y
            k3 += n*x*(y-(b==c))
        h = F(k1,A*db)+F(k2,A*dc)
        w = F(k3,A*db*remaining)
    classes = (1-h+w,h-2*w,w)
    assert min(classes)>=0 and sum(classes)==1
    return h,w,sum(x>0 for x in classes)>1


def cell(lines,widths,links,audit):
    width_lines,bags = [],defaultdict(Counter)
    total = sum(lines,Counter())
    for row in lines:
        counts = Counter()
        for w,n in row.items():
            k = widths[w]
            counts[k] += n
            bags[k][w] += n
        width_lines.append(counts)
    near = {}
    for w in total:
        z = Counter()
        for u in links.get(w,()):
            if total[u]:
                z[widths[u]] += total[u]
        near[w] = z
    observed = prior.counts_by_center(lines,links,audit)
    n,h,w = (sum(z[i] for z in observed.values()) for i in range(3))
    freq = geometry(width_lines,audit)
    assert n==freq.total()>0
    H,W,mobile = F(0),F(0),0
    for key,k in sorted(freq.items()):
        e,d,m = draw_moments(key,bags,near,audit)
        H += k*e
        W += k*d
        mobile += k*m
    size = total.total()
    first = sum(total[u]*z.total() for u,z in near.items())
    second = sum(total[u]*z.total()*(z.total()-1) for u,z in near.items())
    width_free = (F(first,size*(size-1)),F(second,size*(size-1)*(size-2)))
    return dict(counts=[n,h,w],mobile=mobile,expected=[str(H),str(W)],
                width_free=[str(x) for x in width_free],shapes=len(freq))


def observations(rows,sites,stock,widths,links,audit,budget):
    pages,identity = prior.prior.projection(rows,sites,stock)
    groups = defaultdict(list)
    for p,lines in sorted(pages.items()):
        budget()
        for c in sorted(set().union(*(z.keys() for z in lines.values()))):
            inventories = [z[c] for z in lines.values() if c in z]
            if len(inventories)<3:
                continue
            q = cell(inventories,widths,links,audit)
            groups[identity[p]].append(dict(page=p,cell=list(c),**q))
    return dict(groups)


def summarize(groups,seed,audit):
    n,h,w = [sum(r['counts'][i] for z in groups.values() for r in z) for i in range(3)]
    mobiles = {g:sum(r['mobile'] for r in z) for g,z in groups.items()}
    support = sum(n>0 for n in mobiles.values())>=20 and sum(mobiles.values())>=10000 and h>=100 and w>=25
    out = dict(support=support,groups=len(groups),mobile_groups=sum(n>0 for n in mobiles.values()),
               mobile=sum(mobiles.values()),counts=[n,h,w],ledger=groups,status='UNASSESSABLE')
    if not support:
        return out
    rows = {}
    for g,z in sorted(groups.items()):
        n,h,w = [sum(r['counts'][i] for r in z) for i in range(3)]
        H,W = [sum(F(r['expected'][i]) for r in z) for i in range(2)]
        loose = [sum(r['counts'][0]*F(r['width_free'][i]) for r in z)/n for i in range(2)]
        rows[g] = (F(h,2*n),F(w,n),H/(2*n),W/n,*loose)
    values = {g:r-2*w-R+2*W for g,(r,w,R,W,*_) in rows.items()}
    total = sum(values.values())
    mean = total/len(values)
    omitted = [(total-x)/(len(values)-1) for x in values.values()]
    bootstrap = base.reference_bootstrap if audit else base.bootstrap
    interval = bootstrap([dict(group=g,glyphs=1,gain_bits=float(x)) for g,x in values.items()],seed)['summary']
    status = 'OPEN'
    if min(mean,*omitted)>MARGIN and interval['low']>0:
        status = 'EXCESS'
    elif max(mean,*omitted)<-MARGIN and interval['high']<0:
        status = 'DEFICIT'
    means = [float(sum(z)/len(rows)) for z in zip(*rows.values(),strict=True)]
    return out|dict(status=status,observed=means[:2],expected=means[2:4],width_free=means[4:],
                    gap=float(mean),range=[interval['low'],interval['high']],
                    deletion=[float(min(omitted)),float(max(omitted))])


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(z,audit,budget) for v,z in entries.items()}
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        out = 'UNASSESSABLE_ALIGNMENT'
        return dict(outcome=out,decision=dict(status=out),views={},alignment=lineage,source_policy_counts=policy)
    sites,identity = aligned_scope.match_slots(rows,lineage)
    groups = {v:{m:{} for m in MODES} for v in rows}
    receipt = {}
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
                got = observations(test[v],sites[v],stock,widths,links,audit,budget)
                assert not (got.keys()&groups[v][m].keys())
                groups[v][m].update(got)
        r = dict(fold=held,stock=len(stock))
        receipt[str(held)] = r
        checkpoint(r)
    views = {v:{m:summarize(z,1821000+2*i+j,audit) for j,(m,z) in enumerate(q.items())}
             for i,(v,q) in enumerate(groups.items())}
    panels = [p for q in views.values() for p in q.values()]
    statuses = {p['status'] for p in panels}
    out = 'UNASSESSABLE_FIXED_WIDTH_TRIPLES'
    if all(p['support'] for p in panels):
        out = 'UNRESOLVED_FIXED_WIDTH_TRIPLES'
        if statuses=={'EXCESS'}:
            out = 'ROBUST_FIXED_WIDTH_TRIPLE_EXCESS'
        elif statuses=={'DEFICIT'}:
            out = 'ROBUST_FIXED_WIDTH_TRIPLE_DEFICIT'
    return dict(outcome=out,decision=dict(status=out),views=views,folds=receipt,
                alignment=dict(lines=lineage['lines'],agreed_roles=len(identity)),source_policy_counts=policy)


def qualify():
    words = ('a','ab','ac','b','bb','abc')
    width = {w:(len(w),len(w)) for w in words}
    links = units.prior.neighbors(edits.model.edges({w:w for w in words}))
    positions = ['a','a','b','ab','ac','bb','abc']
    bags = defaultdict(Counter)
    for w in positions:
        bags[width[w]][w] += 1
    near = {w:Counter(width[x] for x in positions if x in links[w]) for w in words}
    strata = sorted(bags)
    for key in product(strata,repeat=3):
        choices = []
        for a,b,c in product(range(len(positions)),repeat=3):
            if len({a,b,c})<3 or tuple(width[positions[i]] for i in (a,b,c))!=key:
                continue
            w,x,y = (positions[i] for i in (a,b,c))
            choices.append(int(x in links[w])+int(y in links[w]))
        if choices:
            expected = F(sum(choices),len(choices)),F(choices.count(2),len(choices)),len(set(choices))>1
            assert all(draw_moments(key,bags,near,audit)==expected for audit in (False,True))
    lines = [Counter(a=1,ab=1),Counter(a=1,ac=1),Counter(b=1,bb=1,abc=1)]
    assert cell(lines,width,links,False)==cell(lines,width,links,True)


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
    assert len(r['folds'])==5 and len(r['views'])==2
    assert any(p['mobile'] for q in r['views'].values() for p in q.values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact repeated- and distinct-width exhaustive draws','independent three-line width geometry',
                'exact mobility and inventory expectation','full invented audit']))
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
