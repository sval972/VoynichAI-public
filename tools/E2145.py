"""Test where near variants occur against edge-only and interior-only reuse constraints."""
from collections import Counter, defaultdict, deque
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import product
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(), 1600))
from tools import E2101 as previous

grouped, memory = previous.grouped, previous.memory
base, page, encode, markers = previous.base, previous.page, previous.encode, previous.markers
SOURCE, VIEWS = previous.SOURCE, previous.VIEWS
HARD_SECONDS, MARGIN = previous.HARD_SECONDS, previous.MARGIN
REFERENCES = previous.REFERENCES
OUT = "results/E2145"
REG = "data/metadata/E2145_registration.json"
PROTOCOL = "experiments/E2145_NEAR_VARIANT_EDIT_LOCATION_PROTOCOL.md"
CODE = "tools/E2145.py"
SCOPES = {"ALL": (500,20,28,12,8), "IMMEDIATE": (350,15,20,10,6)}
HISTORY = 3


def source_key(r):
    return r["locus"], r["i"]


def with_history(rows, audit):
    if audit:
        tapes = defaultdict(list)
        order = {source_key(r): i for i, r in enumerate(rows)}
        assert len(order) == len(rows)
        for r in rows:
            tapes[r["page"], r["role"]].append(r)
        events = []
        for tape in tapes.values():
            for j, current in enumerate(tape):
                prior = tuple(tape[j-k] for k in range(1, min(HISTORY,j)+1))
                events.append((current, prior))
        yield from sorted(events, key=lambda record: order[source_key(record[0])])
    else:
        recent = defaultdict(lambda: deque(maxlen=HISTORY))
        for r in rows:
            tape = recent[r["page"], r["role"]]
            yield r, tuple(reversed(tape))
            tape.append(r)


def edit_sets(word, variants):
    if len(word) < 5:
        return (), ()
    edge, middle = [], []
    for choice in variants(word):
        assert len(word) == len(choice) and memory.flags(word) == memory.flags(choice)
        changed, = (i for i, (a,b) in enumerate(zip(word, choice, strict=True)) if a != b)
        bucket = edge if changed < 2 or changed >= len(word)-2 else middle
        bucket.append(choice)
    return tuple(edge), tuple(middle)


def group_record(rows, q, stock, variants, audit, budget):
    @lru_cache(maxsize=12000)
    def available(word):
        return edit_sets(word, variants) if word in stock else ((), ())

    @lru_cache(maxsize=10000)
    def masses(edges, interior, role):
        return tuple((fsum(q(w,role)[j] for w in edges), fsum(q(w,role)[j] for w in interior))
                     for j in range(len(REFERENCES)))

    counts = Counter(words=0, no_prior=0, no_eligible_anchor=0, selected=0)
    bylag, evidence = Counter(), defaultdict(list)
    proof = sha256()
    for i, (target, past) in enumerate(with_history(rows, audit)):
        if i % 128 == 0:
            budget()
        counts["words"] += 1
        if not past:
            counts["no_prior"] += 1
            continue
        for lag, anchor in enumerate(past, 1):
            edges, interior = available(anchor["word"])
            if edges and interior:
                break
        else:
            counts["no_eligible_anchor"] += 1
            continue
        counts["selected"] += 1
        bylag[lag] += 1
        word, role = target["word"], target["role"]
        assert anchor["role"] == role and anchor["page"] == target["page"]
        p = masses(edges, interior, role)
        observed = int(word in edges), int(word in interior)
        assert sum(observed) <= 1 and all(min(o, k) > 0 for o, k in p)
        row = observed, p
        evidence["ALL"].append(row)
        if lag == 1:
            evidence["IMMEDIATE"].append(row)
        proof.update(encode([source_key(target), source_key(anchor), target["page"], role, lag, len(edges),
                             len(interior), observed, sha256(encode([anchor["word"], word])).hexdigest()]))
    assert counts["words"] == counts["no_prior"] + counts["no_eligible_anchor"] + counts["selected"]
    assert counts["selected"] == sum(bylag.values()) == len(evidence["ALL"])
    scopes = {}
    for name in SCOPES:
        observations = evidence[name]
        sums = {}
        for j, ref in enumerate(REFERENCES):
            terms, expected_edge, expected_interior, expected_on_observed = [], [], [], []
            for (edge, intr), p in observations:
                pe, pi = p[j]
                ratio = previous.weight(pe, pi)
                terms.append(previous.residual(edge, intr, ratio, audit))
                expected_edge.append(pe)
                expected_interior.append(pi)
                expected_on_observed.append(ratio*(edge+intr))
            sums[ref] = dict(effect_sum=fsum(terms), expected_edge=fsum(expected_edge),
                             expected_interior=fsum(expected_interior),
                             expected_interior_among_observed_edits=fsum(expected_on_observed))
        scopes[name] = dict(n=len(observations), edge=sum(r[0][0] for r in observations),
                            interior=sum(r[0][1] for r in observations), sums=sums)
    return dict(census=counts, bylag=bylag, scopes=scopes, identity_sha256=proof.hexdigest())


