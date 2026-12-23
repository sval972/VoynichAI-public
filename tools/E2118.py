"""Test what same-width historical expansions do to recovering an ordinary cut."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2099 as historical

base,page,encode=historical.base,historical.page,historical.encode
intervention,memory=historical.intervention,historical.memory
SOURCE,MARGIN=historical.SOURCE,historical.MARGIN
START,STOP,SIZE=historical.START,historical.STOP,historical.ALPHABET_SIZE
HARD_SECONDS=240
OUT="results/E2118"
REG="data/metadata/E2118_registration.json"
PROTOCOL="experiments/E2118_HISTORICAL_WIDTH_ORDER_CUT_PROTOCOL.md"
CODE="tools/E2118.py"
PANELS={"EDITED":(200,25),"LOCAL_CHANGED":(150,15),"STOCK_MATCHED":(150,15)}
MODELS=("ONE","STOP2","CHOICE2","TWO")
CONTRASTS={"ADD_STOP":(3,2),"ADD_CHOICE":(3,1),"TWO_OVER_ONE":(3,0),
           "ONE_OVER_FAIR":(0,4),"TWO_OVER_FAIR":(3,4)}


def law(words,audit):
    target,edges,triple=Counter(),Counter(),Counter()
    for w,n in sorted(words.items()):
        tape=(START,*w,STOP)
        target.update({c:n*k for c,k in Counter(tape[1:]).items()})
        if audit:
            for j in range(1,len(tape)):
                edges[tape[j-1],tape[j]]+=n
                if j>=2:
                    triple[tape[j-2],tape[j-1],tape[j]]+=n
        else:
            for a,b in zip(tape,tape[1:]):
                edges[a,b]+=n
            for a,b,c in zip(tape,tape[1:],tape[2:]):
                triple[a,b,c]+=n
    first,second=Counter(),Counter()
    for (a,b),n in edges.items():
        first[a]+=n
    for (a,b,c),n in triple.items():
        second[a,b]+=n
    total=target.total()
    assert target[STOP]==words.total() and total>0

    @lru_cache(maxsize=40000)
    def probabilities(a,b,c):
        background=(target[c]+1/SIZE)/(total+1)
        one=(edges[b,c]+20*background)/(first[b]+20)
        two=(triple[a,b,c]+20*one)/(second[a,b]+20)
        assert 0.<min(one,two)<=max(one,two)<1.
        return one,two

    @lru_cache(maxsize=20000)
    def start(c):
        return log2(probabilities(START,START,c)[0])-log2(1-probabilities(START,START,STOP)[0])

    @lru_cache(maxsize=40000)
    def rows(a,b,c):
        one,two=probabilities(a,b,c)
        if c==STOP:
            return log2(one),log2(two),log2(one),log2(two)
        s1,s2=probabilities(a,b,STOP)
        if audit:
            one_cross=log2(one)+log2(1-s2)-log2(1-s1)
            two_cross=log2(two)+log2(1-s1)-log2(1-s2)
        else:
            one_cross=log2(one*(1-s2)/(1-s1))
            two_cross=log2(two*(1-s1)/(1-s2))
        return log2(one),one_cross,two_cross,log2(two)

    return start,rows,dict(words=words.total(),types=len(words),symbols=len(target)-1,
                           edge_cells=len(edges),triple_cells=len(triple))


def joint_odds(word,at,alternative,start,rows):
    def joint(k):
        terms=[]
        for text in (word[:k],word[k:]):
            tape=(START,*text,STOP)
            terms.append([start(text[0])]*4)
            terms.extend(rows(a,b,c) for a,b,c in zip(tape,tape[1:],tape[2:]))
        return [fsum(row[j] for row in terms) for j in range(4)]
    a,b=joint(at),joint(alternative)
    return tuple(x-y for x,y in zip(a,b,strict=True))


def local_odds(word,at,alternative,start,rows):
    def local(k):
        a,b,c,d=word[k-2:k+2]
        relevant=(rows(a,b,STOP),[start(c)]*4,rows(START,c,d),rows(a,b,c),rows(b,c,d))
        return tuple(fsum((w,x,y,-z,-r)) for w,x,y,z,r in zip(*relevant,strict=True))
    return tuple(x-y for x,y in zip(local(at),local(alternative),strict=True))


def score_odds(odds):
    return tuple(-log2(1+2**(-q)) if q>=0 else q-log2(1+2**q) for q in odds)


def fit(rosters,train,audit,budget):
    eligible=set(train)
    counts=Counter()
    for p in sorted(rosters) if audit else train:
        for _,_,role,a,b in rosters[p]:
            if role=="INTERIOR":
                counts.update((a,b))
    if audit:
        for p in sorted(rosters.keys()-eligible):
            for _,_,role,a,b in rosters[p]:
                if role=="INTERIOR":
                    counts.subtract((a,b))
                    assert counts[a]>=0 and counts[b]>=0
    counts=+counts
    stock=set(counts)
    start,transition,evidence=law(counts,audit)

    def score(s,at,other):
        assert 2<=min(at,other)<max(at,other)<=len(s)-2
        odds=local_odds if audit else joint_odds
        return score_odds(odds(s,at,other,start,transition))
    budget()
    return score,stock,evidence|dict(stock_sha256=sha256(encode(sorted(stock))).hexdigest())


def edit_page(rows,score,stock,budget):
    counts=Counter()
    observations=defaultdict(list)
    proof=sha256()
    for a,b in zip(rows,rows[1:]):
        counts["edges"]+=1
        if (a[2],b[2])!=("INTERIOR","INTERIOR"):
            counts["role"]+=1
            continue
        before=(a[3],b[3])
        after=(a[4],b[4])
        widths=list(map(len,before))
        assert widths==list(map(len,after))
        if min(widths)<2:
            counts["short"]+=1
            continue
        if widths[0]==widths[1]:
            counts["equal_width"]+=1
            continue
        if before==after:
            counts["untreated"]+=1
            continue
        counts["edited"]+=1
        budget()
        w,u="".join(before),"".join(after)
        assert len(w)==len(u)==sum(widths) and w!=u
        left,right=widths
        before_score=score(w,left,right)
        after_score=score(u,left,right)
        stable_two=all(w[k-2:k+2]==u[k-2:k+2] for k in widths)
        stable_one=all(w[k-1:k+1]==u[k-1:k+1] for k in widths)
        if stable_one:
            assert abs(before_score[0]-after_score[0])<1e-10
            counts["stable_one"]+=1
        if stable_two:
            assert stable_one and max(abs(v-z) for v,z in zip(before_score,after_score,strict=True))<1e-10
            counts["stable_two"]+=1
            # For unchanged local neighborhoods all law increments cancel identically.
            after_score=before_score
        else:
            counts["local_changed"]+=1
        matched=all(sum(t in stock for t in original)==sum(t in stock for t in (s[:right],s[right:]))
                    for original,s in ((before,w),(after,u)))
        point=(before_score,after_score)
        observations["EDITED"].append(point)
        if not stable_two:
            observations["LOCAL_CHANGED"].append(point)
        if matched:
            observations["STOCK_MATCHED"].append(point)
            counts["stock_matched"]+=1
        proof.update(encode([a[1],b[1],widths,sha256(encode([before,after])).hexdigest(),int(stable_two),
                             int(stable_one),int(matched)]))
    assert counts["edges"]==sum(counts[k] for k in ("role","short","equal_width","untreated","edited"))
    assert counts["edited"]==counts["stable_two"]+counts["local_changed"] and counts["stable_two"]<=counts["stable_one"]
    panels={}
    for tag in PANELS:
        points=observations[tag]
        n=len(points)
        t0=[fsum(a[k] for a,_ in points) for k in range(4)]
        t1=[fsum(b[k] for _,b in points) for k in range(4)]
        assert all(x<=1e-10 for x in (*t0,*t1))
        panels[tag]=dict(n=n,before=[*t0,-float(n)],after=[*t1,-float(n)])
    return dict(all_words=len(rows),counts={k:counts[k] for k in ("edges","role","short","equal_width","untreated",
                "edited","stable_one","stable_two","local_changed","stock_matched")},panels=panels,
                identity_sha256=proof.hexdigest())


def assess(book,panel,seed,audit):
    active={g:r["panels"][panel] for g,r in book.items() if r["panels"][panel]["n"]}
    n,groups=sum(v["n"] for v in active.values()),len(active)
    n_min,g_min=PANELS[panel]
    valid=n>=n_min and groups>=g_min
    tests={}
    for j,(name,(plus,minus)) in enumerate(CONTRASTS.items()):
        def level(row,version):
            return (row[version][plus]-row[version][minus])/row["n"]
        delta={g:level(r,"after")-level(r,"before") for g,r in active.items()}
        tests[name]=dict(test=memory.infer(delta,seed+j,audit,MARGIN) if valid else dict(status="UNASSESSABLE"),
                         before=fsum(level(r,"before") for r in active.values())/groups if groups else None,
                         after=fsum(level(r,"after") for r in active.values())/groups if groups else None)
    return dict(support=dict(slots=n,groups=groups,passes=valid),tests=tests)


def evaluate(raw,audit,budget,checkpoint,owned):
    rosters,inventories,census,unassigned=historical.intake(raw,audit,checkpoint,owned)
    eligible={p for p,slot in rosters.items() if slot}
    ordered=sorted(eligible,key=lambda p:(sha256(encode(p)).hexdigest(),p))
    folds=[ordered[i::5] for i in range(5)]
    assert all(folds)
    book,records={},{}
    for i,hold in enumerate(folds):
        train=sorted(eligible-set(hold))
        scorer,stock,evidence=fit(rosters,train,audit,budget)
        size=sum(len(rosters[p]) for p in train)
        records[str(i)]=dict(train=train,held=sorted(hold),train_slots=size,fit=evidence)
        checkpoint(dict(stage="FIT_SEALED",fold=i,train_slots=size))
        for p in sorted(hold):
            assert p not in book
            result=edit_page(rosters[p],scorer,stock,budget)
            book[p]=result
            checkpoint(dict(stage="PAGE_COMPLETE",page=p,n=result["counts"]["edited"]))
    assert set(book)==eligible
    panels={k:assess(book,k,2118000+100*j,audit) for j,k in enumerate(PANELS)}
    outcome=panels["EDITED"]["tests"]["ADD_STOP"]["test"]["status"]
    return dict(outcome=outcome,panels=panels,fits=records,ledger=book,page_inventories=inventories,
                census=census,unassigned=unassigned,protected_access=False)


def qualify():
    fitwords=Counter({"abab":30,"aacbb":50,"bbaa":20,"abca":20,"acbaa":50,"abababa":15})
    for audit in (False,True):
        start,rows,_=law(fitwords,audit)
        for word,at,other in (("abbacbababaac",5,8),("abbaΩbababb",4,7),("abababab",2,6)):
            a=joint_odds(word,at,other,start,rows)
            b=local_odds(word,at,other,start,rows)
            assert max(abs(x-y) for x,y in zip(a,b,strict=True))<1e-11
            assert max(abs(x+y) for x,y in zip(b,local_odds(word,other,at,start,rows),strict=True))<1e-11
            assert max(abs(2**x+2**y-1) for x,y in zip(score_odds(b),score_odds(tuple(-q for q in b)),strict=True))<1e-12
        before,after="abbacbababaac","aΩbacbababaab"
        assert local_odds(before,5,8,start,rows)==local_odds(after,5,8,start,rows)
        assert local_odds("abbacbababaac",5,8,start,rows)!=local_odds("abbbcbbbabaaa",5,8,start,rows)
        # Check the two guards using fully admissible paired input roles.
        assert assess({},"EDITED",2118000,audit)["tests"]["ADD_STOP"]["test"]["status"]=="UNASSESSABLE"


def fixture():
    plain,marked=intervention.previous.plain,intervention.known.prior.example
    index=0
    for p in range(124):
        title=f"owned-{p:03d}"
        for l in range(70):
            line=f"line-{l:02d}"
            for w in ("primus","moran"):
                yield plain(title,line,index,w)
                index+=1
            if l%2==0:
                chunks=["a","bcdeh"] if l%4==0 else ["abab","eh"]
                yield marked(title,line,index,chunks,[("x","y")])
            else:
                yield plain(title,line,index,"ababyeh")
            index+=1
            for w in ("abca","cabaaa","tractum"):
                yield plain(title,line,index,w)
                index+=1
            yield marked(title,line,index,["ab","d"],[("c","qe")])
            index+=1
            if l in (3,4):
                yield plain(title,line,index,"optional") | dict(status="excluded",reason="owned line exclusion")
                index+=1


def verify_producer_receipt(out,freeze,expected):
    receipt=base.load(f"{out}/producer_complete.json")
    assert receipt["freeze_commit"]==freeze and receipt["status"]=="COMPLETE"
    assert receipt["sources_consumed"]==[expected]
    payload=f"{out}/producer.json.gz"
    assert receipt["outputs"]=={payload:base.sha(payload)}
    assert not (ROOT/out/"producer_original_failure.json").exists()


def run_once(path, digest, out, audit, freeze, owned=False):
    phase = "auditor" if audit else "producer"
    start, peak, consumed = time.monotonic(), 0, []
    base.write(f"{out}/{phase}_started.json", dict(freeze=freeze, owned=owned))

    def budget():
        nonlocal peak
        peak = max(peak, page.working_set())
        if peak >= 768 * 1024**2 or time.monotonic() - start >= HARD_SECONDS:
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
            raw = intervention.previous.archive.read(path,digest)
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
        path=out+"/invented.jsonl.gz"
        with gzip.open(ROOT/path,"xb") as f:
            for r in fixture():
                f.write(encode(r))
        digest=base.sha(path)
        run_once(path,digest,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,path)
        receipt=run_once(path,digest,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        a=base.readgz(out+"/producer.json.gz")
        assert a["panels"]["EDITED"]["support"]["passes"] and a["census"]["excluded"]==248
        assert a["census"]["width_changing"]==124*70
        assert len(a["ledger"])==124
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
            error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["same width inventory and paired complete versus local cut odds",
            "unchanged local neighborhoods cancel even with documented edits outside them",
            "full paired archive, untouched wider expansions and original accepted line gaps"]))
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
