"""Score a distinct second-sign distribution at verified line openings."""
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
from tools import E1440 as seam

prior, base, archive = seam.prior, seam.base, seam.archive
OUT = "results/E1442"
REG = "data/metadata/E1442_registration.json"
CAP = seam.CAP
sources = seam.sources
METRICS = ("opening_shared", "opening_ordinary")
ROLES = ("opening", "ordinary")


def project(frame, geometry, view):
    _, links = seam.prepare(frame, geometry)
    lines = {row["source_index"]: row for row in frame}
    words = {sid: row["line"].split(" ") for sid, row in lines.items()}
    records, events = [], []
    candidates = [(a, b, "opening", donor[-1], target) for _, a, b, _, donor, target in links]
    candidates.extend((sid, sid, "ordinary", w[0][-1], w[1]) for sid, w in words.items())
    for a, b, role, endpoint, target in candidates:
        row = lines[b]
        identity = [a, b, role, row["page"], row["group"], row["fold"]]
        record = dict(identity=identity, length=len(target))
        records.append(record)
        if len(target) < 2:
            continue
        cell = endpoint, target[0], len(target)
        rank = sha256(f"{view}:{b}:{role}".encode()).digest(), b
        record["cell"] = list(cell)
        events.append((record, role, cell, target[1], rank))
    return records, events


def fit(events, audit):
    tables = []
    for fold in range(5):
        total, back = Counter(), defaultdict(Counter)
        pools = defaultdict(lambda: {r: [] for r in ROLES})
        for record, role, cell, u, rank in events:
            if record["identity"][-1] != fold:
                total[u] += 1
                back[cell[1:]][u] += 1
                pools[cell][role].append((rank, u))
        matched = {}
        for cell, donors in pools.items():
            sizes = [len(donors[r]) for r in ROLES]
            n = min(sizes)
            selections = [nsmallest(n, pool) if audit else sorted(pool)[:n] for pool in donors.values()]
            matched[cell] = sizes, [Counter(u for _, u in selected) for selected in selections]
        tables.append((total, back, matched))
    return tables


def forecast(table, cell, u, audit):
    total, back, matched = table
    sizes, (opening, ordinary) = matched[cell]
    n = min(sizes)
    coarse = back[cell[1:]]
    ratio = Fraction if audit else lambda x, y: x/y
    global_p = ratio(2*total[u]+1, 2*sum(total.values())+len(base.ALPHABET))
    background = (coarse[u]+8*global_p)/(sum(coarse.values())+8)
    p = (opening[u]+8*background)/(n+8)
    q = (ordinary[u]+8*background)/(n+8)
    return p, q, (p+q)/2


def analyze(frame, geometry, view, audit, seed):
    records, events = project(frame, geometry, view)
    fitted = fit(events, audit)
    groups, eligible = defaultdict(list), Counter()
    cells = set()
    for record, role, cell, u, _ in events:
        eligible[role] += 1
        group, fold = record["identity"][-2:]
        table = fitted[fold]
        sizes = table[2][cell][0] if cell in table[2] else [0, 0]
        record.update(target=u, sizes=sizes)
        if role != "opening" or min(sizes) < 4:
            continue
        cells.add(cell)
        opening, ordinary, shared = forecast(table, cell, u, audit)
        gains = [prior.prior.log_ratio(opening, p, audit) for p in (shared, ordinary)]
        record["gains"] = gains
        groups[group].append(gains)
    support = dict(lines=len(frame), candidates=dict(Counter(r["identity"][2] for r in records)),
                   eligible=dict(eligible), covered=sum(map(len, groups.values())),
                   covered_groups=len(groups), scored_cells=len(cells))
    passes = support["covered"] >= 60 and len(groups) >= 12
    data = dict(records=records, support=support, passes=passes)
    if not passes:
        return data
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {m: sampler([
        dict(group=g, glyphs=len(rows), gain_bits=prior.group_total([r[i] for r in rows]))
        for g, rows in sorted(groups.items())], seed)["summary"] for i, m in enumerate(METRICS)}
    return data | dict(summaries=summaries)


def evaluate(read, phase, audit):
    geometry = read(f"results/E1361/{phase}.json.gz")
    assert geometry["outcome"] == "UNRESOLVED"
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    views = {}
    for i, view in enumerate(base.VIEWS):
        frame = read(prior.prior.corpus.frame_path(view))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        views[view] = analyze(frame, geometry["views"][view], view, audit, 1442000+i)
    if not all(d["passes"] for d in views.values()):
        return dict(views=views, outcome="UNASSESSABLE_SUPPORT")
    stats = [d["summaries"] for d in views.values()]
    if all(s[m]["mean"] > .01 and s[m]["low"] > 0 for s in stats for m in METRICS):
        outcome = "OPENING_GAIN"
    elif all(s["opening_shared"]["mean"] < -.01 and s["opening_shared"]["high"] < 0 for s in stats):
        outcome = "SHARED_GAIN"
    elif all(s[m]["low"] >= -.02 and s[m]["high"] <= .02 for s in stats for m in METRICS):
        outcome = "SMALL_GAP"
    else:
        outcome = "UNRESOLVED"
    return dict(views=views, outcome=outcome)


def selfcheck(audit):
    frame = [dict(source_index=0, locus="0", page="p", group="g", fold=0, line="ok a dy", glyphs=5),
             dict(source_index=1, locus="1", page="p", group="g", fold=0, line="qab qar dy", glyphs=8)]
    geo = dict(links=dict(g=1), ledger=dict(g=[dict(source_indices=[0, 1], loci=["0", "1"], lengths=[5, 8])]))
    records, events = project(frame, geo, "owned")
    assert len(records) == 3 and [(role, cell, u) for _, role, cell, u, _ in events] == [
        ("opening", ("y", "q", 3), "a"), ("ordinary", ("b", "q", 3), "a")]
    cell = ("y", "q", 3)
    owned = [(dict(identity=[1]), "opening", cell, "a", 1),
             (dict(identity=[1]), "ordinary", cell, "o", 2),
             (dict(identity=[1]), "ordinary", cell, "y", 3),
             (dict(identity=[0]), "opening", cell, "e", 0)]
    table = fit(owned, audit)[0]
    assert table[2][cell] == ([1, 2], [Counter(a=1), Counter(o=1)])
    assert table[0] == {"a": 1, "o": 1, "y": 1}
    p, q, shared = forecast(table, cell, "a", audit)
    assert p > shared > q and 2*shared == p+q
    distributions = zip(*(forecast(table, cell, u, audit) for u in base.ALPHABET), strict=True)
    assert all(abs(float(sum(p))-1) < 1e-12 for p in distributions)


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: line-opening roles, equal donor counts and normalization checked")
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
            base.near(result, base.readgz(p), "line-opening second-sign forecast")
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
