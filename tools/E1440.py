"""Compare observed line-seam spelling distance with a fixed donor inventory."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import permutations
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics.distinct_language_mass import edit_distance
from tools import E1416 as prior

base, archive = prior.base, prior.archive
OUT = "results/E1440"
REG = "data/metadata/E1440_registration.json"
CAP = prior.CAP


def sources():
    seal = base.load("data/metadata/E1361_exposure_and_closure.json")
    assert seal["closed"] and seal["auditor"]["status"] == "AUDIT_PASS"
    return {p: prior.prior.sources() | seal[p]["outputs"] for p in ("producer", "auditor")}


def distance_matrix(a, b):
    matrix = [list(range(len(b)+1))]
    for i, x in enumerate(a, 1):
        matrix.append([i]+[0]*len(b))
        for j, y in enumerate(b, 1):
            matrix[i][j] = min(matrix[i-1][j]+1, matrix[i][j-1]+1, matrix[i-1][j-1]+(x != y))
    return matrix[-1][-1]


def compare(donor, target, inventory, audit):
    if audit:
        counts = Counter(inventory)
        distances = {w: distance_matrix(w, target) for w in counts}
        total = sum(d*counts[w] for w, d in distances.items())
        observed = distances[donor]
        low, high = min(distances.values()), max(distances.values())
    else:
        distances = [edit_distance(w, target) for w in inventory]
        observed, total = edit_distance(donor, target), sum(distances)
        low, high = min(distances), max(distances)
    n, scale = len(inventory), max(len(donor), len(target))
    residual = Fraction(total-observed*n, n*scale) if audit else (total-observed*n)/(n*scale)
    return [observed, total, n, scale, low, high], float(residual)


def prepare(frame, geom):
    lines = {row["source_index"]: row for row in frame}
    words = {sid: row["line"].split(" ") for sid, row in lines.items()}
    visited, pools, links = set(), defaultdict(list), []
    group_counts = Counter()
    for group, paths in sorted(geom["ledger"].items()):
        for path in paths:
            ids = path["source_indices"]
            for sid, locus, glyphs in zip(ids, path["loci"], path["lengths"], strict=True):
                row = lines[sid]
                assert sid not in visited and (row["locus"], row["group"], row["glyphs"]) == (locus, group, glyphs)
                visited.add(sid)
            for a, b in zip(ids, ids[1:]):
                page = lines[a]["page"]
                assert page == lines[b]["page"]
                donor, target = words[a][-1], words[b][0]
                key = page, len(donor), donor[-1]
                pools[key].append(donor)
                links.append((group, a, b, key, donor, target))
                group_counts[group] += 1
    assert visited == lines.keys()
    assert all(group_counts[g] == n for g, n in geom["links"].items())
    assert len(links) == sum(geom["links"].values())
    return pools, links


def analyze(frame, geom, audit, seed):
    pools, links = prepare(frame, geom)
    groups = defaultdict(list)
    records = []
    for group, a, b, key, donor, target in links:
        fields, gain = compare(donor, target, pools[key], audit)
        observed, total, n, scale, low, high = fields
        records.append([group, a, b, *key, len(target), target[0], *fields, gain])
        if low != high:
            groups[group].append((gain, observed/scale, total/(n*scale)))
    support = dict(links=len(links), linked_groups=len({r[0] for r in links}), lines=len(frame),
                   informative=sum(map(len, groups.values())), informative_groups=len(groups),
                   cells=len(pools), multi_cells=sum(len(p) > 1 for p in pools.values()))
    passes = support["informative"] >= 40 and len(groups) >= 12
    data = dict(records=records, support=support, passes=passes)
    if not passes:
        return data
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summary = sampler([dict(group=g, glyphs=len(rows), gain_bits=prior.group_total([r[0] for r in rows]))
                       for g, rows in sorted(groups.items())], seed)["summary"]
    summary["observed"], summary["expected"] = [
        sum(sum(r[i] for r in rows)/len(rows) for rows in groups.values())/len(groups) for i in (1, 2)]
    return data | dict(summary=summary)


def evaluate(read, phase, audit):
    geometry = read(f"results/E1361/{phase}.json.gz")
    assert geometry["outcome"] == "UNRESOLVED"
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    views = {}
    for i, view in enumerate(base.VIEWS):
        frame = read(prior.prior.corpus.frame_path(view))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        views[view] = analyze(frame, geometry["views"][view], audit, 1440000+i)
    if not all(d["passes"] for d in views.values()):
        return dict(views=views, outcome="UNASSESSABLE_SUPPORT")
    stats = [d["summary"] for d in views.values()]
    if all(s["mean"] > .025 and s["low"] > 0 for s in stats):
        outcome = "SEAM_RESEMBLANCE"
    elif all(s["mean"] < -.025 and s["high"] < 0 for s in stats):
        outcome = "SEAM_DIVERGENCE"
    elif all(s["low"] >= -.025 and s["high"] <= .025 for s in stats):
        outcome = "SMALL_RESIDUAL"
    else:
        outcome = "UNRESOLVED"
    return dict(views=views, outcome=outcome)


def selfcheck(audit):
    distance = distance_matrix if audit else edit_distance
    assert distance("abc", "abc") == 0 and distance("ab", "abc") == distance("abc", "ab") == 1
    assert distance("kitten", "sitting") == 3 and distance("ab", "ba") == 2
    words = ["ak", "bk", "bk", "ck"]
    target = "ab"
    assert len({(len(w), w[-1]) for w in words}) == 1
    details, gain = compare("ak", target, words, audit)
    swaps = list(permutations(words))
    expected = Fraction(sum(distance(p[0], target) for p in swaps), len(swaps)*2)
    assert expected == Fraction(details[1], details[2]*details[3])
    assert gain == float(expected-Fraction(details[0], details[3]))
    assert compare("ak", target, ["ak", "ak"], audit)[1] == 0


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: edit operations, exact expectation and duplicate inventory checks passed")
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
            base.near(result, base.readgz(p), "verified seam resemblance")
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
