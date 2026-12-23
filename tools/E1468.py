"""Compare direct and one-sign-moved phases at line endings."""
from collections import Counter, defaultdict, deque
from fractions import Fraction
from functools import cache
import gzip
import json
from math import fsum, log2
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1465 as runtime

base, archive, encode = runtime.base, runtime.archive, runtime.encode
OUT = "results/E1468"
REG = "data/metadata/E1468_registration.json"
CAP = runtime.CAP
sources = runtime.sources
ROLES = ("final", "control")
METRICS = ("first_end_direct", "last_first_direct", "first_end_last_first")


@cache
def orbit(word, audit):
    if not audit:
        return tuple(sorted({word[i:]+word[:i] for i in range(len(word))}))
    chars = deque(word)
    phases = set()
    for _ in word:
        phases.add("".join(chars))
        chars.rotate(1)
    assert "".join(chars) == word
    return tuple(sorted(phases))


def inverse_moves(word, audit):
    if audit:
        right, left = deque(word), deque(word)
        right.rotate(1)
        left.rotate(-1)
        return "".join(right), "".join(left)
    return word[-1:]+word[:-1], word[1:]+word[:1]


def prepare(frame, audit):
    records, events = [], []
    tokens = defaultdict(Counter)
    for line in frame:
        row = {k: line[k] for k in ("source_index", "locus", "page", "group", "fold")}
        words = line["line"].split(" ")
        row.update(word_count=len(words), targets={})
        records.append(row)
        for word in words[1:-1]:
            tokens[row["fold"], row["group"]][word] += 1
        for role, word in zip(ROLES, reversed(words[-2:]), strict=True):
            phases = orbit(word, audit)
            item = dict(word=word, canonical=phases[0], phases=len(phases))
            row["targets"][role] = item
            events.append((row, role, item, phases))
    return records, events, tokens


def fits(tokens, audit):
    groups = defaultdict(dict)
    for (fold, group), counts in tokens.items():
        groups[fold][group] = counts
    result = []
    all_counts = sum(tokens.values(), Counter()) if audit else None
    orbit_sets = [{orbit(word, audit)[0] for word in counts} for counts in tokens.values()] if audit else None
    all_orbits = Counter(key for keys in orbit_sets for key in keys) if audit else None
    for f in range(5):
        if audit:
            same = [c for (fold, _), c in tokens.items() if fold == f]
            local = Counter(key for c in same for key in {orbit(w, audit)[0] for w in c})
            result.append((all_counts-sum(same, Counter()), all_orbits-local))
        else:
            other = [c for fold, g in groups.items() if fold != f for c in g.values()]
            counts = sum(other, Counter())
            group_support = Counter(key for c in other for key in {orbit(w, audit)[0] for w in c})
            result.append((counts, group_support))
    return result


def probabilities(word, phases, counts, audit):
    denominator = 2*sum(counts[w] for w in phases)+len(phases)
    ratio = Fraction if audit else lambda a, b: a/b
    return [ratio(2*counts[w]+1, denominator) for w in (word, *inverse_moves(word, audit))]


def readiness(frame, audit):
    records, events, tokens = prepare(frame, audit)
    tables = fits(tokens, audit)
    support = {}
    kept = defaultdict(list)
    for role in ROLES:
        support[role] = dict(all_targets=len(records), short_or_periodic=0, low_fit_support=0, supported=0, groups=0)
    for row, role, item, phases in events:
        counts, groups = tables[row["fold"]]
        total = sum(counts[w] for w in phases)
        n_groups = groups[phases[0]]
        item.update(fit_count=total, fit_groups=n_groups)
        if len(phases) < 3:
            support[role]["short_or_periodic"] += 1
        elif total < 4 or n_groups < 2:
            support[role]["low_fit_support"] += 1
        else:
            kept[role].append((row, item, phases))
    for role, summary in support.items():
        n = len(kept[role])
        summary.update(supported=n, groups=len({r["group"] for r, _, _ in kept[role]}))
        assert n+summary["short_or_periodic"]+summary["low_fit_support"] == summary["all_targets"]
    passes = all(r["supported"] >= 120 and r["groups"] >= 15 for r in support.values())
    return dict(records=records, support=support, passes=passes), tables, kept


