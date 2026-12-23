"""Test the sealed Izumo boundary carry against same-stock reset."""
from collections import Counter, defaultdict
from fractions import Fraction
import gzip
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1182 as units, E1185 as shelf, E1448 as prior

base, archive = prior.base, prior.archive
OUT = "results/E1450"
REG = "data/metadata/E1450_registration.json"
CAP = prior.CAP
SEAL = "data/metadata/E1184_exposure_and_closure.json"
METRICS = ("carry_reset", "carry_mean", "carry_empirical")
encode = prior.encode


def sources():
    seal = base.load(SEAL)
    assert seal["remaining"] == 0 and seal["auditor"]["status"] == "AUDIT_PASS"
    assert seal["producer"]["sha256"] == shelf.SOURCE_SHA and seal["external_f7_model_role"] == "documentary only"
    return {p: files | {shelf.SOURCE: shelf.SOURCE_SHA} for p, files in prior.sources().items()}


def project_kernel(record, audit):
    if audit:
        assert record["status"] == "COMPLETE"
        rows = {tuple(r["state"]): r["outcomes"] for r in record["kernel"]}
        assert len(rows) == len(record["kernel"]) == record["reachable_state_count"] == 289
        for (a, b, age), outcomes in rows.items():
            assert len({(u, stop) for u, stop, _ in outcomes}) == len(outcomes)
            assert sum(Fraction(w) for _, _, w in outcomes) == 1
            for u, stop, w in outcomes:
                assert u in units.UNITS and Fraction(w) > 0 and type(stop) is bool
                assert ((u, shelf.SPACE, 0) if stop else (b, u, age+1)) in rows
        age_zero = {s[0]: sum((Fraction(w) for u, _, w in outcomes if u == "q"), Fraction())
                    for s, outcomes in rows.items() if s[1:] == (shelf.SPACE, 0)}
    else:
        graph, _ = shelf.parse_model(record)
        age_zero = {s[0]: sum((p for (u, _), (p, _) in edges.items() if u == "q"), Fraction())
                    for s, edges in graph.items() if s[1:] == (shelf.SPACE, 0)}
    reset = age_zero.pop(shelf.SPACE)
    assert set(age_zero) <= set(units.UNITS)
    return reset, age_zero


def prepare(frame, carry, audit):
    records, events = [], []
    unsupported = Counter()
    for row in frame:
        rec = {k: row[k] for k in ("source_index", "locus", "page", "group", "fold")}
        records.append(rec)
        if row["group"] in units.EXCLUDED_GROUPS:
            rec["excluded"] = "EXTERNAL_FIT_GROUP"
            continue
        words = [units.segment(w, audit) for w in row["line"].split(" ")]
        if any(w is None for w in words):
            rec["excluded"] = "UNSUPPORTED_UNIT_IN_LINE"
            continue
        for i, (a, b) in enumerate(zip(words, words[1:]), 1):
            last, q = a[-1], b[0] == "q"
            item = [i, last, q]
            rec.setdefault("targets", []).append(item)
            if last in carry:
                events.append((rec, item, last, q))
            else:
                unsupported[last] += 1
    return records, events, unsupported


def count(events):
    n, hits = Counter(), Counter()
    for _, _, last, q in events:
        n[last] += 1
        hits[last] += q
    return n, hits


def fit(events, carry, audit):
    full = count(events) if audit else None
    output = []
    for fold in range(5):
        if audit:
            held = count(e for e in events if e[0]["fold"] == fold)
            n, hits = [a-b for a, b in zip(full, held, strict=True)]
        else:
            n, hits = count(e for e in events if e[0]["fold"] != fold)
        mean = sum(carry[u]*c for u, c in n.items())/n.total() if n else None
        output.append((mean, {u: Fraction(2*hits[u]+1, 2*n[u]+2) for u in carry}))
    return output


def gains(carry, references, q, audit):
    numeric = (lambda x: x) if audit else float
    actual = (numeric(carry)-q)**2
    return [float((numeric(p)-q)**2-actual) for p in references]


