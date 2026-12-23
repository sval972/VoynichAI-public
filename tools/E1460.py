"""Test marginal-preserving neighboring q-onset interaction."""
from collections import defaultdict
from fractions import Fraction
import gzip
from itertools import product
import json
from math import fsum, log2
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1459 as prior

base, archive, encode = prior.base, prior.archive, prior.encode
OUT = "results/E1460"
REG = "data/metadata/E1460_registration.json"
CLOSURE = "data/metadata/E1459_exposure_and_closure.json"
CAP = prior.CAP
METRICS = ("attract_iid", "avoid_iid", "attract_avoid")


def sources():
    closure = base.load(CLOSURE)
    assert closure["producer"]["status"] == "COMPLETE" and closure["auditor"]["status"] == "AUDIT_PASS"
    assert closure["remaining_passes"] == 0
    return {phase: closure[phase]["outputs"] for phase in ("producer", "auditor")}


def transition(p, r, previous, current, audit):
    a = p if previous else 1-p
    b = r if current else 1-r
    if audit:
        delta = min(p, 1-p)*min(r, 1-r)/2
        shift = (delta/a) if previous == current else -(delta/a)
        return b, b+shift, b-shift, delta
    joint = a*b
    delta = min(a*b, a*(1-b), (1-a)*b, (1-a)*(1-b))/2
    signed = delta if previous == current else -delta
    return b, (joint+signed)/a, (joint-signed)/a, delta


def prepare(data, split, folds, expected):
    records, scored, linked_groups = [], [], set()
    summary = dict(lines=0, targets=0, scored_lines=0, scored_targets=0, q_targets=0,
                   gaps=0, links=0, linked_groups=0, scored_groups=0)
    seen_ids, seen_loci, groups = set(), set(), set()
    for saved in data["records"]:
        row = {k: saved[k] for k in ("source_index", "locus", "page", "group", "fold", "target_count")}
        records.append(row)
        source, locus, group = row["source_index"], row["locus"], row["group"]
        assert source not in seen_ids and locus not in seen_loci
        seen_ids.add(source)
        seen_loci.add(locus)
        assert split[group]["split"] == "train" and row["page"] in split[group]["pages"] and row["fold"] == folds[group]
        events = saved.get("events", [])
        assert bool(events) == bool(saved["splits"])
        summary["lines"] += 1
        summary["targets"] += row["target_count"]
        if not events:
            continue
        assert len(events) == row["target_count"] >= 4
        positions = [i for i, _, _ in events]
        assert positions == sorted(set(positions)) and all(i >= 1 and type(y) is bool and 0 < p < 1 for i, y, p in events)
        gaps = [k for k in range(2, len(events)-1) for _ in range(positions[k]-positions[k-1])]
        assert gaps == saved["splits"]
        iid = fsum(log2(p if y else 1-p) for _, y, p in events)
        assert abs(iid-saved["logp"][0]) <= 1e-9
        links = sum(j-i == 1 for i, j in zip(positions, positions[1:]))
        row.update(links=links, q_targets=sum(y for _, y, _ in events))
        summary["scored_lines"] += 1
        summary["scored_targets"] += len(events)
        summary["q_targets"] += row["q_targets"]
        summary["gaps"] += len(gaps)
        summary["links"] += links
        groups.add(group)
        if links:
            linked_groups.add(group)
        scored.append((row, events))
    summary["linked_groups"] = len(linked_groups)
    summary["scored_groups"] = len(groups)
    assert data["support"] == expected == {k: summary[k] for k in expected}
    return dict(records=records, support=summary, passes=summary["links"] >= 300 and len(linked_groups) >= 15), scored


