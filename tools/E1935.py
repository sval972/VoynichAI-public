"""Check near recurrence under the same finite half exchanges as E1932."""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from hashlib import sha256
from itertools import combinations, combinations_with_replacement, groupby, permutations, product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1932 as half

base, page, encode = half.base, half.page, half.encode
markers, partition = half.markers, half.partition
SOURCE = half.SOURCE
OUT = "results/E1935"
REG = "data/metadata/E1935_registration.json"
PROTOCOL = "experiments/E1935_PAGE_HALF_NEAR_RECURRENCE_PROTOCOL.md"
CODE = "tools/E1935.py"
MODELS, ENDPOINTS = half.MODELS, half.ENDPOINTS
MARGIN = 5
VIEWS = ("ZL_EVA","IT_EVA")


def distance(a,b):
    assert len(a)==len(b)
    n = 0
    for x,y in zip(a,b,strict=True):
        n += x!=y
        if n>1:
            break
    return n


def slot_pairs(keys, counts, line_count):
    for a,b in combinations_with_replacement(keys,2):
        m,n = counts[a],counts[b]
        shared = line_count[a]
        other = line_count[b]
        if a == b:
            total = half.choose(m)
            within = sum(half.choose(x) for x in shared.values())
        else:
            total = m*n
            within = sum(x*other[l] for l,x in shared.items())
        if total:
            yield a,b,total,within


def exact_observed(rows,audit):
    widths = defaultdict(list)
    for x in rows:
        widths[x.cell[0]].append(x)
    counts = [0,0,0]
    near = [0,0,0]
    exact = [0,0,0]
    for sample in widths.values():
        if audit:
            for a,b in combinations(sample,2):
                panel = 2 if a.line==b.line else 0
                d = sum(x!=y for x,y in zip(a.word,b.word,strict=True))
                counts[panel] += 1
                near[panel] += d==1
                exact[panel] += d==0
        else:
            stock = Counter(x.word for x in sample)
            by_line = defaultdict(Counter)
            for x in sample:
                by_line[x.word][x.line] += 1
            for a,b,n,k in slot_pairs(sorted(stock),stock,by_line):
                d = distance(a,b)
                counts[0] += n-k
                counts[2] += k
                if d<=1:
                    total = near if d else exact
                    total[0] += n-k
                    total[2] += k
    for v in (counts,near,exact):
        v[1] = v[0]+v[2]
    return counts,near,exact


def expected(rows,mode,audit):
    left = -1 if mode=="TAIL_FIXED" else 1
    fixed, moved = ((lambda x:x.head),(lambda x:x.tail)) if left==1 else (
        (lambda x:x.tail),(lambda x:x.head))
    inventories = half.stock(rows,moved)
    sizes = {a:c.total() for a,c in inventories.items()}
    widths = defaultdict(list)
    for x in rows:
        widths[x.cell[0]].append(x)
    near = [Fraction(),Fraction(),Fraction()]

    @cache
    def probability(a,b,d):
        first, second = inventories[a],inventories[b]
        denominator = sizes[a]*(sizes[b]-(a==b))
        assert denominator>0
        if audit:
            result = sum((i*(j-(a==b and x==y)) for x,i in first.items() for y,j in second.items()
                          if sum(k!=m for k,m in zip(x,y,strict=True))==d))
        elif d == 0:
            result = sum(i*(second[x]-(a==b)) for x,i in first.items())
        else:
            result = sum(i*j for x,i in first.items() for y,j in second.items() if distance(x,y)==1)
        assert 0<=result<=denominator
        return Fraction(result,denominator)

    for sample in widths.values():
        if audit:
            buckets = Counter()
            for x,y in combinations(sample,2):
                d = sum(a!=b for a,b in zip(fixed(x),fixed(y),strict=True))
                if d<2:
                    a,b = sorted((x.cell,y.cell))
                    buckets[a,b,1-d,x.line==y.line] += 1
            for (a,b,d,same_line),count in buckets.items():
                near[2 if same_line else 0] += count*probability(a,b,d)
        else:
            keys = Counter((fixed(x),x.cell) for x in sample)
            line_count = defaultdict(Counter)
            for x in sample:
                line_count[fixed(x),x.cell][x.line] += 1
            buckets = [Counter(),Counter()]
            for a,b,n,w in slot_pairs(sorted(keys),keys,line_count):
                d = distance(a[0],b[0])
                if d<2:
                    cells = tuple(sorted((a[1],b[1])))
                    buckets[0][*cells,1-d] += n-w
                    buckets[1][*cells,1-d] += w
            for i,rs in zip((0,2),buckets,strict=True):
                near[i] += sum((count*probability(*k) for k,count in rs.items() if count),Fraction())
    near[1] = near[0]+near[2]
    return tuple(near)