def assess(book, name, seed, audit):
    scope = {g: r["scopes"][name] for g, r in book.items() if r["scopes"][name]["n"]}
    n, groups = sum(r["n"] for r in scope.values()), len(scope)
    edge = sum(r["edge"] for r in scope.values())
    interior = sum(r["interior"] for r in scope.values())
    event_groups = sum(r["edge"]+r["interior"] > 0 for r in scope.values())
    min_n, min_g, min_ev, min_ev_g, min_each = SCOPES[name]
    ready = n >= min_n and groups >= min_g and edge+interior >= min_ev and event_groups >= min_ev_g
    ready = ready and min(edge,interior) >= min_each
    tests = {}
    for j, ref in enumerate(REFERENCES):
        if ready:
            values = {g: r["sums"][ref]["effect_sum"]/r["n"] for g, r in scope.items()}
            t = memory.infer(values, seed+j, audit, MARGIN)
        else:
            t = dict(status="UNASSESSABLE")
        if scope:
            t["observed_rate"] = [fsum(r[k]/r["n"] for r in scope.values())/groups
                                  for k in ("edge", "interior")]
            t["independent_rate"] = [fsum(r["sums"][ref][k]/r["n"] for r in scope.values())/groups
                                     for k in ("expected_edge", "expected_interior")]
        tests[ref] = t
    return dict(support=dict(slots=n, groups=groups, edge=edge, interior=interior,
                             event_groups=event_groups, passes=ready), tests=tests)


def verdict(views):
    statuses = [v["panels"]["ALL"]["tests"][ref]["status"] for v in views.values() for ref in REFERENCES]
    if "UNASSESSABLE" in statuses:
        return "UNASSESSABLE_EDIT_SITE_SUPPORT"
    if all(s == "POSITIVE" for s in statuses):
        return "EDGE_ONLY_ENRICHMENT_EXCLUDED"
    if all(s == "NEGATIVE" for s in statuses):
        return "INTERIOR_ONLY_ENRICHMENT_EXCLUDED"
    return "PARITY_WITHIN_MARGIN" if all(s == "EQUIVALENT" for s in statuses) else "OPEN_OR_MIXED"


def qualify():
    q = tuple(Fraction(n,10) for n in (2,3,1,4))
    ratio = q[2]/(q[1]+q[2])

    def effect(p):
        return p[2]-ratio*(p[1]+p[2])

    base_vectors = (q, (q[0]/sum(q[:3]), q[1]/sum(q[:3]), q[2]/sum(q[:3]), Fraction(0)),
                    (Fraction(1), Fraction(0), Fraction(0), Fraction(0)))
    assert all(effect(row) == 0 for row in base_vectors)
    for category, sign in ((1,-1),(2,1)):
        selective = tuple(Fraction(int(i == category)) for i in range(4))
        for weights in product(range(3), repeat=4):
            if not sum(weights):
                continue
            p = tuple(sum(a*r[i] for a,r in zip(weights, (*base_vectors,selective), strict=True))/sum(weights)
                      for i in range(4))
            assert sum(p) == 1 and effect(p)*sign >= 0
            assert (effect(p)*sign > 0) == bool(weights[-1])
    assert edit_sets("abcdet", lambda _: ("pbcdet", "abfdet")) == (("pbcdet",), ("abfdet",))
    assert edit_sets("abcd", lambda _: ("pbcd",)) == ((), ())
    for audit in (False,True):
        assert assess({}, "ALL", 2145000, audit)["tests"]["TYPED2"]["status"] == "UNASSESSABLE"


