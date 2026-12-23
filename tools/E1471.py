"""Split the fixed circular word-edge score into start and stop factors."""
from collections import Counter, defaultdict
import gzip
import json
from math import fsum, log2
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1470 as prior

base, archive, encode, spelling = prior.base, prior.archive, prior.encode, prior.spelling
OUT = "results/E1471"
REG = "data/metadata/E1471_registration.json"
CLOSURE = "data/metadata/E1470_exposure_and_closure.json"
CAP = prior.CAP
METRICS = ("start_uniform", "stop_uniform", "edge_uniform", "start_stop", "edge_start", "edge_stop",
           "start_first_end", "stop_first_end", "start_last_first", "stop_last_first")


def components(model, word, audit):
    if audit:
        role, start, eos = prior.ROLE, prior.START, prior.EOS
        signs, probabilities = model.first(role)
        first = probabilities[signs.index(word[0])]
        second = prior.transition(model, (start, word[0]), word[1], True)
        stop = prior.transition(model, tuple(word[-2:]), eos, True)
    else:
        first, second, stop = (spelling.factor(model, word, j) for j in (0, 1, len(word)))
    return first*second, stop


def laws(model, phases, audit):
    weights = {}
    for w in phases:
        start, stop = components(model, w, audit)
        edge = start*stop
        assert edge == prior.weights(model, w, audit)[0]
        weights[w] = start, stop, edge
    totals = [sum(v) for v in zip(*weights.values(), strict=True)]
    return {w: [prior.prior.bits(p/z) for p, z in zip(values, totals, strict=True)] for w, values in weights.items()}


def sources():
    closure = base.load(CLOSURE)
    assert closure["remaining_passes"] == 0 and closure["auditor"]["status"] == "AUDIT_PASS"
    return {phase: prior.prior.sources()[phase] | closure[phase]["outputs"] for phase in ("producer", "auditor")}


def analyze(frame, saved, audit, seed):
    data, fits, kept = prior.prior.readiness(frame, audit)
    assert data["passes"] and data["support"] == saved["support"]
    indexed = {}
    for row, old in zip(data["records"], saved["records"], strict=True):
        assert {k: v for k, v in row.items() if k != "targets"} == {k: v for k, v in old.items() if k != "targets"}
        for role in prior.prior.ROLES:
            assert all(old["targets"][role][k] == v for k, v in row["targets"][role].items())
        indexed[row["source_index"]] = old
    models = [spelling.language_model(counts, base.ALPHABET, audit) for counts, _ in fits]
    cache, results = {}, {}
    sampler = base.reference_bootstrap if audit else base.bootstrap
    for role in prior.prior.ROLES:
        groups = defaultdict(list)
        for row, item, phases in kept[role]:
            key = row["fold"], phases[0]
            if key not in cache:
                cache[key] = laws(models[row["fold"]], phases, audit)
            law = cache[key]
            word = item["word"]
            actual, forward, backward = [law[w] for w in (word, *prior.prior.prior.inverse_moves(word, audit))]
            a, b, e = actual
            u = -log2(len(phases))
            metrics = [a-u, b-u, e-u, a-b, e-a, e-b,
                       a-forward[0], b-forward[1], a-backward[0], b-backward[1]]
            old = indexed[row["source_index"]]["targets"][role]["scores"]
            base.near([e-u, sum(metrics[6:8]), sum(metrics[8:10])], [old[i] for i in (0, 6, 8)], "E1470 edge replay")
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

    if wins("edge_start") and wins("edge_stop"):
        return "BOTH_NEEDED"
    if wins("start_stop"):
        return "START_SUFFICIENT" if wins("start_uniform") and small("edge_start") else "START_BETTER"
    if wins("start_stop", -1):
        return "STOP_SUFFICIENT" if wins("stop_uniform") and small("edge_stop") else "STOP_BETTER"
    return "UNRESOLVED"


def evaluate(read, audit):
    phase = "auditor" if audit else "producer"
    old = read(f"results/E1470/{phase}.json.gz")
    assert old["outcome"] == "EDGE_BETTER"
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    views = {}
    for i, view in enumerate(base.VIEWS):
        frame = read(f"results/E1165/v1/{view}/frame.json.gz")
        base.validate_frame(frame, split, folds, base.ALPHABET)
        views[view] = analyze(frame, old["views"][view], audit, 1471000+i)
    return dict(views=views, outcome=decision(views))


def selfcheck(audit):
    counts = Counter({"aabo": 4, "da": 2, "aboa": 1})
    model = spelling.language_model(counts, base.ALPHABET, audit)
    other = spelling.language_model(counts, base.ALPHABET, not audit)
    for word in ("aabo", "aaba", "aabaab"):
        phases = prior.prior.prior.orbit(word, audit)
        result = laws(model, phases, audit)
        assert result == laws(other, phases, not audit)
        baseline = prior.laws(model, phases, audit)
        assert all(abs(fsum(2**result[w][i] for w in phases)-1) < 1e-12 for i in range(3))
        assert all(result[w][2] == baseline[w][0] for w in phases)
    return prior.selfcheck(audit)


def main(audit, preflight):
    owned_bytes = selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase]
    assert all(base.sha(p) == h for p, h in reg["bindings"].items())
    assert reg["owned_archive_bytes"] == owned_bytes
    if preflight:
        print(f"{phase}: start and stop product and normalization and {owned_bytes:,}-byte owned envelope passed")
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
            base.near(result, base.readgz(path), "start stop edge comparison")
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
