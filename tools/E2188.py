"""Paired historical ordering under literal and base-attached candidate supports."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import permutations
from math import fsum, log2
from pathlib import Path
from unicodedata import category
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2112 as prior

base,page,encode = prior.base,prior.page,prior.encode
SOURCE,HARD_SECONDS,MARGIN = prior.SOURCE,prior.HARD_SECONDS,prior.MARGIN
OUT = "results/E2188"
REG = "data/metadata/E2188_registration.json"
PROTOCOL = "experiments/E2188_HISTORICAL_ATTACHED_MARK_PROTOCOL.md"
CODE = "tools/E2188.py"
PANELS = {"COMMON":(200,25),"AFFECTED":(60,20),"STABLE_ENDS":(150,15)}
ARMS = ("INTACT","RAW","INTACT_MINUS_RAW")
REASONS = ("short","leading_mark","cut_block_edge","capped","invariant","matched")


def blocks(word,audit):
    if audit:
        cuts = [i for i,c in enumerate(word) if category(c)[0]!="M"]+[len(word)]
        if cuts[0] != 0:
            return ()
        return tuple(word[a:b] for a,b in zip(cuts,cuts[1:]))
    out = []
    for c in word:
        if category(c).startswith("M"):
            if not out:
                return ()
            out[-1] += c
        else:
            out.append(c)
    return tuple(out)


def shapes(word,audit):
    groups = blocks(word,audit)
    if not groups:
        return "leading_mark",None
    by_end = {0:0}
    length = 0
    for i,g in enumerate(groups,1):
        length += len(g)
        by_end[length] = i
    assert length==len(word)
    if 2 not in by_end or length-2 not in by_end:
        return "cut_block_edge",None
    inner = groups[by_end[2]:by_end[length-2]]
    assert "".join(inner)==word[2:-2]
    inventories = tuple(sorted(inner)),tuple(sorted(word[2:-2]))
    counts = [prior.inventory.permutations_count(bag) for bag in inventories]
    if max(counts)>prior.MAX_ORDERS:
        return "capped",None
    if min(counts)<2:
        return "invariant",None
    return "matched",inventories


def model(weight,audit,budget):
    @lru_cache(maxsize=8192)
    def support(prefix, bag, suffix):
        expected = prior.inventory.permutations_count(bag)
        assert 2<=expected<=prior.MAX_ORDERS
        words = tuple(sorted({prefix+"".join(x)+suffix
                             for x in prior.inventory.multiset_orders(bag,audit)}))
        assert 1<=len(words)<=expected
        rows = [weight(w) for w in words]
        normal = []
        for column in zip(*rows,strict=True):
            top = max(column)
            terms = [2**(x-top) for x in column]
            norm = fsum(terms[::-1]) if audit else sum(terms)
            normal.append(top+log2(norm))
        budget()
        return words,normal

    def compare(word,bags):
        pairs = [support(word[:2],bag,word[-2:]) for bag in bags]
        a,b = (w for w,_ in pairs)
        assert set(a).issubset(b) and word in a
        if len(a)<2:
            return None
        seen = weight(word)
        scores = []
        for ws, normal in pairs:
            bits = [x-y for x,y in zip(seen,normal,strict=True)]
            assert max(bits)<1e-10
            scores.append(bits[1]-bits[0])
        if len(a)==len(b):
            assert a==b and scores[0]==scores[1]
        return tuple(scores),(len(a),len(b))
    return compare


def fit(rosters,build,audit,budget):
    counts=defaultdict(Counter)
    training = set(build)
    for p in sorted(rosters) if audit else build:
        for _,_,role,a,b in rosters[p]:
            counts[role].update((a,b))
    if audit:
        for p in sorted(rosters.keys()-training):
            for _,_,role,a,b in rosters[p]:
                counts[role].subtract((a,b))
    stock = {w for r in counts.values() for w,n in r.items() if n>0}
    models,evidence = {},{}
    for role,rows in sorted(counts.items()):
        native = +rows
        if native:
            weight,evidence[role] = prior.role_law(native,audit)
            models[role] = model(weight,audit,budget)
    return models,dict(roles=evidence,stock_sha256=sha256(encode(sorted(stock))).hexdigest(),
                       stock_size=len(stock))


def page_entry(rows,models,audit,budget):
    counts = Counter(dict.fromkeys(("unchanged",*REASONS),0))
    rows_out = []
    roster = sha256()
    for _,ident,role,written,expanded in rows:
        if written==expanded:
            counts["unchanged"] += 1
            continue
        assert len(written)==len(expanded)
        if len(written)<6:
            counts["short"] += 1
            continue
        x,y = (shapes(w,audit) for w in (written,expanded))
        blockers = [k for k in REASONS if k in (x[0],y[0]) and k!="matched"]
        if blockers:
            counts[blockers[0]] += 1
            continue
        before,after = models[role](written,x[1]),models[role](expanded,y[1])
        if before is None or after is None:
            counts["invariant"] += 1
            continue
        gains_a, counts_a = before
        gains_b, counts_b = after
        end_same = written[:2]==expanded[:2] and written[-2:]==expanded[-2:]
        changed = counts_a[0] != counts_a[1] or counts_b[0] != counts_b[1]
        rows_out.append([end_same, changed, *counts_a,*counts_b,*gains_a,*gains_b])
        roster.update(encode([ident,role,end_same,counts_a,counts_b]))
        counts["matched"] += 1
    assert counts.total()==len(rows)
    return dict(counts=dict(counts),words=len(rows),rows=rows_out,identity_sha256=roster.hexdigest())


def included(r,panel):
    return panel=="COMMON" or (r[1] if panel=="AFFECTED" else r[0])


def assess(book,panel,seed,audit):
    q={p:[r for r in v["rows"] if included(r,panel)] for p,v in book.items()}
    q={p:r for p,r in q.items() if r}
    count = sum(map(len,q.values()))
    limits=PANELS[panel]
    tests, levels = {},{}
    measures={
        "INTACT":lambda r:r[8]-r[6],
        "RAW":lambda r:r[9]-r[7],
        "INTACT_MINUS_RAW":lambda r:(r[8]-r[6])-(r[9]-r[7])
    }
    ok=count>=limits[0] and len(q)>=limits[1]
    for i,(arm,change) in enumerate(measures.items()):
        effect={p:fsum(map(change,rr))/len(rr) for p,rr in q.items()}
        tests[arm]=(prior.memory.infer(effect,seed+i,audit,MARGIN)
                    if ok else dict(status="UNASSESSABLE"))
    for i,arm in enumerate(ARMS[:2]):
        levels[arm] = [fsum(fsum(z[k+i] for z in rr)/len(rr)
                            for rr in q.values())/len(q) if q else None for k in (6,8)]
    return dict(pairs=count,pages=len(q),tests=tests,before_after=levels)


def evaluate(raw,audit,budget,checkpoint,owned):
    rosters,inventories,census,unassigned = prior.historical.intake(raw,audit,checkpoint,owned)
    eligible = {p for p,rows in rosters.items() if rows}
    pages=sorted(eligible,key=lambda p:(sha256(encode(p)).hexdigest(),p))
    book,fits={},{}
    for i in range(5):
        hold=pages[i::5]
        train=sorted(eligible-set(hold))
        assert hold and train and not set(hold)&set(book)
        models,proof = fit(rosters,train,audit,budget)
        slots=sum(len(rosters[p]) for p in train)
        assert sum(x["words"] for x in proof["roles"].values())==2*slots
        fits[str(i)]=dict(train=train,held=sorted(hold),slots=slots,proof=proof)
        checkpoint(dict(stage="FIT_SEALED",fold=i))
        for p in sorted(hold):
            record=page_entry(rosters[p],models,audit,budget)
            assert record["words"]-record["counts"]["unchanged"]==inventories[p]["counts"].get("treated_words",0)
            book[p]=record
            checkpoint(dict(stage="PAGE_COMPLETE",page=p,pairs=record["counts"]["matched"]))
    assert set(book)==eligible
    panels={p:assess(book,p,2188000+100*j,audit) for j,p in enumerate(PANELS)}
    return dict(outcome=panels["COMMON"]["tests"]["INTACT"]["status"],panels=panels,
                fits=fits,census=census,unassigned=unassigned,ledger=book,
                page_inventories=inventories,protected_access=False)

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
            raw = prior.intervention.previous.archive.read(path,digest)
            result = evaluate(raw,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result)) < 8 * 1024**2
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic() - start, peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json", dict(
            freeze=freeze, error_type=type(error).__name__, error=str(error), consumed=consumed,
            remaining_passes_retired=True, elapsed=time.monotonic() - start, peak_working_set_bytes=peak))
        raise

def qualify():
    prior.qualify()
    p = "abe\u0301cdz"
    q = "abe\u0301\u0308cdz"
    for audit in (False,True):
        assert blocks(q,audit)==("a","b","e\u0301\u0308","c","d","z")
        assert shapes("\u0301abcdef",audit)[0]=="leading_mark"
        assert shapes("a\u0301\u0308bcdez",audit)[0]=="cut_block_edge"
        for word,counts in ((p,(2,6)),(q,(2,24)),("abecdz",(2,2))):
            status,bags=shapes(word,audit)
            assert status=="matched"
            calc=model(lambda w:(0.,2.*("e\u0301" in w)),audit,lambda:None)
            scores,sizes=calc(word,bags)
            assert sizes==counts
            for i,bag in enumerate(bags):
                weights={word[:2]+"".join(order)+word[-2:] for order in permutations(bag)}
                total = sum(4 if "e\u0301" in w else 1 for w in weights)
                assert abs(scores[i]-log2((4 if "e\u0301" in word else 1)*len(weights)/total))<1e-12
            assert abs(scores[0])<1e-12
            assert scores[1]>.9 if word!= "abecdz" else scores==(0.,0.)


def fixture():
    i=0
    plain = prior.intervention.previous.plain
    marked = prior.intervention.known.prior.example
    for j in range(124):
        p=f"owned-{j:03d}"
        for l in range(38):
            line=f"line-{l:02d}"
            for word in ("primus","abe\u0301cdz","abccay","alefazo"):
                yield plain(p,line,i,word)
                i+=1
            for parts, abbr in (
                (("ab","cdz"),("e\u0301","e\u0308")),
                (("ab","ccz"),("x","y")),
                (("ab","efg"),("h","yz"))):
                yield marked(p,line,i,list(parts),[abbr])
                i+=1
            if l in (3,4):
                yield plain(p,line,i,"optional")|dict(status="excluded",reason="owned line exclusion")
                i+=1


def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0,protected_payload_reads=0))
    try:
        qualify()
        p=out+"/invented.jsonl.gz"
        with gzip.open(ROOT/p,"xb") as stream:
            for row in fixture():
                stream.write(encode(row))
        digest=base.sha(p)
        run_once(p,digest,out,False,"0"*40,True)
        prior.verify_producer_receipt(out,"0"*40,p)
        receipt=run_once(p,digest,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        z=base.readgz(out+"/producer.json.gz")
        assert z["panels"]["COMMON"]["pairs"]==124*36*2
        assert z["panels"]["AFFECTED"]["pairs"]==124*36
        assert z["panels"]["STABLE_ENDS"]["pages"]==124
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
            error=str(error),source_payload_reads=0,protected_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,
        protected_payload_reads=0,complete=receipt,checks=[
            "explicit legal sets for combining marks, two marks on one base, unchanged unmarked classes",
            "known planted raw-only support gain with actual original mark attachment",
            "both independently built full source-schema paths at predeclared support"]))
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
        prior.verify_producer_receipt(OUT,freeze,next(iter(SOURCE)))
    r = run_once(*next(iter(SOURCE.items())),OUT,audit,freeze)
    print(json.dumps(r))


if __name__ == "__main__":
    main()
