"""Test retention of the rest of a word across one changed edge flag."""
from collections import Counter,defaultdict
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(),1600))
from tools import E2170 as floor

SOURCE,VIEWS,HARD_SECONDS=floor.SOURCE,floor.VIEWS,floor.HARD_SECONDS
base,page,encode,markers=floor.base,floor.page,floor.encode,floor.markers
OUT="results/E2183"
REG="data/metadata/E2183_registration.json"
PROTOCOL="experiments/E2183_MARKER_CHANGE_WORD_RETENTION_PROTOCOL.md"
CODE="tools/E2183.py"
PANELS=("ALL","WITHIN_LINE","OPENING_Q","TERMINAL_Y")
MODELS=("PAGE","FRESH")
LIMITS={"ALL":(1000,120,20,25,12),"WITHIN_LINE":(400,60,12,18,8),
        "OPENING_Q":(600,60,12,18,8),"TERMINAL_Y":(600,60,12,18,8)}
MARGIN=Fraction(2,1000)


def transition(a,b,c):
    old,gap,new=map(floor.joint.shape,(a,b,c))
    if old[0]!=new[0] or gap in (old,new):
        return None
    differences=[i for i in (1,2) if old[i]!=new[i]]
    if len(differences)!=1:
        return None
    return differences[0],new


def candidates(anchor,target,marker,alphabet,audit):
    if audit:
        words={anchor[:i]+c+anchor[i+1:] for i,old in enumerate(anchor) for c in alphabet if old!=c}
        return tuple(sorted(w for w in words if floor.joint.shape(w)==target))
    position=0 if marker==1 else len(anchor)-1
    words=(anchor[:position]+s+anchor[position+1:] for s in alphabet if s!=anchor[position])
    return tuple(w for w in words if floor.joint.shape(w)==target)


def fitted(q,audit,budget):
    alphabet=tuple(sorted(floor.grouped.ALPHABET))

    @lru_cache(maxsize=8192)
    def alternatives(anchor,role,shape,marker):
        choices=candidates(anchor,shape,marker,alphabet,audit)
        assert choices
        amounts=[q(w,role) for w in choices]
        b=amounts[0][1]
        assert all(abs(z[1]-b)<1e-10 for z in amounts)
        mass=fsum(z[0] for z in amounts)
        assert 0<mass<=b+1e-12
        budget()
        return choices,min(1.,mass/b)

    return alternatives


def page_record(rows,score,audit,budget):
    pools=defaultdict(Counter)
    for r in rows:
        pools[r["role"],floor.joint.shape(r["word"])][r["word"]]+=1
    counts=Counter()
    observations=[]
    for a,b,c in floor.combinations_at_page(rows,audit):
        within=a["locus"]==b["locus"]==c["locus"]
        counts["ALL"]+=1
        counts["WITHIN_LINE"]+=within
        x,y,z=[r["word"] for r in (a,b,c)]
        case=transition(x,y,z)
        if case is None:
            continue
        marker,shape=case
        role=c["role"]
        choices,prob=score(x,role,shape,marker)
        pool=pools[role,shape]
        if audit:
            n=sum(n for word,n in pool.items()
                  if sum(u!=v for u,v in zip(x,word,strict=True))==1)
            hit=int(sum(u!=v for u,v in zip(x,z,strict=True))==1)
        else:
            n=sum(pool[w] for w in choices)
            hit=int(z in choices)
        assert hit or n<pool.total()
        assert not hit or n>0
        key=tuple((r["locus"],r["i"]) for r in (a,b,c))
        values=[within,marker,shape[marker],hit,n,pool.total(),prob,len(choices)]
        observations.append((key,values))
        budget()
    observations.sort(key=lambda x:x[0])
    return dict(words=len(rows),counts=dict(counts),rows=[v for _,v in observations],
                identity_sha256=sha256(encode([k for k,_ in observations])).hexdigest())


def includes(row,panel):
    if panel=="ALL":
        return True
    if panel=="WITHIN_LINE":
        return row[0]
    return row[1]==(1 if panel=="OPENING_Q" else 2)


def summarize(book,panel,seed,audit):
    field="WITHIN_LINE" if panel=="WITHIN_LINE" else "ALL"
    windows={g:sum(p["counts"].get(field,0) for p in pages.values()) for g,pages in book.items()}
    cases={g:[r for p in book[g].values() for r in p["rows"] if includes(r,panel)] for g,n in windows.items() if n}
    support0=(sum(windows.values()),sum(map(len,cases.values())),sum(bool(rr) for rr in cases.values()))
    direction=Counter(f"{'q' if r[1]==1 else 'y'}_{'GAIN' if r[2] else 'LOSS'}"
                      for rr in cases.values() for r in rr)
    observed=sum(r[3] for rr in cases.values() for r in rr)
    stats={}
    for i,model in enumerate(MODELS):
        informative=informative_groups=0
        expected=0.
        values={}
        for g,rr in cases.items():
            p=[float(Fraction(r[4],r[5])) if model=="PAGE" else r[6] for r in rr]
            n=sum(0<x<1.-1e-12 for x in p)
            informative+=n
            informative_groups+=n>0
            total=fsum(p)
            expected+=total
            values[g]=(sum(r[3] for r in rr)-total)/windows[g]
        ok=all(a>=b for a,b in zip((*support0,informative,informative_groups),LIMITS[panel],strict=True))
        stats[model]=dict(informative=informative,informative_groups=informative_groups,expected=expected,
                          test=floor.memory.infer(values,seed+i,audit,MARGIN) if ok else dict(status="UNASSESSABLE"))
    return dict(windows=support0[0],events=support0[1],event_groups=support0[2],observed=observed,
                directions=dict(direction),references=stats)


