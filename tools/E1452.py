"""Trace the first impossible event in complete carried-stock word paths."""
from collections import Counter, defaultdict
from fractions import Fraction
import gzip
import json
from math import prod
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1451 as previous

units, shelf, base, archive, prior = previous.units, previous.shelf, previous.base, previous.archive, previous.prior
OUT = "results/E1452"
REG = "data/metadata/E1452_registration.json"
CAP = previous.CAP
SEAL = "data/metadata/E1451_exposure_and_closure.json"
sources, encode = previous.sources, previous.encode
FIRST = "FIRST_EMISSION"
POST = ("LATER_EMISSION", "STOP", "CONTINUE")


def audit_kernel(record):
    assert record["status"] == "COMPLETE"
    rows = {tuple(r["state"]): {(u, stop): Fraction(w) for u, stop, w in r["outcomes"]}
            for r in record["kernel"]}
    assert len(rows) == len(record["kernel"]) == record["reachable_state_count"] == 289
    for row in record["kernel"]:
        state = tuple(row["state"])
        edges = rows[state]
        assert len(edges) == len(row["outcomes"]) and sum(edges.values()) == 1
        for (u, stop), weight in edges.items():
            assert u in units.UNITS and type(stop) is bool and weight > 0
            dest = (u, shelf.SPACE, 0) if stop else (state[1], u, state[2]+1)
            assert dest in rows
    return rows


def zero(j, state, glyph, stop, available):
    kind = ("STOP" if stop else "CONTINUE") if available else FIRST if not j else POST[0]
    return [kind, j, list(state), glyph, stop]


def trace(graph, previous_unit, word, audit):
    start = (previous_unit, shelf.SPACE, 0)
    if start not in graph:
        return ["ABSENT_START"]
    if audit:
        factors = []
        for j, glyph in enumerate(word):
            if not j:
                state = start
            elif j == 1:
                state = (shelf.SPACE, word[0], 1)
            else:
                state = (word[j-2], word[j-1], j)
            stop = j+1 == len(word)
            row = graph[state]
            if (glyph, stop) not in row:
                return zero(j, state, glyph, stop, (glyph, not stop) in row)
            factors.append(row[glyph, stop])
        mass = prod(factors)
    else:
        state, mass = start, Fraction(1)
        for j, glyph in enumerate(word):
            stop = j+1 == len(word)
            row = graph[state]
            edge = row.get((glyph, stop))
            if edge is None:
                return zero(j, state, glyph, stop, any(u == glyph for u, _ in row))
            weight, state = edge
            mass *= weight
    return ["COMPLETE", str(mass)]


def analyze(frame, graph, expected, audit, seed):
    records, represented, first_allowed = [], defaultdict(Counter), defaultdict(Counter)
    absent, counts, terminal_failure = Counter(), Counter(), Counter()
    for line in frame:
        row = {k: line[k] for k in ("source_index", "locus", "page", "group", "fold")}
        records.append(row)
        if line["group"] in units.EXCLUDED_GROUPS:
            row["excluded"] = "EXTERNAL_FIT_GROUP"
            continue
        words = [units.segment(w, audit) for w in line["line"].split(" ")]
        if any(w is None for w in words):
            row["excluded"] = "UNSUPPORTED_UNIT_IN_LINE"
            continue
        group = row["group"]
        for i, (a, b) in enumerate(zip(words, words[1:]), 1):
            result = trace(graph, a[-1], b, audit)
            row.setdefault("targets", []).append([i, a[-1], b[0], len(b), *result])
            kind = result[0]
            counts[kind] += 1
            if kind == "ABSENT_START":
                absent[a[-1]] += 1
                continue
            represented[group][kind] += 1
            if kind == FIRST:
                continue
            first_allowed[group][kind] += 1
            if kind in POST:
                terminal_failure[kind, result[1]] += 1
    parsed, n = counts.total(), sum(c.total() for c in represented.values())
    allowed = sum(c.total() for c in first_allowed.values())
    assert (parsed, n, allowed, counts[FIRST], dict(absent)) == (
        expected["parsed"], expected["represented"], expected["allowed"], expected["forbidden"], expected["absent"])
    assert allowed == counts["COMPLETE"]+sum(counts[k] for k in POST)
    support = dict(parsed=parsed, represented=n, represented_groups=len(represented), first_allowed=allowed,
                   first_allowed_groups=len(first_allowed), counts=dict(counts), absent=dict(absent))
    passes = n >= 500 and allowed >= 400 and min(len(represented), len(first_allowed)) >= 20 and 5*n >= 4*parsed
    data = dict(records=records, support=support, passes=passes,
                post_offsets=[[k, j, v] for (k, j), v in sorted(terminal_failure.items())])
    if not passes:
        return data
    sampler = base.reference_bootstrap if audit else base.bootstrap

    def summarize(groups, value):
        return sampler([dict(group=g, glyphs=c.total(), gain_bits=value(c))
                        for g, c in sorted(groups.items())], seed)["summary"]

    def post(c):
        return sum(c[k] for k in POST)

    summaries = {k.lower(): summarize(represented, lambda c: c[k]) for k in (FIRST, *POST, "COMPLETE")}
    summaries.update(post_start=summarize(first_allowed, post),
                     downstream_minus_first=summarize(represented, lambda c: post(c)-c[FIRST]),
                     stopping_minus_emission=summarize(first_allowed, lambda c: c["STOP"]+c["CONTINUE"]-c[POST[0]]))
    return data | dict(summaries=summaries)


