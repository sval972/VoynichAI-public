"""Exact rate effects of keeping aggregate midpoint totals without slot labels."""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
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
from tools import E1935 as near

half = near.half
base, page, encode = near.base, near.page, near.encode
markers, partition = near.markers, near.partition
SOURCE = near.SOURCE
OUT = "results/E1936"
REG = "data/metadata/E1936_registration.json"
PROTOCOL = "experiments/E1936_PAGE_JOIN_TOTALS_PROTOCOL.md"
CODE = "tools/E1936.py"
ORIENTATIONS = near.MODELS
VIEWS = near.VIEWS
MODELS = ("STOCK","BRIDGE_COUNTS")
ENDPOINTS = ("EXACT","NEAR")
MARGINS = dict(EXACT=1,NEAR=5)


def fragments(slot,mode):
    return (slot.head,slot.tail) if mode=="HEAD_FIXED" else (slot.tail,slot.head)


def fixed_sign(frag,mode):
    return frag[-1] if mode=="HEAD_FIXED" else frag[0]


def moving_sign(frag,mode):
    return frag[0] if mode=="HEAD_FIXED" else frag[-1]


def support(rows,orientation):
    labels = defaultdict(list)
    for x in rows:
        width,role,_ = x.cell
        if width>1:
            left,right = fragments(x,orientation)
            labels[width,role,fixed_sign(left,orientation)].append((moving_sign(right,orientation),x.line))
    count,n = 0,0
    for pairs in labels.values():
        if len({a for a,_ in pairs})>1 and len({b for _,b in pairs})>1:
            count+=1
            n+=len(pairs)
    return count,n


def conditional(left,right,same,audit):
    n,m = left.total(),right.total()
    denominator = n*(m-same)
    assert denominator>0
    if audit:
        remaining = Counter(right)
        for a,i in left.items():
            if same:
                remaining[a]-=1
            for b,j in remaining.items():
                if j:
                    yield a,b,Fraction(i,n)*Fraction(j,m-same)
            if same:
                remaining[a]+=1
    else:
        for a,i in left.items():
            for b,j in right.items():
                weight = i*(j-(same and a==b))
                if weight:
                    yield a,b,Fraction(weight,denominator)


def predict_width(rows,orientation,audit):
    full, labelled, labels = defaultdict(Counter),defaultdict(Counter),defaultdict(Counter)
    items = []
    for x in rows:
        fixed,moved = fragments(x,orientation)
        role = x.cell[1]
        u,v = fixed_sign(fixed,orientation),moving_sign(moved,orientation)
        full[role][moved] += 1
        labelled[role,v][moved] += 1
        labels[role,u][v] += 1
        items.append((fixed,role,x.line))

    @cache
    def direct(a,b,label_a=None,label_b=None):
        p,q = (a,label_a),(b,label_b)
        left,right = (full[a],full[b]) if label_a is None else (labelled[p],labelled[q])
        same = p==q
        if audit:
            counts = [Fraction(),Fraction()]
            for x,y,w in conditional(left,right,same,True):
                d = sum(i!=j for i,j in zip(x,y,strict=True))
                if d<2:
                    counts[d]+=w
            return tuple(counts)
        n,m = left.total(),right.total()
        same_count = sum(i*(right[x]-same) for x,i in left.items())
        near_count = sum(i*j for x,i in left.items() for y,j in right.items() if near.distance(x,y)==1)
        denominator = n*(m-same)
        assert denominator>0 and 0<=same_count+near_count<=denominator
        return Fraction(same_count,denominator), Fraction(near_count,denominator)

    @cache
    def two_level(a,b,u,v):
        p,q = (a,u),(b,v)
        w = [Fraction(),Fraction()]
        for x,y,c in conditional(labels[p],labels[q],p==q,audit):
            j,k = direct(a,b,x,y)
            w[0]+=c*j
            w[1]+=c*k
        assert 0<=sum(w)<=1
        return tuple(w)

    interactions = Counter()
    if audit:
        for (a,r,l),(b,s,m) in combinations(items,2):
            if l==m:
                continue
            d = sum(i!=j for i,j in zip(a,b,strict=True))
            if d<2:
                interactions[r,s,fixed_sign(a,orientation),fixed_sign(b,orientation),d]+=1
    else:
        counts, lines = Counter(),defaultdict(Counter)
        for x,r,l in items:
            counts[x,r]+=1
            lines[x,r][l]+=1
        for (a,r),(b,s),n,k in near.slot_pairs(sorted(counts),counts,lines):
            if n==k:
                continue
            d = near.distance(a,b)
            if d<2:
                interactions[r,s,fixed_sign(a,orientation),fixed_sign(b,orientation),d]+=n-k
    total = {m:[Fraction(),Fraction()] for m in MODELS}
    for (r,s,a,b,d),n in interactions.items():
        for method,(equal,one) in zip(MODELS,(direct(r,s),two_level(r,s,a,b)),strict=True):
            if d==0:
                total[method][0]+=n*equal
                total[method][1]+=n*one
            else:
                total[method][1]+=n*equal
    return total


