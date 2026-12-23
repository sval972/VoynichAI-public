"""Test fit-free overlap preference in fixed ending assignments."""
from collections import Counter, defaultdict
from fractions import Fraction
import gzip
import json
from math import fsum, log2
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1463 as prior

base, archive, encode = prior.base, prior.archive, prior.encode
OUT = "results/E1464"
REG = "data/metadata/E1464_registration.json"
CLOSURE = "data/metadata/E1463_exposure_and_closure.json"
CAP = prior.CAP
METRICS = ("reuse_local", "avoid_local", "reuse_avoid", "overlap_excess")


def sources():
    closure = base.load(CLOSURE)
    assert closure["producer"]["status"] == "COMPLETE" and closure["auditor"]["status"] == "AUDIT_PASS"
    assert closure["remaining_passes"] == 0
    return {phase: closure[phase]["outputs"] for phase in ("producer", "auditor")}


def overlap(prefix, ending, audit):
    remote = prefix[:-2]
    if not audit:
        return (Counter(remote) & Counter(ending)).total()
    remaining = list(remote)
    hits = 0
    for sign in ending:
        if sign in remaining:
            remaining.remove(sign)
            hits += 1
    return hits


def probabilities(a, b, audit):
    if audit:
        high = Fraction(2**a, 2**a+2**b)
        low = Fraction(2**b, 2**a+2**b)
        return high, low
    return 1/(1+2**(b-a)), 1/(1+2**(a-b))


def validate_slot(identity, group, role, fold, lines):
    index, i = identity
    row = lines[index]
    n = row["words"]
    assert 0 <= i < n and row["group"] == group and row["fold"] == fold
    actual = "first" if i == 0 else "last" if i == n-1 else "inner"
    assert actual == role


def prepare(old, expected, split, folds, audit):
    lines, loci = {}, set()
    for row in old["lines"]:
        group, index, locus = row["group"], row["source_index"], row["locus"]
        assert index not in lines and locus not in loci and 0 <= row["eligible"] <= row["words"]
        assert split[group]["split"] == "train" and row["page"] in split[group]["pages"] and row["fold"] == folds[group]
        lines[index] = row
        loci.add(locus)
    claimed = old["support"]
    assert claimed == expected and len(lines) == claimed["lines"]
    assert sum(row["words"] for row in lines.values()) == claimed["original_words"]
    assert sum(row["eligible"] for row in lines.values()) == claimed["eligible"]
    assert len(old["leftovers"]) == claimed["leftovers"] and len(old["records"]) == claimed["pairs"]
    used = set()
    for index, i in old["leftovers"]:
        assert (index, i) not in used and 0 <= i < lines[index]["words"]
        used.add((index, i))
    records = []
    variable_groups, prior_groups = set(), set()
    counts = Counter()
    for (group, role, length, context), left, right, fold, x, s, y, t, informative, *scores in old["records"]:
        for slot in (left, right):
            validate_slot(slot, group, role, fold, lines)
            assert tuple(slot) not in used
            used.add(tuple(slot))
        assert len(s) == len(t) == 2 and len(x)+2 == len(y)+2 == length >= 6
        assert x[-2:] == y[-2:] == context and set(x+s+y+t) <= set(base.ALPHABET)
        a, b = (sum(overlap(prefix, ending, audit) for prefix, ending in ((x, j), (y, k)))
                for j, k in ((s, t), (t, s)))
        onset, third = x[0] != y[0], x[-3] != y[-3]
        assert informative == (x != y and s != t and (onset or third)) and len(scores) == int(informative)
        if informative:
            prior_groups.add(group)
            counts["original_informative"] += 1
            counts["onset_varies"] += onset
            counts["third_varies"] += third
        if a != b:
            assert s != t and x != y
            variable_groups.add(group)
        counts["observed_higher" if a > b else "swapped_higher" if a < b else "ties"] += 1
        records.append([group, left, right, a, b])
    assert len(used) == claimed["eligible"]
    actual_per_line = Counter(index for index, _ in used)
    assert all(actual_per_line[i] == r["eligible"] for i, r in lines.items())
    assert counts["original_informative"] == claimed["informative"] and len(prior_groups) == claimed["informative_groups"]
    assert all(counts[k] == claimed[k] for k in ("onset_varies", "third_varies"))
    variable = counts["observed_higher"]+counts["swapped_higher"]
    assert variable+counts["ties"] == claimed["pairs"]
    support = dict(pairs=claimed["pairs"], variable=variable, variable_groups=len(variable_groups), ties=counts["ties"],
                   observed_higher=counts["observed_higher"], swapped_higher=counts["swapped_higher"],
                   original_informative=counts["original_informative"], lines=claimed["lines"], leftovers=claimed["leftovers"])
    return dict(records=records, support=support, passes=variable >= 40 and len(variable_groups) >= 12)