def statistics(book,audit,budget):
    out = {}
    for pg,rows in sorted(book.items()):
        budget()
        n, near, exact = exact_observed(rows,audit)
        all_opportunities, all_exact = (half.pair_oracle if audit else half.observed)(rows)
        assert list(all_exact)==exact and all(m<=a for m,a in zip(n,all_opportunities,strict=True))
        values = {mode:expected(rows,mode,audit) for mode in MODELS}
        assert all(0<=v<=k for z in values.values() for v,k in zip(z,n,strict=True))
        out[pg] = dict(equal_width=n,near=near,exact=exact,all_opportunities=all_opportunities,
            inventory_sha=sha256(encode([[x.line,x.index,x.head,x.tail,x.cell] for x in rows])).hexdigest(),
            shuffled={mode:list(map(half.encode_fraction,z)) for mode,z in values.items()})
    return out


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views,rosters = {},{}
    assert set(entries)==set(VIEWS)
    for view in VIEWS:
        src = entries[view]
        groups = defaultdict(lambda:defaultdict(list))
        for l,r in sorted(src.items()):
            groups[r["group"]][r["page"]].extend(half.span(l,r["tokens"]))
        by_group = {g:{p:half.support(rows) for p,rows in book.items()} for g,book in groups.items()}
        cells,tokens,span = [sum(z) for z in zip(*(a for book in by_group.values() for a in book.values()),strict=True)]
        group_count = sum(any(x[2]>0 for x in book.values()) for book in by_group.values())
        check = dict(cells=cells,tokens=tokens,spanning=span,mobile_groups=group_count,
                     passes=tokens>=200 and group_count>=25)
        views[view] = dict(lines=len(src),groups=len(groups),support=check)
        rosters[view] = groups
        checkpoint(dict(view=view,stage="PAGE_NEAR_SUPPORT",**check))
    prefix = "PAGE_HALF_NEAR_RECURRENCE_"
    if not all(x["support"]["passes"] for x in views.values()):
        return dict(outcome=prefix+"UNASSESSABLE",views=views,source_policy_counts=policy)
    primary = []
    for vi,(view,groups) in enumerate(rosters.items()):
        ledger = {}
        for g,book in groups.items():
            records = statistics(book,audit,budget)
            ledger[g]=records
            checkpoint(dict(view=view,stage="GROUP_NEAR_RECURRENCE",group=g,pages=len(records)))
        comparisons = {}
        for ei,name in enumerate(ENDPOINTS):
            comparisons[name]={}
            denom = {g:sum(z["equal_width"][ei] for z in p.values()) for g,p in ledger.items()}
            observed = {g:Fraction(1000*sum(z["near"][ei] for z in p.values()),denom[g])
                        for g,p in ledger.items() if denom[g]}
            for mi,mode in enumerate(MODELS):
                expect = {g:1000*sum(Fraction(*z["shuffled"][mode][ei]) for z in ledger[g].values())
                          /denom[g] for g in observed}
                diag = {g:float(observed[g]-expect[g]) for g in observed}
                z = partition.effects.effect(diag,1935000+100*vi+10*ei+mi,audit)[0]
                limits = [z["mean"],*z["deletion"],*z["range"]]
                flags = dict(
                    positive=min(z["mean"],z["deletion"][0])>MARGIN and z["range"][0]>0,
                    negative=max(z["mean"],z["deletion"][1])<-MARGIN and z["range"][1]<0,
                    equivalent=max(map(abs,limits))<MARGIN)
                comparisons[name][mode] = z | flags | dict(
                    observed=float(sum(observed.values())/len(observed)),
                    expected=float(sum(expect.values())/len(expect)),groups=len(observed))
                if name=="CROSS":
                    primary.append(flags)
        views[view].update(ledger=ledger,comparison=comparisons)
    values = (("positive","EXCESS"),("negative","DEFICIT"),("equivalent","EQUIVALENT"))
    state = next((b for a,b in values if all(p[a] for p in primary)), "OPEN")
    return dict(outcome=prefix+state,views=views,source_policy_counts=policy)