def evaluate_page(rows,audit):
    equal_width,edit,exact = near.exact_observed(rows,audit)
    all_widths = (half.pair_oracle if audit else half.observed)(rows)[0][0]
    by_width = defaultdict(list)
    for x in rows:
        by_width[x.cell[0]].append(x)
    fixed = near.exact_observed(by_width.pop(1,[]),audit)
    predictions = {}
    for orientation in ORIENTATIONS:
        z = {m:[Fraction(fixed[2][0]),Fraction(fixed[1][0])] for m in MODELS}
        for v in by_width.values():
            ans = predict_width(v,orientation,audit)
            for m,a in ans.items():
                z[m] = [b+c for b,c in zip(a,z[m],strict=True)]
        predictions[orientation] = {m:list(map(half.encode_fraction,a)) for m,a in z.items()}
    return dict(opportunity=[all_widths,equal_width[0]],observed=[exact[0],edit[0]],
        stocks_sha=sha256(encode([[x.line,x.index,x.head,x.tail,x.cell] for x in rows])).hexdigest(),
        predictions=predictions)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views,rosters = {},{}
    for view in VIEWS:
        src = entries[view]
        groups = defaultdict(lambda:defaultdict(list))
        for l,r in sorted(src.items()):
            groups[r["group"]][r["page"]].extend(half.span(l,r["tokens"]))
        summaries = {}
        for orientation in ORIENTATIONS:
            panels = {g:[support(rows,orientation) for rows in book.values()] for g,book in groups.items()}
            pairs = [(g,c,n) for g,parts in panels.items() for c,n in parts if n]
            groups_mob = len({g for g,_,_ in pairs})
            n = sum(n for _,_,n in pairs)
            summaries[orientation] = dict(strata=sum(c for _,c,_ in pairs),tokens=n,
                                         groups=groups_mob,passes=n>=200 and groups_mob>=25)
        views[view] = dict(lines=len(src),groups=len(groups),support=summaries)
        rosters[view] = groups
        checkpoint(dict(view=view,stage="RELOCATABLE_JOIN_SUPPORT",support=summaries))
    prefix = "PAGE_JOIN_TOTALS_"
    if not all(s["passes"] for x in views.values() for s in x["support"].values()):
        return dict(outcome=prefix+"UNASSESSABLE",views=views,source_policy_counts=policy)
    matches = {m:[] for m in MODELS}
    directional = defaultdict(list)
    for vi,(view,groups) in enumerate(rosters.items()):
        ledger = {}
        for g,book in groups.items():
            budget()
            ledger[g] = {}
            for p,rows in sorted(book.items()):
                ledger[g][p]=evaluate_page(rows,audit)
                budget()
            checkpoint(dict(view=view,stage="GROUP_JOIN_RATES",group=g,pages=len(book)))
        totals = {}
        for i,name in enumerate(ENDPOINTS):
            denom={g:sum(p["opportunity"][i] for p in b.values()) for g,b in ledger.items()}
            has_pairs={g:Fraction(1000*sum(p["observed"][i] for p in b.values()),denom[g])
                       for g,b in ledger.items() if denom[g]}
            panel = {}
            for mi,m in enumerate(MODELS):
                panel[m] = {}
                for j,r in enumerate(ORIENTATIONS):
                    expect = {g:1000*sum(Fraction(*p["predictions"][r][m][i]) for p in ledger[g].values())
                              /denom[g] for g in has_pairs}
                    d = {g:float(has_pairs[g]-expect[g]) for g in has_pairs}
                    seed=1936000+100*vi+10*i+2*mi+j
                    z=partition.effects.effect(d,seed,audit)[0]
                    bound=(z["mean"],*z["deletion"],*z["range"])
                    margin=MARGINS[name]
                    flags=dict(equivalent=max(map(abs,bound))<margin,
                               positive=min(z["mean"],z["deletion"][0])>margin and z["range"][0]>0,
                               negative=max(z["mean"],z["deletion"][1])<-margin and z["range"][1]<0)
                    panel[m][r]=z | flags | dict(
                        observed=float(sum(has_pairs.values())/len(has_pairs)),
                        expected=float(sum(expect.values())/len(expect)),groups=len(has_pairs))
                    matches[m].append(flags["equivalent"])
                    directional[m,name].append((flags["positive"],flags["negative"]))
            totals[name]=panel
        views[view].update(ledger=ledger,comparison=totals)
    calibrated = [m for m in MODELS if all(matches[m])]
    departures={m:{e:("EXCESS" if all(a for a,_ in z) else "DEFICIT" if all(b for _,b in z) else "OPEN")
                   for (k,e),z in directional.items() if k==m} for m in MODELS}
    outcome = "STOCK_SUFFICIENT" if "STOCK" in calibrated else (
        "AGGREGATE_BRIDGE_SUFFICIENT" if "BRIDGE_COUNTS" in calibrated else "OPEN")
    return dict(outcome=prefix+outcome,views=views,calibrated=calibrated,
                directional_departures=departures,source_policy_counts=policy)


