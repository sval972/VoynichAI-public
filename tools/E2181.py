"""Test literal sign availability in the intervening word of a one-symbol return."""
from collections import Counter,defaultdict
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(),1600))
from tools import E2177 as exact

floor,redraw=exact.floor,exact.redraw
SOURCE,VIEWS,HARD_SECONDS=floor.SOURCE,floor.VIEWS,floor.HARD_SECONDS
base,page,encode,markers=floor.base,floor.page,floor.encode,floor.markers
OUT="results/E2181"
REG="data/metadata/E2181_registration.json"
PROTOCOL="experiments/E2181_INTERVENING_SIGN_AVAILABILITY_PROTOCOL.md"
CODE="tools/E2181.py"
SCOPES=("PAGE","BLOCK4")
EVENTS=("ANY","FIRST","LAST")
PANELS=("ALL","WITHIN_LINE","NEW_TO_ANCHOR")
LIMITS={"ALL":(1000,40,14,24,12),
        "WITHIN_LINE":(400,20,10,12,7),
        "NEW_TO_ANCHOR":(1000,20,8,12,7)}
MARGIN=Fraction(1,1000)


def profile(word,sign):
    return [int(sign in word),int(sign==word[0]),int(sign==word[-1])]


def stock_counts(words,sign,audit):
    if audit:
        return [len(words),sum(sign in tuple(w) for w in words),
                sum(w[0]==sign for w in words),sum(w[-1]==sign for w in words)]
    any_sign=Counter(c for w in words for c in set(w))
    first=Counter(w[0] for w in words)
    last=Counter(w[-1] for w in words)
    return [len(words),any_sign[sign],first[sign],last[sign]]


