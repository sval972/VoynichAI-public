"""Separate word-edge factors from circular transitions removed at a cut."""
from collections import Counter, defaultdict
import gzip
import json
from math import fsum, log2, prod
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1469 as prior

base, archive, encode, spelling = prior.base, prior.archive, prior.encode, prior.spelling
OUT = "results/E1470"
REG = "data/metadata/E1470_registration.json"
CLOSURE = "data/metadata/E1469_exposure_and_closure.json"
CAP = prior.CAP
ROLE, START, EOS = spelling.prior.ROLE, spelling.prior.START, spelling.prior.EOS
METRICS = ("edge_uniform", "cut_uniform", "full_uniform", "edge_cut", "full_edge", "full_cut",
           "edge_first_end", "cut_first_end", "edge_last_first", "cut_last_first")


def transition(model, context, symbol, audit):
    row = model.vector(ROLE, context) if audit else model.row(ROLE, context)
    return row[model.options.index(symbol)]


def weights(model, word, audit):
    if audit:
        signs, p = model.first(ROLE)
        edge = p[signs.index(word[0])]*transition(model, (START, word[0]), word[1], audit)
        edge *= transition(model, tuple(word[-2:]), EOS, audit)
    else:
        edge = prod(spelling.factor(model, word, j) for j in (0, 1, len(word)))
    boundary = (transition(model, tuple(word[-2:]), word[0], audit)*
                transition(model, (word[-1], word[0]), word[1], audit))
    return edge, 1/boundary


def laws(model, phases, audit):
    representative = phases[0]
    cycle = prod(transition(model, (representative[i-2], representative[i-1]), ch, audit)
                 for i, ch in enumerate(representative))
    rows = {}
    for w in phases:
        edge, cut = weights(model, w, audit)
        full = edge*cut
        assert spelling.spell(model, w, audit) == full*cycle
        rows[w] = (edge, cut, full)
    totals = [sum(x) for x in zip(*rows.values(), strict=True)]
    return {w: [prior.bits(a/b) for a, b in zip(values, totals, strict=True)] for w, values in rows.items()}


def sources():
    closure = base.load(CLOSURE)
    assert closure["remaining_passes"] == 0 and closure["auditor"]["status"] == "AUDIT_PASS"
    return {phase: prior.sources()[phase] | closure[phase]["outputs"] for phase in ("producer", "auditor")}


def analyze(frame, saved, audit, seed):
    data, fits, kept = prior.readiness(frame, audit)
    assert data["passes"] and data["support"] == saved["support"]
    assert len(data["records"]) == len(saved["records"])
    indexed = {}
    for row, old in zip(data["records"], saved["records"], strict=True):
        assert {k: v for k, v in row.items() if k != "targets"} == {k: v for k, v in old.items() if k != "targets"}
        indexed[row["source_index"]] = old
        for role in prior.ROLES:
            assert all(old["targets"][role][k] == v for k, v in row["targets"][role].items())
    models = [spelling.language_model(counts, base.ALPHABET, audit) for counts, _ in fits]
    cache, results = {}, {}
    sampler = base.reference_bootstrap if audit else base.bootstrap
    for role in prior.ROLES:
        groups = defaultdict(list)
        for row, item, phases in kept[role]:
            key = row["fold"], phases[0]
            if key not in cache:
                cache[key] = laws(models[row["fold"]], phases, audit)
            law = cache[key]
            word = item["word"]
            observed, first_end, last_first = [law[w] for w in (word, *prior.prior.inverse_moves(word, audit))]
            old = indexed[row["source_index"]]["targets"][role]
            base.near([x[2] for x in (observed, first_end, last_first)], old["log2_probabilities"], "E1469 replay")
            e, c, f = observed
            u = -log2(len(phases))
            metrics = [e-u, c-u, f-u, e-c, f-e, f-c,
                       e-first_end[0], c-first_end[1], e-last_first[0], c-last_first[1]]
            assert abs(sum(metrics[6:8])-(f-first_end[2])) < 1e-10
            assert abs(sum(metrics[8:10])-(f-last_first[2])) < 1e-10
            item["scores"] = metrics
            groups[row["group"]].append(metrics)
        summaries = {}
        for i, name in enumerate(METRICS):
            sample = []
            for group, values in sorted(groups.items()):
                gain = fsum(v[i] for v in values)
                sample.append(dict(group=group, glyphs=len(values), gain_bits=0.0 if abs(gain) <= len(values)*1e-12 else gain))
            summaries[name] = sampler(sample, seed)["summary"]
        results[role] = summaries
    return data | dict(scores=results)