def brute(rows,orientation,mode):
    # A single role and width suffice to enumerate and distinguish all label assignments.
    assert len({x.cell[:2] for x in rows})==1
    old = [fragments(x,orientation) for x in rows]
    targets = Counter((fixed_sign(a,orientation),moving_sign(b,orientation)) for a,b in old)
    totals = [0,0]
    count=0
    for perm in permutations(b for _,b in old):
        joins=Counter((fixed_sign(a,orientation),moving_sign(b,orientation))
                      for (a,_),b in zip(old,perm,strict=True))
        if mode=="BRIDGE_COUNTS" and joins!=targets:
            continue
        words = [a+b if orientation=="HEAD_FIXED" else b+a
                 for (a,_),b in zip(old,perm,strict=True)]
        assert Counter(perm)==Counter(b for _,b in old)
        for i,j in combinations(range(len(rows)),2):
            if rows[i].line!=rows[j].line:
                d=near.distance(words[i],words[j])
                if d<2:
                    totals[d]+=1
        count+=1
    return tuple(Fraction(n,count) for n in totals)


def qualify():
    x=[(f"l{i//2}",w) for i,w in enumerate(("aaabaa","aaabaa","ababab","aababa","aababb","abbabb"))]
    rows = []
    for i,(l,w) in enumerate(x):
        h,t = half.half.split(w)
        rows.append(half.Slot(l,i,h,t,(6,1,h[-1]+t[0])))
    differences=0
    for side in ORIENTATIONS:
        got = predict_width(rows,side,False)
        assert got==predict_width(rows,side,True)
        for mode in MODELS:
            assert tuple(got[mode])==brute(rows,side,mode)
        differences+=got["STOCK"]!=got["BRIDGE_COUNTS"]
    assert differences==2
    fixed = [x for l,w in (("a",["a","b","a"]),("b",["a","a","b"])) for x in half.span(l,w)]
    rates = evaluate_page(fixed,True)
    assert rates["observed"]==[5,4] and all(
        picks[m]==[[5,1],[4,1]] for picks in rates["predictions"].values() for m in MODELS)


def fixture():
    code={g:"123456789abcdefghijklmnopq"[i] for i,g in enumerate(half.half.transitions.ALPHABET)}
    list_words = ["aaabaa","aabbaa","aababa","abbabb","ababab","abaaaa"]
    for row,split,folds in markers.fixture():
        shift = int(row["locus_id"].rsplit(".",1)[1])%len(list_words)
        words = list_words[shift:]+list_words[:shift]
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
        assert all(s['passes'] for v in result['views'].values() for s in v['support'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['exact finite two-level join shuffles','structural singletons and independent pairs',
                'both join laws differ on the invented witness','both full-size invented phases']))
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
