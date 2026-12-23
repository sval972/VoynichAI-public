"""Compare fixed line-final rotations on unseen circular spellings."""
from collections import Counter, defaultdict
import gzip
import json
from math import fsum, log2
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1377 as spelling, E1468 as prior

base, archive, encode = prior.base, prior.archive, prior.encode
OUT = "results/E1469"
REG = "data/metadata/E1469_registration.json"
CAP = prior.CAP
sources = prior.sources
ROLES, METRICS = prior.ROLES, prior.METRICS


def readiness(frame, audit):
    records, events, tokens = prior.prepare(frame, audit)
    fits = prior.fits(tokens, audit)
    support = {role: dict(all_targets=len(records), short_or_periodic=0, familiar=0, supported=0, groups=0)
               for role in ROLES}
    kept = defaultdict(list)
    for row, role, item, phases in events:
        counts, groups = fits[row["fold"]]
        total = sum(counts[w] for w in phases)
        assert bool(total) == bool(groups[phases[0]])
        item.update(fit_count=total, fit_groups=groups[phases[0]])
        if len(phases) < 3:
            support[role]["short_or_periodic"] += 1
        elif total:
            support[role]["familiar"] += 1
        else:
            kept[role].append((row, item, phases))
    for role, summary in support.items():
        n = len(kept[role])
        summary.update(supported=n, groups=len({r["group"] for r, _, _ in kept[role]}))
        assert n+summary["short_or_periodic"]+summary["familiar"] == summary["all_targets"]
    passes = all(r["supported"] >= 120 and r["groups"] >= 15 for r in support.values())
    return dict(records=records, support=support, passes=passes), fits, kept


def phase_law(model, phases, audit):
    raw = {w: spelling.spell(model, w, audit) for w in phases}
    assert min(raw.values()) > 0
    total = sum(raw.values())
    return {w: p/total for w, p in raw.items()}


def bits(p):
    return log2(p.numerator)-log2(p.denominator)


def score(data, fits, kept, audit, seed):
    models = [spelling.language_model(c, base.ALPHABET, audit) for c, _ in fits]
    cache = {}
    results = {}
    sampler = base.reference_bootstrap if audit else base.bootstrap
    for role in ROLES:
        groups = defaultdict(list)
        ties = Counter()
        for row, item, phases in kept[role]:
            key = row["fold"], phases[0]
            if key not in cache:
                cache[key] = phase_law(models[row["fold"]], phases, audit)
            law = cache[key]
            w = item["word"]
            scores = [bits(law[p]) for p in (w, *prior.inverse_moves(w, audit))]
            b, f, l = scores
            gains = [f-b, l-b, f-l]
            item.update(log2_probabilities=scores, gains=gains)
            groups[row["group"]].append(gains)
            for k, gain in zip(METRICS, gains, strict=True):
                ties[k] += abs(gain) <= 1e-12
        summaries = {}
        for i, k in enumerate(METRICS):
            sample = []
            for group, rows in sorted(groups.items()):
                gain = fsum(row[i] for row in rows)
                sample.append(dict(group=group, glyphs=len(rows), gain_bits=0.0 if abs(gain) <= len(rows)*1e-12 else gain))
            summaries[k] = sampler(sample, seed)["summary"]
        results[role] = dict(summaries=summaries, ties=dict(ties))
    return data | dict(scores=results)


def evaluate(read, audit):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    ready = {}
    for view in base.VIEWS:
        frame = read(f"results/E1165/v1/{view}/frame.json.gz")
        base.validate_frame(frame, split, folds, base.ALPHABET)
        ready[view] = readiness(frame, audit)
    if not all(d[0]["passes"] for d in ready.values()):
        return dict(views={v: d[0] for v, d in ready.items()}, outcome="UNASSESSABLE_SUPPORT")
    views = {v: score(*d, audit, 1469000+i) for i, (v, d) in enumerate(ready.items())}
    return dict(views=views, outcome=prior.decision(views))


def selfcheck(audit):
    counts = Counter({"aabo": 4, "da": 2, "aboa": 1})
    phases = prior.orbit("aabo", audit)
    law = phase_law(spelling.language_model(counts, base.ALPHABET, audit), phases, audit)
    peer = phase_law(spelling.language_model(counts, base.ALPHABET, not audit), phases, not audit)
    assert law == peer and sum(law.values()) == 1
    for i in range(2):
        assert sum(law[prior.inverse_moves(w, audit)[i]] for w in phases) == 1
    frame = [dict(source_index=i, locus=str(i), page="p", group=str(i), fold=i, line=line)
             for i, line in enumerate(("o aabc boaa", "y aabo abca"))]
    data, _, kept = readiness(frame, audit)
    assert data["records"][0]["targets"]["final"]["fit_count"] == 1
    assert data["records"][1]["targets"]["final"]["fit_count"] == 1
    assert not kept["final"] and len(kept["control"]) == 2
    assert not data["passes"]
    target = dict(word="a"*64, canonical="b"*64, phases=64, fit_count=0, fit_groups=0,
                  log2_probabilities=[-1.123456789012345]*3, gains=[-.123456789012345]*3)
    rows = [dict(source_index=i, locus="l"*152, page="p"*16, group="g"*16, fold=i % 5, word_count=63,
                 targets={k: target for k in ROLES}) for i in range(1700)]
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
        print(f"{phase}: unseen orbit isolation and normalized spelling masses and {owned_bytes:,}-byte owned envelope passed")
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
            base.near(result, base.readgz(path), "unfamiliar rotation comparison")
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
