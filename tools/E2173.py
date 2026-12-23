"""Test two-step spelling return order after conditioning on observed local stocks."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(),1600))
from tools import E2170 as floor, E2172 as variant

SOURCE,VIEWS,HARD_SECONDS = floor.SOURCE,floor.VIEWS,floor.HARD_SECONDS
base,page,encode,markers = floor.base,floor.page,floor.encode,floor.markers
OUT = "results/E2173"
REG = "data/metadata/E2173_registration.json"
PROTOCOL = "experiments/E2173_INTERRUPTED_LOCAL_INVENTORY_PROTOCOL.md"
CODE = "tools/E2173.py"
SCOPES = ("PAGE","BLOCK4","LINE")
PANELS = ("ALL","WITHIN_LINE","CROSS_LINE")
EVENTS = ("EXACT","DISTINCT")
LIMITS = {"ALL":(1000,150,20,40,12),"WITHIN_LINE":(400,65,12,20,8),"CROSS_LINE":(400,65,12,20,8)}


def mask_counts(stock,site):
    c = Counter()
    for word,n in stock.items():
        c[word[:site]+word[site+1:]]+=n
    return c


def pair_counts(left,right,same,audit):
    # Same-cell draws are of two distinct occurrences. Different cells are independent.
    a,b = len(left),len(right)
    denominator = a*(b-int(same))
    assert denominator>0 and (not same or left==right)
    if audit:
        pairs = ((u,v) for i,u in enumerate(left) for j,v in enumerate(right) if not same or i!=j)
        exact=distinct=0
        for u,v in pairs:
            differences = sum(x!=y for x,y in zip(u,v,strict=True))
            exact += differences==0
            distinct += differences==1
    else:
        m,n = Counter(left),Counter(right)
        equal = sum(c*n[w] for w,c in m.items())
        exact = equal-(a if same else 0)
        distinct = 0
        for i in range(len(left[0])):
            x,y = mask_counts(m,i),mask_counts(n,i)
            coincidence = sum(c*y[w] for w,c in x.items())
            distinct += coincidence-equal
    assert 0<=exact and 0<=distinct and exact+distinct<=denominator
    return denominator,exact,distinct


def page_book(rows,audit,budget):
    original_lines = sorted({(r["source_line_start"],r["locus"]) for r in rows})
    line_number = {key:i for i,key in enumerate(original_lines)}
    pools = defaultdict(list)
    locations = {}
    for r in rows:
        line = line_number[r["source_line_start"],r["locus"]]
        w = r["word"]
        key = (r["role"],floor.joint.shape(w))
        cells = [(scope,i,key) for scope,i in zip(SCOPES,(0,line//4,line),strict=True)]
        for k in cells:
            pools[k].append(w)
        locations[r["locus"],r["i"]] = line,cells
    memo = {}

    def expectation(a,b):
        key = tuple(sorted((a,b)))
        if key not in memo:
            memo[key] = pair_counts(pools[a],pools[b],a==b,audit)
            budget()
        return memo[key]

    geometry = Counter()
    signatures = []
    ledger = []
    for x,y,z in floor.combinations_at_page(rows,audit):
        a,ac = locations[x["locus"],x["i"]]
        b,_ = locations[y["locus"],y["i"]]
        c,cc = locations[z["locus"],z["i"]]
        inside = a==b==c
        geometry["ALL"]+=1
        geometry["WITHIN_LINE" if inside else "CROSS_LINE"]+=1
        s = floor.joint.shape(x["word"])
        if s!=floor.joint.shape(z["word"]) or s==floor.joint.shape(y["word"]):
            continue
        w1,w2=x["word"],z["word"]
        exact=int(w1==w2)
        distinct=int(variant.redraw.change_site(w1,w2,audit) is not None)
        masses=[expectation(k1,k2) for k1,k2 in zip(ac,cc,strict=True)]
        for den,n_exact,n_variants in masses:
            assert not exact or n_exact>0
            assert not distinct or n_variants>0
            assert exact or n_exact<den
            assert distinct or n_variants<den
        k = [(r["locus"],r["i"]) for r in (x,y,z)]
        signatures.append((k,inside,a//4==c//4,exact,distinct,masses))
    for _,inside,block,exact,distinct,masses in sorted(signatures):
        ledger.append([inside,block,exact,distinct,*masses])
    proof = sha256(encode([key for key,*_ in sorted(signatures)])).hexdigest()
    return dict(words=len(rows),lines=len(original_lines),geometry=dict(geometry),
                observations=ledger,return_identity_sha256=proof)


def includes(row,panel):
    return panel=="ALL" or row[0]==(panel=="WITHIN_LINE")


def panel_summary(book,panel,seed,audit):
    opportunities = {g:sum(p["geometry"].get(panel,0) for p in pages.values())
                     for g,pages in book.items()}
    opportunities = {g:n for g,n in opportunities.items() if n}
    rows = {g:[x for p in book[g].values() for x in p["observations"] if includes(x,panel)]
            for g in opportunities}
    windows=sum(opportunities.values())
    returns=sum(map(len,rows.values()))
    return_groups=sum(bool(x) for x in rows.values())
    common = (windows,returns,return_groups)
    limit=LIMITS[panel]
    scopes = {}
    for si,scope in enumerate(SCOPES):
        events = {}
        for ei,event in enumerate(EVENTS):
            sums={}
            for g,obs in rows.items():
                count = sum(x[2+ei] for x in obs)
                baseline = sum((Fraction(x[4+si][1+ei],x[4+si][0]) for x in obs),Fraction())
                informative = sum(0<x[4+si][1+ei]<x[4+si][0] for x in obs)
                sums[g] = count,baseline,informative
            variable_count=sum(t[2] for t in sums.values())
            variable_groups=sum(t[2]>0 for t in sums.values())
            ready = all(a>=b for a,b in zip((*common,variable_count,variable_groups),limit,strict=True))
            rates={g:float((value[0]-value[1])/opportunities[g]) for g,value in sums.items()}
            observed=sum(t[0] for t in sums.values())
            expected=sum((t[1] for t in sums.values()),Fraction())
            events[event] = dict(observed=observed,expected=(expected.numerator,expected.denominator),
                informative=variable_count,informative_groups=variable_groups,
                fixed_rate_mean=(sum(rates.values())/len(rates) if rates else None),
                test=floor.memory.infer(rates,seed+10*si+ei,audit,floor.MARGIN)
                if ready else dict(status="UNASSESSABLE"))
        scopes[scope] = events
    return dict(windows=windows,groups=len(opportunities),returns=returns,
                return_groups=return_groups,scopes=scopes)


def verdict(views):
    states = [[v["panels"]["ALL"]["scopes"][scope]["DISTINCT"]["test"]["status"]
               for v in views.values()] for scope in ("PAGE","BLOCK4")]
    old,new = states
    if "UNASSESSABLE" in new:
        return "UNASSESSABLE_PRIMARY"
    if new==["POSITIVE","POSITIVE"]:
        return "DISTINCT_EXCESS_BEYOND_FOUR_LINE_STOCK"
    if old==["POSITIVE","POSITIVE"] and new==["EQUIVALENT","EQUIVALENT"]:
        return "FOUR_LINE_STOCK_EQUIVALENCE_WITH_PAGE_EXCESS"
    if new==["EQUIVALENT","EQUIVALENT"]:
        return "FOUR_LINE_STOCK_EQUIVALENCE"
    return "OPEN_OR_MIXED"

def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    tapes = floor.grouped.input_rows(raw,entries,audit,budget)
    views = {}
    for i,v in enumerate(VIEWS):
        rows=tapes[v]
        assert len(rows)==(5000,12676)[i]
        groups=defaultdict(lambda:defaultdict(list))
        for row in rows:
            groups[row["group"]][row["page"]].append(row)
        book={}
        for g,pages in sorted(groups.items()):
            book[g]={p:page_book(rs,audit,budget) for p,rs in sorted(pages.items())}
            checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,pages=len(pages)))
        tests={p:panel_summary(book,p,2173000+1000*i+100*j,audit) for j,p in enumerate(PANELS)}
        assert tests["ALL"]["windows"]==sum(tests[p]["windows"] for p in PANELS[1:])
        for scope in SCOPES:
            for event in EVENTS:
                original=tests["ALL"]["scopes"][scope][event]["observed"]
                assert original==sum(tests[p]["scopes"][scope][event]["observed"] for p in PANELS[1:])
        if not owned:
            n=(4514,12121)[i]
            returns=(315,936)[i]
            a=tests["ALL"]["scopes"]["PAGE"]
            assert (tests["ALL"]["windows"],tests["ALL"]["returns"])==(n,returns)
            assert (a["EXACT"]["observed"],a["DISTINCT"]["observed"])==((44,64),(129,170))[i]
        views[v]=dict(words=len(rows),ledger=book,panels=tests)
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    from random import Random

    rng=Random(2173)
    for _ in range(192):
        stock=[rng.choice(("aba","aca","bba","bca","bbc","bcc")) for _ in range(rng.randrange(2,12))]
        another=[rng.choice(("aba","aca","bba","bca","bbc","bcc")) for _ in range(rng.randrange(1,12))]
        counts=[pair_counts(stock,stock,True,audit) for audit in (False,True)]
        assert counts[0]==counts[1]
        counts=[pair_counts(stock,another,False,audit) for audit in (False,True)]
        assert counts[0]==counts[1]
    assert pair_counts(["aaa","aac"],["aaa","aac"],True,False)==(2,0,2)
    assert pair_counts(["aaa","aac"],["aaa","acc"],False,True)==(4,1,2)
    assert pair_counts(["aaaa","aaaa","bbbb"],["aaaa","aaaa","bbbb"],True,False)==(6,2,0)


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = "auditor" if audit else "producer"
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned))

    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        if peak >= 768*1024**2 or time.monotonic()-start >= HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")

    try:
        with (ROOT/out/f"{phase}_progress.jsonl").open("xb") as stream:
            def checkpoint(row):
                stream.write(encode(row))
                stream.flush()
                assert stream.tell()<1024**2
                budget()

            base.write(f"{out}/{phase}_source_journal.json",dict(
                path=path,sha256=digest,role="OWNED_INVENTED" if owned else "DERIVED_E008_TRAIN_ONLY"))
            consumed.append(path)
            raw = markers.edits.read_archive(path,digest,True)
            result = evaluate(raw,split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<8*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json",dict(
            freeze=freeze,error_type=type(error).__name__,error=str(error),consumed=consumed,
            remaining_passes_retired=True,elapsed=time.monotonic()-start,peak_working_set_bytes=peak))
        raise


def fixture():
    from tools import E2159

    alphabet="abcdefghijklmnopqrstuvwxyz"
    literal=dict(zip(alphabet,("A"+c for c in "123456789abcdefghijklmnopq"),strict=True))
    for row,split,folds in variant.fixture():
        tokens,units,spans=(row[k].copy() for k in ("tokens","units","spans"))
        line=int(row["locus_id"].rsplit(".",1)[-1])
        even=("abca","abcg","bbbbc") if line%2==0 else ("xvud","xvuh","aardf")
        interior = 0
        for i in range(1,len(tokens)):
            if E2159.whole.prior.prefix.role(i,len(tokens))!="INTERIOR":
                continue
            w=even[(0,2,1,2)[interior%4]]
            interior += 1
            raw=[literal[c] for c in w]
            tokens[i],units[i]=w,raw
            spans[i]=[dict(start=j,end=j+1,code=k,rule_line=1) for j,k in enumerate(raw)]
        yield row | dict(tokens=tokens,units=units,spans=spans),split,folds


def owned():
    folder = OUT+"/owned/"+str(time.time_ns())
    base.write(folder+"/started.json",dict(source_payload_reads=0,protected_payload_reads=0))
    try:
        qualify()
        p=folder+"/invented.jsonl.gz"
        with gzip.open(ROOT/p,"xb") as stream:
            for row,split,folds in fixture():
                stream.write(encode(row))
        digest=base.sha(p)
        run_once(p,digest,split,folds,folder,False,"0"*40,True)
        floor.verify_producer_receipt(folder,"0"*40,p)
        receipt=run_once(p,digest,split,folds,folder,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        z=base.readgz(folder+"/producer.json.gz")
        assert all(v["panels"]["ALL"]["scopes"]["BLOCK4"]["DISTINCT"]["test"]["status"]=="POSITIVE"
                   for v in z["views"].values())
    except BaseException as error:
        base.write(folder+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),source_payload_reads=0,protected_payload_reads=0))
        raise
    base.write(folder+"/qualification.json",dict(status="PASS",source_payload_reads=0,
        protected_payload_reads=0,complete=receipt,checks=["384 finite same-cell and distinct-cell probability checks",
        "immutable all, within and crossing geometry replay",
        "complete invented planted local-inventory residual in both recorded views"]))
    print(folder+"/qualification.json")


def main():
    if sys.argv[1:]==["--owned"]:
        owned()
        return
    assert "--freeze-commit" in sys.argv
    freeze=sys.argv[sys.argv.index("--freeze-commit")+1]
    reg=base.load(REG)
    assert reg["source"]==SOURCE and not (SOURCE.keys() & reg["bindings"].keys())
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"]=="PASS"
    assert len(freeze)==40 and subprocess.check_output(
        ["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(["git","show",f"{freeze}:{p}"],cwd=ROOT)).hexdigest()==base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS",json.dumps(dict(phase_started=False)))
        return
    split,folds=markers.aligned.edit.coverage.setup.layout_metadata()
    audit="--audit" in sys.argv
    phase="auditor" if audit else "producer"
    assert not (ROOT/OUT/f"{phase}_started.json").exists()
    path,digest=next(iter(SOURCE.items()))
    if audit:
        floor.verify_producer_receipt(OUT,freeze,path)
    print(json.dumps(run_once(path,digest,split,folds,OUT,audit,freeze)))


if __name__=="__main__":
    main()
