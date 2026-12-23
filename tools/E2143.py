"""Separate single edges and paired sign compatibility in a recorded historical intervention."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from math import fsum, isfinite, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(), 1600))
from tools import E2118 as previous

historical, intervention, memory = previous.historical, previous.intervention, previous.memory
base, page, encode = previous.base, previous.page, previous.encode
SOURCE, MARGIN = previous.SOURCE, previous.MARGIN
START, STOP, SIZE = previous.START, previous.STOP, previous.SIZE
HARD_SECONDS = previous.HARD_SECONDS
OUT = "results/E2143"
REG = "data/metadata/E2143_registration.json"
PROTOCOL = "experiments/E2143_HISTORICAL_COMPLETION_PAIR_FACTORS_PROTOCOL.md"
CODE = "tools/E2143.py"
PANELS = {"EDITED": (200, 25), "PAIR_EXERCISED": (150, 15), "STOCK_MATCHED": (150, 15)}
MODELS = ("STOP", "ONSET", "PAIR", "EDGES", "FULL", "FAIR")
CONTRASTS = {
    "FULL_OVER_EDGES": (4, 3),
    "FULL_OVER_FAIR": (4, 5),
    "EDGES_OVER_FAIR": (3, 5),
    "STOP_OVER_FAIR": (0, 5),
    "ONSET_OVER_FAIR": (1, 5),
    "PAIR_OVER_FAIR": (2, 5),
    "EDGES_OVER_STOP": (3, 0),
    "EDGES_OVER_ONSET": (3, 1),
}


def edge_terms(stop_log, joint_log, start_log, pooled_log):
    continuing = log2(1 - 2**stop_log)
    return (stop_log - continuing, start_log - pooled_log,
            pooled_log - (joint_log - continuing))


def odds_from_factors(actual, alternative):
    stop, onset, pair = (a-b for a, b in zip(actual, alternative, strict=True))
    return (stop, onset, pair, fsum((stop, onset)), fsum((stop, onset, pair)))


def fit_scorer(counts, audit, budget):
    start, rows, details = previous.law(counts, audit)
    pooled = Counter()
    if audit:
        for w, frequency in counts.items():
            for letter in w[1:]:
                pooled[letter] += frequency
    else:
        for w, frequency in counts.items():
            pooled.update({letter: count*frequency for letter, count in Counter(w[1:]).items()})
    total = pooled.total()
    assert total == sum((len(w)-1)*n for w, n in counts.items()) and total > 0

    @lru_cache(maxsize=12000)
    def facts(x, y):
        log_pooled = log2((pooled[y]+1/(SIZE-1))/(total+1))
        return edge_terms(rows(START, x, STOP)[0], rows(START, x, y)[0], start(y), log_pooled)

    @lru_cache(maxsize=10000)
    def whole_probabilities(word):
        terms = [[], []]
        tape = (START, *word, STOP)
        terms[0].append(start(word[0]))
        terms[1].append(terms[0][0])
        for a, x, y in zip(tape, tape[1:], tape[2:]):
            log_joint = rows(a, x, y)[0]
            terms[1].append(log_joint)
            if y == STOP:
                terms[0].append(log_joint)
            else:
                log_pooled = log2((pooled[y]+1/(SIZE-1))/(total+1))
                terms[0].append(log2(1.-2**rows(START, x, STOP)[0]) + log_pooled)
        return tuple(map(fsum, terms))

    def score(word, actual, other):
        assert 2 <= min(actual, other) < max(actual, other) <= len(word)-2
        a, b = (facts(*word[k-1:k+1]) for k in (actual, other))
        odds = odds_from_factors(a, b)
        if audit:
            def joint(k):
                parts = [whole_probabilities(word[:k]), whole_probabilities(word[k:])]
                return tuple(map(fsum, zip(*parts, strict=True)))

            direct = tuple(u-v for u, v in zip(joint(actual), joint(other), strict=True))
            assert max(abs(u-v) for u, v in zip(direct, odds[3:], strict=True)) < 1e-10
            odds = (*odds[:3], *direct)
        scores = (*previous.score_odds(odds), -1.)
        assert all(isfinite(x) and x <= 1e-10 for x in scores)
        return scores

    budget()
    return score, details | dict(pooled_events=total, pooled_signs=len(pooled),
                                pooled_count_sha256=sha256(encode(sorted(pooled.items()))).hexdigest())


def fit(rosters, train, audit, budget):
    counts = Counter()
    for p in sorted(rosters) if audit else train:
        for _, _, role, before, after in rosters[p]:
            if role == "INTERIOR":
                counts.update((before, after))
    if audit:
        for p in sorted(rosters.keys()-set(train)):
            for _, _, role, before, after in rosters[p]:
                if role == "INTERIOR":
                    counts.subtract((before, after))
                    assert counts[before] >= 0 and counts[after] >= 0
    counts = +counts
    score, details = fit_scorer(counts, audit, budget)
    stock = set(counts)
    return score, stock, details | dict(stock_sha256=sha256(encode(sorted(stock))).hexdigest())


def edit_page(rows, score, stock, budget):
    counts, observations = Counter(), defaultdict(list)
    proof = sha256()
    for left, right in zip(rows, rows[1:]):
        counts["edges"] += 1
        if left[2] != "INTERIOR" or right[2] != "INTERIOR":
            counts["role"] += 1
            continue
        before, after = (left[3], right[3]), (left[4], right[4])
        a, b = map(len, before)
        assert (a, b) == tuple(map(len, after))
        if min(a, b) < 2:
            counts["short"] += 1
            continue
        if a == b:
            counts["equal_width"] += 1
            continue
        if before == after:
            counts["untreated"] += 1
            continue
        counts["edited"] += 1
        original, expanded = "".join(before), "".join(after)
        old_score, new_score = score(original, a, b), score(expanded, a, b)
        stable = all(original[k-1:k+1] == expanded[k-1:k+1] for k in (a, b))
        if stable:
            assert max(abs(x-y) for x, y in zip(old_score, new_score, strict=True)) < 1e-10
            new_score = old_score
            counts["fixed_facing"] += 1
        else:
            counts["pair_exercised"] += 1
        stock_matched = all(
            sum(w in stock for w in actual) == int(s[:b] in stock) + int(s[b:] in stock)
            for actual, s in ((before, original), (after, expanded)))
        measurement = (old_score, new_score)
        observations["EDITED"].append(measurement)
        if not stable:
            observations["PAIR_EXERCISED"].append(measurement)
        if stock_matched:
            observations["STOCK_MATCHED"].append(measurement)
            counts["stock_matched"] += 1
        proof.update(encode([left[1], right[1], a, b, sha256(encode([before, after])).hexdigest(),
                             stable, stock_matched]))
        budget()
    assert counts["edges"] == sum(counts[k] for k in ("role", "short", "equal_width", "untreated", "edited"))
    assert counts["edited"] == counts["fixed_facing"] + counts["pair_exercised"]
    panels = {}
    for panel in PANELS:
        r = observations[panel]
        before_bits = [fsum(a[i] for a, _ in r) for i in range(len(MODELS))]
        after_bits = [fsum(b[i] for _, b in r) for i in range(len(MODELS))]
        panels[panel] = dict(n=len(r), before=before_bits, after=after_bits)
    return dict(all_words=len(rows), counts=dict(counts), panels=panels, identity_sha256=proof.hexdigest())


def qualify():
    for audit in (False, True):
        counts = Counter({"abab": 30, "aacbb": 50, "bbaa": 20,
                          "abca": 20, "acbaa": 50, "abababa": 15})
        score, _ = fit_scorer(counts, audit, lambda: None)
        for word, at, other in (("abbacbababaac", 5, 8), ("abbaΩbababb", 4, 7), ("abababab", 2, 6)):
            before = score(word, at, other)
            mirror = score(word, other, at)
            assert max(abs(2**x + 2**y - 1) for x, y in zip(before, mirror, strict=True)) < 1e-12
        assert all(abs(x+1.) < 1e-10 for x in score("abababab", 2, 6))
        assert abs(score("abbacbababaac", 5, 8)[4] - score("abbacbababaac", 5, 8)[3]) > .01
        untouched = score("aΩbacbababaab", 5, 8)
        assert max(abs(x-y) for x, y in zip(untouched, score("abbacbababaac", 5, 8), strict=True)) < 1e-10
        # With predecessor-independent continuation, PAIR cancels at every cut.
        a = edge_terms(log2(.3), log2(.7*.2), log2(.6), log2(.2))
        b = edge_terms(log2(.4), log2(.6*.4), log2(.5), log2(.4))
        s = odds_from_factors(a, b)
        assert abs(s[2]) < 1e-12 and abs(s[3]-s[4]) < 1e-12
        assert assess({}, "EDITED", 2143000, audit)["tests"]["FULL_OVER_EDGES"]["test"]["status"] == "UNASSESSABLE"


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
    panels={k:assess(book,k,2143000+100*j,audit) for j,k in enumerate(PANELS)}
    outcome=panels["EDITED"]["tests"]["FULL_OVER_EDGES"]["test"]["status"]
    return dict(outcome=outcome,panels=panels,fits=records,ledger=book,page_inventories=inventories,
                census=census,unassigned=unassigned,protected_access=False)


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
            for r in previous.fixture():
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
        assert a["panels"]["PAIR_EXERCISED"]["support"]["passes"]
        assert sum(p["counts"].get("fixed_facing",0) for p in a["ledger"].values())>0
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
            error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["same fixed width role cohort and exact pooled choice factor",
            "local decomposition agrees with independent complete FULL and EDGES scoring",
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
