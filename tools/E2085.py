"""Compare higher-order and lexical choices with exact per-role bigrams fixed."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, pairwise
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2084 as prior_study

base,page,encode=prior_study.base,prior_study.page,prior_study.encode
bridge,markers=prior_study.bridge,prior_study.markers
inventory,prior,reference=prior_study.inventory,prior_study.prior,prior_study.reference
SOURCE,VIEWS=prior_study.SOURCE,prior_study.VIEWS
OUT="results/E2085"
REG="data/metadata/E2085_registration.json"
PROTOCOL="experiments/E2085_FIXED_BIGRAM_ASSIGNMENT_PROTOCOL.md"
CODE="tools/E2085.py"
HARD_SECONDS=240
GUARD=1e-9
TESTS=("TRIGRAM_FAIR","FULL_FAIR","TRIGRAM_FULL")


def bigrams(a,b):
    return Counter(e for w in (a,b) for e in pairwise(" "+w+" "))


def run_key(w,audit):
    q=prior.whole.typed(w,audit)
    return 0 if q is None else q[1]


def alternatives(a,b,p,q,stock,audit):
    cut=len(a)//2
    x,y=a[:cut]+b[cut:],b[:cut]+a[cut:]
    assert len(a)==len(b)==len(x)==len(y)>=5
    if (a,b)==(x,y):
        return "UNCHANGED",x,y
    if p==q:
        if x==y or (x in stock[p] and x not in (a,b)) or (y in stock[q] and y not in (a,b)):
            return "COLLISION",x,y
    elif (x in stock[p] and x!=a) or (y in stock[q] and y!=b):
        return "COLLISION",x,y
    same=(bigrams(a,b)==bigrams(x,y) if audit else
          a[cut-1]==b[cut-1] or a[cut]==b[cut])
    if not same:
        return "BIGRAM_MISMATCH",x,y
    if (run_key(a,audit),run_key(b,audit))!=(run_key(x,audit),run_key(y,audit)):
        return "RUN_MISMATCH",x,y
    assert bigrams(a,b)==bigrams(x,y)
    return "LEGAL",x,y


def trigram_model(rows,fit,audit):
    marks=prior.whole.INDEX
    # Existing EOS is also the first context sentinel.
    eos=prior.whole.EOS
    counts=defaultdict(Counter)
    for r in rows:
        word,role=r["word"],r["role"]
        tape=[eos,*(marks[c] for c in word),eos]
        for a,b,c in zip(tape,tape[1:],tape[2:]):
            counts[role,a,b][c]+=1
    fitted={}
    for (role,a,b),table in counts.items():
        raw=fit["base"][role]["trans"][b]
        denom=table.total()+20.
        weights=tuple((table[j]+20.*float(raw[j]))/denom for j in range(eos+1))
        assert min(weights)>0. and abs(fsum(weights)-1)<1e-12
        if audit:
            direct=tuple((table[j]/denom)+(20./denom)*float(raw[j]) for j in range(eos+1))
            assert max(abs(p-q) for p,q in zip(weights,direct,strict=True))<1e-14
            weights=direct
        fitted[role,a,b]=weights
    @lru_cache(maxsize=12000)
    def law(word,role):
        spec=fit["base"][role]
        tape=[eos,*(marks[c] for c in word),eos]
        init=log2(spec["p0"][tape[1]])
        steps=[log2(fitted.get((role,a,b),spec["trans"][b])[c]) for a,b,c in zip(tape,tape[1:],tape[2:])]
        return fsum([init,*steps])
    digest=sha256(encode([[list(key),sorted(r.items())] for key,r in sorted(counts.items())])).hexdigest()
    return law,dict(contexts=len(counts),digest=digest)


def assignment(a,b,x,y,roles,law,audit):
    if audit:
        old=fsum(law(w,r) for w in (a,b) for r,n in roles for _ in range(n))
        new=fsum(law(w,r) for w in (x,y) for r,n in roles for _ in range(n))
        return old-new
    return fsum(n*(law(a,r)+law(b,r)-law(x,r)-law(y,r)) for r,n in roles)


def group_choices(rows,widths,pure,full,tri,audit,budget):
    pages=defaultdict(lambda:defaultdict(Counter))
    for r in rows:
        pages[r["page"]][r["word"]][r["role"]]+=1
    stock={p:set(words) for p,words in pages.items()}
    groups=defaultdict(list)
    for p,words in sorted(pages.items()):
        for w,profile in sorted(words.items()):
            if len(w)>=5:
                key=(*widths[w],w.startswith("q"),w.endswith("y"),tuple(sorted(profile.items())))
                groups[key].append((p,w))
    counts=Counter()
    gains=[]
    movers=[0,0,0]
    pages_equal=0
    max_base=0.
    proof=sha256()
    for key,tape in sorted(groups.items()):
        roles=key[-1]
        for i,((p,a),(q,b)) in enumerate(combinations(tape,2)):
            if i%128==0:
                budget()
            state,x,y=alternatives(a,b,p,q,stock,audit)
            counts[state]+=1
            proof.update(encode([p,a,q,b,roles,state]))
            if state!="LEGAL":
                continue
            assert (a.startswith("q"),a.endswith("y"))==(x.startswith("q"),x.endswith("y"))
            assert (b.startswith("q"),b.endswith("y"))==(y.startswith("q"),y.endswith("y"))
            p_odds=assignment(a,b,x,y,roles,pure,audit)
            assert abs(p_odds)<=GUARD
            l_odds=assignment(a,b,x,y,roles,full,audit)
            t_odds=assignment(a,b,x,y,roles,tri,audit)
            t_gain=reference.probability(t_odds,audit)[1]
            l_gain=reference.probability(l_odds,audit)[1]
            gains.append((t_gain,l_gain,t_gain-l_gain))
            for j,d in enumerate((t_odds,l_odds,t_odds-l_odds)):
                movers[j]+=int(abs(d)>GUARD)
            max_base=max(max_base,abs(p_odds))
            pages_equal+=int(p==q)
    n=len(gains)
    assert counts["LEGAL"]==n
    stats=[fsum(row[i] for row in gains) for i in range(3)]
    return dict(words=len(rows),types=sum(map(len,pages.values())),census=dict(counts),legal=n,
                same_page=pages_equal,max_base=max_base,proof=proof.hexdigest(),moves=movers,score_sums=stats)


def assess(book,audit,seed):
    groups={g:r for g,r in book.items() if r["legal"]}
    n=sum(r["legal"] for r in groups.values())
    width=len(groups)
    cases={field:[r["moves"][i] for r in groups.values()] for i,field in enumerate(("trigram","full","different"))}
    report={k:[sum(z),sum(x>0 for x in z)] for k,z in cases.items()}
    ok=(n>=100 and width>=12 and report["trigram"][0]>=40 and report["trigram"][1]>=10 and
        report["full"][0]>=30 and report["full"][1]>=8 and report["different"][0]>=40 and report["different"][1]>=10)
    out=dict(tests={},support=dict(pairs=n,groups=width,moves=report,passes=ok),
             same_page=sum(r["same_page"] for r in groups.values()))
    for i,k in enumerate(TESTS):
        row=out["tests"][k]=dict(status="UNASSESSABLE")
        if ok:
            values={}
            for g,q in groups.items():
                z=F(str(q["score_sums"][i]))/q["legal"]
                values[g]=[z-reference.EPS,z+reference.EPS]
            e=inventory.roles.statistic(values,seed+i,audit,reference.MARGIN)
            status=inventory.replacement.decision(e)
            e["conservative_bounds"]=[float(F(q)) for q in e["conservative_bounds"]]
            e["packing_guard"]=float(F(e["packing_guard"]))
            row.update(status=status,effect=e)
    return out


def verdict(panels):
    top=[tuple(p["tests"][k]["status"] for k in TESTS) for p in panels]
    if all(a==d=="POSITIVE" for a,b,d in top):
        return "TRIGRAM_CHOICE_ADVANTAGE"
    if all(b=="POSITIVE" and d=="NEGATIVE" for a,b,d in top):
        return "FULL_CHOICE_ADVANTAGE"
    return "UNASSESSABLE" if any("UNASSESSABLE" in q for q in top) else "OPEN"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for vi,v in enumerate(VIEWS):
        record=entries[v]
        canonical,inverse={},{}
        for r in record.values():
            bridge.remember(zip(r["tokens"],r["units"],strict=True),canonical,inverse)
        widths={w:(len(w),len(z)) for w,z in canonical.items()}
        rows=prior.whole.project(record,audit,budget)
        assert len(rows)==(5000,12676)[vi]
        grouped=defaultdict(lambda:defaultdict(list))
        for r in rows:
            grouped[r["fold"]][r["group"]].append(r)
        ledger={}
        fits={}
        for k,queries in sorted(grouped.items()):
            train=[r for r in rows if r["fold"]!=k]
            fit,diag=prior.fit(train,audit,budget)
            seen={r["group"] for r in train}
            assert not seen&queries.keys()
            full=reference.word_law(fit,audit)
            pure,classes=prior_study.productive_law(fit,audit)
            tri,proof=trigram_model(train,fit,audit)
            fits[str(k)]=dict(seen=sorted(seen),held=sorted(queries),slots=len(train),
                              trigram=proof,classes=classes,full_fit=diag)
            for g,q in sorted(queries.items()):
                ledger[g]=group_choices(q,widths,pure,full,tri,audit,budget)
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,pairs=ledger[g]["legal"]))
        out=assess(ledger,audit,2085000+100*vi)
        views[v]=dict(panel=out,ledger=ledger,slots=len(rows),fits=fits)
    return dict(outcome=verdict([r["panel"] for r in views.values()]),views=views,
                source_policy_counts=policy,protected_access=False)


def qualify():
    for audit in (False,True):
        a,b="abcuv","dbdmn"
        state,x,y=alternatives(a,b,"a","b",{"a":{a},"b":{b}},audit)
        assert (state,x,y)==("LEGAL","abdmn","dbcuv")
        trip=lambda u,v:Counter(w[i:i+3] for w in (u,v) for i in range(len(w)-2))
        assert trip(a,b)!=trip(x,y) and bigrams(a,b)==bigrams(x,y)
        assert alternatives(a,b,"a","b",{"a":{a,x},"b":{b}},audit)[0]=="COLLISION"
        p,q="abixl","ebmxn"
        assert alternatives(p,q,"a","b",{"a":{p},"b":{q}},audit)[0]=="RUN_MISMATCH"
        assert abs(sum(reference.probability(z,audit)[0] for z in (.9,-.9))-1.)<1e-12
    assert verdict([assess({},True,1)]*2)=="UNASSESSABLE"


def verify_producer_receipt(out, freeze, expected_path):
    receipt = base.load(f"{out}/producer_complete.json")
    assert receipt["freeze_commit"] == freeze and receipt["status"] == "COMPLETE"
    assert receipt["sources_consumed"] == [expected_path]
    assert not (ROOT / out / "producer_original_failure.json").exists()


def run_once(path, digest, split, folds, out, audit, freeze, owned=False):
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
                path=path, sha256=digest, role="OWNED_INVENTED" if owned else "DERIVED_E008_TRAIN_ONLY"))
            consumed.append(path)
            raw = markers.edits.read_archive(path, digest, True)
            result = evaluate(raw, split, folds, audit, budget, checkpoint, owned)
        budget()
        assert len(encode(result)) < 8 * 1024**2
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
        front="afgklmnoprtuvwx"
        head="cdefghjklmnortv"
        last="abcefghjklmnoprstuvwxz"
        with gzip.open(ROOT/p,"xb") as f:
            for r,split,folds in prior.whole.fixture():
                rank=int(r["locus_id"].rsplit(".",1)[1])
                j0=sha256(r["locus_id"].encode()).digest()
                words=[]
                for j,_ in enumerate(r["tokens"]):
                    k=(j0[j%len(j0)]+rank+j)%len(front)
                    tail=last[(j0[(j+1)%len(j0)]+j)%len(last)]+last[(rank+5*j)%len(last)]
                    body="i" if j%7==6 else head[k]
                    words.append(front[k]+"b"+body+tail+last[k]*((rank+j)%4))
                units=[["A"+"123456789abcdefghijklmnopq"[ord(c)-ord("a")] for c in w] for w in words]
                spans=[[dict(start=i,end=i+1,code=u,rule_line=1) for i,u in enumerate(w)] for w in units]
                f.write(encode(r|dict(tokens=words,units=units,spans=spans)))
        digest=base.sha(p)
        run_once(p,digest,split,folds,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,p)
        receipt=run_once(p,digest,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert all(v["panel"]["support"]["passes"] for v in result["views"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["exact shared bigrams and changed trigrams",
            "legal orbit, collision, run and role checks with positive owned support",
            "full-volume independent normal paths and arithmetic normalization"]))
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
    split, folds = markers.aligned.edit.coverage.setup.layout_metadata()
    audit = "--audit" in sys.argv
    phase = "auditor" if audit else "producer"
    assert not (ROOT / OUT / f"{phase}_started.json").exists()
    if audit:
        verify_producer_receipt(OUT,freeze,next(iter(SOURCE)))
    r = run_once(*next(iter(SOURCE.items())), split, folds, OUT, audit, freeze)
    print(json.dumps(r))


if __name__ == "__main__":
    main()
