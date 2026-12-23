"""Forecast documented expansion fragments using only unpaired written spellings."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2039 as known, E1989 as historical

base,page,encode,roles=known.base,known.page,known.encode,known.roles
edits=known.replacement
archive=known.history.historical.historical
fold_for=historical.history.control.history_fold
SOURCE=known.SOURCE
OUT="results/E2045"
REG="data/metadata/E2045_registration.json"
PROTOCOL="experiments/E2045_UNPAIRED_EXPANSION_FORECAST_PROTOCOL.md"
CODE="tools/E2045.py"
HARD_SECONDS=420
ALPHA=4
MARGIN=F(1,50)
MODELS=("BASE","RAW","ADJUSTED")



def matching_index(words):
    fragments=defaultdict(Counter)
    shape=defaultdict(Counter)
    pooled=Counter()
    for longer in sorted(words):
        n=len(longer)-1
        if n<2:
            continue
        for j in range(n):
            middle=longer[j:j+2]
            key=(n,j,longer[:j],longer[j+2:])
            fragments[key][middle]+=1
            shape[n,j][middle]+=1
            pooled[middle]+=1
    return fragments,shape,pooled


def emit_allowed(old,pair):
    return old not in pair


def fit(written,audit,budget):
    words=set(written)
    alphabet=frozenset("".join(words))
    assert alphabet
    pieces,shape,background=matching_index(words)
    counts=defaultdict(Counter)
    exposures=Counter()
    if audit:
        # Start with the short vocabulary and join each longer spelling to it.
        eligible=defaultdict(set)
        for word in words:
            if len(word)>=2:
                for j,c in enumerate(word):
                    eligible[len(word),j,word[:j],word[j+1:]].add(c)
        for i,w in enumerate(sorted(words)):
            if i%128==0:
                budget()
            n=len(w)-1
            if n<2:
                continue
            for j in range(n):
                pair=w[j:j+2]
                for old in eligible.get((n,j,w[:j],w[j+2:]),()):
                    key=(n,j,old)
                    exposures[key]+=1
                    if emit_allowed(old,pair):
                        counts[key][pair]+=1
    else:
        # Start with each short type's context and look up compatible longer ones.
        for i,w in enumerate(sorted(words)):
            if i%128==0:
                budget()
            n=len(w)
            if n<2:
                continue
            for j,old in enumerate(w):
                matches=pieces.get((n,j,w[:j],w[j+1:]))
                if matches:
                    key=(n,j,old)
                    exposures[key]+=matches.total()
                    counts[key].update({pair:c for pair,c in matches.items() if emit_allowed(old,pair)})
    return words,alphabet,pieces,shape,background,counts,exposures


def population(model,word,j):
    words,alphabet,pieces,shape,pool,counts,exposures=model
    old=word[j]
    key=(len(word),j,old)
    seen=word in words
    raw=counts.get(key,Counter()).copy()
    exposed=exposures.get(key,0)
    if seen:
        local=pieces.get((len(word),j,word[:j],word[j+1:]),Counter())
        exposed-=local.total()
        for pair,c in local.items():
            if emit_allowed(old,pair):
                raw[pair]-=c
    assert min(raw.values(),default=0)>=0 and raw.total()<=exposed
    at=shape.get(key[:2])
    assert at or (exposed==0 and raw.total()==0)
    events=at or pool
    variants={pair:n for pair,n in events.items() if emit_allowed(old,pair)}
    labels=(len(alphabet)-int(old in alphabet))**2+1
    assert labels>len(variants)
    return variants,raw,exposed,events.total() or 1,labels,not seen


def normalized(model,word,j,audit):
    variants,raw,exposed,n,labels,unseen=population(model,word,j)
    unlisted=labels-len(variants)
    weights={}
    for pair,c in sorted(variants.items()):
        baseline=labels*c+1
        l=ALPHA+raw[pair]
        if audit:
            expectation=F(exposed*c,n)
            first=F(l,ALPHA)
            second=l/(ALPHA+expectation)
        else:
            first=F(l,ALPHA)
            second=F(l*n,ALPHA*n+exposed*c)
        weights[pair]=(F(baseline),baseline*first,baseline*second)
    totals=tuple(unlisted+sum(w[i] for w in weights.values()) for i in range(3))
    leaders=[]
    for m in range(3):
        best=max((row[m] for row in weights.values()),default=F(1))
        at=[k for k,row in weights.items() if row[m]==best]
        leaders.append(at[0] if best>1 and len(at)==1 else None)
    informative=(any(a[1]!=a[0] for a in weights.values()),
                 any(a[2]!=a[0] for a in weights.values()))
    assert all(z>0 for z in totals)
    return dict(weights=weights,norms=totals,leaders=leaders,informative=list(informative),
                unseen=unseen,labels=labels)


def predict(model,row,audit,cache):
    status,n,_,_,j,_=known.location(row,audit)
    if status!="EXACT_MARKER":
        return None
    a=row["facs"]
    b=row["dipl"][j:j+2]
    assert len(b)==2 and a[j] not in b and len(a)==n
    key=a,j,b
    if key in cache:
        return cache[key]
    result=normalized(model,a,j,audit)
    listed=all(c in model[1] for c in b)
    weights=result["weights"].get(b,(F(1),)*3)
    observed=[float(w/n) for w,n in zip(weights,result["norms"],strict=True)]
    assert min(observed)>0 and max(observed)<=1
    top=[0 if leader is None else 1 if leader==b else 2 for leader in result["leaders"]]
    assert listed or 1 not in top
    scored=[j in (0,n-1),result["unseen"],listed,result["informative"],observed,top]
    cache[key]=scored
    return scored



def source_projection(raw,checkpoint,budget,owned):
    written=defaultdict(set)
    marked=defaultdict(list)
    identities=defaultdict(sha256)
    seen=set()
    counts=Counter()
    last=-1
    for i,line in enumerate(raw.splitlines()):
        if i%2048==0:
            checkpoint(dict(stage="REGISTERED_RECORDS",records=i))
        row=json.loads(line)
        page_id=row["page_event_path"] or ""
        rid,start=row["record_id"],row["byte_start"]
        assert start>last and rid not in seen
        last=start
        seen.add(rid)
        identities[page_id].update(line+b"\n")
        status=row["status"]
        counts[status]+=1
        if status=="excluded":
            assert row["reason"]
            continue
        assert status=="accepted" and page_id and row["line_event_path"]
        word=row["facs"]
        assert isinstance(word,str) and word
        written[page_id].add(word)
        kind=row["class"]
        counts[kind]+=1
        if kind=="marked_changed":
            marked[page_id].append(line)
        elif kind!="unchanged":
            assert kind=="marked_unchanged"
        budget()
    if not owned:
        assert dict(counts)==known.hist.EXPECTED and len(written)==123
    manifest={p:h.hexdigest() for p,h in identities.items()}
    return written,marked,manifest,dict(counts)


def head_events(cases,mode):
    return dict(correct=sum(row[5][mode]==1 for row in cases),wrong=sum(row[5][mode]==2 for row in cases),
                abstain=sum(row[5][mode]==0 for row in cases))


def scoring_panel(ledger,novel,seed,audit):
    cohort={p:[r for r in book.values() if r[1] or not novel] for p,book in ledger.items()}
    cohort={p:xs for p,xs in cohort.items() if xs}
    total=sum(len(rows) for rows in cohort.values())
    heads={name:{field:sum(head_events(rows,j)[field] for rows in cohort.values())
                 for field in ("correct","wrong","abstain")} for j,name in enumerate(MODELS)}
    assert all(sum(x.values())==total for x in heads.values())
    contrasts={}
    for i,(name,left,right) in enumerate((("ADJ_BASE",2,0),("RAW_BASE",1,0),("ADJ_RAW",2,1))):
        def variable(r):
            return r[3][left-1] or (right>0 and r[3][right-1])
        page_counts={p:sum(variable(r) for r in rows) for p,rows in cohort.items()}
        supp=dict(cases=total,pages=len(cohort),informative=sum(page_counts.values()),
                  informative_pages=sum(n>0 for n in page_counts.values()))
        supp["passes"]=total>=100 and len(cohort)>=25 and supp["informative"]>=100 and supp["informative_pages"]>=25
        endpoint=contrasts[name]=dict(support=supp,status="UNASSESSABLE")
        if not supp["passes"]:
            continue
        scores={}
        for p,rows in cohort.items():
            vals=[log2(r[4][left]/r[4][right]) for r in rows]
            point=F(fsum(vals)/len(rows))
            scores[p]=[point,point]
        effect=roles.statistic(scores,seed+i,audit,MARGIN)
        endpoint.update(effect=effect,status=edits.decision(effect))
    return dict(cases=total,pages=len(cohort),top1=heads,
                other=sum(not r[2] for rows in cohort.values() for r in rows),
                contrasts=contrasts)


def evaluate(raw,audit,budget,checkpoint,owned):
    written,marked,ids,counts=source_projection(raw,checkpoint,budget,owned)
    folds={page_id:fold_for(page_id) for page_id in written}
    ledger,binding={},{}
    for f in sorted(set(folds.values())):
        fit_pages=sorted(page_id for page_id,k in folds.items() if f!=k)
        test_pages=sorted(page_id for page_id,k in folds.items() if f==k)
        assert not (set(fit_pages)&set(test_pages))
        model=fit(set().union(*(written[p] for p in fit_pages)),audit,budget)
        trained,alphabet,_,_,_,_,_=model
        binding[str(f)]=dict(training_pages=fit_pages,held_pages=test_pages,
            written_types=len(trained),alphabet_count=len(alphabet),fit_sha=sha256(encode(sorted(trained))).hexdigest())
        checkpoint(dict(stage="WRITTEN_ONLY_FIT",fold=f,types=len(trained),pages=len(fit_pages)))
        cache={}
        for page_id in test_pages:
            result=ledger[page_id]={}
            for line in marked.get(page_id,()):
                row=json.loads(line)
                # Only this held scoring path reads the documented expansion.
                case=predict(model,row,audit,cache)
                if case is not None:
                    key=sha256(encode([row["record_id"],row["byte_start"]])).hexdigest()
                    result[key]=case
                budget()
            checkpoint(dict(stage="MARKED_PAGE_SCORED",page=page_id,fold=f,cases=len(result)))
    total=sum(len(x) for x in ledger.values())
    edges=sum(r[0] for book in ledger.values() for r in book.values())
    if not owned:
        assert (total,edges,sum(bool(x) for x in ledger.values()))==(9231,6105,123)
    reviews={which:scoring_panel(ledger,novel,2045000+10*i,audit)
             for i,(which,novel) in enumerate((("ALL",False),("UNSEEN",True)))}
    main=reviews["ALL"]["contrasts"]
    picked=main["ADJ_BASE"]["status"]
    outcome=("ADJUSTED_SIGNAL" if picked=="POSITIVE" else "ADJUSTED_LOSS" if picked=="NEGATIVE" else picked)
    return dict(outcome=outcome,ledger=ledger,counts=counts,source_manifest=ids,
        exact_pairs=total,edge_exact=edges,models=reviews,folds=binding,protected_access=False)



def plain(page_id,locus,index,word):
    return dict(record_id=f"owned-{index}",byte_start=index,page_event_path=page_id,
                line_event_path=locus,status="accepted", **{"class":"unchanged"},
                facs=word,dipl=word,outside_chunks=[word],spans=[])


def fixture():
    i=0
    for p in range(40):
        page_id=f"owned-{p:02d}"
        line=f"owned-line-{p:02d}"
        for word in ("lxa","mxa","nxa","lpqa","mpqa","npqa","kzza","rzza","szza"):
            yield plain(page_id,line,i,word)
            i+=1
        for _ in range(8):
            yield known.prior.example(page_id,line,i,[chr(0x400+p),"a"],[("x","pq")])
            i+=1


def qualify():
    words={"lxa","mxa","nxa","lpqa","mpqa","npqa","kzza","rzza","szza"}
    chance={"axa","bxa","cxa","dxa","apqa","bpqa","cyza","dyza"}
    for audit in (False,True):
        model=fit(words,audit,lambda:None)
        raw=normalized(model,"txa",1,audit)
        assert raw["unseen"] and raw["informative"]==[True,True]
        assert raw["leaders"]==[None,"pq","pq"]
        assert population(model,"txa",1)[2]==3
        prob=tuple(x/n for x,n in zip(raw["weights"]["pq"],raw["norms"],strict=True))
        assert prob[1]>prob[0] and prob[2]>prob[0]
        old=normalized(model,"lxa",1,audit)
        dropped=normalized(fit(words-{"lxa"},audit,lambda:None),"lxa",1,audit)
        assert old["norms"]==dropped["norms"] and old["weights"]==dropped["weights"]
        chance_fit=normalized(fit(chance,audit,lambda:None),"txa",1,audit)
        assert all(row[0]==row[2] for row in chance_fit["weights"].values())
        assert chance_fit["norms"][0]==chance_fit["norms"][2]
        assert not chance_fit["informative"][1]
        queried=known.prior.example("test-page","test-line",0,["t","a"],[("x","pq")])
        target=predict(model,queried,audit,{})
        assert target[2] and target[5]==[0,1,1]
        unknown=known.prior.example("test-page","test-line",0,["t","a"],[("x","fg")])
        fallback=predict(model,unknown,audit,{})
        assert not fallback[2] and min(fallback[4])>0 and 1 not in fallback[5]
        assert scoring_panel({},True,2045000,audit)["contrasts"]["ADJ_BASE"]["status"]=="UNASSESSABLE"
        # Independently enumerate the complete label universe, including OTHER.
        alphabet=sorted(model[1]-{"x"})
        outputs=[None,*(x+y for x,y in product(alphabet,repeat=2))]
        assert len(outputs)==raw["labels"]
        for i,n in enumerate(raw["norms"]):
            assert sum(raw["weights"].get(z,(F(1),)*3)[i]/n for z in outputs)==1



def verify_producer_receipt(out, freeze, expected_path):
    receipt = base.load(f"{out}/producer_complete.json")
    assert receipt["freeze_commit"] == freeze and receipt["status"] == "COMPLETE"
    assert receipt["sources_consumed"] == [expected_path]
    assert not (ROOT / out / "producer_original_failure.json").exists()


def run_once(path, digest, out, audit, freeze, owned=False):
    phase = "auditor" if audit else "producer"
    start, peak, consumed = time.monotonic(), 0, []
    base.write(f"{out}/{phase}_started.json", dict(freeze=freeze, owned=owned))

    def budget():
        nonlocal peak
        peak = max(peak, page.working_set())
        if peak >= 764 * 1024**2 or time.monotonic() - start >= HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")

    try:
        with (ROOT / out / f"{phase}_progress.jsonl").open("xb") as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell() < 1024**2
                budget()

            base.write(f"{out}/{phase}_source_journal.json", dict(
                path=path, sha256=digest, role="OWNED_INVENTED" if owned else "DERIVED_E013_PAIRED_ONLY"))
            consumed.append(path)
            raw = archive.read(path,digest)
            result = evaluate(raw,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result)) < 4 * 1024**2
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic() - start, peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json", dict(
            freeze=freeze, error_type=type(error).__name__, error=str(error), consumed=consumed,
            remaining_passes_retired=True, elapsed=time.monotonic() - start, peak_working_set_bytes=peak))
        raise


def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0))
    try:
        qualify()
        p=out+"/invented.jsonl.gz"
        with gzip.open(ROOT/p,"xb") as f:
            for r in fixture():
                f.write(encode(r))
        digest = base.sha(p)
        run_once(p,digest,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,p)
        receipt = run_once(p,digest,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert result["outcome"]=="ADJUSTED_SIGNAL"
        assert result["models"]["UNSEEN"]["contrasts"]["ADJ_BASE"]["status"]=="POSITIVE"
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["exact positive and chance-level forecast controls",
                "blind absent type, query subtraction, complete support and explicit unseen output",
                "opposed blind join order and both full invented archive paths",
                "real owned receipt and output completion"]))
    print(out+"/qualification.json")


def main():
    if sys.argv[1:] == ["--owned"]:
        owned()
        return
    assert "--freeze-commit" in sys.argv
    freeze = sys.argv[sys.argv.index("--freeze-commit") + 1]
    reg = base.load(REG)
    assert reg["source"] == SOURCE and not (SOURCE.keys() & reg["bindings"].keys())
    assert all(base.sha(p) == h for p, h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"] == "PASS"
    assert len(freeze) == 40 and subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip() == freeze
    for p in (REG, PROTOCOL, CODE):
        assert sha256(subprocess.check_output(["git", "show", f"{freeze}:{p}"], cwd=ROOT)).hexdigest() == base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS", json.dumps(dict(phase_started=False)))
        return
    audit = "--audit" in sys.argv
    phase = "auditor" if audit else "producer"
    assert not (ROOT / OUT / f"{phase}_started.json").exists()
    if audit:
        verify_producer_receipt(OUT,freeze,next(iter(SOURCE)))
    r = run_once(*next(iter(SOURCE.items())),OUT,audit,freeze)
    print(json.dumps(r))


if __name__ == "__main__":
    main()