def score(data, audit, seed):
    groups = defaultdict(list)
    for group, _, _, a, b in data["records"]:
        if a == b:
            continue
        high, low = probabilities(a, b, audit)
        reuse, avoid = log2(2*float(high)), log2(2*float(low))
        groups[group].append((reuse, avoid, reuse-avoid, (a-b)/2))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {}
    for i, metric in enumerate(METRICS):
        sample = []
        for group, values in sorted(groups.items()):
            gain = fsum(v[i] for v in values)
            sample.append(dict(group=group, glyphs=len(values), gain_bits=0.0 if abs(gain) <= len(values)*1e-12 else gain))
        summaries[metric] = sampler(sample, seed)["summary"]
    return data | dict(summaries=summaries)


def decision(stats):
    def wins(key, sign, margin):
        return all(sign*s[key]["mean"] > margin and sign*s[key]["low" if sign == 1 else "high"] > 0 for s in stats)

    if wins("overlap_excess", 1, .05):
        if wins("reuse_local", 1, .01) and wins("reuse_avoid", 1, .01):
            return "REUSE_ADVANTAGE"
        return "DIRECTION_ONLY"
    if wins("overlap_excess", -1, .05):
        if wins("avoid_local", 1, .01) and wins("reuse_avoid", -1, .01):
            return "AVOID_ADVANTAGE"
        return "DIRECTION_ONLY"
    return "UNRESOLVED"


def evaluate(read, audit):
    phase = "auditor" if audit else "producer"
    saved = read(f"results/E1463/{phase}.json.gz")
    assert saved["outcome"] == "UNRESOLVED"
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    expected = base.load(CLOSURE)["auditor"]["views"]
    views = {v: prepare(saved["views"][v], expected[v]["support"], split, folds, audit) for v in base.VIEWS}
    if not all(d["passes"] for d in views.values()):
        return dict(views=views, outcome="UNASSESSABLE_SUPPORT")
    views = {v: score(d, audit, 1464000+i) for i, (v, d) in enumerate(views.items())}
    return dict(views=views, outcome=decision([d["summaries"] for d in views.values()]))


def selfcheck(audit):
    assert overlap("abbc", "aa", audit) == 1
    assert overlap("aabc", "aa", audit) == 2
    assert overlap("aabc", "bc", audit) == 0
    assert overlap("abba", "bb", audit) == 1
    assert probabilities(2, 2, audit) == (.5, .5)
    for a in range(5):
        for b in range(5):
            hi, lo = probabilities(a, b, audit)
            assert abs(hi+lo-1) < 1e-12
            assert (hi, lo) == tuple(reversed(probabilities(b, a, audit)))
            assert abs(float(hi)-float(probabilities(a, b, not audit)[0])) < 1e-12
    rows = [["f999", [10000+i, 58], [20000+i, 61], 4, 1] for i in range(5000)]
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
        print(f"{phase}: bounded sign overlap and assignment normalization and {owned_bytes:,}-byte owned envelope passed")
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
            base.near(result, base.readgz(path), "distant sign-reuse assignment")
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