def evaluate(read, phase, audit):
    record = read(shelf.SOURCE)
    graph = audit_kernel(record) if audit else shelf.parse_model(record)[0]
    old = base.load(SEAL)[phase]
    assert "SUPPORT_GAP" in old["outcome"]
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    views = {}
    for i, view in enumerate(base.VIEWS):
        frame = read(prior.prior.corpus.frame_path(view))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        views[view] = analyze(frame, graph, old["views"][view]["support"], audit, 1452000+i)
    if not all(d["passes"] for d in views.values()):
        outcome = ["UNASSESSABLE_SUPPORT"]
    else:
        stats = [d["summaries"] for d in views.values()]
        outcome = ["POST_START_GAP"] if all(s["post_start"]["low"] > .05 for s in stats) else []
        for key, pos, neg in (
            ("downstream_minus_first", "DOWNSTREAM_DOMINANT", "BOUNDARY_DOMINANT"),
            ("stopping_minus_emission", "STOPPING_DOMINANT", "EMISSION_DOMINANT"),
        ):
            if all(s[key]["mean"] > .025 and s[key]["low"] > 0 for s in stats):
                outcome.append(pos)
            elif all(s[key]["mean"] < -.025 and s[key]["high"] < 0 for s in stats):
                outcome.append(neg)
        outcome = outcome or ["UNRESOLVED"]
    return dict(views=views, outcome=outcome)


def envelope():
    rows = [dict(source_index=100000000+i, locus="l"*152+str(i), page="p"*16, group="g"*16,
                 fold=i % 5, targets=[[63, "cfh", "cth", 64, "LATER_EMISSION", 63, ["cth", "ckh", 63], "cth", False]]*10)
            for i in range(1300)]
    fixture = dict(outcome=["UNASSESSABLE_SUPPORT"], views={v: dict(records=rows) for v in base.VIEWS})
    raw = encode(fixture)
    assert len(raw)+32768 < CAP and gzip.decompress(gzip.compress(raw, mtime=0)) == raw
    assert json.loads(raw) == fixture
    return len(raw)


def selfcheck(audit):
    start = ("y", shelf.SPACE, 0)
    middle = (shelf.SPACE, "a", 1)
    weights = {start: {("a", False): Fraction(1, 2), ("o", True): Fraction(1, 2)},
               middle: {("r", True): Fraction(1)}}
    graph = weights if audit else {
        state: {(u, stop): (p, (u, shelf.SPACE, 0) if stop else (state[1], u, state[2]+1))
                for (u, stop), p in row.items()} for state, row in weights.items()}
    assert trace(graph, "y", ("a", "r"), audit) == ["COMPLETE", "1/2"]
    cases = [(("a", "t"), "LATER_EMISSION", 1), (("a",), "STOP", 0),
             (("o", "r"), "CONTINUE", 0), (("x",), FIRST, 0)]
    for word, kind, j in cases:
        result = trace(graph, "y", word, audit)
        assert result[:2] == [kind, j] and result[3:] == [word[j], j+1 == len(word)]
    assert trace(graph, "m", ("a",), audit) == ["ABSENT_START"]
    return envelope()


def main(audit, preflight):
    qualified_bytes = selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    assert qualified_bytes == reg["owned_archive_bytes"]
    if preflight:
        print(f"{phase}: complete paths, all first-zero classes and archive envelope checked, owned archive {qualified_bytes:,} bytes")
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
            base.near(result, base.readgz(p), "published shelf first path failure")
        output = f"{OUT}/{phase}.json.gz"
        raw = encode(result)
        assert len(raw) < CAP, f"result archive size {len(raw)} exceeds cap {CAP}"
        with (ROOT/output).open("xb") as handle:
            handle.write(gzip.compress(raw, mtime=0))
        views = {v: {k: val for k, val in d.items() if k not in ("records", "donor_sizes")}
                 for v, d in result["views"].items()}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE", outcome=result["outcome"], views=views,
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