def owned_records():
    literals = dict(zip("abcdefghijklmnopqrstuvwxyz", ("A" + c for c in "123456789abcdefghijklmnopq"), strict=True))
    for row, split, folds in grouped.owned_records():
        words, units, spans = map(list, (row["tokens"], row["units"], row["spans"]))
        line = int(row["locus_id"].rsplit(".", 1)[1])
        if len(words) >= 6:
            mutation = "abfdet" if line % 2 else "pbcdet"
            for i,w in enumerate(("abcdet",mutation,"abcdet"),2):
                words[i] = w
                units[i] = [literals[c] for c in w]
                spans[i] = [dict(start=j,end=j+1,code=literals[c],rule_line=1) for j,c in enumerate(w)]
        yield row | dict(tokens=words,units=units,spans=spans), split, folds


def verify_producer_receipt(out, freeze, expected_path):
    previous.verify_producer_receipt(out, freeze, expected_path)


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    original = grouped.input_rows(raw,entries,audit,budget)
    views={}
    for vi,v in enumerate(VIEWS):
        rows=original[v]
        assert len(rows)==(5000,12676)[vi]
        cap=max(len(r["word"]) for r in rows)
        ids=sorted({r["fold"] for r in rows})
        assert len(ids)==5
        groups=defaultdict(list)
        for r in rows:
            groups[r["group"]].append(r)
        book, receipts = {}, {}
        for h in ids:
            build=[r for r in rows if r["fold"]!=h]
            train={r["group"] for r in build}
            held={g for g in groups if folds[g]==h}
            assert train and held and not train&held and train|held==set(groups)
            score, evidence=previous.fitted(build,cap,audit,budget)
            stock={r["word"] for r in build}
            variants=memory.neighbors(stock,audit)
            receipts[str(h)] = dict(train=sorted(train),held=sorted(held),train_slots=len(build),base=evidence,
                                    stock_sha256=sha256(encode(sorted(stock))).hexdigest())
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=h))
            for g in sorted(held):
                assert g not in book
                book[g]=group_record(groups[g],score,stock,variants,audit,budget)
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,n=book[g]["scopes"]["ALL"]["n"]))
        assert set(book)==set(groups)
        views[v]=dict(panels={p:assess(book,p,2145000+1000*vi+100*j,audit) for j,p in enumerate(SCOPES)},
                      ledger=book,fits=receipts,full_words=len(rows))
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)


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
    out = OUT + "/owned/" + str(time.time_ns())
    base.write(out + "/started.json", dict(source_payload_reads=0))
    try:
        qualify()
        p = out + "/invented.jsonl.gz"
        with gzip.open(ROOT / p, "xb") as f:
            for r, split, folds in owned_records():
                f.write(encode(r))
        digest = base.sha(p)
        run_once(p, digest, split, folds, out, False, "0" * 40, True)
        verify_producer_receipt(out, "0" * 40, p)
        receipt = run_once(p, digest, split, folds, out, True, "0" * 40, True)
        assert receipt["status"] == "AUDIT_PASS"
        result = base.readgz(out + "/producer.json.gz")
        assert all(p["support"]["passes"] for view in result["views"].values()
                   for p in view["panels"].values())
        assert all(len(v["fits"]) == 5 for v in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["exact convex mixtures for competing signed site constraints",
                     "separate original page-role histories and candidate enumeration",
                     "both native-size invented paths have real edge and interior edits and pass both panels"]))
    print(out + "/qualification.json")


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
        verify_producer_receipt(OUT, freeze, next(iter(SOURCE)))
    result = run_once(*next(iter(SOURCE.items())), split, folds, OUT, audit, freeze)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