def verdict(views):
    states=[v["panels"]["ALL"]["references"]["PAGE"]["test"]["status"] for v in views.values()]
    if "UNASSESSABLE" in states:
        return "UNASSESSABLE_PAGE_PRIMARY"
    if states==["POSITIVE","POSITIVE"]:
        return "WORD_RETENTION_ACROSS_MARKER_CHANGE"
    if states==["NEGATIVE","NEGATIVE"]:
        return "CROSS_MARKER_RETENTION_DEPLETION"
    if states==["EQUIVALENT","EQUIVALENT"]:
        return "CROSS_MARKER_RETENTION_EQUIVALENT"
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
        fits,book={},{}
        for f in range(5):
            reserve=(f+1)%5
            trained={g for g in groups if folds[g] not in (f,reserve)}
            reserved={g for g in groups if folds[g]==reserve}
            held={g for g in groups if folds[g]==f}
            assert trained and reserved and held
            train=[r for r in rows if r["group"] in trained]
            q,_,proof=floor.joint.fitted(train,audit,budget)
            score=fitted(q,audit,budget)
            fits[str(f)]=dict(train=sorted(trained),reserved=sorted(reserved),held=sorted(held),
                              words=len(train),proof=proof)
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=f))
            for g in sorted(held):
                book[g]={p:page_record(rs,score,audit,budget) for p,rs in sorted(groups[g].items())}
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,pages=len(groups[g])))
        assert set(groups)==set(book)
        panels={p:summarize(book,p,2183000+1000*i+100*j,audit) for j,p in enumerate(PANELS)}
        assert panels["ALL"]["events"]==sum(panels[k]["events"] for k in ("OPENING_Q","TERMINAL_Y"))
        if not owned:
            assert panels["ALL"]["windows"]==(4514,12121)[i]
        views[v]=dict(words=len(rows),panels=panels,ledger=book,fits=fits)
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    from itertools import product

    alphabet=tuple("abqy")
    for n in range(1,5):
        shapes={(n,q,y) for q in (False,True) for y in (False,True) if n>1 or not (q and y)}
        for letters in product(alphabet,repeat=n):
            w="".join(letters)
            start=floor.joint.shape(w)
            for shape in shapes:
                diff=[i for i in (1,2) if start[i]!=shape[i]]
                if len(diff)==1:
                    first=candidates(w,shape,diff[0],alphabet,False)
                    assert first and first==candidates(w,shape,diff[0],alphabet,True)
    assert transition("qaba","def","aaba")== (1,(4,False,False))
    assert transition("abcy","def","abca")== (2,(4,False,False))
    assert transition("qaba","qaxa","aaba") is None
    assert transition("qaba","def","aaby") is None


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
    from tools import E2177 as inherited

    role=floor.grouped.prior.whole.prior.prefix.role
    mapping=dict(zip("abcdefghijklmnopqrstuvwxyz",("A"+c for c in "123456789abcdefghijklmnopq"),strict=True))
    repeat=Counter()
    gap="fgklmn"
    families=(("qibd","aibd"),("qicf","aicf"),("birwy","birws"),("cirpy","cirps"))
    pattern=tuple(w for a,b in families for _ in range(3) for w in (a,gap,b,gap))
    for row,split,folds in inherited.fixture():
        tokens,units,spans=(row[k].copy() for k in ("tokens","units","spans"))
        page_id=row["locus_id"].rsplit(".",1)[0]
        for i in range(1,len(tokens)):
            index=row["source"],page_id,role(i,len(tokens))
            w=pattern[repeat[index]%len(pattern)]
            repeat[index]+=1
            raw=[mapping[c] for c in w]
            tokens[i],units[i]=w,raw
            spans[i]=[dict(start=j,end=j+1,code=u,rule_line=1) for j,u in enumerate(raw)]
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
        assert receipt["status"]=="AUDIT_PASS" and receipt["outcome"]=="WORD_RETENTION_ACROSS_MARKER_CHANGE"
        z=base.readgz(folder+"/producer.json.gz")
        assert all(v["panels"]["OPENING_Q"]["events"] and v["panels"]["TERMINAL_Y"]["events"] for v in z["views"].values())
    except BaseException as error:
        base.write(folder+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),source_payload_reads=0,protected_payload_reads=0))
        raise
    base.write(folder+"/qualification.json",dict(status="PASS",source_payload_reads=0,
        protected_payload_reads=0,complete=receipt,checks=[
        "finite independent legal edge alternatives, including literal width one",
        "complete invented q and y distinct-marker paths with exact conditional page stocks",
        "both independent held phase forecasts and original role tapes"]))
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