def page_record(rows,audit,budget):
    order=sorted({(r["source_line_start"],r["locus"]) for r in rows})
    lines={k:i for i,k in enumerate(order)}
    pools=defaultdict(list)
    keys={}
    for r in rows:
        w=r["word"]
        line=lines[r["source_line_start"],r["locus"]]
        typed=r["role"],redraw.shape(w)
        dims=(("PAGE",0,typed),("BLOCK4",line//4,typed))
        keys[r["locus"],r["i"]]=dims
        for key in dims:
            pools[key].append(w)
    memo={}
    ledger=[]
    counts=Counter()
    for x,y,z in floor.combinations_at_page(rows,audit):
        a,b,c=(r["word"] for r in (x,y,z))
        within=x["locus"]==y["locus"]==z["locus"]
        counts["ALL"]+=1
        counts["WITHIN_LINE"]+=within
        if redraw.shape(a)!=redraw.shape(c) or redraw.shape(a)==redraw.shape(b):
            continue
        counts["returns"]+=1
        if a==c:
            counts["exact"]+=1
            continue
        i=redraw.change_site(a,c,audit)
        if i is None:
            continue
        counts["distinct"]+=1
        mark=c[i]
        p=profile(b,mark)
        pos=[]
        for key in keys[y["locus"],y["i"]]:
            k=key,mark
            if k not in memo:
                memo[k]=stock_counts(pools[key],mark,audit)
            stock=memo[k]
            assert all(n>0 if hit else n<stock[0] for hit,n in zip(p,stock[1:],strict=True))
            pos.append(stock)
        loc=tuple((r["locus"],r["i"]) for r in (x,y,z))
        ledger.append((loc,[within,mark not in a,p,*pos]))
        budget()
    ledger.sort(key=lambda x:x[0])
    assert len(ledger)==counts["distinct"]
    return dict(words=len(rows),counts=dict(counts),observations=[r for _,r in ledger],
                identity_sha256=sha256(encode([k for k,_ in ledger])).hexdigest())


def select(row,panel):
    if panel=="ALL":
        return True
    return row[0] if panel=="WITHIN_LINE" else row[1]


def summarize(book,panel,seed,audit):
    nkey="WITHIN_LINE" if panel=="WITHIN_LINE" else "ALL"
    numbers={g:sum(p["counts"].get(nkey,0) for p in pages.values()) for g,pages in book.items()}
    denominators={g:n for g,n in numbers.items() if n}
    views={g:[r for p in book[g].values() for r in p["observations"] if select(r,panel)]
           for g in denominators}
    windows=sum(denominators.values())
    variants=sum(map(len,views.values()))
    groups=sum(bool(x) for x in views.values())
    limit=LIMITS[panel]
    base_support=all(x>=y for x,y in zip((windows,variants,groups),limit[:3],strict=True))
    out={}
    for j,scope in enumerate(SCOPES):
        stats={}
        for i,event in enumerate(EVENTS):
            readout={}
            info_groups=variable=0
            observed=0
            predicted=Fraction()
            for g,rows in views.items():
                o=sum(r[2][i] for r in rows)
                p=sum((Fraction(r[3+j][i+1],r[3+j][0]) for r in rows),Fraction())
                count=sum(0<r[3+j][i+1]<r[3+j][0] for r in rows)
                info_groups+=count>0
                variable+=count
                observed+=o
                predicted+=p
                readout[g]=float((o-p)/denominators[g])
            ok=base_support and variable>=limit[3] and info_groups>=limit[4]
            tests=floor.memory.infer(readout,seed+10*j+i,audit,MARGIN) if ok else dict(status="UNASSESSABLE")
            stats[event]=dict(observed=observed,expected=(predicted.numerator,predicted.denominator),
                              informative=variable,informative_groups=info_groups,test=tests)
        out[scope]=stats
    hits=out["PAGE"]["ANY"]["observed"]
    assert hits==out["BLOCK4"]["ANY"]["observed"]
    return dict(windows=windows,variants=variants,variant_groups=groups,groups=len(denominators),
                literal_allows=hits,literal_excludes=variants-hits,scopes=out)


def verdict(views):
    primary=[v["panels"]["ALL"]["scopes"]["PAGE"]["ANY"]["test"]["status"] for v in views.values()]
    if "UNASSESSABLE" in primary:
        return "UNASSESSABLE_PRIMARY"
    if primary==["POSITIVE","POSITIVE"]:
        return "INTERVENING_SIGN_ENRICHMENT"
    if primary==["NEGATIVE","NEGATIVE"]:
        return "INTERVENING_SIGN_DEPLETION"
    if primary==["EQUIVALENT","EQUIVALENT"]:
        return "INTERVENING_SIGN_EQUIVALENCE"
    return "OPEN_OR_MIXED"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    assert floor.grouped.prior.whole.prior.prefix.role.__module__=="tools.E1711"
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    original=floor.grouped.input_rows(raw,entries,audit,budget)
    views={}
    for i,v in enumerate(VIEWS):
        rows=original[v]
        assert len(rows)==(5000,12676)[i]
        groups=defaultdict(lambda:defaultdict(list))
        for r in rows:
            groups[r["group"]][r["page"]].append(r)
        book={}
        totals=Counter()
        for g,pages in sorted(groups.items()):
            book[g]={p:page_record(rs,audit,budget) for p,rs in sorted(pages.items())}
            for p in book[g].values():
                totals.update(p["counts"])
            checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,pages=len(pages)))
        if not owned:
            assert tuple(totals[k] for k in ("ALL","returns","exact","distinct"))==(
                ((4514,315,44,64),(12121,936,129,170))[i])
        panels={k:summarize(book,k,2181000+1000*i+100*j,audit) for j,k in enumerate(PANELS)}
        assert panels["ALL"]["variants"]==totals["distinct"]
        views[v]=dict(words=len(rows),counts=dict(totals),ledger=book,panels=panels)
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    from itertools import product

    words=["aaa","aab","bab","bbb"]
    for n in range(1,5):
        for pool in product(words,repeat=n):
            for c in "abc":
                assert stock_counts(pool,c,False)==stock_counts(pool,c,True)
                prior=stock_counts(pool,c,False)
                for j in range(3):
                    assert sum(Fraction(profile(w,c)[j])-Fraction(prior[j+1],prior[0]) for w in pool)==0
    assert stock_counts(("acb","cab","bbc"),"c",False)==[3,3,1,1]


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
    role=floor.grouped.prior.whole.prior.prefix.role
    mapping=dict(zip("abcdefghijklmnopqrstuvwxyz",("A"+c for c in "123456789abcdefghijklmnopq"),strict=True))
    cursors=Counter()
    words=("aibd","ccfgh","aicd","bbfgh")
    for row,split,folds in exact.fixture():
        tokens,units,spans=(row[k].copy() for k in ("tokens","units","spans"))
        p=row["locus_id"].rsplit(".",1)[0]
        for i in range(1,len(tokens)):
            k=row["source"],p,role(i,len(tokens))
            w=words[cursors[k]%len(words)]
            cursors[k]+=1
            units_i=[mapping[c] for c in w]
            tokens[i],units[i]=w,units_i
            spans[i]=[dict(start=j,end=j+1,code=u,rule_line=1) for j,u in enumerate(units_i)]
        yield row | dict(tokens=tokens,units=units,spans=spans),split,folds


def owned():
    folder=OUT+"/owned/"+str(time.time_ns())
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
        assert receipt["status"]=="AUDIT_PASS" and receipt["outcome"]=="INTERVENING_SIGN_ENRICHMENT"
        z=base.readgz(folder+"/producer.json.gz")
        assert all(v["panels"]["ALL"]["literal_excludes"]==0 for v in z["views"].values())
    except BaseException as error:
        base.write(folder+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),source_payload_reads=0,protected_payload_reads=0))
        raise
    base.write(folder+"/qualification.json",dict(status="PASS",source_payload_reads=0,
        protected_payload_reads=0,complete=receipt,checks=[
        "finite exact zero reference under uniform middle-word choices",
        "complete independent original-role paths distinguish planted literal borrowing",
        "original window denominators and exact PAGE and local-block stock agreement"]))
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
