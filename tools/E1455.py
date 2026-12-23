"""Measure shelf path failures on exactly agreed adjacent word readings."""
from collections import Counter, defaultdict
from fractions import Fraction
import gzip
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1452 as paths

units, shelf, base, archive, prior = paths.units, paths.shelf, paths.base, paths.archive, paths.prior
OUT = "results/E1455"
REG = "data/metadata/E1455_registration.json"
CAP = paths.CAP
SEAL = "data/metadata/E1452_exposure_and_closure.json"
encode = paths.encode
FIRST, POST = paths.FIRST, paths.POST
VIEWS = base.VIEWS
KEYS = ("source_index", "locus", "page", "group", "fold")


def sources():
    seal = base.load(SEAL)
    assert seal["closed"] and seal["auditor"]["status"] == "AUDIT_PASS"
    return {p: prior.prior.sources() | seal[p]["outputs"] for p in ("producer", "auditor")}


def verify_target(i, earlier, word, item):
    assert item[:4] == [i, earlier[-1], word[0], len(word)]
    kind, *details = item[4:]
    if kind == "COMPLETE":
        assert len(details) == 1 and 0 < Fraction(details[0]) <= 1
    elif kind == "ABSENT_START":
        assert not details
    else:
        offset, state, glyph, stop = details
        assert 0 <= offset < len(word)
        prefix = [earlier[-1], shelf.SPACE, *word[:offset]]
        assert state == [*prefix[-2:], offset] and glyph == word[offset]
        assert type(stop) is bool and stop == (offset+1 == len(word))
        assert kind == (FIRST if offset == 0 else POST[0]) or kind == ("STOP" if stop else "CONTINUE")
    return kind


def index_native(frame, saved, audit):
    indexed, counts, absent, excluded = {}, Counter(), Counter(), Counter()
    old = saved["records"]
    if audit:
        by_id = {r["source_index"]: r for r in old}
        assert len(by_id) == len(old) == len(frame)
        old = [by_id[line["source_index"]] for line in frame]
    for line, result in zip(frame, old, strict=True):
        assert all(line[k] == result[k] for k in KEYS)
        if line["group"] in units.EXCLUDED_GROUPS:
            assert result["excluded"] == "EXTERNAL_FIT_GROUP" and "targets" not in result
            excluded["EXTERNAL_FIT_GROUP"] += 1
            continue
        words = [units.segment(w, audit) for w in line["line"].split(" ")]
        if any(w is None for w in words):
            assert result["excluded"] == "UNSUPPORTED_UNIT_IN_LINE" and "targets" not in result
            excluded["UNSUPPORTED_UNIT_IN_LINE"] += 1
            continue
        assert "excluded" not in result
        targets = result["targets"]
        for i, (a, b, item) in enumerate(zip(words[:-1], words[1:], targets, strict=True), 1):
            kind = verify_target(i, a, b, item)
            counts[kind] += 1
            if kind == "ABSENT_START":
                absent[a[-1]] += 1
        indexed[line["locus"]] = (line, words, targets)
    assert dict(counts) == saved["support"]["counts"] and counts.total() == saved["support"]["parsed"]
    assert dict(absent) == saved["support"]["absent"]
    return indexed, dict(counts), dict(excluded)


def match(zl, it):
    records = []
    unmatched = {v: defaultdict(list) for v in VIEWS}
    for locus in sorted(zl.keys() | it.keys()):
        a, b = zl.get(locus), it.get(locus)
        if a is None or b is None:
            view, item = (VIEWS[1], b) if a is None else (VIEWS[0], a)
            line, _, targets = item
            unmatched[view]["NO_ELIGIBLE_COUNTERPART"].extend([line["source_index"], t[0]] for t in targets)
            continue
        ar, aw, at = a
        br, bw, bt = b
        assert all(ar[k] == br[k] for k in ("locus", "page", "group", "fold"))
        if len(aw) != len(bw):
            for view, line, targets in zip(VIEWS, (ar, br), (at, bt), strict=True):
                unmatched[view]["DIFFERENT_WORD_COUNTS"].extend([line["source_index"], t[0]] for t in targets)
            continue
        for j, (x, y) in enumerate(zip(at, bt, strict=True), 1):
            if aw[j-1:j+1] != bw[j-1:j+1]:
                unmatched[VIEWS[0]]["LOCAL_WORD_DISAGREEMENT"].append([ar["source_index"], j])
                unmatched[VIEWS[1]]["LOCAL_WORD_DISAGREEMENT"].append([br["source_index"], j])
                continue
            assert x == y
            records.append([ar["source_index"], br["source_index"], locus, ar["group"], *x])
    return records, {v: dict(rows) for v, rows in unmatched.items()}


