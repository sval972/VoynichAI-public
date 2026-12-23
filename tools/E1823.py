"""Compare fixed page, group and agreed-label inventories on the same triples."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from math import fsum
from pathlib import Path
from random import Random
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1723 as annotation, E1822 as pools

fixed = pools.fixed
base,page,edits,aligned,encode = pools.base,pools.page,pools.edits,pools.aligned,pools.encode
matched,aligned_scope,bound,units = pools.matched,pools.aligned_scope,pools.bound,pools.units
SOURCE,MODES,MARGIN = annotation.SOURCE,pools.MODES,pools.MARGIN
OUT = 'results/E1823'
REG = 'data/metadata/E1823_registration.json'
PROTOCOL = 'experiments/E1823_CURRIER_INVENTORY_POOL_PROTOCOL.md'
CODE = 'tools/E1823.py'


def consensus(labels):
    a,b = labels.values()
    kept = {g:a[g] for g in sorted(a.keys()&b.keys()) if a[g]==b[g] and a[g] in annotation.LABELS}
    return kept,sorted((a.keys()|b.keys())-kept.keys())


def wider_expectation(lines,widths,pool,cache,audit):
    bags,near,shared = pool
    width_lines = []
    for line in lines:
        z = Counter()
        for w,n in line.items():
            z[widths[w]] += n
        width_lines.append(z)
    freq = fixed.geometry(width_lines,audit)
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
    return freq.total(),[str(h),str(w)],mobile


def observations(rows,sites,stock,widths,links,labels,held,audit,budget):
    pages,identity = fixed.prior.prior.projection(rows,sites,stock)
    by_group = defaultdict(list)
    for p,lines in sorted(pages.items()):
        g = identity[p]
        if g not in labels:
            continue
        for c in sorted(set().union(*(z.keys() for z in lines.values()))):
            z = [v[c] for v in lines.values() if c in v]
            by_group[g,c].append((p,z))
    wider = defaultdict(list)
    for (g,c),z in sorted(by_group.items()):
        wider[labels[g],c].append((g,[line for _,lines in z for line in lines]))
    models = {}
    for key,z in sorted(wider.items()):
        budget()
        if len(z)>=2:
            pool = pools.group_pool(z,widths,links)
            if pool[2]:
                models[key] = pool,{}
    groups = defaultdict(list)
    for (g,c),z in sorted(by_group.items()):
        budget()
        key = labels[g],c
        if key not in models or len(z)<2:
            continue
        own = pools.group_pool(z,widths,links)
        if not own[2]:
            continue
        cache = {}
        for p,lines in z:
            if len(lines)<3:
                continue
            q = pools.page_rates(lines,widths,links,own,cache,audit)
            n,expected,mobile = wider_expectation(lines,widths,*models[key],audit)
            assert n==q['counts'][0]
            groups[g].append(dict(page=p,cell=list(c),pool=[held,labels[g]],
                wider=expected,wider_mobile=mobile,**q))
    return dict(groups)


def statistics(values,group_pools,seed,audit):
    partitions = defaultdict(list)
    for g,x in sorted(values.items()):
        partitions[group_pools[g]].append(x)
    stats = [(len(z),sum(z)) for _,z in sorted(partitions.items())]
    n = len(values)
    total = sum(values.values())
    mean = total/n
    deletions = [(total-x)/(n-1) for x in values.values()]
    pool_deletions = [(total-x)/(n-k) for k,x in stats]
    rng = Random(seed)
    results = []
    for _ in range(2000):
        draw = [stats[rng.randrange(len(stats))] for _ in stats]
        amount = sum(x for _,x in draw) if audit else fsum(float(x) for _,x in draw)
        results.append(float(amount/sum(k for k,_ in draw)))
    results.sort()
    low,high = results[50],results[1949]
    status = 'OPEN'
    if min(mean,*deletions,*pool_deletions)>MARGIN and low>0:
        status = 'EXCESS'
    elif max(mean,*deletions,*pool_deletions)<-MARGIN and high<0:
        status = 'DEFICIT'
    return dict(mean=float(mean),range=[low,high],deletion=[float(min(deletions)),float(max(deletions))],
                pool_deletion=[float(min(pool_deletions)),float(max(pool_deletions))],status=status)


def summarize(groups,seed,audit):
    n,h,w = [sum(r['counts'][i] for z in groups.values() for r in z) for i in range(3)]
    mob = {g:sum(r['wider_mobile'] for r in z) for g,z in groups.items()}
    group_pools = {}
    for g,z in groups.items():
        pool = {tuple(r['pool']) for r in z}
        assert len(pool)==1
        group_pools[g] = next(iter(pool))
    mobile_pools = {group_pools[g] for g,k in mob.items() if k}
    support = (sum(k>0 for k in mob.values())>=20 and len(mobile_pools)>=6 and
               sum(mob.values())>=10000 and h>=100 and w>=25)
    out = dict(support=support,groups=len(groups),counts=[n,h,w],mobile=sum(mob.values()),
               mobile_groups=sum(k>0 for k in mob.values()),pools=len(set(group_pools.values())),
               mobile_pools=len(mobile_pools),status='UNASSESSABLE',ledger=groups)
    if not support:
        return out
    rates = {}
    for g,z in sorted(groups.items()):
        n,h,w = [sum(r['counts'][i] for r in z) for i in range(3)]
        row = [F(h,2*n),F(w,n)]
        for ref in ('page_expected','group_expected','wider'):
            H,W = [sum(F(r[ref][i]) for r in z) for i in range(2)]
            row.extend((H/(2*n),W/n))
        rates[g] = row
    j = {g:tuple(z[i]-2*z[i+1] for i in range(0,8,2)) for g,z in rates.items()}
    effects = {}
    for name,a,b in (('observed_wider',0,3),('observed_page',0,1),('page_group',1,2),
                     ('group_wider',2,3),('observed_group',0,2)):
        effects[name] = statistics({g:z[a]-z[b] for g,z in j.items()},group_pools,seed,audit)
    means = [float(sum(z)/len(rates)) for z in zip(*rates.values(),strict=True)]
    return out|dict(status=effects['observed_wider']['status'],comparisons=effects,
                    observed=means[:2],page=means[2:4],group=means[4:6],wider=means[6:])


def evaluate(raw,meta,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    annotations = {v:annotation.annotate(v,z,meta) for v,z in entries.items()}
    labels,excluded = consensus({v:z[0] for v,z in annotations.items()})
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
                got = observations(test[v],sites[v],stock,widths,links,labels,held,audit,budget)
                assert not (got.keys()&groups[v][m].keys())
                groups[v][m].update(got)
        r = dict(fold=held,stock=len(stock))
        receipts[str(held)] = r
        checkpoint(r)
    views = {v:{m:summarize(z,1823000+2*i+j,audit) for j,(m,z) in enumerate(q.items())}
             for i,(v,q) in enumerate(groups.items())}
    panels = [p for q in views.values() for p in q.values()]
    out = 'UNASSESSABLE_CURRIER_INVENTORY'
    if all(p['support'] for p in panels):
        out = 'UNRESOLVED_CURRIER_INVENTORY'
        statuses = {p['status'] for p in panels}
        if statuses=={'EXCESS'}:
            out = 'ROBUST_CURRIER_POOL_EXCESS'
        elif statuses=={'DEFICIT'}:
            out = 'ROBUST_CURRIER_POOL_DEFICIT'
    return dict(outcome=out,decision=dict(status=out),views=views,folds=receipts,
                annotation=dict(agreed=labels,excluded=excluded,join_sha={v:z[1] for v,z in annotations.items()}),
                alignment=dict(lines=lineage['lines'],agreed_roles=len(identity)),source_policy_counts=policy)


def qualify():
    pools.qualify()
    kept,discarded = consensus({'Z':{'G0':'A','G1':'B','G2':None},'I':{'G0':'A','G1':'A','G2':'B'}})
    assert kept=={'G0':'A'} and discarded==['G1','G2']
    w = dict.fromkeys('abc',(1,1))
    links = {k:sorted(set(w)-{k}) for k in w}
    a = [Counter(x) for x in ('a','b','a')]
    b = [Counter(x) for x in ('c','c','c')]
    pool = pools.group_pool([('G0',a),('G1',b)],w,links)
    assert wider_expectation(a,w,pool,{},False)==wider_expectation(a,w,pool,{},True)==(3,['22/5','31/20'],3)
    groups = {f'G{i}':(i%5,'A' if i%2 else 'B') for i in range(24)}
    effects = dict.fromkeys(groups,F(1,50))
    assert all(statistics(effects,groups,1823000,audit)['status']=='EXCESS' for audit in (False,True))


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
            (raw,h),(meta,digest) = sources.items()
            mark(meta,digest,'AUTHORED_TRAIN_ANNOTATION')
            payload = (ROOT/meta).read_bytes()
            assert len(payload)<8*1024**2 and sha256(payload).hexdigest()==digest
            frame = json.loads(payload)
            mark(raw,h,'DERIVED_TRAIN')
            result = evaluate(edits.read_archive(raw,h,True),frame,split,folds,audit,budget,checkpoint,owned)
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
    p,q = out+'/invented.jsonl.gz',out+'/invented_annotation.json'
    joins,teachers,classification = [],defaultdict(dict),{}
    with gzip.open(ROOT/p,'xb') as f:
        for r,split,folds in bound.fixture():
            f.write(encode(r))
            if not r['view'].endswith('|strict-v1'):
                continue
            source,group,locus = (r[k] for k in ('source','folio_group','locus_id'))
            label = annotation.LABELS[(int(group[1:])+int(group=='f100' and source=='IT'))%2]
            teachers[source][group] = label
            classification[source+':'+group] = dict(source=source,group=group,teacher=label,records=1,
                        L_codes=[label],L_states={'known':1},reason='ALL_KNOWN_SAME')
            joins.append(dict(view=source+'_EVA',source_index=len(joins),locus=locus,page=locus.rsplit('.',1)[0],
                              group=group,fold=r['fold']))
    base.write(q,dict(passes=True,joins=joins,teachers=dict(teachers),classification=classification))
    sources = {p:base.sha(p),q:base.sha(q)}
    for audit in (False,True):
        receipt = run_once(sources,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert len(r['folds'])==5 and len(r['views'])==2 and 'f100' in r['annotation']['excluded']
    assert any(z['mobile'] for q in r['views'].values() for z in q.values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['verified annotation joins and disagreement refusal','exact wider allocation expectations',
                'pool resample and deletion rules','full invented audit']))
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
    print(json.dumps(run_once(SOURCE,split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
