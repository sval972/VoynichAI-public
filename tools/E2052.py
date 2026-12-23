"""Test conditional same-page agreement of replaced units across disjoint line sets."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, product
from math import prod
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2034 as inventory, E2037 as invented
from tools import E2039 as geometry, E2051 as direction

base, page, encode = inventory.base, inventory.page, inventory.encode
bridge, ref, markers = inventory.bridge, inventory.ref, inventory.markers
SOURCE, VIEWS, MAPS = inventory.SOURCE, inventory.VIEWS, inventory.MAPS
OUT = "results/E2052"
REG = "data/metadata/E2052_registration.json"
PROTOCOL = "experiments/E2052_PAGE_MARKER_ASSIGNMENT_PROTOCOL.md"
CODE = "tools/E2052.py"
HARD_SECONDS = 240
ASSIGNMENTS = tuple(combinations(range(4), 2))
PAGE_ALIGNED = ((0, 1), (2, 3))


def replacement_marker(a, b, audit):
    if len(a) + 1 == len(b):
        short, long = a, b
    elif len(b) + 1 == len(a):
        short, long = b, a
    else:
        return None
    if direction.edits.deletions(short, long, audit):
        return None
    sites = geometry.indices(short, long, audit)
    assert len(sites) <= 1
    return short[sites[0]] if sites else None


def cross_part(target, widths, units, axis, budget, audit):
    form = units[axis]
    book = inventory.cells(target, widths, True)
    keys = sorted(book)

    @lru_cache(maxsize=32768)
    def marker(a, b):
        return replacement_marker(form[a], form[b], audit)

    def stock_markers(a, b):
        result = Counter()
        for word, count in a.items():
            for other, weight in b.items():
                unit = marker(word, other)
                if unit is not None:
                    result[unit] += count * weight
        return result

    every = 0
    observed = Counter()
    expected = defaultdict(F)
    for a,b in combinations(keys, 2):
        if a[0] == b[0]:
            continue
        left,right = book[a],book[b]
        pair_width = abs(a[axis + 1]-b[axis + 1]) == 1
        cross_n = all_n = 0
        whole, hit = Counter(), Counter()
        if audit:
            for (p, choices), (q, others) in product(left.items(),right.items()):
                size = choices.total() * others.total()
                all_n += size
                if p != q:
                    cross_n += size
                if pair_width:
                    for x,n in choices.items():
                        for y,m in others.items():
                            u = marker(x,y)
                            if u is not None:
                                whole[u] += n*m
                                if p != q:
                                    hit[u] += n*m
        else:
            x,y = (sum(t.values(), Counter()) for t in (left,right))
            all_n = x.total() * y.total()
            cross_n = all_n-sum(left[p].total()*right[p].total() for p in left.keys() & right.keys())
            if pair_width:
                whole = stock_markers(x,y)
                within = sum((stock_markers(left[p],right[p]) for p in left.keys() & right.keys()), Counter())
                assert all(within[u] <= whole[u] for u in within)
                hit = whole - within
        every += cross_n
        if pair_width and cross_n:
            assert whole.total() <= all_n and hit.total() <= cross_n
            observed.update(hit)
            for unit,n in whole.items():
                expected[unit] += F(n * cross_n, all_n)
        budget()
    assert observed.keys() <= expected.keys()
    return dict(observed=dict(sorted(observed.items())),
                expected={u:str(z) for u,z in sorted(expected.items())}, pairs=every)


def assigned(stocks, u, v, audit):
    if audit:
        # Explicitly choose the two part labels carrying u in all six allocations.
        weights = []
        for allocation in ASSIGNMENTS:
            weights.append(prod(row[u if j in allocation else v] for j,row in enumerate(stocks)))
        return sum(weights), sum(w for a,w in zip(ASSIGNMENTS,weights,strict=True) if a in PAGE_ALIGNED)
    au,av,bu,bv = ((x[u], x[v]) for x in stocks)
    same = au[0]*av[0]*bu[1]*bv[1] + au[1]*av[1]*bu[0]*bv[0]
    mix = (au[0]*av[1]+au[1]*av[0]) * (bu[0]*bv[1]+bu[1]*bv[0])
    return same+mix, same


def page_pair(rows, audit):
    actual = [Counter(x["observed"]) for x in rows]
    reference = [Counter({u:F(e) for u,e in r["expected"].items()}) for r in rows]
    total = prod(x.total() for x in actual)
    if not total:
        return dict(total=0, selected=0, forced=0, scored=0, success=0, expected="0", strata=[])
    labels = sorted(set().union(*actual))
    strata = []
    selected = forced = scored = success = 0
    expected = F()
    for u,v in combinations(labels,2):
        n,o = assigned(actual,u,v,audit)
        if not n:
            continue
        selected += n
        d,a = assigned(reference,u,v,audit)
        assert 0 <= o <= n and 0 <= a <= d and d > 0
        p = F(a,d)
        if p in (0,1):
            assert F(o,n) == p
            forced += n
        else:
            scored += n
            success += o
            expected += p*n
        strata.append([u,v,n,o,str(p)])
    assert selected == forced + scored and selected <= total
    return dict(total=total, selected=selected, forced=forced, scored=scored,
                success=success, expected=str(expected), strata=strata)


def assessment(ledger, m, audit, seed):
    summary, scores = {}, {}
    all_pairs = all_events = 0
    for g, book in ledger.items():
        parts = {p:[x[m] for x in rows] for p,rows in book.items()}
        for pair in parts.values():
            all_pairs += sum(p["pairs"] for p in pair)
            all_events += sum(sum(p["observed"].values()) for p in pair)
        usable = [(p,r) for p,r in sorted(parts.items()) if len(r)==2 and all(x["observed"] for x in r)]
        candidates = [[a,b,page_pair(x+y,audit)] for (a,x),(b,y) in combinations(usable,2)]
        data = [r for _,_,r in candidates]
        n = sum(r["scored"] for r in data)
        realized = sum(r["success"] for r in data)
        expected = sum((F(r["expected"]) for r in data), F())
        if n:
            value = 1000*(realized-expected)/n
            scores[g] = [value,value]
        summary[g] = dict(pairs=candidates, scored=n, successes=realized, expected=str(expected))
    all_ = [r for z in summary.values() for _,_,r in z["pairs"]]
    groups = len(scores)
    totals = {k:sum(r[k] for r in all_) for k in ("total","selected","forced","scored","success")}
    n_pairs = sum(r["scored"]>0 for r in all_)
    enough = groups>=10 and n_pairs>=10 and totals["scored"]>=100
    result = dict(status="UNASSESSABLE", groups=groups, eligible_page_pairs=len(all_),
                  scored_page_pairs=n_pairs, totals=totals, original_pairs=all_pairs,
                  replacement_events=all_events, comparisons=summary)
    if enough:
        effect = inventory.roles.statistic(scores, seed, audit, F(10))
        result.update(status=inventory.replacement.decision(effect),effect=effect)
    return result


def outcome(states):
    for status, label in (("POSITIVE","PAGE_AGREEMENT_EXCESS"), ("NEGATIVE","PAGE_AGREEMENT_DEFICIT"),
                          ("EQUIVALENT","ASSIGNMENT_EQUIVALENT")):
        if all(x==status for x in states):
            return label
    return "UNASSESSABLE" if "UNASSESSABLE" in states else "OPEN"


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for vi,v in enumerate(VIEWS):
        canonical,inverse = {},{}
        pages = defaultdict(lambda:defaultdict(list))
        for locus,row in sorted(entries[v].items()):
            bridge.remember(zip(row["tokens"],row["units"],strict=True),canonical,inverse)
            pages[row["group"]][row["page"]].extend(ref.half.span(locus,row["tokens"]))
        maps = ({w:tuple(w) for w in canonical},canonical)
        widths = {w:(len(w),len(x)) for w,x in canonical.items()}
        ledger, fits = {}, {}
        for f in sorted({folds[g] for g in pages}):
            fit = ref.hidden.WidthFit([x for g,b in pages.items() if folds[g]!=f
                                       for rows in b.values() for x in rows])
            fits[str(f)] = dict(familiar_types=len(fit.familiar),
                                familiar_sha=sha256(encode(sorted(fit.familiar))).hexdigest())
            for g,book in sorted(pages.items()):
                if folds[g]!=f:
                    continue
                dest = ledger[g] = {}
                for p,rows in sorted(book.items()):
                    sides = ref.parity.divide(rows,audit) or ()
                    admitted = [inventory.replacement.admit(side,fit,False) for side in sides]
                    dest[p] = [{m:cross_part(side,widths,maps,i,budget,audit) for i,m in enumerate(MAPS)}
                               for side in admitted]
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,fold=f,pages=len(book)))
        panels = {m:assessment(ledger,m,audit,2052000+100*vi+10*i) for i,m in enumerate(MAPS)}
        if not owned:
            for i,m in enumerate(MAPS):
                x = panels[m]
                assert (x["original_pairs"],x["replacement_events"]) == (
                    inventory.ANCHORS[vi][i][0],inventory.ANCHORS[vi][i][4])
                assert x["eligible_page_pairs"] == (13 if vi==0 else (26 if i==0 else 27))
        views[v] = dict(ledger=ledger,panels=panels,fits=fits)
    states = [p["status"] for v in views.values() for p in v["panels"].values()]
    return dict(outcome=outcome(states),views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    q = [Counter(a=2,b=1),Counter(a=4,b=3),Counter(a=3,b=7),Counter(a=5,b=2)]
    r = [Counter({u:x[u]*y for u,y in (("a",3),("b",11))}) for x in q]
    for audit in (False,True):
        n,h = assigned(q,"a","b",audit)
        dn,dh = assigned(r,"a","b",audit)
        assert (dn,dh) == (n*33**2,h*33**2)
        assert assigned([Counter(a=1,b=1)]*4,"a","b",audit) == (6,2)
        a,b = (dict(observed={u:2}, expected={"a":"1","b":"1"}) for u in ("a","b"))
        m = page_pair([a,a,b,b],audit)
        assert m["scored"] == 16 and m["success"] == 16 and F(m["expected"]) == F(16,3)
        x = page_pair([a,b,a,b],audit)
        assert x["scored"] == 16 and x["success"] == 0 and F(x["expected"]) == F(16,3)
        only = dict(observed={"a":1},expected={"a":"1"})
        other = dict(observed={"b":1},expected={"b":"1"})
        assert page_pair([only,only,other,other],audit)["forced"] == 1
        for label in ("POSITIVE","NEGATIVE"):
            left,right = ([a,a],[b,b]) if label=="POSITIVE" else ([a,b],[a,b])
            nested = [[{MAPS[0]:cell | dict(pairs=10)} for cell in part] for part in (left,right)]
            full = {str(g):dict(zip(("a","b"),nested,strict=True)) for g in range(10)}
            scored = assessment(full,MAPS[0],audit,2052000)
            assert scored["status"]==label and scored["groups"]==10 and scored["totals"]["scored"]==160

    names = ("abc","axxc","arc","aryc")
    seqs = {w:tuple(w) for w in names}
    widths = {w:(len(w),len(w)) for w in names}
    target = [r for i,line in enumerate((names,names[::-1],names)) for r in ref.half.span(f"owned.{i}",line)]
    a = cross_part(target,widths,(seqs,seqs),0,lambda:None,False)
    assert a == cross_part(target,widths,(seqs,seqs),0,lambda:None,True)
    assert a["observed"] and set(a["observed"]) <= {"b","r"}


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
            for r,split,folds in invented.fixture():
                position = int(r["locus_id"].rsplit(".",1)[1])
                f.write(encode(r | dict(source_line_start=position, source_line_end=position)))
        digest = base.sha(p)
        run_once(p,digest,split,folds,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,p)
        receipt = run_once(p,digest,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert all(x["replacement_events"]>=50 and x["eligible_page_pairs"]>0
                   for v in result["views"].values() for x in v["panels"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["explicit six allocations and factored mixed mass agree, fixed global weights cancel exactly",
                "same-page excess, opposite, forced outcomes and independent stock calculations",
                "complete normal-path invented archive passes and real receipt"]))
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