def score(data, tables, kept, audit, seed):
    results = {}
    sampler = base.reference_bootstrap if audit else base.bootstrap
    for role in ROLES:
        groups = defaultdict(list)
        ties = Counter()
        for row, item, phases in kept[role]:
            probs = probabilities(item["word"], phases, tables[row["fold"]][0], audit)
            b, f, l = probs
            gains = [log2(float(f/b)), log2(float(l/b)), log2(float(f/l))]
            assert abs(gains[0]-gains[1]-gains[2]) < 1e-12
            item.update(probabilities=list(map(float, probs)), gains=gains)
            groups[row["group"]].append(gains)
            for key, value in zip(METRICS, gains, strict=True):
                ties[key] += abs(value) <= 1e-12
        summaries = {}
        for i, key in enumerate(METRICS):
            sample = []
            for group, rows in sorted(groups.items()):
                gain = fsum(row[i] for row in rows)
                sample.append(dict(group=group, glyphs=len(rows), gain_bits=0.0 if abs(gain) <= len(rows)*1e-12 else gain))
            summaries[key] = sampler(sample, seed)["summary"]
        results[role] = dict(summaries=summaries, ties=dict(ties))
    return data | dict(scores=results)


def decision(views):
    def wins(role, key, sign):
        stats = [v["scores"][role]["summaries"][key] for v in views.values()]
        return all(sign*s["mean"] > .01 and sign*s["low" if sign == 1 else "high"] > 0 for s in stats)

    if not all(wins("control", k, -1) for k in METRICS[:2]):
        return "CONTROL_MISSED"
    if all(wins("final", k, -1) for k in METRICS[:2]):
        return "DIRECT_ADVANTAGE"
    if wins("final", METRICS[0], 1) and wins("final", METRICS[2], 1):
        return "FIRST_TO_END_ADVANTAGE"
    if wins("final", METRICS[1], 1) and wins("final", METRICS[2], -1):
        return "LAST_TO_FIRST_ADVANTAGE"
    return "UNRESOLVED"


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
    views = {v: score(*d, audit, 1468000+i) for i, (v, d) in enumerate(ready.items())}
    return dict(views=views, outcome=decision(views))


def selfcheck(audit):
    phases = orbit("aabo", audit)
    assert phases == ("aabo", "aboa", "boaa", "oaab")
    assert orbit("abab", audit) == ("abab", "baba")
    assert orbit("aaa", audit) == ("aaa",)
    assert all(inverse_moves(inverse_moves(w, audit)[0], audit)[1] == w for w in phases)
    counts = Counter({"aabo": 4, "aboa": 1})
    columns = list(zip(*(probabilities(w, phases, counts, audit) for w in phases), strict=True))
    assert all(abs(fsum(p)-1) < 1e-12 for p in columns)
    assert probabilities("aboa", phases, counts, audit)[1] == probabilities("aabo", phases, counts, audit)[0]
    tokens = {(0,"f0"):Counter({"aabo": 2}), (1,"f1"):Counter({"aboa": 2}), (1,"f2"):Counter({"oaab": 1})}
    tables = fits(tokens, audit)
    assert tables == fits(tokens, not audit)
    assert tables[0] == (Counter({"aboa":2,"oaab":1}), Counter({"aabo":2}))
    target = dict(word="a"*64, canonical="b"*64, phases=64, fit_count=99999, fit_groups=47,
                  probabilities=[.123456789012345]*3, gains=[-.123456789012345]*3)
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
        print(f"{phase}: rotation inverse and normalized phase probabilities and {owned_bytes:,}-byte owned envelope passed")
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
            base.near(result, base.readgz(path), "line-final rotation")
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
