"""Separate exact shelf support from its weights at ordinary word boundaries."""
from collections import Counter, defaultdict
from fractions import Fraction
import gzip
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1450 as previous

units, shelf, base, archive = previous.units, previous.shelf, previous.base, previous.archive
prior = previous.prior.prior
OUT = "results/E1451"
REG = "data/metadata/E1451_registration.json"
CAP = previous.CAP
SEAL = "data/metadata/E1450_exposure_and_closure.json"
sources, encode = previous.sources, previous.encode


def project_kernel(record, expected, audit):
    reset, binary = previous.project_kernel(record, audit)
    assert expected == dict(reset=str(reset), carry={k: str(v) for k, v in binary.items()})
    laws = {}
    if audit:
        for row in record["kernel"]:
            last, b, age = row["state"]
            if last == shelf.SPACE or (b, age) != (shelf.SPACE, 0):
                continue
            labels = {u for u, _, _ in row["outcomes"]}
            laws[last] = {u: sum(Fraction(w) for v, _, w in row["outcomes"] if u == v) for u in labels}
    else:
        for row in record["kernel"]:
            last, b, age = row["state"]
            if last == shelf.SPACE or (b, age) != (shelf.SPACE, 0):
                continue
            counts = defaultdict(Fraction)
            for u, _, w in row["outcomes"]:
                counts[u] += Fraction(w)
            laws[last] = dict(counts)
    assert set(laws) == set(binary)
    assert all(sum(law.values()) == 1 and law.get("q", 0) == binary[u] for u, law in laws.items())
    return laws


def prepare(frame, laws, audit):
    records, events = [], []
    absent, forbidden = Counter(), Counter()
    for line in frame:
        row = {k: line[k] for k in ("source_index", "locus", "page", "group", "fold")}
        records.append(row)
        if row["group"] in units.EXCLUDED_GROUPS:
            row["excluded"] = "EXTERNAL_FIT_GROUP"
            continue
        words = [units.segment(w, audit) for w in line["line"].split(" ")]
        if any(w is None for w in words):
            row["excluded"] = "UNSUPPORTED_UNIT_IN_LINE"
            continue
        for i, (a, b) in enumerate(zip(words, words[1:]), 1):
            last, start = a[-1], b[0]
            allowed = last in laws and start in laws[last]
            state = 2 if allowed else 1 if last in laws else 0
            item = [i, last, start, state]
            row.setdefault("targets", []).append(item)
            if state:
                events.append((row, item, last, start, allowed))
            else:
                absent[last] += 1
            if state == 1:
                forbidden[last, start] += 1
    return records, events, absent, forbidden


def count(events):
    return Counter((last, start) for _, _, last, start, allowed in events if allowed)


def fit(events, audit):
    total = count(events) if audit else None
    if audit:
        return [total-count(e for e in events if e[0]["fold"] == f) for f in range(5)]
    return [count(e for e in events if e[0]["fold"] != f) for f in range(5)]


def probabilities(law, table, last, start):
    n = len(law)
    empirical = Fraction(2*table[last, start]+1, 2*sum(table[last, u] for u in law)+n)
    return law[start], Fraction(1, n), empirical


def analyze(frame, laws, expected, audit, seed):
    records, events, absent, forbidden = prepare(frame, laws, audit)
    table = fit(events, audit)
    represented, allowed_scores = defaultdict(list), defaultdict(list)
    for row, item, last, start, allowed in events:
        g = row["group"]
        represented[g].append(int(not allowed))
        if not allowed:
            continue
        p, u, e = probabilities(laws[last], table[row["fold"]], last, start)
        scores = [prior.prior.log_ratio(a, b, audit) for a, b in ((p, u), (e, p))]
        item.append(scores)
        allowed_scores[g].append(scores)
    total, valid = len(events), sum(map(len, allowed_scores.values()))
    parsed = total+absent.total()
    previous_support = expected["support"]
    assert (parsed, total, dict(absent)) == (previous_support["parsed"], previous_support["supported"],
                                             previous_support["unsupported"])
    assert sum(start == "q" for _, _, _, start, _ in events) == previous_support["positives"]
    assert sum(n for (_, start), n in forbidden.items() if start == "q") == sum(
        d["carry_impossible"] for d in expected["after"].values())
    assert valid+forbidden.total() == total
    support = dict(parsed=parsed, represented=total, represented_groups=len(represented), allowed=valid,
                   allowed_groups=len(allowed_scores), forbidden=forbidden.total(), absent=dict(absent),
                   q_forbidden=sum(n for (_, u), n in forbidden.items() if u == "q"))
    passes = total >= 500 and valid >= 400 and min(len(represented), len(allowed_scores)) >= 20 and 5*total >= 4*parsed
    data = dict(records=records, support=support, passes=passes,
                forbidden_pairs=[[a, b, n] for (a, b), n in sorted(forbidden.items(), key=lambda pair: (-pair[1], pair[0]))])
    if not passes:
        return data
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {"forbidden_rate": sampler([
        dict(group=g, glyphs=len(rows), gain_bits=sum(rows))
        for g, rows in sorted(represented.items())], seed)["summary"]}
    summaries.update({m: sampler([
        dict(group=g, glyphs=len(rows), gain_bits=prior.group_total([r[i] for r in rows]))
        for g, rows in sorted(allowed_scores.items())], seed)["summary"]
        for i, m in enumerate(("stock_uniform", "empirical_stock"))})
    return data | dict(summaries=summaries)