def analyze(frame, reset, carry, audit, seed):
    records, events, unsupported = prepare(frame, carry, audit)
    bins = {"y": Counter(), "other": Counter()}
    masses = defaultdict(Fraction)
    groups = defaultdict(list)
    different, missing_fit = 0, 0
    fitted = fit(events, carry, audit)
    for row, item, last, q in events:
        cue = "y" if last == "y" else "other"
        p = carry[last]
        mean, empirical = fitted[row["fold"]]
        different += p != reset
        masses[cue] += p
        bins[cue].update(targets=1, q=int(q), carry_impossible=int(p == 1-q), reset_impossible=int(reset == 1-q))
        if mean is None:
            missing_fit += 1
            continue
        contrasts = gains(p, (reset, mean, empirical[last]), q, audit)
        item.append(contrasts)
        groups[row["group"]].append(contrasts)
    n = len(events)
    parsed = n+unsupported.total()
    positives = sum(b["q"] for b in bins.values())
    support = dict(parsed=parsed, supported=n, groups=len({r["group"] for r, *_ in events}), distinct=different,
                   missing_fit=missing_fit,
                   positives=positives, negatives=n-positives, unsupported=dict(unsupported),
                   excluded_lines=dict(Counter(r["excluded"] for r in records if "excluded" in r)))
    passes = (not missing_fit and n >= 500 and len(groups) >= 20 and min(b["targets"] for b in bins.values()) >= 100 and
              min(positives, n-positives) >= 20 and 5*n >= 4*parsed)
    after = {k: dict(v) | ({"carry_q": float(masses[k]/v["targets"]), "observed_q": v["q"]/v["targets"]}
                          if v["targets"] else {}) for k, v in bins.items()}
    data = dict(records=records, support=support, passes=passes, after=after)
    if not passes:
        return data
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {m: sampler([
        dict(group=g, glyphs=len(rows), gain_bits=prior.prior.group_total([r[i] for r in rows]))
        for g, rows in sorted(groups.items())], seed)["summary"] for i, m in enumerate(METRICS)}
    return data | dict(summaries=summaries)


def evaluate(read, phase, audit):
    reset, carry = project_kernel(read(shelf.SOURCE), audit)
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    views = {}
    for i, view in enumerate(base.VIEWS):
        frame = read(prior.prior.prior.corpus.frame_path(view))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        views[view] = analyze(frame, reset, carry, audit, 1450000+i)
    probabilities = dict(reset=str(reset), carry={k: str(v) for k, v in sorted(carry.items())})
    if not all(d["passes"] for d in views.values()):
        outcome = "UNASSESSABLE_SUPPORT"
    elif not any(d["support"]["distinct"] for d in views.values()):
        outcome = "IDENTICAL_ON_SUPPORT"
    else:
        stats = [d["summaries"] for d in views.values()]
        if all(s[m]["mean"] > .005 and s[m]["low"] > 0 for s in stats for m in METRICS[:2]):
            outcome = "CARRY_GAIN"
        elif any(all(s[m]["mean"] < -.005 and s[m]["high"] < 0 for s in stats) for m in METRICS[:2]):
            outcome = "CARRY_LOSS"
        else:
            outcome = "UNRESOLVED"
    return dict(views=views, outcome=outcome, probabilities=probabilities)


def envelope():
    rows = [dict(source_index=100000000+i, locus="l"*152+str(i), page="p"*16, group="g"*16,
                 fold=i % 5, targets=[[63, "cfh", False, [-.12345678912345678]*3]]*10)
            for i in range(1300)]
    fixture = dict(outcome="UNASSESSABLE_SUPPORT", views={v: dict(records=rows) for v in base.VIEWS})
    raw = encode(fixture)
    assert len(raw)+16384 < CAP and gzip.decompress(gzip.compress(raw, mtime=0)) == raw
    assert json.loads(raw) == fixture
    return len(raw)


def selfcheck(audit):
    frame = [dict(source_index=1, locus="a", page="p", group="g", fold=0, line="ay qok k"),
             dict(source_index=2, locus="b", page="p", group="g", fold=1, line="or o ai"),
             dict(source_index=3, locus="c", page="p", group="f2", fold=1, line="x")]
    carry = {"y": Fraction(3, 4), "r": Fraction(0)}
    records, events, unsupported = prepare(frame, carry, audit)
    assert [(last, q) for _, _, last, q in events] == [("y", True), ("r", False)]
    assert unsupported == {"k": 1, "o": 1} and records[-1]["excluded"] == "EXTERNAL_FIT_GROUP"
    t = fit(events, carry, audit)
    assert t[0][0] == 0 and t[1][0] == Fraction(3, 4)
    assert gains(carry["y"], (0, Fraction(1, 2), 1), True, audit) == [.9375, .1875, -.0625]
    return envelope()


def main(audit, preflight):
    qualified_bytes = selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    assert qualified_bytes == reg["owned_archive_bytes"]
    if preflight:
        print(f"{phase}: carry addresses, zero mass, fold checks and Brier arithmetic passed, owned archive {qualified_bytes:,} bytes")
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
            base.near(result, base.readgz(p), "published shelf next q forecast")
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