def score(data, scored, audit, seed):
    groups = defaultdict(list)
    observed_qq = 0
    moments = []
    for row, events in scored:
        deltas, expected = [], []
        terms = []
        obs = 0
        for (i, x, p), (j, y, r) in zip(events, events[1:]):
            if j-i != 1:
                continue
            if audit:
                p, r = Fraction(str(p)), Fraction(str(r))
            baseline, attract, avoid, delta = transition(p, r, x, y, audit)
            assert all(0 < a < 1 for a in (baseline, attract, avoid))
            terms.append((log2(float(attract/baseline)), log2(float(avoid/baseline))))
            deltas.append(float(delta))
            expected.append(float(p*r))
            obs += x and y
        assert len(terms) == row["links"]
        a, b = (fsum(v[i] for v in terms) for i in range(2))
        row.update(gains=[a, b, a-b], observed_qq=obs, independent_qq=fsum(expected), delta_qq=fsum(deltas))
        observed_qq += obs
        moments.append((row["independent_qq"], row["delta_qq"]))
        groups[row["group"]].append(row)
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {}
    for i, name in enumerate(METRICS):
        rows = []
        for group, values in sorted(groups.items()):
            n = sum(row["target_count"] for row in values)
            gain = fsum(row["gains"][i] for row in values)
            rows.append(dict(group=group, glyphs=n, gain_bits=0.0 if abs(gain) <= n*1e-12 else gain))
        summaries[name] = sampler(rows, seed)["summary"]
    e = fsum(v[0] for v in moments)
    d = fsum(v[1] for v in moments)
    return data | dict(summaries=summaries, qq=dict(observed=observed_qq, iid=e, attract=e+d, avoid=e-d))


def decision(stats):
    def wins(key, sign):
        return all(sign*s[key]["mean"] > .005 and sign*s[key]["low" if sign == 1 else "high"] > 0 for s in stats)

    if wins("attract_iid", 1) and wins("attract_avoid", 1):
        return "ATTRACT_ADVANTAGE"
    if wins("avoid_iid", 1) and wins("attract_avoid", -1):
        return "AVOID_ADVANTAGE"
    if wins("attract_iid", -1) and wins("avoid_iid", -1):
        return "INDEPENDENT_ADVANTAGE"
    if all(-.005 <= v["low"] and v["high"] <= .005 for s in stats for v in s.values()):
        return "SMALL_GAPS"
    return "UNRESOLVED"


def evaluate(read, audit):
    phase = "auditor" if audit else "producer"
    old = read(f"results/E1459/{phase}.json.gz")
    assert old["outcome"] == "UNRESOLVED"
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    expected = base.load(CLOSURE)["auditor"]["views"]
    prepared = {v: prepare(old["views"][v], split, folds, expected[v]["support"]) for v in base.VIEWS}
    if not all(data["passes"] for data, _ in prepared.values()):
        return dict(views={v: d for v, (d, _) in prepared.items()}, outcome="UNASSESSABLE_SUPPORT")
    views = {v: score(d, e, audit, 1460000+i) for i, (v, (d, e)) in enumerate(prepared.items())}
    return dict(views=views, outcome=decision([v["summaries"] for v in views.values()]))


def selfcheck(audit):
    p = [Fraction(1, 4), Fraction(1, 3), Fraction(3, 5), Fraction(1, 5)]
    inputs = p if audit else list(map(float, p))
    masses = []
    for labels in product((False, True), repeat=4):
        start = inputs[0] if labels[0] else 1-inputs[0]
        reset = inputs[2] if labels[2] else 1-inputs[2]
        first = transition(*inputs[:2], *labels[:2], audit)
        last = transition(*inputs[2:], *labels[2:], audit)
        masses.append((labels, [start*a*reset*b for a, b in zip(first[:3], last[:3], strict=True)]))
    for k in range(3):
        assert abs(fsum(row[k] for _, row in masses)-1) < 1e-12
        for i in range(4):
            assert abs(fsum(row[k] for y, row in masses if y[i])-p[i]) < 1e-12
    qq = [fsum(row[k] for labels, row in masses if all(labels[:2])) for k in range(3)]
    assert all(abs(a-b) < 1e-12 for a, b in zip(qq, (Fraction(1, 12), Fraction(1, 8), Fraction(1, 24))))
    rows = [dict(source_index=i, locus="l"*152, page="p"*16, group="g"*16, fold=i % 5,
                 target_count=60, links=59, q_targets=20, observed_qq=4, independent_qq=6.123456789,
                 delta_qq=2.123456789, gains=[-.12345678912345678]*3) for i in range(1700)]
    fixture = dict(views={v: dict(records=rows) for v in base.VIEWS})
    raw = encode(fixture)
    assert len(raw)+32768 < CAP and json.loads(gzip.decompress(gzip.compress(raw, mtime=0))) == fixture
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
        print(f"{phase}: neighbor transition normalization and equal marginals and {owned_bytes:,}-byte owned envelope passed")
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
            base.near(result, base.readgz(path), "neighbor q coupling comparison")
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
