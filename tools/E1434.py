"""Predict wrapped gallows neighbors from standalone component contexts."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from heapq import nsmallest
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1431 as prior, E1182

base, archive = prior.base, prior.archive
OUT = "results/E1434"
REG = "data/metadata/E1434_registration.json"
CAP = prior.CAP
UNITS = tuple(u for u in E1182.UNITS if not prior.glyph(u)) + ("G",)
METRICS = {
    "composition_background": ("composition", "background"),
    "composition_bench": ("composition", "bench"),
    "composition_plain": ("composition", "plain"),
    "composition_wrapped": ("composition", "wrapped"),
    "wrapped_background": ("wrapped", "background"),
}


def prepare(frame, view, audit):
    records, events = [], []
    for line in frame:
        row = {k: line[k] for k in ("source_index", "locus", "page", "group", "fold")}
        records.append(row)
        words = [base.segment(w, audit) for w in line["line"].split(" ")]
        excluded = [i for i, units in enumerate(words) if units is None]
        if excluded:
            row["excluded_words"] = excluded
            continue
        for w, units in enumerate(words):
            role = "first" if not w else "last" if w+1 == len(words) else "inner"
            for i, unit in enumerate(units):
                label = prior.glyph(unit) or ("bench" if unit == "ch" else "other", "")
                for side in (-1, 1):
                    j = i+side
                    if 0 <= j < len(units):
                        neighbor = "G" if prior.glyph(units[j]) else units[j]
                        identity = row["source_index"], w, i, side
                        rank = sha256(f"{view}:{identity[0]}:{w}:{i}:{side}".encode()).digest(), identity
                        events.append((row, w, i, (role, side), label, neighbor, rank))
    return records, events


def probabilities(background, counts, n, audit):
    ratio = Fraction if audit else lambda x, y: x/y
    total = 2*sum(background.values()) + len(UNITS)
    b = [ratio(2*background[u]+1, total) for u in UNITS]
    estimates = {f: [(c[u]+8*p)/(n+8) for u, p in zip(UNITS, b, strict=True)]
                 for f, c in counts.items()}
    weights = [q*g/p for q, g, p in zip(estimates["bench"], estimates["plain"], b, strict=True)]
    estimates["composition"] = [w/sum(weights) for w in weights]
    return estimates | {"background": b}


def fitted(events, audit):
    tables = {}
    for fold in range(5):
        background, pools = defaultdict(Counter), defaultdict(list)
        for row, _, _, role_side, label, neighbor, rank in events:
            if row["fold"] == fold:
                continue
            background[role_side][neighbor] += 1
            if label[0] != "other":
                pools[role_side, label].append((rank, neighbor))
        for role in prior.ROLES:
            for side in (-1, 1):
                key = role, side
                for g in prior.GLYPHS:
                    sets = {f: pools[key, (f, g if f != "bench" else "")]
                            for f in ("bench", "plain", "wrapped")}
                    n = min(map(len, sets.values()))
                    chosen = {f: nsmallest(n, rows) if audit else sorted(rows)[:n]
                              for f, rows in sets.items()}
                    counts = {f: Counter(v for _, v in rows) for f, rows in chosen.items()}
                    sizes = {f: len(rows) for f, rows in sets.items()}
                    tables[fold, key, g] = n, sizes, probabilities(background[key], counts, n, audit)
    return tables


def analyze(frame, view, audit, seed):
    records, events = prepare(frame, view, audit)
    tables = fitted(events, audit)
    groups, by_side = defaultdict(list), {-1: defaultdict(list), 1: defaultdict(list)}
    coverage = {-1: [], 1: []}
    for row, w, i, key, (form, g), neighbor, _ in events:
        if form != "wrapped":
            continue
        n, _, predictions = tables[row["fold"], key, g]
        side = key[1]
        if n >= 8:
            coverage[side].append(row["group"])
        j = UNITS.index(neighbor)
        gains = [prior.inputs.log_ratio(predictions[a][j], predictions[b][j], audit)
                 for a, b in METRICS.values()]
        row.setdefault("scores", []).append([w, i, side, g, neighbor, n, *gains])
        groups[row["group"]].append(gains)
        by_side[side][row["group"]].append(gains)
    support = {str(s): dict(targets=sum(map(len, by_side[s].values())), groups=len(by_side[s]),
                            covered=len(v), covered_groups=len(set(v))) for s, v in coverage.items()}
    data = dict(records=records, support=support,
                excluded_lines=sum("excluded_words" in r for r in records),
                donor_sizes=[[fold, *key, g, n, sizes] for (fold, key, g), (n, sizes, _) in tables.items()])
    data["passes"] = all(v["covered"] >= 100 and v["covered_groups"] >= 15 for v in support.values())
    if not data["passes"]:
        return data
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries, flank_means = {}, {}
    for j, m in enumerate(METRICS):
        summaries[m] = sampler([dict(group=g, glyphs=len(rows),
                                     gain_bits=prior.common.group_total([r[j] for r in rows]))
                                for g, rows in sorted(groups.items())], seed)["summary"]
        flank_means[m] = {str(s): sum(prior.common.group_total([r[j] for r in rows])/len(rows)
                                     for rows in data_by_group.values())/len(data_by_group)
                          for s, data_by_group in by_side.items()}
    return data | dict(summaries=summaries, flank_means=flank_means)


def evaluate(read, audit):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    views = {}
    for i, view in enumerate(base.VIEWS):
        frame = read(prior.inputs.corpus.frame_path(view))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        views[view] = analyze(frame, view, audit, 1434000+i)

    def wins(m):
        return all(d["summaries"][m]["mean"] > .01 and d["summaries"][m]["low"] > 0 for d in views.values())

    if not all(d["passes"] for d in views.values()):
        outcome = "UNASSESSABLE_SUPPORT"
    elif all(wins(m) for m in METRICS if m.startswith("composition_")):
        outcome = "COMPOSITION_ADVANTAGE"
    elif wins("wrapped_background") and all(d["summaries"]["composition_wrapped"]["mean"] < -.01
                                            and d["summaries"]["composition_wrapped"]["high"] < 0
                                            for d in views.values()):
        outcome = "WRAPPED_ADVANTAGE"
    else:
        outcome = "UNRESOLVED"
    return dict(views=views, outcome=outcome)


def selfcheck(audit):
    frame = [dict(source_index=0, locus="x", page="x", group="g0", fold=0, line="ochy oky ockhy"),
             dict(source_index=1, locus="y", page="y", group="g1", fold=1, line="ochyokyockhy")]
    _, events = prepare(frame, "owned", audit)
    tables = fitted(events, audit)
    assert tables[0, ("first", -1), "k"][0] == tables[0, ("first", 1), "k"][0] == 1
    assert tables[0, ("first", 1), "t"][0] == tables[1, ("first", -1), "k"][0] == 0
    for n, _, p in tables.values():
        assert all(abs(float(sum(dist))-1) < 1e-12 for dist in p.values())
        if not n:
            for dist in p.values():
                assert max(abs(float(a-b)) for a, b in zip(p["background"], dist, strict=True)) < 1e-12
    dist = tables[0, ("first", -1), "k"][2]
    assert dist["composition"][UNITS.index("o")] > dist["plain"][UNITS.index("o")]


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == prior.inputs.sources() and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: component normalization, fallback, held-fold and identity checks passed")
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
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {p: base.sha(p)}
            base.near(result, base.readgz(p), "bench and gallows component forecasts")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < CAP
        base.write(output, result, True)
        views = {v: {k: val for k, val in d.items() if k not in ("records", "donor_sizes")}
                 for v, d in result["views"].items()}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE", outcome=result["outcome"], views=views,
                       outputs={output: base.sha(output)}, sources_consumed=consumed, seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json", receipt)
        print(f"{phase}: {receipt['status']} {receipt['outcome']}")
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",
                   dict(error_type=type(error).__name__, error=str(error),
                        sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv, "--preflight" in sys.argv)