def evaluate(read, phase, audit):
    saved = read(f"results/E1452/{phase}.json.gz")
    receipt = base.load(SEAL)[phase]
    assert saved["outcome"] == receipt["outcome"] == ["POST_START_GAP", "DOWNSTREAM_DOMINANT", "EMISSION_DOMINANT"]
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    views = []
    for view in VIEWS:
        frame = read(prior.prior.corpus.frame_path(view))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        old = saved["views"][view]
        assert old["support"] == receipt["views"][view]["support"]
        views.append(index_native(frame, old, audit))
    records, unmatched = match(views[0][0], views[1][0])
    counts, groups = Counter(), defaultdict(Counter)
    for row in records:
        group, kind = row[3], row[8]
        counts[kind] += 1
        if kind not in ("ABSENT_START", FIRST):
            groups[group][kind] += 1
    excluded = {}
    for view, (_, full, line_exclusions) in zip(VIEWS, views, strict=True):
        excluded[view] = dict(lines=line_exclusions, junctions={k: len(v) for k, v in unmatched[view].items()})
        assert sum(excluded[view]["junctions"].values())+len(records) == sum(full.values())
    allowed = sum(c.total() for c in groups.values())
    assert allowed == counts["COMPLETE"]+sum(counts[k] for k in POST)
    support = dict(agreed=len(records), agreed_loci=len({r[2] for r in records}), first_allowed=allowed,
                   first_allowed_groups=len(groups), counts=dict(counts), excluded=excluded)
    data = dict(records=dict(paired=records, unpaired=unmatched), support=support)
    if allowed < 400 or len(groups) < 20:
        return dict(views={"agreement": data}, outcome=["UNASSESSABLE_SUPPORT"])
    sampler = base.reference_bootstrap if audit else base.bootstrap
    metrics = {
        "post_start_failure": lambda c: sum(c[k] for k in POST),
        "emission_minus_stopping": lambda c: c[POST[0]]-c["STOP"]-c["CONTINUE"],
    }
    summaries = {m: sampler([dict(group=g, glyphs=c.total(), gain_bits=fn(c))
                             for g, c in sorted(groups.items())], 1455000)["summary"] for m, fn in metrics.items()}
    gap, dominance = summaries["post_start_failure"], summaries["emission_minus_stopping"]
    outcome = ["AGREEMENT_GAP"] if gap["low"] > .05 else ["SMALL_GAP"] if gap["high"] <= .05 else ["UNRESOLVED"]
    if dominance["mean"] > .025 and dominance["low"] > 0:
        outcome.append("EMISSION_DOMINANT")
    return dict(views={"agreement": data | dict(summaries=summaries)}, outcome=outcome)


def envelope():
    pairs = [[1000000, 1000001, "l"*160, "g"*16, 63, "cfh", "cth", 64, "LATER_EMISSION",
              63, ["cth", "ckh", 63], "cth", False]]*13500
    unmatched = {v: {"LOCAL_WORD_DISAGREEMENT": [[1000000, 63]]*13000} for v in VIEWS}
    fixture = dict(outcome=["UNASSESSABLE_SUPPORT"], views={"agreement": dict(records=dict(paired=pairs, unpaired=unmatched))})
    raw = encode(fixture)
    assert len(raw)+32768 < CAP and gzip.decompress(gzip.compress(raw, mtime=0)) == raw
    assert json.loads(raw) == fixture
    return len(raw)


def selfcheck(audit):
    row = dict(source_index=1, locus="l", page="p", group="g", fold=0, line="ay oko r")
    targets = [[1, "y", "o", 3, "LATER_EMISSION", 2, ["o", "k", 2], "o", True],
               [2, "o", "r", 1, "COMPLETE", "1/3"]]
    expected = dict(records=[{k: row[k] for k in KEYS} | dict(targets=targets)],
                    support=dict(counts={"LATER_EMISSION": 1, "COMPLETE": 1}, parsed=2, absent={}))
    indexed, _, _ = index_native([row], expected, audit)
    assert verify_target(1, ["a", "y"], ["o", "k", "o"], targets[0]) == "LATER_EMISSION"
    records, missed = match(indexed, indexed)
    assert len(records) == 2 and all(not v for v in missed.values())
    peer = {"l": (row, [["y"], ["o", "k", "o"], ["r"]], targets)}
    records, missed = match(indexed, peer)
    assert len(records) == 1 and missed[VIEWS[0]]["LOCAL_WORD_DISAGREEMENT"] == [[1, 1]]
    assert len(match(indexed, {})[1][VIEWS[0]]["NO_ELIGIBLE_COUNTERPART"]) == 2
    return envelope()


def main(audit, preflight):
    qualified_bytes = selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    assert qualified_bytes == reg["owned_archive_bytes"]
    if preflight:
        print(f"{phase}: exact agreement, original prefix and archive envelope checked, owned archive {qualified_bytes:,} bytes")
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
            base.near(result, base.readgz(p), "agreed word path robustness")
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