def direct_shuffle(rows,mode):
    cells = defaultdict(list)
    for i,x in enumerate(rows):
        cells[x.cell].append(i)
    counter = 1 if mode=="HEAD_FIXED" else 0
    allowed = {}
    for cell,idxs in cells.items():
        choices = [(rows[i].head,rows[i].tail)[counter] for i in idxs]
        allowed[cell] = list(permutations(choices))
    tally,n = [0]*3,0
    for next_combo in product(*allowed.values()):
        out = [(x.head,x.tail) for x in rows]
        for order,idxs in zip(next_combo,cells.values(),strict=True):
            for s,i in zip(order,idxs,strict=True):
                x,y = out[i]
                out[i] = (x,s) if counter==1 else (s,y)
        words = [half.Slot(x.line,x.index,*z,x.cell) for x,z in zip(rows,out,strict=True)]
        assert [x.cell for x in words]==[x.cell for x in rows]
        for i,m in enumerate(exact_observed(words,True)[1]):
            tally[i]+=m
        n += 1
    return tuple(Fraction(x,n) for x in tally)


def qualify():
    per_line = [("a",["aaabaa","ababab","aaabaa","x"]),
                ("b",["ababab","aaabaa","ababab","y"]),
                ("c",["z","aabbab","ababbb","bababa"])]
    rows = [x for l,words in per_line for x in half.span(l,words)]
    assert exact_observed(rows,False)==exact_observed(rows,True)
    for mode in MODELS:
        q = expected(rows,mode,False)
        assert q==expected(rows,mode,True)==direct_shuffle(rows,mode)
        assert q[0]+q[2]==q[1] and 0<q[0]<exact_observed(rows,False)[0][0]
    fixed = [x for l,w in (("a",["a","b","a"]),("b",["a","a","b"])) for x in half.span(l,w)]
    for mode in MODELS:
        assert expected(fixed,mode,False)==tuple(exact_observed(fixed,True)[1])


def fixture():
    code={g:"123456789abcdefghijklmnopq"[i] for i,g in enumerate(half.half.transitions.ALPHABET)}
    for row,split,folds in markers.fixture():
        words = ["aaabaa","ababab","aaabaa","ababab","aaabaa","ababab"]
        units = [["A"+code[c] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield row | dict(tokens=words,units=units,spans=spans),split,folds


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=300:
            raise RuntimeError(f'cap exceeded at {elapsed:.3f} seconds and {peak} bytes')
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(markers.edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<=4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True,elapsed=time.monotonic()-start,
            peak_working_set_bytes=peak))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(source_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path,'xb') as stream:
            for row,split,folds in fixture():
                stream.write(encode(row))
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert result['outcome']=='PAGE_HALF_NEAR_RECURRENCE_DEFICIT'
        assert all(v['support']['passes'] for v in result['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['exact finite one-substitution shuffles','immutable words known answer',
                'independent opportunity and Hamming counts','both full-size invented phases']))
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
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
