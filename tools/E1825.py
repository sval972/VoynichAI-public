"""Compare mixed exact and one-edit recurrence against fixed marginal rates."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, permutations, product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1824 as earlier

base,page,edits,aligned,encode = earlier.base,earlier.page,earlier.edits,earlier.aligned,earlier.encode
matched,aligned_scope,bound,units = earlier.matched,earlier.aligned_scope,earlier.bound,earlier.units
SOURCE,MODES,MARGIN = earlier.SOURCE,earlier.MODES,earlier.MARGIN
OUT = 'results/E1825'
REG = 'data/metadata/E1825_registration.json'
PROTOCOL = 'experiments/E1825_MIXED_PHRASE_RECURRENCE_PROTOCOL.md'
CODE = 'tools/E1825.py'
MIXED = {(1,2),(2,1)}


def measured(table,audit):
    n = sum(table)
    assert n>0
    left = [sum(table[i:i+3]) for i in (0,3,6)]
    right = [sum(table[i::3]) for i in range(3)]
    assert n==sum(left)==sum(right)
    expected = F(sum(left[i]*right[j] for i,j in MIXED),n)
    if audit:
        expected = sum(F(left[i]*right[j],n) for i,j in MIXED)
    ls = [i for i,x in enumerate(left) if x]
    rs = [j for j,x in enumerate(right) if x]
    mobile = any(int((i,j) in MIXED)+int((k,m) in MIXED)!=int((i,m) in MIXED)+int((k,j) in MIXED)
                 for (i,k),(j,m) in product(combinations(ls,2),combinations(rs,2)))
    actual = sum(table[3*i+j] for i,j in MIXED)
    assert mobile or expected==actual
    return n,actual,expected,mobile


def consecutive(identities):
    slots = {(r['locus'],*r['indices']) for r in identities}
    return {(l,i,j) for l,i,j in slots if (l,i+1,j+1) in slots}


def inventories(rows,which,pairs,stock,widths,order):
    index = {(r['locus'],r['i']):r for r in rows}
    pages,groups = defaultdict(lambda:defaultdict(Counter)),{}
    for l,*ix in sorted(pairs):
        i = ix[which]
        left,right = index[l,i],index[l,i+1]
        p = left['page']
        assert p==right['page'] and left['group']==right['group']
        if p not in order:
            continue
        if any(r['word'] not in stock for r in (left,right)):
            continue
        assert groups.setdefault(p,left['group'])==left['group']
        words = left['word'],right['word']
        shape = tuple((r['role'],int(bool(r['kind'])),*widths[r['word']]) for r in (left,right))
        pages[p][l][shape,words] += 1
    return pages,groups


def relation(a,b,links):
    if a==b:
        return 1
    return 2 if b in links.get(a,()) else 0


def tally(lines,links,audit):
    out = defaultdict(lambda:[0]*9)
    if audit:
        observed = defaultdict(Counter)
        for i,a in enumerate(lines):
            for b in lines[i+1:]:
                for (s,u),n in a.items():
                    for (t,v),m in b.items():
                        event = tuple(relation(x,y,links) for x,y in zip(u,v,strict=True))
                        observed[s,t][event] += n*m
        return {k:[z[i,j] for i,j in product(range(3),repeat=2)] for k,z in observed.items()}
    cache = {}
    def code(a,b):
        k = (a,b) if a<=b else (b,a)
        if k not in cache:
            cache[k] = relation(a,b,links)
        return cache[k]
    for a,b in combinations(lines,2):
        for ((s,(w,x)),n),((t,(y,z)),m) in product(a.items(),b.items()):
            out[s,t][3*code(w,y)+code(x,z)] += n*m
    return dict(out)


def observations(rows,which,pairs,stock,widths,links,order,audit,budget):
    pages,identity = inventories(rows,which,pairs,stock,widths,order)
    groups = defaultdict(list)
    for p,z in sorted(pages.items()):
        budget()
        lines = [z[l] for l in order[p] if l in z]
        assert len(lines)==len(z)
        groups[identity[p]].append(dict(page=p,windows=sum(q.total() for q in lines),
            lines=len(lines),cells=[dict(shape=k,table=t) for k,t in sorted(tally(lines,links,audit).items())]))
    return dict(groups)


def summarize(groups,seed,audit):
    effects = {}
    total_n=mobile_n=all_mixed=actual=0
    expected = F(0)
    for g,pages in sorted(groups.items()):
        count=hits=0
        mean = F(0)
        for p in pages:
            for cell in p['cells']:
                n,x,e,keep = measured(cell['table'],audit)
                total_n += n
                all_mixed += x
                if keep:
                    count += n
                    hits += x
                    mean += e
        if count:
            effects[g] = F(hits,count)-mean/count
            mobile_n += count
            actual += hits
            expected += mean
    n = len(effects)
    support = n>=20 and mobile_n>=1000 and expected>=25
    out = dict(support=support,status='UNASSESSABLE',groups=n,all_groups=len(groups),comparisons=total_n,
               mobile=mobile_n,all_mixed=all_mixed,mixed=actual,expected=str(expected),ledger=groups)
    if not support:
        return out
    total = sum(effects.values())
    mean = total/n
    deletion = [(total-x)/(n-1) for x in effects.values()]
    bootstrap = base.reference_bootstrap if audit else base.bootstrap
    bounds = bootstrap([dict(group=g,glyphs=1,gain_bits=float(x)) for g,x in effects.items()],seed)['summary']
    status = 'OPEN'
    if min(mean,*deletion)>MARGIN and bounds['low']>0:
        status = 'MIXED_EXCESS'
    elif max(mean,*deletion)<-MARGIN and bounds['high']<0:
        status = 'MIXED_DEFICIT'
    return out|dict(status=status,gap=float(mean),deletion=[float(min(deletion)),float(max(deletion))],
                    range=[bounds['low'],bounds['high']])


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(z,audit,budget) for v,z in entries.items()}
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        out = 'UNASSESSABLE_ALIGNMENT'
        return dict(outcome=out,decision=dict(status=out),views={},alignment=lineage,source_policy_counts=policy)
    sites,identity = aligned_scope.match_slots(rows,lineage)
    pairs = consecutive(identity)
    left,right = [earlier.distance.page_orders(rows[v],sites[v]) for v in edits.VIEWS]
    assert set(left)==set(right)
    order = {p:z for p,z in left.items() if z==right[p]}
    groups = {v:{m:{} for m in MODES} for v in rows}
    receipts = {}
    for held in sorted({r['fold'] for z in rows.values() for r in z}):
        budget()
        train = {v:[r for r in z if r['fold']!=held] for v,z in rows.items()}
        test = {v:[r for r in z if r['fold']==held] for v,z in rows.items()}
        for v in rows:
            assert not ({r['group'] for r in train[v]}&{r['group'] for r in test[v]})
        stock = set.intersection(*({r['word'] for r in z} for z in train.values()))
        loci = {r['locus'] for r in next(iter(test.values()))}
        active = {k for k in pairs if k[0] in loci}
        eva = edits.model.edges({w:w for w in stock},audit,budget)
        for which,v in enumerate(edits.VIEWS):
            atoms = units.atomic_map(rows[v],entries[v],stock,held,audit)
            sta,collisions = units.atomic_edges(atoms,audit,budget)
            assert not collisions
            widths = {w:(len(w),len(a)) for w,a in atoms.items()}
            for m,graph in zip(MODES,(eva,sta),strict=True):
                links = units.prior.neighbors(graph)
                z = observations(test[v],which,active,stock,widths,links,order,audit,budget)
                assert not (z.keys()&groups[v][m].keys())
                groups[v][m].update(z)
        r = dict(fold=held,stock=len(stock),consecutive=len(active))
        receipts[str(held)] = r
        checkpoint(r)
    views = {v:{m:summarize(z,1825000+2*i+j,audit) for j,(m,z) in enumerate(q.items())}
             for i,(v,q) in enumerate(groups.items())}
    statuses = {z['status'] for q in views.values() for z in q.values()}
    out = 'UNRESOLVED_MIXED_PHRASE'
    if 'UNASSESSABLE' in statuses:
        out = 'UNASSESSABLE_MIXED_PHRASE'
    elif statuses in ({'MIXED_EXCESS'},{'MIXED_DEFICIT'}):
        out = next(iter(statuses))
    return dict(outcome=out,decision=dict(status=out),views=views,folds=receipts,
                order=dict(agreed=len(order),excluded=sorted(left.keys()-order.keys())),
                alignment=dict(lines=lineage['lines'],agreed_roles=len(identity),consecutive=len(pairs)),source_policy_counts=policy)


def qualify():
    shapes = [dict(locus='a',indices=ij) for ij in ((1,1),(2,2),(3,4),(4,5))]
    assert consecutive(shapes)=={('a',1,1),('a',3,4)}
    pos = [0,0,0,0,0,25,0,25,0]
    neg = [0,0,0,0,25,0,0,0,25]
    target = [sum((a,b) in MIXED for a,b in zip((1,1,2,2),z)) for z in permutations((1,1,2,2))]
    assert F(sum(target),len(target))==2 and min(target)==0 and max(target)==4
    links = {'daiin':{'dain'},'dain':{'daiin'}}
    lines = [Counter({('k',('daiin','dain')):2}),Counter({('k',('daiin','daiin')):3})]
    for audit in (False,True):
        assert tally(lines,links,audit)=={('k','k'):[0,0,0,0,0,6,0,0,0]}
        assert measured([0,0,0,0,0,6,0,0,0],audit)==(6,6,F(6),False)
        for table,status in ((pos,'MIXED_EXCESS'),(neg,'MIXED_DEFICIT')):
            assert measured(table,audit)==(50,50 if table==pos else 0,F(25),True)
            page = dict(cells=[dict(table=table)])
            groups = {f'G{i:02}':[page] for i in range(24)}
            assert summarize(groups,1825000,audit)['status']==status
            assert summarize({'G0':[page]},1825000,audit)['status']=='UNASSESSABLE'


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
    assert len(r['folds'])==5 and len(r['views'])==2 and r['alignment']['consecutive']>0
    assert all(p['comparisons']>0 for q in r['views'].values() for p in q.values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['consecutive in both alignments','joint tally and exact product expectation','exhaustive margin allocations',
                'same-margin opposite directions and support refusal','full invented audit']))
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
