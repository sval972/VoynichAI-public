"""Measure paired changes of across-line one-sign edit categories."""

from collections import Counter, defaultdict
from functools import cache
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

from tools import E1960 as historical

history=historical.history
base,page,encode,pairing=historical.base,historical.page,historical.encode,historical.pairing
SOURCE,FORMS=historical.SOURCE,historical.FORMS
OUT="results/E1973"
REG="data/metadata/E1973_registration.json"
PROTOCOL="experiments/E1973_HISTORICAL_EDIT_TRANSITIONS_PROTOCOL.md"
CODE="tools/E1973.py"
CATEGORIES=("EXACT","SUBSTITUTION","INSERT_DELETE","OTHER")


@cache
def classify(a,b,audit):
    if a==b:
        return 0
    n,m=len(a),len(b)
    if n==m:
        if audit:
            mask=[i for i,(left,right) in enumerate(zip(a,b,strict=True)) if left!=right]
            return 1 if len(mask)==1 else 3
        different=0
        for left,right in zip(a,b,strict=True):
            different+=left!=right
            if different>1:
                return 3
        return 1
    if abs(n-m)>1:
        return 3
    a,b=(a,b) if n<m else (b,a)
    if audit:
        return 2 if any(a==b[:i]+b[i+1:] for i in range(len(b))) else 3
    i=next((j for j,(x,y) in enumerate(zip(a,b)) if x!=y),len(a))
    return 2 if a[i:]==b[i+1:] else 3


def transition(rows,audit):
    counts=[[0]*len(CATEGORIES) for _ in CATEGORIES]
    support=0
    changed=0
    marked_transitions=[[0]*len(CATEGORIES) for _ in CATEGORIES]
    def add(u,v,n):
        nonlocal support,changed
        a=classify(u[0],v[0],audit)
        b=classify(u[1],v[1],audit)
        edit=u[0]!=u[1] or v[0]!=v[1]
        assert edit or a==b
        counts[a][b]+=n
        if edit:
            marked_transitions[a][b]+=n
            changed+=n
            if a in (1,2) or b in (1,2):
                support+=n
    if audit:
        for a,b in combinations(rows,2):
            if a["locus"]!=b["locus"]:
                add(a["words"],b["words"],1)
    else:
        line_types=defaultdict(Counter)
        for r in rows:
            line_types[r["locus"]][tuple(r["words"])]+=1
        for u,v in combinations(line_types.values(),2):
            for a,n in u.items():
                for b,m in v.items():
                    add(a,b,n*m)
    pairs=sum(sum(r) for r in counts)
    assert pairs>=changed>=support and sum(sum(r) for r in marked_transitions)==changed
    classify.cache_clear()
    return dict(pairs=pairs,transitions=counts,marked_transitions=marked_transitions,
                touched=changed,support=support)


def original_page(records,fit,audit):
    lines=[{r["locus"] for j,r in records if j==i} for i in (0,1)]
    shape=[len(k) for k in lines]
    assert not lines[0]&lines[1]
    receipt=dict(lines=shape,paired_positions=len(records),eligible=min(shape)>=2)
    if not receipt["eligible"]:
        return receipt
    parts=[]
    for i in (0,1):
        all_rows=[r for j,r in records if j==i]
        accepted=[r for r in all_rows if all(w in b for w,b in zip(r["words"],fit,strict=True))]
        result=transition(accepted,audit)
        parts.append(result | dict(paired_selected=len(all_rows),paired_known=len(accepted),
            id_sha256=sha256(encode([r["id"] for r in accepted])).hexdigest(),
            changed_known=sum(a["words"][0]!=a["words"][1] for a in accepted)))
    return receipt | dict(parts=parts)


def compare(ledger,audit):
    records={}
    for name,record in ledger.items():
        d=[x for x in record.get("parts",()) if x["pairs"]]
        n=sum(x["pairs"] for x in d)
        if not n:
            continue
        m=[[sum(x["transitions"][i][j] for x in d) for j in range(4)] for i in range(4)]
        before=list(map(sum,m))
        after=[sum(m[i][j] for i in range(4)) for j in range(4)]
        c=[1000*(b-a)/n for a,b in zip(before,after,strict=True)]
        records[name]=dict(EXACT=c[0],SUBSTITUTION=c[1],INSERT_DELETE=c[2],
            ALL_ONE_EDIT=c[1]+c[2],INDEL_MINUS_SUBSTITUTION=c[2]-c[1])
    return {m:pairing.interval({g:d[m] for g,d in records.items()},1973000+i,audit,1)
            for i,m in enumerate(("EXACT","SUBSTITUTION","INSERT_DELETE","ALL_ONE_EDIT","INDEL_MINUS_SUBSTITUTION"))}