def decision(views):
    stats = [v["scores"]["final"] for v in views.values()]
    def wins(key, sign=1):
        return all(sign*s[key]["mean"] > .02 and sign*s[key]["low" if sign == 1 else "high"] > 0 for s in stats)
    def small(key):
        return all(-.02 <= s[key]["low"] and s[key]["high"] <= .02 for s in stats)
    if wins("full_edge") and wins("full_cut"):
        return "BOTH_NEEDED"
    if wins("edge_cut"):
        return "EDGE_SUFFICIENT" if wins("edge_uniform") and small("full_edge") else "EDGE_BETTER"
    if wins("edge_cut", -1):
        return "CUT_SUFFICIENT" if wins("cut_uniform") and small("full_cut") else "CUT_BETTER"
    return "UNRESOLVED"


def evaluate(read, audit):
    phase = "auditor" if audit else "producer"
    old = read(f"results/E1469/{phase}.json.gz")
    assert old["outcome"] == "DIRECT_ADVANTAGE"
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    views = {}
    for i, view in enumerate(base.VIEWS):
        frame = read(f"results/E1165/v1/{view}/frame.json.gz")
        base.validate_frame(frame, split, folds, base.ALPHABET)
        views[view] = analyze(frame, old["views"][view], audit, 1470000+i)
    return dict(views=views, outcome=decision(views))


def selfcheck(audit):
    counts = Counter({"aabo": 4, "da": 2, "aboa": 1})
    model = spelling.language_model(counts, base.ALPHABET, audit)
    for word in ("aabo", "aaba", "aabaab"):
        phases = prior.prior.orbit(word, audit)
        result = laws(model, phases, audit)
        baseline = prior.phase_law(model, phases, audit)
        assert all(abs(fsum(2**result[w][i] for w in phases)-1) < 1e-12 for i in range(3))
        assert all(abs(result[w][2]-prior.bits(baseline[w])) < 1e-12 for w in phases)
    target = dict(word="a"*64, canonical="b"*64, phases=64, fit_count=0, fit_groups=0, scores=[-.123456789012345]*10)
    rows = [dict(source_index=i, locus="l"*152, page="p"*16, group="g"*16, fold=i % 5, word_count=63,
                 targets={k: target for k in prior.ROLES}) for i in range(1700)]
    full = dict(views={v: dict(records=rows) for v in base.VIEWS})
    raw = encode(full)
    assert len(raw)+32768 < CAP and json.loads(gzip.decompress(gzip.compress(raw, mtime=0))) == full
    return len(raw)


def main(audit, preflight):
    owned_bytes = selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase]
    assert all(base.sha(p) == h for p, h in reg["bindings"].items())
    assert reg["owned_archive_bytes"] == owned_bytes
    if preflight:
        print(f"{phase}: cyclic factor identity and normalization and {owned_bytes:,}-byte owned envelope passed")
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

            result = evaluate(read, audit)
        assert set(consumed) == set(allowed) and time.monotonic()-start < 90
        if audit:
            path = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {path: base.sha(path)}
            base.near(result, base.readgz(path), "circular cut factor comparison")
        output = f"{OUT}/{phase}.json.gz"
        raw = encode(result)
        assert len(raw) < CAP
        with (ROOT/output).open("xb") as handle:
            handle.write(gzip.compress(raw, mtime=0))
        views = {v: {k: val for k, val in d.items() if k != "records"} for v, d in result["views"].items()}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE", outcome=result["outcome"], views=views,
                       outputs={output: base.sha(output)}, archive_bytes=len(raw), sources_consumed=consumed,
                       seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json", receipt)
        print(f"{phase}: {receipt['status']} {receipt['outcome']}")
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json", dict(error_type=type(error).__name__, error=str(error),
                   sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv, "--preflight" in sys.argv)
