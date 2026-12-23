"""Contrast exact group and page inventory expectations on the same line triples."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1821 as fixed

base,page,edits,aligned,encode = fixed.base,fixed.page,fixed.edits,fixed.aligned,fixed.encode
matched,aligned_scope,bound,units = fixed.matched,fixed.aligned_scope,fixed.bound,fixed.units
SOURCE,MODES,MARGIN = fixed.SOURCE,fixed.MODES,fixed.MARGIN
OUT = 'results/E1822'
REG = 'data/metadata/E1822_registration.json'
PROTOCOL = 'experiments/E1822_GROUP_PAGE_INVENTORY_CONTRAST_PROTOCOL.md'
CODE = 'tools/E1822.py'


def group_pool(pages,widths,links):
    bags,by_width = defaultdict(Counter),defaultdict(set)
    for p,lines in pages:
        for w,n in sum(lines,Counter()).items():
            k = widths[w]
            bags[k][w] += n
            by_width[k].add(p)
    shared = {k for k,z in bags.items() if len(z)>=2 and len(by_width[k])>=2}
    all_words = sum(bags.values(),Counter())
    near = {}
    for w in all_words:
        t = Counter()
        for u in links.get(w,()):
            if all_words[u]:
                t[widths[u]] += all_words[u]
        near[w] = t
    return bags,near,shared


def page_rates(lines,widths,links,pool,cache,audit):
    bags,near,shared = pool
    actual = fixed.cell(lines,widths,links,audit)
    shapes = []
    for line in lines:
        counts = Counter()
        for w,n in line.items():
            counts[widths[w]] += n
        shapes.append(counts)
    freq = fixed.geometry(shapes,audit)
    assert freq.total()==actual['counts'][0]
    h,w = F(0),F(0)
    mobile = 0
    for k,n in sorted(freq.items()):
        if k not in cache:
            cache[k] = fixed.draw_moments(k,bags,near,audit)
        e,d,m = cache[k]
        h += n*e
        w += n*d
        if m and any(z in shared for z in k):
            mobile += n
    return dict(counts=actual['counts'],page_expected=actual['expected'],
                group_expected=list(map(str,(h,w))),mobile=mobile)


def observations(rows,sites,stock,widths,links,audit,budget):
    pages,identity = fixed.prior.prior.projection(rows,sites,stock)
    grouped = defaultdict(list)
    for p,lines in sorted(pages.items()):
        for c in sorted(set().union(*(z.keys() for z in lines.values()))):
            inventories = [z[c] for z in lines.values() if c in z]
            grouped[identity[p],c].append((p,inventories))
    groups = defaultdict(list)
    for (g,c),z in sorted(grouped.items()):
        budget()
        if len(z)<2:
            continue
        pool = group_pool(z,widths,links)
        if not pool[2]:
            continue
        cache = {}
        for p,lines in z:
            if len(lines)>=3:
                q = page_rates(lines,widths,links,pool,cache,audit)
                groups[g].append(dict(page=p,cell=list(c),shared_widths=len(pool[2]),**q))
    return dict(groups)


def statistic(values,seed,audit):
    total = sum(values.values())
    n = len(values)
    mean = total/n
    deleted = [(total-x)/(n-1) for x in values.values()]
    bootstrap = base.reference_bootstrap if audit else base.bootstrap
    interval = bootstrap([dict(group=g,glyphs=1,gain_bits=float(x)) for g,x in values.items()],seed)['summary']
    status = 'OPEN'
    if min(mean,*deleted)>MARGIN and interval['low']>0:
        status = 'EXCESS'
    elif max(mean,*deleted)<-MARGIN and interval['high']<0:
        status = 'DEFICIT'
    return dict(mean=float(mean),range=[interval['low'],interval['high']],
                deletion=[float(min(deleted)),float(max(deleted))],status=status)


def summarize(groups,seed,audit):
    n,h,w = [sum(r['counts'][i] for z in groups.values() for r in z) for i in range(3)]
    mob = {g:sum(r['mobile'] for r in z) for g,z in groups.items()}
    support = sum(n>0 for n in mob.values())>=20 and sum(mob.values())>=10000 and h>=100 and w>=25
    out = dict(support=support,groups=len(groups),counts=[n,h,w],mobile=sum(mob.values()),
               mobile_groups=sum(n>0 for n in mob.values()),status='UNASSESSABLE',ledger=groups)
    if not support:
        return out
    rates = {}
    for g,z in sorted(groups.items()):
        n,h,w = [sum(r['counts'][i] for r in z) for i in range(3)]
        row = [F(h,2*n),F(w,n)]
        for ref in ('page_expected','group_expected'):
            H,W = [sum(F(r[ref][i]) for r in z) for i in range(2)]
            row.extend((H/(2*n),W/n))
        rates[g] = row
    components = {g:(a-2*b,c-2*d,e-2*f) for g,(a,b,c,d,e,f) in rates.items()}
    summaries = {}
    for k,i,j in (('observed_group',0,2),('observed_page',0,1),('page_group',1,2)):
        summaries[k] = statistic({g:x[i]-x[j] for g,x in components.items()},seed,audit)
    means = [sum(z)/len(rates) for z in zip(*rates.values(),strict=True)]
    assert means[0]-2*means[1]-means[4]+2*means[5]==sum(x[0]-x[2] for x in components.values())/len(components)
    return out|dict(status=summaries['observed_group']['status'],comparisons=summaries,
                    observed=list(map(float,means[:2])),page=list(map(float,means[2:4])),
                    group=list(map(float,means[4:])))


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(z,audit,budget) for v,z in entries.items()}
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        out = 'UNASSESSABLE_ALIGNMENT'
        return dict(outcome=out,decision=dict(status=out),views={},alignment=lineage,source_policy_counts=policy)
    sites,identity = aligned_scope.match_slots(rows,lineage)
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
                got = observations(test[v],sites[v],stock,widths,links,audit,budget)
                assert not (got.keys()&groups[v][m].keys())
                groups[v][m].update(got)
        r = dict(fold=held,stock=len(stock))
        receipts[str(held)] = r
        checkpoint(r)
    views = {v:{m:summarize(z,1822000+2*i+j,audit) for j,(m,z) in enumerate(q.items())}
             for i,(v,q) in enumerate(groups.items())}
    panels = [p for q in views.values() for p in q.values()]
    out = 'UNASSESSABLE_GROUP_PAGE_INVENTORY'
    if all(p['support'] for p in panels):
        out = 'UNRESOLVED_GROUP_PAGE_INVENTORY'
        statuses = {p['status'] for p in panels}
        if statuses=={'EXCESS'}:
            out = 'ROBUST_GROUP_PAGE_EXCESS'
        elif statuses=={'DEFICIT'}:
            out = 'ROBUST_GROUP_PAGE_DEFICIT'
    return dict(outcome=out,decision=dict(status=out),views=views,folds=receipts,
                alignment=dict(lines=lineage['lines'],agreed_roles=len(identity)),source_policy_counts=policy)


def qualify():
    w = dict.fromkeys('abc',(1,1))
    links = {k:sorted(set(w)-{k}) for k in w}
    one = [Counter(x) for x in ('a','b','a')]
    two = [Counter(x) for x in ('c','c','c')]
    inventory = [('P1',one),('P2',two)]
    pool = group_pool(inventory,w,links)
    assert pool[2]=={(1,1)}
    for audit in (False,True):
        cache = {}
        a,b = [page_rates(z,w,links,pool,cache,audit) for _,z in inventory]
        assert a['group_expected']==b['group_expected']==['22/5','31/20']
        assert a['page_expected']==['4','1'] and b['page_expected']==['0','0']
        assert a['mobile']==b['mobile']==3
    assert not group_pool([('P1',one),('P2',[Counter('a')])],{'a':(1,1),'b':(2,2)},links)[2]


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
        checks=['exact two-page conditional expectations','shared width and immobile pool refusal',
                'three-line opportunity geometry and decomposition','full invented audit']))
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