def evaluate(read, phase, audit):
    old = base.load(SEAL)[phase]
    assert old["outcome"] == "UNRESOLVED"
    laws = project_kernel(read(shelf.SOURCE), old["probabilities"], audit)
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    views = {}
    for i, view in enumerate(base.VIEWS):
        frame = read(prior.prior.corpus.frame_path(view))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        views[view] = analyze(frame, laws, old["views"][view], audit, 1451000+i)
    if not all(d["passes"] for d in views.values()):
        outcome = ["UNASSESSABLE_SUPPORT"]
    else:
        stats = [d["summaries"] for d in views.values()]
        outcome = []
        if all(s["forbidden_rate"]["low"] > .01 for s in stats):
            outcome.append("SUPPORT_GAP")
        for m, label in (("stock_uniform", "STOCK_WEIGHTS_USEFUL"), ("empirical_stock", "EMPIRICAL_ADVANTAGE")):
            if all(s[m]["mean"] > .02 and s[m]["low"] > 0 for s in stats):
                outcome.append(label)
        outcome = outcome or ["UNRESOLVED"]
    support_sets = {u: {g: str(p) for g, p in sorted(law.items())} for u, law in sorted(laws.items())}
    return dict(views=views, outcome=outcome, probabilities=support_sets)


def envelope():
    rows = [dict(source_index=100000000+i, locus="l"*152+str(i), page="p"*16, group="g"*16,
                 fold=i % 5, targets=[[63, "cfh", "cth", 2, [-.12345678912345678]*2]]*10)
            for i in range(1300)]
    fixture = dict(outcome=["UNASSESSABLE_SUPPORT"], views={v: dict(records=rows) for v in base.VIEWS})
    raw = encode(fixture)
    assert len(raw)+32768 < CAP and gzip.decompress(gzip.compress(raw, mtime=0)) == raw
    assert json.loads(raw) == fixture
    return len(raw)


def selfcheck(audit):
    frame = [dict(source_index=1, locus="a", page="p", group="g", fold=0, line="ay qok k"),
             dict(source_index=2, locus="b", page="p", group="g", fold=1, line="or o ai")]
    laws = {"y": {"q": Fraction(3, 4), "o": Fraction(1, 4)}, "r": {"a": Fraction(1)}}
    _, events, absent, forbidden = prepare(frame, laws, audit)
    assert [(last, u, a) for _, _, last, u, a in events] == [("y", "q", True), ("r", "o", False)]
    assert absent == {"k": 1, "o": 1} and forbidden == {("r", "o"): 1}
    table = fit(events, audit)
    assert probabilities(laws["y"], table[0], "y", "q") == (Fraction(3, 4), Fraction(1, 2), Fraction(1, 2))
    assert sum(probabilities(laws["y"], table[1], "y", u)[2] for u in laws["y"]) == 1
    return envelope()


def main(audit, preflight):
    qualified_bytes = selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    assert qualified_bytes == reg["owned_archive_bytes"]
    if preflight:
        print(f"{phase}: allowed and forbidden support, fold counts and conditional mass checked, owned archive {qualified_bytes:,} bytes")
        return
    base.write(f"{OUT}/{phase}_started.json", dict(sources=allowed))
    start, consumed = time.monotonic(), []
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x", encoding="utf8") as journal:
            def read(path):
                assert path in allowed and path not in consumed and time.monotonic()-start < 90
                journal.write(json.dumps(dict(path=path, digest=allowed[path]))+"\n")
                journal.flush()
                consumed.append(path)
                return json.loads(archive.read_once(path, allowed[path], cap=CAP))
            result = evaluate(read, phase, audit)
        assert set(consumed) == set(allowed) and time.monotonic()-start < 90
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {p: base.sha(p)}
            base.near(result, base.readgz(p), "published shelf full boundary forecast")
        output = f"{OUT}/{phase}.json.gz"
        raw = encode(result)
        assert len(raw) < CAP, f"result archive size {len(raw)} exceeds cap {CAP}"
        with (ROOT/output).open("xb") as handle:
            handle.write(gzip.compress(raw, mtime=0))
        views = {v: {k: val for k, val in d.items() if k not in ("records", "donor_sizes")}
                 for v, d in result["views"].items()}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE", outcome=result["outcome"], views=views, probabilities=result["probabilities"],
                       outputs={output: base.sha(output)}, archive_bytes=len(raw), sources_consumed=consumed, seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json", receipt)
        print(f"{phase}: {receipt['status']} {receipt['outcome']}")
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",
                   dict(error_type=type(error).__name__, error=str(error),
                        sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv, "--preflight" in sys.argv)