def evaluate(raw,audit,budget,checkpoint,owned):
    rows,lineage=history.paired_history(raw,audit,budget,owned)
    pages,_,folds=historical.source_frame(rows,budget)
    ledger={}
    for f in sorted(set(folds.values())):
        fits=[{r["words"][i] for r in rows if r["fold"]!=f} for i in range(len(FORMS))]
        for name,r in sorted(pages.items()):
            if folds[name]!=f:
                continue
            ledger[name]=original_page(r,fits,audit)
            checkpoint(dict(stage="HISTORICAL_EDIT_TRANSITIONS_PAGE",page=name,positions=len(r)))
            budget()
    indicated={p:sum(a["support"] for a in x.get("parts",())) for p,x in ledger.items()}
    n=sum(indicated.values())
    g=sum(k>0 for k in indicated.values())
    prefix="PAIRED_HISTORICAL_EDIT_TRANSITIONS_"
    result=dict(lineage=lineage,ledger=ledger,categories=CATEGORIES,
                support=dict(pairs=n,pages=g,passes=n>=200 and g>=25))
    if not result["support"]["passes"]:
        return result | dict(outcome=prefix+"UNASSESSABLE")
    effects=compare(ledger,audit)
    main=effects["INDEL_MINUS_SUBSTITUTION"]
    decision=("INDEL_RELATIVE_GAIN" if main["positive"] else
              "SUBSTITUTION_RELATIVE_GAIN" if main["negative"] else
              "EQUIVALENT" if all(effects[k]["equivalent"] for k in ("INDEL_MINUS_SUBSTITUTION",
                  "SUBSTITUTION","INSERT_DELETE")) else "OPEN")
    return result | dict(outcome=prefix+decision,comparison=effects)


def qualify():
    historical.qualify()
    for audit in (False,True):
        assert all(classify(a,b,audit)==c and classify(b,a,audit)==c for a,b,c in (
            ("aaaaa","aaaaa",0),("baaaa","aaaaa",1),("aaaaa","aaaaba",2),
            ("baaaa","aaaaab",3),("aaaaa","aaaabaa",3),("aaaab","aaaaba",2)))
        sample=[dict(locus="a",words=("abcdea","abcdeab")),dict(locus="b",words=("abcdeb","abcdeb"))]
        r=transition(sample,audit)
        assert r["pairs"]==1 and r["support"]==1 and r["transitions"][1][2]==1


def fixture():
    n=0
    for j in range(65):
        page_name="owned-edit-page-"+str(j)
        for line in range(12):
            for i in range(18):
                w="abcdea" if (i+line)%2 else "abcdeb"
                expansion="ab" if w[-1]=="a" else None
                yield historical.previous.rec(n,page_name,line,w,expansion)
                n+=1


def run_once(path,digest,out,audit,freeze,owned=False):
    phase="auditor" if audit else "producer"
    start,peak,consumed=time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak=max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<300
    try:
        with (ROOT/out/f"{phase}_progress.jsonl").open("xb") as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                budget()
            base.write(f"{out}/{phase}_source_journal.json",dict(path=path,sha256=digest,
                       role="DERIVED_E013_PAIRED_HISTORICAL"))
            consumed.append(path)
            raw=history.historical.historical.read(path,digest)
            result=evaluate(raw,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json",
            dict(freeze=freeze,error_type=type(error).__name__,error=str(error),consumed=consumed,
                 remaining_passes_retired=True,elapsed=time.monotonic()-start))
        raise


def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0))
    try:
        qualify()
        p=out+"/invented_historical.jsonl.gz"
        with gzip.open(ROOT/p,"xb") as f:
            for r in fixture():
                f.write(encode(r))
        for audit in (False,True):
            receipt=run_once(p,base.sha(p),out,audit,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert result['outcome']=='PAIRED_HISTORICAL_EDIT_TRANSITIONS_INDEL_RELATIVE_GAIN'
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,complete=receipt,
        checks=["paired marker projection","independent literal edit classes",
                "planted cross-line substitution-to-indel transition","both complete invented paths"]))
    print(out+"/qualification.json")


def main():
    if sys.argv[1:]==["--owned"]:
        owned()
        return
    freeze=sys.argv[sys.argv.index("--freeze-commit")+1]
    reg=base.load(REG)
    assert reg["source"]==SOURCE and not (SOURCE.keys()&reg["bindings"].keys())
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"]=="PASS"
    assert len(freeze)==40 and subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(["git","show",f"{freeze}:{p}"],cwd=ROOT)).hexdigest()==base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS")
        return
    print(json.dumps(run_once(*next(iter(SOURCE.items())),OUT,"--audit" in sys.argv,freeze)))


if __name__=="__main__":
    main()
